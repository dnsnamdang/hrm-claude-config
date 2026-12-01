<?php
// Chạy artisan bằng code của worktree bc-cham-soc-kh (prepend autoload App\ + Modules\ từ worktree).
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
chdir($WT);
$_SERVER['argv'][0] = $WT . '/artisan';
require $WT . '/artisan';
