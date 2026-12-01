<?php
// Router php -S cho worktree hrm-api/.worktrees/bc-cham-soc-kh: nạp App\ và Modules\ từ WORKTREE (vendor là junction
// về repo chính nên composer autoload mặc định trỏ code repo chính).
$WT = 'D:/CompanyProject/hrm/hrm-api/.worktrees/bc-cham-soc-kh';
require $WT . '/vendor/autoload.php';
spl_autoload_register(function ($class) use ($WT) {
    foreach (['App\\' => $WT . '/app/', 'Modules\\' => $WT . '/Modules/'] as $prefix => $dir) {
        if (strncmp($class, $prefix, strlen($prefix)) === 0) {
            $file = $dir . str_replace('\\', '/', substr($class, strlen($prefix))) . '.php';
            if (is_file($file)) {
                require $file;
                return true;
            }
        }
    }
    return false;
}, true, true);

$_SERVER['SCRIPT_FILENAME'] = $WT . '/public/index.php';
$uri = urldecode(parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH));
if ($uri !== '/' && file_exists($WT . '/public' . $uri)) {
    return false;
}
require $WT . '/public/index.php';
