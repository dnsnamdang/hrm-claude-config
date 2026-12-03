<?php
// Dump mảng biến in HĐ bán ERP (FirmContractPrint::handlePrint) ra JSON cho hrm-api print-preview:import-json.
// Chạy LOCAL, không thêm file vào repo ERP. php erp_dump_firm.php <firm_contract_id> <out.json>
chdir('D:/CompanyProject/hrm/TanPhatDev');
require 'vendor/autoload.php';
$app = require 'bootstrap/app.php';
$app->make(Illuminate\Contracts\Console\Kernel::class)->bootstrap();
auth()->setUser(App\Employee::find(13));
$id = (int) $argv[1];
$c = App\Model\Sale\Firm\Contract\FirmContract::query()->findOrFail($id);
$data = (new App\Services\Sale\Firm\Contract\FirmContractService())->getDataForShow($c->id);
$values = (new App\Services\PrintTemplate\FirmContractPrint())->handlePrint($c, $data, false);
$values = array_map(function ($v) { return is_scalar($v) || $v === null ? (string) $v : ''; }, $values);
file_put_contents($argv[2], json_encode(['source' => "erp firm-contract #{$id} ({$c->code})", 'values' => $values], JSON_UNESCAPED_UNICODE));
echo count($values), " biến, CHI_TIET_HOP_DONG len=", strlen($values['CHI_TIET_HOP_DONG'] ?? ''), "\n";
