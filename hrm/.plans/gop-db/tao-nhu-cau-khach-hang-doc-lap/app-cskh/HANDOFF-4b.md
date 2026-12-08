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

## Chuẩn bị deploy phần nhu cầu (07/12 tối — user: "làm các đầu việc để deploy phần nhu cầu trước")
- 3 worktree ĐANG MERGE DỞ, CHƯA COMMIT (`merge --no-commit`): api + client ← origin/gop_db, tpe-app ← origin/develop. Xung đột `.env.example` + `quotations/_id/edit.vue` đã gộp giữ cả 2 bên, đã `git add`. Huỷ: `git merge --abort`.
- Test sau merge: CustomerDemand 151/151; CustomerCareApp 86/96 (10 ca báo giá hỏng, log báo thiếu cột `quotations.is_principle` ở db_gop_6_11 ⇒ cần migration 2026_12_03_200003); ServiceDemand 41/47 (6 ca lỗi fixture tạo role không company_id, file test giống gop_db); app test/ui 1978 đạt, 7 hỏng đều ở chat (nhánh không sửa file chat).
- Chờ user: chạy migration is_principle vào DB local · ẩn tab Báo giá (sửa ModuleShell chung) · phân hệ hiện ở flavor nào (đổi T15).
- Còn: kiểm web bằng trình duyệt + e2e, kiểm máy ảo sau merge, commit/push/merge gop_db, deploy, nhập Nguồn KH.

### Cập nhật 07/12 ~21:20
- User chốt: chạy migration is_principle vào db_gop_6_11 (ĐÃ CHẠY, CustomerCareApp 96/96) · GIỮ tab Báo giá, bấm báo "Đang phát triển" (ĐÃ SỬA cskh_shell_tabs.dart) · phân hệ CSKH chỉ hiện bản app TPE (ĐÃ SỬA: `Flavor.hasCskh`, module_switcher.dart; thay T15 với công ty khác).
- Web sau merge: e2e create 8/8, care 10/10, demand-quotation 4/4 (sửa spec: nút Lập báo giá nay trong ⋮), quotation-principle 7/8 (NT-07 lệch ô Giai đoạn dự án, không do nhánh này).
- App sau merge: test/ui 1982 đạt, 7 hỏng ở chat (file giống develop). Máy ảo Android (AVD cskh_api35, tài khoản e2e_assign): 4 tab, tạo nhu cầu, chi tiết, ghi chăm sóc, mở sửa — đạt, DB đúng. Dữ liệu thử đã xoá. iOS chưa thử (máy không còn runtime).
- LỖI TÌM THẤY, CHƯA SỬA (chờ user): cổng TPE + KH cá nhân ⇒ `customer_contact_phone` = null (`CustomerDemandWriteService::variantValues` chỉ lấy theo người liên hệ) ⇒ không nút gọi, tiêu đề nhắc không SĐT, không vào danh bạ; trái `muc-do-uu-tien-cham-soc/design.md` dòng 31.
- 3 repo vẫn merge dở CHƯA COMMIT (+ 6 file sửa app). Còn: sửa lỗi trên → commit → push → merge gop_db/develop → deploy (hỏi từng bước).
- ĐÃ SỬA (user cho, 07/12): SĐT KH cá nhân cổng TPE — `CustomerDemandWriteService::individualPhone` (lấy số đầu trong customers.mobile) + test; CustomerDemand 152/152, CustomerCareApp 96/96. Chưa commit. Lưu ý báo user: API nhu cầu không che SĐT, ai có quyền xem nhu cầu đều thấy số (giống Toyota / người liên hệ KH tổ chức), khác luật che SĐT KH cá nhân ở màn Khách hàng.
- 07/12 tối: ĐÃ COMMIT + PUSH + vào nhánh chung: hrm-api gop_db 928d7ee1a · hrm-client gop_db e4af03631 · TPE_APP develop 1991006f (nhánh riêng cùng commit). CHƯA deploy đâu.
- Tồn bảo mật (chờ user cho sửa): `GET customer-demands/{id}/histories` (có từ #11386) và đường Nhật ký hệ thống cho nhu cầu cần kiểm phạm vi xem — ghi chú sửa có thể chứa SĐT "cũ → mới".
- Bản dev hrm_crm đang ở api ec4fbccde · client aac862b1b (04/12): deploy dev sẽ kéo 173 + 96 commit, 16 migration (7 của nhu cầu + 5 họp trực tuyến + 3 HĐNT + 1 bỏ FK inventory), client phải cài thêm thư viện (package.json đổi).
- 07/12 đêm: vá lịch sử nhu cầu (hrm-api a778facad, đã vào gop_db). ĐÃ DEPLOY DEV hrm_crm (https://hrm-crm.eteksofts.com): api a778facad · client e4af03631, đủ 16 migration, catalog-sync, yarn install (konva), build 0. PROD TPE CHƯA deploy.
- 07/12 22:26 ĐÃ DEPLOY PROD TPE (user: "deploy prod luôn"): api a778facad · client e4af03631, 7 migration nhu cầu, site 200. Còn tay: cấp 3 quyền presale.* mới, nhập Nguồn KH (đang 0 dòng ⇒ chưa tạo được nhu cầu), rà mức ưu tiên. App CHƯA build (develop 1991006f) — sang nhánh tpe + build store hỏi user.
- 07/12: phiếu deploy cho IT: HRM/docs/deploy-prod/2026-12-07-nhu-cau-khach-hang.md
