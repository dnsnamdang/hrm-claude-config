<?php
/**
 * Dump mảng biến in của chứng từ ERP ra JSON cho hrm-api `print-preview:import-json --type=N`.
 * Chạy LOCAL, không thêm file vào repo ERP. Chỉ ĐỌC dữ liệu.
 *
 *   php erp_dump.php firm        <firm_contract_id>                    <out.json>   (loại 1 HĐ bán)
 *   php erp_dump.php buy2        <buy_contract2_id>                    <out.json>   (loại 3 HĐ nhập khẩu)
 *   php erp_dump.php inland_new  <inland_buy_contract_new_id>          <out.json>   (loại 4/5 HĐ mua trong nước)
 *   php erp_dump.php rule_inland <rule_inland_buy_contract_id>         <out.json>   (loại 7 HĐNT mua hàng)
 *   php erp_dump.php bbgn        <firm_contract_id> <warehouse_export_id> <out.json> (loại 12 BBGN)
 */
chdir('D:/CompanyProject/hrm/TanPhatDev');
require 'vendor/autoload.php';
$app = require 'bootstrap/app.php';
$app->make(Illuminate\Contracts\Console\Kernel::class)->bootstrap();
auth()->setUser(App\Employee::find(13));

$mode = $argv[1];
$out = end($argv);
$id = (int) $argv[2];

switch ($mode) {
    case 'firm':
        $c = App\Model\Sale\Firm\Contract\FirmContract::query()->findOrFail($id);
        $data = (new App\Services\Sale\Firm\Contract\FirmContractService())->getDataForShow($c->id);
        $values = (new App\Services\PrintTemplate\FirmContractPrint())->handlePrint($c, $data, false);
        $source = "erp firm-contract #{$id} ({$c->code})";
        break;
    case 'buy2':
        $c = App\Model\Order\BuyContract2::query()->findOrFail($id);
        $values = $c->print_data;
        $source = "erp buy-contract2 #{$id} ({$c->code})";
        break;
    case 'inland_new':
        $c = App\Model\Order\InlandBuyContractNew::query()->findOrFail($id);
        $values = $c->print_data;
        $source = "erp inland-buy-contract-new #{$id} ({$c->code})";
        break;
    case 'rule_inland':
        $c = App\Model\Order\RuleInlandBuyContract::query()->findOrFail($id);
        $values = $c->print_data;
        $source = "erp rule-inland-buy-contract #{$id} ({$c->code})";
        break;
    case 'bbgn':
        // BBGN in từ 2 nơi: HĐ bán (FirmContractPrint::getAcceptanceDeliveryTemplate — dựng mảng tại chỗ rồi điền luôn,
        // không trả mảng => gọi lại đúng 4 hàm bảng public + dựng lại các trường chữ y như hàm đó) và phiếu xuất kho
        // (WarehouseExport::printAcceptanceReport trả mảng). Người nhận phía khách: lấy người liên hệ của HĐ (bộ ẩn danh thay).
        $c = App\Model\Sale\Firm\Contract\FirmContract::query()->findOrFail($id);
        $data = (new App\Services\Sale\Firm\Contract\FirmContractService())->getDataForShow($c->id);
        $svc = new App\Services\PrintTemplate\FirmContractPrint();
        $company = $c->employee_create->info->company;
        $values = [
            'KHACH_HANG' => $c->customer_name,
            'DIA_CHI_KHACH_HANG' => $c->invoice_export_address ?: $c->customer_address,
            'DIEN_THOAI_KH' => $c->customer_mobile,
            'EMAIL' => optional($c->customer)->email ?: '........................',
            'DAI_DIEN_NGUOI_NHAN' => $c->customer_contact_name ?: '........................',
            'NGUOI_NHAN' => $c->customer_contact_name ?: $c->deputy_name,
            'CHUC_VU_NGUOI_NHAN' => $c->deputy_role ?: 'Thủ kho',
            'DIEN_THOAI_NGUOI_NHAN' => $c->customer_contact_phone ?: $c->customer_mobile,
            'FAX_CONG_TY' => $company->fax,
            'DAI_DIEN_NGUOI_GIAO' => $c->employee_create->info->fullname ?? '',
            'SDT_DAI_DIEN_NGUOI_GIAO' => $c->employee_create->info->telephone ?? '',
            'NVKD' => createHolder($c->employee_create->fullname, 40, ''),
            'NVKD_DTDD' => $c->employee_create->info->telephone,
            'SDT_NVKD' => $c->employee_create->info->telephone,
            'CHI_TIET_CO_GIA' => $svc->getDeliveryReportProductTable($c, $data),
            'CHI_TIET_KHONG_CO_GIA' => $svc->getProductTableAcceptanceReport($c, $data),
            'CHI_TIET_CO_GIA_CO_SERIAL' => $svc->getDeliveryReportProductTableHasSerial($c, $data),
            'CHI_TIET_KHONG_CO_GIA_CO_SERIAL' => $svc->getProductTableAcceptanceReportHasSerial($c, $data),
        ];
        $weId = (int) $argv[3];
        $we = App\Model\Warehouse\WarehouseExport::query()->findOrFail($weId);
        $weValues = $we->printAcceptanceReport(new Illuminate\Http\Request(['employee_id' => $c->created_by]));
        // Phiếu xuất kho chỉ bổ sung trường còn thiếu (DDBB, SO_BBNT, KHACH_HANG_UP…), không đè bảng của HĐ
        $values += $weValues;
        $source = "erp bbgn firm-contract #{$id} ({$c->code}) + warehouse-export #{$weId} ({$we->code})";
        break;
    default:
        fwrite(STDERR, "mode không hỗ trợ: $mode\n");
        exit(1);
}

$values = array_map(function ($v) {
    return is_scalar($v) || $v === null ? (string) $v : '';
}, $values);
file_put_contents($out, json_encode(['source' => $source, 'values' => $values], JSON_UNESCAPED_UNICODE));
$tables = array_filter(array_keys($values), function ($k) { return strpos($k, 'CHI_TIET') === 0; });
echo count($values), ' biến; bảng: ', implode(', ', array_map(function ($k) use ($values) {
    return $k . '=' . strlen($values[$k]);
}, $tables)), "\n";
