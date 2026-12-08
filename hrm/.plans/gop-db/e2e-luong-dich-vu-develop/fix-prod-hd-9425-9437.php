<?php
/*
 * Sửa dữ liệu PROD cho 2 HĐ dịch vụ lập + duyệt trên HRM ngày 08/12/2026 TRƯỚC khi có bản sửa:
 *   - #9425 HDDV_TPE_HN_KD3_26_0262_ (người duyệt employees.id 59)
 *   - #9437 HDDV_TPE_HN_KD2_26_0475_ (người duyệt employees.id 35)
 * Lỗi: allocated_price = 0 (kế toán lập hạch toán DV ra 0 đồng), thiếu bảng tổng hợp vật tư
 * wr_service_contract_items, thiếu số hỗ trợ hạch toán (wr_support_accounting) lúc duyệt.
 *
 * User đồng ý 08/12/2026. CHỈ chạy SAU KHI deploy nhánh fix/luong-dich-vu-e2e lên prod
 * (cần WrServiceContractSupportAccountingService + WrServiceContractItem).
 *
 * Chạy: cd /var/www/.../hrm-api && php artisan tinker < fix-prod-hd-9425-9437.php
 * Sao lưu trước khi chạy (chỉ đọc):
 *   mysqldump hrm_erp_gop wr_service_contract_products wr_service_contract_product_items \
 *     wr_service_contract_product_services --where="wr_service_contract_id in (9425,9437)" > bk_9425_9437.sql
 */

use Illuminate\Support\Facades\DB;
use Modules\CustomerCare\Entities\WrServiceContract\WrServiceContract;
use Modules\CustomerCare\Entities\WrServiceContract\WrServiceContractItem;
use Modules\CustomerCare\Entities\WrServiceContract\WrServiceContractProductItem;
use Modules\CustomerCare\Services\WrServiceContractSupportAccountingService;

$targets = [9425 => 59, 9437 => 35];

DB::transaction(function () use ($targets) {
    foreach ($targets as $contractId => $approverId) {
        Auth::setUser(App\Models\TpEmployee::find($approverId));
        $contract = WrServiceContract::findOrFail($contractId);
        if ((int) $contract->status !== 3) {
            throw new Exception("HĐ $contractId không còn ở trạng thái Có hiệu lực — dừng");
        }

        // 1. allocated_price = giá sau chiết khấu − giảm giá / đơn vị (ERP getter)
        foreach (['wr_service_contract_products', 'wr_service_contract_product_items', 'wr_service_contract_product_services'] as $table) {
            DB::table($table)->where('wr_service_contract_id', $contractId)
                ->update(['allocated_price' => DB::raw('price_after_discount - discount_price')]);
        }

        // 2. Bảng tổng hợp vật tư (ERP syncProduct) — chỉ ghi khi chưa có
        if (!WrServiceContractItem::where('wr_service_contract_id', $contractId)->exists()) {
            $svc = app(Modules\CustomerCare\Services\WrServiceContractService::class);
            $write = new ReflectionMethod($svc, 'ghiDongTongHop');
            $write->setAccessible(true);
            $giaSauGiam = new ReflectionMethod($svc, 'giaSauGiam');
            $giaSauGiam->setAccessible(true);
            foreach (WrServiceContractProductItem::where('wr_service_contract_id', $contractId)->get() as $item) {
                $write->invoke($svc, $contract, $item, WrServiceContractItem::OBJECTABLE_PRODUCT_ITEM, [
                    'product_name' => $item->product_name,
                    'root_qty' => $item->quantity,
                    'qty' => $item->quantity,
                    'price' => $item->sell_price,
                    'type' => Modules\CustomerCare\Entities\WrServiceContract\WrServiceContractProduct::HANDLE_REPAIR,
                    'sale_percent' => $item->sale_percent,
                    'price_after_discount' => $item->price_after_discount,
                    'price_list_after_discount' => $giaSauGiam->invoke($svc, $item->sell_price, $item->sale_percent, $item->discount_price),
                ]);
            }
        }

        // 3. Số hỗ trợ hạch toán — tính như lúc người duyệt bấm Duyệt
        $sa = app(WrServiceContractSupportAccountingService::class);
        $prep = $sa->prepareApprove($contract->fresh());
        $sa->calculate($contract->fresh(), $prep['data'], true);

        echo "HĐ $contractId xong" . PHP_EOL;
    }
});

foreach (array_keys($targets) as $id) {
    echo json_encode([
        'hd' => $id,
        'allocated' => DB::table('wr_service_contract_products')->where('wr_service_contract_id', $id)->pluck('allocated_price'),
        'items' => DB::table('wr_service_contract_items')->where('wr_service_contract_id', $id)->count(),
        'sa' => DB::table('wr_support_accounting')->where('contractable_id', $id)
            ->where('contractable_type', 'like', '%WrServiceContract%')->get(['id', 'status', 'price_total', 'total_after_vat', 'cost_price']),
    ], JSON_UNESCAPED_UNICODE) . PHP_EOL;
}
