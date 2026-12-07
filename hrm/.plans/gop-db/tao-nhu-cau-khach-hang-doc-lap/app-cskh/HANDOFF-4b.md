# Bàn giao — App CSKH trước bán, Đợt 4b (07/12/2026)

## Trạng thái
- **Đợt 4b CODE XONG** (Khách hàng CS-30/30b/31/31b/32 + Chăm sóc CS-40/41/42/43 + Hoàn thành chăm sóc ở Tổng quan + mục Khách hàng ở menu trái).
- **TPE_APP** `feature/cskh-truoc-ban` (worktree `wt-tao-nhu-cau-doc-lap/tpe-app`): 19 commit mới trên 8a2ab81e, HEAD `5af2e5ac`, **ĐÃ PUSH 07/12**. Test cskh + my_todo + user_role_menu 458 pass; analyze 0 lỗi/cảnh báo mới.
- **hrm-api** `gop_db-tao-nhu-cau-doc-lap`: 1 commit `9a37a3554` (Q1–Q3), **ĐÃ PUSH 07/12**. Không migration. CustomerCareApp 85 + CustomerDemand 151 pass.
- Kiểm máy ảo cổng TPE (namdangit): CS-40/41, CS-12 + CS-42/43, Tổng quan → tab KH lọc nhanh, CS-30b, CS-31 + sheet liên hệ, CS-32 — đạt, DB đúng. **Cổng Toyota chưa kiểm trên máy ảo.**

## Dữ liệu thử [TEST-4b] — ĐÃ DỌN 07/12
Đã xoá: 3 nhu cầu 8917–8919 + 4 nhắc + 2 lịch sử chăm sóc + 3 dòng lịch sử nhu cầu + danh bạ 1119 + người liên hệ 355397 + nguồn KH 2118. App + API :8091 đã dừng.

## Tài liệu
plan-4b.md · quyet-dinh-thiet-ke-4b.md (Q1–Q8) · ledger-4b.md (rulings R1–R10, minors) · ảnh Pen pen-4b/ (CS-00b đã sửa: icon/vân CSKH + mục Khách hàng).

## Còn mở (hỏi user)
1. R10: chi tiết nhu cầu không tự tải lại sau lỗi 403 khi Ghi chăm sóc (1 dòng).
2. BE thiếu cho đúng Pen: badge mức ở khối "KD khác đang đăng ký"; email người liên hệ; nguồn báo giá "Tự nhập"; SĐT liên hệ ở thẻ KH tổ chức (nút ☎); `care_contact_method` cho nhắc (app đang suy từ tiêu đề); `customer_demand_id` ở nhắc trong Danh bạ; my_quotations giới hạn 20.
3. Nút CSKH là bản sao thứ 3 của PrimaryButton — gom cần thêm tham số vào widget chung.
4. F1 đã sửa widget chung `module_switcher.dart` (sheet Chuyển phân hệ cho cuộn).
5. Pen ghi "5 lần" có tính dòng Hệ thống — app không tính (R7).

## Việc tiếp
Push (TPE_APP 19 commit · hrm-api 1 commit) → kiểm Toyota → plan 4c Báo giá nhanh (CS-20…28).

## Bổ sung 07/12 (A + B1–B6) — CODE XONG, ĐÃ PUSH 07/12
- hrm-api `a0ee918cd` (B1–B6; CustomerCareApp 96 + CustomerDemand 151 pass). TPE_APP 5 commit tới `2974581f` (A1 + dùng trường mới; 469 test pass).
- Kiểm máy ảo TPE đạt (☎ thẻ KH tổ chức, badge COLD khối KD khác, CS-31b khoá, 403 tự tải lại). Dữ liệu thử đã dọn. Mục "Còn mở" 1–2 ở trên đã xử lý (trừ: nút CSKH bản sao 3, Toyota chưa kiểm máy ảo).

## Phiên mới (07/12 cuối ngày)
- Code: cả 3 repo sạch, đã push hết (TPE_APP 2974581f · hrm-api a0ee918cd · hrm-client 36fab25cf), chưa merge gop_db/develop.
- Việc đang dở: **plan-4c.md** — đang hỏi tồn Q1 (khoá Đơn giá như web), còn Q2 (ẩn Giảm giá khi không quyền), Q3 (câu gửi duyệt cấp 1 tự duyệt / cấp 3). Hỏi lần lượt, chưa code.
- Còn: kiểm cổng Toyota trên máy ảo (Đợt 4a/4b).
