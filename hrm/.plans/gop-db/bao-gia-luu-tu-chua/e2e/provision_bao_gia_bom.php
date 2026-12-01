<?php
/**
 * Provision fixture e2e "Báo giá BOM lưu tự chứa" (plan bao-gia-luu-tu-chua, Task 11). IDEMPOTENT.
 *
 * Tạo qua ĐÚNG đường thật: BOM tổng hợp Đã duyệt → QuotationService::createFromBom() (copyBomIntoQuotation +
 * QuotationBomMaterializer ⇒ báo giá tự chứa), rồi QuotationService::update() ghi giá (upsertBomProducts).
 * Người tạo = nhân viên 13 (namdangit), trạng thái Đang tạo ⇒ 13 sửa được.
 *
 * Cấu trúc (mã tiền tố E2E-BGBOM-):
 *   Nhóm: G1 "E2E Nhóm 1" > G1.1 "E2E Nhóm 1.1" (2 cấp) · G2 "E2E Nhóm 2" · G3 "E2E Nhóm rỗng" (không hàng)
 *   P1 hàng cha ERP 45121 (mã ERP thật) SL 2 (G1.1) — con C1 (tạm, SL 3) + C2 (tạm, SL 1)  [con công thức ghép bộ]
 *   P3 hàng cha TẠM SL 1 (G1)   — con C3 (tạm, SL 2) + C4 (tạm, SL 4)  [cha tạm roll-up]
 *   P2 hàng tạm SL 5 (G2) — có tỷ suất hàng tạm
 *   P4 hàng tạm SL 1 (không nhóm)
 * Kèm 1 báo giá TỰ LẬP E2E-BGBOM-TL (1 nhóm, 2 hàng tạm T1/T2, người tạo 13, Đang tạo) — đối chứng thêm/xoá hàng.
 *
 * Chạy lại: xoá sạch báo giá + BOM + dự án E2E-BGBOM-* của lần trước rồi tạo lại (chỉ dòng E2E của chính script).
 * Chạy (từ hrm-api, DB rehearsal):
 *   export DB_DATABASE=hrm_erp_rbac_rehearsal DB_DATABASE_SECOND=hrm_erp_rbac_rehearsal DB_DATABASE_TPE=hrm_erp_rbac_rehearsal
 *   php artisan tinker --execute="require '<path>/provision_bao_gia_bom.php';"
 * In 1 dòng BGBOM_JSON={...}.
 */

use Illuminate\Support\Facades\DB;
use Modules\Assign\Entities\BomList;
use Modules\Assign\Services\QuotationService;

$P = 'E2E-BGBOM';
$USER = 13;
$now = now();
$db = DB::getDatabaseName();
if ($db !== 'hrm_erp_rbac_rehearsal' && getenv('BGBOM_ALLOW_DB') !== $db) {
    echo "BGBOM_ERR=DB hiện tại là $db — script chỉ chạy trên hrm_erp_rbac_rehearsal (đặt BGBOM_ALLOW_DB=$db để ép)\n";
    return;
}

// ---------- 1. Dọn lần trước ----------
$oldBomIds = DB::table('bom_lists')->where('code', 'like', $P . '-%')->pluck('id')->all();
$oldQIds = DB::table('quotations')
    ->where(function ($w) use ($oldBomIds, $P) {
        $w->where('code', $P . '-TL');
        if ($oldBomIds) $w->orWhereIn('bom_list_id', $oldBomIds);
    })->pluck('id')->all();
if ($oldQIds) {
    // Mọi bảng thường có cột quotation_id (MySQL 8 trả tên cột information_schema VIẾT HOA ⇒ đặt alias).
    $tables = collect(DB::select(
        "SELECT c.TABLE_NAME AS t FROM information_schema.columns c JOIN information_schema.tables tb
           ON tb.TABLE_SCHEMA = c.TABLE_SCHEMA AND tb.TABLE_NAME = c.TABLE_NAME AND tb.TABLE_TYPE = 'BASE TABLE'
         WHERE c.TABLE_SCHEMA = ? AND c.COLUMN_NAME = 'quotation_id'", [$db]
    ))->pluck('t')->unique()->all();
    foreach ($tables as $t) {
        if ($t === 'quotations') continue;
        DB::table($t)->whereIn('quotation_id', $oldQIds)->delete();
    }
    DB::table('quotations')->whereIn('id', $oldQIds)->delete();
}
if ($oldBomIds) {
    DB::table('bom_list_products')->whereIn('bom_list_id', $oldBomIds)->delete();
    DB::table('bom_list_groups')->whereIn('bom_list_id', $oldBomIds)->delete();
    if (DB::getSchemaBuilder()->hasTable('bom_list_service_items')) {
        DB::table('bom_list_service_items')->whereIn('bom_list_id', $oldBomIds)->delete();
    }
    DB::table('bom_lists')->whereIn('id', $oldBomIds)->delete();
}

// ---------- 2. Dự án (Tự triển khai) ----------
$customer = DB::table('customers')->where('status', 1)->orderBy('id')->first();
$prjData = [
    'name' => 'E2E Dự án báo giá BOM tự chứa', 'status' => 1, 'implementation_type' => 1,
    'customer_id' => $customer->id, 'customer_name' => $customer->name ?? 'E2E KH',
    'currency_id' => 1, 'company_id' => 1, 'updated_at' => $now,
];
$prj = DB::table('prospective_projects')->where('code', $P . '-PRJ')->first();
if ($prj) {
    $projectId = (int) $prj->id;
    DB::table('prospective_projects')->where('id', $projectId)->update($prjData);
} else {
    $projectId = (int) DB::table('prospective_projects')->insertGetId($prjData + [
        'code' => $P . '-PRJ', 'created_by' => $USER, 'updated_by' => $USER, 'created_at' => $now,
    ]);
}

// ---------- 3. BOM tổng hợp Đã duyệt ----------
// Hàng ERP thật đang nằm trên báo giá BOM thật BG-2026-00012 (SUKE-ST-IW1640:01, ĐVT 41) — có giá ERP.
$erpId = 45121;
$unitId = 41;
$erpCode = (string) DB::table('products')->where('id', $erpId)->value('code');
$bomId = (int) DB::table('bom_lists')->insertGetId([
    'code' => $P . '-BOM', 'name' => 'E2E BOM báo giá tự chứa', 'prospective_project_id' => $projectId,
    'customer_id' => $customer->id, 'currency_id' => 1,
    'bom_list_type' => BomList::TYPE_AGGREGATE, 'status' => BomList::STATUS_DA_DUYET,
    'company_id' => 1, 'created_by' => $USER, 'updated_by' => $USER, 'created_at' => $now, 'updated_at' => $now,
]);
$g = function ($name, $parent, $sort) use ($bomId, $now) {
    return (int) DB::table('bom_list_groups')->insertGetId([
        'bom_list_id' => $bomId, 'name' => $name, 'parent_id' => $parent, 'sort_order' => $sort,
        'created_at' => $now, 'updated_at' => $now,
    ]);
};
$G1 = $g('E2E Nhóm 1', null, 0);
$G11 = $g('E2E Nhóm 1.1', $G1, 0);
$G2 = $g('E2E Nhóm 2', null, 1);
$G3 = $g('E2E Nhóm rỗng', null, 2);
$b = function (array $d) use ($bomId, $now) {
    return (int) DB::table('bom_list_products')->insertGetId(array_merge([
        'bom_list_id' => $bomId, 'product_type' => 1, 'unit_id' => 1, 'created_at' => $now, 'updated_at' => $now,
    ], $d));
};
$blp = [];
$blp['P1'] = $b(['code' => $erpCode, 'name' => 'E2E Cha ERP P1', 'erp_product_id' => $erpId, 'unit_id' => $unitId, 'qty_needed' => 2, 'bom_list_group_id' => $G11, 'product_attributes' => 'TS P1']);
$blp['C1'] = $b(['code' => "$P-C1", 'name' => 'E2E Con C1', 'qty_needed' => 3, 'parent_id' => $blp['P1'], 'bom_list_group_id' => $G11]);
$blp['C2'] = $b(['code' => "$P-C2", 'name' => 'E2E Con C2', 'qty_needed' => 1, 'parent_id' => $blp['P1'], 'bom_list_group_id' => $G11]);
$blp['P3'] = $b(['code' => "$P-P3", 'name' => 'E2E Cha tạm P3', 'qty_needed' => 1, 'bom_list_group_id' => $G1, 'note' => 'ghi chú P3']);
$blp['C3'] = $b(['code' => "$P-C3", 'name' => 'E2E Con C3', 'qty_needed' => 2, 'parent_id' => $blp['P3'], 'bom_list_group_id' => $G1]);
$blp['C4'] = $b(['code' => "$P-C4", 'name' => 'E2E Con C4', 'qty_needed' => 4, 'parent_id' => $blp['P3'], 'bom_list_group_id' => $G1]);
$blp['P2'] = $b(['code' => "$P-P2", 'name' => 'E2E Hàng tạm P2', 'qty_needed' => 5, 'bom_list_group_id' => $G2]);
$blp['P4'] = $b(['code' => "$P-P4", 'name' => 'E2E Hàng lẻ P4', 'qty_needed' => 1, 'bom_list_group_id' => null]);

// ---------- 4. Tạo báo giá từ BOM (đường thật) + ghi giá ----------
$emp = \App\Models\TpEmployee::find($USER) ?: \Modules\Human\Entities\TpEmployee::find($USER);
auth()->guard('api')->setUser($emp);
$svc = app(QuotationService::class);
$q = $svc->createFromBom(BomList::findOrFail($bomId));

$qpp = DB::table('quotation_product_prices')->where('quotation_id', $q->id)->pluck('id', 'bom_list_product_id')->all();
$label = array_flip($blp);
$prices = [ // [giá nhập, giá bán, VAT] cho hàng tạm (ERP: BE lấy từ ERP)
    'C1' => [100000, 150000, 8], 'C2' => [50000, 70000, 8],
    'C3' => [200000, 260000, 10], 'C4' => [30000, 45000, 10],
    'P3' => [320000, 900000, 10], // cha tạm: FE roll-up giá nhập từ con khi mở màn
    'P2' => [100, 1400, 8], 'P4' => [500000, 650000, 0], 'P1' => [0, 0, 8],
];
$products = [];
foreach ($qpp as $blpId => $priceId) {
    $k = $label[$blpId];
    $products[] = [
        'price_id' => $priceId, 'estimated_price' => $prices[$k][0], 'quoted_price' => $prices[$k][1],
        'vat_percent' => $prices[$k][2], 'discount_input_mode' => null, 'discount_percent' => 0,
        'discount_amount' => 0, 'allocated_discount_amount' => 0, 'show_children' => 1,
    ];
}
$q = $svc->update($q->fresh(), ['products' => $products]);
$q = $q->fresh();

// ---------- 5. Báo giá TỰ LẬP đối chứng (không regression: thêm/xoá hàng) — chèn thẳng như e2e_provision ----------
$tlId = (int) DB::table('quotations')->insertGetId([
    'code' => $P . '-TL', 'type' => 2, 'status' => 1, 'project_id' => $projectId,
    'customer_id' => $customer->id, 'customer_name' => $customer->name ?? 'E2E KH', 'currency_id' => 1, 'price_type_id' => 1,
    'company_id' => 1, 'created_by' => $USER, 'updated_by' => $USER, 'created_at' => $now, 'updated_at' => $now,
]);
$tlG = (int) DB::table('quotation_groups')->insertGetId([
    'quotation_id' => $tlId, 'name' => 'E2E Nhóm tự lập', 'parent_id' => null, 'sort_order' => 0, 'created_at' => $now, 'updated_at' => $now,
]);
foreach ([['T1', 'E2E Tự lập T1', 2, 100000, 150000], ['T2', 'E2E Tự lập T2', 1, 200000, 260000]] as $i => $t) {
    DB::table('quotation_product_prices')->insert([
        'quotation_id' => $tlId, 'quotation_group_id' => $tlG, 'product_type' => 1, 'code' => "$P-{$t[0]}", 'name' => $t[1],
        'qty_needed' => $t[2], 'unit_id' => 1, 'estimated_price' => $t[3], 'quoted_price' => $t[4], 'vat_percent' => 8,
        'show_children' => 1, 'sort_order' => $i, 'created_by' => $USER, 'updated_by' => $USER, 'created_at' => $now, 'updated_at' => $now,
    ]);
}

echo 'BGBOM_JSON=' . json_encode([
    'self_built_id' => $tlId,
    'quotation_id' => (int) $q->id, 'code' => $q->code, 'status' => (int) $q->status, 'created_by' => (int) $q->created_by,
    'bom_list_id' => $bomId, 'project_id' => $projectId, 'erp_product_id' => $erpId,
    'qpp' => array_combine(array_map(fn ($id) => $label[$id], array_keys($qpp)), array_values($qpp)),
    'groups' => DB::table('quotation_groups')->where('quotation_id', $q->id)->orderBy('id')->get(['id', 'name', 'parent_id']),
], JSON_UNESCAPED_UNICODE) . "\n";
