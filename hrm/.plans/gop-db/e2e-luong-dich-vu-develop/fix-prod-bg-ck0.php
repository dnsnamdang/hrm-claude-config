/**
 * Sửa dữ liệu BG / CCTT dịch vụ lập trên HRM bị:
 *   (a) cột tiền "sau CK" (`total_cost`) của dòng thiết bị / dịch vụ / vật tư lệch công thức ERP
 *       — ERP `ProductInformation(Service|Product).submit_data(_repair)`:
 *         total_cost = thành tiền − discount_cost  (Sửa chữa: discount_cost = tiền CK; Bảo hành:
 *         discount_cost = chi phí được BH) — HRM gửi lại số cũ (thường 0) từ commit 8a8e9fa2b.
 *   (b) khối Bảo dưỡng thiếu CK: ERP `ProductInformationNewService(Item).after()` luôn gán
 *       % CK dịch vụ công ty cho gói (0 nếu thiết bị `ncck`/`new`) và % CK vật tư cho vật tư trong
 *       gói, lưu `discount_cost` = % × giá × SL, `total_price` = thành tiền − CK. HRM để 0%.
 *       Sau khi sửa (b) tính lại 3 cột tổng của BG bằng đúng hàm HRM đang dùng khi lưu
 *       (`WrQuotationPrintService::grandTotal`, = `WrQuotationService::syncTotals`).
 *
 * KHÔNG đụng hợp đồng (HĐ có bảng dòng riêng). BG đã có HĐ: mặc định CHỈ sửa (a), (b) bỏ qua
 * (đổi tổng tiền BG lệch HĐ đã lập) — bật FIX_INCLUDE_CONTRACTED=1 nếu user quyết sửa cả.
 *
 * File KHÔNG có thẻ mở PHP vì nạp bằng tinker qua stdin (thân bọc trong closure để `return` được).
 * Chạy (từ thư mục hrm-api):
 *   FIX_APPLY=0 php artisan tinker < fix-prod-bg-ck0.php      # dry-run (mặc định) — chỉ in + ghi TSV
 *   FIX_APPLY=1 php artisan tinker < fix-prod-bg-ck0.php      # ghi thật (backup TSV trước khi ghi)
 * Tuỳ chọn: FIX_IDS=14130,14134  (chỉ các phiếu này) · FIX_SINCE=2026-10-01 (lọc (a))
 *           FIX_B_SINCE=2026-12-07 (lọc (b) — trước đó phiếu lập trên ERP, ERP đã tự áp %)
 * Backup: storage/app/fix-bg-ck0/<dry|apply>-<YmdHis>.tsv  (bảng · id · phiếu · cột · cũ · mới)
 * Khôi phục: đọc TSV, UPDATE <bảng> SET <cột> = <cũ> WHERE id = <id>.
 */

(function () {
$apply = getenv('FIX_APPLY') === '1';
$since = getenv('FIX_SINCE') ?: '2026-10-01';
$bSince = getenv('FIX_B_SINCE') ?: '2026-12-07';
$inclContracted = getenv('FIX_INCLUDE_CONTRACTED') === '1';
$onlyIds = array_values(array_filter(array_map('intval', explode(',', (string) getenv('FIX_IDS')))));
$eps = 1;

$dir = storage_path('app/fix-bg-ck0');
if (!is_dir($dir)) {
    mkdir($dir, 0775, true);
}
$file = $dir . '/' . ($apply ? 'apply' : 'dry') . '-' . date('YmdHis') . '.tsv';
$fh = fopen($file, 'w');
fwrite($fh, "table\tid\tquotation_id\tcolumn\told\tnew\n");

$changes = []; // [table, id, qid, column, old, new]
$add = function ($table, $id, $qid, $col, $old, $new) use (&$changes) {
    $changes[] = [$table, (int) $id, (int) $qid, $col, $old, $new];
};

$qBase = DB::table('wr_service_quotations')->where('created_at', '>=', $since);
if ($onlyIds) {
    $qBase->whereIn('id', $onlyIds);
}
$quotations = $qBase->get(['id', 'code', 'type', 'status', 'company_id', 'created_at', 'total_after_vat'])->keyBy('id');
$qids = $quotations->keys()->all();
if (!$qids) {
    echo "Không có phiếu nào.\n";
    return;
}
$contracted = DB::table('wr_service_contracts')->whereIn('wr_service_quotation_id', $qids)
    ->pluck('wr_service_quotation_id')->map(function ($v) { return (int) $v; })->unique()->flip()->all();
$companies = DB::table('companies')->get(['id', 'old_customer_discount_percent', 'old_customer_discount_supplies_percent'])->keyBy('id');

// ── (a) total_cost của dòng thiết bị / dịch vụ / vật tư ────────────────────────────
foreach (DB::table('wr_service_quotation_products')->whereIn('wr_service_quotation_id', $qids)
    ->get(['id', 'wr_service_quotation_id', 'total_sell_engineering_work', 'discount_cost', 'total_cost']) as $r) {
    $right = round((float) $r->total_sell_engineering_work - (float) $r->discount_cost, 2);
    if (abs((float) $r->total_cost - $right) > $eps) {
        $add('wr_service_quotation_products', $r->id, $r->wr_service_quotation_id, 'total_cost', $r->total_cost, $right);
    }
}
foreach (['wr_service_quotation_product_items', 'wr_service_quotation_product_services'] as $t) {
    foreach (DB::table($t)->whereIn('wr_service_quotation_id', $qids)
        ->get(['id', 'wr_service_quotation_id', 'total_sell_price', 'discount_cost', 'total_cost']) as $r) {
        $right = round((float) $r->total_sell_price - (float) $r->discount_cost, 2);
        if (abs((float) $r->total_cost - $right) > $eps) {
            $add($t, $r->id, $r->wr_service_quotation_id, 'total_cost', $r->total_cost, $right);
        }
    }
}

// ── (b) % CK khối Bảo dưỡng ──────────────────────────────────────────────────────
$bQids = $quotations->filter(function ($q) use ($bSince, $contracted, $inclContracted) {
    return $q->created_at >= $bSince && ($inclContracted || !isset($contracted[(int) $q->id]));
})->keys()->all();
$bTouched = [];
if ($bQids) {
    $services = DB::table('wr_service_quotation_extend_product_services as s')
        ->join('wr_service_quotation_extend_products as e', 'e.id', '=', 's.wr_service_quotation_extend_product_id')
        ->whereIn('s.wr_service_quotation_id', $bQids)
        ->get(['s.id', 's.wr_service_quotation_id', 's.price', 's.quantity', 's.sale_percent', 's.discount_cost',
            's.total_price', 's.total_sell_price', 'e.type']);
    foreach ($services as $s) {
        $c = $companies[$quotations[$s->wr_service_quotation_id]->company_id] ?? null;
        $pct = in_array($s->type, ['ncck', 'new'], true) ? 0.0 : (float) optional($c)->old_customer_discount_percent;
        if (abs((float) $s->sale_percent - $pct) <= 0.001) {
            continue;
        }
        $amount = (float) $s->price * (float) $s->quantity;
        $disc = round($amount * $pct / 100, 2);
        $add('wr_service_quotation_extend_product_services', $s->id, $s->wr_service_quotation_id, 'sale_percent', $s->sale_percent, $pct);
        $add('wr_service_quotation_extend_product_services', $s->id, $s->wr_service_quotation_id, 'discount_cost', $s->discount_cost, $disc);
        $add('wr_service_quotation_extend_product_services', $s->id, $s->wr_service_quotation_id, 'total_price', $s->total_price, round($amount - $disc, 2));
        $bTouched[(int) $s->wr_service_quotation_id] = true;
    }
    $items = DB::table('wr_service_quotation_extend_product_service_items')->whereIn('wr_service_quotation_id', $bQids)
        ->get(['id', 'wr_service_quotation_id', 'price', 'qty', 'sale_percent', 'discount_cost', 'total_price']);
    foreach ($items as $i) {
        $c = $companies[$quotations[$i->wr_service_quotation_id]->company_id] ?? null;
        $pct = (float) optional($c)->old_customer_discount_supplies_percent;
        if (abs((float) $i->sale_percent - $pct) <= 0.001) {
            continue;
        }
        $amount = (float) $i->price * (float) $i->qty;
        $disc = round($amount * $pct / 100, 2);
        $add('wr_service_quotation_extend_product_service_items', $i->id, $i->wr_service_quotation_id, 'sale_percent', $i->sale_percent, $pct);
        $add('wr_service_quotation_extend_product_service_items', $i->id, $i->wr_service_quotation_id, 'discount_cost', $i->discount_cost, $disc);
        $add('wr_service_quotation_extend_product_service_items', $i->id, $i->wr_service_quotation_id, 'total_price', $i->total_price, round($amount - $disc, 2));
        $bTouched[(int) $i->wr_service_quotation_id] = true;
    }
}

// ── Ghi backup TSV (luôn ghi TRƯỚC khi update) ─────────────────────────────────────
$affected = [];
foreach ($changes as $ch) {
    fwrite($fh, implode("\t", $ch) . "\n");
    $affected[$ch[2]] = true;
}
// Cột tổng của BG có (b): ghi cả giá trị hiện tại để khôi phục
foreach (array_keys($bTouched) as $qid) {
    $h = DB::table('wr_service_quotations')->where('id', $qid)->first(['vat_cost', 'total_before_vat', 'total_after_vat']);
    foreach (['vat_cost', 'total_before_vat', 'total_after_vat'] as $col) {
        fwrite($fh, "wr_service_quotations\t{$qid}\t{$qid}\t{$col}\t{$h->$col}\t(tính lại)\n");
    }
}
fclose($fh);

$applyOne = function ($qid) use ($changes, $quotations, $bTouched) {
    DB::transaction(function () use ($qid, $changes, $quotations, $bTouched) {
        foreach ($changes as [$t, $id, $q, $col, $old, $new]) {
            if ($q === $qid) {
                DB::table($t)->where('id', $id)->update([$col => $new]);
            }
        }
        if (isset($bTouched[$qid]) && (int) $quotations[$qid]->type === 1) {
            $model = \Modules\CustomerCare\Entities\WrServiceQuotation\WrServiceQuotation::find($qid);
            $model->load(['productRepairs.chooseProductItems', 'productRepairs.chooseServices',
                'productWarrantys.chooseProductItems', 'productWarrantys.chooseServices',
                'extendProducts.services.products', 'costs', 'merchandises']);
            $total = app(\Modules\CustomerCare\Services\WrQuotationPrintService::class)->grandTotal($model);
            DB::table('wr_service_quotations')->where('id', $qid)->update([
                'vat_cost' => round($total['vat_cost']),
                'total_before_vat' => round($total['before_vat']),
                'total_after_vat' => round($total['after_vat']),
            ]);
        }
    });
};

echo ($apply ? 'GHI THẬT' : 'DRY-RUN') . " · " . count($changes) . " ô thay đổi · " . count($affected) . " phiếu · backup: {$file}\n";
foreach (array_keys($affected) as $qid) {
    $q = $quotations[$qid];
    $cnt = count(array_filter($changes, function ($c) use ($qid) { return $c[2] === $qid; }));
    $line = sprintf('#%d %s type=%d status=%d HĐ=%s ô=%d (b)=%s tổng=%s',
        $qid, $q->code, $q->type, $q->status, isset($contracted[$qid]) ? 'có' : 'không', $cnt,
        isset($bTouched[$qid]) ? 'có' : 'không', number_format((float) $q->total_after_vat));
    if ($apply) {
        $applyOne($qid);
        $line .= ' → ' . number_format((float) DB::table('wr_service_quotations')->where('id', $qid)->value('total_after_vat'));
    }
    echo $line . "\n";
}
})();
