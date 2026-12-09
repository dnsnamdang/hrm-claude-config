<?php
/*
 * Sửa dữ liệu HĐ dịch vụ lập trên HRM có dòng con lưu `discount_cost` / `total_cost` = 0 (Phase 9H, 09/12/2026).
 *
 * Lỗi: `WrServiceContractService::syncProducts()` / `syncExtendProducts()` không ghi 2 cột này cho dòng
 * vật tư thay thế, dịch vụ kèm theo, gói bảo dưỡng + vật tư của gói. ERP (`ProductInformation*.submit_data_repair`,
 * `ProductInformationNewService(Item).submit_data`) luôn ghi:
 *     discount_cost = tiền chiết khấu (= amount_discount)      total_cost = thành tiền sau CK (= amount_after_discount)
 * Kiểm trên PROD (HĐ ERP từ 01/09): 855 vật tư / 402 dịch vụ / 631 gói / 9 vật tư gói — 0 dòng lệch công thức này.
 *
 * Hỗ trợ hạch toán (wr_support_accounting) đọc `discount_cost` của VẬT TƯ ⇒ HĐ có dòng vật tư sai thì tính lại
 * HTHT (giữ status 2, chạy với người đã duyệt HĐ như lúc bấm Duyệt). Dòng dịch vụ / bảo dưỡng không đổi HTHT.
 *
 * MẶC ĐỊNH DRY-RUN: làm hết trong giao dịch rồi rollBack, in trước/sau. Ghi thật: đặt $APPLY = true.
 * Backup TSV (mọi dòng sẽ sửa + dòng HTHT) ghi ra storage/app/backup-hd-ck0-<giờ>.tsv TRƯỚC khi ghi.
 *
 * Chạy: cd /var/www/tpe/hrm-api && echo exit | php artisan tinker /đường/dẫn/fix-prod-hd-ck0.php
 *   (tham số include của tinker — `tinker < file` báo lỗi vì dòng `<?php`).
 * Đã chạy thử local 09/12 với $ONLY_IDS = [7536]: sửa 1 vật tư + 1 dịch vụ + 1 gói, HTHT 2512 CK vật tư 0 -> 14,000,
 *   tổng CK 217,700 -> 231,700, sau CK / trước thuế 2,159,300 -> 2,145,300 (= tổng trước thuế HĐ), rollBack.
 * CHỈ chạy SAU KHI deploy bản sửa (Phase 9H) + user duyệt. KHÔNG chạy khi chưa được phép.
 */

use Illuminate\Support\Facades\Auth;
use Illuminate\Support\Facades\DB;
use Modules\CustomerCare\Entities\WrServiceContract\WrServiceContract;
use Modules\CustomerCare\Services\WrServiceContractSupportAccountingService;

$APPLY = false;
// Để trống = tự dò mọi HĐ có dòng sai. Local test: [7536].
$ONLY_IDS = [];

$tables = [
    // bảng => [cột tổng sau CK, có ảnh hưởng HTHT không]
    'wr_service_contract_product_items' => ['total_cost', true],
    'wr_service_contract_product_services' => ['total_cost', false],
    'wr_service_contract_extend_product_services' => [null, false],
    'wr_service_contract_extend_product_service_items' => [null, false],
];

$badRows = function (string $table, ?string $totalCol) use ($ONLY_IDS) {
    $q = DB::table($table)->where(function ($w) use ($totalCol) {
        $w->whereRaw('abs(discount_cost - amount_discount) > 1');
        if ($totalCol) {
            $w->orWhereRaw("abs($totalCol - amount_after_discount) > 1");
        }
    });
    if ($ONLY_IDS) {
        $q->whereIn('wr_service_contract_id', $ONLY_IDS);
    }
    return $q->get();
};

// ── 1. Dò + backup ───────────────────────────────────────────────────────────────────────────
$found = [];
$saContracts = [];
$backup = [];
foreach ($tables as $table => [$totalCol, $affectsSa]) {
    foreach ($badRows($table, $totalCol) as $r) {
        $found[$table][] = $r;
        $backup[] = implode("\t", [$table, $r->id, $r->wr_service_contract_id, $r->discount_cost, $totalCol ? $r->$totalCol : '', $r->amount_discount, $r->amount_after_discount]);
        if ($affectsSa) {
            $saContracts[$r->wr_service_contract_id] = true;
        }
    }
}
$contractIds = collect($found)->flatten(1)->pluck('wr_service_contract_id')->unique()->values()->all();
echo 'HĐ có dòng sai: ' . json_encode($contractIds) . PHP_EOL;
echo 'HĐ phải tính lại HTHT: ' . json_encode(array_keys($saContracts)) . PHP_EOL;
foreach ($found as $t => $rows) {
    echo "  $t: " . count($rows) . ' dòng' . PHP_EOL;
}
if (!$contractIds) {
    echo 'Không có gì để sửa.' . PHP_EOL;
    return;
}

$saCols = ['id', 'status', 'discount_repair_product', 'discount_repair_total', 'after_discount_repair_product',
    'after_discount_total', 'before_vat_total', 'total_vat', 'total_after_vat', 'after_discount_price_total'];
foreach (DB::table('wr_support_accounting')->whereIn('contractable_id', array_keys($saContracts))
    ->where('contractable_type', WrServiceContractSupportAccountingService::ERP_CONTRACT_CLASS)->get() as $sa) {
    $backup[] = "wr_support_accounting\t" . json_encode($sa, JSON_UNESCAPED_UNICODE);
}
$file = storage_path('app/backup-hd-ck0-' . date('Ymd_His') . '.tsv');
file_put_contents($file, "table\tid\tcontract\tdiscount_cost\ttotal\tamount_discount\tamount_after_discount\n" . implode("\n", $backup) . "\n");
echo "Backup: $file" . PHP_EOL;

$snapSa = function () use ($saContracts, $saCols) {
    return DB::table('wr_support_accounting')->whereIn('contractable_id', array_keys($saContracts))
        ->where('contractable_type', WrServiceContractSupportAccountingService::ERP_CONTRACT_CLASS)
        ->get(array_merge(['contractable_id'], $saCols))->keyBy('contractable_id');
};
$before = $snapSa();

// ── 2. Sửa ───────────────────────────────────────────────────────────────────────────────────
DB::beginTransaction();
try {
    foreach ($found as $table => $rows) {
        $totalCol = $tables[$table][0];
        $set = ['discount_cost' => DB::raw('amount_discount')];
        if ($totalCol) {
            $set[$totalCol] = DB::raw('amount_after_discount');
        }
        $n = DB::table($table)->whereIn('id', collect($rows)->pluck('id'))->update($set);
        echo "  sửa $table: $n dòng" . PHP_EOL;
    }

    $svc = app(WrServiceContractSupportAccountingService::class);
    $pack = new ReflectionMethod($svc, 'duLieuGuiDuyet');
    $pack->setAccessible(true);
    foreach (array_keys($saContracts) as $cid) {
        $contract = WrServiceContract::findOrFail($cid);
        if ((int) $contract->status !== WrServiceContract::HD_EFFECTIVE) {
            echo "  HĐ $cid không ở 'Có hiệu lực' (status {$contract->status}) — bỏ qua HTHT" . PHP_EOL;
            continue;
        }
        // Tính như lúc người duyệt bấm Duyệt (quy chế / phòng thực hiện theo người duyệt).
        Auth::setUser(App\Models\TpEmployee::findOrFail($contract->approver_id));
        $info = $svc->getAccountingInfo($contract);
        $ui = $pack->invoke($svc, $info);
        $svc->calculate($contract, $ui['data'], true);
    }

    $after = $snapSa();
    foreach ($before as $cid => $b) {
        $a = $after[$cid] ?? null;
        foreach ($saCols as $col) {
            if ($a && (string) $a->$col !== (string) $b->$col) {
                echo "  HTHT HĐ $cid $col: {$b->$col} -> {$a->$col}" . PHP_EOL;
            }
        }
    }

    if ($APPLY) {
        DB::commit();
        echo 'ĐÃ GHI.' . PHP_EOL;
    } else {
        DB::rollBack();
        echo 'DRY-RUN — đã rollBack, chưa ghi gì.' . PHP_EOL;
    }
} catch (Throwable $e) {
    DB::rollBack();
    echo 'LỖI, đã rollBack: ' . $e->getMessage() . PHP_EOL;
}
