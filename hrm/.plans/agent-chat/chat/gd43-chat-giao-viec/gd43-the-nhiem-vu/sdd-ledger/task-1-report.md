# Task 1 report — Báo cáo ngày: % là tiến độ tổng

## Đã làm
- `TaskService::saveDailyReport`: bỏ kiểm tổng ≤100; thay bằng kiểm 0–100 mỗi lần (lỗi vào `data.errors`); `hours`/`note` chỉ ghi khi key có trong log ⇒ vắng mặt thì giữ giá trị cũ của dòng hôm nay.
- `formatDailyReportTask`: `total_progress_pct` = `progress_pct` của log có `report_date` lớn nhất.
- FE `daily-report.vue`: bỏ kiểm cộng dồn + câu "Tổng tiến độ vượt 100%…"; giữ kiểm 0–100 (toast đổi câu cho khớp).
- Test mới `Modules/Assign/Tests/Feature/Task/DailyReportProgressTest.php` (5 ca).

## TDD
- RED (code cũ): 4/5 fail — "Tổng tiến độ vượt 100% (hiện tại: 60%, nhập thêm: 70%)", tăng/giảm đều bị chặn; hours bị ghi đè về 0.00; total_progress_pct ca đầu null do fixture thiếu (task phải IN_PROGRESS + rule hằng ngày, đã bổ sung fixture). Ca "101 bị từ chối" xanh sẵn vì code cũ cũng từ chối.
- GREEN: `php -d memory_limit=2G vendor/bin/phpunit Modules/Assign/Tests/Feature/Task/DailyReportProgressTest.php` ⇒ OK (5 tests, 18 assertions).
- Toàn `Modules/Assign/Tests/Feature/Task` ⇒ OK (107 tests, 967 assertions) (gồm TaskV2ApiTest).

## Chưa làm
- Kiểm Playwright màn `/assign/tasks/daily-report` (ngoài phạm vi, controller làm).

## Lưu ý
- Dòng mới tạo mà không gửi `hours`: cột lấy mặc định DB (test chưa khẳng định giá trị; ca có sẵn dòng đã kiểm giữ nguyên).
- Message lỗi 0–100 là câu mới ở BE; FE chặn trước nên hiếm khi tới BE.
