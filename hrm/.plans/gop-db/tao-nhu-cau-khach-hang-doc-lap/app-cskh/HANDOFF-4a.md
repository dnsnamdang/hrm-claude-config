# Bàn giao — App CSKH trước bán, Đợt 4a (06/12/2026)

## Trạng thái
- **Đợt 4a CODE XONG**, làm lại 100% theo bản vẽ Pen (user 06/12: "Tuân thủ 100% theo thiết kế, xung đột skill/rule thì hỏi").
- **TPE_APP**: nhánh `feature/cskh-truoc-ban` (tách origin/develop f4ec2922), worktree `websites/wt-tao-nhu-cau-doc-lap/tpe-app`, 40 commit, HEAD `8a2ab81e`, **chưa push** (upstream đang trỏ origin/develop ⇒ push phải ghi rõ tên nhánh đích). Test `test/ui/cskh` 229 pass.
- **hrm-api**: nhánh `gop_db-tao-nhu-cau-doc-lap`, worktree `websites/wt-tao-nhu-cau-doc-lap/hrm-api`, 9 commit chưa push (3 của 3b: 219851bda, de013ca33, aca21d21a + 6 của 4a: 20f89a0fd, 82e6f0b8d, 947ba8046, d3a28f846, 559958e06, 70e2f7d96). CustomerCareApp 78 · CustomerDemand 151 pass. `permission:catalog-sync` đã chạy DB local db_gop_6_11.
- Dữ liệu thử [TEST-4a] đã dọn. Migration: không có ở 4a.

## Tài liệu
- Plan: `plan-4a.md` (Task 1–6 lượt 1, Task 8–14 lượt 2 theo bản vẽ, checkpoint cuối).
- Quyết định user: `quyet-dinh-thiet-ke-4a.md` (Câu 1–14 + ngoại lệ A4 giữ Chat + chuông mọi màn).
- Ledger (rulings R1–R11, deferred minors): `ledger-4a.md`. Bảng so bản vẽ ↔ app: `design-gap-4a.md`. Ảnh Pen: `pen-4a/` (INDEX.md).
- API cho app: `../api-app-cskh/api.md`.

## Việc tiếp theo
1. Hỏi push (TPE_APP nhánh mới 40 commit · hrm-api 9 commit) — nêu repo · nhánh · số commit.
2. Viết plan Đợt 4b (Khách hàng CS-30…32 + Chăm sóc CS-40…43): **xuất PNG Pen ngay từ đầu**, đưa ảnh vào brief, so ảnh simulator ↔ Pen trước khi cho qua (memory lam-dung-100-theo-thiet-ke).
3. Đợt 4c Báo giá nhanh (CS-20…28): khối "BÁO GIÁ · N" ở chi tiết nhu cầu (Câu 5), tab Báo giá, dòng Báo giá ở sheet Tạo mới/drawer.

## Cần hỏi / còn tồn
- Câu 7 (menu trái: icon ✎ ô Phân hệ + hình nền vòng tròn) — tạm giữ như app vì "1" của user đến khi chưa có câu hỏi; xác nhận lại.
- Ô Người liên hệ ở form chỉ chọn liên hệ "của tôi" (web tìm SĐT phía máy chủ).
- Form Toyota tải ~6s do vehicle-brands/getAll (sửa trước khi bật cổng Toyota).
- Minor chế độ nhóm: nhóm mặc định có thể là nhóm khoá null; chớp đầu nhóm khi đổi lọc; kéo tải lại về trang 1.
- Ngoài luồng (có sẵn develop): make gen hỏng ở chat_room_page ⇒ app_router.gr.dart chèn tay khối CskhShellRoute (kiểm lại khi gen chạy được); màn chọn phân hệ xô lệch khi dòng TPE SMART AGENT hiện trễ; filter_sheet chung tràn 0.72px khi vuốt đóng; tên phường " Kênh Dương" có dấu cách đầu.

## Chạy kiểm
- API: `cd wt-tao-nhu-cau-doc-lap/hrm-api && CUSTOMER_DEMAND_FORM=tpe|toyota PHP_CLI_SERVER_WORKERS=4 php -d error_reporting=0 -S 127.0.0.1:8091 -t public server.php`
- App: `cd wt-tao-nhu-cau-doc-lap/tpe-app/app && ~/fvm/versions/3.41.7/bin/flutter run --debug -t lib/main.dart --flavor tpeLocal --dart-define=FLAVOR=tpeLocal --dart-define=APP_API_BASE_URL=http://127.0.0.1:8091/api/ -d <UDID>` (máy ảo dùng chung — hỏi trước nếu đang có app khác chạy).
- JWT test: tinker `auth("api")->login(App\Models\TpEmployee::where("email","namdangit@gmail.com")->firstOrFail())`.
