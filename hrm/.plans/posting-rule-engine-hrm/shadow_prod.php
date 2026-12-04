<?php
/**
 * Task 8 — Đối chiếu shadow Posting Rule Engine trên PRODUCTION (CHỈ ĐỌC).
 *
 * Chạy (từ bất kỳ đâu):
 *   php HRM/.plans/posting-rule-engine-hrm/shadow_prod.php --limit=5
 *   php HRM/.plans/posting-rule-engine-hrm/shadow_prod.php               # toàn bộ
 *   php HRM/.plans/posting-rule-engine-hrm/shadow_prod.php --target=local # chạy thử trên erp_hrm_check
 * Hoặc trong tinker:  SHADOW_ARGS="--limit=5" php artisan tinker --execute="require '<path>/shadow_prod.php';"
 *
 * Tuỳ chọn: --limit=N  --type=21|20  --target=prod|local  --out=<dir>  --api=<hrm-api dir>  --selftest (chỉ local)
 *
 * AN TOÀN GHI (3 lớp, cho kết nối dữ liệu phiếu `prod_ro`):
 *   1. PDO MYSQL_ATTR_INIT_COMMAND = "SET SESSION TRANSACTION READ ONLY" → MySQL từ chối mọi câu ghi.
 *   2. Connection::beforeExecuting: câu nào KHÔNG phải SELECT/SHOW/SET SESSION/EXPLAIN/DESCRIBE →
 *      ném ShadowWriteBlocked TRƯỚC khi gửi xuống DB, dừng cả lượt chạy.
 *   3. Mỗi phiếu chạy trong beginTransaction() … rollBack().
 * Không gọi postAccounting / saveAccountDetail / PostingRuntime::writeLog. Chỉ gọi:
 *   getDataProductExportAccounting (legacy) → PostingEngine::generate → PostingShadowComparer::compare.
 * Cấu hình engine (posting_*) đọc từ kết nối `posting_cfg` = erp_hrm_check local (prod không có bảng posting_*):
 * các model Posting* được nạp bản vá `$connection = 'posting_cfg'` TRƯỚC autoload (không sửa file nguồn).
 * Không sửa .env nào — mọi kết nối cấu hình lúc chạy. Mật khẩu prod đọc từ ERP/TanPhatDev/.env, không in, không ghi file.
 */

use Illuminate\Support\Facades\DB;

ini_set('zend.exception_ignore_args', '1'); // trace exception không mang theo tham số (vd mật khẩu trong config)

const SHADOW_ROOT = '/Users/nguyentrancu/DEV/code/ERP-HRM';
const SHADOW_DEFAULT_OUT = '/private/tmp/claude-501/-Users-nguyentrancu-DEV-code-ERP-HRM/3829fc83-8166-4713-b316-3667e30fa6fc/scratchpad';

if (!class_exists('ShadowWriteBlocked', false)) {
    class ShadowWriteBlocked extends RuntimeException
    {
    }
}

/**
 * Câu lệnh có được phép trên kết nối chỉ-đọc không. Cho phép:
 *   SELECT / (SELECT … / SHOW / EXPLAIN / DESCRIBE / DESC — không kèm INTO OUTFILE|DUMPFILE;
 *   SET NAMES …;
 *   SET SESSION TRANSACTION READ ONLY;
 *   SET SESSION TRANSACTION ISOLATION LEVEL <READ UNCOMMITTED|READ COMMITTED|REPEATABLE READ|SERIALIZABLE>;
 *   SET [SESSION] sql_mode = '…' / time_zone = '…' (đúng 1 biến, 1 giá trị trong nháy).
 * Mọi thứ khác (kể cả SET SESSION TRANSACTION READ WRITE, nhiều câu nối bằng ;) → từ chối.
 */
if (!function_exists('shadow_is_read_statement')) {
    function shadow_is_read_statement(string $sql): bool
    {
        $s = trim($sql);
        if (preg_match('/;\s*\S/', $s)) {
            return false; // nhiều câu trong 1 lần gửi
        }
        $s = rtrim($s, "; \t\n\r");
        if (preg_match('/^\(?\s*(select|show|explain|describe|desc)\b/i', $s)) {
            return !preg_match('/\binto\s+(outfile|dumpfile)\b/i', $s);
        }
        $iso = '(read\s+uncommitted|read\s+committed|repeatable\s+read|serializable)';
        return (bool) (
            preg_match('/^set\s+names\s+[\'"]?\w+[\'"]?(\s+collate\s+[\'"]?\w+[\'"]?)?$/i', $s)
            || preg_match('/^set\s+session\s+transaction\s+read\s+only$/i', $s)
            || preg_match('/^set\s+session\s+transaction\s+isolation\s+level\s+' . $iso . '$/i', $s)
            || preg_match('/^set\s+(session\s+)?(sql_mode|time_zone)\s*=\s*\'[^\']*\'$/i', $s)
        );
    }
}

/** Phân loại nguyên nhân lệch (gợi ý, cần người xem lại). */
$classify = function (array $legacy, array $engine, array $diff): string {
    $sumBy = function (array $rows) {
        $s = [];
        foreach ($rows as $r) {
            $k = $r['type'] . ':' . $r['number'];
            $s[$k] = ($s[$k] ?? 0) + (float) $r['value'];
        }
        return array_map('round', $s);
    };
    $l = $sumBy($legacy);
    $e = $sumBy($engine);
    $onlyAcc = array_merge(array_diff_key($l, $e), array_diff_key($e, $l));
    if ($onlyAcc) {
        return 'engine config / thiếu cụm: TK chỉ có 1 bên ' . implode(',', array_keys($onlyAcc));
    }
    if (empty($diff['only_in_legacy']) && empty($diff['only_in_engine'])) {
        $max = 0;
        foreach ($diff['value_mismatch'] as $d) {
            $max = max($max, abs($d['value_engine'] - $d['value_legacy']));
        }
        return $max <= 5 ? "làm tròn (lệch tối đa {$max}đ)" : "số tiền khác (lệch tối đa {$max}đ)";
    }
    $sameTotals = true;
    foreach ($l as $k => $v) {
        if (abs($v - ($e[$k] ?? 0)) > 1) {
            $sameTotals = false;
        }
    }
    return $sameTotals ? 'data shape: tổng theo TK khớp, lệch chiều đối tượng (khoá dòng)' : 'số tiền theo TK khác + lệch khoá dòng';
};


$shadowMain = function () use ($classify) {
    // ---------- tham số ----------
    $argvList = PHP_SAPI === 'cli' && isset($GLOBALS['argv']) && basename($GLOBALS['argv'][0] ?? '') === basename(__FILE__)
        ? array_slice($GLOBALS['argv'], 1)
        : preg_split('/\s+/', trim((string) getenv('SHADOW_ARGS')), -1, PREG_SPLIT_NO_EMPTY);
    $opt = ['limit' => null, 'type' => null, 'target' => 'prod', 'out' => SHADOW_DEFAULT_OUT, 'api' => SHADOW_ROOT . '/HRM/hrm-api', 'selftest' => false];
    foreach ($argvList as $a) {
        if (preg_match('/^--(limit|type|target|out|api)=(.*)$/', $a, $m)) {
            $opt[$m[1]] = $m[2];
        } elseif ($a === '--selftest') {
            $opt['selftest'] = true;
        }
    }
    $limit = $opt['limit'] !== null ? max(1, (int) $opt['limit']) : null;
    $types = $opt['type'] ? [(int) $opt['type']] : [21, 20];
    if (!in_array($opt['target'], ['prod', 'local'], true)) {
        throw new InvalidArgumentException('--target phải là prod|local');
    }

    // ---------- bootstrap Laravel (nếu chạy trực tiếp bằng php) ----------
    if (!function_exists('app') || !app()->bound('db')) {
        require $opt['api'] . '/vendor/autoload.php';
        $app = require $opt['api'] . '/bootstrap/app.php';
        $app->make(Illuminate\Contracts\Console\Kernel::class)->bootstrap();
    }

    $prevDefault = config('database.default');
    try {

    // ---------- kết nối ----------
    $base = config('database.connections.mysql');
    if (($base['database'] ?? null) !== 'erp_hrm_check' || !in_array($base['host'] ?? '', ['127.0.0.1', 'localhost'], true)) {
        throw new RuntimeException('hrm-api .env DB không phải erp_hrm_check local — dừng.');
    }
    $cfgConn = $base; // cấu hình engine: local erp_hrm_check
    config(['database.connections.posting_cfg' => $cfgConn]);

    if ($opt['target'] === 'prod') {
        $creds = (function () {
            $lines = file(SHADOW_ROOT . '/ERP/TanPhatDev/.env', FILE_IGNORE_NEW_LINES);
            $blk = [];
            foreach ($lines as $ln) {
                if (!preg_match('/^\s*#?\s*DB_(HOST|PORT|DATABASE|USERNAME|PASSWORD)=(.*)$/', $ln, $m)) {
                    continue;
                }
                if ($m[1] === 'HOST') {
                    $blk = [];
                }
                $blk[$m[1]] = trim($m[2]);
                if ($m[1] === 'PASSWORD' && ($blk['DATABASE'] ?? '') === 'hrm_erp_gop') {
                    return $blk;
                }
            }
            return null;
        })();
        if (!$creds || ($creds['HOST'] ?? '') !== 'hrm.eteksofts.com' || ($creds['PORT'] ?? '') !== '33062'
            || ($creds['USERNAME'] ?? '') !== 'hrm_external_remote') {
            throw new RuntimeException('Không tìm thấy khối DB hrm_erp_gop hợp lệ trong ERP/TanPhatDev/.env');
        }
        $prod = array_merge($base, [
            'host' => $creds['HOST'], 'port' => $creds['PORT'], 'database' => 'hrm_erp_gop',
            'username' => $creds['USERNAME'], 'password' => $creds['PASSWORD'],
        ]);
        unset($creds);
    } else {
        $prod = $base; // chạy thử: "prod_ro" = erp_hrm_check
    }
    $prod['options'] = ($prod['options'] ?? []) + [PDO::MYSQL_ATTR_INIT_COMMAND => 'SET SESSION TRANSACTION READ ONLY'];
    $prod['options'][PDO::MYSQL_ATTR_INIT_COMMAND] = 'SET SESSION TRANSACTION READ ONLY';
    config(['database.connections.prod_ro' => $prod]);
    unset($prod);

    // ---------- nạp model Posting* trỏ posting_cfg (trước autoload) ----------
    foreach (['PostingDocType', 'PostingGroup', 'PostingLine', 'PostingConfigHistory', 'PostingShadowLog'] as $cls) {
        $fqn = 'Modules\\Finance\\Entities\\Posting\\' . $cls;
        if (class_exists($fqn, false)) {
            throw new RuntimeException("$fqn đã được nạp trước — không thể ép kết nối posting_cfg, dừng.");
        }
        $src = file_get_contents($opt['api'] . '/Modules/Finance/Entities/Posting/' . $cls . '.php');
        $src = preg_replace('/^<\?php/', '', $src);
        $src = preg_replace('/^(class\s+' . $cls . '\b[^{]*\{)/m', "$1\n    protected \$connection = 'posting_cfg';\n", $src, 1, $n);
        if ($n !== 1) {
            throw new RuntimeException("Không vá được $cls");
        }
        eval($src);
    }

    // ---------- guard + nhật ký câu lệnh ----------
    $stat = ['prod_ro' => [], 'posting_cfg' => [], 'other' => [], 'blocked' => []];
    $samples = [];
    $leaks = [];
    $isRead = 'shadow_is_read_statement';
    $mkGuard = function (string $name) use (&$stat, &$samples, $isRead) {
        return function ($query) use ($name, &$stat, &$samples, $isRead) {
            $sql = is_string($query) ? $query : (string) $query;
            preg_match('/^\s*\(?\s*(\w+)/', $sql, $m);
            $verb = strtolower($m[1] ?? '?');
            $stat[$name][$verb] = ($stat[$name][$verb] ?? 0) + 1;
            if (count($samples) < 60 && $name === 'prod_ro') {
                $samples[] = mb_substr($sql, 0, 300);
            }
            if (!$isRead($sql)) {
                $stat['blocked'][] = "[$name] " . mb_substr($sql, 0, 300);
                throw new ShadowWriteBlocked("[$name] chặn câu không phải đọc: " . mb_substr($sql, 0, 300));
            }
        };
    };
    $prodConn = DB::connection('prod_ro');
    $prodConn->beforeExecuting($mkGuard('prod_ro'));
    $cfgDb = DB::connection('posting_cfg');
    $cfgDb->beforeExecuting($mkGuard('posting_cfg'));
    DB::listen(function ($q) use (&$stat, &$leaks) {
        if (in_array($q->connectionName, ['prod_ro', 'posting_cfg'], true)) {
            if ($q->connectionName === 'posting_cfg' && !preg_match('/`?posting_(doc_types|groups|lines)`?|^SELECT DATABASE\(\) db$/i', $q->sql)) {
                $leaks[] = 'posting_cfg: ' . mb_substr($q->sql, 0, 200);
            }
            return;
        }
        $stat['other'][$q->connectionName] = ($stat['other'][$q->connectionName] ?? 0) + 1;
        $leaks[] = $q->connectionName . ': ' . mb_substr($q->sql, 0, 200);
    });
    config(['database.default' => 'prod_ro']);
    DB::setDefaultConnection('prod_ro');

    $ro = (array) $prodConn->selectOne('SELECT DATABASE() db, @@session.transaction_read_only ro, @@version v');
    if ((int) $ro['ro'] !== 1) {
        throw new RuntimeException('Phiên prod_ro KHÔNG ở chế độ read-only — dừng.');
    }
    $cfgInfo = (array) $cfgDb->selectOne('SELECT DATABASE() db');
    echo "prod_ro → db={$ro['db']} read_only={$ro['ro']} mysql={$ro['v']} | posting_cfg → db={$cfgInfo['db']}\n";
    if ($opt['target'] === 'prod' && $ro['db'] !== 'hrm_erp_gop') {
        throw new RuntimeException('prod_ro không trỏ hrm_erp_gop');
    }
    if ($opt['selftest']) {
        // Chỉ cho phép trên local: chứng minh guard chặn câu ghi TRƯỚC khi gửi xuống DB.
        if ($opt['target'] !== 'local') {
            throw new RuntimeException('--selftest chỉ dùng với --target=local');
        }
        try {
            $prodConn->update('UPDATE product_exports SET id = id WHERE 1 = 0');
            echo "SELFTEST: GUARD KHÔNG CHẶN — LỖI\n";
        } catch (ShadowWriteBlocked $e) {
            echo 'SELFTEST guard OK: ' . $e->getMessage() . "\n";
        }
        try {
            $prodConn->getPdo()->exec('UPDATE product_exports SET id = id WHERE 1 = 0'); // vòng qua guard → MySQL read-only phải từ chối
            echo "SELFTEST: SESSION READ ONLY KHÔNG CHẶN — LỖI\n";
        } catch (Throwable $e) {
            echo 'SELFTEST read-only session OK: ' . mb_substr($e->getMessage(), 0, 160) . "\n";
        }
        try {
            $prodConn->statement('SET SESSION TRANSACTION READ WRITE');
            echo "SELFTEST: GUARD KHÔNG CHẶN SET SESSION TRANSACTION READ WRITE — LỖI\n";
        } catch (ShadowWriteBlocked $e) {
            echo 'SELFTEST guard chặn READ WRITE OK: ' . $e->getMessage() . "\n";
        }
        $ro2 = (array) $prodConn->selectOne('SELECT @@session.transaction_read_only ro');
        echo 'SELFTEST phiên vẫn read_only=' . $ro2['ro'] . "\n";
        if ((int) $ro2['ro'] !== 1) {
            throw new RuntimeException('Phiên mất read-only sau selftest — dừng.');
        }
        $stat['blocked'] = [];
        $stat['prod_ro'] = [];
        $samples = [];
    }

    // ---------- chạy ----------
    $svc = app(Modules\Assign\Services\ProductExportPostingService::class);
    $comparer = new Modules\Finance\Services\Posting\PostingShadowComparer();
    $codeByType = Modules\Assign\Services\ProductExportPostingService::DOC_CODE_BY_TYPE;
    $cfgVersions = $cfgDb->table('posting_doc_types')->pluck('version', 'code')->all();

    $q = Modules\Assign\Entities\Warehouse\ProductExport::query()
        ->whereIn('type', $types)->where('status', 1)->orderBy('type', 'desc')->orderBy('id');
    if ($limit) {
        $q->limit($limit);
    }
    $rows = $q->get(['id', 'code', 'type']);
    echo 'Số phiếu: ' . $rows->count() . "\n";

    $results = [];
    $summary = [];
    $byAccount = [];
    foreach ($types as $t) {
        $summary[$t] = ['count' => 0, 'matched' => 0, 'mismatched' => 0, 'legacy_error' => 0, 'engine_error' => 0, 'empty_both' => 0];
    }

    foreach ($rows as $r) {
        $t = (int) $r->type;
        $code = $codeByType[$t];
        $summary[$t]['count']++;
        $res = ['id' => $r->id, 'code' => $r->code, 'type' => $t];
        $prodConn->beginTransaction();
        try {
            $pxh = Modules\Assign\Entities\Warehouse\ProductExport::find($r->id);
            [$ok, $legacy, $err] = array_pad($svc->getDataProductExportAccounting($pxh), 3, '');
            if (!$ok) {
                $res['status'] = 'legacy_error';
                $res['cause'] = 'legacy lỗi: ' . $err;
                $summary[$t]['legacy_error']++;
            } else {
                $engine = Modules\Finance\Services\Posting\PostingEngine::generate($code, $pxh);
                $cmp = $comparer->compare($legacy, $engine);
                $res['legacy_rows'] = count($legacy);
                $res['engine_rows'] = count($engine);
                $nz = function ($rows) {
                    return count(array_filter($rows, function ($x) {
                        return round((float) ($x['value'] ?? 0)) != 0;
                    }));
                };
                $res['legacy_nonzero_rows'] = $nz($legacy);
                $res['engine_nonzero_rows'] = $nz($engine);
                $res['legacy_balanced'] = $comparer->isBalanced($legacy);
                $res['engine_balanced'] = $comparer->isBalanced($engine);
                if ($cmp['matched']) {
                    $res['status'] = 'matched';
                    $summary[$t]['matched']++;
                    if ($res['legacy_nonzero_rows'] === 0 && $res['engine_nonzero_rows'] === 0) {
                        $summary[$t]['empty_both']++;
                    }
                } else {
                    $res['status'] = 'mismatch';
                    $summary[$t]['mismatched']++;
                    $res['diff'] = $cmp['diff'];
                    $res['cause'] = $classify($legacy, $engine, $cmp['diff']);
                    foreach (['only_in_legacy' => -1, 'only_in_engine' => 1] as $k => $sign) {
                        foreach ($cmp['diff'][$k] as $d) {
                            $acc = ($d['type'] == 1 ? 'Nợ ' : 'Có ') . $d['number'];
                            $byAccount[$acc]['phieu'][$r->id] = 1;
                            $byAccount[$acc]['abs_delta'] = ($byAccount[$acc]['abs_delta'] ?? 0) + abs($d['value']);
                        }
                    }
                    foreach ($cmp['diff']['value_mismatch'] as $d) {
                        $acc = ($d['type'] == 1 ? 'Nợ ' : 'Có ') . $d['number'];
                        $byAccount[$acc]['phieu'][$r->id] = 1;
                        $byAccount[$acc]['abs_delta'] = ($byAccount[$acc]['abs_delta'] ?? 0) + abs($d['value_engine'] - $d['value_legacy']);
                    }
                }
            }
        } catch (ShadowWriteBlocked $e) {
            $prodConn->rollBack();
            throw $e; // dừng toàn bộ
        } catch (Throwable $e) {
            $res['status'] = 'engine_error';
            $res['cause'] = get_class($e) . ': ' . mb_substr($e->getMessage(), 0, 300);
            $summary[$t]['engine_error']++;
        } finally {
            if ($prodConn->transactionLevel() > 0) {
                $prodConn->rollBack();
            }
        }
        if ($stat['blocked']) {
            throw new ShadowWriteBlocked('Có câu ghi bị chặn (có thể bị code nuốt lỗi) ở phiếu #' . $r->id . ': ' . $stat['blocked'][0]);
        }
        $results[] = $res;
        if ($res['status'] !== 'matched') {
            echo "  [{$res['status']}] #{$r->id} {$r->code} (loại $t): " . ($res['cause'] ?? '') . "\n";
        }
    }

    // ---------- tổng ----------
    $top = [];
    foreach ($byAccount as $acc => $v) {
        $top[] = ['account' => $acc, 'phieu' => count($v['phieu']), 'abs_delta' => round($v['abs_delta'])];
    }
    usort($top, function ($a, $b) {
        return [$b['phieu'], $b['abs_delta']] <=> [$a['phieu'], $a['abs_delta']];
    });

    echo "\n== Tổng ==\n";
    foreach ($summary as $t => $s) {
        $pct = $s['count'] ? round(100 * $s['matched'] / $s['count'], 2) : null;
        echo "Loại $t: {$s['count']} phiếu, khớp {$s['matched']}" . ($pct !== null ? " ($pct%)" : '')
            . ", lệch {$s['mismatched']}, legacy lỗi {$s['legacy_error']}, engine lỗi {$s['engine_error']}, 0đ/rỗng cả 2 {$s['empty_both']}\n";
    }
    echo "Top lệch theo TK:\n";
    foreach (array_slice($top, 0, 15) as $x) {
        echo "  {$x['account']}: {$x['phieu']} phiếu, Σ|lệch| {$x['abs_delta']}\n";
    }
    echo "Câu lệnh prod_ro theo loại: " . json_encode($stat['prod_ro']) . "\n";
    echo "Câu lệnh posting_cfg theo loại: " . json_encode($stat['posting_cfg']) . "\n";
    echo "Kết nối khác: " . json_encode($stat['other']) . " | rò rỉ: " . count($leaks) . "\n";

    $stamp = date('Ymd_His');
    $file = rtrim($opt['out'], '/') . "/shadow_prod_{$opt['target']}_{$stamp}" . ($limit ? "_limit{$limit}" : '') . '.json';
    file_put_contents($file, json_encode([
        'run_at' => date('c'),
        'target' => $opt['target'],
        'prod_session' => $ro,
        'posting_cfg_db' => $cfgInfo['db'],
        'posting_cfg_versions' => $cfgVersions,
        'options' => ['limit' => $limit, 'types' => $types],
        'summary' => $summary,
        'top_by_account' => $top,
        'statement_log' => ['prod_ro_by_verb' => $stat['prod_ro'], 'posting_cfg_by_verb' => $stat['posting_cfg'],
            'other_connections' => $stat['other'], 'blocked' => $stat['blocked'], 'leaks' => array_slice($leaks, 0, 200), 'prod_ro_samples' => $samples],
        'results' => $results,
    ], JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE));
    echo "Kết quả: $file\n";
    } finally {
        // Trả kết nối mặc định như cũ + xoá kết nối/cấu hình tạm (mật khẩu prod không nằm lại trong config).
        config(['database.default' => $prevDefault]);
        DB::setDefaultConnection($prevDefault);
        foreach (['prod_ro', 'posting_cfg'] as $tmp) {
            DB::purge($tmp);
            config(["database.connections.$tmp" => null]);
        }
        echo "Đã trả kết nối mặc định về '$prevDefault', purge prod_ro/posting_cfg.\n";
    }
};

$shadowMain();
