# STATUS.md — Phần GỘP DATABASE (nhánh `gop_db`)

> File này chỉ theo dõi các feature làm trên nhánh `gop_db` (hoặc nhánh checkout ra từ `gop_db`).
> Feature trên nhánh khác → ghi ở `.plans/STATUS.md`.

## ⚠️ Nền tảng — đọc TRƯỚC khi làm việc trên nhánh `gop_db`

**`.plans/gop-db/design.md`** — nhánh `gop_db` (cả 2 repo) gộp DB ERP + HRM thành DB duy nhất `local_hrm_erp`.
Ảnh hưởng tới MỌI feature làm trên nhánh này: bảng trùng tên ưu tiên bản ERP (bản HRM đổi tên `hrm_*`, 24 bảng),
`roles`/`permissions`/`files`/`groups` là của **ERP** — dữ liệu HRM nằm ở `hrm_*`;
riêng **`employees` + `employee_infos` đã gộp chung từ 2026-08-03** → `auth()->user()->id` là id nhân viên
duy nhất, `hrm_employees` là bảng cũ bỏ đi (xem mục 0b của design.md);
`mysql2` vẫn trỏ DB ERP CŨ (nguồn bug id lệch); kèm 7 gotcha bắt buộc biết khi port màn ERP → HRM.
Việc gộp DB **không có migration trong repo** → không tái tạo được từ code, phải xin dump.

**Quy tắc bắt buộc (chi tiết ở `CLAUDE.md` mục "Phần GỘP DATABASE"):**
- Nhận biết bằng **nhánh git đang đứng**, không đoán theo tên feature: đang ở `gop_db` hoặc nhánh checkout ra từ `gop_db` → áp dụng quy tắc này
- Tài liệu: feature làm trên nhánh đó nằm trong **`.plans/gop-db/[feature]/`**, spec chi tiết ở `docs/superpowers/specs/gop-db/`
- Code: chỉ làm **trên nhánh `gop_db`** hoặc nhánh **checkout ra từ `gop_db`**, merge trả về `gop_db`
- KHÔNG dùng `mysql2` / `DB_CONNECTION_SECOND` cho tính năng mới

## #272 (ISS-202612-0170) Tất cả màn danh sách hiện hết dữ liệu, cột ghi chú có "Xem thêm" — ĐÃ PUSH gop_db client `c2c22d37d`, CHƯA deploy, chưa kiểm "Xem thêm" trên trình duyệt (2026-12-11, @khoipv) → [plan](272-danh-sach-hien-het/plan.md)

## Mẫu in HĐ bán chuyển sang "Quản lý mẫu in (mới)" — CODE + TEST XONG (12/12) nhánh `feat/mau-in-hd-ban-sang-mau-in-moi` (hrm-api), CHƯA commit; 4 biến người ký/duyệt ở worktree `gop_db` chờ user đẩy trước (2026-12-12, @junfoke) → [plan](mau-in-hd-ban-sang-mau-in-moi/plan.md)

## ISS-202612-0216→0226 Cây quyền Kho (tách quyền phiếu nhập/xuất kho, thêm mức PB/BP VC · kiểm kê · điều chuyển vị trí) — ĐÃ PUSH gop_db api `46d6a7e83` / client `09883420d` / ERP `88fc9d87f3`, prod đã chạy build_tpe.sh + grant (2026-12-12, @junfoke) → [plan](iss-202612-0216-cay-quyen-kho/plan.md)

## Việc ngày 12/12 — SL thập phân 2 số lẻ 10 phiếu Yêu cầu › Hàng hóa ĐÃ PUSH gop_db (api `5af9196ea`, client `8bc27af69`); bản sửa so tồn YC xuất tách/ghép phía API CHƯA push (2026-12-12, @junfoke) → [plan](ho-tro-van-hanh/plan.md)

## Việc ngày 11/12 — ĐÃ PUSH gop_db (2026-12-11, @junfoke) → [plan](ho-tro-van-hanh/plan.md)
Fix phản hồi QA #12600 #12619–#12622 #12632 #12639 #12641 #12642 (api `683db043a`, client `9dc4a242d`); #12657 công nợ đầu kỳ (api `03f1efff0`, client `b44981c8b`); mẫu in HĐ bán VAT sau Thành tiền + BBGN phần thanh toán (api `49a97fca7`, client `62fac17f1`, cần `migrate`); ĐM công đi lại tải nhanh + Xuất Excel; lọc DS báo giá theo hàng / dịch vụ; cột ĐMGG HĐ bán; sao chép báo giá gắn nhầm con; ERP BC hàng theo hãng SX tính phiếu 21/22 (`3f8f122334`).

## YCXH xuất mượn (loại 3) duyệt TP → BGĐ → KT như ERP — ĐÃ PUSH gop_db (api `eb00f7481`, client `d83a449f3`), prod PYCXH-50167 trả về 10; CHƯA deploy (cần catalog-sync + approval-inbox:backfill product_export_request + gán quyền) (2026-12-11, @nguyentrancu97) → [plan](../ycxh-xuat-muon-duyet-tp-bgd/plan.md)

## PXH đồng bộ ERP: updateHandoverDate + PYCCH→4 xuất thẳng loại 7; PXH xuất thẳng chỉ lấy need_export=1 — ĐÃ PUSH gop_db (api `d198a5c9e`, `9b11f3c98`), ✓bù prod 21 HĐ; CHƯA deploy (2026-12-11, @nguyentrancu97) → [plan](../pxh-dong-bo-erp/plan.md)

## BC doanh số theo NVKD tính cả HĐ HRM — ĐÃ PUSH gop_db (api `dd8ae56bf`), ERP chưa sửa; CHƯA deploy (2026-12-11, @nguyentrancu97) → [plan](../bc-doanh-so-nvkd/plan.md)

## BC kinh doanh bổ sung nguồn HĐ HRM (11 BC thiếu, 6 đợt) — Q1–Q3 ĐÃ CHỐT; đợt 1 (công nợ: migration 2 cột ngày + hook PXH 20/21 + 3 BC) · đợt 2 (so sánh bán hàng) · đợt 3 (CSKH) · đợt 4 (thị trường theo hàng hóa) · đợt 5 (chi phí vận chuyển) — ĐÃ PUSH gop_db (api `2dbefc683`→`e27aaad77` 5 commit; client `915346664` đợt 2+5), CHƯA deploy (cần migrate `2026_12_12_000001`); còn 1e bù prod 2 cột ngày (chờ lệnh), đợt 6 chờ luồng quyết toán HRM (2026-12-12, @nguyentrancu97) → [plan](../bc-kinh-doanh-bo-sung-hd-hrm/plan.md)

## BGDV ô Người liên hệ y hệt ERP (gõ đúng SĐT, khách cá nhân khoá) + thêm nhanh KH trong popup chọn KH (form mặc định Doanh nghiệp như ERP) — ĐÃ PUSH gop_db (client `720e9b4fb`), CHƯA deploy (2026-12-12, @nguyentrancu97) → [plan](wr-service-quotation/plan.md)

## Quyền "Xem danh mục công ty" có phạm vi Công ty / Tổng công ty (sửa lỗi Toyota tạo công ty xong không thấy) — HOÀN THÀNH: ĐÃ PUSH gop_db (api `6d9dd0a7b`, client `a0e0b3b1b`), ĐÃ DEPLOY Toyota 11/12, đã cấp mã Tổng công ty cho TSLC_Admin; + tạo công ty mới tự tạo vai trò `<MÃ>_Admin` (quyền của người tạo) và gán người tạo — api `398c467a6`; + công ty mới mặc định tắt Tổng công ty (vai trò Admin hạ 4→3) api `581a4ca89`, đã hạ 80 quyền TSH_Admin; ĐÃ DEPLOY Toyota 11/12 (2026-12-11, @cuong61n) → [plan](tao-cong-ty-khong-hien-danh-sach/plan.md)

## Chat #187: Lọc Ảnh / Tệp / Link theo người gửi + ngày gửi từ – đến — HOÀN THÀNH code + test (BE 21/21, e2e web 3002, app 21/21 + simulator), CHƯA commit/push, chờ user (2026-12-11, @cuong61n) → [plan](187-loc-tai-nguyen-nguoi-gui-ngay/plan.md)

## Chat #185: Giải tán nhóm (xoá hẳn) khi chưa có nhiệm vụ / vấn đề / cuộc họp — HOÀN THÀNH code + test (BE 7 test, e2e web 3002, app unit 14/14 + simulator), CHƯA commit/push, chờ user (2026-12-11, @cuong61n) → [plan](185-giai-tan-nhom/plan.md)

## Chat #134: Cài đặt nhóm "Thông báo thành viên rời nhóm chỉ Quản lý thấy" — HOÀN THÀNH code + test (BE 5 test, e2e web 3002, app unit + simulator), CHƯA commit/push, chờ user (2026-12-11, @cuong61n) → [plan](134-tin-roi-nhom-chi-quan-ly/plan.md)

## Chat #119: SĐT trong tin bấm được để gọi / nhắn + gửi nhanh ra danh thiếp + nút thẻ có 2 lựa chọn — HOÀN THÀNH code + test (web 3002, simulator iPhone 15), CHƯA commit/push, chờ user (2026-12-11, @cuong61n) → [plan](119-chat-sdt-bam-goi/plan.md)

## Redmine 1012 (33 vé fix-bug-dao-tao-danh-gia) — ĐÃ PUSH gop_db (api `947ba3bae`, `3d19d054c`, `c3ee79128`; client `284d72db3`), Redmine chờ test; CHƯA deploy (cần migration `2026_12_10_000001` + catalog-sync) (2026-12-10, @nguyentrancu97) → [plan](../redmine-1012/plan.md)

## Port Phiếu xác nhận bảo hành (TPE.PXNBH) — ĐÃ PUSH gop_db (api `3ab831112`, client `9e5ce8377`), CHƯA deploy/catalog-sync (2026-12-10, @nguyentrancu97) → [plan](phieu-xac-nhan-bao-hanh/plan.md)

## PXK chọn vị trí/lô đợt 3–4: SL nhỏ hơn đề nghị tự thêm dòng + xoá từng phiếu đi lấy hàng — ĐÃ PUSH gop_db (client `72242f0dc`, `5e0d54e4a`), CHƯA kiểm màn Sửa/Xuất lại (2026-12-10, @nguyentrancu97) → [plan](../pxk-chon-vi-tri-lo/plan.md)

## Phiếu nhập hàng chọn kho kế toán dòng đầu áp tất cả dòng (theo ERP b35bbf012d) — ĐÃ PUSH gop_db (client `b0210ebea`), CHƯA deploy (2026-12-11, @nguyentrancu97) → [plan](pnk-kho-ke-toan-ap-tat-ca/plan.md)

## HĐ bán HRM "Cập nhật file" khi HĐ đã qua Đang tạo (theo ERP updateFile) — ĐÃ PUSH gop_db (api `35cb16a59`, client `cc38bb2d0`), CHƯA deploy (2026-12-10, @nguyentrancu97) → [plan](hd-cap-nhat-file/plan.md)

## Phiếu YC ĐCCN NCC chọn được HĐ mua dịch vụ (ERP + HRM) — ĐÃ PUSH gop_db (ERP `bdb68bcb28`, api `710d5f25f`), CHƯA deploy (2026-12-10, @nguyentrancu97) → [plan](dcCN-ncc-hd-mua-dich-vu/plan.md)

## PXK màn Sửa thêm nút "In dự kiến" theo ERP printExpect — ĐÃ PUSH gop_db (api `8566f0601`, client `d6ae98066`), ĐÃ DEPLOY prod (bản build 13:52) (2026-12-10, @nguyentrancu97) → [plan](pxk-in-du-kien/plan.md)

## YCXH chặn lưu khi kho không đủ tồn — mọi loại theo ERP (20/21 như 14, 22 như 15) — ĐÃ PUSH gop_db (api `7dab3f885`, client `5d54be3f9`), CHƯA deploy; e2e spec chưa commit (repo e2e không có remote) (2026-12-10, @nguyentrancu97) → [plan](ycxh-chan-luu-thieu-ton/plan.md)

## Gộp mã quyền "theo nhân viên" vào mã chính 2 BC BH-SC-BD (đủ 4 mức) — ĐÃ PUSH gop_db api `6ef94abeb` / client `b3bbb2461` / ERP `ad31117dfe` (2026-12-10, @junfoke) → [plan](bao-cao-lam-dich-vu-bh-sc-bd/plan.md)
Deploy: `php artisan migrate` (chuyển lượt gán vai trò) + `permission:catalog-sync`.

## Địa chỉ công ty: HRM chọn Đường phố từ DM như ERP, ERP đọc thẳng `companies.address` — ĐÃ PUSH gop_db (2026-12-10, @junfoke) → [plan](ho-tro-van-hanh/plan.md)
Đã sửa SQL prod địa chỉ HĐ SG 13 / HP 2 / Vinh 5. Còn công ty 5, 6, 7 chờ user.

## Chuyển 5 danh mục Vận chuyển – Bốc xếp ERP → HRM — ĐÃ ĐẨY nhánh `feat/chuyen-danh-muc-van-chuyen` (api d6bf9f17e, client 359c6c48c) → ĐÃ MERGE + PUSH gop_db (api e178af10e, client 787690c94) (2026-12-09, @junfoke) → [design](chuyen-danh-muc-van-chuyen/design.md) · [plan](chuyen-danh-muc-van-chuyen/plan.md)
Gồm Điểm đầu, Tuyến đường, Công thức VC, Công thức VC khác, Giá bốc xếp; 5 cặp mã `master_data.*.view/.manage` mới (khuôn 2c); 4 đợt, ERP KHÔNG sửa/chặn; lên prod cả gói khi user bảo. Spec `docs/superpowers/specs/gop-db/2026-12-09-chuyen-danh-muc-van-chuyen-design.md`.
⚠️ GOTCHA: lưu Công thức VC không được đụng dòng chi phí theo tuyến (2.632/2.639 dòng mồ côi nhưng hợp đồng VC ERP vẫn đọc, tra không lọc công thức ⇒ giữ cả id).

## Phiếu + lô / tồn theo CÔNG TY ĐANG THAO TÁC ở ~12 màn chuyển đổi (huỷ giữ, gia hạn / điều chuyển giữ, nhập thẳng, PNK, điều chuyển, chuyến xe…) — ĐÃ PUSH gop_db `4d34edfcf` + develop `9984f8888` (2026-12-09, @junfoke) → [plan](ho-tro-van-hanh/plan.md)
Kèm sửa Phiếu điều chuyển hàng sửa rồi hạch toán theo dòng cũ (gop_db `dbe1daefe`, develop `9339dc42a`). Chỉ đúng từ phiếu mới.

## Import hồ sơ nhân sự số lượng lớn (200 người 28,9s → 3,6s; 1.000 người 20,8s dưới giới hạn prod) + sửa ngày thân nhân mất, `dd()`, lỗi lặp — ĐÃ DEPLOY PROD TPE + Toyota gop_db API `f53f9a2e7` (đối chứng 15 tình huống, e2e 7/7) (2026-12-11, @cuong61n) → [plan](import-hsns-so-luong-lon/plan.md)

## #297 (ISS-202612-0195) Danh mục KH: chọn NV phụ trách đại lý không thấy NV HP, SG (chỉ nạp 100 NV đầu ABC) → tìm server-side — ĐÃ DEPLOY PROD gop_db client `c97e0f261` / API `83bbb3899` (2026-12-10, @cuong61n) → [plan](issue-297-nv-phu-trach-dai-ly/plan.md)

## #226 (ISS-202612-0124) Mẫu in báo giá: SĐT + Email kinh doanh dưới chữ ký như ERP — ĐÃ DEPLOY PROD gop_db client `f01749db7` (2026-12-09, @cuong61n) → [plan](hrm-issue-226-mau-in-bao-gia-sdt/plan.md)

## #235 (ISS-202612-0133) Chiết khấu gói bảo dưỡng không lấy theo quy chế — ĐÃ DEPLOY PROD gop_db client `55d9ca235`, e2e 7/7 (2026-12-09, @cuong61n) → [plan](hrm-issue-235-chiet-khau-thiet-bi-bao-duong/plan.md)

## #198 (ISS-202612-0096) Báo giá: cho sửa Tỷ giá (chỉ đổi số quy VNĐ như ERP) + GG % theo giá ERP mới — ĐÃ DEPLOY PROD gop_db API `de7494d59` / client `420f2e34c` (2026-12-09, @cuong61n) → [plan](hrm-issue-198-sua-ty-gia-bao-gia/plan.md)

## #237 (ISS-202612-0135) Trung tâm phê duyệt không hiện ĐNXK chờ duyệt cho thủ kho — ĐÃ DEPLOY PROD gop_db `f94578b5f` (2026-12-09, @cuong61n) → [plan](hrm-issue-237-ttpd-thieu-dnxk-cho-thu-kho/plan.md)
Definition ĐNXK còn đòi mã Kế toán kho dù route Lập PXK đã bỏ ⇒ sửa: mọi thủ kho của kho, mọi công ty; backfill + verify prod 0 chênh lệch.

## Chuyển cổng Toyota Sông Lam từ `tpe` sang `gop_db` — ĐÃ CHẠY PROD (2026-12-09, @cuong61n) → [plan](toyota-len-gop-db/plan.md)
API `b66e2d461` / client `4a9987c25`, dừng cổng ~7 phút; nâng DB + quyền + menu khớp diễn tập; dò 43 màn web thật 0 lỗi. Backup `hrm_toyota_tpe_bk_20261208`. Lệnh + skill dùng lại cho công ty khác: `gopdb-nang-cap-cong-ty`. Còn: theo dõi sáng 09/12.

## Hủy duyệt HĐ khi chưa phát sinh chứng từ — mọi loại HĐ, theo ERP — ĐANG LÀM, CHƯA commit (3 file hrm-api; test cũ `test_cancel_or_close_root_blocked_when_effective_annex` đang đỏ) (2026-12-09, @nguyentrancu97) → [plan](huy-duyet-hop-dong-theo-erp/plan.md)

## Bộ nút hành động màn danh sách HĐ theo loại (HĐ bán + HĐ dịch vụ WR) — ĐÃ PUSH gop_db (api `497c154b8` + `1e33b83aa`, client `e99195b45`), CHƯA deploy (2026-12-09, @nguyentrancu97) → [plan](../contract-list-actions/plan.md)

## Ô chọn mẫu in HĐ bán chỉ hiện tên (bỏ mã) — ĐÃ PUSH gop_db (client `b5f319d74`), CHƯA deploy (2026-12-09, @nguyentrancu97) → [plan](mau-in-hd-chi-hien-ten/plan.md)

## YCXBHM: ô lọc "Mã hợp đồng" tìm cả HĐ HRM — ĐÃ PUSH gop_db (api `805d1afa6`), CHƯA deploy (2026-12-09, @nguyentrancu97) → [plan](ycxbhm-loc-ma-hd-hrm/plan.md)

## HĐ tab Đính kèm hiện cả file nộp ở các bước luồng (KH ký / bảo lãnh / ngày mốc) — ĐÃ PUSH gop_db (client `515f0fec3`), CHƯA deploy (2026-12-09, @nguyentrancu97) → [plan](hd-tab-dinh-kem-file-luong/plan.md)

## Mã khách hàng "Mã - Tên" ở luồng xuất hàng + xuất bán hàng mượn — ĐÃ PUSH gop_db (api `27fccaab0`, client `5b1c77d87`), CHƯA deploy (2026-12-09, @nguyentrancu97) → [plan](ma-khach-hang-luong-xuat/plan.md)

## Luồng xuất hàng (PXK, PXH): Thông tin chung / Vận chuyển / Bốc xếp chia tab như ERP — ĐÃ BỎ (user chốt 09/12): trùng việc dnsnamdang đã push gop_db 09/12 (client 83cf2bec5, 6a581e6bc; api 456f0fc24, 4259d4a9b) (2026-12-09, @nguyentrancu97) → [plan](xuat-hang-tab-nhu-erp/plan.md)

## YCXH: thêm loại 22 chọn HĐ HRM để xuất khuyến mại ở màn tạo — ĐÃ PUSH gop_db (api `9491e9709`, client `35c77b6d9`), CHƯA deploy (2026-12-08, @nguyentrancu97) → [plan](ycxh-xuat-km-hd-hrm/plan.md)

## PXH: ẩn dòng có SL thực xuất = 0 trên PXK — ĐÃ PUSH gop_db (api `cdad1d54a`), chưa kiểm trình duyệt, CHƯA deploy (2026-12-08, @nguyentrancu97) → [plan](pxh-an-dong-thuc-xuat-0/plan.md)

## ĐNXK loại 14 lập trên HRM thiếu nhóm HĐ hãng → không lập được YC lắp đặt (PYCXH-49685), đã push + bù dữ liệu prod, CHƯA deploy (2026-12-08, @nguyentrancu97) → [plan](dnxk-loai14-thieu-tab-hd-hang/plan.md)

## Mẫu in báo giá không hiện Đại diện kinh doanh — ĐÃ DEPLOY PROD tpe 70c1e4051 (2026-12-08, @cuong61n) → [plan](mau-in-bao-gia-thieu-nvkd/plan.md)

In từ nút In ở danh sách / tổng hợp / tab dự án lấy NVKD từ dự án trong store, báo giá không gắn dự án (186/250 từ 27/10) ra rỗng; đề xuất dùng `sales_rep_name` của BE trong `QuotationPrintPreview.vue`.

## warehouse / PXH HĐ HRM: hiện khối "Vận chuyển" theo LOẠI phiếu (giống ERP) → @nguyentrancu97 → [pxh-van-chuyen-theo-loai-giong-erp](pxh-van-chuyen-theo-loai-giong-erp/) (design · plan)
- **08/12/2026: DESIGN + PLAN DUYỆT, ĐANG CODE: Task 1–2 BE xong (unit 4/4 mỗi task), Task 3 FE đang làm; CHƯA commit/push (worktree `*-pxhvc`, nhánh `pxh-van-chuyen-theo-loai`).** User chốt **sửa CẢ 2 màn, đồng bộ** (lập có → chi tiết có) + gate theo **LOẠI phiếu** (bỏ `transition_type===2`). Đính chính: màn Chi tiết `_id/index.vue:90-150` ĐÃ dựng khối Vận chuyển đủ (chỉ gate sai qua `ProductExportResource:273`); màn Lập `create.vue:251` là STUB + endpoint form `ProductExportController::enrich*` KHÔNG trả `delivery`. Plan: T1 gate Resource, T2 thêm `delivery` vào 3 builder form (lúc lập: km từ warehouse_exports, payer_* = SUM chuyến), T3 FE create.vue gate+dựng khối copy từ _id/index.vue. Schema đã kiểm (cột km ở product_exports đủ; warehouse_exports thiếu payer_*). Làm trên `gop_db` (nhánh riêng). Không đụng Bốc xếp.

## Yêu cầu lắp đặt, bàn giao cho HĐ bán HRM + ĐHNT — ĐANG CODE: Task 0–6 trên 9 xong, Task 7 đang làm, CHƯA commit (worktree `wt-yeu-cau-lap-dat-hd-hrm`) (2026-12-08, @dnsnamdang)
- [design](yeu-cau-lap-dat-hop-dong-hrm/design.md) · [plan](yeu-cau-lap-dat-hop-dong-hrm/plan.md) · spec `docs/superpowers/specs/gop-db/2026-12-08-yeu-cau-lap-dat-hop-dong-hrm-design.md`. Làm tiếp trên màn của khoipv (16/11), không làm lại màn.

## Thu / chi cho hợp đồng bán HRM (bổ sung ĐHNT + "Đã thu") — CODE XONG 08/12, CHƯA commit, đã sửa cả 3 điểm bổ sung, chờ user cho commit (2026-12-08, @dnsnamdang)
- Thiết kế: `.plans/gop-db/thu-chi-hop-dong-ban/design.md`. Một phần Đợt 5 của `hop-dong-nguyen-tac`. Chi thưởng thực hiện HĐ tách ra, làm cùng Quyết toán HĐ HRM.
- Bán hàng mượn cho ĐHNT + HĐ bán HRM: ĐÃ DEPLOY PROD TPE 08/12/2026 13:50 (api `d9c8591e1` · client `34a423629`); 2 lỗ kiểm SL ở API đã vá, e6887e8f7 đã ở prod; 05761, 05762 đã gỡ 17:57 08/12, chờ kế toán kho lập phiếu. Checkpoint: cuối `.plans/gop-db/muon-ban-don-nguyen-tac/plan.md`.
- Fix phí ngoài bị tính thành giảm giá khi xuất hàng loại 21 – Xuất bán hợp đồng: ĐÃ DEPLOY PROD TPE 08/12 13:40 (api 88b31d6f4 · client f89757c93); đã sửa giá PYCXH-49708 + PYCXBHM-05763 trên prod 08/12 13:33. Chi tiết design.md mục 8 của mượn bán.

## Họp trực tuyến (LiveKit, gắn phiếu Meeting) — web + API ĐÃ LÊN PROD TPE (gồm bảng trắng đợt 2); app đã gộp `develop`, CHƯA build / phát hành (2026-12-08, @dnsnamdang) → [plan](../meeting-online/plan.md)
- **08/12/2026 GĐ5b app xem bảng trắng: XONG, đã gộp `develop` TPE_APP `83ddc12e`.** Checkpoint cuối: [bang-trang/plan-app-xem.md](../meeting-online/bang-trang/plan-app-xem.md). Tiếp: build + phát hành app · web sửa gói tin của người vừa vào phòng bị coi là của máy chủ · K3 đo tải 10 người · P2b nối lại mạng chập chờn · deploy bảng trắng đợt 2 lên dev `hrm_crm`.
- 07/12/2026 Bảng trắng đợt 2 (đủ công cụ + phân trang): ĐÃ DEPLOY PROD TPE (api `09ed4d878` · client `70cde32de`). Khoá mic + khung hình không nhảy: ĐÃ LÊN PROD TPE 07/12.
- Nhánh `gop_db-hop-truc-tuyen` (api HEAD 2b706b8f9 · client b6e04b822) + TPE_APP `feature/hop-truc-tuyen` 77852d2. Checkpoint cuối: plan.md "05/12/2026 (khuya) — wrap up". Cấu hình LiveKit local: `.plans/meeting-online/livekit-local.yaml`.

## Đăng ký phòng họp — Hủy + Gia hạn + #155 đặt dài ngày + Meeting đợt 2 — ĐÃ PUSH gop_db + develop (2026-12-07, @khoipv)
- 08/12/2026 Đợt 7 — bỏ trần 72 giờ phiếu qua đêm: ĐÃ PUSH gop_db (api 9ac995b07 · client 3e706a014) + develop (api 1589c3971 · client c122ac88d). Chưa build prod.
- Plan: `.plans/gop-db/meeting-huy-gia-han-phong/` · Spec: `docs/superpowers/specs/gop-db/2026-12-07-meeting-huy-gia-han-phong-design.md`. gop_db: api 978e1dba3+88c2460c8 · client e4ae6c9e0+8bdfbab20; develop (cherry-pick): api e84b12a9a+7210ef903 · client 66201c176+b372b17d6. Chưa build prod.
- Plan: `.plans/gop-db/meeting-huy-gia-han-phong/` · Spec: `docs/superpowers/specs/gop-db/2026-12-07-meeting-huy-gia-han-phong-design.md`. Code xong BE + FE (chưa commit), smoke BE đạt; chờ user kiểm trình duyệt.

## #121 (ISS-202612-0019) User không vai trò được thao tác những màn nào — ĐANG LÀM (2026-12-07, @khoipv)
- Plan: `.plans/gop-db/121-quyen-user-khong-vai-tro/plan.md`. Điều tra 2 lớp (menu FE + BE), ra Excel; chưa sửa code.

## Cherry-pick 03/12 lên gop_db — ĐÃ PUSH gop_db (2026-12-03, @nguyentrancu97)
- Cấu hình chặn luồng quá hạn theo cty đang thao tác: api `28887393d`, client `914fbf4b6` (plan `.plans/due-config-theo-cong-ty/`).
- Danh sách hàng hoá số từng công ty + sắp xếp: api `f5fec42a2`, client `9c7ac0f1e` (plan `.plans/danh-sach-hang-hoa-cot-ton-gia/plan.md`).
- Quyết định duyệt theo công ty: `f88920f5d` (nền là bản Manh Cuong `715c3781af`; plan `.plans/quyet-dinh-duyet-theo-cong-ty/`).
- ERP gop_db: PNH loại 11 arrived_qty cộng dồn `3185475034`.
- CHƯA lên gop_db: redmine-0312, product-import-type11-hold (HRM), pxk-create-ui-sync-erp, kiem-kho-chan-xuat-nhap.

## #12480 Đồng bộ màu trạng thái theo quy chuẩn chung (TOÀN HỆ THỐNG) — ĐANG LÀM (2026-12-05, @khoipv)
- Plan: `.plans/gop-db/12480-mau-trang-thai/plan.md`. Gốc V2BaseBadge/tpl-status đã về 9 mã chuẩn; BE xong (~100 file); ĐÃ PUSH develop: api `08a76ab21` (BE xong), client `3af25f868` (FE một phần); đợt 2 (4 lô FE còn lại) ĐÃ PUSH: api `7c92520bc`, client `bb727e5a8`. Còn chờ user chốt vài nhóm màu (xem plan) + kiểm trình duyệt.

## #12477 Đồng bộ thứ tự nút toàn hệ thống — ĐÃ PUSH develop `3af25f868`, chưa kiểm trình duyệt (2026-12-05, @khoipv)
- Plan: `.plans/gop-db/12477-dong-bo-thu-tu-nut/plan.md`. V2Footer thêm slot danger-actions/reset-actions; ~160 file xếp lại; skill button-convention mục 5. Cả 4 màn từng chốt ngoại lệ (phiếu thu/chi, #12028, #12039) đã áp chuẩn mới theo user 05/12.

## #12465 [ERP => HRM] UI tìm kiếm popup theo popup Chọn khách hàng — ĐÃ PUSH develop `3af25f868`, chưa kiểm trình duyệt (2026-12-05, @khoipv)
- Plan: `.plans/gop-db/12465-ui-tim-kiem-popup/plan.md`. Component mới `V2BasePickerFilter` (khuôn popup Chọn khách hàng) áp cho 142 popup tìm/chọn + popup drill báo cáo + popup giao diện cũ toàn hệ thống (2 lượt); skill modal-popup 4c; bỏ ý 2 (nút tròn) theo user. Chờ quyết `hideSearch` cho ô chọn.

## #12462 [ERP => HRM] Đồng bộ phân trang + cỡ ô Số dòng/trang theo màn Phiếu thu (TOÀN HỆ THỐNG) — ĐÃ PUSH develop `3af25f868`, chưa kiểm trình duyệt (2026-12-05, @khoipv)
- Plan: `.plans/gop-db/12462-dong-bo-phan-trang/plan.md`. Lượt 2: xoá khối `.paging` chép lại ở 136 màn cũ (assign/human/payroll/timesheet/components/modals). Sửa gốc: `.paging` (default.scss + custom-timesheet.scss), bỏ `.pagination-rounded`, V2BasePagination = markup V2BaseDataTable, class toàn cục `tp-page-size`/`tp-small-text`; 27 file lẻ.

## #12459 [ERP => HRM] Đồng bộ màu chữ bảng theo màn Dự án TKT (TOÀN HỆ THỐNG) — CODE XONG, chưa kiểm trình duyệt, chưa commit (2026-12-04, @khoipv)
- Plan: `.plans/gop-db/12459-dong-bo-mau-chu-bang/plan.md`. Sửa chung (user đồng ý): td V2BaseDataTable + `.field-line` = `#323a46`, `.v2-hint` toàn cục; 47 file bỏ chữ đậm/`text-muted` trong ô; skill list-page mục 3b-2a.

## #12428 [ERP => HRM] Đồng bộ cắt bớt khoảng trắng tiêu đề bảng + dưới ô tìm kiếm (TOÀN HỆ THỐNG) — ĐÃ PUSH develop `ab5170d5a`, chưa kiểm trình duyệt (2026-12-04, @khoipv)
- Plan: `.plans/gop-db/12428-dong-bo-khoang-trang-tieu-de/plan.md`. Sửa chung (user đồng ý): `.v2-btn-row` bỏ margin-bottom con, V2BaseDataTable lề header 8/4px, V2BaseSmartFilterPanel bỏ lề dưới hàng tìm nhanh.

## #12422 [ERP => HRM] Đồng bộ UI loading xuất Excel (TOÀN HỆ THỐNG) — CODE XONG, verify script sạch, chưa commit, chưa kiểm trình duyệt (2026-12-03, @khoipv)
- Plan: `.plans/gop-db/12422-dong-bo-loading-xuat-excel/plan.md`. 227 file hrm-client: bỏ overlay toàn màn khi xuất, khoá nút + dòng `.export-progress` (toàn cục ở default.scss) "Đã tải x/y dòng…" / "Đang xuất file…"; sửa 4 mixin chung (user đồng ý).

## Danh mục mẫu in ERP (gộp ERP `/admin/report_templates` + `/admin/print-templates` vào 1 màn HRM) — ĐANG BRAINSTORM (2026-12-03, @khoipv)
- Plan: `.plans/gop-db/erp-print-templates/plan.md` · spec `docs/superpowers/specs/gop-db/2026-12-03-erp-print-templates-design.md`. Ràng buộc: không làm vỡ ~50 chỗ đọc mẫu theo id/code/type.
## QA 08/12: #12515 đăng ký KH, #12517 #12518 mẫu in, #12505 #12501 #12107 chuyến xe khác, #12495 BC SC-BD, #12535 YC xuất tách/ghép, #12536 BC CSKH — ĐÃ PUSH develop (api `729cf3bdc` `cfcdf94c4` `a0980675f` `72316f0ef`, client `09d352115` `eb4c55fb5` `cb5ef49bf` `249dc6218`), CHƯA gop_db (2026-12-08, @junfoke)
Plan: `presale-customer-registers`, `mau-in-erp-xem-truoc`, `chuyen-xe-khac`, `bc-so-luot-sc-bd-khach-hang`, `ho-tro-van-hanh` (Ngày 08/12).
## Kiêm nhiệm khác công ty (HSNS + QĐ bổ nhiệm) — ĐÃ PUSH develop (merge gop_db + `feat/kiem-nhiem-khac-cong-ty`: api `55ec30b74`, client `76627e834`), CHƯA gop_db; dev cần `migrate` (2026-12-08, @junfoke)
Plan: `hrm/.plans/appoint-concurrent-sync-employee` (Ngày 08/12).
## gop_db 08/12: Báo giá "+" thêm nhanh địa chỉ giao hàng (api `cb46ba2c8`, client `0f916c784`; develop api `4779066b7`, client `c56cb6b47`) · import NV đồng bộ DS CTV miễn chấm công (api `74c912f4b`) · gọn bố cục phiếu YC xuất bán hàng mượn (client `16b0ca2d4` `fcf0cdacb`) — ĐÃ PUSH gop_db (2026-12-08, @junfoke)
Plan: `quotation-gap-0308`, `ho-tro-van-hanh`, `borrow-sell-requests`. Prod sau deploy: mở phòng CTV_NV bấm Lưu.
## PXK: 8 bộ lọc như ERP + #12537 #12538 #12539 — ĐANG LÀM, CHƯA commit (worktree gop_db) (2026-12-08, @junfoke)
Plan: `ho-tro-van-hanh` (Ngày 08/12).
## QA 07/12: #12494 CTKM, #12495 BC số lượt SC-BD, #12498 + #12499–#12505 Chuyến xe khác, #12504 Phiếu nhập lại, #12450 / #12107 — ĐÃ PUSH develop (api `25dc8d17d` `6ef116ea4` `1c75fa150` `95a5df16d`, client `38416af82` `f1673ca9b` `54ce8c3bb` `ecebc56c7` `e87ebd7c2`), CHƯA gop_db (2026-12-07, @junfoke)
Plan: `khai-bao-ctkm`, `bc-so-luot-sc-bd-khach-hang`, `chuyen-xe-khac`, `customer-manager` (Ngày 07/12).
## Báo giá: ô Địa chỉ giao hàng chọn từ DS địa chỉ KH + dòng dịch vụ lệch cột — ĐÃ PUSH gop_db (api `e76d17aa8`, client `fcdd031d8`) + develop (api `f9566c6c4`, client `f43325faf`) (2026-12-07, @junfoke)
Plan: `quotation-gap-0308` (Ngày 07/12).
## Task "Từ chối kết quả" về nhóm theo hạn + nút Home thanh trên cùng — ĐÃ PUSH develop (api `af06de270`, client `ca0dd6287`), CHƯA gop_db (2026-12-07, @junfoke)
Plan: `hrm/.plans/lich-lam-viec`, `redesign-man-chon-phan-he`.
## QA #12506 #12507 #12508 #12509/#12511 #12510 #12513 (đăng ký KH, CTKM, DM khách hàng, popup báo cáo) — ĐÃ PUSH develop 08/12 (api `305e3229f` `38388578d`, client `cf6450507` `af3601d27` `be2f359b4` `4bab9dd88`), CHƯA gop_db (2026-12-07, @junfoke)
Plan: `presale-customer-registers`, `khai-bao-ctkm`, `customer-manager`, `ho-tro-van-hanh`.
## QA #12478 #12485 #12491 + #12492 Chương trình khuyến mại (lưu nháp, file đính kèm chung, "Chưa áp dụng", popup gia hạn/tạm dừng/từ chối, lọc tab Chờ duyệt) — ĐÃ PUSH develop (api `8923833cc` `f1c005e57`, client `b33857854` `a8634890e`), CHƯA gop_db (2026-12-05, @junfoke)
Plan: `khai-bao-ctkm` (Ngày 05/12).
## Tiền cơm: PCT không có chấm công vẫn xét hỗ trợ — ĐÃ PUSH develop (api `939c81fc7` + cherry-pick `487bdd166`), CHƯA gop_db (2026-12-05, @junfoke)
Plan: `rice-tien-com-ct-kythuat-5km` (Phase 8).
## QA #12448–#12458 DM khách hàng (Quản lý KH, xuất file) + lưu nháp phiếu YC xuất giữ / tách / ghép — ĐÃ PUSH develop (api `d302acde7`, client `0822f096d`), CHƯA gop_db (2026-12-04, @junfoke)
- Plan: `customer-manager`, `finance-prepick-export-request`, `yeu-cau-xuat-tach-ghep`. Deploy: `migrate` (`2026_12_04_000001` — `product_prepick_requests.expire_date` cho để trống; bảng dùng chung ERP).

## Mẫu in HRM giao diện V2 + Xem trước + bản xem trước CHIA TỜ A4 cho mọi mẫu in chứng từ — CODE + TEST BE 73/73 + KIỂM TRÌNH DUYỆT XONG, đã push nhánh feat + cherry-pick lên develop (api d1fc52c81, client f63761cc5) (2026-12-04, @junfoke)
- Design: `.plans/gop-db/mau-in-hrm-xem-truoc/design.md`. Nhánh `feat/mau-in-hrm-giao-dien-moi` (api+client, tách từ feat/mau-in-erp-xem-truoc). Deploy: `migrate` (collation tên biến) + chạy lại `.plans/gop-db/mau-in-erp-xem-truoc/print_preview_variables_prod.sql` (1.130 INSERT, có biến HRM). ⚠️ Sửa popup dùng chung `ReportPrintPreviewModal` + `pagedContract.js` (khổ dọc tự chia tờ).

## Mẫu in ERP → HRM + Xem trước mẫu in (port `report_templates` + `print_templates`, Quản trị › Danh mục mẫu in) — XONG Task 1–13 (giá trị mẫu theo loại + ẩn danh NCC), TEST BE 62/62 + KIỂM TRÌNH DUYỆT, đã push nhánh feat (2 repo) + cherry-pick lên develop (api ca0139390, client d977ae27e); chờ user quyết sửa `fillReport` (2026-12-04, @junfoke)
- Plan: `.plans/gop-db/mau-in-erp-xem-truoc/plan.md` · spec `docs/superpowers/specs/gop-db/2026-12-03-mau-in-erp-xem-truoc-design.md`. Nhánh `feat/mau-in-erp-xem-truoc` (api+client, từ gop_db). Deploy: `migrate` + chạy `.plans/gop-db/mau-in-erp-xem-truoc/print_preview_variables_prod.sql`. ⚠️ GOTCHA: biến `CHI_TIET` dùng ở 282 mẫu khác loại — đã giải bằng cột `template_type` (giá trị riêng theo loại). SQL prod 702 INSERT.

## #12082 popup Quyền đang được cấp (gộp quyền, tìm/lọc, xuất Excel) + #12250 TKT tab Giải pháp (Hạng mục, Hồ sơ, Bomlist) — ĐÃ PUSH nhánh task + CHERRY-PICK develop (#12082 api `45f1c8089` client `05eee26fb`; #12250 api `6280fc8c4` client `3fb0279ed`), #12250 ĐÃ LÊN gop_db 04/12 (merge `task_12250`: api `049a8a65f`, client `06faad2b2`), #12082 CHƯA gop_db (2026-12-03, @junfoke)
Plan: `12082-quyen-dang-cap-hop-nhat`, `12250-tkt-giai-phap-ho-so-bomlist`.

## QA #12401 #12402 #12404 #12405 #12407 (+ #12410 không lỗi) danh mục Mua hàng + CTKM sửa giao diện / file đính kèm — ĐÃ PUSH develop (api `0a032f539` `c42141172` `32f93949b`; client `93314c8a9` `c3d22d4c9` `824e9accb` `9dde8ac89` `ab765ede8`), CHƯA gop_db (2026-12-03, @junfoke)
Plan: `danh-muc-cang-dkgh`, `khai-bao-ctkm`. `0a032f539` sửa chung `DynamicExport` (banner Excel co vừa bảng). CTKM: deploy API trước client (endpoint `upload-attachment` mới).

## gop_db 03/12: tiền cơm bỏ ngày lễ/cắt phép/không thực đơn (api `069223cf3`, prod đã tính lại 24+26/11) · báo cáo cơm chi tiết (client `d4dcc0a02`) · chat nhóm đã đóng không mở lại được (client `4df7cd281`) · Bảng chi trả lương kiểm quyền + phạm vi (api `e2fad0997`, cần `permission:catalog-sync`) · HSNS hiện tên học vấn/hôn nhân (api `0b69e04e4`, client `a3d0f0a84`) · "Xe công ty" (api `3343ff993`, client `955a11835`) — ĐÃ PUSH gop_db (2026-12-03, @junfoke)
Plan: `ho-tro-van-hanh` (Ngày 03/12), `vehicle-catalogs`.

## HRM issue #127 (ISS-202612-0025) Nhóm trao đổi — cấu hình Quản lý nhóm kiểu Zalo (9 công tắc, Ghi chú, Nhắc hẹn, đề xuất thành viên qua Trung tâm phê duyệt, link tham gia) web + app — CODE + TEST XONG (BE PHPUnit 14 ca / 136 assertion, web Playwright, app iOS simulator 73 bước), chưa commit — worktree issue127-api / issue127-client / issue127-app nhánh feat/issue127-cau-hinh-nhom (2026-12-04, @cuong61n) → [plan](issue127-cau-hinh-quan-ly-nhom/plan.md)

## HRM issue #139 (ISS-202612-0037) Chat — Chia sẻ vị trí (kiểu Zalo: gửi 1 vị trí cố định, thẻ bản đồ + Chỉ đường) web + app — HOÀN THÀNH (BE PHPUnit 4 ca mới + 37 ca cũ, web Playwright 82/82, app iOS simulator 13/13) — ĐÃ PUSH gop_db (api `ea07d25e1`, client `08c39bccd`) + ĐÃ DEPLOY PROD tpe 04/12; app ĐÃ PUSH TPE_APP develop `0070efd`, chưa merge tpe, cần build app (2026-12-04, @cuong61n) → [plan](chat-chia-se-vi-tri/plan.md)

## Danh mục hợp đồng mua đầu kỳ (port ERP `buyDebtBeginning.index?type=all`, phân hệ Mua hàng) — CODE + SMOKE API XONG, sửa cả ERP, chưa commit, chưa kiểm trình duyệt (2026-12-02, @khoipv)
- Plan: `.plans/gop-db/buy-debt-contract-beginnings/plan.md` · spec `docs/superpowers/specs/gop-db/2026-12-02-buy-debt-contract-beginnings-design.md`. Khuôn: màn anh em Hợp đồng bán đầu kỳ (`pages/sale/opening-contracts`) + YC hạch toán mua dịch vụ (lọc/phạm vi). Deploy: `permission:catalog-sync` + cấp mã `purchase.hop_dong_mua_dau_ky.view` (kèm mức) cho vai trò cần xem rộng hơn HĐ của mình.

## Danh mục chi phí phải trả (port ERP `cost.index?kind_of=1`, phân hệ Mua hàng) — CODE + SMOKE API + E2E 14/14 XONG, chưa commit (2026-12-02, @khoipv)
- Plan: `.plans/gop-db/payable-costs/plan.md` · spec `docs/superpowers/specs/gop-db/2026-12-02-payable-costs-design.md`. Khuôn: màn anh em DV sửa chữa (kind_of=2) + Quy cách vận chuyển. Deploy: `permission:catalog-sync` + cấp mã `accounting.danh_muc_chi_phi.manage` cho vai trò.

## Danh mục quy cách vận chuyển (port ERP, phân hệ Mua hàng) — CODE + SMOKE API + E2E 15/15 XONG, chưa commit (2026-12-02, @khoipv)
- Plan: `.plans/gop-db/delivery-specifications/plan.md` · spec `docs/superpowers/specs/gop-db/2026-12-02-delivery-specifications-design.md`. Khuôn: màn anh em Đơn vị thu ngân sách. Deploy: `permission:catalog-sync` + cấp mã cho vai trò.

## Danh mục thu nộp ngân sách (port ERP, phân hệ Mua hàng) — CODE + SMOKE API XONG, chưa commit, chưa kiểm trình duyệt (2026-12-02, @khoipv)
- Plan: `.plans/gop-db/revenue-collection-categories/plan.md` · spec `docs/superpowers/specs/gop-db/2026-12-02-revenue-collection-categories-design.md`. Khuôn: màn anh em Đơn vị thu ngân sách. Deploy: `permission:catalog-sync` + cấp mã cho vai trò.

## Danh sách đơn vị thu ngân sách (port ERP, phân hệ Mua hàng) — ĐÃ PUSH develop (api `a5bf70c6b`, client `37c4822a9`), CHƯA gop_db (2026-12-02, @khoipv)
- Plan: `.plans/gop-db/revenue-collection-agencies/plan.md` · spec `docs/superpowers/specs/gop-db/2026-12-02-revenue-collection-agencies-design.md`. Khuôn: danh mục Nguồn vốn. Kèm bật phân hệ Mua hàng (hub). Deploy: `permission:catalog-sync` + cấp mã cho vai trò. Chưa kiểm UI trên trình duyệt.

## QA #12368 #12277 #12235 (+ trả lời #12215) và #11518 báo giá "Chỉ hiện hàng cha" — ĐÃ PUSH develop (client `f9131108b`, `515449a0e`, `2190c115f`; api `fc41e5432`), CHƯA gop_db (2026-12-02, @junfoke)
Plan: `business-areas`, `11884-11885-ke-hoach-nhan-vien`, `bc-phan-cong-phong-thuong-hieu`, `bc-so-luot-sc-bd-khach-hang`, `.plans/quotation-detail-table-ui`. #12235 api + client phải deploy cùng lúc.

## ERP kiểm kê: lưu phiếu kiểm kê khi hàng chưa có giá (sell_price cho null) + Excel kế hoạch kiểm kê theo hàng hóa (lỗi COLSPAN, định dạng lại) — ĐÃ PUSH TanPhatDev gop_db (`1182d660d5`, `b38d79dd36`, `cfe92f5ef8`) (2026-12-02, @junfoke)
Deploy cần `php artisan migrate` (migration `2026_12_02_120000`). Plan: `kiem-ke-theo-hang-hoa`, `ke-hoach-kiem-ke-theo-hang-hoa`.

## QĐ sửa đổi phòng ban: duyệt bị lỗi (ETEK GREEN, QĐ 815) — ô Trưởng phòng lưu mã tài khoản thay mã hồ sơ ⇒ đã sửa dữ liệu PROD 02/12 + sửa FE ô Trưởng phòng + BE chặn NV chưa có tài khoản — HOÀN THÀNH, ĐÃ PUSH gop_db (api `33f532809`, client `0c286dc8f`) + ĐÃ DEPLOY PROD tpe 02/12 (2026-12-02, @cuong61n) → [plan](fix-decision-department-change-lead/plan.md)

## Báo cáo khách hàng theo nhân viên kinh doanh (port ERP) — ĐÃ PUSH develop (api `4c72469f4`, client `10e385c77`), CHƯA gop_db; e2e 11/11 (2026-12-01, @khoipv)
- Plan: `.plans/gop-db/bao-cao-khach-hang-theo-nvkd/plan.md` · spec `docs/superpowers/specs/gop-db/2026-12-01-bao-cao-khach-hang-theo-nvkd-design.md`. Khuôn: màn anh em BC KH theo thời gian chăm sóc (đã sửa nhẹ service màn đó để kế thừa). Deploy: `permission:catalog-sync`.

## #12305 [ERP => HRM] Đồng bộ tên nút "Lưu và Gửi duyệt" (Bán hàng) — ĐANG LÀM, chưa commit (2026-12-01, @khoipv)
- Plan: `.plans/gop-db/12305-dong-bo-ten-nut-gui-duyet/plan.md`. Đã sửa 49 file (Bán hàng + các phân hệ khác + 3 footer dùng chung); chờ user kiểm trình duyệt.

## Cherry-pick quyền + cột tồn/giá danh sách hàng hoá lên gop_db — ĐÃ PUSH gop_db (2026-12-01, @nguyentrancu97)
- 14 commit quyền (tách quyền Kế toán/Kế toán kho/mua hàng/TP KT + lệnh `rbac:grant-*`, gom "Yêu cầu làm dịch vụ", scope phiếu tính lãi, `human.phan_cong_nhiem_vu.manage`, rà Catalog theo DNS) → fast-forward `279e72452..5551e7944`. 1 conflict: `AdditionAccountingRequestDefinition.php` chưa có trên gop_db (chỉ docblock) → `git rm`; enforcement thật ở `AdditionAccountingRequest.php` + `accounting.php` đã vào.
- Cột Tồn bán được / SL KM / SL lắp ráp / giá bán 4 màn danh sách hàng hoá: api `3bbb29328`, client `6c1994e84` (plan: `.plans/danh-sach-hang-hoa-cot-ton-gia/plan.md`). Chưa test trên gop_db.
- Deploy: `permission:catalog-sync` → cấp mã mới ở `/admin/roles` → `rbac:grant-all-ke-toan-splits` (--dry-run → thật → --verify).

## App: tạo/sửa Phiếu đi công tác bị chặn "…đã đăng ký cơm trong khoảng thời gian này" (NV Trương Văn Long) ⇒ thêm hộp thoại Xác nhận hủy cơm (Hủy cơm / Có ăn cơm) như web, hộp thoại tách thành component chung `RejectRiceDialog` — CODE + TEST XONG (iPhone 15 Pro, 9 ca + chạy lại sau hot restart), ĐÃ PUSH TPE_APP develop `0d782e3`, chưa merge tpe, cần build app (2026-12-01, @cuong61n) → [plan](dieu-tra-app-pct-chan-trung-com-011226/plan.md)

## Đề nghị thanh toán công tác thiếu Đơn giá (NV TPSG gắn năng lực TPE) — popup lịch sử lương chỉ cho chọn cấp bậc/năng lực công ty NV khi tắt định biên — ĐÃ PUSH gop_db (api `d96dc70d6`) + ĐÃ DEPLOY PROD tpe 01/12; sửa dữ liệu prod 11 bản ghi lương (năng lực 25 → 171), còn 32 bản ghi chờ nhân sự TPSG duyệt (2026-12-01, @cuong61n) → [plan](dieu-tra-dntt-cong-tac-thieu-don-gia-011226/plan.md)

## Redmine #12226 + #12073 (task HRM 146) Căn cứ tính giờ làm thêm theo cấu hình (theo đơn / theo chấm ra / cả hai) + hạn mức giờ làm thêm tối đa THEO NĂM + kiểm hạn mức tháng/năm khi lập/duyệt phiếu (gồm phiếu chờ duyệt, tách kỳ) + 2 báo cáo thêm cột còn lại — CODE + TEST XONG (PHPUnit 14/14 + Playwright :3002), chưa commit, prod cần migrate (2026-12-01, @cuong61n) → [plan](12226-can-cu-tinh-gio-lam-them/plan.md)

## Sắp lại menu phân hệ CSKH trước bán + Bán hàng — HOÀN THÀNH, ĐÃ PUSH gop_db (client `df1cdc1ed`) + ĐÃ DEPLOY PROD TPE 04/12 (client `e50570d94`) + dev hrm_crm có sẵn; chưa kiểm Playwright; còn việc tay ở Cài đặt phân hệ + gắn màn HĐNT khi merge (2026-12-04, @dnsnamdang) → [plan](sap-lai-menu-cskh-ban-hang/plan.md)

## Tạo nhu cầu khách hàng độc lập + CSKH trước bán (web + app) — phần NHU CẦU ĐÃ DEPLOY PROD TPE 07/12 22:26 (api `a778facad` · client `e4af03631`) + dev hrm_crm; app ở TPE_APP develop `1991006f`, chưa build; báo giá trên app (4c) TẠM DỪNG (2026-12-07, @dnsnamdang) → [design](tao-nhu-cau-khach-hang-doc-lap/design.md)
  - **Checkpoint 07/12 (wrap up):** còn việc tay trên prod: cấp 2 quyền + nhập Nguồn khách hàng (trống ⇒ chưa tạo được nhu cầu) — [phiếu cho IT](../../docs/deploy-prod/2026-12-07-nhu-cau-khach-hang.md). Báo giá 4c: Q1 chốt khoá Đơn giá, **Q2 chờ trả lời**, Q3 chưa hỏi, chưa code ([plan-4c](tao-nhu-cau-khach-hang-doc-lap/app-cskh/plan-4c.md)). Chưa kiểm: cổng Toyota trên máy ảo, iOS sau merge. Bàn giao: cuối [HANDOFF-4b](tao-nhu-cau-khach-hang-doc-lap/app-cskh/HANDOFF-4b.md).
  - **Hồ sơ con 04/12:** [app CSKH trước bán](tao-nhu-cau-khach-hang-doc-lap/app-cskh-truoc-ban/design.md) — mockup Pen 26 màn × 2 (TPE/Toyota), đã chốt A1–A15 · [danh mục Nguồn khách hàng](tao-nhu-cau-khach-hang-doc-lap/danh-muc-nguon-khach-hang/design.md) — thiết kế N1–N4 + mục 3 đã duyệt (đã code, đã deploy 07/12)

## Tiền hỗ trợ cơm: phiếu công tác kỹ thuật cách Nơi xuất phát ≥ 5km không tính + thiết lập 'không ăn cơm' chọn thêm danh sách nhân sự — HOÀN THÀNH, ĐÃ PUSH gop_db (api `246ab4087`, client `7cf8fc83a`) + ĐÃ DEPLOY PROD tpe 30/11 (2026-11-30, @cuong61n) → [plan](rice-tien-com-ct-kythuat-5km/plan.md)

## Sửa phiếu ăn dài ngày theo yêu cầu NSHC (xoá suất từ 01/12 của Trương Văn Long + Phạm Trí Dũng, đổi nơi ăn của Nguyễn Văn Chinh sang "Tại phòng BGĐ") + fix phiếu khách dài ngày quá hạn hiện Hết hiệu lực (api `5a794b01c`) — ĐÃ XỬ LÝ DỮ LIỆU + DEPLOY PROD 30/11 → .plans/gop-db/rice-sua-phieu-dai-ngay-301126/plan.md (2026-11-30, @cuong61n)

## HRM issue #56 (ISS-202611-0056) Bấm "Quá hạn" ⇒ lọc (Danh sách nhiệm vụ + Danh sách vấn đề + đầu nhóm ở Việc của nhóm lọc riêng trong nhóm, web + app) — CODE + TEST XONG (Playwright :3002 + iPhone 15), chưa commit — worktree gop_db-api/gop_db-client + TPE_APP develop (2026-11-30, @cuong61n) → [plan](hrm-issue-56-loc-nhanh-qua-han-ds-nhiem-vu/plan.md)

## HRM issue #80 (ISS-202611-0080) Logic ứng phép: phép ứng bị trừ khi không đủ công ⇒ phép còn lại được âm, phép âm chuyển nguyên sang năm sau (cột mới trong Báo cáo phép), tháng thai sản theo cấu hình — CODE + TEST XONG (PHPUnit 6/6 + Playwright :3002), chưa commit, prod cần migrate (2026-11-30, @cuong61n) → [plan](hrm-issue-80-ung-phep-phep-am/plan.md)

## HRM issue #75 (ISS-202611-0075) Dán ảnh Ctrl+V vào Tệp chứng cứ (Báo đã xử lý vấn đề) + Tệp kết quả (Báo kết quả nhiệm vụ) — CODE + TEST XONG (Playwright :3002), chưa commit (2026-11-30, @cuong61n) → [plan](hrm-issue-75-dan-anh-tep-chung-cu/plan.md)

## HRM issue #62 (ISS-202611-0062) Chat: "Tải tất cả" tệp của 1 tin thành .zip (BE nén qua link ký, web + app) — CODE + TEST XONG (BE test + Playwright :3002 + iPhone 15), chưa commit (2026-11-30, @cuong61n) → [plan](hrm-issue-62-tai-tat-ca-tep-zip/plan.md)

## HRM issue #63 (ISS-202611-0063) Lọc "Tôi phát hiện" ở menu Vấn đề luôn 0 (detected_by rỗng 100%) ⇒ người phát hiện = COALESCE(detected_by, người tạo) — CODE + TEST XONG (BE test + Playwright :3002), chưa commit (2026-11-30, @cuong61n) → [plan](hrm-issue-63-loc-toi-phat-hien/plan.md)

## HRM issue #60 (ISS-202611-0060) Form tạo vấn đề web: Người theo dõi / Người phối hợp đưa từ khối Thiết lập thu gọn ra form chính — CODE + TEST XONG (Playwright :3002), chưa commit (2026-11-30, @cuong61n) → [plan](hrm-issue-60-form-van-de-theo-doi-phoi-hop/plan.md)

## HRM issue #82 (ISS-202611-0082) Ô soạn tin / bình luận web: gõ "1." + dấu cách mất chữ (Quill list autofill + gỡ định dạng) — CODE + TEST XONG (Playwright :3002), chưa commit (2026-11-30, @cuong61n) → [plan](hrm-issue-82-go-1-cham-mat-chu/plan.md)

## HRM issue #133 (ISS-202612-0031) Chat nhóm: gõ TÊN là hiện gợi ý tag, không cần bấm @ (như Zalo) — web gop_db + app develop — CODE + TEST XONG, ĐÃ PUSH web gop_db `67125d9d5` + app develop `836d191`, đang build prod (2026-12-07, @cuong61n) → [plan](hrm-issue-133-go-ten-goi-y-tag/plan.md)

## HRM issue #72 (ISS-202611-0072) App Chấm công: lọc Nhân viên ở Đơn xin nghỉ ra đơn người khác / rỗng (gửi employees.id vào employee_info_id) — CODE + TEST XONG (iPhone 15), chưa commit, cần build app (2026-11-30, @cuong61n) → [plan](hrm-issue-72-loc-nhan-vien-don-tu-app/plan.md)

## HRM issue #55 (ISS-202611-0055) Nút Đề nghị gia hạn nổi bật (nhiệm vụ + vấn đề, web + app) — CODE + TEST web XONG, app chưa bấm thử; app chi tiết vấn đề chưa có luồng gia hạn (chờ user) (2026-11-30, @cuong61n) → [plan](hrm-issue-55-noi-bat-nut-gia-han/plan.md)

## HRM issue #29 (ISS-202611-0029) Lọc nhanh theo vai trò (Tôi phụ trách xử lý / Tôi phát hiện / Tôi theo dõi / Tôi duyệt đóng) ở tab Vấn đề của Nhóm + app đổi thanh công cụ Vấn đề theo khuôn Nhiệm vụ — CODE + TEST XONG (Playwright web + iPhone 15), chưa commit (2026-11-30, @cuong61n) → [plan](hrm-issue-29-loc-nhanh-vai-tro-van-de-nhom/plan.md)

## HRM issue #28 (ISS-202611-0028) Lọc nhanh theo vai trò (Tôi làm / Tôi giao / Tôi theo dõi / Tôi duyệt KQ) ở tab Nhiệm vụ của Nhóm — CODE + TEST XONG (Playwright web + iPhone 15), chưa commit — sửa nằm ở worktree gop_db-api/gop_db-client + TPE_APP develop (2026-11-30, @cuong61n)
- Plan: `.plans/gop-db/hrm-issue-28-loc-nhanh-vai-tro-nhiem-vu-nhom/plan.md`. Worktree riêng `worktrees/i28-{api,client,app}` nhánh `develop`.

## Báo cáo chăm sóc khách hàng (CSKH › Báo cáo, port ERP reportCustomerCare, chưa có số Redmine) — ĐÃ PUSH nhánh + CHERRY-PICK lên develop (api `a17952262`, client `b2814f129`), CHƯA gop_db (2026-12-01, @junfoke)
Nhánh `feat/bao-cao-cham-soc-khach-hang` (api `12ab9241d`, client `7ca7e501f`, worktree `.worktrees/bc-cham-soc-kh`, tách `origin/gop_db`). Deploy dev cần `permission:catalog-sync` + cấp mã ở `/admin/roles`. Mã quyền mới `customer_care.bao_cao_cham_soc_khach_hang.view` (phạm vi 1–4) — chưa ai được cấp. Bảng `customer_care_bills` rỗng ở local. Tài liệu: `.plans/gop-db/bao-cao-cham-soc-khach-hang/`.

## Báo cáo BHXH theo năm: sửa tiền hiện trước tháng tick BHXH + lọc vượt phạm vi + dựng lại UI khuôn report-styles (cây PB ▸ NV, popup, cột Mã NV, Excel mã NV dạng số, 6s→0,55s) (chưa có số Redmine) — HOÀN THÀNH, ĐÃ PUSH gop_db (api `65ab12ae6`, client `8db056ee5`) + ĐÃ DEPLOY PROD tpe 28/11 (15:00 + fix NV nghỉ việc thiếu leave_date `52b14a5f7` 16:20, backfill leave_date 34 NV prod) (2026-11-28, @cuong61n)
- Plan: `.plans/gop-db/bao-cao-bhxh-nam-sai-thang-bat-dau/plan.md`. BE service/controller mới `InsuranceReportYearService` + 4 route, Excel FromArray; FE trang + 6 file `insurance-report-year/`. Không làm In (user chốt). Chờ user quyết sửa util Excel FE dùng chung (mã NV dạng chữ ở 97 màn).

## #12356 #12346 #12342 #12337 #12338 QA (BC phân công thương hiệu, Phiếu nhập hàng, BC so sánh, BC lượt SC-BD) — ĐÃ PUSH develop 01/12 (client `736462010`, api `0c855a522`), CHƯA gop_db (2026-12-01, @junfoke)
Kèm sửa header chung `SidebarMenu.vue` (ⓘ tiêu đề xuống dòng, user duyệt) + helper `utils/report-purpose.js`. Plan: `product-import-list`, `bc-so-sanh-bh-thoi-gian-khu-vuc`, `bc-phan-cong-phong-thuong-hieu`, `bc-so-luot-sc-bd-khach-hang`.

## BC theo dõi giữ hàng: nút Gia hạn / Hủy giữ trong popup mở tab mới — SỬA LOCAL worktree gop_db, CHƯA commit (2026-11-30, @junfoke)
Plan: `.plans/gop-db/bao-cao-theo-doi-giu-hang/plan.md`.

## DM Lĩnh vực kinh doanh KH: chỉ hiện / cho Xóa khi chưa khoá + chưa có dữ liệu liên kết — ĐÃ PUSH gop_db (api `c9f76d858`, client `cb9051715`) (2026-11-30, @junfoke)
Plan: `.plans/gop-db/customer-scope-list-page-standard/plan.md`. Không migration.

## Phiếu giao công tác: mở không kèm `?type=` bỏ qua lọc phạm vi (TGĐ EP thấy phiếu Tân Phát) — ĐÃ PUSH gop_db (api `5fa19d812`), develop chưa có (2026-11-30, @junfoke)
Plan: `.plans/gop-db/ho-tro-van-hanh/plan.md`. Chỉ deploy API.

## Phản hồi #12091: ô chọn cấp BC tổng hợp nhu cầu làm dịch vụ tràn cột — ĐÃ PUSH `task_12091` (client `57c9a55a9`) + develop `119f5eadc`, CHƯA gop_db (2026-11-30, @junfoke)
Plan: `.plans/gop-db/bao-cao-nhu-cau-dich-vu/plan.md`.

## #12330 #12332 #12333 #12334 #12347 QA Giao chỉ tiêu KD theo NV / PB — ĐÃ PUSH develop (api `0a133947a`, client `17c776506`), CHƯA gop_db (2026-11-30, @junfoke)
Plan: `.plans/gop-db/giao-chi-tieu-kinh-doanh/plan.md`. Component mới `V2BaseLazySelect`. Không migration.

## #12307 #12312 #12315 #12320–#12324 QA (badge trạng thái, mã phiếu tiền tố công ty, 2 BC so sánh số liệu BH) — ĐÃ PUSH develop (api `3cc3b9d75`, client `f78038f0a`), CHƯA gop_db (2026-11-30, @junfoke)
Plan: `chuyen-xe-khac`, `phieu-bao-hang-thua-thieu-nhap-kho`, `ho-tro-van-hanh` (#12315), `bc-so-sanh-bh-thoi-gian-khu-vuc`. Helper mới `withCompanyCodePrefix()`.

## #12288 #12290 #12291 #12317 #12318 QA Giao chỉ tiêu KD theo PB + #12295 #12296 Phân chia thị trường (+ phản hồi #12291, #12288) — ĐÃ PUSH develop (client `3aae0bd06`, `67535911b`, `15e311194`; api `cfe51f524`, `30a96fc30`, `63aabe212`), CHƯA gop_db (2026-11-26, @junfoke)
Plan: `.plans/gop-db/giao-chi-tieu-kinh-doanh/plan.md` · `.plans/gop-db/division-market-employee/plan.md` (kèm testcase #11695 tab "25. PPTT theo nhân viên"). Không migration.

## #12310 Popup chi tiết báo cáo port ERP: phân trang 20 dòng, chọn 20/50/100 (13 file) — ĐÃ PUSH develop (client `044fe5be5`) (2026-11-26, @junfoke)
Plan: `.plans/gop-db/base-popup-bao-cao/plan.md`.

## #11297 Chú thích ký hiệu bảng công / BC cơm (lên đầu file Excel) + ghi chú dưới ô tích PCT/PGV — ĐÃ PUSH develop + gop_db (api `2dadd1c19`, client `f2695a6b7`) (2026-11-25 → 26, @junfoke)
Plan: `.plans/gop-db/11297-chu-thich-ky-hieu-bang-cong-com/plan.md`. Server phải trỏ `DB_DATABASE_TPE` tới DB có bảng `rice_*`.

## Danh mục ngân hàng gắn quyền mới Xem / Quản lý + sửa SRS — ĐÃ PUSH develop (api `43c6b979f`, client `3ffcbcb85`) (2026-11-25, @junfoke)
Deploy: `permission:catalog-sync` + cấp 2 mã `master_data.danh_muc_ngan_hang.view|manage` ở `/admin/roles`. Plan: `.plans/gop-db/banks-cut-mysql2/plan.md`.

## Lặt vặt 25/11 (@junfoke) — import KH "Loại hình tổ chức" (develop api `604de028b`, client `ae2886746`); #10899 #10908 #10909 ô Khách hàng BC meeting / Dự án TKT (client `6264232f9`), #10901 #10902 #10905 #10910 không cần sửa; #12258 phản hồi x ô Phòng ban (client `e9aa82f32`, 26/11)
Plan: `customer-import-excel` · `ho-tro-van-hanh` · `division-market-employee`. SRS Danh mục KH + 3 SRS Dự án / YC làm giải pháp / Quản lý giải pháp đã sửa thẳng trên Drive (`customer-docs`, `srs-man-docs`).

## Điều tra lỗi gọi thoại/video chat trên PROD (chưa có số Redmine) — ĐANG LÀM, chỉ điều tra chưa sửa (2026-11-27, @cuong61n)
- Plan: `.plans/gop-db/goi-thoai-video-dieu-tra-loi/plan.md`. Ca user tả (huỷ → gọi lại → Nghe không được) = cuộc 173→174 lúc 18:49: BE đúng, app iOS không sinh request accept. Chờ user chốt hướng sửa + log máy.

## HRM issue #45 (ISS-202611-0045) Cảnh báo lệch định biên ở popup quy chế lương + chưa phân nhiệm vụ ở QĐ định biên — ĐÃ PUSH gop_db (api `f93623bde`, client `e6bb8afe6`) + ĐÃ DEPLOY PROD tpe 27/11 (2026-11-27, @cuong61n)
- Plan: `.plans/gop-db/hrm-issue-45-canh-bao-dinh-bien-quy-che-luong/plan.md`. BE 3 file (RegulationSalaryService/Resource, ManpowerPlanningRequest) + FE 3 file + component mới `components/V2BaseWarningList.vue`.
- Chốt với user 27/11: điểm 1 chỉ báo chức vụ trong quy chế không còn trong định biên hiện hành (không báo chức vụ mới), điểm 2 cảnh báo ngay khi vào màn + chặn Lưu.

## HRM issue #44 (ISS-202611-0044) Loại nghỉ ETEK POWER mất "Nhóm" + tính lại phép NV nghỉ thai sản — ĐÃ XỬ LÝ DỮ LIỆU PROD 27/11 (2026-11-27, @cuong61n)
5 loại mặc định cty 10 `group_id = 0` từ DB gốc hrm_power; config di trú map nhầm `group_id → OWNED:groups` (sửa local `KEEP`, CHƯA push). 27/11: UPDATE 5 dòng theo file + history, chạy `update:attendance` → Huyền T5–T10 = 1, còn 6 phép. Chiều 27/11: bảng công vẫn hiện KL vì JSON `timesheet_summaries.data_attendance` còn id đơn CŨ (bug di trú 2, EP 323 + EG 521 dòng) → `calc:employee_timesheet` cho Huyền xong (TS). Còn: remap 844 dòng (chờ duyệt), fix engine JSON, bình luận/đóng issue #44, push config.
→ .plans/gop-db/hrm-issue-44-ep-loai-nghi-mat-nhom/plan.md

## HRM issue #47 (ISS-202611-0047) Tab Vấn đề trong Nhóm trao đổi: bổ sung Lọc nâng cao (7 ô) — ĐÃ PUSH gop_db (api `c83b2f0ef`, client `fb15260f1`) + deploy PROD tpe 26/11 (2026-11-26, @cuong61n)
Copy khuôn tab Nhiệm vụ (nút Lọc (n) + popover + chip điều kiện). BE thêm tham số lọc vào `GET workspaces/{id}/issues`, test pass.
→ .plans/gop-db/hrm-issue-47-loc-van-de-nhom-trao-doi/plan.md

## Báo cáo làm dịch vụ BH - SC - BD (port ERP `report.warrantyRepairService`) — ĐANG LÀM (2026-11-25, @khoipv)
Đang khảo sát ERP + chốt yêu cầu. Note: bỏ ô Nhóm hàng hóa, thêm Loại sản phẩm, xếp lại ô lọc; bấm số → popup Số chứng từ (HĐ / phiếu BH), Khách hàng, SL, Giá trị.
→ .plans/gop-db/bao-cao-lam-dich-vu-bh-sc-bd/plan.md · Spec: docs/superpowers/specs/gop-db/2026-11-25-bao-cao-lam-dich-vu-bh-sc-bd-design.md

## Cấp Super Admin 7 công ty cho TK test dnstester@gmail.com trên PROD (tạo vai trò `EP_Super Admin` 100467) — HOÀN THÀNH 2026-11-26 (@cuong61n)

- Plan: `.plans/gop-db/prod-cap-super-admin-dnstester/plan.md`. Thao tác SQL trực tiếp trên `hrm_erp_gop`, đã kiểm bằng login API + đổi công ty.

## Giao việc theo đơn vị — điều tra "chưa có người tiếp nhận" + lỗi 422 dev (FE/BE lệch) · merge gop_db→develop api `17e6df081` + deploy dev + cấp 2 mã giao_viec_nhan_su_* (local + dev) — HOÀN THÀNH 2026-11-25 (@cuong61n)

- Chỉ dữ liệu local, không sửa code. Chi tiết: `.plans/gop-db/giao-viec-theo-don-vi-nguoi-tiep-nhan-local/plan.md`

## App desktop HRM (Electron) thay cài PWA — badge Windows như Mac — TẠM DỪNG (user bảo dừng 25/11/2026, @cuong61n)
→ .plans/gop-db/hrm-desktop-app/plan.md · Spec: docs/superpowers/specs/gop-db/2026-11-25-hrm-desktop-app-design.md
Chỉ mới điều tra + viết design/spec; chưa sửa code nào (thư mục hrm-desktop vừa khởi tạo đã xoá).

## Báo cáo bán hàng theo hàng hóa (port ERP `report.saleProduct` + cây phân loại mới) — ĐÃ PUSH develop (api `fbc5b047f`, client `91c629d70`) (2026-11-23, @khoipv)
Còn: E2E ca 13–15 chưa chạy xong (máy hết RAM); admin cấp mã `sale.bao_cao_ban_hang_theo_hang_hoa.view` cho vai trò; chưa merge gop_db.
→ .plans/gop-db/bao-cao-ban-hang-theo-hang-hoa/plan.md · Spec: docs/superpowers/specs/gop-db/2026-11-23-bao-cao-ban-hang-theo-hang-hoa-design.md

## #12091 + #11888 Báo cáo thị trường theo Khu vực kinh doanh (8 báo cáo CSKH trước bán) — ĐÃ PUSH develop (api `d5499259d`, client `c4fcfdda0`), nhánh `task_12091` (api `6a624de3e`, client `f16bff706`), CHƯA gop_db (2026-11-23, @junfoke)
## Hợp đồng bán — Video HDSD xuất hàng + sửa ô chọn HĐ thiếu mốc — XONG, ĐÃ LÊN PROD TPE (2026-12-08, @namdangit)
Video ở `.plans/hop-dong/video-xuat-hang/`. Bản sửa api `5ce748359` (prod từ `9ac995b07`). Còn: bấm thử trên prod, gửi video cho kinh doanh. Chi tiết: checkpoint 08/12 cuối `.plans/hop-dong/plan.md`.

## Hợp đồng bán — Phụ lục HĐ (Đợt 4 / Phase 40) + Thanh lý chỉ người lập (2026-11-28, @namdangit)
Phụ lục: thiết kế `.plans/hop-dong/design-phase40-phu-luc.md` ĐÃ DUYỆT 28/11; plan 19 task cuối `.plans/hop-dong/plan.md` (mục "Phase 40"); CHƯA CODE. Chờ user duyệt plan + chọn cách chạy (1. Subagent-driven / 2. tự làm) + câu "làm" có phạm vi (nhánh `gop_db-phu-luc-hd`, 4 migration `2026_11_28_00000{1..4}`). Thanh lý chỉ người lập HĐ: CODE XONG ở `wt-thanh-ly-nguoi-lap` (nhánh `gop_db-thanh-ly-nguoi-lap`), CHƯA commit — chờ user báo. Bàn giao: `.plans/hop-dong/BAN-GIAO-PHIEN-28-11.md`.

## Hợp đồng bán — CTKM: rà soát Báo giá + HĐ; K3 công ty đang chọn CODE XONG, CHƯA commit (2026-11-24, @namdangit)
Rà soát CTKM báo giá ↔ ERP: khớp ERP trừ K3 (công ty xét phạm vi). User chốt: khai báo CTKM tạm để ERP; BG không trừ SL quà (trừ khi xuất KM theo HĐ); K3 phương án 1. K3 sửa ở hrm-api nhánh `gop_db-ctkm-cong-ty-dang-chon` (worktree websites/wt-hd-giam-gia, tách d0f13bb53) — `QuotationPromotionService::context()` + test `QuotationPromotionCompanyContextTest` 4/4, CHƯA commit/merge. CTKM trên HĐ (A5): đã rà soát ERP (chỉ đọc), đang hỏi câu 1 "KM trên HĐ chỉ đọc hay cho sửa" (đề xuất chỉ đọc như ERP). Tài liệu: `.plans/hop-dong/ra-soat-ctkm-bao-gia.md` (Phần I + II). B16 note làm sau (`ra-soat-dong-nhat-bao-gia-hd.md`).

## Hợp đồng bán — Rà soát đồng nhất Báo giá ↔ HĐ (A2/A3/A6/A7/A8/A9/A13) + giao diện tab màn Sửa/Xem báo giá — ĐÃ PUSH gop_db-xuat-hang-cha-con (api `d0f13bb53` · client `63b15ef04`), CHƯA deploy (2026-11-24, @namdangit)
Nhánh gop_db-hd-dong-nhat-bg (worktree websites/wt-hd-giam-gia) ⇒ merge --no-ff + push 24/11. Deploy hrm_crm phải chạy migration `2026_11_24_000001_add_delivery_address_to_hrm_contracts`. e2e 24/11: mọi ca đạt trừ ~20 ca lỗi CÓ TỪ TRƯỚC (đã đối chiếu code gốc); còn chụp lại mốc `bao-gia-bom-tu-chua` (MOC=1, chờ user). Để sau: A5 KM trên HĐ, A11 báo giá tổng, nhóm B/C/D. Tài liệu: `.plans/hop-dong/plan.md` (checkpoint 24/11) + `ra-soat-dong-nhat-bao-gia-hd.md`; UI báo giá: `.plans/gop-db/quotation-gap-0308/plan.md` Phase 6.

## Meeting + ô Người chủ trì theo CÔNG TY ĐANG LÀM (+ popup Cài hạn mức Agent, test Agent nhắc việc) — ĐÃ DEPLOY PROD TPE 23/11 (api f07d62d07 · client 1a74ad10c) (2026-11-23, @namdangit)
→ .plans/gop-db/meeting-cong-ty-dang-lam/design.md · spec docs/superpowers/specs/gop-db/2026-11-23-meeting-cong-ty-dang-lam-design.md
Trạng thái: meeting mới company_id = CurrentCompany, phòng/bộ phận giữ phòng gốc (BaseModel tự điền); ô Người chủ trì web+app theo công ty đang làm (gồm company_employees). Cùng ngày: popup Cài hạn mức Agent lấy NV theo công ty đang làm (api e528c9924 · client 4c7d57769, ĐÃ DEPLOY) + test Agent nhắc việc start_*. Chờ user thử tay trên prod (TK TPE làm ETEKPOWER). Ngoài luồng: các chỗ Assign khác còn `info->company_id`; fixture vai trò kiểu cũ ở nhiều bộ test Meeting.

## Báo giá lưu tự chứa (đồng nhất cách lưu báo giá từ BOM) — ĐỢT 1 LÊN TESTER · ĐỢT 2 CODE XONG, CHƯA PUSH (2026-11-22, @namdangit)
→ .plans/gop-db/bao-gia-luu-tu-chua/design.md · spec docs/superpowers/specs/gop-db/2026-11-22-bao-gia-luu-tu-chua-design.md
Trạng thái: chốt 4 quyết định (đồng nhất trước A1 HĐ; chuyển cả báo giá cũ; làm 2 đợt; chỉ đổi cách lưu). Spec viết xong + builder check xong (prod TPE: 11 BG BOM, 0 trúng thầu, 0 HĐ); spec + plan DUYỆT 22/11; ĐỢT 1 (T1–T5) CODE XONG 22/11 — hrm-api nhánh gop_db-bao-gia-luu-tu-chua (worktree websites/wt-bao-gia-luu-tu-chua) 2954f249a..e698bc8ad (10 commit, gồm chặn restore lệch DB), ĐÃ MERGE + PUSH gop_db-xuat-hang-cha-con dd671bde2 (22/11, test 42/42 sau merge); user chấp nhận 3 thay đổi hành vi (22/11); ĐÃ DEPLOY tester hrm_crm 22/11 (api dd671bde2 · client 0a9da156c, 35 migration gop_db chạy lẻ --path, socket restart); ĐÃ CHẠY materialize trên tester 22/11 20:32 (11 BG, 100 dòng, 8 nhóm; verify 11/11 khớp; backup storage/app/backups/quotation-materialize-20261122203259.json); còn: tester kiểm tay → prod (hỏi) + chạy lệnh (mỗi bước hỏi); Đợt 2 chờ lệnh. Nguồn: rà soát `.plans/hop-dong/ra-soat-dong-nhat-bao-gia-hd.md` mục A1.
Cập nhật 23/11: ĐỢT 2 (T6–T13) CODE XONG trên nhánh gop_db-bao-gia-luu-tu-chua — api e698bc8ad..893454240 (14 commit), client 30497ca79..c5cec6875 (2 commit), CHƯA push/merge; review từng task + review toàn nhánh + 1 đợt sửa; e2e báo giá BOM 10/10. Rehearsal đã materialize (backup hrm-api/storage/app/backups/quotation-materialize-20261122215818.json) + có BG thử E2E-BGBOM-. Deploy theo 'Checklist deploy BẮT BUỘC' cuối plan.md. ĐÃ MERGE + PUSH gop_db-xuat-hang-cha-con 23/11 (api 18a6b4552 · client c58a7398f; test Đợt 1+2 79/79 sau merge; golden bỏ qua khoá Nhóm ngành của nhánh tester) — CHƯA deploy tester. User chốt 4 thay đổi hành vi (23/11); I4 đã chạy trên hrm_erp_21_10_prod: không lỗi mới (lỗi còn lại y hệt code trước Đợt 2 / do DB thiếu mã quyền).

## Giao Nhiệm vụ theo đơn vị + công tắc nhóm "giao cho người ngoài nhóm" — ĐÃ DEPLOY PROD TPE 22/11 (api 7b9fb274c · client 2fcd5c5a5 · app develop a00b34f chưa build store) (@namdangit)
→ .plans/gop-db/phan-he-cong-viec/giao-nhiem-vu-theo-don-vi/design.md · spec docs/superpowers/specs/gop-db/2026-11-22-giao-nhiem-vu-theo-don-vi-design.md
Trạng thái: T1–T14 code xong + review toàn nhánh sạch (22/11); commit LOCAL: api 19ae41737 · client e83320286 · app a00b34f; 2 migration đã chạy db_gop_6_11; T15 chờ DB; deploy cùng đợt Vấn đề, web + app đồng thời. Worktree websites/wt-giao-nhiem-vu-don-vi, wt-tpe-app-giao-nhiem-vu-don-vi. Nhánh tách từ nhánh Vấn đề dưới đây.

## Giao việc theo đơn vị — quyền "Giao việc (Nhiệm vụ/Vấn đề) cho nhân sự" (Vấn đề trước) — ĐÃ DEPLOY PROD TPE 22/11 cùng đợt Nhiệm vụ (@namdangit)
→ .plans/gop-db/phan-he-cong-viec/giao-viec-theo-don-vi/design.md · spec docs/superpowers/specs/gop-db/2026-11-21-giao-viec-theo-don-vi-design.md
Trạng thái: đã chốt 11 câu nghiệp vụ + cách làm (bộ luật dùng chung `WorkAssignScope`); CODE XONG T1–T14 (21/11) — commit LOCAL chưa push (api c89002ba6 · client 91c9a8a7c · app 05130bc), review toàn nhánh sạch; T15 bỏ (admin tự cấp quyền, 22/11); chờ user kiểm rồi báo push + deploy web/app đồng thời (catalog-sync — skill dev đã có). Worktree websites/wt-giao-viec-don-vi, wt-tpe-app-giao-viec-don-vi.

## #12091 + #11888 Báo cáo thị trường theo Khu vực kinh doanh (8 báo cáo CSKH trước bán) — ĐANG LÀM (2026-11-20, @junfoke)
→ .plans/gop-db/bao-cao-thi-truong-theo-kvkd/plan.md (design.md + mockup #11888 cùng thư mục)
Trạng thái: 23/11 commit + push `task_12091`, merge develop. Còn: deploy dev nhớ chạy migrate + seeder (dưới); dọn dữ liệu thử local `[TEST12091]`.
⚠️ DEPLOY PROD (bắt buộc, theo thứ tự): (1) `php artisan migrate` (thêm cột KVKD vào `meetings`) → (2) chạy 1 lần `php artisan db:seed --class="Modules\Assign\Database\Seeders\BackfillMeetingProvinceSeeder"` (ghi KVKD meeting cũ + vá 535 meeting thiếu tỉnh) → (3) SQL kiểm. Chi tiết: plan.md mục "TRIỂN KHAI PROD".
⚠️ GOTCHA: tỉnh lấy theo KVKD khi KH thuộc KVKD (1.580 KH prod lệch); 2 service từng đọc DB ERP cũ (đã sửa trong task).
Spec: docs/superpowers/specs/gop-db/2026-11-20-bao-cao-thi-truong-theo-kvkd-design.md | Tóm tắt: .plans/gop-db/bao-cao-thi-truong-theo-kvkd/design.md

## #12256–#12275 QA Phân chia thị trường PB (+ NV #12268) + Giao chỉ tiêu KD #12272/#12273/#12275 — ĐÃ PUSH develop (api `af4bf7223`, client `b6bcd51f4`), CHƯA gop_db (2026-11-23, @junfoke)
⚠️ Deploy dev/prod: `php artisan migrate` (`2026_11_23_000001_add_updated_by_to_business_target_tickets`, thiếu thì danh sách giao chỉ tiêu lỗi). #12251 chỉ trả lời QA. Tài liệu: `.plans/gop-db/division-market-department/plan.md` · `giao-chi-tieu-kinh-doanh/plan.md` (Ngày 23/11).

## #12277–#12281 QA KH bán hàng + KH phát triển thị trường của NV — ĐÃ PUSH develop (api `b5f3468dc`, client `e4a74f49e`), CHƯA gop_db (2026-11-23, @junfoke)
Kèm sửa nút Xuất Excel danh sách Phiếu giao chỉ tiêu KD. Chờ user: bảng `V2BaseDataTable` co/bung cột lúc tải. Tài liệu: `.plans/gop-db/11884-11885-ke-hoach-nhan-vien/plan.md` (Ngày 23/11).

## #12258 phản hồi (popup đếm vừa cột, x ô Phòng ban/NV không bật dropdown) — ĐÃ PUSH develop (client `669cc33f9`) (2026-11-23, @junfoke)
Tài liệu: `.plans/gop-db/division-market-employee/plan.md` (Ngày 23/11).

## Bảng phân ca tổng hợp: ô lọc Ca làm việc có nút x — ĐÃ PUSH gop_db (client `c83826e27`) (2026-11-23, @junfoke)
Chưa kiểm giao diện thật (dev local lỗi `quill`). Tài liệu: `.plans/gop-db/ho-tro-van-hanh/plan.md` (Ngày 23/11).

## Danh sách đăng ký KH toàn công ty — bổ sung luồng đăng ký / gia hạn / duyệt / thông báo (phản hồi 23/11) — ĐANG THIẾT KẾ (2026-11-23, @junfoke)
Chốt Cách A (ERP giữ nguyên, bảng phụ HRM cho phiếu yêu cầu). Chờ chốt phạm vi xem. Tài liệu: `.plans/gop-db/presale-customer-registers/plan.md`.

## #12258 #12262 #12265 #12266 #12267 + #12271 QA Phiếu phân chia thị trường theo NV — ĐÃ PUSH develop (client `c749f5942`, `552c58221`; api `135fef68f`, `b6ecfbd1f`) (2026-11-21, @junfoke)
Kèm sửa CSS dùng chung `V2BaseSelect.vue` (nút x đè mũi tên ô chọn nhiều). 6 NV đang có 2 phiếu Đã duyệt — chờ user báo QA/BA dọn. Tài liệu: `.plans/gop-db/division-market-employee/plan.md` (Ngày 21/11).

## #12219 Phường/Xã thêm Khu vực kinh doanh (đồng bộ 2 chiều với màn KVKD) — ĐÃ MERGE develop (api `4348f763a`, client `20c3f19ca`), CHƯA gop_db (2026-11-21, @junfoke)
Nhánh `task_12219` (api `35abd2784`, client `bf1c99c1f`, đã push). Dev cần `migrate` (migration my-todo kéo theo từ gop_db). Tài liệu: `.plans/gop-db/business-areas/plan.md` (Ngày 20–21/11).

## #12245 – #12249 Phản hồi QA 2 BC so sánh bán hàng (khu vực ↔ thời gian) — ĐÃ PUSH develop (client `3b79eb4f0`, api `375bc2142`) (2026-11-21, @junfoke)
Giữ cách tính HRM (ERP tính sai), phản hồi QA. Kèm sửa thanh tiêu đề dùng chung `SidebarMenu.vue`. Tài liệu: `.plans/gop-db/bc-so-sanh-bh-khu-vuc-theo-thoi-gian/plan.md`.

## #12225 Dự án TKT — thanh Tiến trình nội bộ dự án — ĐÃ PUSH gop_db (api `2421c6b0a`, client `658aab752`) + develop (api `2ffb01127`, client `ccc9ffa71`) (2026-11-20, @junfoke)
Tài liệu: `.plans/gop-db/12225-tien-trinh-du-an-tkt/plan.md`.
## #12244 Xuất Excel 4 danh mục Phòng ban / Bộ phận / Chức vụ / Chức danh — ĐÃ PUSH gop_db (api `ff636b057`, client `332c30b8d`) (2026-11-20, @junfoke)
Tài liệu: `.plans/gop-db/catalog-import-export/plan.md` (Ngày 20/11).
## #12235 #12236 #12237 BC phân công phòng phụ trách thương hiệu + STT 1.1 báo cáo vận chuyển — ĐÃ PUSH develop (api `9b8766e05`, client `6b01afddc`, `0bee2c6ac`) (2026-11-20, @junfoke)
Tài liệu: `.plans/gop-db/bc-phan-cong-phong-thuong-hieu/plan.md` · `.plans/gop-db/van-chuyen-bao-cao/plan.md`.
## Làm thêm: chức vụ bị cấm vẫn lập được phiếu PHÂN CÔNG cho cấp dưới — gop_db api `f69567f4f` (2026-11-20, @junfoke)
Tài liệu: `.plans/gop-db/ho-tro-van-hanh/plan.md` (Ngày 20/11).

## Quy chế (regulation-config) dòng Dịch vụ lưu Loại giá 1 như ERP — ĐÃ PUSH develop + gop_db (2026-11-20, @nguyentrancu97)
- Lỗi: báo giá chỉ-dịch-vụ "Không tìm được quy chế phù hợp" do màn HRM lưu condition_sale_type=0 cho dòng Dịch vụ (ERP cũ ngầm lưu 1).
- Fix: hrm-api develop c5ee6418b, gop_db af52888fe; data hrm_erp_gop regulations 702, 703 sửa 0→1.
- Plan: `.plans/gop-db/regulation-config-dich-vu-loai-gia/plan.md` · Bước tiếp: deploy, user thử lại BG 65547.

## #12180 Báo cáo tồn hàng nhập xuất thẳng theo nhân viên — đổi sang khuôn báo cáo (rsum) + khối thống kê + popup chi tiết — ĐANG LÀM (2026-11-17, @khoipv)
- Chốt 17/11: thống kê chỉ ĐẾM (Phòng ban · Nhân viên · Mặt hàng + khối theo phòng ban); bấm SL tồn → popup DS hàng đang giữ; SL tồn ngay sau Tên hàng.
- Plan: `.plans/gop-db/danh-sach-hang-xuat-nhap-thang/plan.md` (Phase 6)
- **Checkpoint 17/11:** code BE + FE xong, smoke API khớp số, chưa test trình duyệt, chưa commit.

## Đồng bộ sidebar 4 phân hệ cũ (Nhân sự, Chấm công, Cơm, Tính lương) về chuẩn hub — ĐANG LÀM (2026-11-16, @khoipv)
- Chỉ đổi khung menu topbar → sidebar hub, giữ nguyên mục menu.
- **Checkpoint 16/11 (wrap up):** CODE XONG + ĐÃ PUSH develop hrm-client `e876d0237` — sidebar hub 4 phân hệ (layout 'subsystem' 212 page), tên màn trên topbar + bỏ cụm tiêu đề/breadcrumb 201 page, fix `mixins` khai 2 lần ở 2 báo cáo Cơm. Verify parse 201+ file; chưa test trình duyệt.
- Còn: user test trình duyệt; chốt đuôi "… chờ duyệt" + 9 màn human chép từ màn Công ty; nhóm Cấu hình Chấm công ẩn trên local do mã `timesheet.thong_so.configure` chưa gán vai trò.
- Tài liệu: `.plans/gop-db/dong-bo-sidebar-phan-he-cu/` · spec `docs/superpowers/specs/gop-db/2026-11-16-dong-bo-sidebar-phan-he-cu-design.md`

## #12173 Báo cáo tồn theo kho — cây Hàng hóa ▸ Kho, popup bấm số, thu cột, Excel nhanh + chọn cột (5 màn kho) — ĐÃ PUSH develop (hrm-api `7befc9ec6` merge `3b4140900`, hrm-client `6433484f2` merge `a89cce6c1`), chờ user test (2026-11-16, @khoipv)
- Plan: `.plans/gop-db/bao-cao-ton-theo-kho/plan.md` (mục "Fix — Redmine #12173")
- Checkpoint: code BE + FE xong, smoke API khớp số, Excel 129s → 19s; chờ user mở trình duyệt kiểm

## #12172 Báo cáo tồn kho theo vị trí — Nhà kho trong ô vị trí, popup bấm số, thu cột, Excel chọn cột — ĐÃ PUSH develop (hrm-api `7befc9ec6` merge `3b4140900`, hrm-client `6433484f2` merge `a89cce6c1`), chờ user test (2026-11-16, @khoipv)
- Plan: `.plans/gop-db/bao-cao-ton-kho-theo-vi-tri/plan.md` (mục "Fix — Redmine #12172")
- Checkpoint: code BE + FE xong, smoke API khớp số; chờ user mở trình duyệt kiểm

## #12170 Báo cáo - Tùy chỉnh cột (8 màn báo cáo rsum-tb) — ĐANG LÀM (2026-11-16, @khoipv)
- Plan: `.plans/gop-db/12170-tuy-chinh-cot-bao-cao/plan.md`

## Phiếu yêu cầu lắp đặt, bàn giao (ERP → HRM) — ĐANG LÀM (2026-11-16, @khoipv)

Port ERP `assemblyRequest.index?type=all` (+ lối `?type=wait-approve`). Đang khảo sát + chốt yêu cầu.
Tài liệu: `.plans/gop-db/yeu-cau-lap-dat-ban-giao/` · spec `docs/superpowers/specs/gop-db/2026-11-16-yeu-cau-lap-dat-ban-giao-design.md`.

## Báo cáo theo dõi lắp đặt - bàn giao - SC - BD (ERP → HRM) — ĐANG LÀM (2026-11-14, @khoipv)

Port ERP `customerCareReport.reportInstallDeliveryRepair` → `/customer-care/report/install-delivery-repair` (CSKH › Báo cáo).
Chốt 14/11: không quyền (y ERP), Người yêu cầu chạy thật + bỏ ô Trạng thái, có In + Excel, khuôn báo cáo rsum (HĐ ▸ phiếu giao việc).
**Checkpoint 14/11:** CODE XONG BE (`Modules/CustomerCare`, `/v1/customer-care/report/install-delivery-repair`) + FE + menu; compile + smoke HTTP đạt.
Còn: user bấm trình duyệt. Code CHƯA commit.
**Phase 2: XONG + ĐÃ PUSH develop** (14/11 hrm-api `6fa8d92b9` / client `44518bef6`; 16/11 phân trang kiểu màn danh sách + theo thiết bị, fix gọi API thừa: api `ce7fb5ce1` / client `9ef6d6e3f`). E2E 2 bộ: `e2e/tests/customer-care/install-delivery-repair-detail-{report,deep}.spec.ts` — màn CHI TIẾT `reportInstallDeliveryRepairDetail` → `/customer-care/report/install-delivery-repair-detail` (3 tab).
Tài liệu: `.plans/gop-db/bao-cao-theo-doi-lap-dat-ban-giao-sc-bd/` · spec `docs/superpowers/specs/gop-db/2026-11-14-bao-cao-theo-doi-lap-dat-ban-giao-sc-bd-design.md`.

## #12198 Dự án TKT — link mở chi tiết giải pháp — ĐÃ MERGE develop (`904aa525c` / merge `33019e371`), CHƯA gop_db (2026-11-17, @junfoke)
Chỉ FE (2 file), nhánh `task_12198`. Tài liệu: `.plans/gop-db/12198-link-giai-phap-du-an-tkt/plan.md`.

## Danh sách HSNS lọc nhiều phòng ban / bộ phận + xuất Excel theo lọc — ĐÃ PUSH develop (api `4321f62c2`, client `65601f328`); cherry-pick gop_db local chưa push (2026-11-18, @junfoke)
Tài liệu: `.plans/gop-db/hsns-loc-nhieu-phong-ban-bo-phan/plan.md`.

## Phân chia thị trường PB/NV lọc theo công ty ĐANG THAO TÁC + helper chung `CurrentCompany::id()` (30 file) — ĐÃ PUSH gop_db (api `ad5dc5743`) (2026-11-19, @junfoke)
Tài liệu: `.plans/gop-db/division-market-department/plan.md` · quy tắc mới ở `hrm/CLAUDE.md` mục Convention Database.

## Nhiệm vụ đã triển khai không đổi được Người thực hiện — ĐÃ PUSH gop_db (api `3ce0c4401`, client `fb2d67208`) + merge develop (api `3d5922f97`, client `8247cc6d5`) (2026-11-19, @junfoke)
## Mã chấm công 9 số (ETEK POWER) lưu được HSNS — gop_db api `729a7ced6` (2026-11-19, @junfoke)
## Tổng quan: quyết toán công lọc Bộ phận lỗi `part_id` — gop_db api `774762f62` (2026-11-19, @junfoke)
Tài liệu 3 mục trên: `.plans/gop-db/ho-tro-van-hanh/plan.md` (Ngày 19/11, kèm khảo sát #12091 chờ QA).

## #12231 #12232 Giao chỉ tiêu KD + kế hoạch NV (bỏ Số phiếu, khe header dính, placeholder, về danh sách) — ĐÃ PUSH develop (client `700fb01a3`) (2026-11-19, @junfoke)
Tài liệu: `.plans/gop-db/giao-chi-tieu-kinh-doanh/plan.md` (kèm testcase #11643 / #11651).

## Hồ sơ tự khai: chặn gửi duyệt khi không có thay đổi — ĐÃ PUSH develop (api `55585ddb1`, client `57eb9a078`) (2026-11-18, push 19/11, @junfoke)
Tài liệu: `.plans/gop-db/tu-khai-chan-gui-khong-thay-doi/plan.md`.

## #12171 DM khách hàng (Quận/Huyện bắt buộc, cột xuất, import Nhóm KH, SĐT tổ chức) — ĐÃ PUSH develop (api `c71048b87`, client `ac05172af`) (2026-11-18, @junfoke)
## #12215 BC số lượt SC-BD 1 khách hàng (phân cấp công ty, tùy chỉnh cột, bỏ làm tròn) — ĐÃ PUSH develop (api `0e7c6a3a1`, client `4074d86c5`) (2026-11-18, push 19/11, @junfoke)
Plan: `.plans/gop-db/customer-scope-list-page-standard/plan.md` · `.plans/gop-db/bc-so-luot-sc-bd-khach-hang/plan.md`.

## Đăng ký khách hàng — bổ sung luồng đăng ký / gia hạn / duyệt TP→BGĐ — ĐÃ MERGE develop (api 9870ae3f7, client 568df4a2d), CHƯA gop_db (2026-11-30, @junfoke)
Phản hồi QA 23/11 (không task). Spec: `docs/superpowers/specs/gop-db/2026-11-26-dang-ky-khach-hang-bo-sung-design.md`; plan `presale-customer-registers/plan.md` (Giai đoạn 2).
Nhánh `dang-ky-khach-hang` đã push (worktree `.worktrees/dang-ky-khach-hang` 2 repo). Rà soát độc lập: sửa 4 lỗi quan trọng (phạm vi tab Phiếu, khoá trạng thái khi duyệt/từ chối, lộ SĐT người liên hệ, deep-link). 61 test PASS; verify Playwright 1366 đủ luồng + bản merge (dữ liệu test đã xoá). Merge gỡ conflict với #12349 (giữ ô lọc KH select2, tìm nhanh bỏ số báo giá; cột Nguồn sắp xếp được).
Deploy: migration 4 file `Modules/Assign/Database/Migrations/2026_11_29_00000{1..4}` (3 bảng + cột `configs.customer_register_notify_days`) · `permission:catalog-sync` (3 mã mới: 2 mã duyệt + `presale.dang_ky_khach_hang.view`) · lịch `assign:remind-customer-register-expiry` 07:30 · admin cấp mã ở `/admin/roles`. ERP không đổi.

## Phản hồi QA 23/11 — 2 báo cáo so sánh số liệu BH: popup chi tiết ô số + giá trị gồm phụ lục — ĐÃ MERGE develop (api f466a38c8, client d9e13c2b2), CHƯA gop_db (2026-11-23, @junfoke)
Nhánh `fix/bc-so-sanh-popup-chi-tiet` (từ `origin/develop`, worktree `.worktrees/bc-so-sanh-popup` 2 repo), api `3208dfc10`, client `73eb621ce` + `fc7402553` (ngắt dòng số HĐ dài — popup dòng TỔNG hết tràn ngang 1366px, verify bằng ảnh).
Phụ lục gộp vào HĐ gốc (+ bổ sung − giảm, mọi loại, từ Có hiệu lực). Chi tiết: mục 7 spec 2 báo cáo. Còn: màn Danh sách đăng ký KH (khảo sát).

## Báo cáo so sánh số liệu bán hàng theo thời gian chi tiết theo khu vực (ERP → HRM) — ĐÃ MERGE develop (api 370229d99, client 56c226264), CHƯA gop_db (2026-11-18, @junfoke)

Port `report.compareContractByProvince` → `/sale/compare-contract-by-province-report` (Bán hàng › Tổng hợp & so sánh). Nhánh
`feat/bc-so-sanh-bh-thoi-gian-khu-vuc` (worktree `.worktrees/bc-so-sanh-thoi-gian`, 2 repo). Mã quyền MỚI → deploy
`permission:catalog-sync` + cấp ở `/admin/roles`. Sửa 5 lỗi số liệu ERP (nhân doanh thu quyết toán, trùng id, phụ lục DV, UNION, hỗ trợ KT đôi).
Tài liệu: `.plans/gop-db/bc-so-sanh-bh-thoi-gian-khu-vuc/` · spec `docs/superpowers/specs/gop-db/2026-11-18-bc-so-sanh-bh-thoi-gian-khu-vuc-design.md`.

## Báo cáo so sánh số liệu bán hàng theo khu vực chi tiết theo thời gian (ERP → HRM) — ĐÃ MERGE develop (api 44d2720bc, client 5ee6aa610), CHƯA gop_db (2026-11-17, @junfoke)

Port `report.compareContractByTimes` → `/sale/compare-contract-by-time-report` (Bán hàng › Tổng hợp & so sánh). Nhánh
`feat/bc-so-sanh-bh-khu-vuc-theo-thoi-gian` (worktree `.worktrees/bc-so-sanh-khu-vuc`, 2 repo). Mã quyền MỚI → deploy
`permission:catalog-sync` + cấp ở `/admin/roles`. Sửa lỗi ERP lọc status 2 (Chờ duyệt / phiếu bảo hành).
Tài liệu: `.plans/gop-db/bc-so-sanh-bh-khu-vuc-theo-thoi-gian/` · spec `docs/superpowers/specs/gop-db/2026-11-17-bc-so-sanh-bh-khu-vuc-theo-thoi-gian-design.md`.

## Báo cáo số lượt sửa chữa - bảo dưỡng cho 1 khách hàng (ERP → HRM) — ĐÃ MERGE develop (2026-11-16, @junfoke)

Port `report.warrantyRepairServiceByCustomer` → `/sale/warranty-repair-by-customer-report` (Bán hàng › Báo cáo › Tổng hợp & so sánh).
Chốt: bắt buộc quyền; ẩn thiết bị chỉ bảo hành; sửa lỗi ERP (SL ghi đè, nhân đôi, bảo dưỡng thiếu dịch vụ, NCC, ngày cuối kỳ…).
Xong + verify trình duyệt, push nhánh `feat/bc-so-luot-sc-bd-khach-hang` + merge develop (api `d51632a4c`, client `f9b8ced17`). Chưa lên gop_db. Deploy `permission:catalog-sync`.
Tài liệu: `.plans/gop-db/bc-so-luot-sc-bd-khach-hang/{design.md,plan.md}` · spec `docs/superpowers/specs/gop-db/2026-11-16-bc-so-luot-sc-bd-khach-hang-design.md`.

## Báo cáo phân công phòng phụ trách thương hiệu - hãng sản xuất (ERP → HRM) — ĐÃ MERGE develop (2026-11-16, @junfoke)

Port `assign-department-brand.reportAssignDepartmentBrands`, trang `/purchase/reports/assign-department-brands`
(Tra cứu `?type=all` ẩn In/Excel/Lịch sử · Mua hàng đủ), cả 2 kiểm quyền + phạm vi; sửa các lỗi ERP (lọc người mua, cặp có phiếu nháp bị mất…).
Trạng thái: push `feat/bc-phan-cong-phong-thuong-hieu` + merge develop (api `77e6b4ffc`, client `1e78669a5`). Lối Mua hàng để nguyên
(phân hệ Mua hàng còn ẩn, user 16/11: "sau kiểu gì cũng mở"). Chưa lên gop_db. Deploy `permission:catalog-sync`.
Tài liệu: `.plans/gop-db/bc-phan-cong-phong-thuong-hieu/{design.md,plan.md}` · spec `docs/superpowers/specs/gop-db/2026-11-16-bc-phan-cong-phong-thuong-hieu-design.md`.

## Báo cáo bán hàng theo từng mặt hàng (ERP → HRM) — HOÀN THÀNH 2026-11-13, ĐÃ PUSH develop (hrm-api `6ce0a92ab`, hrm-client `fb38e3761`) (2026-11-13, @khoipv)

Port ERP `report.summary_sale` → `/sale/sale-by-product-report` (Bán hàng › Báo cáo › Tổng hợp & so sánh). Chốt: CỘNG THÊM HĐ HRM vào nguồn cũ;
bỏ cột Bảo hành + ĐMGG; quyền 4 cấp y ERP (+platform hrm); popup chi tiết thêm NVKD + lọc + In + Excel.
**Checkpoint 13/11 (wrap up):** CODE XONG BE + FE + menu, test Playwright trình duyệt thật 16/16 đạt (spec `e2e/tests/sale/sale-by-product-report.spec.ts`), đã sửa lỗi chọn cột In của popup. ĐÃ PUSH develop 13/11. Deploy phải chạy `permission:catalog-sync`. Bộ e2e (`e2e/` không phải repo git) chỉ ở máy local.
Tài liệu: `.plans/gop-db/bao-cao-ban-hang-theo-mat-hang/` · spec `docs/superpowers/specs/gop-db/2026-11-13-bao-cao-ban-hang-theo-mat-hang-design.md`.

## #11736 Bộ lọc danh mục hiện cả danh mục đã khoá 🔒 (mọi màn port ERP→HRM) — HOÀN THÀNH 2026-11-13, ĐÃ PUSH develop (hrm-api `288108f40`, hrm-client `2651bb4fd`) (2026-11-13, @khoipv)

Ô lọc danh mục = đang hoạt động + đã khoá mà còn bản ghi CỦA MÀN dùng tới. Nền: `LockedCatalogOptions::activeOrUsed()` (BE) + `keepLockedOptions` trên field lọc (FE, sửa `V2BaseFilterFieldControl` — user đồng ý).
**Checkpoint 13/11:** CODE XONG cả 7 lô (~120 ô lọc, 95 file PHP + 92 file FE). php -l + parse FE + HTTP kernel đạt. ĐÃ PUSH develop 13/11 (commit tách riêng với #11739).
Tài liệu: `.plans/gop-db/11736-loc-danh-muc-khoa/`.

## #11739 Tiêu đề màn chi tiết Tài chính kèm mã + badge trạng thái — HOÀN THÀNH 2026-11-13, ĐÃ PUSH develop (hrm-api `288108f40`, hrm-client `2651bb4fd`) (2026-11-13, @khoipv)

35 màn chi tiết Tài chính có tiêu đề `Chi tiết <tên>: <mã>` + badge trạng thái qua `buildStatusTitle` (thêm `statusTypeHex` cho BE trả status_type bootstrap); user chốt gắn badge cả 5 màn có quyết định cũ trái quy tắc. Verify parse 42 file FE + php -l sạch. ĐÃ PUSH develop 13/11 (commit tách riêng với #11736).
Tài liệu: `.plans/gop-db/11739-tieu-de-chi-tiet-trang-thai/`.

## KH bán hàng + KH phát triển thị trường của nhân viên (ERP → HRM, #11884 + #11885) — ĐANG LÀM (2026-11-14, @junfoke)

Port 2 phiếu kế hoạch nhân viên theo demo khách (bản chốt): bỏ tầng khách hàng, nhập ở dòng Tỉnh/TP (+SL khách, +DS xuất hàng),
Tỉnh/TP theo chỉ tiêu được giao, duyệt TP → Gửi BGĐ, lấy dữ liệu chéo theo hệ số. BGĐ duyệt + sửa báo cáo ERP: đợt sau.
Trạng thái: ĐÃ PUSH `feat/ke-hoach-nhan-vien` + MERGE dev (16/11): hrm-api develop `b542a7797`, hrm-client develop `6052f391b`, TanPhatDev develop_02 `1b7dbf7c12` (merge nguyên nhánh, kéo theo commit gop_db chat/agent/#12128 — user chọn). Chờ QA dev.
Bước tiếp: dev/prod chạy migration `2026_11_14_000001_add_hrm_columns_to_employee_plans` + `permission:catalog-sync`; cấp mã duyệt NV cho TP; lên gop_db khi user bảo.
⚠️ GOTCHA: `Collection->map('intval')` biến chuỗi thành 0 (khoá làm base) — dùng closure; popup in gộp các `<br>` liền nhau.
Tài liệu: `.plans/gop-db/11884-11885-ke-hoach-nhan-vien/{design.md,plan.md}` · spec `docs/superpowers/specs/gop-db/2026-11-14-11884-11885-ke-hoach-nhan-vien-design.md`.

## Danh sách hàng xuất nhập thẳng (ERP → HRM) — HOÀN THÀNH 2026-11-11, ĐÃ PUSH develop (hrm-api `0b472de60`, hrm-client `56d08069e`) (2026-11-11, @khoipv)

Port màn ERP `warehouseInfo.productImportDirectDetails` → `/finance/import-direct-stocks` (menu Tài chính › Báo cáo hàng tồn kho + Tra cứu › Thông báo).
Chốt: quyền theo cấp y ERP (mã accounting.bao_cao_ton_hang_nhap_xuat_thang_theo_nhan_vien.view + platform hrm), phân trang theo phòng ban, cây 3 tầng.
**Checkpoint 11/11:** XONG. Smoke test BE đủ 4 mức phạm vi, Playwright 27/27 + không quyền PASS, user tự test trình duyệt xong. Đã push develop. Deploy phải chạy `permission:catalog-sync` (bật on_hrm cho mã quyền). Dữ liệu test local còn giữ (13 dòng id 15872–15884 + vai trò tạm 100216) — lệnh dọn ở plan.md T14/T15.
Tài liệu: `.plans/gop-db/danh-sach-hang-xuat-nhap-thang/` · spec `docs/superpowers/specs/gop-db/2026-11-11-danh-sach-hang-xuat-nhap-thang-design.md`.

## #12128 Xem trước file đính kèm trên mọi phiếu (ERP TanPhatDev) — ĐÃ MERGE gop_db, chờ QA (2026-11-12, @junfoke)

Trạng thái: `task_12128` (4 commit, đến `fb17375071`) → `develop_02` `02b11a8a71` + `gop_db` `5d33749939`, đã push cả 2 (12/11).
Kèm: thẻ file theo ảnh mẫu (icon màu, bấm = xem, chỉ icon tải mới tải) + sửa lỗi có sẵn gửi nhầm file khi xoá dòng ở 12 form (`track by $index`).
Scope: 1 partial `partials/common-js/file-preview.blade.php` include ở `layouts/app` — popup xem trước giống HRM (ảnh `<img>`, PDF/txt Google Viewer, Office Online) + directive `a` tự gắn 👁 cho mọi link file S3/`/uploads` (~210 màn `document-item` + ~70 link lẻ), xem cả file chưa lưu.
⚠️ GOTCHA: S3 CMC trả `octet-stream` + không CORS ⇒ không nhúng thẳng URL vào iframe / fetch. Lỗi `infdig` ở BBBGNT có sẵn từ trước.
13/11: lỗi prod PDF không xem được (Google Viewer trả rỗng + IDM chặn) → route `admin/file-preview/stream` + blob, gop_db `12bcec5a53` → `f748b8dd03` (có lỡ revert/reapply), đã push; chờ build để kiểm lại ĐNTT EG.DNTT1126.00073.
Bước tiếp: QA test trên dev; lỗi phát sinh sửa tiếp trên nhánh `task_12128`.
Tài liệu: `.plans/gop-db/12128-xem-truoc-file-dinh-kem-erp/{design.md,plan.md}` · spec `docs/superpowers/specs/gop-db/2026-11-12-12128-xem-truoc-file-dinh-kem-erp-design.md`.

## Làm lại màn Bảng định biên theo quy mô (chặn xóa khi dùng Quyết định + giao diện V2) — CODE XONG, CHỜ TEST 2026-11-12 (@cuong61n)

Khách phản ánh màn vẫn cho xóa dòng định biên khi đang dùng Quyết định. BE: cờ `is_can_delete` + chặn 423 + lọc keyword/nhóm chức vụ/chức vụ; FE: viết lại theo khuôn V2 menu ngang, bỏ ô lọc Công ty.
Tài liệu: `.plans/gop-db/department-manpower-redesign/plan.md`. Chưa làm: popup V2, Xuất Excel, Tuỳ chỉnh cột, Lịch sử.

## Xoá HĐ + QĐ tiếp nhận của 3 NV Phòng Dự án trọng điểm trên PROD — HOÀN THÀNH 2026-11-09 (@cuong61n)

Xoá 6 HĐ (592–594, 598–600/2026/HĐLĐ-TPE) + 3 QĐ tiếp nhận 153–155/2026/QĐTN-TPE của Sầm Văn Linh, Nguyễn Thế Huấn, Nguyễn Quang Tuyến. Đã sao lưu ra `~/Desktop/dns/backup_prod_xoa_hd_20261109.sql`.
Tài liệu: `.plans/gop-db/prod-xoa-hd-3-nhan-vien-dat-d/plan.md`.

## Biên bản giao nhận hàng hóa (ERP → HRM) — ĐANG LÀM (2026-11-10, @khoipv)

Port màn ERP `handoverAcceptanceProductRecord.index` (Kinh doanh › Đơn hàng - hợp đồng › Biên bản giao nhận hàng hóa `?type=all`).
Tài liệu: `.plans/gop-db/bien-ban-giao-nhan-hang-hoa/` · spec `docs/superpowers/specs/gop-db/2026-11-10-bien-ban-giao-nhan-hang-hoa-design.md`.
**Checkpoint 10/11:** CODE XONG BE (`Modules/Sale`, route `/v1/sale/handover-product-records`) + FE (`/sale/handover-product-records?type=all`,
menu Bán hàng 2 mục). Smoke test BE đủ luồng (rollback sạch). Còn: user bấm trình duyệt; thử danh sách `type=all` trên DB đã `rbac:convert`;
quyết vá ERP đọc biên bản HĐ HRM. Code CHƯA commit.

## Nghỉ việc thì xoá mã trên máy chấm công khuôn mặt + máy cơm — ĐÃ PUSH gop_db `0214e192b`, deploy prod (2026-11-07, @cuong61n)

Sự cố prod 07/11: 3 NV ETEK đầu tư → TPE, máy còn mã cũ nên chấm không lên công — đã xoá mã cũ trên 9 máy, chuyển 13 lượt chấm, chạy lại công.
Code nhánh `feat/xoa-ma-may-khi-nghi-viec` (hrm-api, từ `origin/gop_db`, CHƯA commit): job khi status→0 + lệnh `timesheet:remove-left-from-machines` lịch 01:45.
Tài liệu: `.plans/gop-db/xoa-ma-may-cham-cong-khi-nghi-viec/plan.md`.

## #12074 Cập nhật giá bán: mặc định Giá bán lẻ, Show đủ bảng giá, cấu hình cột, bảng giá độc lập — ĐANG LÀM (2026-11-09, @junfoke)

Trạng thái: ĐÃ lên origin/develop (`fda841d41`) và origin/gop_db (merge `52e795dfd`, 10/11). Fix QA 10/11 co giãn cột `5542a006c`: + `3cbebf632` (Tên 290 / Loại giá 176): ĐÃ lên gop_db `cc213ac89` (cổng chính đã duyệt), develop merge local `d6a6883cf` CHƯA push. hrm-api không đổi. Đã verify trình duyệt.
Scope: `/finance/product-prices` popover "Cài đặt bảng giá" (loại giá hiển thị + giá chính đứng đầu, lưu theo tài khoản × công ty) + cột STT + cấu hình cột; bỏ lan Bán lẻ ⇒ Theo lô/ĐL1–3 ở cả G4 lẫn Phiếu tính giá (sửa `Calc` dùng chung).
⚠️ GOTCHA: TMĐT VẪN = Bán lẻ × hệ số (issue ghi rõ "giữ nguyên logic cũ"); "Duyệt không cần tính giá" của YCHG giữ nguyên.
Issue 10/11 "Cài đặt bảng giá" lên Phiếu tính giá + dùng chung mọi màn: develop `d194baa03` (CHƯA push) → ĐÃ lên origin/gop_db `881920825` (cherry-pick, 10/11, user duyệt).
Bước tiếp: push develop (đi trước 5 commit); chưa thử nhánh Gửi duyệt.
Tài liệu: `.plans/gop-db/12074-cap-nhat-gia-ban/{design.md,plan.md}` · spec `docs/superpowers/specs/gop-db/2026-11-09-12074-cap-nhat-gia-ban-design.md`.

## Giao chỉ tiêu kinh doanh theo phòng ban + theo nhân viên (ERP → HRM, #11643 + #11651) — ĐANG LÀM (2026-11-06, @junfoke)

Port 2 phiếu `business_target_*` sang HRM theo bản mẫu QA: bỏ popup chi tiết KH (8 ô nhập thẳng), bỏ "Nhân viên mới",
thêm cấp Bộ phận (bảng mới `business_target_department_parts`). Phòng ban trước, nhân viên nạp chỉ tiêu từ phiếu phòng ban Đã duyệt.
Chốt: sửa 2 báo cáo ERP đếm KH = SUM cột nhập; ẩn menu ERP; Hủy duyệt → Đang tạo (không thu hồi); phòng phiếu NV theo ERP.

**Checkpoint 06/11 (cuối ngày):** CODE XONG 17/17 task trên nhánh `feat/giao-chi-tieu-kinh-doanh` (hrm-api, hrm-client,
TanPhatDev — tách từ `origin/gop_db`, CHƯA commit). 37 test BE xanh, Playwright local trọn luồng 2 màn, đối chiếu code ERP khớp.
Còn: review toàn nhánh + sửa; user commit; gán quyền dev/prod (8 quyền type 23 "…phiếu giao chỉ tiêu kinh doanh…"); migration
`2026_11_06_000001_create_business_target_department_parts_table`.
**Checkpoint 07/11:** review xong; đã merge phân quyền Catalog mới (`Catalog/sale.php`, bỏ seeder), sửa tên index migration quá 64 ký tự,
39/39 test trên DB prod kéo về (`gop_db_rbac`). Đang kiểm người không có quyền + bấm client. Code CHƯA commit; file test chỉ để local.
**Checkpoint 09/11:** kéo `gop_db` mới nhất (fast-forward 3 repo, không conflict) + 13 migration upstream + `catalog-sync` trên `gop_db_rbac`. 39/39 test; bấm thật trên dữ liệu prod (list/xem phiếu thật 187 phòng, tạo→gửi→duyệt→hủy duyệt phiếu 2099 có bộ phận, phiếu NV, chặn hủy duyệt khi có phiếu NV, In, Xuất Excel, menu chờ duyệt theo mã) — đạt, đã dọn dữ liệu. Người không có mã: list rỗng / show 404 / tạo 403. Bộ Finance đầy đủ còn lỗi ở test màn KHÁC chưa theo RBAC mới (cột `role_has_permissions.company_id`, `permissionCache`, `currentEmployeeIsSuperAdmin`) — không phải phần này. Còn: user commit 3 repo.
⚠️ GOTCHA: prop bảng không đặt tên `errors` (vee-validate chiếm); 2 báo cáo ERP đã SUM cột SL khách nhập sẵn — không cần sửa.
Tài liệu: `.plans/gop-db/giao-chi-tieu-kinh-doanh/{design.md,plan.md}` · spec `docs/superpowers/specs/gop-db/2026-11-06-giao-chi-tieu-kinh-doanh-design.md`.

## Phiếu yêu cầu giao việc khác (ERP → HRM) — HOÀN THÀNH 2026-11-06 (2026-11-05, @khoipv)

Port màn ERP `assignOtherRequest.index?type=all` (Bán hàng › Lắp đặt - BH - SC). Nguồn tạo Phiếu giao việc type 5 (PGV đã port).
Chốt: theo cấp y ERP (3 quyền type 23), Xoá y ERP, HĐ 2 nguồn (thêm cột `hrm_contract_id`).

**Checkpoint 05/11:** BE (`Modules/CustomerCare`) + FE (`pages/customer-care/assign-other-requests`) xong, menu Bán hàng › Lắp đặt - BH - SC, link PGV / PNKQ / Phiếu chờ giao việc đổi sang HRM. Verify: php -l, migration local, smoke API (rollback), compile FE. Còn: bấm thử trình duyệt, `permission:sync` thật, 2 việc chờ user quyết (plan T14, T15).
**Checkpoint 06/11:** sửa Redmine #12045 (duyệt PNKQ xong về danh sách, bỏ sort cột Trạng thái) và #12049; deploy cần chạy migration `2026_11_06_000001`.
Tài liệu: `.plans/gop-db/phieu-yeu-cau-giao-viec-khac/{design.md,plan.md}` · spec `docs/superpowers/specs/gop-db/2026-11-05-phieu-yeu-cau-giao-viec-khac-design.md`.

## Biên bản bàn giao sơ bộ (ERP → HRM) — HOÀN THÀNH 2026-11-06, ĐÃ PUSH develop (hrm-api `4168dde79`, hrm-client `9c5e59719`) (2026-11-04, @khoipv)

Port màn ERP `handoverRecords.index?type=all` (CSKH › Hồ sơ công việc + "Phiếu CSKH"). Chốt: không quyền (y ERP), sửa 3 lỗi ERP cả 2 bên, menu 2 chỗ, có In danh sách + In biên bản.

**Checkpoint 04/11:** BE + FE đã push develop; Playwright local PASS toàn luồng, dữ liệu test đã dọn. Vá ERP (repo erp) CHƯA commit. Smoke test API (rollback) + compile FE pass. Còn: user bấm thử trình duyệt, upload S3 thật.
**Checkpoint 06/11:** #12028 đổi nhãn Duyệt / Từ chối ở popup Lịch sử thay đổi thành "Thay đổi trạng thái" (giữ mã action, log cũ cũng ra nhãn mới).
Tài liệu: `.plans/gop-db/bien-ban-ban-giao-so-bo/{design.md,plan.md}` · spec `docs/superpowers/specs/gop-db/2026-11-04-bien-ban-ban-giao-so-bo-design.md`.

## Biên bản bàn giao nghiệm thu (ERP → HRM) — HOÀN THÀNH 2026-11-06 (2026-11-03, @khoipv)

Port màn ERP `handoverAcceptanceRecord.index?type=all` (Giao việc › Kết quả công việc) + lối phụ `?type=for-business-staff` (Tra cứu › Thông báo). Chốt: 2 nguồn HĐ (hãng + HRM), theo cấp y ERP (4 quyền type 4), nghiệp vụ y ERP, In danh sách + In biên bản.

**Checkpoint 03/11:** BE (`Modules/CustomerCare` — entity, 4 service, request, controller, route) + FE (`pages/assign/handover-acceptance-records`) xong; smoke test API (rollback) + compile FE pass. Còn: user bấm thử trình duyệt, `permission:sync` thật, quyết vá ERP đọc biên bản gắn HĐ HRM.
**Checkpoint 06/11:** xử lý phản hồi QA #12021 (màu nút Lưu nháp, câu lỗi SL nghiệm thu, căn trái câu lỗi) và fix #12060 (popup Chọn hợp đồng chỉ hiện HĐ đã xuất hết hàng).
Tài liệu: `.plans/gop-db/bien-ban-ban-giao-nghiem-thu/{design.md,plan.md}` · spec `docs/superpowers/specs/gop-db/2026-11-03-bien-ban-ban-giao-nghiem-thu-design.md`.

## Phiếu nhập kết quả (ERP → HRM) — HOÀN THÀNH 2026-11-06 (2026-11-02, @khoipv)

Port màn ERP `WrImportResults.index?type=all` (CSKH › Giao việc › Phiếu nhập kết quả). Trọn bộ 1 lần, nghiệp vụ y hệt ERP (kể cả lỗi), Duyệt KQ link ERP, ảnh S3. Code xong T0–T14 (02/11), chưa commit.

**Checkpoint 02/11:** BE + FE trọn bộ (danh sách · chi tiết · tạo · sửa · xóa · không duyệt · in/xuất · lịch sử), nối nút Nhập KQ / Xem PNKQ ở PGV, menu CSKH sau bán › Giao việc. Verify: php -l, compile, API thật (ghi trong transaction rollback). Còn: test trình duyệt, upload S3 thật, `permission:sync` 4 quyền type 24.
**Checkpoint 06/11:** #12045 duyệt xong về danh sách + bỏ sort Trạng thái; check T40 (PNKQ 9114 báo "Không tìm thấy dữ liệu" do KH id 978 không có trên dev — lỗi dữ liệu, không sửa code).
Tài liệu: `.plans/gop-db/phieu-nhap-ket-qua/{design.md,plan.md}` · spec `docs/superpowers/specs/gop-db/2026-11-02-phieu-nhap-ket-qua-design.md`.

## Phiếu giao việc (ERP → HRM) — HOÀN THÀNH, ĐÃ PUSH develop (hrm-api `4053ab27c`, hrm-client `50491b5bc`) (2026-11-02, @khoipv)

**Checkpoint 02/11:** Playwright local PASS nhóm A–E (tạo từ 5 nguồn màn chờ, chi tiết 5 type, xóa, cảnh báo chưa lưu); dữ liệu test đã dọn, DB khớp snapshot. Bỏ ô Trạng thái ở khối Thông tin KH màn chi tiết (user chốt). Còn lại: `permission:sync` thật cho 3 quyền xem; repo ERP Phase 4 chưa commit.

Port màn ERP `WrAssignTasks.index?type=all` (+ `?type=waiting_import_result`) trọn bộ: Danh sách · Chi tiết · Tạo · Sửa · Xóa(Hủy) · In/Xuất.
Màn chưa port (Nhập KQ, Duyệt KQ, HĐ bán, YC lắp đặt…) link ERP. Menu CSKH sau bán › Giao việc. 3 quyền type 24 tên nguyên văn ERP.
Tài liệu: `.plans/gop-db/phieu-giao-viec/{design.md,plan.md}` · spec `docs/superpowers/specs/gop-db/2026-10-31-phieu-giao-viec-design.md`.

**Checkpoint 31/10 (wrap up):** spec/design xong (Sửa: KHÔNG có — y ERP; mã giữ format `{cty}.PGV.{YYYY}{id6}`; sửa lỗi ERP ở cả 2 bên).
Phase 4 vá 10 lỗi ERP xong (repo erp, chưa commit, chưa bấm thử). Phase 1 BE DỪNG giữa chừng (code đã sinh, lint sạch, chưa smoke test xong — mai rà lại). Tiếp: Phase 2 BE tạo phiếu + Phase 3 FE.

## Phiếu chờ giao việc (ERP → HRM) — XONG, ĐÃ PUSH develop (hrm-api `997a67f7f`, hrm-client `d2ddb8e27`) (2026-10-31, @khoipv)

Port màn ERP `WrAssignTasks.wait` (5 tab: HĐ · PL bổ sung · Phiếu bảo hành · Lắp đặt bàn giao · Giao việc khác) → FE `/customer-care/waiting-assign-tasks`, menu CSKH sau bán › Giao việc.
Tài liệu: `.plans/gop-db/phieu-cho-giao-viec/{design.md,plan.md}` · spec `docs/superpowers/specs/gop-db/2026-10-31-phieu-cho-giao-viec-design.md`.

**Checkpoint 31/10:** user test OK. Local đã `permission:sync` + gán 2 quyền mới (2237/2238, type 24) cho role 18. Còn lại: chạy seeder
quyền trên dev/prod + admin gán quyền; hiệu năng tab HĐ (~3,5 s/trang) chờ chốt; khuôn `ArrivedNotifyList.vue` dính cùng lỗi phân trang, chưa sửa.

## Phiếu xuất hàng điều chỉnh kiểm kê (ERP → HRM) — ĐÃ PUSH `develop`, Playwright local PASS (2026-10-30, @khoipv)

Push: hrm-api `caf2abf87` · hrm-client `7a2880d5f`. Còn chạy seeder quyền trên môi trường.

Port màn ERP `inventoryExport` (bảng `inventory_exports`, mã `PXHĐCKK-`) sang `/finance/inventory-exports` — bước Kế toán kho
sau Phiếu xuất kho ĐCKK, chép khuôn màn Phiếu nhập hàng ĐCKK. User chốt 30/10: KHÔNG bút toán (y ERP — ERP nhân cột không tồn
tại ⇒ 0), còn lại y màn nhập. Tài liệu: `.plans/gop-db/phieu-xuat-hang-dieu-chinh-kiem-ke/{design.md,plan.md}` · spec
`docs/superpowers/specs/gop-db/2026-10-30-phieu-xuat-hang-dieu-chinh-kiem-ke-design.md`.

## Phiếu nhập hàng điều chỉnh kiểm kê (ERP → HRM) — XONG, ĐÃ PUSH develop (hrm-api `ef113e688`, hrm-client `f242fa9d6`) (2026-10-30, @khoipv)

Port màn ERP `inventoryImport` (bảng `inventory_imports`, mã `PNHĐCKK-`) sang `/finance/inventory-imports` — bước Kế toán kho
sau Phiếu nhập kho ĐCKK. User chốt 30/10: quyền y ERP, menu Tài chính › Nhập hàng + nút ở phiếu nhập kho mở màn HRM, màn Thêm
có ô chọn phiếu, lỗi ERP giữ nguyên. Tài liệu: `.plans/gop-db/phieu-nhap-hang-dieu-chinh-kiem-ke/{design.md,plan.md}` · spec
`docs/superpowers/specs/gop-db/2026-10-30-phieu-nhap-hang-dieu-chinh-kiem-ke-design.md`.

**Checkpoint 30/10 (wrap up):** BE `Modules/Finance` (`InventoryImport*`, service chung mới `AccountingStockWriter` +
`ProductImportPriceReader`, 2 quyền xem type 8 trong seeder chung) + FE `pages/finance/inventory-imports` + menu Tài chính; nút
"Tạo phiếu nhập hàng" ở Phiếu nhập kho ĐCKK mở màn HRM. Đã test Playwright toàn luồng (dữ liệu test đã dọn) + user test OK.
Tiếp theo: chạy seeder quyền; commit khi user yêu cầu. Việc treo xem `plan.md` checkpoint cuối.

## Hạch toán dịch vụ HDDV (phía BÁN): YCHTDV + Phiếu hạch toán — XONG + COMMIT/PUSH develop 2026-10-31 (@dangquang)

Port màn ERP `admin/customer-care/wr_accounting_service_requests?type=all` → HRM
`/finance/wr-accounting-service-requests`. Phía BÁN dịch vụ (chuỗi "Bán Dịch vụ", 4 mục menu sẵn ở
`finance.js:302-313`). Bản song sinh phía MUA đã port (`buy-service-accounting-request`) = khuôn chuẩn.
- Bảng `wr_accounting_service_requests` + `wr_accounting_service_request_costs` (ERP sở hữu, CHƯA có
  model HRM) → không migration. Phiếu tạo TỪ HĐ DV (`wr_service_contracts`, đã có model HRM), chi phí
  tính sẵn từ HĐ (trừ phụ lục PL_GIAM), màn chỉ-đọc chi phí — KHÔNG có SL còn lại.
- Chốt (call của tôi, user "làm đi"): 1 loại; 4 quyền mới guard api `type 23` group 'Yêu cầu hạch toán
  dịch vụ HDDV' (3 cấp xem + Hạch toán dịch vụ HDDV); phân hệ chính Bán hàng; status 1/2/3 (Đang
  tạo=xám); tạo chỉ từ HĐ qua `?wr_service_contract_id=`; **link màn chưa-port (Số hợp đồng, Hạch toán
  chi phí→phiếu #2) để TRỐNG** (khác bản MUA mở ERP — chờ user chỉnh nếu muốn); không bản in; có Excel.
- Trạng thái: **XONG CẢ 2 MÀN + đã commit/push `develop`**.
  - **Màn 2 — Phiếu hạch toán dịch vụ HDDV** (`wr-accounting-services`, phía ghi sổ): BE entity+list+show+export
    (Phase 1), posting + store + lật nguồn YCHTDV (Phase 2, feature test đối chiếu số ERP 3/3 pass), FE
    list/chi tiết/hạch toán-preview (Phase 3, verify Playwright). **Nối link YCHTDV → create?wr_accounting_service_request_id=**.
  - Commit 2026-10-31: hrm-api `06b01e074`, hrm-client `51f44677b` (fast-forward, stage chọn lọc đúng file feature;
    KHÔNG đụng thay đổi lạc còn trong working tree hrm-client: bonus-component docs đã xóa + SupplierReturnSearchModal.vue).
- Tài liệu: YCHTDV `.plans/gop-db/wr-accounting-service-request/{design.md,plan.md}` · Phiếu hạch toán
  `.plans/phieu-hach-toan-dich-vu-hddv/{design.md,plan.md}` | Spec:
  `docs/superpowers/specs/gop-db/2026-10-30-wr-accounting-service-request-design.md`.
- TREO: 2 thay đổi lạc trong working tree hrm-client (bonus-component docs xóa, SupplierReturnSearchModal.vue) chờ user chốt xử lý.

## Điều chuyển kho CHI NHÁNH (type 7) — Phase A (xuất) + Phase B (nhập đóng vòng) XONG (2026-10-23), LOCAL develop, chờ user chốt tích hợp

Port loại **điều chuyển chi nhánh = 7** ERP→HRM (nối tiếp nhóm điều chuyển: type 5 cùng thủ kho → type 6 nội bộ → **type 7 chi nhánh**). Chuỗi: YCXH → ĐNXK → PXK (xuất, ×hệ số chi nhánh) → tự sinh YCNH cty ĐÍCH → ĐNNK → PNK → Phiếu nhập hàng (đóng vòng PYCCH) → [PPBHĐC = Phase C].

**Phase A — export-side BE (2026-10-22, HEAD hrm-api `7c00ea709` LOCAL):** `finalizeBranchTransferExport()` (YCXH→5 + is_completed, PTR→7, tự sinh YCNH type 7 cty ĐÍCH × hệ số chi nhánh); final review opus bắt 1 lệch (org YCNH theo người lập YCXH/cty đích) → fix boot hook `ProductImportRequest` gate type 7; re-review APPROVED, test 3/3.

**Phase B — import-side đóng vòng (2026-10-23, 5 commit LOCAL trên `develop` atop `ba65bbe44`):** `678d6b22c` B1 (ProductImportService: mở type 7 ở buildDetailsByType + resolveAccountingService=OtherProductImportAccountingService empty-success + editableTypes) · `9eccacd4f` B2 (WarehouseImportRequestService::createFromImportRequest: **PYCCH→8** khi duyệt YCNH, = ERP approve :1555-1559) · `08ddb6607` B3+B5 (ProductImport::updateWarehouse nhánh type 7: **PYCCH→11** khi lập Phiếu nhập hàng + nhập thẳng ghi `product_import_direct_details` theo `PYCCH[0].created_by`, = ERP :1795-1806) · `a940b0cce` B4 (**GỠ mốc PYCCH→9 lệch** ở `approveRequest` — ⚠️ HÀM DÙNG CHUNG, chỉ xoá nhánh `if type===7`, giữ `$per` + nhánh type 6 nguyên vẹn; ERP KHÔNG đụng PYCCH lúc duyệt ĐNNK) · `ef86ae82f` B6 (`Type7BranchTransferImportTest` 4 test PASS / 18 assertion).
- SDD: mỗi task fresh implementer + task review (SPEC+QUALITY ✅). **Final whole-branch review (opus): APPROVED** — data GIỐNG ERP, 0 lệch-ERP làm sai; grep toàn repo chỉ còn 3 điểm ghi `product_transfer_requests.status` (→7 ở ProductExportService:1093, →8 ở WarehouseImportRequestService, →11 ở ProductImport), KHÔNG còn →9. Hạch toán type 7 = Other empty-success (ERP getDataCreateDept không case 7). Idempotency ghi kép khi gọi lại updateWarehouse = GIỐNG ERP (không guard ngoài status).
- Chạy test: `vendor/bin/phpunit Modules/Finance/Tests/Feature/Type7BranchTransferImportTest.php` → OK (4 tests, 18 assertions). ⚠️ `php artisan test --filter` ra "No tests executed" (phpunit.xml chỉ quét ./tests).
- **Phase C — PPBHĐC (phân bổ) ĐANG LÀM — plan xong, bắt đầu SDD (2026-10-23):** design `design-phaseC.md` xong + **user CHỐT A/A/A** (Q1 nút "Phân bổ hàng" trên chi tiết Phiếu nhập hàng · Q2 gate bằng method entity, KHÔNG quyền mới · Q3 làm trọn FE). Plan C1–C5 đã append vào `plan.md` (C1 Entities+ProductImport helpers · C2 validateDetails/syncDetails/approve · C3 Service/Controller/routes/FormRequest+is_can_allocate · C4 FE nút+màn phân bổ · C5 feature test). Bảng `transfer_product_allocations`(+details) có sẵn DB chung (KHÔNG migration), status 12 'Đã phân bổ' + `allocated_qty` fillable + FE render sẵn status 12. Điểm port chính: prepick ghi qua `PrepickStockService::addLot`, lô theo `WarehouseImportLot` (parent_id=warehouse_import_id), company_id prepick = **cty ĐÍCH** (product_import->company_id), status=12 cho MỌI PTR của PXK, notification HOÃN pass F2. **ĐANG chạy SDD, GIỮ LOCAL.**
- **CÒN LẠI (phase sau):** Phase D (DeliveryTrip cost + in %VAT + biên bản), Phase E (FE rà), Phase A-prepick (cần spike). FE xuất/nhập type 7 + ghép/tách + đóng gói + in biên bản + legacy 1/2/11/13.

Tài liệu: `.plans/gop-db/ycxh-dieu-chuyen-chi-nhanh-type7/{design.md,plan.md}` + ledger SDD. **LOCAL trên `develop`, CHƯA push/merge** (chờ user chốt — khuyến nghị GIỮ LOCAL như các phase trước). HEAD hrm-api: `ef86ae82f`.

## Xuất điều chuyển kho NỘI BỘ (type 6) — BE + ĐIỂM NỐI + FE XONG (2026-10-22), LOCAL develop, chờ user chốt tích hợp

Port loại **XUAT_DIEU_KHO_NOI_BO = 6** ERP→HRM (nhóm "điều chuyển": type 5 cùng thủ kho XONG → type 6 nội bộ → type 7 chi nhánh sau).
Chuỗi: YCXH → ĐNXK → PXK (hạch toán xuất) → **tự sinh YCNH** → ĐNNK → PNK → hạch toán nhập → kết thúc (YCXH 14→15/16→17→18→19→5).
4 quyết định đã xác minh từ ERP: D1 KHÔNG bút toán · D2 trừ tồn vật lý + hold/prepick theo người yêu cầu · D3 duyệt ĐNNK = thủ kho kho đích, canCancel loại type 6 · D4 YCNH không gán receiver_id.

**ĐÃ XONG (BE + điểm nối, SDD 4 task + final review opus):** (1) hằng `XUAT_DIEU_KHO_NOI_BO=6` ở `ProductExportRequest`+`WarehouseExportRequest` (Assign); (2) posting type 6 trả empty-success `[true,[],'']` như loại 12/99 (D1 — không bút toán); (3) **điểm nối** `ProductExportService::finalizeInternalTransferExport()` dispatch từ 2 path (createFromWarehouseExport sau type-14, createFromProductExportRequest sau type-15): **(0) ghi ngược** `exported_qty += qty` / `base_exported_qty += export_qty` về `product_export_request_details` (bám ERP `ProductExport::updateWarehouse:1856-1874`, cộng dồn atomic — F1 final-review bắt, đã vá), **(1)** YCXH→14 CHO_DUYET_NHAP + is_completed + logStatusChanged, **(2)** tự sinh YCNH type 6 ở `import_warehouse_id` (kho đích) status 2 currency VNĐ (D4: không receiver_id), **(3)** chi tiết YCNH supplier_price = export_price × unit_coefficient.
- **4 commit LOCAL trên `develop`** (HEAD `9e40d7c6f`): `5b5515ed6` (const) · `7ad0749f5` (posting + test) · `be60983f5` (điểm nối + test) · `9e40d7c6f` (F1 ghi ngược + test). Test `Type6InternalTransferExportTest` PASS 2 tests / 19 assertions trên LOCAL `erp_hrm_check`.
- **F2 (notification)** = lệch CÓ CHỦ Ý: ERP bắn Notification+Redis, HRM chưa port — nhất quán với mọi finalize anh em; port chung một pass sau theo `notification-convention`.
- **FE XONG (2026-10-22, commit hrm-client `56f5f492f`, +8 dòng `ProductExportRequestForm.vue`):** màn YCXH dùng chung — dropdown loại 6 + field "Kho nhập" (`import_warehouse_id`) đã có sẵn; THÊM validate submit-time kho nguồn≠đích báo **"Cần chọn khác kho xuất."** (bám ERP `different:warehouse_id`). Verify Playwright PASS 2 chiều (cùng kho→báo đỏ+không submit; khác kho→clear). KHÔNG màn/menu mới (ERP không có màn riêng type 6).
- **CÒN LẠI (phase sau, chưa làm):** type 7 chi nhánh; notification pass chung (F2).
Tài liệu: `.plans/gop-db/ycxh-dieu-chuyen-noi-bo-type6/{design.md,plan.md}` + ledger SDD. **Làm LOCAL trên `develop`, CHƯA push/merge** (chờ user chốt — khuyến nghị GIỮ LOCAL). HEAD: hrm-api `9e40d7c6f` · hrm-client `56f5f492f`.

## Chặn lập HĐ khi hàng hoá chưa đủ điều kiện tính DSTC (2026-10-21) — CODE + TEST XONG, CHƯA COMMIT

Tiếp nối feature "Hệ số DSTC chuyển enum→product_natures". Chặn **lập HĐ (mới + phụ lục)** trên CẢ
ERP + HRM nếu dòng hàng hoá: chưa gắn tính chất / tính chất chưa khai hệ số / hệ số = 0; HĐ dịch vụ:
dòng "Dịch vụ" (nature 0) phải > 0. **HƯỚNG 2** (chốt 2026-10-21): chặn cả HĐ MỚI lẫn phụ lục.

- Worktree: ERP `.worktrees/erp-dstc`, HRM `.worktrees/hrm-api-dstc` — cùng nhánh `feat/chan-lap-hd-chua-he-so-dstc` (off `origin/gop_db`).
- Kiến trúc: **BE-only**. ERP guard tầng controller TRƯỚC `DB::beginTransaction()` (`[bool,message]→responseErrors`, vì catch controller nuốt message exception) qua **trait** `ValidatesProductNatureDstc` (dùng chung `FirmContractService` + `ZTFirmContractService`; `Principle*` kế thừa). HRM guard đầu service ném `ValidationException::withMessages` (422).
- Helper `ProductNatureDstcCoefficient` (2 repo): THÊM `validateProducts`/`validateService` phân biệt `no_nature`/`no_config`/`zero_coef`; GIỮ NGUYÊN `forProduct/forService/forNature` (ERP `forNature` refactor nội bộ dùng `cachedMap`+`array_key_exists`, byte-equivalent).
- **HĐ DỊCH VỤ ĐÃ CĂN GIỐNG ERP (user chốt 2026-10-21 "sửa cho giống erp", Task 11 — ĐẢO LẠI quyết định "lệch cố ý" trước đó):** trước đây HRM `priceCoefficients()` định giá MỌI dòng bằng `forService(nature 0)`+pt99 → guard chỉ validate nature 0. GIỜ bám ERP theo từng loại dòng: dòng dịch vụ/công (`syncProducts` main, `choose_services`, `extend.services`) dùng `serviceCoefficients()` = `forService(nature 0)`+pt99; vật tư/hàng thật (`choose_product_items`, `extend.services.products`, `merchandises`) dùng `productCoefficients($product_id)` = `forProduct`+pt1 — khớp ERP `WrServiceContract.php` 1222/1270/1340/1433/1459/1524. Guard `assertServiceDstcConfigured(array $data)` GIỜ validate CẢ nature 0 LẪN từng product thật (gom id từ 3 path trên; HRM dùng key `choose_product_items`, khác ERP `products`), message khớp ERP `validateServiceContractDstc` (header + bullet `• Dòng "Dịch vụ"` + bullet từng hàng). 2 app giờ ĐỒNG NHẤT.
- HRM Assign HĐ hàng hoá (`ContractService::createFromQuotation`) dùng `forProducts` per-product → guard `collectDstcProductErrors` validate từng product (hàng tạm `erp_product_id` NULL → `no_nature`, chặn).
- ERP wiring (reconcile T10): `validateProductNatureDstc` ở **11 controller** hàng hoá (Firm/Principle/Ztec/addition+regular annex/CRM); `validateServiceContractDstc` ở **3 controller** HĐ dịch vụ (WarrantyRepairContracts + Annex + AdditionAnnex), store+update mỗi cái. Không sót.
- Phát hiện: `FirmContractAnnexService` (phụ lục thường) KHÔNG tính lại DSTC → guard ở đó là no-op vô hại (vẫn thêm để honor HƯỚNG 2).
- Tài liệu: `.plans/gop-db/chan-lap-hd-chua-he-so-dstc/{design.md,plan.md}`.
- **Trạng thái: T1-T11 XONG.** ERP helper+trait+14 wiring + HRM helper+2 guard (goods ContractService, service WrServiceContractService store+update) đã code, `php -l` sạch. **Task 11 (căn pricing HĐ dịch vụ HRM giống ERP + mở rộng guard) XONG:** 4 method hệ số (`currentCompanyId`/`priceTypeCoefficient`/`serviceCoefficients`/`productCoefficients`) thay `priceCoefficients()`; 3 sync method wired per-line; guard nhận `$data` validate nature 0 + product thật. Test: ERP t6.php (service guard) + HRM t8.php (goods, 11 assert PASS) + t9b.php (pricing per-line 5 ca: service=forService+pt99 vs product=forProduct+pt1 PHÂN KỲ; guard 10 ca: merchandise/choose_product_items/extend products zero_coef + no_nature + nature0 thiếu + header + đa bullet — tất cả PASS). **ĐÃ COMMIT + PUSH 2026-10-21** (HRM `a21fe2215`, ERP `2c25ce9d3a`, nhánh `feat/chan-lap-hd-chua-he-so-dstc` push lên origin cả 2 repo). CHƯA runtime-verify UI (chờ lệnh user).

## Tài liệu TC + HDSD theo form mẫu của team (2026-08-13)

Sinh lại **testcase** theo form mẫu chuẩn (17 cột, 2 khối summary DNS/TP) và **HDSD Word**
cho **7 màn chuyển phân hệ của @junfoke** — tổng **623 test case** và **7 file HDSD**.
Ảnh HDSD chụp thật trên cổng dev `hrm-crm.eteksofts.com` (22 ảnh, chỉ để local).

| Màn hình | TC | P0 | HDSD |
| --- | --- | --- | --- |
| Danh mục tiền tệ | 117 | 49% | 17 trang |
| Danh mục tài khoản | 128 | 66% | 16 trang |
| Danh mục loại tài khoản | 104 | 61% | 16 trang |
| Cấp dịch vụ bảo dưỡng | 75 | 56% | 11 trang |
| Danh mục ghi chú kiểm tra bảo dưỡng | 75 | 55% | 11 trang |
| Danh mục serial thiết bị làm dịch vụ | 67 | 63% | 11 trang |
| Cập nhật nhanh giá dịch vụ | 57 | 63% | 11 trang |

Đóng gói thêm 2 engine dùng chung vào skill (trước đây mỗi feature phải nhân bản ~1.300 dòng):
`.claude/skills/testcase-documenter/assets/tc_engine.py` và
`.claude/skills/hdsd-documenter/assets/hdsd_engine.py`.
Generator của từng màn nằm cùng thư mục tài liệu (`gen_testcase*.py`, `gen_hdsd*.py`).

Đã xóa 2 file `testcase.xlsx` bản cũ (format 15 cột, gộp nhiều màn) ở `finance-account-catalog` và
`customer-care-maintenance-catalogs` — user chốt 2026-08-13, thay bằng file tách theo từng màn.

## Tài liệu SRS + Testcase (2026-08-07)

Đã sinh `srs.html` + `srs.docx` + `testcase.xlsx` cho **6 màn nghiệp vụ của @junfoke**
(tổng 438 test case, P0 54-62%).
Bám code thật: validation lấy từ Request class, schema từ Entity, API từ Routes, business rule từ Service.

| Feature | TC | Feature | TC |
| --- | --- | --- | --- |
| finance-account-catalog | 98 | customer-care-cost-catalog | 82 |
| finance-currency-catalog | 68 | customer-care-serial-catalog | 58 |
| customer-care-maintenance-catalogs | 74 | customer-care-service-price-config | 58 |

**Chưa sinh:** `bank-account-catalog` và `customer-care-services-catalog` (của @khoipv — chủ feature tự làm);
nhóm hạ tầng/refactor (tach-phan-he-erp-hrm, bo-sung-menu-phan-he, chuyen-code-phan-he,
customer-cut-mysql2, banks-cut-mysql2) — không phải màn nghiệp vụ.

⚠️ **2 việc phát hiện khi soát code để viết tài liệu:**

1. `PermissionsTableSeeder` khai TRÙNG quyền tiền tệ: id 1115/1116 và 1117/1118 cùng `name` cùng guard `api`
   → chạy seeder trên DB sạch sẽ nổ lỗi trùng khóa. Cần bỏ 1 cặp.
2. `bank-account-catalog` (@khoipv) có design.md + plan.md, code đã xong nhưng **chưa có mục trong STATUS.md này**
   → nhờ @khoipv bổ sung.

⚠️ **13/10/2026 — route lịch sử dùng chung chưa gate quyền (phát hiện khi soát feature hàng hoá, N64):**
`GET /api/v1/catalog-histories/{table}/{id}` (hrm-api `routes/api.php:44-47`, `CatalogHistoryService::TABLES`) chỉ cần đăng nhập, không kiểm quyền, không lọc công ty
⇒ đọc được lịch sử ~90 bảng, gồm phiếu thu/chi, UNC, tài khoản ngân hàng, công nợ đầu kỳ (có số tiền), chỉ cần đoán id. User 13/10: làm SAU, việc riêng
(hướng: khoá `permission` cho từng mục TABLES nhạy cảm + lọc công ty). Phần hàng hoá/giá đã an toàn (`GATED_TABLES`).

⚠️ **13/10/2026 — ERP trang xem YC xuất hàng lộ số liệu tài chính hợp đồng (N80, phát hiện khi soát N77):**
`warehouse/product_export_requests/{id}/show` nhúng nguyên khối hiệu quả HĐ vào JSON trang (`cost_price` = tổng giá vốn HĐ, hoa hồng, chi phí…;
VD PYCXH-40338 293.126.007) ⇒ người xem phiếu (kho) xem mã nguồn là thấy. User 13/10: làm SAU, việc riêng (thu gọn dữ liệu HĐ nhúng trang, rà các màn kho tương tự).

## Đang làm

- chat / **#116 Tài nguyên hội thoại: Ảnh / Tệp bấm tới tin nhắn gốc** → @cuong61n → .plans/gop-db/issue-116-chat-tai-nguyen-toi-tin-nhan/
  Trạng thái: ĐÃ SỬA FE 10/12 (`ChatSidePanel.vue`, worktree gop_db-client), đã kiểm Playwright :3002 + app iPhone 15 (app có sẵn), chưa commit.
- human / **Khoá danh mục Công ty ERP → điều hướng HRM /human/company** → @dangquang.tom → .plans/gop-db/khoa-danh-muc-cong-ty-erp/
  Trạng thái: ĐÃ PUSH gop_db 09/12 (api 5559e0a10 · client 1d0327bab · ERP d80e166307). Không migration. Chưa kiểm trình duyệt ERP.
- sale / **Chuyển nốt cấu hình màn Sửa công ty + Quy chế công ty ERP sang HRM Quy chế - Cấu hình, ẩn ô không dùng** → @dangquang.tom → .plans/gop-db/chuyen-not-cau-hinh-cong-ty-erp/
  Trạng thái: ĐÃ PUSH gop_db 09/12 (api 3edf9731d · client 1e872cc3b · ERP 17e11458e6). Không migration, không quyền mới. Chưa kiểm trình duyệt màn Sửa công ty ERP (không đăng nhập được ERP local).
- hạ tầng / **Chuyển cổng Toyota Sông Lam từ `tpe` sang `gop_db`** → @cuong61n → .plans/gop-db/toyota-len-gop-db/
  Trạng thái: KHẢO SÁT XONG 07/12 (chỉ đọc server + DB). Bước tiếp: diễn tập dựng DB trên local rồi mới chạy PROD.
- popup-chung / **#12503 Đồng bộ popup Không duyệt / Hủy duyệt theo khuôn Chuyến xe khác (toàn bộ màn port ERP)** → @khoipv → .plans/gop-db/12503-popup-khong-duyet/plan.md
  Trạng thái: ĐÃ PUSH develop 08/12 (client `ae6227a03`, api `d75780ba8`) — helper mới `$rejectReason` + ~60 file client, Phiếu chi gộp 1 ô. Chờ user kiểm trình duyệt (restart nuxt vì thêm plugin) + quyết 4 mục "Còn mở" trong plan.
- human / **#12490 Danh mục ngân hàng — popup Tạo/Sửa (lỗi hiện đủ, nút × ô nhập, nút tải logo trong khung, phân trang Tra cứu)** → @khoipv → .plans/gop-db/12490-danh-muc-ngan-hang/
  Trạng thái: ĐÃ PUSH develop 08/12 (client `aca58fc9b`), thêm prop `clearable` vào V2BaseInput (user duyệt). Chờ user kiểm trình duyệt.

- purchase / **Danh mục cảng đến - Cảng đi + Điều kiện giao hàng + Địa chỉ lấy hàng + Danh sách loại hình XNK (port ERP `Port`, `ShippingCondition`, `PickUpAddress`, `ImportExportType`)** → @dangquang.tom → .plans/gop-db/danh-muc-cang-dkgh/
  Trạng thái: 3 màn đầu LÊN DEV 02/12 (api develop `7c05473c9`, client develop `dd34e0fdc`). Loại hình XNK LÊN DEV 03/12 (api develop `b96181409`, client develop `81ba23cd0`; gỡ xung đột với 4 danh mục của khoipv `c4e9dca6d`, giữ cả hai; 36 test xanh trên cây đã merge). Deploy dev: `php artisan migrate` (1 migration `pick_up_addresses`) + `permission:catalog-sync` + cấp 4 mã ở /admin/roles. Chưa lên gop_db. Không có task Redmine. Treo: CSS chung ép nền trắng select2 khoá (user để sau); ERP địa chỉ lấy hàng xoá-ghi-lại + chưa lọc Khóa (khao-sat.md mục 4).
  Khảo sát + quyết định: khao-sat.md cùng thư mục
- finance / **Khai báo Chương trình khuyến mại (port ERP newComboCategory) + duyệt 1 cấp theo công ty** → @dangquang.tom → .plans/gop-db/khai-bao-ctkm/
  Trạng thái: CODE XONG Task 1-8 (01/12) trên nhánh `khai-bao-ctkm` tách origin/gop_db, ĐÃ push nhánh + LÊN DEV 02/12 (api develop `bf460b248`, client develop `6de80f72c`, ERP develop_02 `66427525b5` cherry-pick riêng commit menu) — api `8a5c3aa7f` (worktree `.worktrees/khai-bao-ctkm`), client `96c1415e3` (worktree cùng tên), ERP `TanPhatDev` inner `647f851515` (chỉ đổi 2 link menu). 31 test BE xanh; Playwright 2 tài khoản đạt; review toàn nhánh xong (đã sửa 4 lỗi). Test UI toàn bộ 01/12 chiều (3 TK: tạo/duyệt/không quyền, S3 giả lập): đạt, sửa thêm 4 lỗi FE (popup Từ chối nhân đôi, ô phạm vi chi tiết trống, API gọi 2 lần khi về trang 1, cột cắt chữ). Chờ test trên dev; deploy dev cần: migrate 2 bảng Finance + `permission:catalog-sync` + cấp `sale.khuyen_mai.manage`/`.approve` ở /admin/roles. Chưa lên gop_db. Không có task Redmine (chuyển đổi).
  Deploy: migrate 2 bảng `hrm_combo_category_requests|histories` (Modules/Finance 2026_12_01_00000{1,2}); catalog-sync (mã mới `sale.khuyen_mai.approve` + `hrm` cho `sale.khuyen_mai.manage`); cấp quyền ở /admin/roles; ERP deploy sau HRM.
  Spec: docs/superpowers/specs/gop-db/2026-12-01-khai-bao-ctkm-design.md | Tóm tắt: design.md cùng thư mục

- chat / **#110 Chat gửi danh thiếp (tham khảo Zalo)** → @cuong61n → .plans/gop-db/chat-gui-danh-thiep/plan.md
  Trạng thái 02/12: BE + web ĐÃ DEPLOY PROD (api 3e76fcccf, client 2739c10e6, E2E web 47/47). App đã push develop 7881d0b, CHƯA phát hành, chưa test tay Android/iOS.
  Bước tiếp theo: test tay app Android + iOS; user chốt màu đầu thẻ app (#225AA6 vs #0E8FA8); phát hành app khi user bảo.

- assign / **Báo giá / Hợp đồng nguyên tắc HRM** → @dnsnamdang → .plans/gop-db/hop-dong-nguyen-tac/design.md · spec docs/superpowers/specs/gop-db/2026-12-03-hop-dong-nguyen-tac-design.md
  Trạng thái 04/12: Đợt 1 + Đợt 2 CODE XONG trên nhánh gop_db-hop-dong-nguyen-tac (api 1c2f2a37d · client 4290e1939), CHƯA push (user chọn). Bàn giao: .plans/gop-db/hop-dong-nguyen-tac/HANDOFF.md. Tiếp: user chọn viết Đợt 3 ĐHNT hoặc merge/push.

- finance / **#12319 Mã công ty đứng đầu mã phiếu (28 nơi sinh mã các màn @khoipv)** → @khoipv → .plans/gop-db/12319-ma-cong-ty-dau-ma-phieu/plan.md
  Trạng thái: ĐÃ PUSH develop 30/11 (api `80a55c422`), chưa tạo phiếu thật qua trình duyệt. Cùng đợt push: #12335 (migration `2026_11_30_000001`), #12339, #12326/#12331, #12341, #12350, #12329.

- assign / **#10972 Gia hạn/kết thúc sớm PCT theo Đối tượng (Tất cả nhân viên / Chỉ mình tôi) + ngày kết thúc riêng từng nhân viên** → @junfoke → .plans/gop-db/10972-gia-han-ket-thuc-som-theo-doi-tuong/plan.md
  Trạng thái: ĐÃ PUSH 26/11 — nhánh `task_10972` (api `164db9d4d`, client `b32866181`); develop chỉ cherry-pick commit task (api `8adbbf6d5`, client `4cfead048`), CHƯA gop_db. Test BE + Playwright 3 màn ĐẠT. Deploy dev: chạy migration `2026_11_26_000001`.
  ⚠️ GOTCHA: `syncEmployee()` xoá-tạo lại nhân viên ⇒ cột mới ở assign_request_employees phải mang sang tay. Nuxt bật từ cwd ổ `d:` chữ thường ⇒ build lỗi quill.
  Spec: docs/superpowers/specs/gop-db/2026-11-26-10972-gia-han-ket-thuc-som-theo-doi-tuong-design.md | Tóm tắt: design.md cùng thư mục

- ui / **#12294 Đồng bộ UI tiêu đề khối (nền trắng, bo 8px, căn giữa dọc, CreatorInfoLine)** → @khoipv → .plans/gop-db/12294-dong-bo-tieu-de-khoi/plan.md — CODE XONG 25/11 (hrm-client 36 file, chưa commit), chờ kiểm trình duyệt
- **Vá lỗ hổng quyền đọc Công việc · Chấm công · Lương · CSKH trước bán** — #1–#20 (→ .plans/gop-db/va-lo-hong-quyen-doc/ghi-chu.md). Đợt 1 #6 Task + #17 Issue BƯỚC 1 "chỉ ghi log" CODE XONG 12/11 (worktree websites/wt-quyen-xem-task nhánh gop_db-va-quyen-xem-task-issue, CHƯA commit) — plan.md cùng thư mục; bước 2 bật 403 hỏi lại sau ~1 tuần đọc log prod.
- **TPE SMART AGENT + Chat (Nhóm trao đổi / 1–1)** — từ 13/11/2026 chuyển ra `.plans/agent-chat/` (README.md), theo dõi ở `.plans/STATUS.md`. `gop-db/` chỉ còn tính năng chuyển ERP → HRM.

- meeting / **Biên bản: "Ghi nhận nội dung meeting" + ô tick "Giao người xử lý" + hỏi Hoàn thành sau Lưu (web + app)** → @namdangit → .plans/gop-db/meeting-bien-ban-ghi-nhan-noi-dung/plan.md (design.md cùng thư mục)
  ### Checkpoint — 08/11/2026 (wrap up)
  Vừa hoàn thành: BE (has_assignee, required_if, thiếu cờ = luật cũ) + web + app (vẽ lại 09'/10' theo mockup meeting-mobile.pen x2900 y12620 đã duyệt) + câu hỏi Hoàn thành luôn (về Danh sách / Việc của tôi). E2E meeting xanh hết; seed lại fixture e2e db_gop_6_11 (3 seed đọc TEST_EMAIL), utils/e2eMeetingFixture.ts.
  Đang làm dở: — ĐÃ COMMIT + PUSH 08/11: hrm-api gop_db `87b8bc65d` (biên bản) + `643e0849f` (seed e2e) · hrm-client gop_db `dda38e17a` · TPE_APP develop `59641ca`. Không migration.
  Bước tiếp theo: deploy (không migration, build app mới); tuỳ chọn chạy customer-demand-link.spec.ts (UI).
  Blocked:

- assign / **[08/11 wrap up 2: 4 việc Việc của tôi + góp ý máy thật ĐÃ PUSH (api 7ee51d6a5 · app 1ae3033) — chờ deploy prod, xem checkpoint lich-cong-tac-lanh-dao/plan-sua-0711.md]**
- assign / **Nhóm "Đã kết thúc" Việc của tôi (web + app)** → @namdangit → .plans/gop-db/nhom-da-ket-thuc/plan.md
  Trạng thái: CODE XONG 3 repo 08/11, ĐÃ COMMIT 08/11 (api cc12bd91d · client 2a4b888ff · app 73b82b4), ĐÃ PUSH 08/11 (gop_db / develop), không migration. Đã kiểm Playwright + máy ảo. Spec e2e mới chưa chạy. Đã sửa thêm web "Tất cả" gửi status=all (08/11).

- assign / **Loại nhắc việc thay "Danh sách" (web + app)** → @namdangit → .plans/gop-db/loai-nhac-viec/plan.md (design: .plans/my-todo/design.md "Chốt 07/11")
  Trạng thái: CODE XONG 3 repo 08/11, ĐÃ COMMIT 08/11 (api cc12bd91d · client 2a4b888ff · app 73b82b4), ĐÃ PUSH 08/11 (gop_db / develop). 2 migration `2026_11_09_000002/000003` ĐÃ CHẠY db_gop_6_11 (Mac dinh → Việc cá nhân + thêm Việc công ty cho 349 user). Đã kiểm Playwright (web) + máy ảo (app). E2E spec mới chưa chạy. Deploy: chạy 2 migration.

- assign / **Lịch làm việc lãnh đạo — đợt sửa 07/11 (§7)** → @namdangit → .plans/gop-db/lich-cong-tac-lanh-dao/plan-sua-0711.md
  Trạng thái: CODE XONG 3 repo, ĐÃ COMMIT 08/11 (api cc12bd91d · client 2a4b888ff · app 73b82b4), ĐÃ PUSH 08/11 (gop_db / develop). Migration `2026_11_09_000001_create_leader_schedule_settings_table` + catalog-sync đổi tên 2 quyền ĐÃ CHẠY db_gop_6_11. API lịch thêm `days` (buổi sáng/chiều theo bảng phân ca, T7 cả ngày, ca dự phòng T2–T7 08:30–12:00/13:00–17:30); Ca mặc định = bảng phân ca chọn ở màn Cấu hình web. Đã kiểm Playwright (web) + máy ảo (app).
  09/11: API xem lịch lấy lãnh đạo theo công ty HỒ SƠ (employee_infos.company_id), meta/orders giữ công ty đang chọn — ĐÃ PUSH hrm-api gop_db `9403ff65b`. Còn: kiểm local web đổi công ty + app.
  10/11: LỖI chưa sửa — sửa lịch bỏ tick "Gửi kèm tiêu đề" (ngày giờ giữ nguyên) không gửi gì, thông báo cũ vẫn lộ tiêu đề (announce() chỉ so khoảng vắng). Đã tái hiện; chờ user chốt hướng (sửa thông báo cũ tại chỗ / gửi thông báo thay đổi / cả hai). Chi tiết: plan-sua-0711.md mục "Lỗi 10/11".

- assign / **Danh bạ cá nhân gắn vào Nhắc việc cá nhân** (web + app) → @namdangit → .plans/gop-db/danh-ba-ca-nhan/design.md
  Trạng thái: **CODE XONG 9/9 TASK + FINAL REVIEW + SIMULATOR (07/11/2026), ĐÃ COMMIT 08/11 (api cc12bd91d · client 2a4b888ff · app 73b82b4), ĐÃ PUSH 08/11 (gop_db / develop).** hrm-api + hrm-client gop_db, TPE_APP develop (working tree). 2 migration đã chạy db_gop_6_11. Menu key web mới: `assign::Danh bạ cá nhân` (ẩn ở Cài đặt phân hệ prod tới khi bàn giao). Đã làm thêm §5.2 (liên hệ trên thẻ web + app, khối Liên hệ ở chi tiết nhắc việc app — Task 10–11). Info.plist đã thêm NSContactsUsageDescription (user cho phép 07/11). Chờ user: bấm thử tay bộ chọn danh bạ iOS + Android; CI Flutter 3.41. Nhật ký: execution-ledger.md.
  Mockup app 9 màn DB-01…09 trong `meeting-mobile.pen` khu VIỆC CỦA TÔI, Nhóm ② (x 25400, y −1580). Web chưa có mockup.
  Chốt: chỉ quản lý cá nhân · gắn 1 liên hệ / nhắc việc gốc · tra KH công ty CHỈ theo đúng SĐT (KH + người liên hệ) · dùng 1 lần là vào danh bạ · app chọn 1 người từ danh bạ máy + lưu ngược, không đồng bộ cả danh bạ · xoá liên hệ không xoá nhắc việc · web đầy đủ như app.
  Checkpoint 07/11 (wrap up): 11/11 task + 2 bug simulator đã sửa (sheet co giữa khi danh bạ trống; bộ chọn danh bạ iOS → selectContact). User đã thêm liên hệ từ danh bạ máy thành công. Bước tiếp: kiểm máy thật (Gọi/Lưu vào danh bạ máy/Android), CI Flutter ≥3.41, user tự commit, deploy ẩn menu + 2 migration. Chi tiết: plan.md checkpoint cuối.

- assign / **Nhiệm vụ v2 — panel web thay CreateTaskModal/ImportResultModal + app NV2 + đề nghị gia hạn** (08/11/2026 — Phase 1–3 xong, e2e 10 passed. Deploy nhớ chạy migration task_extension_requests; 08/11 tối: rà app theo Pen + nút toàn app + chặn đi tắt Từ chối triển khai — đã push hrm-api `d80c68dd8`, hrm-client `4b347f17b`, TPE_APP `17d29d7` + `9fa648e` (Công việc lên đầu chọn phân hệ); app 154/154, BE 31/31, e2e 9 passed. Tiếp: build app — chờ user chọn tpeDev/tpeProd; tpeProd cần deploy API trước) → @namdangit → .plans/gop-db/phan-he-cong-viec/nhiem-vu-v2/plan.md
- assign / **Phân hệ Công việc — Không gian làm việc (Phòng làm việc / Dự án nội bộ / Dự án khách hàng) + Nhóm chat** → @namdangit → ⚠️ từ 13/11 phần CHAT (gd1-core-chat, gd3-chat-bo-sung, bàn giao) đã chuyển sang `.plans/agent-chat/chat/` — các dòng chat dưới đây là lịch sử, trạng thái mới xem `.plans/STATUS.md` mục Agent + Chat → .plans/gop-db/phan-he-cong-viec/design.md · spec `docs/superpowers/specs/gop-db/2026-11-02-phan-he-cong-viec-design.md` · **11/11 core chat (Nhóm trao đổi + chat 1–1 web) CODE XONG, ĐÃ COMMIT 11/11 (hrm-api `fd1c2f1e7`, hrm-client `d0644d95d`, ĐÃ PUSH nhánh lên origin)** — nhánh `gop_db-nhom-trao-doi` (worktree `websites/wt-nhom-trao-doi/`), 4 migration đã chạy db_gop_6_11, PHPUnit 24/24, e2e 7/7; spec §11; plan `.plans/agent-chat/chat/gd1-core-chat/plan.md`. Màn danh sách nhóm (01) user chốt chưa làm. Chờ: merge về gop_db khi user báo
  - **11/11 GĐ2 (Nhiệm vụ trong nhóm + nối chat `#` / tạo từ tin, web) — CODE XONG 12/11 + review toàn nhánh đạt + Câu 9 (api 627cb889a, client ba84b2753), chưa merge, chưa push — Câu 9 = mở xem theo GP/TKT (đã code), Câu 10 = task-panel-v2 ca 1–6, 8 pass (queue database, push giữ lại rồi xoá); chờ user báo merge/push**: nhánh `gop_db-nhom-trao-doi` (worktree `websites/wt-nhom-trao-doi/`), hrm-api `ef87152cb` · hrm-client `b6b9e4c6f`; Task 1–11 xong, PHPUnit Workspace 69/69, e2e workspace-tasks 9/9 + chat-core 8/8 (task-panel-v2 ca 7 fail có sẵn, ca 1–5 chưa chạy lại vì push thật). Chờ user: duyệt tồn (chữ "Tạo mới", GP tab 403, MySQL 8 prod) → merge / push. Spec §11 · `.plans/gop-db/phan-he-cong-viec/gd2-nhiem-vu-trong-nhom/`.
  - **12/11 tối — dọn tồn (B1–B9, F1–F5) + Đợt Z ĐÃ COMMIT + PUSH, đã merge gop_db (xem dòng ~19:00):** thanh thao tác tin kiểu Zalo (rê ⇒ Trả lời · Chia sẻ · Tạo nhiệm vụ · ⋯; 👍 góc bong bóng) + Chia sẻ tin sang nhiều hội thoại + tab Nhiệm vụ nhóm: "+ Thêm", ⇄ mờ + lý do, Tạm dừng hỏi lý do (cả TaskPanel), nhãn "Dự án". Đợt Z: hrm-api `4749f0165`, hrm-client `26cd19d42`. MySQL prod 8.0.46 (ROW_NUMBER ok). e2e 4 bộ 35/35. Màn danh sách nhóm (01) user BỎ; Tạo vấn đề từ tin HOÃN. Checkpoint cuối `gd2-nhiem-vu-trong-nhom/plan.md`.
  - **12/11 ~19:00 — ĐÃ MERGE + PUSH `gop_db`** (api `174892532`, client `72b7a3bb3`; nhánh chat cũng đã push). Đã gộp vào nhánh agent local (api `e598c9a81`, client `3b1a2aa4c`, CHƯA push agent). Deploy: 5 migration Assign 2026_11_13_000001–4 + 2026_11_14_000001, restart node socket (server.js).
  - **12/11 chiều — DỌN TỒN TRƯỚC MERGE XONG (wrap up 12/11 ~16:20, user khởi động lại máy):** BE B1–B9 hrm-api `6d5c9c17d`…`ad4447420` (8 commit; bàn giao việc nhóm ⇒ tự thêm/nâng Thành viên) · FE F1–F5 hrm-client `6716c13fe` + `7c586f6bc` (prettier). CHƯA push, chưa gộp lại vào nhánh agent. PHPUnit Workspace 92/92, Task 31/31; e2e mới `chat-gd2-polish` 7/7. Còn: chạy lại e2e `workspace-tasks` + `chat-core` khi máy nhàn (lượt trước chập chờn do máy quá tải — code cũ cũng hỏng); chờ user: Câu B MySQL prod ≥ 8 · mục 3 (4 điểm UI) · mục 1 (màn danh sách nhóm). Checkpoint cuối `gd2-nhiem-vu-trong-nhom/plan.md`.
  ### Checkpoint — 05/11/2026 (wrap up — tuỳ chọn tab)
  Vừa hoàn thành: mockup GĐ0 chốt 05/11 (30 màn) + đợt chỉnh 05/11 (form Nhiệm vụ / Vấn đề, chat chỉ xem / Xin tham gia / 24h, đóng / mở lại dự án & phòng, bỏ KPI, Ngày bắt đầu tuỳ chọn, **tuỳ chọn tab** — spec §3.11, §3.12). App `meeting-mobile.pen`: KG-01…25, NV2-01…37, VD2-01…16, sắp thành 14 nhóm thuyết trình.
  Bước tiếp theo: user duyệt app → plan chi tiết GĐ1 → hỏi riêng phạm vi rồi mới code
  Blocked: chưa có lệnh code

- meeting / **Rút gọn đường đặt phòng khi tạo meeting (app + web)** → @namdangit → .plans/gop-db/meeting-rut-gon-dat-phong/plan.md
  ### Checkpoint — 12/11/2026 (wrap up — 2 lỗi prod)
  Vừa hoàn thành: (1) form Tạo meeting thiếu phòng (cắt 5) → bảng chọn đủ phòng + cảnh báo phiếu chờ duyệt trùng giờ: client `f424d46b1` đã push gop_db + ĐÃ build prod TPE. (2) Hoàn thành meeting có phòng báo "Không thể đặt phòng cho thời điểm đã qua" → bỏ `status` khỏi ROOM_FIELDS: api `e674367d1` đã push gop_db, CHƯA build prod
  Bước tiếp theo: hỏi user chạy `~/build_tpe.sh` đưa e674367d1 lên prod; dọn API :8062 / Nuxt :3062 + 2 worktree `wt-fix-meeting-*`
  Tồn: kéo dài giờ Kết thúc cuộc họp đang diễn ra vẫn bị chặn (chờ user quyết) · MeetingRoomBookingRaceTest hỏng sẵn · P4UI-1 đỏ 0 phòng chưa rõ nguyên nhân
  ### Checkpoint — 01/11/2026 23:00
  Vừa hoàn thành: A hỏi đặt phòng sau Lên lịch · B nút Đăng ký phòng ở Hub / màn Xem · C phòng trống + phòng dự kiến ở form tạo · gợi ý phòng như popup web trên app — TPE_APP develop + hrm-client gop_db, CHƯA commit; kiểm simulator tpeDev + Playwright (client local → API dev)
  Bước tiếp theo: user xem / góp ý; e2e P4UI-5/6 chưa chạy (DB local thiếu bảng rbac permission_aliases)

- meeting / **Xác nhận tham gia báo chủ trì + tab Điểm danh cập nhật ngay** → @namdangit → .plans/gop-db/meeting-xac-nhan-tham-gia-bao-chu-tri/plan.md
  ### Checkpoint — 01/11/2026 16:40 (wrap up)
  Vừa hoàn thành: BE + web + app code xong, kiểm curl / Playwright MCP (worktree `HRM/wt-rsvp`) / máy ảo tpeLocal
  Đang làm dở: — CHƯA commit (hrm-api 2 · hrm-client 7 trên gop_db local; TPE_APP 7 trên develop; e2e 2 file chưa chạy)
  Bước tiếp theo: user xem diff → bảo commit/push; dọn worktree `HRM/wt-rsvp`
  Blocked: chờ user
- quan-ly-hang-hoa / **Bảng giá bán hàng hoá hiện hành** (báo cáo giá bán + giá vốn + giá hiệu lực theo công ty) → @dnsnamdang → .plans/gop-db/quan-ly-hang-hoa/bang-gia-ban-hien-hanh/design.md · spec: docs/superpowers/specs/gop-db/2026-10-28-bang-gia-ban-hien-hanh-design.md
  ### Checkpoint — 04/11/2026 (wrap up 4)
  Vừa hoàn thành: bổ sung Định mức đàm phán (dòng phụ "ĐMĐP x%" trong từng ô giá) + cột Thuế VAT (ẩn mặc định) ở bảng, Excel, bản in. Làm trên worktree tách origin/gop_db (né rbac), đã PUSH origin/gop_db — hrm-api `69bb71323` · hrm-client `43390a2b3`; worktree đã gỡ. Kiểm: API đối chiếu DB + Playwright MCP đo DOM. PHPUnit + e2e U1/U6/U11 KHÔNG chạy (user: sửa nhỏ không cần).
  Đang làm dở: —
  Bước tiếp theo: user kiểm tay; gỡ role tạm 108490 (hrm_erp_21_10_prod). Deploy: seeder quyền (2 quyền mới) + admin gán quyền. `gop_db` local (chứa rbac) chậm origin 3 commit mỗi repo.
  Blocked: chờ user kiểm tay
- quan-ly-hang-hoa / **Kế thừa giá bán theo hãng — Đợt 2 (hệ số kế thừa + Lưu chạy Job nền)** → @namdangit → .plans/gop-db/quan-ly-hang-hoa/ke-thua-gia-theo-hang/plan.md (mục "Deploy Đợt 2 lên prod")
  ### Checkpoint — 31/10/2026
  Vừa hoàn thành: deploy Đợt 2 lên prod 30/10 (api `27384672c` · client `7e127ac53`, 2 migration, worker supervisor `tpe-price-inherit`); user cài TPHP/TPV/DTTDETEK chế độ 2 rỗng, TPSG chế độ 2 + 2 hãng, hệ số mã TPHP ×1.02 / TPV ×1.03. So giá Excel trước/sau 6 công ty: lệch duy nhất `CH-HG6030K:03` ở TPHP (giá 1 đ có từ trước, Lưu không chép lại hàng đã kế thừa).
  Đang làm dở: —
  Bước tiếp theo: theo dõi lượt áp thật; nếu còn mã lệch kiểu `CH-HG6030K:03` thì tìm đường ghi giá TPE không propagate (nghi ERP cũ).
  Blocked:

- hop-dong (Hợp đồng bán hàng HRM, `/assign/contracts`) → @dnsnamdang → .plans/hop-dong/{design.md,plan.md,design-phase24-trang-thai.md,design-phase25-hach-toan-dich-vu.md,design-phase11-firm-fields.md,design-phase18-danh-sach.md,design-phase20-mau-in.md,design-phase26-man-duyet.md,design-phase27-soan-theo-trang.md}
  Trạng thái: 🔄 **Đang làm — wrap up 08/11/2026: Phase 26 (màn Duyệt HĐ) + Phase 27 (soạn mẫu in HĐ theo tờ A4 như Word, Task 1–8 + Xem bản in + Toàn màn hình + Task 7 kéo độ rộng cột bảng hàng hoá) XONG, review toàn nhánh đạt, đã MERGE + PUSH origin/gop_db.** Cùng đợt: vá 500 super admin có sẵn trên gop_db (Thị trường phân khu, Yêu cầu giao việc khác CSKH).
  Code: origin/gop_db — api 7ee51d6a5..063399d9d (merge HĐ bán Phase 24–27) + a496f5e71 (fix super admin); client 2a4b888ff..a4352e863. Nhánh làm: gop_db-soan-theo-trang / gop_db-fix-super-admin-500 (worktree `websites/wt-hop-dong-ban`, API 8060 / client 3060, DB `hrm_erp_rbac_rehearsal`). E2E contracts-approval-flow 52/52 (trước merge); HĐ test 3443 + BG 546 giữ lại cho e2e. Checkpoint chi tiết: .plans/hop-dong/plan.md cuối file.
  Bước tiếp: DEPLOY gop_db — chạy 7 migration HĐ bán TRƯỚC code hrm-api (danh sách ở checkpoint plan.md), permission:catalog-sync, lưu lại mẫu in 62/85/86 ở màn danh mục. Sau đó: Gia hạn – Quyết toán HĐ; push ERP 8e3f46c42c khi sẵn sàng. Ngoài luồng: tests/Feature/Rbac lỗi trên DB rehearsal (role_has_permissions thiếu company_id); ContractHthtStepFlowTest phụ thuộc role tạm.
  **Wrap up 17/11/2026 — 3 fix lỗi TPE + 1 bổ sung, worktree `wt-hd-dieu-kien-duyet` (nhánh gop_db-hd-dieu-kien-duyet), CHƯA commit, KHÔNG migration:**
  (1) Lịch sử HĐ theo khuôn entity-history (ContractHistoryService ghi cũ → mới vào meta, SystemLogService TYPE_CONTRACT, route system-logs/contract/{id} qua cổng xem HĐ, tab Lịch sử = SystemInfoSection, menu ⋮ Lịch sử ở danh sách);
  (2) Ngày ký / hết hạn / cấp CCCD lùi 1 ngày mỗi lần Lưu (Resource trả Carbon ⇒ JSON UTC) — DetailContractResource trả Y-m-d + chặn ngày UTC ở update();
  (3) menu "Xem hỗ trợ hạch toán" ở danh sách, mọi trạng thái, cờ BE is_can_view_support_accounting dùng chung với nút màn xem HĐ.
  (4) form Sửa HĐ vừa mở đã "chưa lưu" + sửa kế hoạch giao hàng rồi thoát không hỏi — thêm delivery_batches vào unsavedSnapshotSource (e2e 76 passed).
  Lỗi cha-con TPE báo 23/10: không tái hiện (HĐ cũ không còn, dữ liệu dev đúng) ⇒ user bỏ qua. PHPUnit 11 bộ HĐ xanh; e2e chỉ F42/F44 fail do lỗi có sẵn.
  Khảo sát cờ "Sửa mẫu in" tự bật: do dữ liệu HĐ 3443 bị đặt cờ 0 ngoài app (chưa thấy lỗi code); luật dòng trống có style ≠ <p></p> trần — chờ user chọn 1/2/3 (plan.md).
  Bước tiếp: user chọn hướng cờ mẫu in; user báo commit; rà dữ liệu cũ lùi ngày trên hrm_crm; rồi đợt 4 Phụ lục. Chi tiết: .plans/hop-dong/plan.md cuối file.
  **Wrap up 11/11/2026 — Phase 31 (9 điều kiện chuyển BGĐ + bắt buộc khi gửi duyệt) + Phase 32 (bảo lãnh / ngày mốc nhập sau, YCXH khi HĐ thiếu mốc)** —
  yêu cầu KH 10/11 đợt 1+2 (`yeu-cau-bo-sung-10-11-gap.md`, design-phase31-dieu-kien-duyet.md, design-phase32-moc-bao-lanh-xuat-hang.md).
  Nhánh `gop_db-hd-dieu-kien-duyet` (worktree `websites/wt-hd-dieu-kien-duyet`, API 8061 / client 3061, DB rehearsal): api `c03184f1c`, client `b7dc4a69d`.
  ĐÃ merge + push vào **nhánh môi trường tester hrm_crm `origin/gop_db-xuat-hang-cha-con`** (api `d74c27621`, client `fadb467ae`). CHƯA merge gop_db (user: chỉ khi yêu cầu).
  E2E contracts-bgd-reasons + contracts-guarantee-execution-base 7/7. Bước tiếp: user deploy VPS hrm_crm + 3 migration 2026_11_11_000001..3; đợt 3 (tiến độ TT / kế hoạch giao / cảnh báo).
  **Wrap up 11/11/2026 (chiều) — đính chính mục I theo ERP + đồng bộ số tab Quy chế khác** — kiểm ERP bằng chạy thật (ERP local gop_db cổng 8099 + tinker, chặn ghi):
  ERP định mức vượt trội "0.00" VẪN xét (decimal truthy) ⇒ có vượt trội là chuyển BGĐ (76/76 HĐ hãng 2026). hrm-api `489bc4823`: migration `2026_11_11_000004` (phòng 0.00 ⇒ chế độ 1,
  đã chạy rehearsal: 102 phòng) + `normalizeValues` tab khac ghi số theo chế độ (Không xét ⇒ NULL, Có vượt trội ⇒ 0; Không giới hạn ⇒ NULL). VI giữ phòng của HĐ (chốt).
  Khớp ERP (chạy so): công nợ KH/NV, hạn mức KH/NV, VII, VIII, V. Chi tiết design-phase31 mục 7. ĐÃ push tester `origin/gop_db-xuat-hang-cha-con` = `8d55a41de` (worktree tạm đã xoá); nhánh feature cũng lên origin `489bc4823`.
  Bước tiếp: user cho push → deploy hrm_crm chạy thêm migration 000004 → xoá worktree tạm. Tester báo "phòng chưa khai quy chế" (HĐ 1) = tester nhầm (phòng 36 có 8 dòng, HĐ khớp dòng 720).
  **12/11/2026 — Phase 33 cảnh báo HĐ sắp hết hiệu lực** (design-phase33-canh-bao-het-hieu-luc.md): companies.contract_expiry_warning_days (mặc định 30, tab Báo giá – Hợp đồng),
  lệnh assign:warn-expiring-contracts 08:00 nhắc người lập (còn N ngày + đúng ngày). api `29e313d03` / client `1b1f62b6c`; ĐÃ push tester (api `a2b3db1c1`, client `ec28358fc`) + deploy hrm_crm.
  **12/11/2026 — Phase 34 kế hoạch giao hàng + cảnh báo giao hàng** (design-phase34-ke-hoach-giao-hang.md, mockup-ke-hoach-giao-hang.html): đợt giao theo hàng cha
  ở tab Giao hàng (form + màn xem), bắt buộc khi gửi duyệt, đã giao = Biên bản giao nhận đã duyệt (FIFO theo hạn), cập nhật sau ký, lệnh assign:warn-delivery-batches 08:05.
  api `434bbbce1` / client `be9c9a7d0`; ĐÃ push tester (api `8b5f8f18b`, client `092bdde54`) + deploy hrm_crm. e2e contracts-delivery-plan chưa chạy.
  Bước tiếp: đợt 3 (b)+(c) kế hoạch + cảnh báo giao hàng, rồi (a) tiến độ thanh toán.
  **Wrap up 12/11/2026 — Phase 35 tiến độ thanh toán chi tiết + cảnh báo thu tiền** (design-phase35-tien-do-thanh-toan.md, mockup-tien-do-thanh-toan.html):
  hạn thu theo mốc (thực tế / dự kiến), mốc Giao hàng chọn đợt, đã thu Có−Nợ 131 đắp theo hạn, cập nhật mốc + biên bản (người lập), lệnh assign:warn-payment-schedule 08:10.
  api `d77925d8e` / client `6c1f1901c`; ĐÃ push tester (api `dd48db00e`, client `c568a7e99`) + ĐÃ deploy hrm_crm 12/11 (migration 000004/000005 chạy lẻ; GIAO_HANG_1/2 0 dòng dùng; route:cache, queue:restart, build Node 14, pm2 reload).
  Bước tiếp: e2e mới chưa chạy; đợt 4 phụ lục / đợt 5 mẫu in. Merge gop_db chỉ khi user yêu cầu.
- 12135-import-dm-cong-di-lai — Redmine #12135 → @junfoke → .plans/gop-db/12135-import-dm-cong-di-lai/plan.md
  Trạng thái: 🟡 Đã lên dev chờ QA (12/11/2026): HRM `develop`, ERP `develop_02`. Nhánh feat chỉ ở local, CHƯA lên gop_db.

- 11950-loc-phong-ban-dinh-bien — Redmine #11950 → @cuong61n → .plans/gop-db/11950-loc-phong-ban-dinh-bien/plan.md
  Trạng thái: 🟡 Code BE+FE xong, test BE đạt (30/10/2026), chờ test UI · chưa commit (worktree gop_db). Bộ lọc "Phòng ban định biên" chọn nhiều, QĐ phải chứa đủ mọi phòng đã chọn, phòng khoá 🔒.

- quotation-gap-0308 → @cuong61n → .plans/gop-db/quotation-gap-0308/plan.md
  Báo giá sửa theo file GAP tab bao_gia_QLDA_0308 (26/10/2026). Đã code: Nhu cầu KH, Địa chỉ giao hàng, File đính kèm, cột Ảnh/Bảo hành, nhãn doanh thu dịch vụ, cột Báo giá ở Hàng hóa dự án, Chọn báo giá đã có. Kết quả từng dòng ở GAP_baogia_qlda_erp_ghichu.xlsx. Chưa commit; còn nhóm mục chờ chốt nghiệp vụ.

- dong-bo-vai-tro-erp-hrm → @cuong61n → .plans/gop-db/dong-bo-vai-tro-erp-hrm/plan.md
  Trạng thái: 🟢 Đã deploy prod đến 24/10/2026 (api 175d967f3, client 29ad6646b, ERP 8f68946372): vai trò dùng chung 2 bên, gộp vai trò "- HRM", sửa ERP Lưu vai trò xoá quyền HRM, khôi phục 340 quyền, popup xác nhận bỏ công ty. Còn treo: (b) chặn Xoá vai trò ERP ở HRM, (c) vai trò 100077 lệch công ty 6.
  Scope: 1 ô gán vai trò dùng chung ERP+HRM, gán/gỡ 2 chiều; mỗi hệ chỉ đếm quyền guard của mình.
  Spec: docs/superpowers/specs/gop-db/2026-10-22-dong-bo-vai-tro-erp-hrm-design.md

- phieu-theo-chuan-quoc-gia → @junfoke → .plans/gop-db/phieu-theo-chuan-quoc-gia/plan.md
  Trạng thái: 🟢 **Sửa xong 17 màn + nghiệm thu Playwright (28/10/2026)**, commit LOCAL ở nhánh `feat/phieu-theo-chuan-quoc-gia` (client 77079b38e, api 4e6123d19), CHƯA push, worktree đã về develop. Bước tiếp: merge vào develop khi user cho; 7 điểm nhỏ chờ chốt (xem Checkpoint plan.md).
  Scope: đưa 17 màn chứng từ (Tài chính – tiền, Giữ hàng, Kho, CSKH) về chuẩn màn Danh mục quốc gia đã PASS.
  Spec: docs/superpowers/specs/gop-db/2026-10-28-phieu-theo-chuan-quoc-gia-design.md | Tóm tắt: .plans/gop-db/phieu-theo-chuan-quoc-gia/design.md

- ycldbg-khao-sat-mat-bang (#11723) → @junfoke → .plans/gop-db/ycldbg-khao-sat-mat-bang/plan.md
  Trạng thái: 🟢 **ERP đã merge + push `gop_db` (28/10/2026, `30aad08686`)**. Bước tiếp: migrate dev-erp / prod → QA.
  Scope: YC lắp đặt bàn giao thêm "Cần khảo sát mặt bằng" Có/Không bắt buộc; Có ⇒ bắt buộc file đính kèm. HRM chưa có màn — checklist port ở spec mục 6.
  ⚠️ GOTCHA: cột `assembly_requests.need_site_survey` migrate ở ERP, HRM KHÔNG tạo lại; phiếu cũ NULL.
  Spec: docs/superpowers/specs/gop-db/2026-10-27-ycldbg-khao-sat-mat-bang-design.md | Tóm tắt: .plans/gop-db/ycldbg-khao-sat-mat-bang/design.md

- mua-hang-sua-vat-pi-hd (#11833) → @junfoke → .plans/gop-db/mua-hang-sua-vat-pi-hd/plan.md
  Trạng thái: 🟢 **Xong luồng trong nước + test trọn luồng PI → duyệt → HĐ trên local (22/10/2026)**, ERP `TanPhatDev` nhánh `gop_db`, CHƯA commit. Còn: QA dev-erp.
  Scope: cho sửa %VAT dòng hàng (2 số lẻ) trên PI trong nước (theo hãng + tự do) và HĐ `inland_buy_contract_new`, tính lại VAT/tổng. Nhập khẩu chưa làm (chờ BA — không có %VAT theo dòng).
  ⚠️ GOTCHA: trước đây màn sửa PI luôn ghi đè %VAT theo DM hàng hóa — đã đổi thành chỉ lấy DM cho dòng mới.
  Spec: docs/superpowers/specs/gop-db/2026-10-22-mua-hang-sua-vat-pi-hd-design.md | Tóm tắt: .plans/gop-db/mua-hang-sua-vat-pi-hd/design.md

- quan-ly-vai-tro-quyen / **Thiết kế lại quản lý Vai trò & Quyền (ERP + HRM): vai trò thuộc 1 công ty, kiểm theo mã, phạm vi tách khỏi quyền, 1 màn ở Quản trị** → @namdangit → .plans/gop-db/quan-ly-vai-tro-quyen/design.md
  ### Checkpoint — 03/11/2026 (wrap up — GĐ3b XONG + commit, Task 11 merge gop_db LOCAL, đánh giá app mobile, danh sách cấp lại quyền)
  Vừa hoàn thành: (1) GĐ3b Task 1–12 + final review xong; vá thêm 2 lỗi có sẵn ERP (báo cáo bảo hành 500 khi không mã; saleByYear lọc nhầm hợp đồng). **Commit nhánh `rbac` chưa push**: hrm-api `837696fb7`, client `d663e7ac9`, ERP `b4f666abe1`. (2) **Task 11: kéo origin/gop_db + merge `rbac` vào `gop_db` LOCAL 3 repo — CHƯA push**: hrm-api `7a466818b` (+39 so origin), client `e14f605c0` (+34), ERP `c649fd90c7` (+24); gỡ 2 xung đột (hrm-api Catalog/warehouse.php giữ cả 2; ERP BuyContract2 CHUC_VU_NGUOI_KY = printName #11932 + roleAtCurrentCompany). Test trên gop_db: hrm-api Rbac 448/1 đỏ (DB test thiếu bảng inherited_price_factors), ERP Rbac 159: Purchase golden ngày (có sẵn) + ErpGateSideEffectsTest (classmap vendor checkout chính cũ) — đều môi trường. SHA trong `cua-so-go-live-nhanh.md` đã cập nhật. (3) Đánh giá ảnh hưởng app mobile `app-mobile/danh-gia-anh-huong.md`: app KHÔNG cần sửa (server trả tên cũ); thử app thật trên rehearsal đạt (mật khẩu tạm đã trả lại); plan chuyển app sang `permission_codes` `app-mobile/plan-chuyen-sang-ma.md` (Q1–Q3 đã chốt: develop rồi đồng bộ tpe; gỡ tên cũ khi đo `fcm_tokens` đạt ngưỡng). (4) `viec-ngoai-luong.md` (15 mục, 3 đóng). (5) **Danh sách cấp lại quyền** `gd1-nen-du-lieu/danh-sach-cap-lai-quyen/danh-sach-cap-lai-quyen.xlsx` (8 sheet, từ diễn tập 26/10: 384 NV bịt rò, 14 NV mất truy cập công ty, 119 NV GĐ2c, NV 197 GĐ3b, 54 vai trò thiếu quyền Xem, 18 cấu hình trỏ vai trò) + `build_xlsx.py` để sinh lại lúc go-live.
  Đang làm dở: —
  Bước tiếp theo: (1) push `gop_db` 3 repo CHỈ khi user ra lệnh (hook chặn push rbac; ERP push = tự deploy prod); (2) chạy lại A3b trên rehearsal bằng code gop_db (ghi DB — xin phép); (3) code TPE_APP đọc `permission_codes` (xin "làm", pull develop trước); (4) lần 14 NV sheet 2 để gợi ý vai trò; thêm bước sinh lại Excel vào runbook go-live; (5) xử lý dần `viec-ngoai-luong.md`.
  ### Checkpoint — 01/11/2026 (wrap up — GĐ2c xong, GĐ3b đổi Vai trò → mã: Task 1 xong)
  Vừa hoàn thành: (1) sắp "cập nhật mới nhất lên đầu" 3 màn phân quyền + **GĐ2c cấu hình phạm vi Tổng công ty** — commit + push origin/rbac (hrm-api `f280a1294`, client `305e425f3`, ERP `85b41c7754`), merge LOCAL gop_db + kéo origin/gop_db (gop_db đi trước origin: hrm-api `14bae7c6d`, client `f80d568f5`, ERP `3bbffed301`), **gop_db CHƯA push**. (2) Cửa sổ go-live nhanh `gd1-nen-du-lieu/cua-so-go-live-nhanh.md` (+ 01/11 tối: tắt phạm vi Tổng công ty 6 công ty ≠ TPE trong cửa sổ). (3) **GĐ3b** `gd3b-doi-vai-tro-sang-ma/` — design (Q1–Q7 chốt) + plan; Task 1 (17 mã Catalog + RoleNameCodeMap + test) xong ở `wt-rbac/hrm-api` nhánh `rbac`, **CHƯA commit**, Rbac 422 OK. (4) Quy tắc "kiểm code tới tận gốc trước khi kết luận" ghi vào CLAUDE.md gốc + HRM + ERP (hrm-claude-config chưa commit).
  Đang làm dở: —
  Bước tiếp theo (phiên mới): đọc `gd3b-doi-vai-tro-sang-ma/plan.md` checkpoint + ledger `wt-rbac/hrm-api/.superpowers/sdd/plan-gd3b-doi-vai-tro-sang-ma/progress.md`; xin phép **Task 1b** (CHẶN go-live, 3 repo) rồi Task 2 → … → 12. Còn tồn khác trước go-live: golden ERP Purchase lệch ngày, `van-de-ton.md` A4 (tên quyền lạ ép false), dọn 4 dòng lịch sử test GĐ2c trên rehearsal.
  ### Checkpoint — 31/10/2026 sáng (export DB cho cổng test)
  Vừa hoàn thành: export `hrm_erp_rbac_rehearsal` (đã chuyển đổi phân quyền mới: 990 quyền, 1.764 alias, 283 vai trò; đủ 1.927 bảng, mọi migration hrm-api `rbac` đã chạy) → `hrm_erp_rbac_rehearsal_20261031.sql.gz` (998MB, nằm ở scratchpad session — user tự chép đi). Dump không kèm CREATE DATABASE; nạp xong phải `permission:cache-reset` + làm mới cache Redis ERP.
  Lưu ý cổng test: code phải là nhánh `rbac` 3 repo (còn 3 commit chưa push + bộ lọc màn Vai trò / thẻ vai trò gọn chưa commit); ERP còn 3 migration chưa chạy trên DB này (tỷ giá bill_adjust_depts, header + cỡ chữ mẫu in phiếu kho — không liên quan quyền); DB còn 7 vai trò "E2E Assign Admin" + 12 dòng ehr mồ côi; dữ liệu là bản chụp prod.
  Bước tiếp theo: user nạp DB lên cổng test; push khi user cho phép; rồi các bước go-live ở checkpoint 30/10 tối.
  ### Checkpoint — 30/10/2026 tối (chốt lịch go-live)
  Quyết định user: **go-live phân quyền mới lên prod ngày 31/10/2026, CHỈ TPE** (chưa etek/toyota — không được kéo `gop_db` mới về 2 tenant này tới khi chuyển đổi riêng; đã ghi runbook). Việc tồn quyền/vai trò (`van-de-ton.md`) xử lý dần sau.
  Bước tiếp theo (phiên mới): (1) đo trước: đếm quyền mới `gop_db` thêm từ 27/10 + thử merge ở worktree tạm đếm xung đột; (2) merge `gop_db` → `rbac` 3 repo (hrm-api 194 commit / 109 file trùng, client 121/23, ERP 45/31) — CẦN user "làm"; (3) khai mã + alias cho quyền mới, chạy Rbac 2 repo; (4) diễn tập trên dump prod mới (runbook A.2) + danh sách cấp lại quyền; (5) cửa sổ bảo trì runbook B (người có quyền VPS chạy).
  ### Checkpoint — 30/10/2026 (GĐ3 xong 8.18 + làm lại UI màn Vai trò + video HDSD)
  Vừa hoàn thành: GĐ3 8.14→8.18 (8.14–8.17 đã push origin/rbac; 8.18 ERP `a51bdd3def` / client `68c18bbbc` commit local). Màn Vai trò theo mockup + tối ưu + popup Quyền đang có/Người giữ (hrm-api `d9359428f`, client `449cbd4ec`, commit local). Video HDSD phần phân quyền `quan-ly-vai-tro-quyen/video/` + skill `video-creator-docs`.
  Đang làm dở: CHƯA commit — 3 bộ lọc màn Vai trò (`admin/roles/filter-options`) + thẻ vai trò gọn ở Vai trò nhân viên (hrm-api 4 file, hrm-client 2 file); 4 commit local chưa push.
  Bước tiếp theo: user xem `gd3-kiem-quyen-theo-ma/van-de-ton.md` (169 chỗ has_role chưa có mã, tên quyền lạ, push); commit + push khi user yêu cầu; KHÔNG merge gop_db.
  ### Checkpoint — 28/10/2026 (GĐ3 Task 8 tạm dừng)
  Vừa hoàn thành: GĐ3 Task 8.1→8.13 (13 phân hệ kiểm quyền theo mã), commit nhánh `rbac` chưa push — cuối: hrm-api `26d1bc1f5`, ERP `17158a8c7d`, hrm-client `8a487f1a8`.
  Đang làm dở: 8.14 finance (chưa sửa code, cây sạch). Bước tiếp: 8.14→8.17 rồi dừng 8.18 hỏi user. Chi tiết: `quan-ly-vai-tro-quyen/gd3-kiem-quyen-theo-ma/plan.md` (checkpoint cuối) + sổ cái `wt-rbac/hrm-api/.superpowers/sdd/plan-gd3-kiem-quyen-theo-ma/progress.md`.
  ### Checkpoint — 27/10/2026
  Vừa hoàn thành: GĐ2 màn Vai trò mới (`/admin/roles` + `/admin/roles/:id/permissions`) — Task 1–8 trên `wt-rbac` nhánh `rbac`: hrm-api (RoleController/RoleManagementService/route `/admin/roles`, checker lọc vai trò khoá), hrm-client (worktree mới `wt-rbac/hrm-client` từ gop_db `cdbdc223b`), TanPhatDev (gỡ `common/roles`, menu trỏ HRM). GĐ2 **commit 27/10, chưa push** (hrm-api `80de7580b`, hrm-client `25824b310`, ERP `f9b85744c5`). E2E `admin-roles.spec.ts` 9/9 xanh trên rehearsal. Kiểm Playwright trên `hrm_erp_rbac_rehearsal` (đã dọn dữ liệu thử). Review cuối (reviewer mới) xong, đã sửa 1 Critical (route closure ERP vỡ route:cache) + 2 Important; PHPUnit hrm-api Feature/Rbac 202 OK, ERP Rbac 23+3 OK. GĐ1 đã commit 26/10 (hrm-api `b5eb3cb57`, ERP `5101a750a9`), chưa push.
  Đang làm dở: — (ledger + rulings + minor hoãn: wt-rbac/hrm-api/.superpowers/sdd/gd2-plan/progress.md)
  ### Checkpoint — 27/10/2026 (GĐ2b code xong)
  Vừa hoàn thành: GĐ2b 9/9 task (subagent-driven) trên `wt-rbac` nhánh `rbac` 3 repo, **commit + push origin/rbac 27/10** (hrm-api a7fefc312, hrm-client 8dbe831cc, ERP 57aea84917; gồm cả GĐ1+GĐ2) — KHÔNG merge gop_db khi user chưa yêu cầu: `/admin/accounts` (Màn 1) + `/admin/employee-roles` & `/:id` (Màn 2) + bulk; đóng `/human/employee`, `/timesheet/setting/employees`, ERP `employees`; gỡ route ghi cũ `human/employee` + `timesheet/employees|roles/list|bulk-permissions`. Migration `2026_11_02_000001` đã chạy vào `hrm_erp_rbac_test` + `hrm_erp_rbac_rehearsal`. PHPUnit hrm-api Rbac 238 OK, ERP Rbac 25+3 OK. Kiểm Playwright trên rehearsal (dữ liệu Zz đã dọn). Final review + 1 đợt sửa: sạch. Báo cáo + sổ cái: `gd2b-tai-khoan-va-vai-tro-nhan-vien/bao-cao-code/`.
  Đang làm dở: — 
  27/10 đóng hết việc tồn GĐ2b (đã commit rbac, CHƯA push — ERP `7433afc657`, hrm-api `af85813b1`): gỡ ERP `employee.searchData` + popup chọn NV phiếu thu/chi khác (code chết); bỏ `admin.tai_khoan.manage` khỏi catalog (3 tên cũ → `dropped_legacy.php`); runbook B.4b (kiểm công ty chính · dọn ehr mồ côi · báo cáo mất quyền quản lý tài khoản, rehearsal 0); e2e 2 spec trên rehearsal 22/22 passed. Bước tiếp theo: GĐ3 (kiểm quyền theo mã) — brainstorm/design, chờ user. Deploy: cần `DB_*_TPE` (rule exists địa điểm suất ăn chạy `mysql_tpe`). DB local giữ: hrm_erp_rbac_test (CHƯA chuyển đổi), hrm_erp_rbac_rehearsal (đã chuyển đổi)

- gia-0-canh-bao-chua-tinh-gia / **Giá 0 = chưa tính giá + cảnh báo chọn hàng chưa tính giá ở Báo giá (HRM + ERP)** → @namdangit → .plans/gop-db/gia-0-canh-bao-chua-tinh-gia/design.md
  ### Checkpoint — 23/10/2026
  Vừa hoàn thành: code hrm-api + hrm-client + ERP (chưa commit), kiểm Playwright MCP đủ ca 2 màn HRM + 4 màn ERP (plan.md)
  Đang làm dở: —
  Bước tiếp theo: chạy PHPUnit 3 test mới (chờ user chọn DB) + e2e quotation-unpriced-warning-ui; nghiệm thu
  Blocked: —

- sidebar-hub-thu-gon / **Sidebar hub mặc định thu gọn, rê chuột bung (kiểu MISA)** → @namdangit → .plans/gop-db/sidebar-hub-thu-gon/design.md · spec docs/superpowers/specs/gop-db/2026-10-23-sidebar-hub-thu-gon-design.md
  ### Checkpoint — 23/10/2026 (wrap up)
  Vừa hoàn thành: ĐÃ PUSH gop_db client `c3b1584cd` — rail 58px, hover/đang mở panel bung 220px đè nội dung; ☰ bật/tắt thu gọn có popup `$confirm`, nhớ localStorage `hub-sidebar-pinned` (chung mọi hub); `?sidebar=open`, < 992px giữ cũ; rời hub trả `data-sidebar-size`; sửa content lùi 55px ⇒ 58px. Kiểm Playwright đủ ca (bảng số đo trong spec).
  Đang làm dở: —
  Bước tiếp theo: user nghiệm thu local ⇒ pull prod (không migration)
  Blocked: chưa nhìn được sidebar phân hệ cũ (tài khoản kiểm 404); e2e chưa chạy (DB local không có tài khoản e2e)

- phieu-cho-duyet-tap-trung-erp-hrm / **Hộp duyệt chung ERP + HRM** → @namdangit → .plans/phieu-cho-duyet-tap-trung-erp-hrm/README.md
  ### Checkpoint — 22/10/2026 (wrap up, TẠM DỪNG)
  · Brainstorm xong, **user đã duyệt** spec `design.md` + danh mục `flows-dot1.md` (116 loại phiếu / 154 dòng, 1.925 phiếu chờ; rà lại theo điều kiện màn gốc — recheck-A/B/C.md) + `mockup.html`.
  · Chốt chính: 1 hộp chung xem ở cả 2 nơi · "chờ" = duyệt + tiếp nhận + lập chứng từ (KHÔNG gồm "chờ giao việc") · đợt 1 nghiệp vụ, đợt 2 nhân sự · kiến trúc A (2 hệ thống cùng đẩy, `sync()` idempotent + model event) · chỉ công ty đang làm · bỏ ngoại lệ Super Admin · gate thật màn gốc · sửa gate HRM khe model_type trong feature · worktree riêng.
  · Thứ tự: **màn Chờ duyệt (danh sách) ở cả HRM + ERP trước**; my-job tab, badge topbar, báo cáo sau.
  · TIẾP: viết `plan-dot1a.md` (ghi chú kỹ thuật đã soát ở cuối README) → user duyệt plan → hỏi cho phép code (chưa đụng source/DB).
  · Nền ERP cũ (`develop_01`, chưa từng lên gop_db/prod): ERP/.plans/phieu-cho-duyet-tap-trung/ + port-gop-db.md (bản port nguyên — đã thay bằng hướng mới).

- quan-ly-hang-hoa / **Nhân bản hàng hoá** (nhánh `feat/sao-chep-hang-hoa` từ gop_db, worktree `websites/wt-sao-chep-hang-hoa`) → @namdangit → .plans/gop-db/quan-ly-hang-hoa/sao-chep-hang-hoa/
  ### Checkpoint — 25/10/2026 — XONG, đã lên gop_db
  Vừa hoàn thành: 5/6 minor (#6 giữ) + e2e ⇒ gop_db: api ddd04398a, client c0062eabf + 5fb61efc0 (fix NB5 tìm ra khi chạy e2e). e2e copy-ui 7/7, read-ui 13/13, form-ui 15 (bỏ E1/E10), lifecycle 8 (N1 đỏ). Đã dọn DB test + worktree + server.
  Spec lỗi thời ngoài luồng (chưa sửa): lifecycle N1 INSERT roles.company_id (DB gộp không có cột); form-ui E1 (Tạo mới đã hiện ở Đang KD từ 21/10); form-ui E10 (9156d687f bỏ bắt buộc Tiểu mục catalog).
  Đang làm dở: —
  Bước tiếp theo: user xem diff ⇒ commit/push; chạy e2e products-copy-ui khi user yêu cầu; dọn DB test `hrm_erp_test_saochep` + worktree.
  Blocked: —

- quan-ly-hang-hoa / **Sau go-live 20/10 — làm thẳng trên `gop_db`** (bỏ worktree + nhánh chung) → @namdangit → .plans/gop-db/quan-ly-hang-hoa/viec-con-lai.md (mục 21/10 + 22/10)
  ### Checkpoint — 09/11/2026 (wrap up — sửa dữ liệu prod hàng ERP status 2/5)
  Vừa hoàn thành: 8 mã prod `products.status` 2/5 (do ERP Duyệt giá đánh cả mã, backfill bỏ sót) ⇒ 5 mã Đang KD giá 0 (4 TPE + MNSG-GPO12CE Sài Gòn), 3 mã về đã xoá; xoá 1 yêu cầu duyệt treo cty 8. Không đụng source. Chi tiết: viec-con-lai.md mục 09/11
  Đang làm dở: —
  Bước tiếp theo: user xác nhận RAVA-RAV6401I:03 hiện Đang KD trên prod
  Blocked: —
  ### Checkpoint — 24/10/2026 (wrap up — ảnh hàng hoá)
  Vừa hoàn thành: chi tiết hàng hoá hiện ảnh đại diện (hàng ERP cũ chỉ có `avatar`, 28.569 hàng ra ô trống) + bấm ảnh mở FilePreviewModal ở chi tiết và 6 màn danh sách — client `f3d7df2d8` (phần ProductListPage lọt vào `1ab0006b6`) — ĐÃ PUSH gop_db 24/10: client `0113bddb6`, api `2169b460e` (kèm Kế thừa giá + Chuyển KD không tính giá). e2e products-read-ui + filter-layout + image-preview 23/23 (sửa 3 ca cũ lệch code). Chi tiết: `quan-ly-hang-hoa/anh-hang-hoa/`
  Đang làm dở: —
  Bước tiếp theo: pull prod (hrm-client + hrm-api)
  Blocked: —
  ### Checkpoint — 23/10/2026 (wrap up)
  Vừa hoàn thành: ĐÃ PUSH gop_db client `2be9eefd0` — bảng Tính giá của phiếu tính giá (tạo/sửa/xem): kẻ viền toàn bảng, 6 cột giá sau Mã hàng, bỏ dòng gộp "Giá bán". Kiểm Playwright PTG-03476 + lập từ PYCTG-03469. Spec e2e price-calculate sửa chỉ số ô nhập + thêm ca tiêu đề (chưa chạy). Chi tiết: viec-con-lai.md mục 23/10
  Đang làm dở: —
  Bước tiếp theo: user nghiệm thu ⇒ pull prod; user quyết có sửa người nhận thông báo YCTG "Chờ tính giá" không (đang gửi cả người nghỉ việc — ghi ở viec-con-lai.md 23/10)
  Blocked: —
  ### Checkpoint — 22/10/2026 chiều (wrap up)
  Vừa hoàn thành (ĐÃ COMMIT + PUSH gop_db, chưa pull lên prod):
  · **Màn Hàng hoá đang khoá** `/master-data/products/locked` (`quan-ly-hang-hoa/hang-hoa-dang-khoa/` design + plan + ledger `progress.md`): Ngừng KD (pcc 4, hàng status 1) + hàng ERP đã xoá do công ty tạo; Khôi phục từng dòng / hàng loạt ≤100 — đủ 6 giá (Bán lẻ >1 đ) + có Loại SP ⇒ 3, thiếu ⇒ 1 + info_entered_at; ĐẶC TÍNH KHÔNG XÉT (prod 0/30.279 hàng có); màn khác loại hàng khoá; footer chi tiết "Khôi phục" thay "Mở khóa"; ERP Thùng rác ⇒ HRM. api `7f6ae6e4d`, client `aea4d8983` (kèm fix cột Hành động 90→140px), ERP `710d383568`. PHPUnit MasterData 647 (2 đỏ sẵn), review opus sửa 3 lỗi
  · Menu hub Danh mục › Hàng hoá: icon ⓘ định nghĩa 23 mục (17 danh mục dùng thẳng `CATALOG_TOOLTIPS` của form tạo) + helper `meetingTypeInfoTooltip` thêm placement 'bottom' — client `48776236b`; skill info-icon-tooltip §3a — hrm-claude-config `aaac6dc`
  · Popup chọn hàng (HRM + ERP): chữ 13px (nhãn lọc giữ V2), ERP khung 1800px cao vừa màn (flex), cây 280px tên xuống dòng + thụt 14px/cấp, bỏ tiêu đề nhóm lọc, tooltip đen mọi ô bị cắt — client `48951e7cf`, ERP `b71d39801d`
  · Local: ERP `.env` JWT_SECRET chép từ HRM (popup chọn hàng ERP 401 "phiên HRM hết hạn") — không phải code
  Đang làm dở: —
  Bước tiếp theo: user nghiệm thu 3 việc trên local ⇒ pull prod (không migration); đồng bộ thư mục e2e worktree ⇒ HRM/e2e (5 spec hàng hoá đã sửa theo Khôi phục, CHƯA chạy); hoãn nhẹ ở `hang-hoa-dang-khoa/progress.md` (Ngày khoá = updated_at, xác nhận Khôi phục ở chi tiết thiếu đích dự kiến, hàng ERP xoá đang tính giá bị ghi đè)
  Blocked: e2e không chạy được trên `hrm_erp_21_10_prod` (chưa provision tài khoản e2e)
  ### Checkpoint — 22/10/2026 sáng (wrap up)
  Vừa hoàn thành:
  · Danh mục 4 cấp hàng ETEK GREEN (file "UPDATE hàng green.xlsx") — ĐÃ CHẠY PROD 22/10 00:05 bằng SQL: +17 Nhóm SP, +95 Loại SP, gán Loại 827 mã (8 câu chốt) — `catalog-import/green-2110/` (tổng kết xlsx + SQL + README)
  · Chép giá theo bảng chủ ⇒ nhận (9 ⇒ 1·2·3·4·8; cụm 1·2·3·4 + 8; điền 572 cặp TPE "lấy về" rỗng; ghi info_entered_at) — api `8d8a01758` ĐÃ PUSH + pull prod; chạy prod 22/10 ~05:10: 311.361 dòng, lần 2 = 0, checksum dòng trước 21/10 giống hệt, DTTDETEK 30.275 cặp Đang KD — `gia-theo-cong-ty/chia-se-green-2110.md`
  · Áp tay `product-price:apply-expected` (cron 01:00 bỏ qua vì app bảo trì) — Cty 4 áp 2 giá
  · DB local: chỉ còn `hrm_erp_21_10_prod` (dump prod 21/10 + 2 việc trên); mọi `.env` (checkout chính + 8 worktree, cả DB_DATABASE_SECOND) trỏ về nó; đã DROP hrm_erp, hrm_erp_20_10, hrm_erp_giacty, hrm_erp_21_10(_kiem)
  · FE cột Hành động 5 màn hàng hoá 90px ⇒ 140px (nút thứ 3 bị cắt 16px) — client `components/product/ProductListPage.vue` CHƯA COMMIT; Playwright MCP 0/155 nút bị cắt; spec `products-read-ui` thêm ca + cập nhật cột "Tình trạng nhập thông tin" (chưa chạy e2e)
  Đang làm dở: —
  Bước tiếp theo: user nghiệm thu prod (DTTDETEK thấy hàng + giá; 572 mã TPE Đang KD) ⇒ DROP 4 bảng `zz_green2110_*` trên prod · gửi nghiệp vụ 127 mã lệch cây + 43 dòng bỏ qua · commit fix cột Hành động khi user báo · N215 (3 popup tài chính cột Hành động 90px)
  Blocked: e2e chưa chạy được trên DB dev mới (tài khoản e2e chưa provision vào `hrm_erp_21_10_prod`)
  ### Checkpoint — 21/10/2026 tối (wrap up)
  Vừa hoàn thành (ĐÃ COMMIT + PUSH gop_db, chưa pull lên prod):
  · ERP getData chọn hàng 403 "không có quyền xem giá của công ty này" (ô Xem tồn gửi company_id) ⇒ giá theo công ty người dùng (ERP `3333a5b543`)
  · Menu ERP "Danh sách hàng giữ" ⇒ HRM `/sale/prepick-tracking` (ERP `faeabfb6a7`)
  · Hàng tạm: Đặc tính KHÔNG bắt buộc khi tạo/sửa + khi PTKD duyệt · popup chọn hàng thêm cột VAT, đổi "ĐMĐPG" (ERP `936b2d2344`, api `fa43fc2f9`, client `130dd58d1`)
  ĐÃ PUSH (ERP `1ef75c0ff7`, api `12d61e3a7`, client `5d0fefffc`): popup chọn hàng cột "Tồn bán được" theo TỪNG công ty như ERP cũ (1 dòng + tooltip, mọi công ty, công ty chứng từ đầu)
  — api `SellableStockReader::byCompanyForProducts` + `ProductPickerService` (`sellable_by_company`) + 2 test · client `ProductPickerPanel.vue` · ERP `productPicker(Js).blade.php`.
  Đang làm dở: —
  Bước tiếp theo: N5 cron reset giá chuyển sang HRM — chờ chốt tiêu chí chọn hàng (viec-con-lai.md mục 21/10 tối);
  đỏ sẵn `TempProductVisibilityTest::catalog_tab_them_va_sync_khong_nhan_hang_tam` (fixture lấy hàng thật đã có catalog — không do thay đổi).
  Blocked:
  ### Checkpoint — 21/10/2026 (wrap up chiều)
  Vừa hoàn thành (ĐÃ COMMIT + PUSH gop_db, chưa pull lên prod):
  · popup chọn hàng ERP đồng bộ HRM + chữ đè cây catalog (ERP `b9081f5c61`, client `e45688424`)
  · ERP menu "Danh sách hàng giữ" ⇒ link HRM (ERP `1fd6f6701b`)
  · Lịch sử chỉnh sửa hàng hoá (api `fc5ed5cad`, client `002277c01`) + quyền HRM mới "Xem lịch sử chỉnh sửa hàng hóa" — `lich-su-hang-hoa/`
  · Danh sách hàng hoá: cột công ty hiện mã + tooltip; nút Tạo mới ở Đang KD / Dữ liệu công ty; bỏ bắt buộc Tiểu mục (api `9156d687f`, client `37a0cc97d`)
  · "Gồm hàng ngoài catalog" mặc định bật (client `e52ae1706`, ERP `cfd3d220b4`)
  · Giá công ty lấy về ≥ giá công ty tạo (api `fe099fb5b`, merge `7fa0b01ff`) — `gia-cong-ty-lay-ve-toi-thieu/design.md`
  · hrm-claude-config `f2a78ca` (tài liệu go-live + lịch sử hàng hoá)
  Đang làm dở: —
  Bước tiếp theo: deploy VPS dev theo các bước đã gửi user 21/10 (gói SQL `catalog-import/golive-2010/golive-2010-sql.tar.gz`); spec e2e đã sửa (HRM/e2e) CHƯA chạy;
  kiểm UI màn Cập nhật giá cho quy tắc giá sàn (màn đang bị ẩn ở Cài đặt phân hệ trên local); còn mở: N214 phương án 3, CODE bỏ Nhóm hàng, lệch menu (a)–(g).
  Blocked:
- nhap-kho-con-lai → @junfoke → .plans/gop-db/nhap-kho-con-lai/plan.md (design: .plans/gop-db/nhap-kho-con-lai/design.md)
  Port 4 màn ERP "Kho › Nhập kho" còn lại: chờ báo thừa thiếu, phiếu báo thừa thiếu, nhập kho điều chỉnh kiểm kê, nhập lại điều chỉnh sai số liệu. Bắt đầu 22/10/2026, nhánh `feat/kho-nhap-kho-con-lai` (cả 2 repo, từ develop).
  Trạng thái: 🟡 Phase 1 (2 màn thừa thiếu) + Phase 2 (nhập kho điều chỉnh kiểm kê) XONG, đã commit 22/10 (chưa merge develop) — PHPUnit 12/12 + 9/9 + bấm thật. Kèm: chuyển màn ĐNNK sang `/warehouse/import-requests`. Phase 3 nhập lại BỎ — @nguyentrancu97 đã port (`/finance/warehouse-reimports`, develop 22/10); 09/11 gắn link menu Kho (client `b1121c720`).

- danh-muc-kho → @junfoke → .plans/gop-db/danh-muc-kho/plan.md (design: .plans/gop-db/danh-muc-kho/design.md · spec: docs/superpowers/specs/gop-db/2026-10-19-danh-muc-kho-design.md)
  Port 7 màn ERP "Danh mục → Kho" sang phân hệ Danh mục chung, nhóm "Kho" (bỏ Nhóm kho, bỏ đồng bộ CRM, 1 quyền "Quản lý kho"). Bắt đầu 19/10/2026; code nằm ở nhánh `feat/chuyen-doi-hang-hoa` (cả 2 repo, user chỉ định — chuyển từ `feat/warehouse-catalogs`, chưa commit).
  Trạng thái: 🟢 XONG đủ 7 màn (chưa commit) — verify API 2 góc nhìn + bấm thật local; đã ẩn bản ghi khoá ở Kế hoạch kiểm kê + popup vị trí Phiếu nhập kho. Tiếp: user review → commit → deploy (4 migration + seeder quyền) → admin gán quyền "Quản lý kho" vào vai trò. Ẩn bản ghi khoá ở Kiểm kê vị trí / Phiếu nhập kho dời sang phase 4.

- ton-kho-dau-ky → @junfoke → .plans/gop-db/ton-kho-dau-ky/plan.md (design: .plans/gop-db/ton-kho-dau-ky/design.md)
  Port màn ERP "Kho › Tồn kho đầu kỳ › Khai báo tồn kho đầu kỳ" sang phân hệ Kho (`/warehouse/beginning-stocks`), quyền riêng "Khai báo tồn kho đầu kỳ". Bắt đầu 20/10/2026, nhánh `feat/chuyen-doi-hang-hoa` (cả 2 repo, chưa commit).
  Trạng thái: 🟢 XONG, đã commit local 20/10 (chưa push) — PHPUnit `BeginningStockApiTest` 15/15; bấm thật local đủ luồng (thêm / sửa nhóm / xoá nhóm / import / xuất / popup chọn hàng; DB về đúng mốc). Tiếp: push → deploy chạy `PermissionsTableSeeder` → admin gán quyền vào vai trò.

- meeting-form-redesign → @dnsnamdang → .plans/gop-db/meeting-form-redesign/plan.md (spec: docs/superpowers/specs/gop-db/2026-10-15-meeting-form-redesign-design.md)
  Thiết kế lại màn Tạo/Sửa/Chi tiết meeting (5 tab) + 4 component dùng chung kiểu iOS. Bắt đầu 15/10/2026.
  Trạng thái: 🟢 Đã PUSH gop_db 15/10 (api 00c829746, client f4b44b9d9 — merge origin, giải 1 xung đột GeneralInfo): api f5f05eb01 + d62a22bd7 · client 18596a5dd + 868558c3c + 5cf8a8c71. Mockup chốt (design D1–D9). Deploy chạy migration 2026_10_14_000001. Wrap up 15/10: sau merge e2e 25 passed, PHPUnit 46/46. Tiếp: PR hrm-claude-config (.plans + SKILL), meeting-mobile.pen, gộp ~25 API màn Sửa meeting.
  🟡 **Phase 4 (19/10/2026) — gộp khối: ĐÃ PUSH gop_db hrm-client `09aa85902`** (user cho phép "Làm", chỉ `GeneralInfo.vue` +59/−60): ① Thông tin cuộc họp (Loại + Tên + Mục tiêu, data-sec="info") · ② Đối tác · ③ Thời gian · ④ Tài liệu. Đo DOM OK (header 36px, màu, Nội bộ đánh lại số, ô Tên cách 16px). Spec `meeting-form-sections` cập nhật + 1 ca mới — **chưa chạy**. Tiếp: chạy e2e khi được yêu cầu.
  🟡 **Phase 3 (19/10/2026) — form liền mạch + chuẩn header chung: ĐÃ PUSH gop_db `53421e1cb`** (hrm-client) (user "làm cả 2 bước").
  client: MeetingForm (card p-1) · GeneralInfo (màu theo khối, viền rgba(.28) bo 8px, dải rgba(.07), khối ⑤ slot #title) ·
  FileAttachmentTable (slot #title tuỳ chọn) · V2BaseFormSection (chuẩn header toàn phần mềm: 36px, căn giữa, dải slate, `body .card` thắng bản copy).
  Đo: 9 màn mọi header 36px lệch tâm 0 (trước 50–58px, lệch 3.5–4.5px); cột form meeting 1461 → 1327px = mockup. e2e mới
  `meeting-form-sections.spec.ts` (5 ca) — ĐÃ VIẾT, CHƯA CHẠY. Mockup: `mockup-lien-mach-2026-10-19.html`.

- meeting-form-perf (Giảm request khi mở màn Sửa / Chi tiết meeting) → @dnsnamdang → .plans/gop-db/meeting-form-perf/design.md
  Trạng thái: ⏸ **HOÃN (user 19/10: "lưu lại làm sau, xử lý UI trước")** — đề xuất xong, chưa duyệt, chưa code. Đo: Sửa 29 request / 2,2 MB,
  chi tiết về 14 s (tự thân 0,39 s); Chi tiết 39 request / 3,7 MB / 22 s. Nguyên nhân: chi tiết gọi ở mounted page nên xếp cuối hàng + tab ẩn
  v-show nạp danh mục. ⚠️ Không chuyển tab sang v-if: Lưu đọc projects qua $refs.meetingProject → thiếu payload = BE xoá liên kết dự án.

- meeting-tab-du-an-nhan-su → @dnsnamdang → .plans/gop-db/meeting-tab-du-an-nhan-su/plan.md
  Meeting web: tab Dự án TKT chỉ hiện khi đã chọn dự án, bỏ tạo dự án, chỉ xem chi tiết + phiếu; tab Điểm danh → "Nhân sự tham gia" (gộp Thành phần + Điểm danh). Bắt đầu 14/10/2026.
  Trạng thái: 🟢 Đã PUSH gop_db 15/10 cùng meeting-form-redesign. Checkpoint 15/10 (wrap up): xong 4 phase + KH bắt buộc chọn trước → Dự án lọc theo KH + sửa bộ lọc màn Dự án TKT (`freshFilters`) + dọn e2e/seed. e2e: investment-survey 22 · prospective-projects-filter 12 · meeting-target 7 · meeting-by-employees 17 đều xanh. Chờ user review + commit.

- meeting-chon-du-an-tkt → @dnsnamdang → .plans/gop-db/meeting-chon-du-an-tkt/plan.md
  Endpoint chọn Dự án TKT phân trang `options-for-meeting` dùng chung web + app (thay `getForMeeting?per_page=10000`). Bắt đầu 14/10/2026.
  Trạng thái: 🟢 Đã PUSH gop_db 15/10 (api d62a22bd7) — đủ Phase 1–4, Phase 3 đã gỡ getForMeeting, migration index đã chạy hrm_erp.

- phieu-nhap-kho (#11693) → @junfoke → .plans/gop-db/phieu-nhap-kho/plan.md
  Trạng thái: 🟡 **Đang code (15/10/2026)** — xong Phase 1–6 (danh sách, tạo, xếp hàng, nhập kho + GHI TỒN, in, Excel, lịch sử, barcode, nối nút); còn 5b Xuất lại/Nhập lại + QA. Nhánh `feat/finance-warehouse-import`, CHƯA commit.
  Scope (Q1 = port hết): danh sách + Excel, tạo từ ĐNNK, xếp hàng, nhập kho Lưu/Gửi (ghi tồn), chi tiết, Không duyệt, Hủy, In (46/30),
  lịch sử, **In barcode**, **Xuất lại / Nhập lại**; vận chuyển + bốc xếp; nối nút ĐNNK → PNK + menu `finance.js:153`. ~26,5 công.
  Để ERP: 2 màn thừa thiếu (F14/F15). 0 bảng mới, 0 migration, 3 quyền `api` mới. File đính kèm: `CmcS3Helper::putFiles(..., 'warehouse_imports')`.
  ⚠️ GOTCHA: lần đầu HRM ghi **tồn vật lý 8 bảng** — `PhysicalStockWriter` dùng chung (user OK), cần cả chiều xuất cho Xuất lại; đối chiếu song song ERP↔HRM.
  Spec: docs/superpowers/specs/gop-db/2026-10-15-phieu-nhap-kho-design.md | Tóm tắt: .plans/gop-db/phieu-nhap-kho/design.md

- decision-appendix-print-template (#10894) → @junfoke → .plans/gop-db/decision-appendix-print-template/plan.md
  Trạng thái: 🟡 **Xong BE + FE (09/10/2026)**, nhánh `gop_db`, CHƯA commit. BE verify tinker (3/4 loại QĐ); FE mới parse cú pháp, CHƯA xem trên trình duyệt.
  Scope: tab "Mẫu in PLHĐ" trên 4 loại QĐ + trường/bộ lọc "PLHĐ của quyết định" ở danh mục mẫu in; duyệt QĐ tự sinh PLHĐ lại (tắt từ 13/07, `aac01d75c`), thiếu mẫu → chặn 422.
  ⚠️ GOTCHA: mẫu PLHĐ có sẵn (id 17, 46) chưa gắn loại QĐ → lên bản là tab trống, không tạo được QĐ 4 loại tới khi HR gắn.
  Spec: docs/superpowers/specs/gop-db/2026-10-09-decision-appendix-print-template-design.md | Tóm tắt: .plans/gop-db/decision-appendix-print-template/design.md

- presale-customer-registers → @junfoke → .plans/gop-db/presale-customer-registers/plan.md
  Trạng thái: 🟢 **Xong BE + FE, khớp ERP + Playwright (08/10/2026)**, nhánh `develop`, CHƯA commit.
  Còn: admin gán quyền 1526 (Xem danh sách khách hàng đã đăng ký) cho vai trò.
  Tóm tắt: .plans/gop-db/presale-customer-registers/design.md

- sale-customer-debt-reports → @junfoke → .plans/gop-db/sale-customer-debt-reports/plan.md
  Trạng thái: 🟢 **Xong cả 3 màn (Chi tiết / Theo NV / Đối chiếu 1 KH) BE + FE, khớp ERP + Playwright (07/10/2026)**, nhánh `develop`, CHƯA commit.
  Còn: chạy SQL quyền 1683-1694 trên server + gán vai trò.
  Spec: docs/superpowers/specs/gop-db/2026-10-06-sale-customer-debt-reports-design.md | Tóm tắt: .plans/gop-db/sale-customer-debt-reports/design.md

- quan-ly-hang-hoa / **Phase 7 Luồng tính giá** (4 chứng từ YCHG → YCTG → PTG → KQ) → @namdangit → .plans/gop-db/quan-ly-hang-hoa/luong-tinh-gia/design.md
  Trạng thái: chốt Q1–Q20 + D1–D13 + P1 (`luong-tinh-gia/ton.md`); mockup T0 + design 7 đợt T1–T7 **user DUYỆT 11/10/2026**.
  **T1 Chính sách giá bán nội bộ XONG 11/10** (local, CHƯA push): worktree `websites/wt-chuyen-doi-hang-hoa` (API 8031 / Nuxt 3031, DB `hrm_erp_giacty`),
  merge LOCAL nhánh chung `feat/chuyen-doi-hang-hoa` — api `d50ccd8b5` (+3 so origin), client `0450fc8f7` (+9). 3 bảng `internal_price_policies*` +
  quyền 1656 đã chạy giacty. Màn `/sale/internal-price-policies` (Bán hàng › Quy chế - Thiết lập › Quy chế kinh doanh). PHPUnit MasterData 358/358,
  e2e `HRM/e2e/tests/sale/internal-price-policy.spec.ts` 8/8 (worktree: `BASE_URL=:3031 API_BASE=:8031 API_REPO=… --project=chromium --no-deps --workers=1`).
  **P2 XONG 11/10** (≥ 1 công ty mua có đủ 2 tỷ lệ; merge LOCAL api `6b7388ebb`, client `8dbd35ec1`).
  **T2 Nền CSDL luồng XONG 11/10** (`luong-tinh-gia/t2-plan.md`; T2-Q1 module MasterData, T2-Q2 hàng 2/5 ở màn Nhập thông tin): 9 migration + 16 model,
  mã `pcc.status=5` (vá lỗ G4 sửa giá hàng mã 5), quyền 1662–1664 (seeder riêng), lệnh `price-asking:backfill-groups` + `close-stale`; PHPUnit MasterData 372/372;
  giacty: migrate + seed + backfill 4.029 nhóm + close-stale THẬT 45 nhóm (user yêu cầu để đánh giá; sao lưu `wt-chuyen-doi-hang-hoa/backup-t2-20261011-1424/`).
  Merge LOCAL api `ee6928c96`, client `fd7a87d4d` — code CHƯA push. Tài liệu đã push hrm-claude-config `26189ed`.
  **T3 YCHG XONG 11/10** (`luong-tinh-gia/t3-plan.md`; chốt T3-Q1..Q6): BE 6 lớp `Services/PriceCalculation/` + 12 route `master-data/price-asking-requests`,
  FE `/sale/price-asking-requests` (danh sách cây nhóm, Thêm/Sửa/Chi tiết, popup chọn hàng + lý do) + tick hàng ở màn Nhập thông tin / Đang KD; close-stale `--by` (T3-Q6).
  PHPUnit 382/382, Playwright MCP đạt (dữ liệu thử đã dọn); e2e `tests/sale/price-asking-request.spec.ts` viết, chưa chạy. Merge LOCAL api `731db49f1`, client `92bc61723` — CHƯA push.
  giacty: log close-stale + 45 nhóm đã ghi người chạy = 13 (user chốt). Role `T1_UAT_NAMDANG` giữ cho user test.
  **T4 YCTG XONG 11/10** (`luong-tinh-gia/t4-plan.md`; chốt T4-Q1 bỏ ô tick · Q2 xem KQ ở T4, Tạm tính T5 · Q3 xoá chỉ Đang tạo · Q4 menu sau YC hỏi giá):
  `/sale/price-calculate-requests` (danh sách, form 2 tab, popup chọn nhóm), KTMH Từ chối, "Chi tiết kết quả" dùng chung YCHG + YCTG, nút Lập YCTG ở YCHG.
  PHPUnit 389/389, Playwright MCP đạt (dữ liệu thử đã dọn); e2e T3 + T4 **12/12 passed** (11/10). Merge LOCAL api `e94ebec84`, client `23ebfa9d7` — CHƯA push.
  **T5 PTG XONG 11/10** (`luong-tinh-gia/t5-plan.md`; chốt T5-Q1 KTMH sửa số XNK như ERP · T5-Q2 cho xoá PTG Đang tạo; C14 / C15 user xác nhận):
  `/finance/price-calculates` (danh sách, form 3 tab, Tạm tính), tách lõi ghi giá `ProductPriceWriter`, G5 báo ngược dòng PTG (giá thực áp), chặn chéo G4 ↔ PTG ↔ PTG,
  KQ + đóng nhóm / YCHG. PHPUnit 396/396, Playwright MCP đạt (dữ liệu thử đã dọn). Merge LOCAL api `9e738e18f`, client `7bd5aa626` — CHƯA push (api +21, client +19).
  e2e `tests/finance/price-calculate.spec.ts` + T4 **13/13 passed** (11/10); spec T4 đổi selector `.price-input-table`. Không có e2e riêng G4/G5 (PHPUnit phủ).
  **T6 Bản in XONG 12/10** (`luong-tinh-gia/t6-plan.md`; T6-Q1 cả 4 chứng từ dùng blade `_layout`): 4 route print-data, nút In / In kết quả ở YCHG / YCTG / PTG.
  PHPUnit 397/397; đo 4 bản in đạt. Merge api `1e194fe5c`, client `58965aa63` — **ĐÃ PUSH nhánh chung 12/10** (T1–T6; KHÔNG vào gop_db). e2e T3 + T4 + T5 (có ca In) **19/19 passed** 12/10.
  "In" ở menu dòng 3 danh sách đã đo 12/10 (đạt).
  **13/10 VIỆC NGOÀI LUỒNG (bảng C)**: soát 38 mục + chốt 16 câu (`quan-ly-hang-hoa/ngoai-luong/soat-bang-c.md`); A7 (phase 2c/3/4/5) thuộc lần prod này nhưng làm SAU.
  Đợt **C-a** (N61 N59 N54 N62 N60 N68 N58 N63 N67) + **C-a2** (N77 giá vốn lộ qua trang chứng từ, `ProductUnit::$hidden`; N77-b) XONG — ERP nhánh chung `feat/2d1-erp-khong-loi` **ĐÃ PUSH** `3f017e66dd` (kéo gop_db `43c8a09fbf`).
  Đợt **C-b** (chặn ghi 9 danh mục + pi-* ở ERP, N32 lan thuế HRM, N33, N42, N78): khảo sát + chốt C-b-1…5 xong (`ngoai-luong/cb-khao-sat.md`), plan `ngoai-luong/cb-plan.md` — CHỜ "làm".
  **C-d XONG 13/10** (`ngoai-luong/cd-plan.md`): N27 N14 N13 N74 N73 N75 + A8 — merge LOCAL nhánh chung api `72f350cd8`, client `baad69b58` + api `bbc4cf8b2` (provision quyền giá vốn) — **ĐÃ PUSH nhánh chung 13/10** (api `bbc4cf8b2`, client `baad69b58`).
  Đời xe 7338: mở bước 2,3s → 0,8s, lưu BE ~3,3s → 0,8s. e2e 7 spec: 41 qua · 2 bỏ qua (13/10). Ngoài luồng mới N82–N88 ghi ở cuối cd-plan.
  **C-c XONG 13/10** (`ngoai-luong/cc-plan.md`): N41 N43 N44 (gỡ hết xuất hàng hoá ERP — user) N45 N46 N49 N50 N51 + N39 tài liệu — + N89 gỡ xuất hàng tạm — **ĐÃ PUSH** ERP `ad57aec450`. PHPUnit ERP 94/94. hrm-claude-config `c1bd5c8` (CLAUDE.md ERP) chưa push.
  **C-e XONG 13/10** (`ngoai-luong/ce-plan.md`): N1 — ERP đọc bảo hành / tồn tối thiểu theo công ty (17 chỗ chép chứng từ, chi tiết, popup, 2 báo cáo; Luân chuyển bắt buộc chọn công ty) — ERP **ĐÃ PUSH** `d7226cd1b9`. PHPUnit ERP 103/103. Ghi N90, N91.
  **C-f XONG 13/10** (`ngoai-luong/cf-plan.md`): N65 lệnh `price:cleanup-stale` + cron `<=` có chốt chặn (dữ liệu cũ chưa dọn ⇒ cron dừng), N26 runbook Phần 4 — ERP **ĐÃ PUSH** `4ec31c6ee4`. PHPUnit ERP 108/108. Hết bảng C (trừ N82–N91 ghi lại).
  **A7 Phase 5 XONG 13/10** (`go-bo-danh-muc-khong-dung/plan.md`): gỡ màn Nhóm hàng hoá + Lĩnh vực ở ERP (16 route stopped-generic, bỏ 3 link menu, giữ bảng + `groups.searchData`) — ERP **ĐÃ PUSH** `3aaae676fe`. Còn A7: Phase 4 · 2c. Phase 3 khảo sát 13/10 = đã hấp thụ vào 2-A/2-C/Phase 8/C-e (`phan-quyen-hang-hoa-theo-cong-ty/khao-sat.md`) — đề xuất đóng, user chuyển sang Phase 4.
  **A7 Phase 4 — popup chọn hàng hoá dùng chung (13/10):** brainstorm xong, mockup đã duyệt, Phần 1–5 đã duyệt (ERP thay ruột 2 partial chính). Spec `docs/superpowers/specs/gop-db/2026-10-13-popup-chon-hang-hoa-dung-chung-design.md` — spec + plan đã duyệt. **Bước 4.1 + 4.2 XONG 13/10** (merge local nhánh chung: api `7e5c63b1a`, client `aa13b7038` — ĐÃ PUSH 13/10): 2 cờ dịch vụ trên Tính chất (migration đã chạy `hrm_erp_giacty`) + API `product-picker/search|tree-counts|items`; tồn bán được đối chiếu ERP lệch 0/15.345; 9 ca < 1s; review 3 Important đã sửa. Ledger `popup-tim-kiem-hang-hoa/progress.md`. **Bước 4.3 XONG 14/10** (merge local nhánh chung: api `41a64bed6`, client `094412b40` — ĐÃ PUSH 14/10): `ProductPickerPanel` thay phần tìm hàng của popup Thêm mới (báo giá/BOM/6 form kho), cây catalog chế độ picker, cấu hình cột riêng; xoá BomBuilderAddProductModal; sửa 403 công ty đang làm việc; review 1 Important + chặn bấm đúp đã sửa, 9 minor để lại (progress.md). E2E 14/10 (worktree 3031/8031, Node 20, --workers=1): product-picker-ui 5/5, products-catalog-popup-ui 7/7, price-asking-temp-product + quotation-unit-select 14/15 — 1 đỏ có sẵn ghi **N92**: `quotation-unit-select-nocost.spec.ts` gõ cứng 90,000/50,849 trong khi fixture `unit_alt_retail` = 60,000 / `unit_alt_cost` = 31,482 (bản có quyền đã đọc FX, bản không quyền chưa) — API trả đúng 60,000 + cost null cho 2 tài khoản; không do thay đổi 4.3. Còn 4.3b (popup CSKH chế độ máy) · 4.4–4.5 (ERP). **Bước 4.4 XONG 14/10** (nhánh chung api `db6f95787`, ERP `4a0b8a60e3` — ĐÃ PUSH 14/10): 2 partial ERP `searchProduct` (99 view) + `searchProductQuotation` (27) dùng popup AngularJS mới `productPicker` đọc API HRM qua route trung gian `/admin/hrm/product-picker/*` (JWT phiên; local SSO tắt ⇒ tự ký); danh sách khoá HĐ / kho / hàng đang giữ do ERP tính (`LegacyPickerScope`) gửi `only_ids`; báo cáo chọn toàn bộ hàng; API HRM thêm `scope=all`, `only_ids`, `service_quotation_only`, POST, `brand_id`. ERP PHPUnit 149/149, picker HRM 33/33, Playwright đủ nhóm màn (ledger `popup-tim-kiem-hang-hoa/progress.md`). N93 ĐÓNG (báo giá/đơn/HĐ thanh lý không còn dùng ⇒ bỏ qua, không sửa; báo giá + HĐ dự án vẫn dùng), N94, N95 (cột tồn lắp ráp), N96 ĐÓNG (báo giá thường ERP không còn dùng ⇒ bỏ qua). Còn 4.3b · 4.5. **Bước 4.5 XONG 14/10** (nhánh chung api `f5bf2e01c`, ERP `370fdd64de` — ĐÃ PUSH 14/10): popup tương đương / thiết bị / KM / 5 màn đặt hàng (YC gốc giữ Xem tồn theo kho + Hết tồn; TN giữ lọc NCC) / lỗi thiết bị ⇒ popup mới; gỡ 9 partial cũ + 20 include thừa (N94; báo cáo nhẹ 6,06 → 3,89 MB); API HRM thêm `out_of_stock`, `filter_ids`. ERP PHPUnit 176/176, picker HRM 37/37. Ghi N97 (thêm hàng tay NK 2 / TN mới lỗi sẵn từ 01/2024). Còn 4.3b. **Bước 4.3b XONG 14/10** (nhánh chung api `3b7dd0f1a`, client `e3377eb7e`, ERP `d7f15cfcca` — ĐÃ PUSH 14/10): vỏ `V2ProductPickerModal`; 8 chỗ CSKH HRM dùng popup mới (vật tư theo máy = chế độ máy, vật tư gói BD / vật tư thay thế = hàng dùng cho DV); chỗ chọn máy/thiết bị + Tra cứu tồn tìm toàn bộ hàng trừ status 0 (`all_active`, đồng bộ ERP); gói BD gom theo Loại SP; gỡ ProductSearchModal/GroupSearchModal + 4 endpoint cũ. PHPUnit ERP 178/178, picker HRM 41/41. **Hết Phase 4.** Treo: **N100** (gói BD `group_id` → Loại SP, chờ mapping user — CHẶN GO-LIVE), N95, N97, N98, N99, câu hỏi Bảo hành hãng.
  ### Checkpoint — 2026-10-14 (A7 Phase 2c — danh mục xe công ty)
  - ✅ XONG + ĐÃ PUSH 14/10: hrm-api `8f5990cca`, hrm-client `cf5efd2ea`, ERP `ca5fa294de` (`quan-ly-hang-hoa/chuyen-danh-muc-xe/plan-2c.md`). Chốt Q1–Q4 (có Nhiên liệu · ERP chặn ghi 10 danh mục xe · menu nhóm Xe · 8 quyền **1720–1727**). MasterData 532/532; e2e vehicles-ui 8/8, product-catalog-ui 29/31 (2 ca N106 có sẵn). Playwright đo DOM HRM + ERP đạt; role tạm đã gỡ; số dòng bảng đúng mốc.
  **A3 (2-E) — Xuất Excel hàng hoá + nghiệm thu "ERP không vỡ" (15/10):** Excel 5 màn XONG, merge nhánh chung (api `b38852de0`, client `0469c32a3`) — ĐÃ PUSH 15/10. Quyền 1654 (seeder riêng `ProductExportPermissionSeeder`, đã chạy giacty). MasterData 546/546, ProductExportApiTest 9/9, e2e products-export-ui 6/6. Nghiệm thu T5 (2 lượt; lượt 2 user cho ghi dữ liệu thử + chốt N110 chạy đủ luồng giá UI): 12/14 đạt, B2 đạt một phần ((iii) công ty khác chỉ đo SQL + API 403), B3' không đạt ⇒ **N111** (màn chi tiết hàng ERP đọc cột phân loại cũ) — ĐÃ SỬA 15/10: xem chi tiết chuyển sang HRM, ERP `bfbd794503` (ĐÃ PUSH 15/10), PHPUnit ERP 187/187. Dữ liệu đã dọn, mốc 84 bảng trước = sau; ERP 8090 đã tắt. Report `quan-ly-hang-hoa/excel-nghiem-thu-2e/nghiem-thu.md`.
  **Sửa lỗi mở 15/10:** N79 N82 N84 N85 N86 N87 N91 N97 N98 đã sửa, N99 đóng (không tái hiện) — ĐÃ PUSH 15/10: hrm-api `ca4a37802`, hrm-client `f211bd195`, ERP `f19ef0abca`. Migration index N84 đã chạy giacty. MasterData 553/553, ERP PHPUnit 191 OK, e2e products-form-loimo-ui 5/5 + products-form-ui 17/17 (1 skip sẵn). Lỗi mới N112–N116, N120, N121 (soat-bang-c.md). N79: VAT DV bảo hành theo danh mục chi phí — user chốt giữ.
  **Sửa lỗi mở 15/10 — đợt bổ sung:** N112 (api `4bdcf760e`), N114 + N116 (client `baa5a3563`), N120 + N121 (ERP `7bfe798a9f`) — ĐÃ PUSH 15/10. MasterData 557/557, ERP PHPUnit 194 OK, e2e products-form-loimo-ui 7/7 + products-form-ui 17/17 (1 skip sẵn). N113, N115 để sau. Lỗi mới N122, N123, N126, N127.
  **Đổi luật chép giá (15/10):** nhóm chia sẻ 1·3·4 (hệ số công ty nhận, không có = 1), tự quản 2·7 (chỉ hàng mình làm chủ), 5/6/8 bỏ — api `5ab7ab2ac` (ĐÃ PUSH 15/10). Backfill dry-run trên hrm_erp: TỔNG GHI 810.016 (cũ 1.042.371). MasterData 557/557. Treo: dọn giacty (user "dọn sau"), N128 (HP chỉ còn 3 mã).
  - Deploy: gán quyền HRM cho người đang thao tác TRƯỚC khi bật chặn ERP (checklist trong plan-2c). Ngoài luồng mới N102–N107.

  **Popup chọn hàng — sửa sau nghiệm thu (15/10):** N129 lọc Thương hiệu/Hãng SX/Xuất xứ ra 0 hàng (V2BaseSelectInModal `multiple`) · N131 nhãn ERP · N132 panel catalog 280px · N134 cấu hình cột bấm sớm tự mở (mixin chung) + STT · N135/N136 bảng theo mẫu MISA (header phẳng, 1 dòng "…" + tooltip đen `utils/directives/overflowTooltip.js`, mặc định 20) — ĐÃ PUSH 15/10: hrm-client `41085f380`, ERP `4462d1178b`. e2e product-picker-filters-ui 6/6. Ngoài luồng mới: N130 (popup nuốt lỗi 422 thành "0 hàng"). Chi tiết `quan-ly-hang-hoa/popup-tim-kiem-hang-hoa/plan.md` Phần G.

  **Merge gop_db ⇒ nhánh chung (15/10, đồng bộ 1 chiều):** hrm-api `8e7dd4322` (275 commit, 4 xung đột — seeder quyền chuyển 18 quyền feature sang `perm()` theo tên), hrm-client `0d7c28f11` (299 commit, 10 xung đột) — ĐÃ PUSH 15/10. 23 migration gop_db CHƯA chạy vào `hrm_erp_giacty` (user: chưa chạy). MasterData 556/557 (đỏ = N137). Mở: **N137 🔴** 3 file gop_db đọc giá không theo công ty (chặn go-live, user: làm sau) · N138 runbook đổi sang `permission:sync` · N139 khoá trùng `attachment_types` · N140 port "xem trước ảnh" vào popup chọn hàng. Chi tiết `quan-ly-hang-hoa/ngoai-luong/soat-bang-c.md`.

  **Popup Xây dựng catalog + bảng chung + bộ lọc hàng hoá (15/10, Phần H):** V2BaseDataTable theo mẫu MISA (~235 màn) · menu Danh mục gom nhóm Hàng hoá + "Xe - Logistics" · popup Xây dựng catalog đồng bộ style/bộ lọc picker + Còn tồn + cột Tồn kho (tồn vật lý công ty) · nút ẩn/hiện cây catalog (2 popup HRM + ERP) · màn công ty/đang KD: catalog thành nhóm đầu nâng cao (SmartFilterPanel `field.group` + slot `quick-search-extra`). ĐÃ PUSH 15/10: api `35d101453`, client `cb907f37b`, ERP `af4780843f`. Ngoài luồng mới N141 (e2e thiếu quyền 2c), N142 (spec Mẫu in tem). Chi tiết `quan-ly-hang-hoa/popup-tim-kiem-hang-hoa/plan.md` Phần H.

  ### Checkpoint — 2026-10-15 (wrap up 3)
  Vừa hoàn thành: Phần H (bảng chung MISA, menu Danh mục, popup Xây dựng catalog, ẩn/hiện cây, bộ lọc màn hàng hoá) — ĐÃ PUSH hrm-api/hrm-client/ERP + hrm-claude-config `2004eb3`.
  Đang làm dở: không. ERP 8090 tắt; HRM 8031/3031 chạy.
  Bước tiếp theo: N137 🔴 trước prod; N141/N142 (e2e); N130; N100/N128 chờ user.
  Blocked: N100 (mapping), N128 (chốt HP).

  ### Checkpoint — 2026-10-16 (wrap up — tài liệu SRS + testcase)
  Vừa hoàn thành: SRS + testcase màn Hàng hoá nhập thông tin (+ tạo/sửa/chi tiết/xoá/khoá/lập YCHG/xuất Excel) — `quan-ly-hang-hoa/srs-testcase/` (177 TC, 25 TC giá bán). Không đụng source.
  Đang làm dở: không.
  Bước tiếp theo: chờ user duyệt; SRS màn kế tiếp của luồng (Cập nhật giá bán → Duyệt giá bán → YCHG → YCTG → PTG). Phát hiện mới N166–N169 (`viec-con-lai.md`).
  Blocked:

  ### Checkpoint — 2026-10-15 (wrap up 2 — sau merge gop_db)
  Vừa hoàn thành: merge origin/gop_db ⇒ feat/chuyen-doi-hang-hoa (api `8e7dd4322`, client `0d7c28f11`) + ĐÃ PUSH; không nằm trong gop_db.
  Đang làm dở: không. Worktree sạch; 23 migration gop_db chưa chạy trên giacty; ERP 8090 tắt, HRM 8031/3031 chạy.
  Bước tiếp theo: N137 (sửa đọc giá theo công ty ở ContractService + 2 service YCXH) khi user cho làm; hỏi chạy 23 migration; N138 cập nhật runbook; N130/N140 chờ chốt.
  Blocked: N100 mapping; N128 chốt nghiệp vụ HP.

  ### Checkpoint — 2026-10-15 (wrap up)
  Vừa hoàn thành: popup chọn hàng Phần G (N129 N131 N132 N134 N135 N136) — ĐÃ PUSH hrm-client `41085f380` + ERP `4462d1178b`.
  Đang làm dở: không. ERP 8090 đã tắt; HRM 8031/3031 chạy.
  Bước tiếp theo: N130 nếu user cho làm; N100 (chờ mapping) · N128 (chờ chốt HP) · N122/N123/N126/N127 — xem `quan-ly-hang-hoa/viec-con-lai.md`.
  Blocked: N100 mapping, N128 chốt nghiệp vụ.

  ### Checkpoint — 2026-10-14 (wrap up)
  Vừa hoàn thành: A7 Phase 4 trọn (4.4 · 4.5 · 4.3b) — ĐÃ PUSH 3 repo (api `3b7dd0f1a`, client `e3377eb7e`, ERP `d7f15cfcca`); tổng hợp lại việc còn lại `quan-ly-hang-hoa/viec-con-lai.md` (bản 14/10).
  Đang làm dở: không. Role tạm / bản ghi thử đã gỡ hết. HRM 8031/3031 chạy; Playwright MCP có thể treo (tab cũ beforeunload).
  Bước tiếp theo: A7 Phase 2c (biển số · lái xe ngoài · danh mục xe) — khảo sát ⇒ hỏi tồn ⇒ xin "làm". N100 task riêng khi user gửi mapping nhóm cũ → Loại SP.
  Blocked: N100 chờ mapping.
  ### Checkpoint — 2026-10-14 (A7 Phase 4 — bước 4.3b, hết Phase 4)
  Vừa hoàn thành: 4.3b (F-T1…F-T8 + final review/fix) — merge LOCAL 3 nhánh chung, chưa push.
  Đang làm dở: không. Role tạm + bản ghi thử đã xoá; ERP server tắt; HRM 8031/3031 chạy. Playwright MCP có thể treo (tab cũ beforeunload) — restart MCP nếu cần.
  Bước tiếp theo: user push 2 repo; N100 (chờ mapping nhóm cũ → Loại SP từ user ⇒ khảo sát + xin "làm"); trả lời câu hỏi Bảo hành hãng; A7 phase 2c.
  Blocked: N100 chờ mapping.
  ### Checkpoint — 2026-10-14 (A7 Phase 4 — bước 4.5)
  Vừa hoàn thành: 4.5 (E-T1…E-T7 + final review/fix) — merge LOCAL nhánh chung, chưa push.
  Đang làm dở: không. Server ERP 8090–8093 đã tắt; role tạm 119990–120010 + bản ghi thử đã xoá; HRM 8031/3031 vẫn chạy.
  Bước tiếp theo: user push (`! git -C …/wt-chuyen-doi-hang-hoa/hrm-api push origin feat/chuyen-doi-hang-hoa` + `! git -C …/wt-erp-2d1 push origin feat/2d1-erp-khong-loi`); rồi 4.3b (popup CSKH chế độ máy HRM). Treo: N95 (cột tồn lắp ráp), N97.
  Blocked: —
  ### Checkpoint — 2026-10-14 (A7 Phase 4 — bước 4.4)
  Vừa hoàn thành: 4.4 ERP thay ruột 2 partial chọn hàng (D-T1…D-T7 + final review/fix) — merge nhánh chung — ĐÃ PUSH 14/10.
  Đang làm dở: không. Server ERP 8090 đã tắt; role tạm 119930–119933 đã gỡ; HRM 8031/3031 vẫn chạy.
  Bước tiếp theo: user push khi muốn (`! git -C …/wt-chuyen-doi-hang-hoa/hrm-api push origin feat/chuyen-doi-hang-hoa` + `! git -C …/wt-erp-2d1 push origin feat/2d1-erp-khong-loi`); rồi 4.3b (popup CSKH chế độ máy HRM) hoặc 4.5 (3 partial phụ ERP + searchProduct2 + gỡ cũ, kèm N94); N95 chờ user.
  Blocked: —
  ### Checkpoint — 2026-10-13 (A7 Phase 5)
  Vừa hoàn thành: Phase 5 code + PHPUnit 108/108 + Playwright ERP.
  Đang làm dở: không.
  Bước tiếp theo: chọn phase A7 tiếp (3 / 4 / 2c) ⇒ khảo sát.
  Blocked: —
  ### Checkpoint — 2026-10-13 (C-f)
  Vừa hoàn thành: C-f code + test + chạy thử bản sao + runbook.
  Đang làm dở: không.
  Bước tiếp theo: A7 (phase 2c/3/4/5) — khảo sát.
  Blocked: —
  ### Checkpoint — 2026-10-13 (C-e)
  Vừa hoàn thành: C-e code + PHPUnit + chép thật (rollback) + Playwright ERP.
  Đang làm dở: không.
  Bước tiếp theo: C-f · A7.
  Blocked: —
  ### Checkpoint — 2026-10-13 (C-c)
  Vừa hoàn thành: C-c code + PHPUnit + Playwright ERP 8090 trước/sau — merge local ERP.
  Đang làm dở: không. Server 8090 tắt, role tạm gỡ.
  Bước tiếp theo: C-e (N1 bảo hành / tồn tối thiểu theo công ty) · C-f · A7.
  Blocked: —
  ### Checkpoint — 2026-10-13 (C-d)
  Vừa hoàn thành: C-d code + PHPUnit + Playwright MCP + đo BE — merge local.
  Đang làm dở: không. Server 8031 / 3031 đang chạy.
  Bước tiếp theo: C-c · C-e · C-f · A7 (đã push C-d).
  Blocked: —
  ### Checkpoint — 2026-10-13 (wrap up 6)
  Vừa hoàn thành: C-b (chặn ghi 9 danh mục + pi-* 6 nhóm + N81 pi-groups/brands/manufactures, menu 12 link HRM, 10 màn danh sách bỏ nút ghi,
  N78 Quy chế, HRM N32 lan thuế) — ĐÃ PUSH ERP `42bbe92ae2`, HRM api `5d109a505`. Khảo sát + chốt C-d-1…3 + mockup `ngoai-luong/mockup-doi-xe.html` + plan `ngoai-luong/cd-plan.md`.
  Đang làm dở: không (C-d chưa mở nhánh, chưa sửa source). Server ERP 8090 đã tắt; HRM 8031/3031 vẫn chạy.
  Bước tiếp theo: user duyệt mockup đời xe + cho "làm" C-d (kèm hỏi có CHẠY e2e không) ⇒ code BE/FE ⇒ Playwright 7338/7578 ⇒ PHPUnit; sau đó C-c · C-e · C-f · A7.
  Blocked: chờ user duyệt mockup + "làm".
  ### Checkpoint — 2026-10-13 (wrap up 5)
  Vừa hoàn thành: C-a + C-a2 (code, PHPUnit ERP 89/1 đỏ sẵn, Playwright ERP 8090, checksum) — đã push; khảo sát + chốt + plan C-b.
  Đang làm dở: không. Role tạm đã gỡ, server 8090 đã tắt; HRM 8031/3031 vẫn chạy.
  Bước tiếp theo: xin "làm" plan C-b (ERP `feat/cb-chan-ghi-danh-muc` + HRM `feat/cb-thue-suat-lan`) ⇒ code ⇒ kiểm; sau đó C-d (HRM) · C-c (lỗi cũ ERP, kèm đo lại bố cục chi tiết hàng hoá sau N51) · C-e (N1) · C-f (dữ liệu/runbook) · rồi A7.
  Ghi riêng làm sau (ngoài hàng hoá): route lịch sử chung chưa gate (N64), YC xuất hàng lộ tài chính HĐ (N80) — mục Lưu ý đầu file.
  Blocked: —
  ### Checkpoint — 2026-10-12 (wrap up 4)
  Vừa hoàn thành: T5 PTG + T6 Bản in (code, PHPUnit 397/397, Playwright MCP, e2e T3 + T4 + T5 19/19) — ĐÃ PUSH nhánh chung `feat/chuyen-doi-hang-hoa`
  (api `1e194fe5c`, client `58965aa63`). Spec e2e ở `HRM/e2e/tests/{sale,finance}/price-*.spec.ts` (ngoài git).
  Đang làm dở: không. Dữ liệu thử / role tạm đã dọn; quy chế công ty 1 về gốc; `.env` worktree về gốc (không `ERP_URL`). Server 8031 / 3031 đang chạy.
  Bước tiếp theo: plan T7 (chặn ERP 4 chứng từ — middleware `ProductMovedToHrm`, 41 route giữ tên, 5 link topmenubar, bỏ 3 thẻ dashboard, gỡ `PriceCalculate.*`
  khỏi miễn audit; nghiệm thu tổng; chạy thử runbook §11 trên bản sao DB tạm rồi DROP) ⇒ hỏi tồn ⇒ xin "làm".
  Blocked: —
  ### Checkpoint — 2026-10-11 (T5)
  Vừa hoàn thành: T5 PTG (code + kiểm + merge local).
  Đang làm dở: không.
  Bước tiếp theo: user soát PTG trên 3031 · push khi user báo · plan T6 Bản in.
  Blocked: —
  ### Checkpoint — 2026-10-11 (wrap up 3)
  Vừa hoàn thành: T3 YCHG + T4 YCTG (code, PHPUnit MasterData 389/389, Playwright MCP, e2e T3 + T4 12/12) — merge LOCAL nhánh chung
  api `e94ebec84` · client `23ebfa9d7` (api +18, client +17 so origin, CHƯA push). Spec e2e ở `HRM/e2e/tests/sale/price-{asking,calculate}-request.spec.ts` (ngoài git).
  Đang làm dở: không. Server worktree api 8031 / Nuxt 3031 đang chạy; giacty sạch dữ liệu thử; role `T1_UAT_NAMDANG` giữ cho user test.
  Bước tiếp theo: user soát YCHG / YCTG trên 3031 · push khi user báo · plan T5 PTG (+ Tạm tính, nút KTMH "Tính giá", refactor ghi giá G4/G5 §5) ⇒ hỏi tồn ⇒ xin "làm".
  Blocked: —
  ### Checkpoint — 2026-10-11 (T4)
  Vừa hoàn thành: T4 YCTG (code + kiểm + merge local).
  Đang làm dở: không.
  Bước tiếp theo: user soát YCTG · chạy e2e T3 + T4 khi user cho · push khi user báo · plan T5 PTG.
  Blocked: —
  ### Checkpoint — 2026-10-11 (T3)
  Vừa hoàn thành: T3 YCHG (code + kiểm + merge local).
  Đang làm dở: không.
  Bước tiếp theo: user soát YCHG trên 3031 · chạy e2e khi user cho · push khi user báo · plan T4 YCTG.
  Blocked: —
  ### Checkpoint — 2026-10-11 (wrap up 2)
  Vừa hoàn thành: P2 + T2 (code, DB giacty, PHPUnit 372/372, Playwright) + chạy thật close-stale trên giacty; user duyệt T2-C1 + điểm tự chốt phần đầu phiếu.
  Đang làm dở: không. Role tạm `T1_UAT_NAMDANG` (id 107124) còn trên giacty — user chưa cho gỡ. Server worktree api 8031 / Nuxt 3031 đang chạy.
  Bước tiếp theo: (1) user đánh giá kết quả close-stale (log `created_by` = 0 ⇒ T3 hiện "Hệ thống" hoặc thêm `--by`); (2) push code nhánh chung: CHỜ user báo;
  (3) plan T3 YCHG (BE + 2 màn + nút ở màn hàng hoá + thông báo) ⇒ hỏi tồn ⇒ xin "làm". e2e mới (products-read api 3b, ui ô lọc entering; P2b) chưa chạy.
  Blocked: —

- meeting-theo-doi-tuong → @namdangit → .plans/gop-db/meeting-theo-doi-tuong/design.md
  Trạng thái: **ĐÃ PUSH gop_db 09/10/2026 (api 59537031f, client 3ea829c51)**. Spec e2e nằm ở HRM/e2e (ngoài git). PHPUnit MeetingTarget 26/26 + MeetingByProjects 28/28; e2e `meeting-target` 11/11 (chạy `--no-deps`).
  Đã sửa 5 lỗi nhỏ sau review (xem design.md). Đã chạy 2 migration vào DB local `hrm_erp` (`meeting_types.target_type`, `meetings.contract_id`). Còn: cập nhật thiết kế app mobile.
  Loại meeting thêm "Meeting theo đối tượng" (Dự án TKT / Hợp đồng) → bắt buộc chọn đối tượng; bỏ checkbox "Meeting theo dự án".
- ycxh-xuat-ban-sc-bd-type17 (YCXH loại 17 — Xuất bán SC-BD / XUAT_BD_SC, trọn chuỗi) → @dangquang.tom → .plans/gop-db/ycxh-xuat-ban-sc-bd-type17/
  Port loại xuất 17 (XUAT_BD_SC) từ ERP sang HRM, trọn chuỗi. Loại thứ 3/3 đợt này (15 → 4 → 17). Nguồn: HĐ dịch vụ SC-BH, wr_service_contract_items.type=1 (anh em loại 16 type=0); loại 17 CÓ delivery. Nguyên tắc tối thượng: "làm đúng ERP, không tự bổ sung gì cả".
  **Trạng thái (19/10): THIẾT KẾ ĐÃ CHỐT ("1 đúng, 2 ok") + SPEC VIẾT XONG — chờ user review spec trước writing-plans. Điều tra ERP flow 17 + hiện trạng HRM XONG (scratchpad/sdd-type17/*). Spec: docs/superpowers/specs/gop-db/2026-10-19-ycxh-xuat-ban-sc-bd-type17-design.md · design.md tóm tắt đã fill. Phạm vi: create→chain→finalize→accounting(đầy đủ gồm HTHT)→screens IN; loại 16/sale-return-17/downstream reports OUT. Quyết định cần user duyệt: đổi type-hint SupportAccountingTrait Contract→interface SupportAccountable để tái dùng engine HTHT loại 21 (chạm hàm dùng chung). Loại 4 ĐÃ commit+push develop (hrm-api b17e77e6a, hrm-client 24a03e33e).**

- ycxh-xuat-tra-ncc-type4 (YCXH loại 4 — Xuất trả nhà cung cấp, trọn chuỗi) → @dangquang.tom → .plans/gop-db/ycxh-xuat-tra-ncc-type4/
  Port loại xuất 4 (XUAT_TRA_NCC) từ ERP sang HRM, trọn chuỗi. Loại thứ 2 trong 3 loại đợt này (15 → 4 → 17, làm từng loại).
  Nguồn = YCNH (product_import_requests, type∈{1,2,12,13,15}, status 5 DA_HACH_TOAN, is_complete, created_by self). 2 chuỗi: PXH thẳng từ YCXH + YCXH→ĐNXK→PXK→PXH. Hạch toán Nợ 3311/Có 156/Có 33311; map HĐ 2→InlandBuyContract / 15→InlandBuyContractNew.
  **Trạng thái (17/10 — HOÀN TẤT + ĐÃ COMMIT/PUSH develop: hrm-api b17e77e6a, hrm-client 24a03e33e): Task 1-8 + helper hiển thị (Task 7) XONG, subagent-driven. BE: canSupplierReturn/getDataForReturn (Finance ProductImportRequest), API data-for-supplier-return + search YCNH, createFromSupplierReturn (CREATABLE_TYPE_IDS+=4, giữ giá vốn ≠0), guard gửi duyệt + per-line SL≤remaining (self-exclude khi sửa, fix I-1), side-effect finalize cả 2 đường (returned_qty+=, type12 arrived+allocated-=, type13 allocated-=, exported_qty+=, YCXH status5), hạch toán nhánh type 4 + supplier resolve 2 path + VAT=0 bỏ 33311, helper resolveSupplierReturnInfo (NCC+contract_code 2/15). FE: form YCXH loại 4 + SupplierReturnSearchModal + field-relevance. Smoke UI PASS (form.type=4, isSupplierReturnType=true). Final whole-branch review OPUS **APPROVED spec + APPROVED quality** (0 Critical/0 Important/2 Minor): M1 applyAllScope → BÁC (ERP searchData cũng searchByFilter cùng scope :1233-1333, mirror 1:1); M2 trim NCC EP2 → FIX gỡ trim (ProductImportRequestController.php:112 raw fullname khớp ERP + Assign ctrl), php -l sạch. Dọn record test 39371+detail trên erp_hrm_check XONG. ĐÃ commit+push (rebase lên origin/develop, không conflict; file regulation-config feature khác giữ nguyên chưa commit). KẾ TIẾP: sang LOẠI 17 (XUAT_BD_SC/SC-BD), KHÔNG tự bắt đầu khi user chưa yêu cầu. Ledger: scratchpad/sdd-type4/progress.md. Nguyên tắc tối thượng cả đợt: "làm đúng ERP, không tự bổ sung gì cả".**

- ycxh-xuat-khuyen-mai-type15 (YCXH loại 15 — Xuất khuyến mại HĐ hãng, trọn chuỗi) → @dangquang.tom → .plans/gop-db/ycxh-xuat-khuyen-mai-type15/
  Port loại xuất 15 (XUAT_KM_HD_HANG) từ ERP sang HRM, trọn chuỗi YCXH→ĐNXK→PXK→PXH + hạch toán. Loại đầu trong 3 loại đợt này
  (15 → 4 → 17, làm từng loại). Anh em của loại 14: cùng firm_contract_id/tab, khác 4 điểm: nguồn dòng = combo KM giá 0
  (firm_contract_combo_group_option_products), kho KM promo_warehouse_id, hạch toán chỉ giá vốn, điều kiện canProductExportPromotion.
  KHÔNG migration (cột đã đủ). Tái dùng quyền YCXH. Nhánh `develop` cả 2 repo.
  Spec: docs/superpowers/specs/gop-db/2026-10-16-ycxh-xuat-khuyen-mai-type15-design.md · Plan: .plans/gop-db/ycxh-xuat-khuyen-mai-type15/plan.md
  **Trạng thái (16/10 — HOÀN TẤT TRỌN loại 15, chờ user cho phép commit): Phase 1–6 XONG. Chuỗi: tạo YCXH loại 15, endpoint kho KM, ĐNXK pass-through + ghi ngược exported_qty, in-flight guard, hạch toán Nợ632/Có1561; màn tạo + màn chi tiết readonly. e2e Phase 6 ĐỦ 4 bước: (1) tạo YCXH loại 15 từ UI thật qua Playwright POST 200 → PYCXH-39353 verify DB; (2) validate gửi duyệt 7/7 guard PASS (reflection+rollback HĐ10627); (3) chuỗi ĐNXK→PXK→PXH verify tinker; (4) smoke show() 14/20/21/15/7/3 đều 200, nhánh dispatch đúng. Review: 2 task-review APPROVED_WITH_NITS + final whole-branch OPUS CHANGES_REQUESTED (0 Critical, 1 Important I-1 ĐÃ FIX+VERIFY, 3 Minor ruling) → re-review sonnet APPROVED 0 finding → vòng review ĐÓNG SẠCH. Dọn rác test local XONG (xóa PYCXH-39324 + 39353). Code CHƯA commit (hrm-api 8 file + modal đã commit 071da6eec, hrm-client 3 file). KẾ TIẾP: chờ user cho phép commit → sang LOẠI 4 (XUAT_TRA_NCC). Ledger: scratchpad/sdd-type15/progress.md.**

- dieu-kien-thanh-toan (Điều kiện thanh toán cho Tiến độ thanh toán HĐ) → @dangquang.tom → .plans/gop-db/dieu-kien-thanh-toan/
  Nền tảng dữ liệu: danh mục `payment_conditions` cố định (8 giá trị, global) + 2 cột mới
  (`payment_condition_id`, `offset_days`) trên `hrm_contract_process_payments`, chọn/nhập ở TAB Điều khoản thanh toán
  màn HĐ Assign (tạo + sửa). KHÔNG bắt buộc đợt này; NGOÀI phạm vi: cảnh báo quá hạn, ngày thực tế + biên bản.
  Spec: docs/superpowers/specs/gop-db/2026-10-16-dieu-kien-thanh-toan-design.md
  **HOÀN THÀNH CODE + VERIFY (16/10): 7 task Native execution (skill executing-plans) đã xong. BE: migration payment_conditions (8 giá trị, seed idempotent) + 2 cột payment_condition_id/offset_days trên hrm_contract_process_payments; model PaymentCondition + quan hệ paymentCondition(); route GET assign/contracts/payment-conditions; validate nullable|exists / nullable|integer|min:0 ở Store+Update; ContractService ghi 2 field (create+update replace-all) + eager-load processPayments.paymentCondition; DetailContractResource trả payment_condition_id/offset_days/payment_condition_name. FE: ContractPaymentTermsTable 2 cột mới (V2BaseSelect điều kiện + V2BaseInput số ngày) + computed effectiveConditionOptions (tự resolve id→tên ở MỌI nơi nhúng); edit.vue nạp danh mục + merge + buildPayload.
  Verify (không PHPUnit/git): migrate + tinker (4 ca validate + ghi/đọc eager) + HTTP JWT route 200 + Playwright màn Sửa (render 9 header, select 8 option, buildPayload đúng) + Playwright màn Chi tiết (chèn tạm pp id=8 → render 'Bàn giao nghiệm thu' + offset 30 + 0 lỗi console → dọn sạch).
  Final review = subagent opus (fresh, KHÔNG self-review): 5 findings → fix #1 Important (màn Chi tiết thiếu :condition-options → component tự chứa qua effectiveConditionOptions, verify node 5 ca + stack thật PASS); #2/#3/#4/#5 minor deferred. DB sạch (contract15=0 dòng, status giữ nguyên). **CHƯA git commit/push (chờ user).**

- hop-dong (Phase 11 — bổ sung trường FirmContract màn HĐ HRM) → @dangquang.tom → .plans/hop-dong/plan.md (feature CÓ TRƯỚC gop_db → docs vẫn ở .plans/hop-dong/, code trên `develop` cả 2 repo)
  Spec: .plans/hop-dong/design-phase11-firm-fields.md. Bổ sung Bên B tổ chức/cá nhân (người đại diện + liên hệ + MST/CCCD),
  Bảng giá read-only, TK ngân hàng Bên B (dropdown + snapshot), địa chỉ giao hàng read-only, `need_install`. 4 cột mới
  `hrm_contracts`: customer_type, customer_deputy_id, customer_account_id, need_install. ĐỂ LẠI mục 3 (giao hàng/tiến độ
  TT Redmine #11252) + mục 4 (điều kiện thời gian — HRM đã có).
  **HOÀN THÀNH (15/10): 13 task Native execution, Playwright 2 loại khách PASS. Final review 2 opus (api+client) →
  fix 3 Important (api#1 IDOR scope exists theo customer_id; api#2 deputy null cho cá nhân; api#3+client#1 snapshot-first
  customer_type khớp FE), verify curl PASS; 3 minor deferred. php -l clean.**
  **ĐÃ commit + push `develop` cả 2 repo (15/10): hrm-api 81d3bdbf9 (8 file, migration 2026_10_14_000002),
  hrm-client b7026e198 (edit.vue). Rebase lên remote sạch, không conflict. Ledger hop-dong-phase11 đã xoá.**

- lich-su-trang-thai-tu-dong-luong-xuat-nhap → @dangquang.tom → .plans/gop-db/lich-su-trang-thai-tu-dong-luong-xuat-nhap/design.md
  Spec: docs/superpowers/specs/gop-db/2026-10-14-lich-su-trang-thai-tu-dong-luong-xuat-nhap-design.md
  Ghi lịch sử mọi lần status phiếu luồng xuất–nhập (8 phiếu) TỰ ĐỘNG chuyển do lập từ màn khác (kể cả chéo luồng)
  + nhóm C thủ công (YCNH, YCXBHM). Cơ chế Hướng 1, dòng log `change_status` + ghi chú nguồn vào `note`.
  3 cơ chế theo phiếu: Nhóm 1 catalog_histories có sẵn (chèn log tại điểm auto); YCNH hệ lịch sử riêng; YCXBHM phương án A
  (dựng catalog_histories + popup lịch sử màn danh sách).
  **HOÀN THÀNH (14/10): TOÀN BỘ 13 task thực thi subagent-driven trên `develop` cả 2 repo, mỗi task review clean 0 Critical/Important, commit LOCAL (CHƯA push).**
  Commit: hrm-api T1 `f49d4c575` · T2 `968de4587` · T3 `de101c9f4` · T4 `139179acf` · T5 `96a25148c` · T6 `6d4d50edf` · T7 `ec5bf402a` · T8 `df9aec340` · T9 `18ae20c06` · T10 `9619eee1f` · T11 `66943b821`; hrm-client T12 `bfb6c56599`.
  T13 tổng kiểm: 9 script test đều PASS (bọc transaction/rollback, 0 dòng sót DB); bộ lọc "Loại hành động" YCNH dựng động KHÔNG vỡ sau T7; hồi quy mốc "Tạo mới" OK. **Còn lại: final whole-branch review (opus) + finishing-a-development-branch; CHƯA push — chờ user.**

- ycxh-popup-hop-dong-chi-phi-dong-bo-ui → @dangquang.tom → .plans/gop-db/ycxh-popup-hop-dong-chi-phi-dong-bo-ui/design.md
  YCXH loại "Xuất khác" (99): đồng bộ popup "Chọn hợp đồng chi phí" (`ContractCostModal.vue`) theo khuôn popup HĐ hãng
  (`FirmContractSearchModal.vue`). User chốt 14/10: **CHƯA sửa logic lấy HĐ** (phạm vi theo công ty/quyền — để Phase 5,
  KHÔNG đụng `costContractScope()`), chỉ **đồng bộ khuôn tìm kiếm + cột**.
  Làm: FE dựng lại `ContractCostModal.vue` trên `V2BaseDataTable` — hàng lọc [Loại HĐ (giữ, chọn bảng nguồn) + Số HĐ +
  Khách hàng + Tìm kiếm + Làm mới], cột STT/Mã hợp đồng/Khách hàng/**Địa chỉ**, server-sort + phân trang nhúng, click cả dòng.
  BE `ProductExportRequestPickerService::costContracts()` thêm filter `code`/`customer` tách + `sort_by`/`sort_desc` whitelist
  + select `customer_address` (`opening_contracts` → `cu.address_text`); Controller validate + truyền thêm tham số.
  **TẤT CẢ TASK XONG + VERIFY PLAYWRIGHT ĐẠT (14/10): render đúng khuôn, filter code/customer + sort code asc/desc + chọn dòng
  + clear đều chạy end-to-end, cost-contracts 200 OK, không lỗi từ component mới.**
  **Bổ sung 14/10 (user phản ánh ô trigger bị disable xám + lệch): ô "Hợp đồng chi phí" đổi từ `V2BaseInput disabled`
  bọc `.cost-pick` sang DÙNG LẠI `SourcePicker` như ô HĐ hãng (nền trắng, bấm mở popup, canh thẳng các select).
  Thêm prop `dataTest` vào `SourcePicker.vue`. Verify: ô trắng/thẳng hàng, chọn/điền/clear OK.**
  **Bổ sung 14/10 lần 2 (user: "vẫn lệch dòng"): root cause = nhãn KHÔNG bắt buộc cao 14px còn nhãn có `*` cao 18px
  → control ô HĐ chi phí nhích lên 4px so với select cùng hàng. FIX: `.fld ::v-deep .v2-label { min-height: 18px }`
  trong `ProductExportRequestForm.vue` (KHÔNG đụng V2BaseLabel chung). Verify Playwright: 4 ô cùng hàng label_height=18 +
  box_top=152 đồng loạt, popup vẫn mở OK. Ảnh `cost-field-aligned.png`.**
  **CHƯA commit/push — chờ user. File chạm: 2 BE (Controller + PickerService) + 3 FE (ContractCostModal.vue, SourcePicker.vue, ProductExportRequestForm.vue).**

- ycxh-detail-mirror-create-edit → @dangquang.tom → .plans/gop-db/ycxh-detail-mirror-create-edit/design.md
  Màn CHI TIẾT Yêu cầu xuất hàng (nhánh readonly của `ProductExportRequestForm.vue`): đồng bộ "Thông tin chung" + box
  "Chi tiết hàng hoá" với màn Tạo/Sửa nhưng CHỈ ĐỌC (hướng B — tái hiện đúng từng biến thể theo loại). User chốt 14/10:
  bỏ cột-sống Tồn/Đang giữ/Còn lại + công cụ nhập; loại 20/21 bảng phẳng (không cây cha-con); loại 14 (Xuất bán HĐ hãng)
  dựng b-tabs theo nhóm hàng hóa (BE trả `product_groups`). BE enrich `show()` thêm per-type field + product_groups.
  **XONG IMPLEMENT + VERIFY (chưa commit).**
  ### Checkpoint — 2026-10-14
  Vừa hoàn thành: Task 1-10 đều [x]. BE `show()` (Controller): `$products` select thêm `firm_contract_tab_product_id`;
  per-type field (loại 3 ngày mượn/trả d/m/Y · loại 6 import_warehouse_name · loại 14 firm_contract_id/code,
  firm_tab_vat_percent, customer_unit/delivery_place qua `firmContractDisplaySnapshot`, `product_groups`); helper
  private `buildShowProductGroups()`. FE nhánh readonly `ProductExportRequestForm.vue` (691-1140): card "Thông tin chung"
  mirror create/edit (`.fld`, nhãn "Loại yêu cầu", ô HĐ nhãn động `detailContractLabel`, per-type gate check loại
  tường minh), card "Chi tiết hàng hoá" (loại 14 b-tabs + pay-box; 21 phẳng sale + pay-box; 20/7/manual phẳng non-sale
  + Tổng cộng; bỏ cột-sống + công cụ nhập).
  Verify Playwright 6 phiếu (14=39254, 21=35676, 20=35675, 7=35665, 3=35685, 6=35607) — bố cục khớp create/sửa,
  `rawEditableInTable=0`, không lỗi JS.
  Đang làm dở: không.
  Bước tiếp theo: chờ user yêu cầu commit/push (feature này + feature popup HĐ chi phí). File chạm FE 1
  (`ProductExportRequestForm.vue`) + BE 1 (`ProductExportRequestController.php`), dùng chung với feature popup HĐ chi phí.
  Blocked:
  ### Checkpoint — 2026-10-14 (chỉnh theo phản hồi user)
  Vừa hoàn thành Task 11-13 (chỉ FE `ProductExportRequestForm.vue` nhánh readonly): (11) "Cần lắp đặt" đổi sang
  `V2BaseRadio disabled` (mirror create/sửa); (12) bỏ 3 ô "Người duyệt"/"Thời gian nhận"/"Thời gian duyệt" (giữ "Phòng ban");
  (13) chi tiết loại 14 thêm tab "Hàng hóa (*)" chung ở đầu qua computed `detailFirmRenderTabs`.
  Verify Playwright 39254 (14) + 35676 (21): radio disabled đúng, 3 ô metadata đã bỏ, tabs ["Hàng hóa (*)","Nhóm 1"].
  **FIX tiếp (user: "có tab hàng hoá mà chẳng có dữ liệu, chỉ Nhóm 1 có"): đối chiếu màn Sửa thấy tab "Hàng hóa (*)"
  create/sửa = `firmCommonLines` gộp TOÀN BỘ dòng mọi nhóm, không phải chỉ dòng chưa gán nhóm. Sửa `detailFirmRenderTabs`
  cho tab chung `lines = detailProducts` (toàn bộ), guard `!detailProducts.length`. Verify 39254: tab "Hàng hóa (*)" 2 dòng
  (ENEO-700-V5024) + "Nhóm 1" 2 dòng — khớp hẳn màn Sửa.** CHƯA commit.

  ### Checkpoint — 2026-10-14 (fix 2 bug màn chi tiết — user kèm 2 screenshot)
  Vừa hoàn thành Task 14-16 (chỉ BE, màn tham khảo user chỉ = customer-care/services):
  (BUG 1) cột "Dung lượng" tệp đính kèm trống vì `attachmentSizes()` đọc `files.file_size` = null (URL lưu qua
  `attachment_urls[]`, FE không gửi size). FIX inject `BillPaymentAttachmentService` → `sizes($urls)` HEAD S3 live
  (`Http::pool`), lấy dung lượng thật, fix luôn phiếu cũ. (BUG 2) tên tệp trong lịch sử không bấm tải được vì
  `attachmentRows()` set `__name = tên trần` → SiValue không linkify. FIX theo khuôn `ServiceService::attachmentRowsForLog()`:
  `__name = URL đầy đủ` + `__brief => true`, bỏ field 'Tệp', dùng hằng `CatalogHistoryService::ROW_*`.
  File chạm: `ProductExportRequestController.php` (+ use BillPaymentAttachmentService) · `ProductExportRequestService.php`
  (+ use CatalogHistoryService). `php -l` cả 2 OK. Verify Playwright 39254: Dung lượng "238.4 KB"/"157.5 KB";
  log mới render 2 `<a class="si-file-link">`, click mở modal xem trước ảnh S3 (log test đã xóa, audit sạch).
  **LƯU Ý: BUG 2 chỉ áp cho log phát sinh SAU fix — log cũ là snapshot bất biến, muốn clickable phải backfill
  `catalog_histories.new_value` (ghi đè audit) → CHỜ user quyết.** CHƯA commit (gom chung các feature YCXH chưa commit).

- luong-nhap-xuat-field-display → @namdangit → .plans/gop-db/luong-nhap-xuat-field-display/design.md
  Chuẩn hóa hiển thị trường cho 8 màn luồng nhập/xuất (Tạo/Sửa/Chi tiết): (a) "Xuất thẳng" luôn là checkbox cả 3 chế độ;
  (b) chi tiết bỏ trường "Trạng thái" khỏi THÔNG TIN CHUNG (header đã có badge); (c) ẩn trường khi *vừa không liên quan
  với loại phiếu (theo ERP gốc) vừa rỗng*. Cách 2 = helper `utils/flow-field-visibility.js` + ma trận `fieldRelevance`/màn.
  Spec: `docs/superpowers/specs/gop-db/2026-10-12-luong-nhap-xuat-field-display-design.md`.
  **12/10: brainstorming xong, khung đã duyệt → ĐANG VIẾT spec đầy đủ (trace ERP 8 màn lập ma trận), chờ user review spec.**

- ycxh-port-erp-day-du → @namdangit → .plans/gop-db/ycxh-port-erp-day-du/design.md
  YCXH port đủ các loại từ ERP (6 phase). Spec Phase 1 (nháp chỉ cần Loại, đổi nguồn khi sửa nháp, hoàn thiện 20/21,
  bảng nhập tay Tồn/ĐVT/ảnh, loại 99 chi phí HĐ, loại 3 hạn mức mượn):
  `docs/superpowers/specs/gop-db/2026-10-12-ycxh-port-erp-day-du-design.md`. **12/10: spec + plan Phase 1 đã duyệt (17 task); cách thực thi Subagent-driven; Q-ERP = A (model ERP `App\Model\Hrm\HrmContract`). ĐÃ commit+push gop_db 12/10 (api 8dd95bfef, client 102bb5714, ERP 9fb4cb18ca; e2e 5c84516 local, không có remote).** **Checkpoint 13/10: Lượt G XONG (user "làm theo ERP, 20/21 tự quyết, xoá code thừa"): kho theo cty người lập + loại 6 chặn kho khác cty, tồn cty loại 7 (StockService::getCompanyLineStocks), loại 19 lưu mã loại HĐ kiểu ERP, ERP hiển thị HĐ HRM cho 20/21, xoá 2 modal thừa. BE 110 pass, e2e YCXH 28 pass, ERP chỉ php -l. ĐÃ commit+push 13/10 (api 82e179d7b, client ed8f003fd, ERP 32e217df48; e2e 33feff1 local).**

- borrow-sells-export-history → @namdangit → .plans/gop-db/borrow-sells-export-history/plan.md
  PXBHM (`finance/borrow-sells`): Xuất Excel danh sách + Lịch sử (popup + `SystemInfoSection`) + mở rộng bộ lọc +
  sửa cột danh sách/nhãn Loại phiếu + **Task C: đồng bộ màn Xem chi tiết với ERP**.
  **TẤT CẢ PHASE XONG + VERIFY PLAYWRIGHT + ĐÃ COMMIT & PUSH gop_db (10/10).**
  Task C (chi tiết `_id`): tách inner tab Hàng hoá/Nhóm, bảng Thông tin thanh toán hợp đồng (chỉ HĐ hãng),
  thêm Người/Phòng yêu cầu, `type_name` suy từ `contractable_type`. Verify 2 ca: FIRM 4312 (2 tab + payment),
  WR_SERVICE 4228 (ẩn tab Nhóm + ẩn payment). Commit: api `9177aa457`, client `12d2c1d44` (các phase trước:
  api `c8cb68ff0`/`56b0d833c`/`1936a0b25`). `borrow_sells` chỉ có luồng tạo → lịch sử 1 dòng "Tạo mới".
  Lưu ý: chi tiết chỉ mở qua điều hướng SPA (gõ thẳng URL rơi vào trang lỗi Nuxt do SSR không có token — đặc tính dev).
  Bước tiếp: không — feature hoàn tất, đã push.

- division-market-employee — Phiếu phân chia thị trường theo nhân viên: phân theo khu vực KD, mỗi phiếu 1 nhân viên (Redmine #11695, nhánh task_11695 tách từ task_11694) → @junfoke → .plans/gop-db/division-market-employee/plan.md
- division-market-department — Phiếu phân chia thị trường theo phòng ban: port ERP + phân theo khu vực KD (Redmine #11694, phụ thuộc #11623) → @junfoke → .plans/gop-db/division-market-department/plan.md
- business-areas — Danh mục khu vực kinh doanh MỚI (Redmine #11623: Tỉnh/TP → Khu vực KD → Phường/Xã, 1 phường/xã ≤ 1 khu vực) → @junfoke → .plans/gop-db/business-areas/plan.md
  13/11: gắn quyền `master_data.khu_vuc_kinh_doanh.view/.manage` (gop_db api `de66565a7`, client `2157a4e6d` — phải cấp quyền ở /admin/roles) + sửa import so tên Unicode (api `e65188bb0`) + bổ sung 9 xã thiếu trên prod.
- popup-chon-so-dong — popup CHỌN bản ghi: số dòng/trang 10/20/50/100 (34 popup, hằng `utils/pickerPagination.js`) → @junfoke → .plans/gop-db/popup-chon-so-dong/plan.md
- report-meeting-drawer → @namdangit → .plans/gop-db/report-meeting-drawer/plan.md
  Báo cáo Thị trường – Dự án: nới Meeting::canView cho báo cáo meeting theo thị trường + kết quả CSKH tiềm năng; panel meeting
  dùng chung ReportMeetingDetailDrawer (header gradient) cho 6 báo cáo. **ĐÃ MERGE + PUSH gop_db 06/10 (api b64c15d07, client fa6df767d).** Nhánh
  `gop_db-report-meeting-drawer` (worktree `websites/wt-report-meeting-drawer`, 8022/3022): api 007396696, client 1b030dbb1.
  PHPUnit 6/6 + 135/135 liên quan; e2e report-meeting-drawer 4/4.

- update-style-bao-cao-cu (feature lớn, mỗi báo cáo 1 folder con) → @namdangit → .plans/gop-db/update-style-bao-cao-cu/design.md
  Khuôn: skill mới `HRM/.claude/skills/report-styles` (04/10, mẫu = báo cáo tổng hợp CSKH tiềm năng; chưa commit repo hrm-claude-config).
  Báo cáo 1 — meeting-by-projects: **CODE XONG 05/10 (SDD 10 task, review từng task), CHƯA push/merge.** Nhánh
  `gop_db-update-style-meeting-by-projects` (worktree `websites/wt-update-style-mbp`): api 85a1c59d7..c66df46e7 (11 commit),
  client a6ad678d0..7e02f5b74 (3 commit). PHPUnit `tests/Feature/MeetingByProjects` 28/28. Không migration/seeder/quyền mới.
  Nới `Meeting::canView` cho 1060/1061. E2E spec `e2e/tests/assign/meeting-by-projects{.api,}.spec.ts` ĐÃ VIẾT, CHƯA CHẠY.
  Review tổng xong + sửa (api e5a334044, PHPUnit 23/23). Sổ quyết định: `meeting-by-projects/sdd-ledger.md`.
  05/10: đã nới canView khớp phạm vi báo cáo · e2e API 8/8 + UI 7/7 passed · ĐÃ PUSH nhánh 2 repo (api c66df46e7, client 7e02f5b74).
  ĐÃ MERGE gop_db 05/10 (api 8de764f79, client 2f04d1dfb).
  Server worktree: api 8018 · client 3018.
  Báo cáo 2 — meeting-by-employees: **ĐÃ MERGE gop_db 05/10 (api 9696baa26, client 6c0b509de).** Nhánh
  `gop_db-update-style-meeting-by-employees` (worktree `websites/wt-update-style-mbe`): api 8de764f79..5b7934f3e, client 2f04d1dfb..b442bc862.
  PHPUnit `tests/Feature/MeetingByEmployees` 40/40 + liên quan 97/97. Không migration/seeder/quyền mới (giữ 1057/1058/1059). Nới canView theo
  phạm vi báo cáo. E2E `e2e/tests/assign/meeting-by-employees{.api,}.spec.ts` ĐÃ VIẾT, CHƯA CHẠY. Sổ: `meeting-by-employees/sdd-ledger.md`.
  Bổ sung 05/10: lọc Trạng thái + popup theo loại + popup NV tham gia — ĐÃ MERGE gop_db (api 60aa9bfa0, client 81b715269).
  Server worktree: api 8019 · client 3019.
  Báo cáo 3 — employee-work-performance: **ĐÃ MERGE + PUSH gop_db 06/10 (api 45b8a2b2f, client 88c9f3f01).** Nhánh `gop_db-update-style-ewp` (worktree
  `websites/wt-update-style-ewp`, api 8023 · client 3023): api 214bcfd1b..c3add6709, client 855d49b86..6f4912ae7. BE phân trang
  theo phòng ban + filter-options + drill/export + item (panel Thông tin phiếu). Bỏ "Chỉ tính việc chủ trì" + cột Vai trò.
  Commit client de8779fb9 bỏ vạch ::before tiêu đề TOÀN theme Sale (user chốt). PHPUnit 10/10, e2e 7/7. SRS + gen_srs.py ở folder.
  ### Checkpoint — 2026-10-06 (wrap up chiều, báo cáo 3 + việc phát sinh)
  Vừa hoàn thành (thẳng trên gop_db): panel meeting dùng chung + Xem biên bản trong popup (api 7fe53a02d, client 94c8a39c3);
  chỉ NV đang làm việc + nhóm "Không thuộc bộ phận" cho 4 báo cáo Giao việc (api 0abaa3194, client c8c06e90a) — ĐÃ PUSH.
  Đổi chữ Task → Nhiệm vụ, Issue → Vấn đề (báo cáo + my-todo) — CHƯA COMMIT. Chi tiết: `employee-work-performance/plan.md`.
  Đang làm dở: không.
  Bước tiếp theo: user kiểm đổi chữ → commit + push. Còn treo: phiếu công tác bước thanh toán tính sai nhóm trạng thái; báo
  cáo đánh giá năng lực (Đào tạo) chưa có nhóm "Không thuộc bộ phận"; FE chưa kiểm bằng trình duyệt.
  Blocked:
  ### Checkpoint — 2026-10-06 (wrap up, báo cáo 3)
  Vừa hoàn thành: báo cáo 3 employee-work-performance + 5 vòng góp ý + SRS (chi tiết: `employee-work-performance/plan.md`).
  Đang làm dở: không.
  Bước tiếp theo: hỏi user sửa lỗi khuôn report-styles (ô chọn cấp height 18px)
  ở skill + báo cáo khác.
  Blocked:
  ### Checkpoint — 2026-10-05 (wrap up, báo cáo 2)
  Vừa hoàn thành: báo cáo 2 meeting-by-employees + bổ sung (lọc trạng thái, popup loại, popup NV tham gia) — ĐÃ MERGE + PUSH gop_db.
  Đang làm dở: không.
  Bước tiếp theo: chạy e2e meeting-by-employees khi user yêu cầu; kiểm staging (logo, tài khoản 1058, cột Chốt lịch); chọn báo cáo cũ thứ 3.
  Ngoài luồng (chưa vá): q báo cáo 1 không escape %/_; Excel người tham gia dùng chung bị cột SĐT đè cột Đơn vị.
  Blocked: 
  ### Checkpoint — 2026-10-05 (wrap up)
  Vừa hoàn thành: báo cáo meeting-by-projects code xong + review tổng (xem checkpoint cuối `meeting-by-projects/plan.md`).
  Đang làm dở: không. Bước tiếp theo: chờ lệnh merge gop_db. Blocked: chờ user.

  07/10 (wrap up): đợt góp ý 3 báo cáo thị trường — **ĐÃ COMMIT + PUSH gop_db** (api `e20e02e04`, client `c62d1a79b`).
  · employee-work-performance: popup Meeting trạng thái gốc · panel meeting dùng chung (+ Người chủ trì, File, Xem chi tiết)
    · Nhiệm vụ/Vấn đề mở popup có sẵn, phiếu mở màn tab mới · bản in khuôn mới (đối tượng + bỏ "Tất cả") · ô lọc đơn vị
    · e2e 11/11 xanh.
  · customer-market-development (folder con mới): popup khuôn mới + đọc DB gộp (gỡ @TODO-GOPDB, seeder vá tỉnh ĐÃ chạy local)
    + phân trang BE (Phase 7 viết lại). Deploy: chạy BackfillMeetingProvinceSeeder 1 lần. E2E đã sửa, CHƯA chạy.
  · potential-customer-tracking (Phase 6 ở `.plans/gop-db/bao-cao-tong-hop-cskh-tiem-nang/plan.md`): Bộ phận + Ngân sách
    dự kiến + bỏ dự án cha; sửa lỗi nhóm "Không thuộc bộ phận" không đứng cuối. E2E đã sửa, CHƯA chạy.
  · Rà 4 báo cáo có nhóm "Không thuộc bộ phận" (agent): không lỗi. Còn chờ user: thêm test drill 2 báo cáo (TKT, CSKH tiềm
    năng)? · "phòng có chia bộ phận" xét theo dữ liệu nhánh hay theo danh mục?
  07/10 (chiều): đợt 3–10 báo cáo thị trường — **ĐÃ COMMIT + PUSH gop_db** (api `6f7348d30`, client `f785add06`; skill
  hrm-claude-config `d4d5f16`). Bộ phận theo danh mục (5 báo cáo) · ô chọn cấp không ép height + tiêu đề cột 1 dòng · phát
  triển thị trường: chia huỷ, Nhu cầu đếm theo số nhu cầu (chỉ Hoàn thành), popup nhu cầu, tiền đầy đủ (VND) · popup in chọn
  cột dùng chung `V2BaseReportPrintModal` + quy tắc skill report-styles mục 4b. Đã chốt 2 câu treo ở trên (thêm test drill:
  có; bộ phận: theo danh mục). E2E đã sửa, CHƯA chạy. Chi tiết: `update-style-bao-cao-cu/customer-market-development/plan.md`.
  ### Checkpoint — 2026-10-07 (wrap up, chiều)
  Vừa hoàn thành: đợt 3–10 báo cáo thị trường + quy tắc in chung — ĐÃ PUSH (api 6f7348d30, client f785add06, skill d4d5f16).
  Đang làm dở: —
  Bước tiếp theo: chạy e2e khi user yêu cầu; 5 báo cáo cũ chuyển sang V2BaseReportPrintModal khi sửa tới.
  Blocked: hrm-claude-config còn 7 mục tài liệu khác chưa commit — chờ user.
  ### Checkpoint — 2026-10-08 (wrap up)
  Vừa hoàn thành: Kết quả CSKH tiềm năng đợt 3 (làm thẳng trên gop_db thư mục chính) — ô lọc Bộ phận (BE lọc theo hồ sơ người
  chủ trì + "Bộ phận: X" ở dòng mô tả lọc) · tiền đầy đủ en-US + "(VND)" · % dạng 5.0% · nút Ẩn/Hiện chi tiết → ô chọn cấp
  (bung theo tên cấp, mặc định "Chỉ cấp 1"). MCP đo đủ; PHPUnit PartFilter 2/2 + NoPart 5/5. Chi tiết: potential-customer-care/plan.md đợt 3.
  Đang làm dở: — (CHƯA COMMIT: api service + tests/Unit/PotentialCustomerCarePartFilterTest.php; client 6 file folder potential-customer-care)
  Bước tiếp theo: user kiểm trên app → commit + push gop_db khi user yêu cầu; e2e potential-customer-care.spec (ca 2/24/27/28/30
  đã sửa/thêm) chạy khi user yêu cầu, --workers=1, không chạy lúc session chuyển đổi hàng hoá đang ghi DB. Còn treo: mặc định
  ô chọn cấp "Chỉ cấp 1" vs "áp chót" theo skill — chờ user chốt.
  Blocked: —
- quan-ly-hang-hoa / **Phase 2d cây catalog** (Chương · Mục · Tiểu mục) → @namdangit → .plans/gop-db/quan-ly-hang-hoa/chuyen-cay-catalog/plan.md
  Trạng thái: **CODE XONG (04/10/2026) — ĐÃ PUSH nhánh `origin/feat/p2d-cay-catalog` (04/10, cả 2 repo), ⛔ KHÔNG merge vào gop_db (nhánh production — user chốt 04/10).** Nhánh `feat/p2d-cay-catalog` (từ gop_db 27f222a83 / 6e31e81ae)
  ở thư mục chính cả 2 repo; api 7 commit, client 3 commit (gồm 1 lượt sửa sau review cuối: N+1 is_can_lock, trùng tên khi thiếu lĩnh vực, khoá ô Trạng thái, báo lỗi ô lọc). PHPUnit `BusinessCatalogTreeTest` 12/12 +
  `ProductClassificationCatalogTest` 11/11; Playwright MCP đo đủ (bảng ở plan.md "Nhật ký kiểm"); e2e spec
  `e2e/tests/master-data/business-catalog-tree.api.spec.ts` **6/6 passed** (04/10, --project=api --no-deps --workers=1, 41s, dọn sạch).
  🔑 Migration `chapters`: + `internal_business_scope_id` (FK), `scope_id` thành nullable — ĐÃ chạy vào DB local `hrm_erp`.
  🔑 Quyền **1670–1675** (KHÔNG phải 1657–1662: 1660/1661 đã bị nhánh `gop_db-bao-cao-nhu-cau-dich-vu` seed vào DB dùng chung).
  6 quyền chỉ INSERT thẳng + gán role 18 — **KHÔNG chạy cả PermissionsTableSeeder** (nó xoá 1660/1661 của nhánh kia).
  ⚠️ 2 nhánh này phải kiểm `uniq -d` id quyền khi merge vào gop_db.
  ### Checkpoint — 2026-10-04 (wrap up lần 2)
  Vừa hoàn thành: 2-A (`15610ea2a`) + 2-B (api `40d3e9028`, client `e9d46129b`) đã vào nhánh chung `feat/chuyen-doi-hang-hoa`; 2-C chốt xong, 2-C3 Catalog code xong (chưa commit).
  Đang làm dở: commit 2-C3 chờ user.
  Bước tiếp theo: commit + merge 2-C3 vào nhánh chung → đợt 2-C1 Tạo + sửa.
  Blocked: 
  ### Checkpoint cũ — 2026-10-04 (wrap up)
  Vừa hoàn thành: Phase 2d xong + sửa 4 lỗi review cuối; e2e 6/6 passed.
  Đang làm dở: không.
  Bước tiếp theo: (1) ✅ đã push nhánh + đã merge vào NHÁNH CHUNG `feat/chuyen-doi-hang-hoa` (04/10) — ⛔ KHÔNG merge vào gop_db; (2) màn hàng hoá — đợt 2-A XONG 04/10 (`quan-ly-hang-hoa/2a-nen-csdl/plan.md`, api `15610ea2a` đã vào nhánh chung `feat/chuyen-doi-hang-hoa` + push; 3 migration đã chạy vào hrm_erp) → đợt 2-B XONG 04/10 (`quan-ly-hang-hoa/2b-doc/plan.md`; api `40d3e9028` · client `e9d46129b` đã vào nhánh chung + push; PHPUnit 8/8, e2e 4/4 + 6/6; quyền 1652/1653 đã INSERT vào hrm_erp) → đợt 2-C: chốt G1–G11 + B1–B5 (`quan-ly-hang-hoa/2c-ghi/chot.md`), plan 4 đợt con (`2c-ghi/plan.md`); **2-C3 Catalog CODE XONG 04/10** trên `feat/p2c3-catalog` (api+client), CHƯA commit, PHPUnit 6/6, e2e popup chưa chạy; quyền 1655 đã INSERT hrm_erp → tiếp: user duyệt commit/merge nhánh chung, rồi 2-C1, trước đây: chọn đợt đầu trong 5 đợt
  (`quan-ly-hang-hoa/SO-CHOT-VA-TON.md` mục 2c, đề xuất 2-A Nền CSDL) → khảo sát + plan → xin phép code.
  Blocked: 

- bao-cao-nhu-cau-dich-vu → @namdangit → .plans/gop-db/bao-cao-nhu-cau-dich-vu/plan.md
  Trạng thái: **ĐÃ MERGE + PUSH gop_db (04/10/2026): hrm-api b211161a1 · hrm-client 01a5d1b92 (lượt 2) — CHỜ DEPLOY.**
  PHPUnit `--filter ServiceDemand` 39/39 · E2E API 19/19 · UI 16 xanh + 1 skip (ca 15: DB local thiếu phiếu CCTT lập được báo giá).
  Tiêu đề bảng sticky trong vùng cuộn riêng (FE 9d09740d1); prepick-tracking không có sticky (không sửa).
  **Checklist deploy:** (1) `php artisan migrate` (2 migration Assign 2026_10_05_*) · (2) INSERT tay quyền 1660/1661 (KHÔNG chạy seeder — truncate) + cache:clear · (3) `assign:backfill-service-demands --dry-run` trên prod, kiểm số ≠ 0, rồi chạy thật · (4) cron `assign:close-expired-service-demands` 01:25 đã khai trong Kernel.
  Lượt 2 (04/10): nới Meeting::canView cho quyền 1660/1661 trên meeting có nhu cầu · cột Hợp đồng chỉ đếm HĐ có hiệu lực · prefix NCDV được duyệt. PHPUnit 45/45 · e2e API 21/21 · UI 16+1 skip. Worktree đã xoá.
  ### Checkpoint — 2026-10-04 (wrap up)
  Vừa hoàn thành: feature xong + merge/push gop_db (lượt 2). Đang làm dở: không.
  Bước tiếp theo: deploy theo checklist trên. Blocked: —
  Tài liệu: `.plans/gop-db/bao-cao-nhu-cau-dich-vu/` (design.md 27 quyết định · plan.md · mockup.html) + spec `docs/superpowers/specs/gop-db/2026-10-04-bao-cao-nhu-cau-dich-vu-design.md`.
- quan-ly-phong-hop → @namdangit → .plans/gop-db/quan-ly-phong-hop/plan.md
  📊 **30/09/2026:** file báo giá `quan-ly-phong-hop/bao-gia-quan-ly-phong-hop.xlsx` (3 cấp, 89.75 công,
  kèm 3 chức năng mới chưa spec: dọn phòng · đánh giá phòng · đổi phòng). Đã sửa marker xung đột lọt vào
  merge `8ad4b904d` ở `MeetingRoomModal.vue` → fix ở client `976e1eb32` (đã push). Chi tiết: checkpoint cuối plan.md.
  🆕 **Wrap up 28/10/2026:** nhánh riêng `gop_db-quan-ly-phong-hop` ĐÃ PUSH origin (api `34baec322` 119 commit · client
  `261acae54` 60 commit so với gop_db, KHÔNG merge gop_db). TPE_APP: nhánh feature đã merge vào develop + push (`origin/develop` `f435a78`, 28/10).
  Data test app cho namdangit trên DB local (3 phòng, 8 phiếu, 11 meeting `TA.MET.26.*`, id ở `.sdd/data-test-app-ids.json`)
  — giờ chỉ đúng ngày 28/10. App release trên iPhone trỏ 192.168.38.102:8051. Server 8050/3050/8051 ĐÃ TẮT 28/10; muốn dùng app phải bật lại
  `php -S 0.0.0.0:8051 -t public server.php` trong worktree hrm-api.
  Đợt 27/10: thiết kế mobile `meeting-mobile.pen` cho thứ tự phiếu (Mã·Tên phòng → Ngày giờ → Lý do đặt → Người đặt), list
  meeting tên trước mã, popup QR/check-out dễ đọc; code app đã làm theo và đã kiểm máy ảo. E2E phòng họp đủ 237/237 xanh, sau khi
  sửa spec kiosk (U1 chữ "Còn" + giờ fixture vắt qua nửa đêm). Tiếp: thiết kế Dọn phòng (chờ chốt AI DỌN) · Phase 6 báo cáo ·
  7 migration develop chưa chạy ở DB local (hỏi) · lỗi quét QR lần 2 trên máy ảo · `build_config.dart` chưa commit (cố ý).
  Trạng thái (wrap up 26/10/2026): **Phase 8 + đợt 25–26/10 ĐÃ PUSH gop_db 26/10** (merge api `12dfba4f6`, client `7ee73ddff`) —
  api `dab856446` · client `55801d64c` (fix hub sập) + `e9238bbfc`. Phase 5 đã làm: check-in/check-out (popup phiếu +
  form Meeting), tự huỷ khi không check-in (cờ mặc định TẮT), tự hoàn thành khi hết giờ, QR in dán + QR xoay vòng
  + link máy tính bảng (đợt A, B) + **đợt C trang kiosk `/meeting/kiosk/<mã>` (26/10, commit api `85c566ad2` client `04d57273b`, chưa push; e2e 146+89 xanh)**.
  + **đợt D màn quét QR trong TPE_APP (26/10, nhánh `feature/meeting-room-qr-scan` commit `262dea3` chưa push; đã kiểm máy ảo + iPhone thật 26/10 đạt)**. Còn: đặt lặp định kỳ;
  Phase 6 (báo cáo) chưa mở. E2E toàn bộ 15 spec phòng họp xanh (26/10).
  ⚠️ Deploy: 2 migration mới `2026_10_26_000001`, `2026_10_26_000002` + cron `schedule:run` (2 lệnh mới mỗi phút);
  tắt key `meeting::Danh mục::Dịch vụ phòng họp` ở Cài đặt phân hệ trên prod — đủ ở checkpoint cuối plan.md.
  Phase 1→4 + đợt Task 65-86 code done (20/09/2026, đã push); Phase 7e xong 22/09 ở client `7bc8bcb1f`.

  **Phase 8 — Yêu cầu dịch vụ trên phiếu đặt phòng (trà, nước, hoa quả…)** — user chốt 11 quyết định
  ngày 23/09/2026, spec: `docs/superpowers/specs/gop-db/2026-09-23-yeu-cau-dich-vu-phong-hop-design.md`,
  tóm tắt ở cuối `design.md`. Gồm: danh mục mới `meeting_room_services` + màn `/meeting/room-services`;
  bảng con `meeting_room_booking_services` (món + số lượng + ghi chú, snapshot tên/đơn vị); 4 cột
  trạng thái dịch vụ trên phiếu (NULL = không kèm dịch vụ); 3 mốc thông báo `[DPH]`; cột + ô lọc ở
  `/meeting/bookings`. ⚠️ **Kéo theo đổi `meeting_rooms.manager_employee_id` (1 người) → bảng nối
  `meeting_room_managers` (nhiều người) + bắt buộc khai ≥ 1**, đụng 10 chỗ BE (lọc phạm vi xem phiếu,
  gate duyệt, người nhận thông báo, sort, import/export, lịch sử danh mục) và 4 chỗ FE. Không thêm
  quyền mới.

  **Đã làm xong trong ngày 23/09/2026** (toàn bộ ở working tree, CHƯA commit):
  khối A — phòng họp nhiều người phụ trách (bảng nối `meeting_room_managers`, backfill, drop cột cũ,
  sửa 12 chỗ BE/FE đọc cột cũ) · khối B — danh mục Dịch vụ phòng họp: **chỉ mới xong BE** (bảng + 10 route + `/options`), **màn FE
  `/meeting/room-services` CHƯA làm** ·
  khối C — yêu cầu dịch vụ trên phiếu (2 bảng, 2 endpoint xử lý có `lockForUpdate`, 4 mốc thông báo
  `[DPH]`, cột + ô lọc) · nhóm D — vá `V2BaseModal` thiếu `subtitleFullText`, gom nhóm nút footer
  popup về 8px, chuẩn hoá message validate, **bổ sung 53 mục tiếng Việt vào lang file dùng chung**.
  Kiểm: toàn bộ suite PHPUnit **231 tests/681 assertions** giữ đúng mức đỏ có sẵn (5E+2F);
  đo thật trên trình duyệt cả luồng tạo phiếu → xác nhận dịch vụ → ca 409 khi 2 người cùng bấm.
  ✅ ~~Còn nợ: màn FE danh mục Dịch vụ phòng họp (T128–T130)~~ — xong 25/10 (xem khối dưới).
  ✅ ~~Còn nợ: bộ e2e `meeting-room-service.{api.spec,spec}.ts`~~ — viết + chạy 25/10.
  ✅ ~~Còn nợ: spec e2e cũ của `meeting/bookings` (T149)~~ — 25/10 port TOÀN BỘ 11 spec meeting sang
  `e2e/utils/meetingEnv.ts`, tất cả xanh (API 117 ca, UI 74 ca) — xem checkpoint cuối plan.md.

  **Đợt 25/10/2026 (T128–T130, T143, T146, T153–T157 — checkpoint cuối `plan.md`)** — đã commit 26/10:
  màn `/meeting/room-services` (copy khuôn `room-purposes` + cột Đơn vị tính) + mục menu nhóm Danh mục ·
  **sửa hub sập** khi mục rail bị tắt ở Cài đặt phân hệ (`SaleHubSidebar.vue`, tài sản dùng chung — prod
  đang dính với "meeting::Cấu hình") · 🔒 cho món đã khoá trên popup phiếu (`is_locked` ở
  `DetailMeetingRoomBookingResource`). E2E (tài khoản namdangit): `meeting-room-service.api` 12 passed,
  `meeting-room-service` 8 passed, `hub-nav-disabled-by-setting` 4 passed, `master-data-hub-menu` 5 passed
  (đã cập nhật màn "Hàng hoá đang khoá"). ⚠️ Deploy: **tắt mục `meeting::Danh mục::Dịch vụ phòng họp` ở
  Cài đặt phân hệ trên prod** (mục mới không tự ẩn) — đủ 7 lưu ý ở mục "LƯU Ý KHI DEPLOY PHASE 8" của plan.md.
  ⚠️ **Đụng tài sản dùng chung**: `hrm-api/resources/lang/vi/validation.php` (+53 câu) và
  `hrm-client/locales/vi.json` (5 → 31 key) — ảnh hưởng toàn hệ thống, cần nêu khi review/PR.

  **Đợt 20/09/2026 (Task 65-86, xem checkpoint cuối `plan.md`)** — 22 task theo yêu cầu user:
  màn **Cấu hình phân hệ** `/meeting/settings` theo khuôn hub "Phê duyệt" (cấu hình giờ mở cửa,
  2 mốc nhắc nhận/trả phòng, cờ cho đặt ngoài giờ, lịch sử theo từng hub) + lệnh nền
  `meeting:send-booking-reminders`; **chọn phòng biết trống/bận**: API
  `GET meeting/rooms/availability` (trống · chờ duyệt · bận + gợi ý khung giờ trống gần nhất),
  chống tranh phòng khi 2 người đặt cùng lúc; **quy hết việc đặt phòng về form Đặt phòng** —
  form meeting và màn danh sách meeting chỉ còn nút "Đăng ký phòng" mở popup đó, gate bằng cờ
  `can_book_room` (chỉ người tạo hoặc người chủ trì); "Danh sách phòng họp" chuyển về nhóm
  **Danh mục**; form phòng họp **thêm nhanh tiện nghi** bằng popup lồng.
  ✅ **ĐÃ COMMIT + PUSH** (20/09/2026): `hrm-api` `296aeab93` + `0833f1a41`, `hrm-client` `1791c98ac`
  + `bee1c02d3` — cả 2 repo sạch, ngang `origin/gop_db`; Task 65-86 nằm trong 2 commit 20:15.
  ⚠️ **Bộ e2e đợt này CHƯA CHẠY** (user chốt chỉ chạy khi yêu cầu) và thư mục `HRM/e2e` **không nằm
  trong repo git nào** → spec sửa/bổ sung chỉ có trên máy, chưa theo commit nào.

  **Đợt review 1 (Phase 3.5, task 25-36 trong plan.md)** — 4 quyết định user chốt + 6 lỗi phát sinh:
  1. Bộ 4 quyền danh mục gộp còn **1 quyền "Khai báo phòng họp"** (id 1574; xoá 1575-1577).
  2. **Công ty nào tạo thì phòng thuộc công ty đó** — bỏ select Công ty ở form; sửa/khoá/mở khoá/xoá
     chỉ với phòng công ty mình (chặn ở BE, 403); danh sách vẫn xem mọi công ty + lọc theo công ty.
     DROP `department_id`/`part_id` khỏi `meeting_rooms` (để lại thì `BaseModel` tự điền theo NGƯỜI TẠO).
  3. **Lịch sử thay đổi cho 2 màn danh mục** — bảng chung `catalog_histories`, mục Lịch sử ở menu ⋮,
     khối Lịch sử thu gọn cuối popup Xem.
  4. Chuẩn hoá theo skill: chữ nút Khoá/Mở khoá, popup Xem (footer 1 nút + dòng mô tả bản ghi),
     khoảng cách ô `mb-2`, và **màn danh sách phòng họp theo `list-page`** (STT sticky, bộ cột mặc
     định 7 cột, popup Cấu hình cột, sort có whitelist BE, Người tạo chỉ hiện TÊN, bỏ giây ở cột ngày).

  Lỗi phát sinh đã sửa: component dùng chung `V2BaseRowActions` đóng menu ⋮ ngay khi vừa mở (scroll
  listener) — user duyệt sửa; e2e cấp quyền bằng SQL phải xoá cache spatie (24h) mới có tác dụng;
  2 ca e2e chờ sai mốc / đỏ theo đồng hồ.
  Quản lý phòng họp (phân hệ Meeting). Phase 1 = nền tảng + 2 màn danh mục: module BE mới `Modules/Meeting`,
  9 migration (6 bảng + `meetings.meeting_room_id` + 5 cột cấu hình `general_regulations` + FK/unique),
  2 bộ API (phòng họp, tiện nghi), 2 màn FE `/meeting/rooms` + `/meeting/room-amenities`, đăng ký menu,
  5 quyền mới (id 1574-1578).
  ✅ **ĐÃ MERGE VỀ `gop_db`** (19/09/2026): API `da27321d1`, Client `616df00b9` — worktree
  `hrm-worktrees/phong-hop-{api,client}` đã xoá, code nay nằm ở checkout chính. Chưa push.
  ⚠️ Khi merge phát hiện **trùng id quyền** (git không báo xung đột vì khác dòng): `gop_db` đã cấp
  1574-1585 cho "Danh mục hàng hóa" → quyền phòng họp đánh số lại **1586-1589**. Bài học: lấy id
  quyền NỐI TIẾP id lớn nhất ĐANG CÓ ngay trước khi commit, đừng lấy theo lần đọc trước đó.
  Test: `e2e/tests/meeting` — 14 ca API + 14 ca UI, xanh, đã chạy lại nhiều lần, không flaky.
  Đọc `.plans/gop-db/quan-ly-phong-hop/plan.md` mục "LƯU Ý KHI DEPLOY" trước khi đưa lên môi trường khác
  (kiểm mã trùng trước migration unique; migration có bước xoá dòng pivot mồ côi; cân nhắc trước khi chạy
  `PermissionsTableSeeder`). Nhật ký thực thi + mọi quyết định: `.plans/gop-db/quan-ly-phong-hop/.sdd/progress.md`.
  **Phase 2 (đặt phòng + duyệt) ĐÃ XONG**: bảng phiếu + luật chống trùng có khóa (mutex phòng, có test 2
  kết nối DB chứng minh), duyệt/từ chối/hủy + tự từ chối phiếu trùng, 5 loại thông báo `[DPH]`, màn
  `/meeting/bookings` + modal đặt phòng, 2 quyền mới (1579-1580).
  Test chốt 19/09/2026: chạy 1 lượt CẢ thư mục `e2e/tests/meeting` → **124 passed / 0 failed /
  0 "did not run"** (trước đợt này chạy cả thư mục chỉ ra 44 passed + 29 "did not run"),
  PHPUnit **39 tests / 80 assertions**, rác `E2E%` sau khi chạy = 0.
  ⚠️ Chạy e2e phải truyền `API_BASE=http://127.0.0.1:8001 BASE_URL=http://127.0.0.1:3001`
  (file `e2e/.env` trỏ cổng của checkout chính) + `--no-deps --workers=1`.
  Phase 4-6 (nối Meeting, check-in + job nền, báo cáo) chưa làm.
  Còn nợ: màn **Tiện nghi phòng họp** chưa rà theo `list-page` (thiếu STT, Người tạo/Ngày tạo,
  popup Cấu hình cột, sort) — chờ user quyết.

- quan-ly-hang-hoa (FOLDER LỚN) → @namdangit → .plans/gop-db/quan-ly-hang-hoa/design.md
  📊 **Bảng danh mục hàng hoá cho nghiệm thu (25/09/2026):**
  `quan-ly-hang-hoa/danh-sach-danh-muc-hang-hoa.xlsx` — 3 sheet: *Danh mục hàng hoá* (**31 dòng / 5
  nhóm**: 6 làm mới · 11 chuyển ERP · 6 danh mục Xe · 3 xe chưa mở · 5 sẽ bỏ, kèm bảng dữ liệu + số
  dòng thật, 11 danh mục Phase 1 đang quản **51.636 bản ghi**), *Lộ trình phần hàng hoá* (13 phase
  0→8 kèm trạng thái), *Ghi chú & bằng chứng* (quyền, e2e, đối chiếu dữ liệu, việc còn treo).
  📌 **Đầu mối quay lại: `.plans/gop-db/quan-ly-hang-hoa/SO-CHOT-VA-TON.md`** — gom quyết định
  đã chốt · việc đang chặn · việc để sau · bẫy đã trả giá.
  Trạng thái: **MỞ FOLDER 20/09/2026** — mới có design.md tổng quan, chưa mở phase code nào.
  Chuyển quản lý hàng hoá ERP → HRM + quy hoạch lại catalog phân loại. Phạm vi user chốt 20/09:
  **CHUYỂN 14 danh mục** (hàng hóa · hàng tạm · cập nhật nhanh · model · code đặt hàng · ĐVT ·
  thuộc tính · đơn vị thuộc tính · thương hiệu · hãng sản xuất · xuất xứ · file đính kèm · mã màu ·
  thuế suất) · **BỎ 5 danh mục** (4 màn nhóm "Quản lý catalog": lĩnh vực/chương/nhóm công việc/
  cụm công việc + Danh mục nhóm hàng hóa `groups` 893 dòng) · **GIỮ NGUYÊN ERP**: Danh mục hàng
  hóa gốc, cả nhóm "Hàng hóa có sẵn" (11 màn, bảng riêng `pi_*`) và "Đồng bộ hàng hoá" (5 màn).
  9 phase bám thứ tự user note (thêm **2b** + **2c** ngày 21/09): (0) 6 danh mục phân loại mới — XONG · (1) chuyển **11 danh mục
  liên quan** (model · code đặt hàng · ĐVT · thuộc tính · đơn vị thuộc tính · thương hiệu · hãng
  sản xuất · xuất xứ · file đính kèm · mã màu · thuế suất) · (2) **mockup mới rồi chuyển theo
  mockup — user chốt danh sách và tạo/sửa là MỘT việc**, mockup gồm đúng 2 màn: danh sách hàng hoá
  + tạo/sửa hàng hoá · **(2b) chuyển 4 danh mục Xe sang HRM** (Hãng xe 56 · phân loại xe 322 ·
  model xe 1.281 · đời xe 61) · **(2c) 5 danh mục Xe công ty / vận chuyển** (dòng xe · tải trọng ·
  biển số · lái xe ngoài · danh mục xe) · (3) phân quyền hàng hoá theo công ty · (4) popup tìm kiếm hàng hoá
  dùng chung · (5) gỡ 5 danh mục bỏ · (6) Danh mục hàng tạm (`tmp_products`) · (7) luồng Tính giá.
  Mỗi phase 1 folder con, chỉ tạo khi bắt đầu phase đó.
  ❓ **"Cập nhật nhanh hàng hóa" chưa chốt nằm ở phase nào** — chạy trên `products` nhưng không
  nằm trong 2 màn mockup của Phase 2. Cần user quyết trước khi mở Phase 2.
  ⚠️ `tax_rates` và `attributes` vừa nằm trong 14 danh mục cần chuyển, vừa đã bị Phase 0 tham chiếu
  (`product_types.vat_percent_tax_rate_id`, `product_type_attributes`) → Phase 1 phải giữ nguyên id.
  ⚠️ "Tính chất hàng hóa" bên ERP chưa từng là danh mục — là enum fix cứng ở `products.product_type`.
  Phase 0 (#11421 của @junfoke) đã chuyển vào làm folder con của folder lớn này.

- quan-ly-hang-hoa / **Phase 1** chuyen-danh-muc-lien-quan → @namdangit →
  .plans/gop-db/quan-ly-hang-hoa/chuyen-danh-muc-lien-quan/plan.md

- quan-ly-hang-hoa / **Phase 2b** chuyen-danh-muc-xe → @namdangit →
  .plans/gop-db/quan-ly-hang-hoa/chuyen-danh-muc-xe/plan.md
  Trạng thái: 🟢 **CODE XONG — 6/6 màn** (22/09 bổ sung Dòng xe 11 · Tải trọng xe 31 theo yêu cầu
  user), chờ nghiệm thu. e2e chung lên **119 ca (17 màn × 7)**, nhóm menu "Xe" 4 → 6 mục. Nhánh
  `feat/p1-danh-muc-hang-hoa` (cùng nhánh Phase 1 + Phase 2), 5 commit, hai repo sạch.
  4 màn: Hãng xe 56 · Loại xe 322 · Model xe 1.281 · Đời xe 61 — dùng CHUNG bảng ERP, không di trú.
  Quyền **1620–1627** (8 quyền, `group = 'Danh mục hàng hóa'`). Menu: phân hệ Danh mục chung,
  nhóm **"Xe"** 4 mục.
  🧪 **e2e: 111 ca API + 23 ca UI, tất cả xanh.** `product-catalog-common.api.spec.ts` lên **105 ca
  (15 màn × 7)** · `vehicle-catalog.api.spec.ts` **mới, 6 ca** (unique theo cha · mở khoá sinh trùng
  tên bị chặn · cặp Hãng/Loại xe lệch 422 · getAll bỏ bản ghi khoá) · `product-catalog-ui.spec.ts`
  thêm 5 ca cho 4 màn Xe. Chạy Node 20 + `--project=api|chromium --no-deps --workers=1`.
  📐 **Số đo:** chặn N+1 ở cột `is_can_delete` — Hãng xe 56 dòng **387 query → 2**, số query không
  đổi theo số dòng (10 hay 100 dòng đều 2–4); đối chiếu **236 dòng, 0 lệch** với phép đếm thật.
  Lọc dây chuyền đo từ DOM: Loại xe **320 → 27** option khi chọn Toyota (= đúng DB), đổi sang Honda
  ra **35 model** (= đúng DB).
  🔐 Gate quyền kiểm **cả 2 chiều**: có quyền 200, thu hồi + xoá cache spatie → **403** ở index /
  store / export, và nhóm menu "Xe" biến mất.
  🐞 **4 lỗi im lặng bắt được** (test xanh không thấy, chỉ lộ khi mở trình duyệt / gọi API thật):
  nhóm menu khai `children` thay `subItems` nên cả nhóm biến mất · id popup xác nhận số ít lệch
  `catalogSlug` số nhiều nên popup không mở · `resetKeys` không xoá giá trị cấp con nên request vẫn
  kèm id cũ · đặt việc xoá ở `watch` thì muộn 1 nhịp, bắn thừa 1 request sai.
  🔴 **PHÁT HIỆN LỖI Ở PHASE 1 — chưa sửa, chờ user quyết:** 11 màn bảng ERP của Phase 1 so
  `Number(status) === 2` trong `toggleLock()`, mà bảng ERP khoá bằng **0** ⇒ bấm "Mở khoá" gọi nhầm
  `/lock` và hiện toast "Khóa thành công" trong khi bản ghi vẫn khoá. 11 file × 4 dòng.
  Chi tiết + cách sửa ở mục "Việc bàn giao" trong `chuyen-danh-muc-xe/plan.md`.
  📌 Còn tồn: Import 4 màn (chờ chốt màn import Model xe của ERP) · chặn route sửa bên ERP + cho
  `VehicleLife::searchByFilter()`/`getForSelect()` lọc `status` (đợt "sửa ERP để không lỗi").
  Yêu cầu user: *"Chuyển toàn bộ danh mục phân loại xe, dòng xe, model xe,... sang HRM"*.
  Phạm vi lõi 4 màn, khuôn `BaseCatalog*` như Phase 1, quy mô ERP **801 dòng controller + 5 blade**:
  Hãng xe `vehicle_manufacts` 56 · phân loại xe `vehicle_brands` 322 · model xe `vehicle_models`
  1.281 · đời xe `vehicle_life` 61.
  ✅ **PHẠM VI ĐÃ CHỐT 21/09/2026** — user: *"Lấy đúng 4 màn lõi, phần còn lại tách phase riêng"*.
  5 màn còn lại của menu Xe (dòng xe 11 · tải trọng 31 · biển số 163 · lái xe ngoài 110 · danh mục
  xe 137) → **Phase 2c**. Nhờ đó câu "dòng xe là bảng nào" hết chặn: theo nhãn menu ERP nó là
  `vehicle_categories` — danh mục **xe vận chuyển** ("Xe tải thùng kín", "Xe cẩu", "Xe đầu kéo"),
  `products` không dùng ⇒ rơi vào 2c. Thứ menu gọi *"phân loại xe"* (`vehicle_brands` 322) mới là
  ô **"Loại xe"** trên form hàng hoá ⇒ nằm trong 4 màn lõi.
  ⚠️ **Dùng chung bảng ERP, KHÔNG di trú** — `vehicle_manufacts.id` đang bị 10 bảng trỏ tới, dữ liệu
  sống: `productables` 13.165 · `customer_has_vehicle_manufacts` 1.560 · `firm_contracts` 253 ·
  `wr_service_contracts` 104 · `vehicles` 137 · `product_vehicle_model_has_life` 48.736.
  🪤 **5 bẫy đã đo trước:** (1) `vehicle_brands` mang 3 tên gọi khác nhau (route "Thương hiệu xe" /
  menu "phân loại xe" / form hàng hoá "Loại xe") và **khác** `brands` đã port ở Phase 1 · (2) không
  áp được rule "tên unique toàn bảng" của Phase 0 — `vehicle_models` có **112 tên trùng**, nhưng
  trùng trong cùng cha chỉ **1 cặp** ⇒ unique theo cha + dọn 1 cặp bẩn · (3) `vehicle_life` **không
  có cột `status` lẫn `note`** ⇒ nền BaseCatalog phải nới, bỏ nút Khoá · (4) 3 bảng xe không có cột
  `code` ⇒ `hasCodeField()` false ở **cả Service lẫn Request** · (5) trạng thái 1/0 kiểu ERP.
  📌 Việc kèm: 4 màn × 1 cặp quyền Xem/Quản lý (⚠️ bên ERP 4 route group này **không có
  `checkPermission`** — siết quyền ở HRM là đổi hành vi, phải báo user) · màn import của Model xe
  giữ hay bỏ · đặt menu FE ở phân hệ nào.
  🔗 Không chặn Phase 2: tab 6 "Phân loại xe" chỉ ĐỌC 3 bảng này qua `GET /products/vehicle-options`
  (`cf5c489a9`), hai phase chạy độc lập được.

- quan-ly-hang-hoa / **Phase 2c** chuyen-danh-muc-xe-cong-ty → @namdangit → (chưa có folder)
  Trạng thái: ⬜ **TÁCH RA 21/09/2026 — chưa code, chưa tạo folder con.** Spec tạm ở
  `.plans/gop-db/quan-ly-hang-hoa/design.md` mục "Phase 2c".
  Phần còn lại của menu ERP **Xe**, user chốt tách riêng vì **không dính hàng hoá** — không màn nào
  của quản lý hàng hoá đọc 5 bảng này. Quy mô **1.026 dòng controller + 9 blade**:
  dòng xe `vehicle_categories` 11 · tải trọng `vehicle_payloads` 31 · biển số `license_plates` 163 ·
  lái xe ngoài `vehicle_drivers` 110 · **danh mục xe `vehicles` 137** (riêng màn này 314 dòng + 5 blade).
  ⚠️ **Thứ tự bắt buộc: 2c SAU 2b.** `vehicles` là màn tổng hợp, FK trỏ tới **6 danh mục**:
  `vehicle_manufact_id` + `vehicle_brand_id` + `vehicle_model_id` (⟵ Phase 2b) và `license_plate_id`
  + `vehicle_category_id` + `vehicle_payload_id` (⟵ trong 2c). Làm trước 2b là thiếu 3 ô chọn.
  ⚠️ **Danh mục thứ 6 nằm NGOÀI menu Xe:** `vehicles.fuel_id` → `fuels` (4 dòng, `fuel.index`, menu
  "Vận chuyển - Bốc xếp") — phải gom vào 2c, không thì màn Danh mục xe thiếu ô Nhiên liệu. Đây là
  màn **duy nhất** cả nhóm đã có gate quyền sẵn (`checkPermission:Quản lý loại nhiên liệu`).
  ⚠️ `vehicle_categories` bị **13 bảng `delivery_*` / `vehicles`** tham chiếu ⇒ dùng chung bảng ERP,
  không di trú, y như 2b.
  ❓ Chưa chốt: để trong folder lớn quản lý hàng hoá hay tách hẳn thành feature riêng
  (`.plans/gop-db/chuyen-danh-muc-xe-cong-ty/`) — về nội dung nó không thuộc quản lý hàng hoá.

- quan-ly-hang-hoa / **Phase 2** man-danh-muc-hang-hoa → @namdangit →
  .plans/gop-db/quan-ly-hang-hoa/man-danh-muc-hang-hoa/plan.md
  📌 **WRAP UP 02/10/2026 — VÒNG SỬA MOCKUP SAU CHỐT §36 XONG** (T114–T129, §36a–§36n). Mockup
  448 → **459 KB**, console 0 lỗi, hai repo không đụng. Tồn mới gom thành **nhóm F (9 câu)** trong
  `man-danh-muc-hang-hoa/ton-chot-truoc-code.md` — nặng nhất **F1/F2 tab Nhóm máy lưu Loại sản phẩm
  hay mã thiết bị** (đổi CSDL). Bước tiếp: user trả lời F + duyệt 11 câu tooltip → chốt tiếp B1…E.
  🔄 **VÒNG SỬA MOCKUP SAU CHỐT §36 (01/10/2026)** — form hàng hoá: card *Thông tin hàng hoá* lên
  trước *Phân loại*; *Trọng lượng* · *Kích thước* + card *Thông số cơ bản* sang đầu tab *Thông số kỹ
  thuật* (§36a); bỏ ô *Mã hàng hoá* + *Trạng thái* khỏi tab Thông tin chung (§36b); Công ty quản lý lên hàng 1, Định mức công lắp đặt sang tab Thông số kỹ thuật (§36c); tab Mua hàng bỏ % giảm giá thanh lý, SL tối thiểu nhập mua lên sau HS Code (§36d); bỏ checkbox thuế BVMT, ô hệ số luôn hiện + không bắt buộc (§36e); popup Xây dựng catalog: bỏ lọc/cột Công ty, nút mở/thu cây + từng lĩnh vực, thêm cột STT · Ảnh · Thông số cơ bản (§36f); icon ⓘ định nghĩa cho 5 ô nhóm Phân loại (§36g); tab Nhóm máy bỏ logic cũ — chọn 1 mã thiết bị ⇒ hiện 4 cấp phân loại (§36h, 4 hệ quả chờ chốt) + dòng giải thích "phụ kiện dùng cho toàn bộ hàng hoá thuộc 4 cấp" (§36i) + dòng chữ "Đang khai báo thiết bị có sử dụng Phụ tùng/phụ kiện: [Tên hàng]" (§36k → §36l); ⓘ cho toàn bộ trường tab Quản trị hàng hoá — 9 câu đề xuất chờ duyệt (§36m); ⓘ cho 2 tab chính (§36n). Chốt tồn tạm dừng ở B1 trong lúc sửa mockup.
  📌 **WRAP UP 01/10/2026 — CHỐT TỒN TRƯỚC CODE.** Danh sách tồn lưu thành
  `man-danh-muc-hang-hoa/ton-chot-truoc-code.md` + `.xlsx` (22 câu A–E + 6 xác nhận + 2 phụ).
  ✅ **Nhóm A (CSDL, 8 câu) chốt theo đề xuất** (design §35a): trạng thái theo công ty ở
  `product_company_coefficients` · lấy hàng = tham chiếu · hướng B NOT NULL cho giá + dữ liệu quản
  trị · tách giá vốn sang `product_company_units` · bảng nối `product_business_catalogs`.
  🟡 Đang ở **B1** (quyền xem 3 màn chỉ đọc) — user muốn làm rõ thêm. ⚠️ Nhánh đã có 4 quyền
  **1616–1619** theo mô hình 1 màn cũ, phải xử lý cùng nhóm B. Còn B2–B3 · C · D · E · câu phụ.
  📌 **WRAP UP 30/09/2026** — session chạy trọn **§33 13 vòng góp ý** rồi **chốt mockup (§34)**;
  spec kỹ thuật (CSDL · API · quyền · ràng buộc) đã bổ sung vào
  `docs/superpowers/specs/gop-db/2026-09-21-man-danh-muc-hang-hoa-design.md`.
  Hai repo **không có thay đổi nào** của đợt này (đúng §22).
  ✅ **MOCKUP PHASE 2 ĐÃ CHỐT — 30/09/2026 (§34).** Bản chốt `mockup-luong-xay-dung-hang-hoa.html`
  **448 KB: 11 màn + 13 popup** (8 mục menu · form hàng hoá 2 tầng tab · form yêu cầu/phiếu tính giá)
  và `mockup-bao-cao-hang-hoa.html` 69 KB — **console 0 lỗi cả hai**, 0 chỗ còn tên cấp cũ.
  Nghiệm thu đo thật: Kho dữ liệu **153** · Kho công ty **150** · Nhập thông tin **13** ·
  Đang kinh doanh **32** · Yêu cầu **4** · Phiếu **2**; 5 popup chính mở/đóng được.
  🚧 **Từ đây không sửa giao diện nữa** — muốn đổi thì mở vòng mới. Cổng chặn còn lại: **24 câu tồn**
  (5 nhóm A–E đã gom kèm đề xuất, **chưa chốt**) + 1 câu phụ: `mockup-hang-hoa.html` (3,2 MB, bản
  21/09 đã lỗi thời) **xoá hay giữ**.
  🔄 **ĐỔI TÊN 2 CẤP (30/09)** — **Nhóm công việc → Mục**, **Cụm công việc → Tiểu mục** trên toàn
  giao diện (nhãn, cột bảng, ô lọc, popup, toast, mục lục); **tên bảng `job_groups`/`job_clusters`
  giữ nguyên**. Cây nay đọc: *Lĩnh vực Công ty kinh doanh → Chương → Mục → Tiểu mục*.
  🔄 **VÒNG 13 (30/09)** — phần chọn catalog trong tab *Quản trị hàng hoá* chuyển sang **4 CỘT
  kiểu ERP** (bám `catalogs/groups/form.blade.php`): khảo sát thấy ERP lưu `classify` là **danh sách
  nhánh** ⇒ trùng đúng mô hình §33 nên bê nguyên được. Bổ sung thứ ERP thiếu: **ô tìm từng cột**,
  **số đang chọn**, **bảng nhánh đã gắn** (STT La Mã + nút gỡ). Bỏ tick cấp trên ⇒ gỡ nhánh thuộc nó
  kèm toast, không im lặng xoá.
  🐞 Đợt thay khối **nuốt mất 2 hàm dùng chung** `cumKey`/`duongNhanh` ⇒ cả trang trắng; và lần đo
  đầu tưởng code hỏng vì trình duyệt trả **bản cũ trong cache** (phải đổi CỔNG MỚI khi kiểm demo).
  🔄 **VÒNG 12 (29/09)** — panel **cây 4 cấp** trong popup Xây dựng catalog vẽ lại cho dễ đọc:
  phân cấp bằng **kiểu chữ** (cấp 1 chữ HOA xám dính đầu · cấp 2 đậm đen · cấp 3 thường xám ·
  cấp 4 số teal, cấp duy nhất chọn được) + **đường nối dọc 1px** + **số thứ tự `I. · 1. · 1.1 ·
  1.1.1`**; badge đếm **chỉ ở cấp 4**, cấp trên chỉ hiện số khi đang đóng.
  🔄 **VÒNG 11 (29/09)** — màn *Kho dữ liệu hàng hoá* thêm cột **Công ty đang kinh doanh** (chip
  xanh, 2 công ty đầu + `+N` rê chuột xem hết) — tách bạch *“hàng của ai”* (Công ty quản lý) với
  *“ai đang bán”*. Rót thêm dữ liệu demo để có mã 2–4 công ty cùng kinh doanh.
  🔄 **VÒNG 10 (29/09)** — form Yêu cầu tính giá nay **chọn hàng hoá bằng POPUP**: nút *Chọn hàng
  hoá* → popup (lọc thương hiệu / công ty · tick · *Chọn tất cả N kết quả lọc* · phân trang 20/50/100 ·
  **loại trừ mã đã có trong yêu cầu**); bảng trong phiếu chỉ còn hàng đã chọn, mỗi dòng có nút xoá.
  Dữ liệu demo rót **2 mã/thương hiệu** ⇒ 4 nhóm **4·3·3·3** (trước 9·8·5·11).
  🔄 **VÒNG 9 (29/09)** — phiếu **Yêu cầu tính giá**: thêm cột **STT**, dòng cha đánh **La Mã I–IV**,
  dòng con **1-2-3** lại từ đầu mỗi nhóm; dữ liệu demo cân lại còn **4 nhóm 9·8·5·11**; người tiếp
  nhận (và người đang đăng nhập) chuyển về **Phòng XNK**; **bỏ màn Phân công** khỏi demo (HRM đã có).
  🐞 Dữ liệu demo từng dồn vào 2 nhóm vì **thương hiệu và trạng thái cùng lấy `i % 10`** trong hàm
  sinh — phải cho lệch pha, nếu không nhìn bảng tưởng nghiệp vụ lệch.
  🔄 **VÒNG 8 (29/09)** — **Phân công phụ trách hãng sản xuất** (bảng `assign_employee_manufactures`):
  thêm màn *Phân công phụ trách hãng SX*; nút **Lập phiếu tính giá** nay **gate theo người được phân
  công** — không phải người đó thì ẩn hẳn nút, chỉ còn chữ *"Chờ <tên> lập phiếu"*; hãng chưa phân
  công thì báo *"Chưa phân công người phụ trách"*. Đổi người đi theo **Bàn giao công việc** sẵn có.
  ⚠️ Khi code: `assign_employee_manufactures` cần **UNIQUE (employee_id, manufacture_id)** + chặn
  một hãng có 2 người phụ trách; gate phải ở **BE**, FE chỉ ẩn nút.
  🔄 **VÒNG 7 (29/09) — Yêu cầu ↔ Phiếu tính giá thành 1 – n.** Mỗi **nhóm** (Thương hiệu – Hãng SX)
  trên yêu cầu có nút **Lập phiếu tính giá** riêng (bỏ nút ở cấp yêu cầu); phiếu mang `brand`, chỉ
  nạp hàng của nhóm, người lập = **người phụ trách nhóm**; màn danh sách yêu cầu bung nhóm và hiện
  `2/4 nhóm đã duyệt giá`; yêu cầu chỉ đóng khi **mọi nhóm** duyệt xong. Đo: 1 yêu cầu → **2 phiếu**
  (PTG-03180 Launch · PTG-03181 Bosch), hai người lập khác nhau.
  🐞 3 class nhóm khai lồng trong `tr.nhom-cha` ⇒ màn danh sách **mất sạch style** (badge dính tên
  hãng) — số liệu DOM vẫn đúng, chỉ nhìn ảnh mới thấy.
  🔄 **VÒNG 6 (29/09)** — **Yêu cầu tính giá gom nhóm**: bỏ 2 ô *Thương hiệu* / *Hãng sản xuất* ở
  form Phiếu tính giá; bảng hàng hoá của form Yêu cầu tính giá **tự gom cha–con** theo *Thương hiệu
  — Hãng sản xuất*, **dòng cha hiện người tiếp nhận** (`Tên - Mã phòng - Mã nhân viên`); tick cha =
  tick cả nhóm. Đo: 33 hàng → **4 nhóm**; chọn 2 thương hiệu khác nhau ra **một** yêu cầu duy nhất.
  🔴 Tồn mới: một yêu cầu nhiều nhóm thì **tách nhiều phiếu tính giá theo nhóm hay một phiếu chung?**
  ⇒ vòng chốt nay **27 câu**.
  🔄 **VÒNG 5 (29/09)** — bỏ **badge số** trên menu (`veDem` đổi sang `datDem` guard null) · menu
  *Kho hàng hoá Công ty* → **Dữ liệu hàng hoá công ty** · thêm **bảng mục lục màn hình** (là gì ·
  dùng để làm gì · dữ liệu lấy vào) ở đầu màn Ghi chú, 8 mục menu + 5 màn/popup phụ · **bỏ ô lọc
  Đơn vị tính** ở mọi màn và 2 popup (cột ĐVT vẫn giữ).
  🔄 **VÒNG 4 (29/09) — XẾP LẠI MENU + TÁCH 2 MÀN KHO.** Menu 8 mục theo đúng danh sách user:
  Ghi chú · **Chính sách giá bán nội bộ** · **Kho dữ liệu hàng hoá** (MỚI, toàn bộ hàng hoá MỌI công
  ty, có nút **Lấy về** + lấy hàng loạt) · **Kho hàng hoá Công ty** (màn kho cũ đổi tên) · **Hàng hoá
  nhập thông tin** · **Hàng đang kinh doanh** · Yêu cầu tính giá · Phiếu tính giá.
  ❌ **BỎ HẲN màn "Chờ tính giá"** (user: *"giờ đều phải qua phiếu tính giá"*) — gỡ nav, section,
  `veBang2`, `BO_LOC.l2`, `cotHien.l2`, nút *Tính giá*; nút **Lưu** ở form nay về *Kho hàng hoá Công ty*.
  ✅ 2 tồn của vòng 4 **đã có đáp án** (user chốt cùng ngày): **giữ cả hai** popup *Xem hàng hoá
  Công ty khác* lẫn màn Kho dữ liệu hàng hoá · nút **Tính giá** chuyển sang màn **Kho hàng hoá Công
  ty**, chỉ hiện ở 2 trạng thái *Chờ tính giá bán* / *Đang tính giá* (các trạng thái khác ẩn hẳn).
  ⇒ vòng chốt trước khi code vẫn là **26 câu**.
  🔄 **VÒNG 3 (29/09)** — popup **mặc định thu gọn** bộ lọc nâng cao (trạng thái mở của lần trước
  còn nguyên trên DOM), thêm nút **mở toàn màn hình** (1460×418 → 1512×773, cây 224→471px, footer
  vẫn ghim đáy), ô lọc toàn hệ thống nhỏ lại **36px → 32px**.
  🔄 **VÒNG 2 (29/09)** — user góp ý 13 việc, đã sửa hết: bộ lọc màn Kho về đúng khuôn
  `V2BaseSmartFilterPanel` (mặc định = tìm nhanh + 4 cấp catalog, phần còn lại vào *Tìm kiếm nâng
  cao*) · menu bỏ chữ "Công ty" · cột Catalog chỉ hiện **tên Cụm**, hover mới bung 4 cấp · mọi ô
  **không xuống dòng** · bỏ barcode dưới mã · bỏ icon hamburger trên topbar · popup thêm 4 cột,
  **trần 100 mã/lượt**, **phân trang 20/50/100**, click ô Mã/Tên là tick, **đổi thứ tự 2 tab** +
  dải "Đang xem cụm", **10 ô lọc nâng cao**. Kèm 2 việc bắt buộc: **sinh 140 mã demo** và
  **phân trang thật cho 4 lưới danh sách** — 13 dòng cũ không tái hiện nổi phân trang lẫn trần 100.
  🐞 Lỗi vòng 2: `dongBoThanhCuon()` chạy lúc màn còn **ẩn** ⇒ `scrollWidth = 0`, thanh cuộn trên đặt
  **0px** (kéo mà bảng không đi) — phải đo lại ngay khi màn hiện. Mockup 388 KB → **403 KB**.
  🟢 **CHECKPOINT 29/09/2026 — §33 XÂY DỰNG CATALOG KINH DOANH, mockup xong, chờ user duyệt.**
  Thêm **1 màn** *Kho dữ liệu hàng hoá Công ty* (tất cả hàng hoá công ty, **mọi trạng thái**, gồm cả
  hàng lấy về từ công ty khác) + **1 popup** *Xây dựng catalog kinh doanh* (cây 4 cấp có số đếm ·
  2 tab Thêm/Gỡ · **chọn tất cả N kết quả lọc** · **dán danh sách mã** · giỏ chờ `+N/−M` + Hoàn tác
  + Lưu một lần); sửa màn *Hàng hoá đang kinh doanh* (vào màn phải **đang kinh doanh + đã xếp
  catalog**, 4 ô lọc catalog lên đầu, dòng nhắc số hàng chưa xếp, **bỏ** nút xây dựng catalog) và
  form hàng hoá (4 ô select → **bảng danh sách nhánh**). Mockup 325 KB → **388 KB**, console 0 lỗi,
  **không đụng dòng source nào**.
  ⚠️ **§33 ĐẢO 2 điểm chốt ngày 28/09**: catalog của (hàng hoá × công ty) nay là **NHIỀU nhánh** và
  **bắt buộc đủ 4 cấp tới Cụm công việc**; chỗ lưu chuyển từ 4 cột trên `product_company_coefficients`
  sang **bảng nối** `product_id × company_id × job_cluster_id` (tên bảng chưa chốt).
  🐞 4 lỗi tự bắt được: ô tick không mang class `dinh` ⇒ **mọi cột dính mất toạ độ** · `nangCapSelect`
  bọc select nên `style="width"` khai trên `<select>` **mất tác dụng** · biến `catTam` **rò nhánh khai
  dở sang hàng hoá khác** · ô lọc khoá mất tên trường.
  🔴 **Vòng chốt trước khi code nay là 26 câu** (14 cũ + 4 của §29f + **8 mới của §33i**), nặng nhất:
  45.890 hàng đang kinh doanh **chưa có catalog** ⇒ bật điều kiện lọc ngay là màn danh mục trắng trơn;
  và "Chọn tất cả N kết quả lọc" phải có endpoint **gán theo BỘ LỌC**, không gửi 45.890 id.
  🟢 **WRAP UP 28/09/2026 — MOCKUP PHASE 2 ĐÃ ĐỦ 4 MẢNG, CHỜ USER DUYỆT.** Cả đợt **không đụng dòng
  source nào** ở `hrm-api` / `hrm-client` (đúng §22); mockup 269 KB → **325 KB**, console 0 lỗi.
  Gồm: **§29** phiếu tính giá cho hàng lấy từ công ty khác (4 màn + 2 popup, dựng lại đúng phiếu thật
  PTG-03178 ⇒ giá nhập kho **13,108,986** khớp từng đồng) · **§29g** gỡ tab *Giá bán* khỏi form ·
  **§30** cây 4 cấp lĩnh vực vào tab *Quản trị hàng hoá* (riêng theo công ty, tối thiểu 3 cấp) +
  form chia **2 tầng tab** · **§31** rà soát form ERP sửa **9 lỗi** · **§32** xếp lại nhóm *Phân loại*
  (hiển thị cha → con, nhập từ cấp con) và tab *Mua hàng* (3 khối).
  🍎 Giao diện theo phong cách Apple: tab cha **segmented control iOS** (thumb trượt), tab con
  **stepper**, **24 ô tick/ô chọn** vẽ lại.
  🔜 **Bước tiếp:** user duyệt → chốt **4 tồn §29f** (gate giá vốn liên công ty · yêu cầu tính giá có
  bước duyệt không · phiếu gom nhiều công ty quản lý · lưu vết chính sách lúc tính giá) → gộp với
  **14 tồn** ở sổ chốt thành **một vòng chốt duy nhất** rồi mới mở code.
  🟢 **CHECKPOINT 28/09/2026 — FORM HÀNG HOÁ CHIA 2 TẦNG TAB + CATALOG 4 CẤP (§30g).**
  **Tab CHA:** *Thông tin hàng hoá* (5 tab con: Thông tin chung · Thông số kỹ thuật · Mua hàng ·
  Phân loại xe · Nhóm máy) | *Quản trị hàng hoá* (khối **Dữ liệu quản trị** cũ + khối mới
  **Phân loại theo lĩnh vực kinh doanh** 4 cấp).
  🍎 **Hình thức chốt 28/09:** tab cha là **segmented control kiểu iOS** — track
  `rgba(118,118,128,.12)` bo 10px, **viên trắng TRƯỢT** bằng `transform` easing
  `cubic-bezier(.32,.72,0,1)` 340ms, bóng 3 lớp, nhấn lún `scale(.96)`, vạch phân cách mảnh, icon
  hộp / thanh trượt. Đo thật: thumb x=73 → **229 (giữa đường)** → 253, có trượt chứ không nhảy;
  thu cửa sổ 900px vẫn bám đúng mục. Tab con là **STEPPER** (vòng tròn số + đường nối, step đã qua mang **dấu ✓**,
  step đang mở nền primary `#1abc9c` + quầng sáng); **chấm đỏ trên tab cha** khi còn ô bắt buộc chưa
  khai, khai đủ là tắt ngay.
  🐞 **2 lỗi TRÙNG TÊN CLASS** (chỉ lộ khi chụp ảnh nhìn, số liệu DOM vẫn "đúng"): `.step` trùng
  `.step` của Sơ đồ luồng ⇒ mỗi bước bị **bọc khung card** + kéo rộng 250px → đổi `.fstep*`;
  `.loi` trùng `.loi{display:none}` của popup Import ⇒ **3 ô select biến mất** khi báo lỗi → đổi
  `.o-loi`. Bài học: file mockup đã 313 KB, **đặt class mới phải grep trước**.
  ✅ Đo bằng Playwright (console 0 lỗi): lọc dây chuyền **xoá sạch cấp dưới** + khoá ô cấp dưới ·
  lĩnh vực khoá hiện **🔒 Khác** · **riêng theo từng công ty** (cùng mã `TPE-CN-2T-4500`: TÂN PHÁT =
  *Dịch vụ ô tô…*, TÂN PHÁT SG = *Công nghiệp…*, đổi ô "Đang làm việc tại" là vẽ lại) · validate
  **tối thiểu 3 cấp** tô đỏ đúng 3 ô, Cụm công việc không bị tô · hàng công ty khác mở thẳng tab
  *Quản trị hàng hoá*, tab cha kia + 5 tab con **mờ**.
  ⚠️ Bẫy ghi lại: chỉ số tab con **không còn trùng `data-i`** (0·1·2·**4**·5) ⇒ chỗ khoá/mở tab phải
  đọc `data-i`; mỗi thanh tab một id riêng (`#tab-cha` · `#tab-chinh` · `#tab-dvt`).
  📄 Spec `man-danh-muc-hang-hoa/design.md` §30g · ảnh `anh-mockup/30-*.png`.

  🔍 **RÀ SOÁT FORM NHẬP THEO ERP 28/09 (§31)** — bóc **42 ô + 19 khối** của
  `products/form.blade.php` kèm **kiểu điều khiển thật**, đối chiếu với mockup. **Sửa 9 lỗi:**
  **Model** (input → **SELECT** `product_models` 39.796 dòng + nút [+], bắt buộc) · **Code đặt hàng**
  (→ SELECT `order_codes` 8.664) · **3 ô thuế NK/chống bán phá giá** (→ SELECT `tax_rates` + nút [+]) ·
  **Tính thuế BVMT** (ô chọn Có/Không tự bịa → **checkbox**, hệ số **khoá khi chưa tick**) ·
  **Đơn vị bảo hành** (bỏ "Giờ chạy máy" bịa → **Ngày/Tháng/Năm**) · **Phụ kiện tiêu chuẩn**
  (textarea → **CKEditor**, trả lời luôn tồn cũ ở §26) · tiêu đề khối *"sửa chữa – bảo hành"* →
  **"bảo dưỡng"**. Hover tab cha nay giống lúc active (viên trắng nhạt, đo thật).
  🐞 **Lỗi của chính đợt rà:** bản rà đầu kết luận "thiếu khối Đơn vị tính + Thông số cơ bản" và đã
  thêm 2 khối — **SAI**, mockup vốn có sẵn (đủ hơn: cột *Bắt buộc*/*In tem*, cột *Quy đổi*); script
  chỉ quét nhãn `v2-label` nên **không thấy trường nằm trong BẢNG**, lại còn chèn ra **ngoài
  `.tpane`** nên hiện ở cả tab Mua hàng và không bị khoá theo quyền. Đã gỡ sạch.
  📌 Bài học ghi §31b: rà form phải quét **cả `<th>`**, và **nhìn ảnh** — mọi số liệu DOM trước đó
  đều "đúng", chỉ ảnh mới lộ.

  🔄 **XẾP LẠI NHÓM PHÂN LOẠI + TAB MUA HÀNG 28/09 (§32).** Nhóm *Phân loại* chốt cuối:
  **HIỂN THỊ CHA → CON, NHẬP TỪ CẤP CON** — hàng 1 là *Tính chất hàng hoá · Nhóm chức năng · Nhóm
  sản phẩm* (**tự điền, chỉ đọc**), hàng 2 là **Loại sản phẩm** (select + nút [+], ô duy nhất phải
  chọn) + *Đặc tính sản phẩm* (không thuộc cây nên ở cuối). Đọc từ trái sang, trên xuống ra đúng
  đường dẫn cây; chọn Loại sản phẩm là 3 ô cha tự điền theo. (Trong ngày đã thử bản cascade cha→con 4 lần
  chọn rồi bỏ — giữ trong `<details>` của §32a.)
  ⚠️ **Ràng buộc để suy ngược đúng:** mỗi *Loại sản phẩm* phải thuộc **đúng một** *Nhóm sản phẩm*.
  Dữ liệu demo có **3/7 loại nằm ở 2 nhánh** nên đã tách lại (*Bình chứa khí nén · Phụ tùng lọc gió ·
  Thiết bị phụ trợ gara*) ⇒ 0/10 loại trùng nhánh. Khi làm thật: chặn ở khâu **khai danh mục Loại
  sản phẩm**, không phải ở form hàng hoá.
  Tab *Mua hàng* tách **3 khối đúng việc**: **Khai báo hải quan** (tên khai báo · HS Code) ·
  **Thuế** (4 ô thuế **đều SELECT + nút [+]**, % VAT bổ sung nút [+] và dấu `*`; checkbox BVMT +
  hệ số) · **Đặt hàng** mới (SL tối thiểu nhập mua · % giảm giá thanh lý — 2 ô này vốn bị xếp nhầm
  vào Hải quan / Thuế).
  🐞 **Lỗi bắt được:** `datVaiForm` quét mọi input/select của pane để mở/khoá theo quyền nên **xoá
  luôn trạng thái khoá riêng** — tạo mới thì 3 cấp dưới của cây mở hết thay vì chờ chọn cấp trên
  (đúng y lỗi đã gặp với ô *Hệ số thuế BVMT*). Sửa: đặt lại cả hai **sau** vòng phân quyền.
  🍎 **Ô tick / ô chọn kiểu Apple (§32d):** bỏ ô mặc định trình duyệt, vẽ lại **24 ô** (20 checkbox
  + 4 radio) — 18×18 bo 5px, viền `rgba(60,60,67,.30)`, tick rồi nền `#1abc9c` + **✓ trắng vẽ ra**
  bằng animation `.2s cubic-bezier(.32,.72,0,1)` (cùng nhịp với thumb segmented control); radio là
  chấm trắng 6px; nhấn lún `scale(.9)`, bàn phím có quầng sáng; ô khoá mà đang tick giữ nền teal
  nhạt để vẫn đọc được trạng thái. Đã kiểm **không phá công tắc `.sw`** của màn Chính sách giá.
  ⚠️ Bẫy khi đo: đọc màu **ngay sau khi tick** vẫn ra màu cũ vì `transition .18s` chưa chạy xong.

  📝 **SỬA SPEC 27/09/2026 — CÂY 4 CẤP LĨNH VỰC: KHÔNG BỎ NỮA (§30).** Đảo quyết định cũ ở mục B
  của `quan-ly-hang-hoa/design.md` (trước xếp cả 4 màn *Quản lý catalog* vào diện BỎ ở Phase 5):
  **bỏ MÀN Lĩnh vực** (`scopes` 14) → thay bằng **Danh mục lĩnh vực Công ty kinh doanh** của HRM
  (`internal_business_scopes` 8 dòng, màn `/assign/internal-business-scopes` **đã có sẵn**, quyền
  1177/1178) · **chuyển 3 danh mục còn lại sang HRM** (Chương 65 · Nhóm công việc 106 · Cụm công
  việc 2) → mở **Phase 2d** · **4 cấp đưa vào tab Dữ liệu quản trị theo công ty** của form hàng hoá.
  🔍 **Khảo sát đo được:** cây thật là `scopes → chapters → job_groups → job_clusters`;
  **cây KHÔNG gắn vào hàng hoá mà gắn vào NHÓM HÀNG HOÁ** — `product_group_classifies` **1.019
  dòng** sống, còn `product_classifies` (gắn thẳng hàng hoá) **tồn tại nhưng 0 dòng**; bộ lọc thật
  nằm ở `Product::searchByFilter` **4 chỗ**, đều đi vòng qua `products.group_id`.
  ⚠️ **`scopes` KHÔNG xoá được** — 1.058 tham chiếu sống ngoài nhánh hàng hoá (`industry_scopes` 424 ·
  `prospective_projects` 325 · `application_scopes` 249 · `solutions` 39 · `request_solutions` 21)
  ⇒ Phase 5 sửa lại thành "gỡ MÀN của `scopes` + `groups`, **giữ cả 2 bảng**".
  ✅ **User chốt tiếp 27/09: BỎ HẾT DỮ LIỆU CATALOG CŨ, LÀM MỚI HOÀN TOÀN** (§30d) — bỏ
  `product_group_classifies` **1.019** + dữ liệu 3 danh mục (**65 · 106 · 2**); đã soát: không phân
  hệ nào khác dùng (`pi_product_group_classifies` 0 dòng, `subject_lessons.chapter_id` 0 dòng và
  đào tạo có bảng riêng `subject_chapters`). ⇒ **tồn ánh xạ 14→8 tự mất**, 3 màn HRM khởi đầu rỗng.
  ⚠️ `scopes` (14) **vẫn giữ nguyên**, không nằm trong diện bỏ.
  🔴 **Thứ tự bắt buộc khi cắt dữ liệu cũ:** dựng bảng mới + 3 màn → khai dữ liệu xong → **rồi mới**
  chuyển 4 chỗ lọc của `Product::searchByFilter` và xoá bảng nối cũ. Làm ngược là **338 màn lọc theo
  lĩnh vực trả về 0 hàng hoá**.
  ✅ **27/09 chốt nốt 2 tồn cuối (§30f):** catalog 4 cấp **riêng theo từng công ty** (nằm trong tab
  *Dữ liệu quản trị*) · **tối thiểu 3 cấp** tới *Nhóm công việc*, *Cụm công việc* để trống được.
  ⇒ **§30 hết tồn**, đủ điều kiện dựng mockup 4 ô lọc dây chuyền.
  ✅ **ĐÍNH CHÍNH quan trọng:** con số *"`scopes` còn 1.058 tham chiếu sống"* ghi hôm trước là **SAI** —
  đếm bằng `JOIN … ON scope_id = scopes.id` trong khi **`scopes` (ERP) trùng dải id 1–8 với
  `hrm_scopes` (35 dòng) / `internal_business_scopes` (8)**. Đo lại bằng model: 8 bảng có dữ liệu
  (`application_industries` 781 · `industry_scopes` 424 · `prospective_projects` 325 …) **đều là bảng
  HRM `Modules/Assign`** trỏ `hrm_scopes`. ⇒ `scopes` chỉ có `chapters` + `product_group_classifies`
  dùng, **xoá sạch data an toàn** (user chốt 27/09).
  📋 **11 vấn đề phát sinh do bỏ data — đã note vào §30e + sổ chốt mục 5:** nặng nhất là
  `Common/SearchController` (popup hàng hoá dùng chung của **338 màn**) · `Product::searchByFilter`
  4 nhánh lọc · **129 chỗ / 15 file ERP** gọi `ProductGroupClassify` (Quotations · OrderRequests ·
  ProductApproves · GroupsImport…) · 4 view ô chọn phân loại · 4 màn ERP rỗng phải gỡ · **16 quyền
  `web` 100091–100106** · đồng bộ CRM còn sót trong `Scope.php`/`Chapter.php`.
  ⚠️ **KHÔNG xoá nhầm** `hrm_scopes` (35) và `internal_business_scopes` (8) — của phân hệ Giao việc.

  🟢 **CHECKPOINT 27/09/2026 — ĐÃ GỠ TAB "GIÁ BÁN" KHỎI FORM HÀNG HOÁ (§29g).** Form hàng hoá còn
  **đúng 6 tab thông tin**; toàn bộ việc tính giá đi bằng cặp chứng từ *Yêu cầu tính giá → Phiếu
  tính giá*. Gỡ kèm: footer vai tính giá · 4 hàm dựng tab giá · 3 hàm bước tính giá cũ · **vai
  `'gia'`** trong 3 mức quyền §26c-bis (nay còn `full` / `chiQuanTri`).
  🔗 **Nối lại 3 lối vào để không có nút chết:** nút *Tính giá* ở màn Chờ tính giá → mở **đúng phiếu
  đang dở**, chưa có thì mở phiếu mới từ yêu cầu đang chờ, không có yêu cầu thì toast nhắc · mục
  *Sửa giá* ở menu màn kinh doanh **bỏ hẳn** (thuộc Phase 8 Quản lý giá) · sơ đồ luồng bước 2 đổi
  thành *"Tính giá bán bằng chứng từ"*.
  📦 Dữ liệu demo bổ sung `YCTG-00309` · `YCTG-00310` · phiếu dở `PTG-03178` cho 2 mã **TÂN PHÁT tự
  tạo** đang ở *Chờ tính giá* / *Đang tính giá* — để thấy luồng chứng từ áp cho **cả hàng tự tạo**.
  ✅ Đo lại: form 6 tab · khoá theo công ty vẫn đúng (5/6 tab `khoa` khi mở hàng công ty khác) ·
  menu màn kinh doanh hết *Sửa giá* · **2/2 hàng ở màn Chờ tính giá truy được về chứng từ** · chạy
  lại trọn luồng (168,000,000 × 1,25 ⇒ **210,000,000** ⇒ duyệt ⇒ Đang kinh doanh) · console 0 lỗi.

  🟢 **CHECKPOINT 26/09/2026 — MOCKUP PHIẾU TÍNH GIÁ CHO HÀNG LẤY TỪ CÔNG TY KHÁC (§29): XONG,
  CHỜ USER DUYỆT.** Hai repo **không đụng dòng source nào** (đúng §22); mockup dựng vào
  `mockup-luong-xay-dung-hang-hoa.html` (269 KB → **309 KB**), xem ở cổng 8899 → menu trái
  *Yêu cầu tính giá* / *Phiếu tính giá*.
  🔑 **5 đáp án user chốt:** **MỌI hàng đều qua chứng từ tính giá** (⇒ tab *Giá bán* trong form hàng
  hoá sẽ bị gỡ, và đây cũng là lời đáp cho **tồn 26g-1** về việc trùng luồng hỏi giá của ERP) · ô giá
  mua **để trống, người tính giá tự nhập** · hiện **cả 2 tỷ lệ** Nhập khẩu / Tồn kho, không chọn nguồn ·
  khối tham khảo nêu cách tính + % · **giá vốn công ty quản lý CHỈ hiện khi cách tính theo giá vốn**,
  **giá bán luôn hiện** · **giữ nguyên** ngoại tệ · tỉ giá · thuế NK · tab Chi phí của ERP.
  🧩 **Đã dựng:** 4 màn (Yêu cầu tính giá + form · Phiếu tính giá + form 3 tab *Hàng hoá / Chi phí /
  Tính giá* đúng khuôn ERP) · 2 popup (**Tạm tính giá mua từ Công ty quản lý** · Chọn yêu cầu tính giá) ·
  2 mục menu trái · cột **Chính sách giá nội bộ** + nút **Tạm tính** theo từng hàng hoá; hãng chưa khai
  chính sách ⇒ badge cam *Chưa cấu hình*, **vẫn lập phiếu được**.
  🧮 **Khảo sát ERP + công thức đo trên dữ liệu thật (8/8 dòng khớp):** `Giá nhập kho = Thành tiền sau
  thuế + Tổng chi phí + Chi phí khác`, chi phí % tính trên giá **chưa** thuế, giá bán = hệ số × giá nhập
  kho (làm tròn **trăm**), TMĐT = bán lẻ × 1,3. Dựng lại **PTG-03178** trên mockup ra **13,108,986** —
  khớp từng đồng với DB. 🐞 Class JS của ERP trên `develop_01` lại cộng từ giá **chưa** thuế (ra
  12,100,946) — **lệch với 100% dữ liệu đã lưu**, phải chốt lại khi viết BE.
  🐞 **5 lỗi im lặng tự bắt bằng Playwright:** đổi đơn vị tiền tệ **mất trắng giá vừa nhập** · tỉ giá
  không đổi theo tiền tệ · số chứng từ **nhảy số** · bảng bị bóp (`width:100%` ⇒ ô nhập còn **36px**) ·
  dòng giá cao **73px** do badge + nút rơi 2 dòng (sửa còn 45px).
  📄 Spec: `man-danh-muc-hang-hoa/design.md` **§29** (+ 5 việc treo ở §29f) · ảnh thật
  `man-danh-muc-hang-hoa/anh-mockup/29-*.png`.
  🔜 **Bước tiếp:** user duyệt §29 → gộp **5 tồn của §29f** vào vòng chốt 14 tồn → rồi mới mở code.

  🟢 **CHECKPOINT 24/09/2026 (WRAP UP) — MÀN CHÍNH SÁCH GIÁ BÁN NỘI BỘ (§28): MOCKUP XONG SAU 10
  VÒNG SỬA, CHỜ USER DUYỆT.** Hai repo **không đụng dòng source nào** (đúng §22); mockup nằm trong
  `mockup-luong-xay-dung-hang-hoa.html` (133 KB → **269 KB**), xem ở cổng cố định 8899 → menu trái
  *Cấu hình giá bán nội bộ*.
  🧩 **Hình thức chốt cuối:** lưới **hãng gộp dòng · mỗi CÔNG TY MUA một dòng · giá trị cấu hình là
  cột**; *Cách tính* ở cấp hãng kèm ghi chú dấu (`+ % trên giá vốn` / `− % trên giá bán`); **lưu theo
  từng hãng** (payload 1 hãng, tránh formdata khổng lồ); cột Hành động là **button** *Lưu · Xem trước
  giá · Lịch sử* (+ *Bỏ khỏi lưới* chỉ với hãng chưa lưu lần nào, **hãng đã khai không xoá được**);
  bộ lọc 1 hàng (tìm hãng · **Công ty mua** · **toggle** *Chỉ công ty đã khai*); thanh tiêu đề có
  **Cách khai báo** (Hệ số theo công ty / **Hệ số chung** — chỉ khai ở công ty mua đầu danh sách,
  còn lại kế thừa) · **Chọn hãng** · **Import Excel** (cam) · **Xuất Excel** (xanh lá); popup
  **Lịch sử** theo đúng `entity-history/ui-base.md`, popup **Import** theo `V2BaseImportModal`;
  cảnh báo chưa lưu bằng **popup phần mềm** (đã gỡ `beforeunload`).
  🏢 Demo: công ty bán **TÂN PHÁT** · 6 công ty mua **ETEK POWER · ETEK GREEN · ETEK · TÂN PHÁT SG ·
  CN HẢI PHÒNG · CN VINH**; hãng lấy **thật** từ `manufactures` (1.071, 59 hãng khoá hiện 🔒).
  🐞 **9 lỗi im lặng tự bắt bằng Playwright cả đợt:** mất tick khi đổi từ khoá · `th rowspan`+sticky
  đè dòng đầu · bật *Hệ số chung* xoá sạch hãng chưa khai ở công ty đầu · *"Rời đi"* mà màn đứng im ·
  chữ ô chọn bị cắt · tooltip ⓘ tràn khung nhìn · mất viền cột *Cập nhật gần nhất* · dòng cao so le ·
  dòng lỗi bảng import không ăn nền hồng.
  🔜 **Bước tiếp:** user duyệt → mockup **nơi hiện số gợi ý** (§28e) → **vòng chốt 14 tồn** (6 câu sổ
  chốt mục 3 + 8 câu §26g) + **4 tồn riêng của màn** (§28f: quyền · trần % · hãng chưa có hàng hoá ·
  công ty mua ngừng hợp tác) → rồi mới mở code.

  🟢 **CHECKPOINT 24/09/2026 — THÊM MÀN CẤU HÌNH GIÁ BÁN NỘI BỘ (§28), chờ duyệt.**
  Hai repo sạch, **không đụng dòng source nào** (đúng §22). Màn dựng thẳng vào
  `mockup-luong-xay-dung-hang-hoa.html` (133 KB → **222 KB**) để đứng cạnh ô *"Đang làm việc tại"* —
  đổi công ty là thấy ngay **công ty nào cũng có thể là công ty CHỦ**.
  ✅ 8 đáp án user chốt (ghi `design.md` §28): khoá theo **Hãng sản xuất** (`manufactures`) ·
  2 nguồn hàng **hard-code** (nhập khẩu nguyên lô / tồn kho) · theo giá bán thì hệ số áp **cả 6 loại
  giá** · **chỉ là số GỢI Ý**, không ghi vào bảng giá · mỗi công ty tự khai bộ của mình · **không có
  ngày hiệu lực**, có lịch sử chi tiết · hãng chưa cấu hình thì **cảnh báo lúc lấy hàng về** ·
  **độc lập** với `manufacture_expect_prices` (dừng 12/2022) và `company_price_types`.
  🧮 Công thức **tuỳ gốc tính**: theo giá vốn = `× (1 + %)` (cộng, lãi nội bộ) · theo giá bán =
  `× (1 − %)` (trừ, chiết khấu). Đo thật: 42,500,000 → 42,925,000 / 43,350,000; Bán lẻ 53,500,000 →
  52,965,000 / 52,430,000.
  🔁 **Vòng 2 trong ngày — user chốt lại hình thức màn:** *"một màn hình vừa là form khai báo vừa thể
  hiện được từng công ty có chính sách như thế nào"*. Bỏ cặp *danh sách + popup form*, thay bằng
  **MỘT LƯỚI NHẬP TẠI CHỖ**: dòng = **hãng sản xuất** · cột *Cách tính* ở cấp hãng · **nhóm cột theo
  từng công ty mua** (mỗi công ty 2 ô % nhập thẳng) · thanh ghim đáy **Huỷ thay đổi / Lưu** một lần
  cho cả lưới, ô vừa đổi tô vàng. Menu ⋮ mỗi dòng: **Xem trước giá** · Lịch sử · Bỏ hãng khỏi lưới.
  **Popup chọn hãng (1.071 hãng) nay chỉ để KÉO HÃNG VÀO LƯỚI**, không nhập liệu trong popup — tìm
  theo mã/tên, tick nhiều, tick-tất-cả theo dòng đang hiện, 80 dòng/lượt, hãng đã có trên lưới thì
  khoá tick; hãng khoá (59/1.071) hiện **🔒**.
  🐞 **2 lỗi im lặng tự bắt bằng Playwright:** (1) tiêu đề **2 tầng** dùng `th rowspan=2` +
  `position:sticky` ⇒ hàng tiêu đề tầng 2 **đè lên dòng dữ liệu đầu tiên**, mất hết ô nhập của dòng 1
  (đếm DOM vẫn đủ ô, phải nhìn ảnh mới thấy) — bỏ sticky cho `th`, chỉ giữ dính trái 2 cột định danh;
  (2) tick hãng rồi gõ từ khoá khác là **mất tick** (tick 3 hãng Bosch, gõ "launch" còn 1) — giữ
  trong mảng tạm, cập nhật ngay mỗi lần tick.
  🔁 **Vòng 3 (cùng ngày) — 5 yêu cầu nữa:** nhãn *"Nhập khẩu nguyên lô"* → **"Nhập khẩu"** ·
  **LƯU THEO TỪNG HÃNG** (nút Lưu mọc ngay trên dòng có thay đổi, payload chỉ 1 hãng; nút chân màn
  là *"Lưu N hãng đã đổi"* — gửi cả lưới thì payload quá lớn) · **mỗi công ty mua một màu nền cột**
  (6 tông nhạt, tránh vàng vì vàng = ô chưa lưu, tránh đỏ vì đỏ = lỗi) · **cảnh báo còn thay đổi
  chưa lưu** ở CẢ 3 lối rời (đổi màn · đổi ô "Đang làm việc tại" · đóng/tải lại tab) ·
  demo 6 công ty mua: Tân Phát Power · Tân Phát Green · Tân Phát Sài Gòn · CN Hải Phòng · CN Vinh ·
  ETEK. Đo: sửa 2 hãng ⇒ nút Lưu mọc đúng 2 dòng; lưu riêng 1 hãng ⇒ toast *"gửi 1 bản ghi, 4 công
  ty nhận"*, còn đúng 1 hãng chưa lưu; đổi công ty khi chưa lưu ⇒ popup chặn + ô chọn tự trả về công
  ty cũ. 🐞 Thêm 2 lỗi tự bắt: *"Rời đi, bỏ thay đổi"* mà **màn đứng im** (đếm thay đổi từ DOM cũ →
  phải vẽ lại trước khi chạy việc đang chờ) và chữ ô chọn bị cắt *"Theo giá vốr"*.
  🔁 **Vòng 4 (cùng ngày) — ĐỔI TRỤC BẢNG theo yêu cầu user:** *"công ty thành row, các giá trị cấu
  hình là col"*. Bỏ kiểu mỗi công ty một nhóm 2 cột (bảng phình ngang, 8 công ty là phải cuộn 421px).
  Nay **ô Hãng + ô Cách tính gộp dòng (`rowspan`)**, **mỗi công ty mua là một DÒNG**, cột là
  *Công ty mua · Nhập khẩu (%) · Tồn kho (%) · Cập nhật gần nhất · Hành động*; **Cách tính khai một
  lần cho cả hãng**. Nút *"Lưu hãng này"* + menu ⋮ nằm trong ô gộp; thêm nút **Xoá** tỷ lệ của riêng
  một công ty và tick *"Chỉ hiện công ty đã khai"* (30 → 14 dòng). Đo: `rowspan=6` đúng số công ty ·
  **0 cuộn ngang** ở cả 2 độ phân giải · nút Lưu chỉ mọc ở hãng có thay đổi · toast *"gửi 1 bản ghi,
  5 công ty mua"* · footer ghim đáy không che dòng cuối (804 < 852).
  🔁 **Vòng 5 (cùng ngày) — 6 yêu cầu:** cột Hành động thành **button** *Lưu · Xem trước giá · Lịch sử*
  (+ *Bỏ khỏi lưới* CHỈ với hãng vừa chọn vào chưa lưu — **hãng đã khai báo không xoá được**) ·
  **bỏ thao tác xoá theo công ty** · **đổi lại màu định danh công ty** (vạch trái đậm + nền 7% + tên
  in cùng màu) · **Cập nhật gần nhất hiện `dd/mm/yyyy HH:mm:ss` theo TỪNG công ty** (đụng công ty nào
  mới đổi mốc công ty đó) · **popup Lịch sử dựng đúng `.claude/skills/entity-history/ui-base.md`**
  (3 nhóm hành động cố định · ô Người thực hiện lấy từ danh sách nhân sự `MÃ PHÒNG - Tên` · timeline
  mới→cũ · cũ đỏ → mới xanh · ghi chú nền vàng · footer chỉ nút Đóng); mỗi lần Lưu sinh log thật, bỏ
  chính sách của một công ty ghi vào nhóm *Thay đổi trạng thái*.
  🔁 **Vòng 6 (cùng ngày) — 4 yêu cầu:** đổi tên + thứ tự công ty mua (**ETEK POWER · ETEK GREEN ·
  ETEK · TÂN PHÁT SG · CN HẢI PHÒNG · CN VINH**, công ty bán TÂN PHÁT) · bộ lọc thêm **Công ty mua**
  (chọn 1 công ty ⇒ 30 → 5 dòng) · thêm **tuỳ chọn toàn cục "Cách khai báo: Hệ số theo công ty /
  Hệ số chung"** · chế độ **Hệ số chung** chỉ cho nhập ở **công ty đầu danh sách** (10 ô nhập / 50 ô
  khoá kèm nhãn *"kế thừa từ ETEK POWER"*), gõ ở công ty đầu là các công ty còn lại đổi theo ngay.
  🐞 **1 lỗi mất dữ liệu im lặng tự bắt được:** lan toả bản đầu lấy đúng công ty đầu làm gốc ⇒ hãng
  chưa khai ở công ty đó bị **xoá sạch** chính sách (5 hãng còn 3, không báo gì). Sửa: công ty đầu
  trống thì lấy **dòng đã khai đầu tiên** làm gốc.
  🔁 **Vòng 7 (cùng ngày):** đổi khái niệm **Công ty chủ → Công ty bán**, **Công ty nhận → Công ty
  mua** (đổi cả 4 tài liệu) · ô lọc *"Chỉ công ty đã khai"* đổi từ checkbox sang **toggle** đúng số đo
  `custom-switch` của app (28×16px, knob dịch 12px, bật `#1abc9c`), có nhãn *Hiển thị* nên thẳng hàng
  với ô *Công ty mua* · **dời "Cách khai báo" lên thanh tiêu đề bảng** cạnh nút *Chọn hãng*, chú thích
  dài gom vào **icon ⓘ** (thanh lọc 107px → 77px, header 55px, không xuống dòng ở 1366).
  🔁 **Vòng 8-9:** bỏ chữ *"kế thừa từ …"* (làm lệch dòng, chuyển vào `title`) · vá **viền phải cột
  *Cập nhật gần nhất*** (cột Hành động là ô gộp nên dòng thường dính rule `td:last-child`) · hãng mới
  chọn hiện **ở đầu bảng** · bỏ chú *"áp cho cả hãng"*, thay bằng **dấu công thức** `+ % trên giá vốn`
  / `− % trên giá bán` · ghim chiều cao dòng 38px cho khỏi so le · **cảnh báo chưa lưu chuyển sang
  popup của phần mềm** đúng chữ skill `unsaved-changes` (*"Thông tin chưa lưu"* · *"Bạn có thông tin
  chưa lưu. Có chắc chắn muốn thoát?"* · nút **Thoát** / **Ở lại**), **gỡ hẳn `beforeunload`** —
  user chốt không dùng hộp thoại trình duyệt.
  🔁 **Vòng 10:** thêm **Import Excel** (cam) + **Xuất Excel** (xanh lá) theo `button-convention`;
  popup import dựng theo `V2BaseImportModal` (3 nhóm nút · bảng xem trước tô dòng lỗi + ghi lý do
  ngay dưới ô sai · toggle *Chỉ dòng lỗi* · chỉ nạp dòng hợp lệ, nạp xong vẫn phải bấm Lưu);
  thêm **icon ⓘ cho 2 cột tỷ lệ** (Nhập khẩu = bán nguyên lô nhập khẩu về thẳng kho công ty mua ·
  Tồn kho = xuất bán từ kho); bỏ dòng phụ cạnh tiêu đề bảng.
  🐞 **Lỗi tự bắt (vòng 10):** dòng lỗi bảng import **không ăn nền hồng** vì `table.tbl td` đè
  `.dong-loi td` — đếm class vẫn đủ 2 dòng, chỉ nhìn ảnh mới lộ.
  🐞 **Lỗi tự bắt:** tooltip ⓘ căn giữa làm bảng 300px **tràn khỏi khung nhìn** (phải 1475 > 1464) →
  neo theo mép phải; đo lại 1600 `1161…1461`, 1366 `927…1227`.
  📐 Đo đủ ở 1600×900 + 1366×768, **0 lỗi console**: 4/2/0 hãng theo 3 công ty bán · nhóm cột đổi
  theo công ty đang làm việc · nhập tại chỗ tô vàng + đếm "thay đổi chưa lưu" · Lưu/Huỷ thay đổi
  chạy đúng · validate tô đỏ đúng ô sai (150%) và ô khai thiếu, **không lưu gì** · xem trước khớp
  công thức · ca thật **8 công ty (17 cột)** cuộn ngang 421px mà cột định danh vẫn dính trái ·
  **hồi quy 3 màn cũ + form hàng hoá vẫn chạy**.
  🔜 **Bước tiếp:** user duyệt → mockup **nơi hiện số gợi ý** (popup *Xem hàng hoá Công ty khác* /
  màn Tính giá — §28e) → rồi mới vào vòng chốt **14 tồn** (6 câu `SO-CHOT-VA-TON.md` mục 3 + 8 câu
  §26g). Tồn riêng của màn này: quyền · trần % · hãng chưa có hàng hoá · công ty mua ngừng hợp tác.

  🟢 **CHECKPOINT 23/09/2026 (b) — THÊM MOCKUP BÁO CÁO HÀNG HOÁ THEO CÔNG TY, chờ duyệt.**
  Hai repo sạch, nhánh `feat/p1-danh-muc-hang-hoa`, **không đụng dòng source nào** (đúng §22).
  📦 `man-danh-muc-hang-hoa/mockup-bao-cao-hang-hoa.html` — 1 file 68 KB, 0 tài nguyên ngoài.
  **Ma trận 29 mã × 8 công ty thật**, ô giao nhau là trạng thái; 4 cột định danh dính trái; khối
  8 cột công ty + 2 cột đếm (*Khai thác* / *Kinh doanh*) đặt ngay sau tên nên ma trận hiện ra
  **không cần cuộn ngang** ở cả 1600×900 lẫn 1366×768.
  ✅ 4 quyết định chốt (ghi `design.md` §27): ma trận (không phải 2 tab) · "đang sử dụng" =
  **có bản ghi trạng thái** · dùng lại bộ cột màn danh sách · **không có kỳ**, là ảnh chụp hiện trạng.
  ✅ **3 vòng sửa theo góp ý user (chốt cuối ngày)**: (1) **4 mục trạng thái ở chú giải đầu bảng bấm
  được để lọc nhanh**, kèm số lượt dùng, dùng CHUNG `stChon` với ô lọc "Trạng thái" nên đồng bộ hai
  chiều · (2) **bỏ dải ghi chú giả định** khỏi giao diện (*"khách không cần đọc"*), nội dung chuyển
  vào §27f + chú thích trong nguồn, vùng bảng cao thêm 484 → 548px · (3) nhãn **`CHỦ` → `QUẢN LÝ`**
  (đổi cả cột *Vai trò* trong popup cho khỏi lệch chữ).
  🐞 **7 lỗi giao diện tự bắt bằng Playwright**: `table-layout:fixed` không khai tổng bề rộng làm
  cột dính lệch (khai 150px ra thật 132px) · thanh lọc 155px/2 hàng thay vì 68px/1 hàng · trang
  975px trong khung 900px sinh 2 thanh cuộn lồng nhau · nhãn nhóm căn giữa ô colspan 950px rơi ra
  ngoài khung nhìn · tiêu đề 2 cột đếm bị cắt · placeholder ô tìm bị cắt · số đếm trong panel ô chọn
  nhiều rỗng (khai thẻ mà không đổ dữ liệu).
  📐 **5 nguồn cùng một số**: **80 chấm trên ma trận = 80 "Tổng lượt dùng" = 80 tổng cột *Khai thác*
  = 15+14+7+44 của 4 ô trạng thái = Σ 8 số của ô lọc Công ty**; lọc bỏ 3 công ty + 1 trạng thái thì
  cả 4 cùng về **44**, gõ "Fusheng" ra **13**, tắt TPE ra **61**. 0 lỗi console, xanh ở cả
  1600×900 lẫn 1366×768.
  👁 Xem mockup: cổng cố định **8899** (`http://127.0.0.1:8899/mockup-bao-cao-hang-hoa.html`),
  sửa file xong phải Cmd+Shift+R vì cổng cố định có cache.
  🔴 **Phụ thuộc:** báo cáo chỉ đứng được nếu **tồn 26g-5** chốt là **tham chiếu**; chốt là "chép mã
  mới cho từng công ty" thì ma trận sụp. Nguồn dữ liệu trực tiếp là **tồn 26g-2**.
  ❓ Còn tồn riêng của màn: quyền xem · Excel dạng ma trận hay dạng phẳng · ma trận vừa khít tới 8
  công ty, mở công ty thứ 9+ phải tính lại.

  🟢 **CHECKPOINT 23/09/2026 (a) — MOCKUP LUỒNG 3 BƯỚC XONG, CHỜ USER DUYỆT.** Hai repo sạch, nhánh
  `feat/p1-danh-muc-hang-hoa`, **không đụng dòng source nào** trong đợt này (đúng §22).
  User đưa **"Logic xây dựng hàng hoá"**: quy trình **3 bước** — *Đang nhập thông tin* →
  *Chờ tính giá bán* → (*Đang tính giá*) → *Đang kinh doanh*, và **trạng thái quản lý theo TỪNG
  CÔNG TY** (cùng mã hàng, TPE đang kinh doanh mà Power mới đang nhập thông tin). Kèm nút
  **"Xem hàng hoá Công ty khác"** để công ty B lấy hàng của A về khai tiếp.
  📦 **Sản phẩm của đợt:** `man-danh-muc-hang-hoa/mockup-luong-xay-dung-hang-hoa.html` —
  **1 file 132 KB, 0 tài nguyên ngoài**, nháy đúp là chạy. Gồm 6 màn bấm được trọn luồng:
  ghi chú & sơ đồ luồng · 3 màn danh sách theo trạng thái · form 6 tab · màn tính giá
  (tab con theo từng ĐVT, mỗi ĐVT một bảng **đủ 6 loại giá** của `price_types`) · popup lấy hàng
  công ty khác (12 cột, 16 ô lọc, phóng to toàn màn hình).
  ✅ **Quyết định mới đã chốt** (ghi `design.md`): §26 quy trình 3 bước theo công ty ·
  **§26c-bis 3 mức quyền sửa** (công ty tạo ra sửa cả 6 tab · công ty lấy hàng về chỉ sửa tab
  *Dữ liệu quản trị* · vai tính giá khoá hết, chỉ làm tab *Giá bán*) · **§26d-bis** bảng bộ ba
  Hãng/Loại/Model × Đời xe — **chốt luôn tồn §3.3 "Đời xe hiển thị thế nào"** · §26d-ter tab Nhóm
  máy · **§26f bộ cột danh sách** (13 cột mặc định + cấu hình 26 cột; **bỏ** trường *Trạng thái đồng
  bộ*; màn kinh doanh **không có giá vốn**, cột giá là *"Giá bán lẻ"*).
  🎨 **Style: bám `assets/scss/sale-theme.scss`** — bộ style chốt của 14 phân hệ hub. Vòng 2 em đo
  `getComputedStyle` mà không biết file này nên lấy nhầm nền trắng cho đầu cột; đúng phải là
  gradient teal `#eafcfe→#d2f4f9` + chữ `#0a7c88` + gạch `2px #20d9ea`. Đã ghi vào memory.
  🐞 **11 lỗi giao diện tự bắt bằng Playwright** (test xanh / đọc code đều không thấy): nút cách
  24px thay vì 12px · cụm nút Hành động xuống 2 dòng · thanh nút treo lơ lửng · menu ⋮ bị khung cuộn
  cắt mất mục cuối · ô tìm lệch 10px · rail mở làm nội dung trôi 58px · 2 `onchange` trên cùng thẻ
  select · `:hover` không kiểm được bằng sự kiện giả lập · tab cấp 1 nuốt trạng thái tab con · toạ độ
  cột dính tính theo bề rộng khai báo nên che mất cột · thừa `</div>` làm nội dung tụt xuống.
  🔜 **Bước tiếp:** user duyệt mockup → quay lại **8 tồn `design.md` §26g** (nặng nhất: *lấy hàng
  công ty khác = chép hay tham chiếu* và *trạng thái theo công ty lưu bảng nào*) → rồi mới mở code.

  🟡 **CHECKPOINT 22/09/2026 — YÊU CẦU ĐỔI LỚN, đang ở giai đoạn CHỐT SPEC.** Hai repo sạch,
  nhánh `feat/p1-danh-muc-hang-hoa` (api +29, client +28 commit chưa merge).
  ⚠️ **User chốt quy trình mới (§22): CHỐT SPEC + MOCKUP TRƯỚC, không động source dự án** cho tới
  khi được yêu cầu. Mockup không tính là source (thư mục riêng, sẽ xoá).
  **6 quyết định đổi phạm vi trong một ngày** (§17→§25): giá **tách khỏi form** → mở **Phase 8**
  "Quản lý giá hàng hoá" · **mỗi công ty một bảng giá độc lập** · tab Dữ liệu quản trị **bỏ tab
  lồng theo Công ty**, công ty nào khai của công ty đó · 2 cờ khai báo chuyển sang **Loại sản phẩm**
  (cấp lá) · **giữ bảng `groups`** với vai trò Nhóm máy (Phase 5 chỉ gỡ MÀN, KHÔNG xoá bảng) ·
  nguyên tắc **bám ERP đang chạy, không bám mockup**.
  🔴 **ĐANG CHẶN — 1 câu quyết định cả đợt migration (§25d):** "bảng giá độc lập theo công ty" có
  gồm **giá vốn / giá mua ngoài** không, hay chỉ 6 loại giá bán? Có ⇒ phải tách tầng giá khỏi
  `product_units` (thêm bảng `product_company_units`, sửa 34 file ERP); không ⇒ chỉ thêm
  `company_id` vào `product_unit_prices`.
  🔴 **Và §24f — hai hướng đang ngược nhau:** giá đang theo hướng A (nullable, giữ giá trị chung,
  ERP 0 file sửa), dữ liệu quản trị đã chốt hướng B (NOT NULL, xoá cột chung, 71 file phải rà).
  Cần chốt MỘT hướng.
  ✅ **Task C1 xong** — sinh mã hàng hoá. Dựng lại mã cho cả 45.890 hàng hoá: khớp **45.659
  (99,50%)**; 231 chỗ lệch chứng minh được là dữ liệu đổi sau khi mã chốt, không phải lỗi port.
  9 ca PHPUnit xanh. Kèm hàng rào **mã sinh MỘT LẦN, giữ mãi mãi** (hook `updating` ở model).
  🐞 **Bẫy lớn nhất hôm nay:** `iconv('ASCII//TRANSLIT')` cho kết quả **khác nhau theo máy chạy** —
  model `THANH ĐỒNG` ra `THANHDONG` trên Linux (đúng mã đang lưu) nhưng `THANHDNG` trên macOS. Mã
  không sinh lại khi sửa nên lệch một lần là lệch vĩnh viễn. Thay bằng bảng bỏ dấu cố định.
  🐞 Mockup: 9 nút icon render ra **ô vuông trống** (`V2BaseIconButton` không có prop `icon`/
  `variant` — icon phải qua slot) · card "Phụ tùng ô tô" **trùng ở 2 tab** · `can_retail` còn sót ở
  `ExportColumnRegistry` + `CatalogHistoryService` sau khi cột đã gỡ.
  ⚠️ **Số file ERP bị ảnh hưởng đã đính chính** (grep thô đếm cả bảng khác trùng tên cột):
  `min_stock_qty` **29** · `guarantee_type` **42** · chuỗi giá **34** — không phải 42/86/44.
  📌 Việc đã lỡ làm vào source thật TRƯỚC khi có §22, **chờ user quyết giữ hay gỡ**: 2 cờ trên màn
  Loại sản phẩm · 2 màn Dòng xe/Tải trọng xe · 6 màn danh mục Xe · Task C1.
  🟡 **CHECKPOINT 21/09/2026 cuối ngày — ĐỢT A + ĐỢT B XONG, 48/122 bước.** Nhánh
  `feat/p1-danh-muc-hang-hoa` (cả 2 repo), 9 commit, hai repo sạch, chưa merge về `gop_db`.
  BE đã chạy thật: `GET /products` (danh sách, 12 cột, 11 bộ lọc) · `GET /products/{id}` (chi tiết
  5 tab) · `GET /products/form-options` (14 danh mục, 13 query / 163 ms / 179 KB) ·
  `GET /products/option-search` · `GET /products/vehicle-options`. Entity `Product` + 17 model con.
  📐 **Số đo chốt:** danh sách 5 query cho cả 20 lẫn 100 dòng · chi tiết 22–27 query bất kể số dòng
  con · index `products_updated_at_id_index` đưa sắp xếp mặc định từ **119 ms → 0 ms**
  (rows 42.391 → 20, hết filesort).
  🐞 **4 bẫy im lặng bắt được, đã ghi vào docblock:** (1) **KHÔNG** `SoftDeletes` cho `products` dù
  bảng có `deleted_at` — 175 hàng hoá `status=1` vẫn còn `deleted_at`, bật trait là mất hút 175 mã;
  (2) quyền `Quản lý giá` **chỉ có ở guard `web`** nên `isCurrentEmployeeHasPermission` luôn false
  → gate giá vốn là **cổng chết**; phải đọc CHÉO GUARD qua `roles`/`employee_has_roles` (bảng dùng
  chung, 133 nhân viên đang giữ); (3) **KHÔNG** `morphedByMany()` cho `productables` — cột
  `productable_type` lưu nguyên văn class ERP, khai bằng class HRM là khớp 0 dòng và ghi ra dòng
  ERP không đọc được; (4) `tax_rates` **không** lọc theo `is_sales_tax`/`is_purchases_tax` —
  0/40 dòng bật cờ, lọc là ô chọn rỗng sạch.
  🚗 **Tab 6 "Phân loại xe"** (user chốt 21/09): đưa nguyên khối "Phụ tùng ô tô" của ERP sang,
  bỏ bắt buộc. BE `cf5c489a9`, mockup `3b1f98798` (đã đo DOM bằng Playwright: 6 tab, 3 select2,
  **0 phần tử bắt buộc**, lưới đủ 12 cột, footer không đè).
  🔴 **ĐANG CHỜ USER CHỐT 3 CÂU** (`design.md` §15d) trước khi code tiếp: (1) "Nhóm máy" trỏ vào
  bảng `groups` — **chính là danh mục Phase 5 đã chốt bỏ**, mà `products.group_id` trỏ tới ở cả
  45.890 dòng; (2) phạm vi danh mục xe chuyển sang HRM (4 bảng của màn hàng hoá hay cả 9 bảng
  `vehicle_*`); (3) cách hiển thị "Đời xe" — dữ liệu là bộ BA hàng hoá × Model xe × Đời xe. Thêm 1
  điểm cần xác nhận: 2 checkbox trên Tính chất hàng hoá **đảo lại** quyết định "tab hiện với mọi
  Tính chất".
  ⚠️ **ĐÍNH CHÍNH**: bản ghi trước nói *"Đời xe bỏ hẳn vì bảng `vehicle_lifes` không tồn tại"* là
  **SAI** (tra nhầm tên số nhiều). Bảng thật `vehicle_life` **61 dòng**, bảng nối
  `product_vehicle_model_has_life` **48.736 dòng / 91 hàng hoá**. Đã sửa `design.md` §15.
  **Mở 21/09/2026.** Mockup màn DANH SÁCH + màn TẠO/SỬA hàng hoá (user chốt: 2 màn là MỘT việc),
  rồi port sang HRM theo mockup. Khảo sát ERP xong → `man-danh-muc-hang-hoa/khao-sat.md`.
  ⚠️ Quy mô khác hẳn Phase 1: `products` 59 cột / 45.890 dòng, **171 bảng có FK trỏ vào nó**,
  controller 4.623 dòng, model 8.122 dòng, form 95KB × 2, 17 khối form, 29 cột danh sách.
  🔴 2 phát hiện đổi cục diện: (1) "Tính chất hàng hóa" bên ERP là **enum chuỗi cứng**
  `products.product_type`, không phải danh mục; "Loại hàng hóa" là cột JSON `product_cate`.
  (2) `products` **chưa có cột nào** trỏ tới cây phân loại Phase 0, còn `group_id` (nhóm cũ, thuộc
  nhóm BỎ ở Phase 5) thì 45.890/45.890 dòng đều có giá trị → Phase 2 phải thêm FK + **quy đổi
  45.890 hàng hoá** sang cây mới (Phase 0 đã ghi việc này là "ngoài phạm vi đợt đó").
  ✅ **21/09/2026 — user đã đưa tài liệu 6 tab** (lưu nguyên văn ở `man-danh-muc-hang-hoa/yeu-cau-khach.md`).
  Đã chốt **8 quyết định** (xem `man-danh-muc-hang-hoa/design.md`), nổi bật:
  · tab 5 + tab 6 "theo từng công ty" → **tách sang Phase 3**
  · `product_cate`, `product_type`, `group_id` → **không ánh xạ, để trống**; sửa `SearchController`
    bỏ 2 điều kiện lọc theo enum cũ (dòng `!= 'service_product'` vô điều kiện làm hàng hoá
    `product_type` trống **biến mất khỏi popup của 338 màn** — `NULL <> 'x'` cho ra NULL)
  · `can_retail` · `groups.rate_liquidation` · `groups.checksheet_id` → **bỏ hẳn**
  · quy chế hoa hồng theo tính chất hàng hoá → **chỉ tồn tại ở service đã chết**, bỏ qua
  · **Thông số cơ bản đổ theo Nhóm sản phẩm** (không phải Loại sản phẩm) → phải **nâng bảng nối
    `product_type_attributes` lên cấp `product_families`** và chuyển ô "Thuộc tính" sang màn Nhóm
    sản phẩm. Cả 3 bảng đang 0 dòng nên sửa bây giờ không mất dữ liệu.
  🎨 **Mockup đã dựng, CHỜ USER DUYỆT** — là TRANG NUXT THẬT (dữ liệu tĩnh), không phải HTML vẽ lại:
  `/master-data/mockup-hang-hoa` (danh sách) · `/master-data/mockup-hang-hoa/form` (5 tab).
  File `hrm-client/pages/master-data/mockup-hang-hoa/` — **xoá sau khi chốt**.
  Qua **5 vòng sửa** theo góp ý: gộp còn 5 tab · card **Đơn vị tính** ở tab 1 · tab **Giá bán** lồng
  2 tầng **Công ty → Đơn vị tính** (khuôn ERP `form.blade.php:969-1150`) · tab **Dữ liệu quản trị**
  cũng theo công ty · **Bảo hành + Hệ số công nghệ** chuyển vào đó · bổ sung **thao tác đầy đủ**
  (cột Hành động 6 thao tác, xoá hàng loạt, footer Sao chép/In tem/Lịch sử) · thêm lại cột
  **Giá công thức** (chỉ đọc).
  Đã kiểm Playwright mỗi vòng: 12 cột · 5 tab · **0 hàng lỗi bố cục**.
  🐞 Tự bắt 4 lỗi của mockup: **slot `V2BaseDataTable` phải là `#cell-<key>="{ item }"`** (viết kiểu
  Bootstrap-Vue là im lặng ra giá trị thô — đã lưu memory) · `sticky:'right'` không tồn tại · ô
  "Serial number" thêm nhầm (`products.serial_number` 0/45.890 dòng) · đo trang có **tab lồng** phải
  lấy con trực tiếp của `.tab-content` cấp 1.
  ➕ **Vòng 5-6:** icon cho 15 card (dùng slot `#title` sẵn có, **không sửa component dùng chung**;
  chỉ lấy icon đã xuất hiện thật trong repo để né bẫy 2 bản Remix Icon) · **"Đặc điểm" → CKEditor 5**
  (khớp `ck-editor` của ERP; chọn CKEditor 5 vì là chuẩn 25 màn, không dùng bản 4 dành cho mẫu in).
  📤 **BẢN HTML ĐỘC LẬP GỬI KHÁCH:** `man-danh-muc-hang-hoa/mockup-hang-hoa.html` (**3,1 MB**) —
  nháy đúp là mở, **không cần server/internet**, chuyển màn + chuyển tab lồng đều chạy.
  Script xuất lại: `e2e/xuat-mockup.js`. Đã kiểm trên đúng `file://`: **0 tài nguyên lỗi**.
  ✅ **Đã commit** `3863a9bc7` (mockup), không merge.
  🐞 Thêm 3 bẫy khi xuất HTML: Chromium mới không có phiên đăng nhập · `remixicon.css` có **2 khối
  `src:`** (thay 1 khối là icon thành ô vuông rỗng) · 5 font cục bộ `/_nuxt/assets/fonts/*` không
  tồn tại khi mở `file://`. ⚠️ **Đo bề rộng icon > 0 KHÔNG đủ** để kết luận icon đúng — phải so bề
  rộng font icon vs font thường (64px vs 46px) hoặc `document.fonts.check`.
  🔑 **Quyết định 13 (21/09):** user sẽ **chặn toàn bộ route tạo/sửa hàng hoá ERP** ⇒ bỏ được 4 mối
  lo (BB-7 rule required · đồng bộ validate · `code_2025`/`code_2020` · va chạm mã). Còn đúng một
  việc: **làm ERP đọc được hàng hoá thiếu `group_id` mà không nổ**.
  🔴 `->group->cột` xuất hiện **>100 chỗ, KHÔNG chỗ nào null-safe** → PHP 7.4 nổ
  `Trying to get property of non-object`. **~37 chỗ phải sửa** trên 10 file còn sống; nặng nhất
  **`SearchController` 11 chỗ** — callback DataTables chạy TỪNG DÒNG nên **một** hàng hoá thiếu nhóm
  làm **nổ cả popup** ở 338 màn (nặng hơn BB-6: không chỉ "biến mất" mà là **crash**).
  Kế hoạch + 8 bước kiểm: `man-danh-muc-hang-hoa/sua-erp-de-khong-loi.md`.
  🎯 **Quyết định 12 (21/09) — TIÊU CHÍ NGHIỆM THU ĐỔI:** user chốt *"chuyển hàng hoá trước, quản
  lý giá/duyệt giá/tính giá chuyển dần; mục tiêu quan trọng là ERP vẫn chạy ổn định"*.
  ⇒ Phase 2 nghiệm thu theo **"ERP không vỡ"**, không phải "màn HRM chạy được".
  Hợp đồng + 14 bước nghiệm thu: `man-danh-muc-hang-hoa/hop-dong-tuong-thich-erp.md` — **6 bất
  biến**, nặng nhất: **BB-1** sửa giá phải đi qua luồng duyệt (màn ERP **không ghi giá trực tiếp** —
  đường đó đã comment tắt; nhánh đang chạy theo cờ `$is_approve` tính từ `companies.is_new_company`
  / `is_new_brand` / `new_brand_ids`; **1/8 công ty đang bật**) · **BB-2** không có quyền
  `Quản lý giá` thì không đụng gì tới giá · **BB-6** `product_type` trống ⇒ hàng hoá mới **vô hình
  với 338 màn** → **phải sửa `SearchController` TRƯỚC khi bật màn HRM**.
  🔑 **Quyết định 11 (21/09):** luồng **Tính giá → HRM, tách thành Phase 7** (4 controller 1.160
  dòng · 3 model 2.271 · 18 view 2.413 · 39 route) · **lịch sử dùng `catalog_histories` của HRM**,
  không ghi `product_histories` · **BỎ `product_versions`** (nó chỉ là cái nhóm thay đổi của một lần
  lưu — `catalog_histories` đã gom sẵn; giữ 113.768 dòng cũ, chỉ ngừng ghi).
  🔑 **Quyết định 10 (21/09):** *"Toàn bộ luồng ghi hàng hoá chuyển sang HRM. ERP chỉ dùng, không
  ghi nữa."* → `man-danh-muc-hang-hoa/phan-tich-song-song-erp-hrm.md`.
  Phạm vi thật: **16 nơi** ERP đang ghi vào bảng hàng hoá (không phải 3) — gồm **3 job nền** dễ sót
  vì chạy ngoài request. 🔴 Mâu thuẫn cần chốt: **luồng Tính giá `PriceCalculate`** đang GHI giá vào
  hàng hoá (3.120 phiếu, mới nhất 14/09/2026) nhưng thuộc Mua hàng — chuyển hay là ngoại lệ?
  Rủi ro **KHÔNG tự biến mất** khi ERP hết ghi: `product_histories` (319.303 dòng) +
  `product_versions` (113.768) do ERP ghi **rải rác trong controller, không qua observer** → HRM
  không port là lịch sử đứt im lặng.
  ✅ Sửa nhận định sai: `Modules/Finance` của HRM là **Tài chính**, KHÔNG phải kho (kho vẫn ở ERP);
  Finance chỉ ĐỌC hàng hoá, **0 chỗ ghi**.
  🐞 Mockup đang vẽ mã `TP.0012345` — **sai khuôn thật** (`CH-RRI32`, `HN-90915-YZZE1:01`), phải sửa.
  🔄 **Quyết định 14 (21/09):** ĐẢO NGƯỢC 8c — **thuộc tính nối lên LOẠI SẢN PHẨM**, giữ nguyên
  `product_type_attributes` của Phase 0 (bỏ được 2 migration + việc chuyển ô giữa 2 màn; endpoint
  thành `attributes-by-type`). Và **HOÃN lịch sử hàng hoá** khỏi Phase 2 — lịch sử bị đổi ở **nhiều
  luồng** (màn hàng hoá · duyệt giá · Tính giá · duyệt hàng tạm), `product_histories` 319.303 dòng
  do **8 file / 26 chỗ** ghi, không đơn giản như danh mục HRM. ⚠️ Trong lúc chờ: sửa hàng hoá từ HRM
  **không để lại vết ở đâu cả**.
  📋 **PLAN THỰC THI đã viết** (21/09) — user chốt *"chuyển đổi hàng hoá trước, các vấn đề note lại
  sẽ brainstorm sau"*. **20 task / 125 bước**, 6 đợt:
  **A** nền+CSDL (nhánh · 2 cột `products` · nâng bảng nối lên Nhóm sản phẩm · gỡ `can_retail` ·
  4 quyền 1612-1615) · **B** BE đọc (Entity · `form-options` gom 13 danh mục · list + detail có gate
  giá vốn) · **C** BE ghi (sinh mã + retry · tạo · **sửa qua luồng duyệt giá** · 2 endpoint phụ ·
  lịch sử `catalog_histories`) · **D** FE 4 task (chuyển mockup thành màn thật) · **E** làm ERP không
  lỗi (`SearchController` 11 chỗ + `Product.php` + 9 file) · **F** Excel + **nghiệm thu 14 bước**.
  ⚠️ **Task A0 cần user chốt trước:** mở nhánh Phase 2 từ `gop_db` (sau khi merge Phase 1) hay từ
  `feat/p1-danh-muc-hang-hoa` — Phase 2 **phụ thuộc Phase 1** vì form dùng 11 danh mục đó.
  📄 **Spec kỹ thuật đã viết** (21/09):
  `docs/superpowers/specs/gop-db/2026-09-21-man-danh-muc-hang-hoa-design.md` — 2 cột mới trên
  `products` (`product_type_id`, `product_characteristic_id`, **nullable**, **không khai FK** vì 171
  bảng tham chiếu) · **nâng `product_type_attributes` → `product_family_attributes`** (làm sớm vì cả
  3 bảng đang 0 dòng, để lâu phải di trú) · gỡ `can_retail` · 13 endpoint + `GET /form-options` gom
  11 danh mục về 1 request · validate · **4 quyền id 1612-1615** · hiệu năng · 3 việc treo · cách kiểm.
  Đã tự soát: 9/9 số liệu + 5/5 đường dẫn file trong spec khớp thực tế.
  ⏳ **Chờ khách chốt 3 việc:** cách tính **"Giá công thức"** (đường dữ liệu đứt từ 2020, không nơi
  nào trong ERP tính ra nó) · việc **bỏ 2 điều kiện lọc** trong `SearchController` (nới lỏng hành vi
  đang chạy: 30 hàng dịch vụ lọt vào popup của 338 màn, báo giá dịch vụ chọn được 45.890 thay vì
  12.426) · **"Phụ kiện tiêu chuẩn"** có đổi sang CKEditor như "Đặc điểm" không (ERP cũng dùng
  `ck-editor` cho ô này).
  💰 **Khảo sát ĐVT ↔ Giá bán (21/09)** → `man-danh-muc-hang-hoa/khao-sat-don-vi-tinh-gia-ban.md`.
  User chốt: **giữ nguyên toàn bộ logic quản lý giá, chỉ BỎ đồng bộ CRM**.
  ERP vốn ĐÃ có giá theo ĐVT *và* theo thời gian — 3 tầng: `product_units` (46.560) →
  `product_unit_prices` (264.646 = 46.560 × 6 loại giá) → `product_expected_prices` (95.266,
  `effect_date`, 2.495 dòng còn ở tương lai) + luồng **duyệt giá** bằng cột `*_wait_approve`.
  Phần chết KHÔNG port: bảng `product_prices` (dừng 05/02/2021, không có `unit_id`) và cột
  **Giá công thức** (BE không trả → luôn rỗng; đã gỡ khỏi mockup).
  ⚫ **Bỏ đồng bộ CRM nhánh hàng hoá** — đã ngừng từ 08/10/2025, `MATE_API_USE_CRM` không khai
  trong `.env`. ⚠️ **Nhánh nhân sự VẪN SỐNG** (`Employee`/`EmployeeInfo` mới nhất 14/09/2026,
  `Department`, `Part`, `Company`) — không gỡ nhầm. 🔑 8 model trong nhánh hàng hoá chính là các
  danh mục đã port ở **Phase 1** → đồng bộ CRM vốn đã bị bỏ qua từ đó; quyết định này khép lỗ hổng.
  📌 **Việc note để xử lý sau:** quy đổi 45.890 hàng hoá sang cây mới · thay các chỗ lọc sang danh
  mục mới (10 chỗ cơ học + 12 chỗ nhánh cứng) · 176 view · 3 cờ nghiệp vụ thay `product_type`
  (hàng hoá làm dịch vụ / báo giá dịch vụ / thiết bị của khách hàng) · xoá cột.
  Trạng thái: 🟢 **PHASE 1 CODE XONG 20/09/2026 — 11/11 màn**, 15/15 task, chờ user nghiệm thu.
  Nhánh `feat/p1-danh-muc-hang-hoa` (cả 2 repo): hrm-api 13 commit, hrm-client 11 commit.
  ⚠️ **CẦN CHERRY-PICK `221cda7b2` VỀ `gop_db` NGAY**: `app/Services/CatalogHistoryService.php`
  trên chính `origin/gop_db` đang **hỏng cú pháp** (vết merge nhánh Phòng họp + #11421, thiếu
  `]],` ở mục `meeting_room_settings`) -> MỌI thao tác ghi lịch sử danh mục đều fatal, ảnh hưởng
  6 màn #11421 + 2 màn Phòng họp + 18 màn danh mục cũ. Bộ test #11421 không bắt được vì tạo bản
  ghi bằng `Model::create()` trực tiếp, không qua service.
  11 màn: xuất xứ 113 · đơn vị thuộc tính 103 · model 39.796 · đơn vị tính 145 · thuộc tính 446 ·
  thương hiệu 1.250 · hãng sản xuất 1.071 · code đặt hàng 8.664 · file đính kèm 8 · mã màu 0 ·
  thuế suất 40. Nền `BaseCatalog*` bị đụng 2 lần, cả 2 lần `ProductClassificationCatalogTest` vẫn
  **OK (11 tests, 21 assertions)**; ô chọn của màn Loại sản phẩm vẫn đủ 444 thuộc tính + 40 thuế suất.
  🐞 **6 lỗi IM LẶNG bắt được khi làm** (test xanh không bắt được, phần lớn chỉ lộ khi mở trình
  duyệt / gọi API thật): cú pháp `CatalogHistoryService` · `LogsCatalogHistory` hard-code
  `status === 2` nên bản ghi ERP khoá bị ghi nhãn `unlock` · `entity-type="origins"` sót ở 4 màn
  copy · lệch tên component làm popup màn Thuộc tính không mở · rule mã ghi cứng `unique:brands`
  ở 3 màn (đã tạo thật 3 dòng trùng mã rồi mới lộ) · `OrderCodeService` thiếu `parentConfig()` nên
  validate import báo hợp lệ mà ghi xuống nổ NOT NULL.
  Kiểm chứng cuối: **11/11 bảng khớp chính xác số dòng mốc ban đầu, 0 bản ghi rác**; 74 mục trong
  `CatalogHistoryService::TABLES` và `ExportColumnRegistry`; 22/22 quyền 1590-1611; khoá cấu hình
  không trùng nhau lẫn không trùng 6 màn Phase 0; grep tự kiểm skill `erp-to-hrm-screen` sạch;
  gate quyền kiểm cả 2 chiều (403 khi thu hồi).
  🧪 **Bộ e2e Phase 1 (21/09)**: `e2e/tests/master-data/product-catalog-common.api.spec.ts`
  **77 ca (11 màn × 7) — 77 passed** + `product-catalog-ui.spec.ts` **18 ca — 18 passed**.
  Chạy: Node 20 + `--project=api|chromium --no-deps --workers=1`. ⚠️ `HRM/e2e` không trong git.
  🐞 Bộ UI bắt thêm **3 lỗi FORM** mà test API không thấy: modal Thương hiệu + Hãng sản xuất
  **thiếu hẳn ô Công ty**; cả 4 màn có mã dùng `V2BaseCodeInput` prefix cứng `CSKD.` (mâu thuẫn
  rule BE vì mã ERP là chuỗi tự do); và 4 màn đó hiện tooltip của "chính sách kinh doanh".
  Đã vá ở `4ff39a185`.
  ⚠️ Bẫy Playwright mất 7 lượt mới ra: `hasText: /^Lưu$/` khớp 0 phần tử — regex KHÔNG được chuẩn
  hoá khoảng trắng và tên nút còn dính glyph icon; phải lọc bằng CHUỖI rồi loại "Lưu & Tiếp tục".
  Dữ liệu sau khi chạy e2e: 11/11 bảng y hệt trước, 0 bản ghi rác.
  ⚠️ DB local đã đụng: `permissions` 1.710→1.744 · `role_has_permissions` 16.654→16.688 (cấp 34
  quyền cho role #18) · hãng #394 hoàn nguyên đủ trường nhưng `updated_by/updated_at` mang dấu vết
  lần sửa thử. 61 migration vẫn cố ý chưa chạy.
  ✅ **21/09 — ĐÃ COMMIT toàn bộ, CHƯA merge** (user chốt chỉ commit ở nhánh hiện tại):
  `hrm-api` `19027c245` · `hrm-client` `810d2e089` + `371d63a5a`. Hai repo sạch; nhánh vượt
  `gop_db` local 16/15 commit. `php -l` sạch, diff không phình do CRLF.
  ✅ **`221cda7b2` KHỎI cherry-pick**: `origin/gop_db` đã có bản vá y hệt ở `68ecde36e "fix bug"`
  (cùng hash nội dung `1a05f29eb..277787f3b`) → merge lúc nào cũng sạch.
  ⚠️ **`origin/gop_db` đã đi trước**: +3 commit (api), +6 commit (client — **119 file**: migrate
  SmartFilterPanel các màn Finance, đổi URL `regulation-config`). Khi merge phải `pull` trước và
  **chạy lại e2e** vì bộ lọc dùng chung vừa bị đụng.
  ⚠️ **Bộ e2e KHÔNG nằm trong git** — 77 ca API + 18 ca UI ở `HRM/e2e/` chỉ có trên máy.
  🔁 **Cập nhật 21/09 (chiều)** — user chốt **bỏ ô Công ty** ở Thương hiệu / Hãng sản xuất, máy chủ
  tự gán `company_id` theo NGƯỜI TẠO (đường SỬA không đụng vào). Đảo ngược điểm 1 của 3 lỗi form ở
  trên. Cùng lúc dọn **bố cục 6/11 màn** cho mỗi hàng đủ 12 cột (Đơn vị tính đang cộng ra 15 → rớt
  dòng), và vá **1 gate quyền chết im lặng**: màn Loại file đính kèm khai FE
  `'Quản lý danh mục LOẠI file đính kèm'` lệch seeder `'Quản lý danh mục file đính kèm'` → mất sạch
  Tạo mới/Sửa/Xoá/Khoá mà console sạch và 77 ca API vẫn xanh. Thêm 11 ca e2e đo bố cục popup (cũng
  là chốt chặn cho gate quyền: không bấm được "Tạo mới" thì ca đỏ). **Chưa commit** — 4 file
  `hrm-api`, 7 file `hrm-client`.
  🔧 **Môi trường đã chuẩn bị (20/09):** chạy chọn lọc 12 migration `Modules/MasterData` (7 bảng
  Phase 0 trước đó KHÔNG tồn tại trên DB local) + chèn tay 12 quyền 1574-1585 (1.710 → 1.722).
  Bộ test Phase 0 từ **11 ERROR → OK (11 tests, 21 assertions)** = mốc gốc để so sau khi sửa nền.
  ⚠️ DB local còn **61 migration pending** — CỐ Ý không chạy (có `drop_hrm_customer_tables` và
  3 migration `backfill_created_by...`). Cần rà riêng trước khi deploy.
  Dựng **11 màn danh mục** bên HRM trên ĐÚNG 11 bảng ERP đang chạy (model 39.796 · code đặt hàng
  8.664 · đơn vị tính 145 · thuộc tính 446 · đơn vị thuộc tính 103 · thương hiệu 1.250 · hãng sản
  xuất 1.071 · xuất xứ 113 · file đính kèm 8 · mã màu **0** · thuế suất 40).
  **KHÔNG migration bảng mới** — DB đã gộp, HRM và ERP dùng chung y hệt một bảng; chỉ 22 quyền mới
  (guard `api`, id 1590-1611, group 'Danh mục hàng hóa').
  8 quyết định user chốt: giữ trạng thái **0/1** của ERP (HRM tự quy đổi, chuẩn HRM là 1/2) ·
  2 quyền/màn · hãng sản xuất **chỉ CRUD** (3 màn con KPI ở lại ERP) · **giữ nguyên màn ERP cũ**,
  không đụng repo ERP · có Lịch sử đủ 2 nơi · cả 11 màn có Import + Xuất Excel · **mở rộng nền
  `BaseCatalog*` của Phase 0** thay vì dựng nền thứ hai (sửa 5 chỗ trong 4 file) · hãng sản xuất
  **KHÔNG** ghi đè `company_id` sang `products`.
  ⚠️ **Phát hiện nặng nhất:** `ManufacturesController@update` của ERP (dòng 271-276) mỗi lần Lưu
  hãng ghi lại `company_id` cho MỌI hàng hoá của hãng — hãng #394 = **4.514 dòng**, và **367 hàng
  hoá** đang lệch sẵn → port nguyên là âm thầm đổi công ty 367 dòng đó. Đã chốt KHÔNG port.
  ⚠️ Màn Thuộc tính **bỏ trường "Nhóm hàng hoá"** (pivot `attribute_groups` 2.434 dòng trỏ bảng
  `groups` nằm trong nhóm BỎ); vai trò đó Phase 0 đã thay bằng `product_type_attributes`.
  ⚠️ `tax_rates.created_by/updated_by` là **varchar** (giá trị thật vẫn là id) → ép kiểu khi join.
  ⚠️ 8/11 bộ quyền guard `web` của ERP đang **dùng chung** với nhóm "Hàng hoá có sẵn" (vẫn ở ERP)
  → tuyệt đối không đổi tên, không xoá.
  3 đợt: (1) sửa nền + xuất xứ/đơn vị thuộc tính/model — chốt chặn chứng minh không vỡ Phase 0 ·
  (2) đơn vị tính/thuộc tính/thương hiệu/hãng SX → rồi code đặt hàng (`barcodes.manufacture_id`
  NOT NULL) · (3) file đính kèm/mã màu/thuế suất.
  Khảo sát: `.plans/gop-db/quan-ly-hang-hoa/chuyen-danh-muc-lien-quan/khao-sat.md`
  Spec: docs/superpowers/specs/gop-db/2026-09-20-chuyen-danh-muc-lien-quan-design.md

- finance-borrow-extend-request → @namdangit → .plans/gop-db/finance-borrow-extend-request/plan.md
  Trạng thái: 🟢 **XONG 9/9 phase + nghiệm thu trình duyệt (24/09). CHƯA commit — chờ user chốt.**
  Nhánh `feat/finance-borrow-extend-request` ở CẢ 2 repo (tách từ `origin/gop_db`).
  Màn ERP `borrowExtendRequest` — 1 action, 2 preset (`?type=all` / `?type=for-approve`); route
  `forAccounting` là route chết, không port. BE: entity + history + notify + 12 route + 2 bản in + 1
  migration bảng MỚI `borrow_extend_request_history`. FE: danh sách + tạo + chi tiết/duyệt + 2 popup.
  E2E tầng service 48/48 đạt (rollback sạch).
  ⚠️ GOTCHA: mã trạng thái 3/4/5 **KHÁC NGHĨA** với màn sinh đôi `prepick-extend-requests`
  (3 = Không duyệt / 4 = Chờ TP / 5 = Chờ BGĐ, bên hàng giữ là Đang tạo / Chờ BGĐ / Chờ TP).
  ⚠️ GOTCHA: **KHÔNG tạo quyền mới** — 6 quyền đã có; `due_configs` id=25 cũng có sẵn.
  ⚠️ 11 lỗi ERP đã vá bên HRM (design.md mục 9), trong đó **#6 là LỖ PHÂN QUYỀN**: vào URL trần
  (không `?type=`) thì người không có quyền xem vẫn thấy toàn bộ 1.210 phiếu của công ty (đúng ra 18).
  Tóm tắt: `.plans/gop-db/finance-borrow-extend-request/design.md`

- finance-borrow-stock-list → @namdangit → .plans/gop-db/finance-borrow-stock-list/plan.md
  Trạng thái: 🟢 **XONG — user xác nhận dữ liệu 2 cổng đã khớp trên dev (24/09).**
  Lỗi: màn "Hàng sắp hết hạn mượn" port NHẦM biến thể. ERP có 2 màn ở 2 phân hệ dùng chung
  truy vấn — `expiringBorrow` (Thông báo, bó `created_by=mình`) và `accountingExpiringBorrow`
  (Kế toán kho → Mượn hàng, không bó người). Mục menu HRM ứng với bản KẾ TOÁN mà lại làm bản
  cá nhân ⇒ **74 → 6 phiếu**. Đã bỏ `created_by` khỏi `applyExpiringWindow()`, đo lại 74 ✓.
  Nhánh `feat/finance-borrow-stock-list` ở CẢ 2 repo. Verify bắt được 2 lỗi đã sửa: khoá
  `code` của dòng con trùng `column.key` của dòng cha (bảng tự điền mã hàng sang cột Yêu
  cầu) · deep watcher Vue 2 đưa newVal/oldVal cùng object nên bộ lọc không tải lại bảng.
  2 màn báo cáo CHỈ ĐỌC port từ ERP: `Danh sách hàng mượn` (`warehouseInfo.borrowIndex`) và
  `Hàng sắp hết hạn mượn` (`warehouseInfo.expiringBorrow`). Bảng 2 tầng: phiếu mượn → mặt hàng.
  Nguồn là `product_export_requests` (type=3, borrow_status=2, còn nợ) — KHÔNG bảng mới, KHÔNG migration.
  User chốt: siết quyền theo cấp (ERP không kiểm gì) · dòng mở rộng ▸ thay `rowspan` ·
  bỏ 2 biến thể Kế toán kho.
  ⚠️ GOTCHA: **KHÔNG tạo quyền mới** — 3 quyền `Xem phiếu hàng mượn theo …` đã có
  (`web` 100890-892 / `api` 1565-1567), 3 màn hàng mượn khác đang dùng.
  ⚠️ GOTCHA: đừng nhầm `BorrowStockService` (tồn đang treo ở luồng khác, ĐÃ CÓ) với
  `BorrowStockReportService` (báo cáo, sắp viết) — y như cặp `PrepickStockService` / `…ReportService`.
  Khuôn copy: cặp màn song sinh bên hàng giữ (`finance-prepick-stock-list` + `finance-prepick-expiring`).
  ⚠️ GOTCHA: **lỗi ERP** — ô lọc Kho đổ dropdown từ `accounting_warehouses` nhưng query lọc
  `warehouses`; id trùng nhau nhưng là kho KHÁC ⇒ ERP chọn kho này lọc ra kho kia. Bản HRM
  lấy đúng `warehouses` và chỉ kho đang có phiếu mượn (7 thay vì 55).
  ⚠️ **ĐÃ BƠM DỮ LIỆU DEMO VÀO DB LOCAL** (user cho phép 23/09): 6 phiếu đổi `created_by`→13
  và `return_date` để test đủ 3 badge + màn Sắp hết hạn. Sao lưu ở bảng
  `_bak_borrow_test_20260923`, khôi phục bằng
  `.plans/gop-db/finance-borrow-stock-list/khoi-phuc-du-lieu-test.sql`.
  **Phải khôi phục trước khi chạy harness đối chiếu quyền HRM vs ERP.**
  Tóm tắt: `.plans/gop-db/finance-borrow-stock-list/design.md`

- product-import-form-rework → @namdangit → .plans/gop-db/product-import-form-rework/plan.md
  Trạng thái: 🟢 **Cụm 1 ĐÃ NGHIỆM THU — CỤM 2 (2,15,99) + CỤM 3 (11,3,9,14) ĐÃ VERIFY XONG, chờ user nghiệm thu (08/10/2026)**.
  → TOÀN BỘ 8 loại tạo tay (2,3,4,9,11,14,15,99) đã code + verify. Cụm 3 (08/10): BE loại 11 money
  Option A dựng server-side từ `order_import_request_products` (dry-run PIR 12193/12228 total/pickup/ledger
  khớp); 9 ledger CÂN; 3/14 Other no-op. **Fix 1 lỗi thật qua Playwright**: loại 14 (Nhập gửi) có cột
  "Hạn gửi" trong config nhưng thiếu `<th>`/`<td>` (colspan lệch) + cờ bị gate nhầm theo giá vốn →
  thêm `V2BaseDatePicker` + un-gate (ngày hẹn giữ, ERP chỉ gate `type==14`) + wire `expire_prepick_date`
  (FE row/edit/payload; BE 2 request `nullable|date|after:today` + Resource prefill Y-m-d). Playwright
  PYCNH-12226 xác nhận cột render đúng, không runtime error. CHƯA commit/push (chờ user yêu cầu).
  User đã trao TOÀN QUYỀN tự làm + tự verify (không gate duyệt từng cụm). Cụm 1 gồm khung động +
  loại 4 + 3 phát hiện lệch cấu trúc (tab Phân bổ chi phí · 3 cột NCC/Ghi chú/File · GỠ dòng gợi ý
  hạch toán) đều đã verify live PNH-12343 và được user nghiệm thu. CHƯA commit/push (chờ user yêu cầu).
  Đã hoàn tất Cụm 1:
  `importTypeConfig.js` (8 loại, chỉ 4 `supported:true`) + `ProductImportForm.vue` reworked (tab/cột/
  tiêu đề/gợi ý hạch toán ĐỘNG theo loại; nút đổi phiếu nguồn create-only; V2Footer+V2Base; số quốc tế;
  Duyệt+confirm popup; redirect danh sách). 2 fix session này: (1) supplier_price edit-mapping (màn Sửa
  khớp màn Tạo), (2) migration `companies.consignment_warehouse_ids` (endpoint accounting-warehouses
  hết 500). Dọn em-dash ô rỗng ở form + 2 modal. Verify 6 bước §7 PASS trên 127.0.0.1:3000. CHƯA commit/push.
  Rà soát & sửa form Tạo/Sửa **Phiếu nhập hàng** (`pages/finance/product-imports/`) đã port ERP→HRM.
  Yêu cầu user: ô chọn PNK **đổi được**; trường/tab/cột/dòng hạch toán **động theo loại nhập hàng**;
  giống ERP về nghiệp vụ nhưng dựng bằng component HRM (Hướng A); danh mục kho kế toán lấy **không
  cần quyền** (endpoint đã ungated sẵn trên gop_db — còn lỗi là do DATA). Phạm vi = **8 loại tạo tay**
  (2,3,4,9,11,14,15,99). Chia 3 cụm, verify từng cụm:
  **Cụm 1** khung động + loại 4 (✅ xong) · **Cụm 2** loại 2,15,99 (✅ verify xong) · **Cụm 3** loại 11,3,9,14 (chưa mở).
  **Cụm 2 (08/10/2026):** BE đã có SẴN trọn bộ (gate `update()` 2/15/99; builder chung; `resolveAccountingService`
  2/15→DomesticPurchase, 99→Other; VAT per-line 2/15) — session này chỉ xác minh + verify live, KHÔNG sửa code BE.
  Verify 127.0.0.1:3000: **Loại 2** nguồn PYCNH-12183 → PNH-12345 (type 2, status 3 nháp, is_import_direct=1,
  company 1, warehouse_id=NULL): POST 200, 1 dòng chi tiết + 1 dòng `product_import_detail_accountings` (kho 29
  "Hà Nội - Nhập xuất thẳng", qty 2), **0 dòng journal** (nháp); mở lại /edit reload đúng (loại/kho/SL 2 (2/2)).
  **Loại 15** "Nhập hàng mua trong nước (TỰ DO + HÃNG)": draft PNH-12344 (status 3) 0 journal; PI 12294 (đã duyệt)
  7 dòng journal. **Loại 99** "Nhập hàng khác": render biến thể C đủ cột (Giá bán/Thành tiền bán/Giảm giá/Đơn giá
  sau giảm/Thành tiền sau giảm/VAT/Tiền VAT/Thành tiền sau VAT) khớp ERP `form.blade` 825-841 verbatim;
  `OtherProductImportAccountingService::build()`=[] (no-op tạo-tay). Loại 99 render-only (mọi nguồn đường-B là cty 4).
  Nhãn label 3 loại lấy đúng ERP, không bịa. CHƯA commit/push (chờ user yêu cầu).
  Bước tiếp: user nghiệm thu Cụm 2 → mở Cụm 3 (loại 11,3,9,14).
  **②b — ghi hàng giữ + arrived/arriving khi HOÀN THÀNH phiếu nhập loại 2/15 (CODE XONG + dry-run PASS 09/10/2026):**
  `ProductImport::updateWarehouse()` thêm khối loại 15 (giữ hàng cả 2 pool: đường A prepick guard type∈{1,3} /
  đường B direct_detail + effect-2 arrived+=/arriving-=/osp qty-= + promo) và khối loại 2 (CHỈ giữ hàng, KHÔNG
  effect-2 — y ERP comment out) + 7 helper raw-DB. Nới `PrepickStockService::addLot()` THÊM (objectableType/Id
  optional, null = hành vi cũ). Polymorphic P2.1: objectable_type=`App\Model\Warehouse\ProductImportDetailCustomer`.
  `php -l` sạch 2 file. **Dry-run live-code (transaction+ROLLBACK, 0 ghi prod)** trên phiếu 12254(đường A, 5 lô)/
  12290(đường B)/12344(promo)/12238(loại 2): compiled `updateWarehouse()` chạy không exception, delta đúng ERP,
  objectable khớp. Wiring: `handleCompleted()` (ProductImportService) → `updateWarehouse()` khi status=DA_HOAN_THANH.
  NGUYÊN TẮC: "② ghi y ERP" = ghi `arriving_qty` giống hệt ERP; fix invariant-drift (GREATEST(0,Σprogress−arrived))
  là TASK RIÊNG tương lai, KHÔNG thuộc ②b. KHÔNG backfill (phiếu đã hoàn thành là ERP tạo, đã có data). CHƯA commit/push.
  Còn lại: user nghiệm thu UI + regression màn "Phiếu xuất giữ". ③ loại 11 foreign deferred.

- ycxh-xuat-thuc-hien-hop-dong-type19 → @namdangit → .plans/gop-db/ycxh-xuat-thuc-hien-hop-dong-type19/plan.md
  Trạng thái: 🟢 **XONG code Phase 1–5 + Phase 6 nâng cấp popup chọn HĐ (13/10/2026). Chưa commit, chưa push.**
  **Phase 6 (13/10/2026):** nâng cấp popup "Chọn hợp đồng / đơn hàng" cho giống ERP + sửa lỗi "chỉ 20 dòng".
  BE `emplementContracts()` viết lại: validate contract_type/code/customer/page/per_page/sort_by/sort_desc,
  join `employees`→`employee_infos` lấy tên người duyệt, whitelist sort, **phân trang server-side**
  (`fromSub + count + forPage`), thêm `type_name`/`object_type`/`object_id` + helper `emplementTypeName`.
  FE `EmplementContractSearchModal.vue` viết lại theo `V2BaseDataTable`: **8 cột** (STT, Ngày lập, Loại HĐ,
  Số HĐ, Khách hàng, Tổng thanh toán, Ngày duyệt, Người duyệt), **link cột số HĐ** (firm→ERP tab mới,
  wr→HRM nội bộ qua `contract-link.js`), **sort từng cột**, **phân trang** 10/20/50/100. Verify Playwright
  (DNS Admin): total **19.720** (last_page 1972) — sửa xong lỗi 20-vs-16582; sort total tăng dần OK; lọc
  firm-8 OK; link firm→:8001 / wr nội bộ OK; tiền en-US. Quyết định: 1a reuse contract-link.js, 2-text lọc
  customer_name LIKE, 3-snapshot cột KH snapshot (user "ok" 13/10).
  Verify Phase 5 end-to-end trên `erp_new`: nguồn **wr** phiếu 41534 → `WrServiceContract`; nguồn **firm** phiếu
  41535 → `FirmContract`, code snapshot + MST đúng; picker union firm+wr KHÔNG lọc công ty; round-trip
  sửa (wr) hiện đúng locked label + snapshot KH + dòng hàng. Chi tiết checkpoint trong plan.md.
  Màn HRM Tạo YCXH: loại 19 "Xuất thực hiện hợp đồng" hiện trong dropdown nhưng chưa có ô chọn HĐ,
  chưa có bảng hàng, và `store()` chặn 422 (`CREATABLE_TYPE_IDS` thiếu 19). Port tiếp từ đợt loại 14.
  **Hướng:** nguồn chọn HĐ = UNION ERP `firm_contracts`[type 1,4,8; status 3,6,7,8,9,10; is_zt null] +
  `wr_service_contracts`[type 1; status 3,4,6], **KHÔNG lọc công ty** (user chốt "cứ theo erp trước");
  thay scaffold `hrm_contracts` bằng union (user chốt "đúng rồi làm theo erp"); loại 19 **nhập tay
  dòng hàng**, HĐ chỉ cho KH+địa chỉ+tham chiếu. BE: mở CREATABLE 19 + endpoint union + sửa
  rulesForType/createManual resolve model động (FirmContract/WrServiceContract). FE: khối chọn HĐ
  + modal union + giữ bảng nhập tay.

- config-per-company → @namdangit → .plans/gop-db/config-per-company/plan.md
  Trạng thái: 🟢 **XONG code Phase 1–3 (06/10/2026). Chưa commit, chưa push. Chờ user test thực tế.**
  DB gộp lưu `configs` **1 dòng/công ty** nhưng nhiều hàm port từ ERP vẫn đọc global
  (`->first()`/`->value()`/`orderBy('id')->value()`) → luôn trả dòng công ty 1; đổi cấu hình công ty
  khác vô tác dụng (phát hiện khi điều tra `debt_calculation_date` công ty 9 — công ty 9 CHƯA khai
  tồn đầu kỳ nên chưa hạch toán sai, nhưng bug sẽ cắn khi khai).
  **Sửa:** thêm helper `app/Support/CompanyConfig.php` (`value`/`row`/`currentCompanyId`, null-safe
  PHP 7.4, KHÔNG fallback dòng đầu → trả null/0); chuyển **7 điểm đọc global** (5 file) sang
  per-company theo **công ty người đăng nhập** — `DeclareDebtPostingService`,
  `BorrowExtendRequestService` (×2), `PrepickConfigService` (×2), `ProductPrepickRequestService`.
  Ngoại lệ **`ContractSupportAccountingService`** (`tndn`) đọc theo **công ty của HỢP ĐỒNG**
  (`$contract->company_id`) — kế toán cty A mở HĐ cty B phải lấy thuế cty B (user chốt).
  `RegulationConfigService` đã per-company sẵn → không đụng. `php -l` + grep sạch (global còn lại chỉ
  ở 5 file test MasterData). Bước tiếp: user test công ty 9 khai tồn đầu kỳ ra ngày 2026-10-01.

- ycxh-xuat-ban-hang-type14 → @namdangit → .plans/gop-db/ycxh-xuat-ban-hang-type14/plan.md
  Trạng thái: 🟢 **XONG luồng tạo + Phase 4 bút toán loại 14 (21/10/2026). GIỮ LOCAL, chưa push.**
  Màn HRM *Tạo yêu cầu xuất hàng* (Redmine "Validate khi lưu nháp"). 2 việc gốc đã xong:
  (1) Lưu nháp = chỉ cần chọn "Loại yêu cầu" cho mọi loại; (2) luồng tạo thật loại 14 "Xuất bán hàng"
  (nguồn `firm_contracts`/HĐ hãng) — đã code + Playwright-verify (session trước).
  **Phase 4 — BÚT TOÁN + GHI NGƯỢC loại 14** (theo dõi ở `.plans/product-export-request-full-types/plan.md`
  mục P4-ACCOUNTING; SDD ledger `hrm-api/.superpowers/sdd/2026-10-21-pxk-phase4-type14-posting/`):
  port ĐỦ 8 cụm bút toán loại 14 (giá vốn Có **1561**) + ghi ngược exported_qty 3 tầng về HĐ hãng
  (resolve theo ROW + rơi legacy khi id treo + bridge 1 dòng + need_repair 0/1, 2 wire path A/B) +
  sửa bug ẩn contractMeta loại 15. SDD full cycle T1-T5 + final review opus (raise 1 load-bearing L1
  ghi-ngược-theo-ID) + fix L1 bám ERP `ProductExport.php:1739-1761` + scoped re-review **APPROVED**.
  Commit local `develop` (hrm-api): chain 7 commit, HEAD `56dc7cbdd`, GIỮ LOCAL chờ user push.
  **Chờ user chốt**: (a) YCXH loại 15 có cần tự về status 5 không (hiện KHÔNG — lệch quan sát);
  (b) phase kế: nhập/xuất lại, điều chuyển 5/6/7, ghép 9/tách 10, đóng gói, in biên bản, loại 15 Path B.
  Spec: `docs/superpowers/specs/gop-db/2026-10-05-ycxh-xuat-ban-hang-type14-design.md` +
  `docs/superpowers/specs/2026-10-21-pxk-phase4-type14-posting-design.md`.

- user-profile-performance → @cuong61n → .plans/gop-db/user-profile-performance/plan.md
  Trạng thái: 🟡 **Mới lên plan (22/09/2026), chưa code.** Chờ user chốt phạm vi Phase 2–3.
  Giảm tải API `user-profile` (1,45 MB · 0,5–0,7 s CPU · 37 query, chạy ở mọi lần tải trang).
  Đã đo: departments 442 KB (86% là 2 quan hệ lồng) · permissions trả TRÙNG 2 lần 199 KB ·
  employees 258 KB. Không tách endpoint lazy vì `state.departments` dùng ở 119 file.
  Hạ tầng đã sửa cùng ngày (ngoài repo): bật `gzip_types` cho nginx server dev → payload −91%;
  `pm.max_children` 5 → 12. Chi tiết: `.plans/gop-db/user-profile-performance/design.md`.

- quy-hoach-lai-menu-phan-he → @junfoke → .plans/gop-db/quy-hoach-lai-menu-phan-he/plan.md
  Trạng thái: **CODE DONE CẢ 5 NHÓM + VERIFY BROWSER khung menu** (16/09/2026).
  Sắp xếp lại nhóm/phân hệ/menu `hrm-client` theo 5 sheet của sơ đồ chốt 04/09/2026 —
  tách 3 phân hệ mới (Meeting, CSKH trước bán, An toàn 5S), đổi tên hàng loạt, dời chức năng.
  ⚠️ Đọc sheet phải xem **màu nền + gạch ngang** (CSV không mang): gạch = bỏ/chuyển đi, vàng = làm sau.
  Đã tách `/human/settings` thành 3 màn mới (Tính lương / Quản trị hệ thống / Bảo hiểm) và cho
  menu ngang hiện xám mờ mục chưa có màn (sửa `Topbar.vue`).
  Thêm 4 phân hệ: Meeting · An toàn 5S · CSKH trước khi bán · Tra cứu - thông báo.
  ⚠️ 3 lỗi do menu mới đã sửa: màn chọn phân hệ vỡ khi phân hệ thiếu `image`, cánh hoa cắt mất
  phân hệ thứ 9, menu ngang tràn.
  **Cập nhật 16/09 (chiều) — Phase 11:** đã GỘP phân hệ `decision` vào `operation`, đổi tên
  **"Văn bản nội bộ"** (subtext "Quyết định, Quy chế công ty") — đảo quyết định #5 của design.md.
  36 link dời sang `operation-hub.js`, xoá `default-menu/decision.js`, 143 page `/decision/*`
  chuyển `layout: 'default-sidebar'` (Topbar chỉ dựng 2 cấp, menu hub 3 cấp). Verify DOM +
  `doi-chieu-menu.py` 0 lệch/22 phân hệ + test ca không quyền.
  **Cập nhật 17/09 (Phase 16-21):** user duyệt lại TỪNG PHÂN HỆ. Xong 3 phân hệ — CSKH trước bán ·
  Bán hàng · Công việc (dời màn giữa phân hệ, dựng menu Báo cáo/Phê duyệt theo kiểu hub, tách mục
  lên cấp 1, gom nhóm Bàn giao công việc). Thêm: popup topbar đổi tên nhóm lõi thành **QUẢN TRỊ** +
  đổi thứ tự 5 nhóm; Kho/Mua hàng/Vận chuyển gắn `erpPath` đi thẳng ERP.
  Chốt phiên: **28 phân hệ · 357 link · 3 link trùng** (ngoại lệ có sẵn), `doi-chieu-menu.py`
  **0 mục thiếu / 22 phân hệ**. Spec đầy đủ đã viết:
  `docs/superpowers/specs/gop-db/2026-09-16-quy-hoach-lai-menu-phan-he-design.md`.
  **Bước tiếp:** duyệt nốt các phân hệ còn lại (Meeting · Văn bản - Hồ sơ pháp lý · Tài chính ·
  CSKH sau bán · nhóm NHÂN SỰ), rồi làm nhóm A của "DANH SÁCH TREO" cuối `plan.md`
  (verify từng màn con + chạy e2e).
  Spec: docs/superpowers/specs/gop-db/2026-09-16-quy-hoach-lai-menu-phan-he-design.md | Tóm tắt: .plans/gop-db/quy-hoach-lai-menu-phan-he/design.md

- bao-cao-ket-qua-du-an-tkt → @namdangit → .plans/gop-db/bao-cao-ket-qua-du-an-tkt/plan.md
  Trạng thái: **CODE XONG + REVIEW TỔNG XONG, CHỜ MERGE (14/09/2026)**. BE + FE + fixture e2e xong,
  bộ e2e **22 ca xanh** (11 API + 11 UI). **21 commit** (10 hrm-client + 11 hrm-api) trên nhánh
  **`tpe-bao-cao-ket-qua-du-an-tkt`**, tách từ **đỉnh `tpe`** ở **cả 2 repo**
  (`hrm-api` `f36a89ae` · `hrm-client` `c07c4a2a`). `merge-tree` với `tpe`: **0 conflict**.
  ✅ **ĐÃ MERGE VÀO `tpe` (14/09/2026), KHÔNG CONFLICT** — user tự merge:
  `hrm-api` `769061693` (kèm `8ca563f93` merge `tpe-develop-assign` vào trước)
  · `hrm-client` `12b6f4f6e`.
  ⛔ **CHƯA PUSH** — `tpe` đang đi trước `origin/tpe` **86 commit** (hrm-api) / **80 commit**
  (hrm-client). Cây làm việc 2 repo sạch.

  ⭐ **REVIEW TỔNG BẮT ĐƯỢC 1 LỖI MÀ CẢ 21 CA E2E ĐỀU KHÔNG THẤY** (bài học lớn nhất của feature):
  `buildLevel()` nhánh không-có-bộ-phận truyền `parentKey` TRẦN, không ghi dấu đã bỏ qua cấp Bộ phận;
  `applyDrillKey()` chỉ lọc AND trên chiều CÓ MẶT trong key ⇒ `dept:5+emp:88` khớp cả dự án có lẫn
  không có bộ phận. Bấm số `1` trên bảng, popup ra `3` dự án — 2 cái thừa đã đếm ở node `part:9` bên
  trên nên **bị liệt kê ở 2 popup khác nhau**; Excel + bản in sai theo.
  **Vì sao lọt lưới:** bảng theo dõi VẪN ĐÚNG (2 đẳng thức bất biến + cha = tổng con đều xanh) — lỗi
  nằm ở ĐƯỜNG TỪ BẢNG SANG POPUP, mà không ca nào so *"số vừa bấm = total của popup"*. Hệ tự kiểm
  canh BẢNG, không canh CẦU NỐI. Đã sửa (gắn `part:0`) + thêm **ca 10** chặn cả lớp lỗi này.
  ⚠️ DB local có **0 cặp (phòng ban, nhân viên)** kích hoạt được lỗi ⇒ ca 10 tự nó xanh cả trước lẫn
  sau khi sửa; giá trị thật đã chứng minh bằng dữ liệu giả rồi xoá sạch. **Kiểm trên production:**
  `SELECT COUNT(*) FROM (SELECT main_sale_department_id d, main_sale_employee_id e,
  SUM(main_sale_part_id IS NULL OR main_sale_part_id=0) n, SUM(main_sale_part_id>0) h
  FROM prospective_projects WHERE IFNULL(is_parent_project,0)=0 GROUP BY 1,2 HAVING n>0 AND h>0) t;`

  **Thay đổi 14/09 theo yêu cầu user:** ô Công ty vẫn BẮT BUỘC chọn, KHÔNG có mục "Tất cả công ty",
  nhưng **mặc định đổi từ `companies[0]` sang CÔNG TY CỦA USER ĐĂNG NHẬP**. Trước đó user mở màn ra
  số của pháp nhân khác công ty mình, "Xoá lọc" cũng nhảy sang pháp nhân đó. BE trả `default_company_id`
  clamp qua `clampCompanyId()`; công ty hồ sơ không nằm trong danh sách được phép thì rơi về công ty
  đầu danh mục (ô bắt buộc, để rỗng là màn chết).
  Màn báo cáo **MỚI** `/assign/report/prospective-project-results` — theo dõi kết quả thực hiện Dự án TKT
  trong kỳ (Thành công / Thất bại / Đang triển khai) trên 3 trục: Phòng ban · Thị trường · Lĩnh vực Công ty KD.
  Màn `report/prospective-projects` cũ **GIỮ NGUYÊN**, không đụng.
  ℹ️ Tài liệu để trong `.plans/gop-db/` để nằm cạnh cụm mockup báo cáo anh em, **nhưng code làm trên
  nhánh con tách từ `tpe`** (user chốt 13/09) — không phải nhánh `gop_db`.
  **5 quyết định đã chốt (13/09/2026):**
  (1) Cột `Giá trị`: Thành công → giá trị HĐ · Đang triển khai → kỳ vọng · Thất bại → **không hiển thị**, kèm icon ⓘ giải thích.
  (2) ⚠️ **Giá trị hợp đồng TREO** — user đang phát triển **hợp đồng HRM lập từ báo giá HRM**, sẽ KHÔNG dùng HĐ ERP
  ⇒ phase 1 dự án Thành công **chưa có số**: giữ cột `Giá trị HĐ`, mọi ô hiện `—` (không hiện 0), BE tách
  `contractAmountFor()` trả `null` để sau nối đúng 1 chỗ. Hướng cũ `.plans/hrm-quotation-to-erp-contract/` **bị thay thế**.
  (3) `expected_contract_amount` khuyết **42%** (ô "Giá trị HĐ kỳ vọng" không bắt buộc, đo 78/134) → **để trống**,
  KHÔNG lấy `estimated_budget` thay thế.
  (4) Phân quyền: **3 quyền MỚI 1184–1186** (tổng công ty / công ty / phòng ban), tách khỏi 1054–1056 của màn cũ.
  (5) Migration **vá log** cho dự án Thất bại lập trước 18/05/2026 (user chốt "vá luôn").
  **3 phát hiện rút ngắn plan:** 12 bước tiến trình + 3 tên mới **đã có sẵn** trong `ProspectiveProject::STATUS` ·
  bảng `prospective_project_status_logs` + hook ghi log **đã có và đáng tin** (Redmine #11426 vá 4 chỗ đổi bước bằng
  query builder) · `ProspectiveProject::statusAt()` **đã có** ở dòng 686 nhưng chưa ai dùng — và **N+1**, service
  phải tự tính hàng loạt bằng 1 query gom.
  ⚠️ **Bẫy đã đo:** migration backfill `2026_05_18_000002` chỉ sinh **1 dòng log/dự án** (`changed_at = created_at`,
  `status_to` = trạng thái HIỆN TẠI) ⇒ dự án lập trước 18/05/2026 bị khai "đã đóng ngay từ ngày lập" →
  **biến mất khỏi báo cáo, im lặng, không lỗi**. DB local không dính (dự án sớm nhất 03/07/2026), production có.
  Chỉ vá được nhóm **Thất bại** (`closed_at` phủ 11/11 = 100%); nhóm Thành công 9/10/12 **không có mốc nào để suy ngược**
  ⇒ báo cáo chỉ chính xác tuyệt đối với dự án lập từ 18/05/2026 trở đi.
  ⚠️ HĐ ERP `buy_contract2` (923 dòng) **không có cột nào trỏ về dự án TKT**; `prospective_project_id` chỉ có ở 8 bảng.
  Mockup đã duyệt: `bao-cao-ket-qua-du-an-tkt.html` — `__TKT_CHECK__()` trả `ok: true`, 0 dòng sai.
  Spec: docs/superpowers/specs/gop-db/2026-09-13-bao-cao-ket-qua-du-an-tkt-design.md (13 chương) ·
  Design: .plans/gop-db/bao-cao-ket-qua-du-an-tkt/design.md + logic-bao-cao.md ·
  Plan: .plans/gop-db/bao-cao-ket-qua-du-an-tkt/plan.md (20 task / 92 bước, tất cả đã đánh `[x]`).
  **Tự kiểm cuối (Task 18) — 5 lệnh bắt buộc:** 3 lệnh grep (số kiểu `vi-VN` ở FE, `number_format`
  kiểu VN ở BE, cờ quyền hard-code `= true`) đều **RỖNG** trong phạm vi feature · `git diff --stat`
  2 repo toàn **file mới**, không CRLF nào bị phá · hiệu năng lúc mở màn **2 request** (đúng giới hạn
  ≤2), endpoint chính đáp trong **152ms** (< 2s).
  **Đối chiếu Vue thật vs mockup (Task 17):** 6/8 khớp tuyệt đối, 2 chỗ lệch đã sửa và verify lại —
  thứ tự ô lọc (cặp Từ ngày/Đến ngày dời lên ngay sau ô Kỳ) và bề rộng ô Công ty (292px demo → 340px
  theo tên công ty thật dài hơn). Chi tiết đo ở `design.md` mục *Đối chiếu Vue thật với mockup*.
  ⚠️ **Blocker môi trường phát hiện khi kiểm Lịch sử (không phải bug của feature này):** trang chi
  tiết dự án TKT trên **DB local** trả 500 vì bảng `prospective_project_extension_requests`
  (migration `2026_09_11_000003`, tính năng "gia hạn thời gian triển khai" #11153) chưa được chạy —
  chặn cả việc mở mục Lịch sử qua trình duyệt. Đã verify logic log qua tinker thay thế (đọc đúng,
  không trùng mốc); cần verify lại qua trình duyệt trên môi trường đã chạy đủ migration.
  **Còn nợ:** giá trị hợp đồng vẫn `—` mọi dòng (chờ hợp đồng HRM từ báo giá HRM, sửa `contractAmountFor()`
  khi có) · dự án Thành công lập trước 18/05/2026 không suy được mốc đóng · `expected_contract_amount`
  khuyết 42% · `V2BaseTableScroll.vue` port trùng `gop_db`/`permiss_manager` → merge sẽ conflict
  add/add (nội dung giống hệt, lấy bản nào cũng được) · SRS + testcase chưa làm.
  **Deploy môi trường khác — đúng 3 bước:** (1) `php artisan migrate` (1 migration vá log) · (2)
  insert thủ công 3 quyền 1184–1186 + gán role (`role_has_permissions` cần `company_id`), **KHÔNG**
  chạy `PermissionsTableSeeder` (truncate cả bảng `permissions`) · (3) deploy code BE+FE, không có
  cron mới.
  **Bước tiếp theo:** người điều phối review sạch → commit Task 18 → merge nhánh con vào `tpe` ở cả
  2 repo → deploy theo checklist trên.

- bao-cao-theo-doi-giu-hang → @namdangit → .plans/gop-db/bao-cao-theo-doi-giu-hang/plan.md
  Trạng thái: **ĐÃ MERGE + PUSH gop_db (03/10/2026: hrm-api 0d35c84ca · hrm-client f416ab17e · ERP 04b61efc24) + SRS + testcase XONG — CHỜ DEPLOY. ⚠️ ERP prod ĐÃ chạy code ghi root → kiểm ngay DB prod có cột `root_objectable_*` chưa (chưa có = tạo hàng giữ trên ERP đang lỗi). Checkpoint wrap up 03/10 trong plan.md**. Chưa động vào code thật.
  **Chốt 02/10:** chứng từ gốc lưu cột `root_objectable_id/type` (sửa 3 chỗ HRM + **5 chỗ ERP** + backfill) · quyền mới không gán sẵn role · giữ ô Bộ phận · nút Gia hạn dòng xa hạn → màn gia hạn báo rõ lý do · **màn cũ `/finance/prepick-stocks` GIỮ SONG SONG**, báo cáo mới ở `/sale/prepick-tracking` (Bán hàng › Báo cáo › nhóm mới "Hàng giữ") · nhánh `gop_db-bao-cao-theo-doi-giu-hang` cả 3 repo. Chi tiết: bảng cuối `design.md`.
  Tài liệu: `.plans/gop-db/bao-cao-theo-doi-giu-hang/` (design.md 49 mục quyết định · plan.md · mockup HTML) + spec đầy đủ 13 chương ở `docs/superpowers/specs/gop-db/2026-09-12-bao-cao-theo-doi-giu-hang-design.md`. Mockup qua 15 vòng chỉnh, verify Playwright mỗi vòng (ĐO DOM bằng số, không nhìn ảnh), console 0 lỗi.
  **Bổ sung vòng 10 (14/09):** ô lọc **Bộ phận** (cascade sau Phòng ban, 3 trạng thái, mục "Chưa phân bộ phận") · popup đưa 3 cột Ngày bắt đầu giữ / Hạn giữ hiện tại / Số lần gia hạn lên ngay sau "SL đang giữ" · **ghim 3 cột đầu popup** khi cuộn ngang · **In / Xuất Excel** thật (4 đường: 2 nút thanh tiêu đề + 2 nút popup, đều lấy TOÀN BỘ theo bộ lọc, không theo trang).
  ⚠️ **Dữ liệu BỘ PHẬN gần như TRỐNG trên DB thật** — đo `hrm_erp`: chỉ **5/74 nhân viên** đang giữ hàng có bộ phận, **63/2.412 dòng (2,6%)**, **1/17 phòng** đang giữ hàng có chia bộ phận (25 bộ phận / 84 phòng toàn hệ thống). Vì vậy bộ phận chỉ là **Ô LỌC**, KHÔNG thành cấp của cây (thêm cấp thì 16/17 nhánh đẻ "Chưa phân bộ phận" ôm gần hết bảng). Ô lọc phải xử 3 trạng thái, không bao giờ để rỗng im lặng. **Cần hỏi nghiệp vụ** có kế hoạch gán bộ phận cho NV kinh doanh không.
  ⚠️ **Bẫy GHIM CỘT — mất 3 lần đo mới ra:** popup mở kèm `transform: scale(.96)`, mà `getBoundingClientRect` trả toạ độ SAU transform → mọi khoảng cách bị nhân 0,96 (đo 301.44px thay vì 314px), ghim lệch 13px, 3 cột đè nhau, **màn hình không báo lỗi gì**. `ResizeObserver` KHÔNG cứu được (transform không đổi kích thước layout). Phải dùng **`offsetLeft`** — số đo layout, miễn nhiễm transform. 2 bẫy phụ: `border-collapse: collapse` làm ô ghim mất viền (vẽ lại bằng `box-shadow inset`) · nền ô ghim phải ĐẶC, đổi đúng theo hover.
  ⚠️ **Bẫy đổ HTML ra text phẳng (bản in / Excel):** các mẩu `<span>` dính liền — `"VT.00611-Ống thủy lực"`, `"Công ty CP Đóng tàu Hạ Long21TPHP-176"` → chèn khoảng trắng **2 phía** mỗi span, mã phụ `.code-sub` tách bằng `" · "`. Thụt lề cây phải dùng **khoảng trắng CỨNG ` `** (HTML gộp dấu cách thường, Excel cắt khoảng trắng đầu ô).
  **Bổ sung vòng 11 (14/09):** 2 nút **Gia hạn** / **Huỷ giữ** (icon + chữ, dạng viền) nằm TRONG ô "Hạn giữ hiện tại" — KHÔNG tách cột riêng (bảng vẫn 15 cột). Chỉ hiện ở chế độ **"Hàng giữ của tôi"**: ngoài chế độ đó là hàng người khác đứng tên. Cả 2 là ĐIỀU HƯỚNG sang màn lập phiếu → không hỏi xác nhận (`button-convention` 6c).
  ⚠️ **Nút "Gia hạn" ở dòng TRONG HẠN là nút chết** — màn lập phiếu gia hạn (`getDataToCreate()`) chỉ nhận lô `expire_date <= hôm nay + configs.warning_day`, nên dòng còn xa hạn bấm sang đó **không thấy dòng nào**. Đã nêu rủi ro, user vẫn chọn hiện ở mọi dòng ⇒ **lúc code BE BẮT BUỘC** xử 1 trong 2: màn gia hạn báo rõ lý do khi dòng chưa tới ngưỡng, hoặc hỏi khách để nới điều kiện.
  ⚠️ **Huỷ giữ trừ tồn FIFO theo `expire_date` tăng dần** trên bộ 4 (hàng hoá × NV × khách × công ty) — bấm ở một dòng **không đảm bảo huỷ đúng dòng đó**. Thực tế 2.300/2.355 nhóm (97,7%) chỉ còn 1 dòng nên đa số trùng khớp, nhưng màn lập phiếu hủy phải cho thấy rõ đang hủy lô nào, đừng hứa "hủy đúng dòng vừa bấm".
  ⚠️ **Bẫy nhét nút vào ô dữ liệu:** bản in/Excel lấy chữ từ chính ô HTML nên ô hạn giữ đổ ra `"03/08/2026 quá hạn 40 ngày Gia hạn Huỷ giữ"` — phải **gỡ hẳn `.row-acts`** trước khi lấy text.
  **Rà nút theo `button-convention` (15/09):** phát hiện & sửa **5 lỗi ở nút CŨ** — "In báo cáo" là chữ bị cấm (→ "In danh sách") · "Xuất Excel danh sách" 4 từ vượt trần 3 từ (→ "Xuất Excel") · Thoát/Huỷ không đứng cuối footer · 4 nút Đóng/Hủy thiếu icon · nút Xuất Excel trong popup tô teal trong khi nút cùng việc ở thanh tiêu đề xanh lá (→ `#16a34a`). **3 điểm vẫn lệch skill do USER CHỐT:** nhãn "Huỷ giữ" (thay "Hủy") · nút trong bảng icon+chữ (thay `V2BaseIconButton`) · nút Huỷ giữ dạng viền (thay `primary status="danger"` nền đỏ đặc).
  ℹ️ **`button-convention` tự mâu thuẫn về nút In**: mục 2 xếp `primary`, mục 2b xếp `secondary/tertiary`. Mockup xử theo ngữ cảnh (In = action chính của popup chọn chế độ in → primary; In danh sách ở footer popup chi tiết = bổ trợ → secondary). Nên làm rõ trong skill.
  Thiết kế lại màn **`/finance/prepick-stocks`** (giữ nguyên URL) thành báo cáo theo dõi, style port nguyên khối từ `../bao-cao-ket-qua-du-an-tkt/`.
  **5 quyết định đã chốt:** tồn giữ **HIỆN TẠI**, không có bộ lọc Kỳ · 2 tiêu chí **Theo nhân viên** (Phòng ban ▸ NV ▸ Hàng hoá) và **Theo hàng hoá** (Hàng hoá ▸ NV) · chỉ tiêu **Tổng / Trong hạn / Đến hạn / Hết hạn** · **KHÔNG** đụng màn `/finance/prepick-expiring` · cấp tổng đo bằng **SỐ LÔ GIỮ**, số lượng + đơn vị chỉ hiện ở dòng hàng hoá.
  ⚠️ **Lý do đo bằng số lô:** `prepick_details.qty` là đơn vị cơ bản của từng mặt hàng (cái/kg/mét/bộ) — cộng số lượng ở cấp Phòng ban/Nhân viên ra con số vô nghĩa. Màn cũ né được vì tầng 1 luôn là 1 mặt hàng.
  **Bổ sung vòng 2:** ngưỡng "Đến hạn" (chỉ đúng hôm nay) đổi thành **"Sắp hết hạn" có ô cấu hình số ngày** ngay trên thanh lọc (mặc định `configs.warning_day` = 7) · thêm cột **Tồn hiện tại** + **SL đang giữ** (chỉ có số ở dòng hàng hoá, tự ẩn khi bảng không render dòng hàng hoá) · thêm cột **Số lần gia hạn** bấm ra popup lịch sử xếp CŨ → MỚI · bỏ cột Tỷ trọng quá hạn · popup danh sách lô đổi "Hạn giữ" → **"Hạn giữ hiện tại"**.
  **Bổ sung vòng 3:** cột chính đo **KÉP theo cấp** — dòng Phòng ban/NV = **số mã hàng** (`14 Mã`), dòng Hàng hoá = **số lượng** theo ĐVT đang chọn (`157 Cái`); 3 cột hạn đi theo cùng đơn vị đó (⚠️ ở dòng tổng **đếm chồng lấn**, cộng 3 cột > cột chính: đo thật 14 Mã vs 25) · bộ cột hàng hoá **bám đúng ERP `prepickIndex.blade.php`** (Mã · Đơn vị có select đổi ĐVT · Model · Thương hiệu · Tồn hiện tại · SL giữ), **bỏ cột Kho** vì `prepick_details` không có kho · 5 cột thuộc tính hàng hoá tự ẩn khi bảng chưa render dòng hàng hoá.
  ⚠️ **Gotcha BE nặng nhất — "Số lần gia hạn" KHÔNG cộng lên dòng tổng, cũng KHÔNG đếm gộp theo nhân viên:** gia hạn phát sinh trên **từng lần yêu cầu giữ**, `moveToExpireDate()` lại **trừ lô cũ, cộng sang lô MỚI** chứ không sửa `expire_date`. Đo trên 2.412 lô đang tồn: đếm log trên chính lô → tối đa **3 lần** (SAI, chỉ thấy lần cuối) · đếm theo **CHUỖI lần ngược của từng lô** → tối đa **10 lần** (ĐÚNG, TB 1,31 · 206 lô ≥ 5 lần) · gộp theo bộ 4 NV×KH×hàng hoá → **15 lần** (SAI, gộp nhiều lần giữ). Cột này **chỉ nằm trong popup danh sách lô**. Chứng từ gốc cuối chuỗi: Phiếu xuất giữ 1.794 · Nhập hàng cho khách 341 · Điều chuyển giữ 93 · không xác định 184.
  **Bổ sung vòng 4:** ô "Hạn giữ hiện tại" tô màu theo ngưỡng cảnh báo (xanh/vàng/đỏ, cùng bảng màu 3 cột hạn) · bảng có hàng hoá **luôn có cột ĐVT riêng**, các ô số **bỏ hậu tố đơn vị** (dòng tổng vẫn giữ nhãn "Mã") · popup **luôn giữ 2 cột Mã hàng + Tên hàng** kể cả khi mở từ đúng 1 hàng hoá · **mã hàng là cột riêng đứng TRƯỚC tên hàng** ở cả bảng chính lẫn popup · mọi tiêu đề popup dùng khuôn **"Mã hàng - Tên hàng"**.
  **Bổ sung vòng 5:** "Số lượng" → **"Số lượng giữ"** · **bỏ cột Mã hàng riêng** (làm vỡ cấu trúc cây), gộp lại thành **"Mã hàng - Tên hàng"** trong 1 ô với style mã riêng (`.prd-code`) — áp toàn báo cáo · **sort** 4 cột Mã-Tên hàng / Nhân viên / Hạn giữ / Ngày bắt đầu giữ (chu kỳ A→Z → Z→A → về mặc định) · popup hiện nhân viên dạng **"Tên - Phòng ban"** · bảng chi tiết thêm **Số hợp đồng** + **Tổng thanh toán** (bấm ra popup phiếu thu) — giữ hàng có 2 kiểu theo/không theo hợp đồng, đều có khách hàng (thật: 501/1.673 phiếu), tiền lấy `bill_income_details` lọc `objectable_type = FirmContract`, cộng `income_money_real` (thật: 6.734 dòng / 26.349 tỷ) · **thứ tự mặc định toàn báo cáo**: chứng từ MỚI → CŨ, riêng hàng giữ **quá hạn nhiều nhất → trong hạn**.
  **Bổ sung vòng 6:** cột **Tồn hiện tại** chỉ còn ở tiêu chí **Hàng hoá** (bỏ khỏi popup chi tiết và khỏi tiêu chí Nhân viên — tồn là số của cả công ty, so với số giữ của từng lô/từng người là so 2 đại lượng không so được) · thêm bộ lọc **Hình thức giữ** (Tất cả / Giữ theo hợp đồng / Không theo hợp đồng) · **sửa định nghĩa đo**: quyết định theo DÒNG chứ không theo cấp — dòng gom đúng 1 mã hàng thì đo bằng **số lượng**, gom nhiều mã mới đo bằng **số mã** (định nghĩa cũ "cấp Nhân viên = số mã" sai ở tiêu chí Hàng hoá vì ở đó số mã luôn = 1).
  **Bổ sung vòng 7:** **bỏ chế độ đổi đơn vị** trên báo cáo, luôn quy về ĐVT cơ bản (đổi được thì mỗi người xem một kiểu, số trên màn lệch số xuất Excel) · khối tổng hợp 1 đổi thành **"Tình trạng theo yêu cầu giữ"** — đếm theo CHỨNG TỪ GỐC: Tổng yêu cầu đang giữ hàng · Yêu cầu sắp hết hạn · Yêu cầu đã hết hạn (⚠️ 2 nhóm sau **chồng lấn**: 1 yêu cầu đẻ nhiều lô hạn khác nhau) · popup sort được **7 cột** (thêm Phòng ban, SL đang giữ, Khách hàng).
  **Bổ sung vòng 8:** tiêu đề cột có sort **không đổi màu nền khi hover** (nền header sáng + chữ teal, tô nền teal đậm là mất chữ — phải ghi đè cả rule hover sẵn có trong style gốc) · khối hạn giữ thêm ô **"NV có hàng giữ quá hạn"** (đếm distinct nhân viên có ≥ 1 lô quá hạn, khác "Yêu cầu đã hết hạn" vì 1 người ôm nhiều yêu cầu).
  **PHÂN TRANG (chốt 13/09/2026, đã làm vào mockup):** bảng chính phân trang theo **NODE CẤP 1** (mỗi trang N node + toàn bộ cấp con), mặc định 25, chọn 10/25/50/100 — KHÔNG phân trang theo dòng render vì bảng là cây, bung/thu sẽ đẩy nội dung chạy sang trang khác. ⚠️ **Dòng TỔNG + dải tổng hợp luôn tính trên TOÀN BỘ dữ liệu đã lọc**, khi làm BE là 2 truy vấn tách bạch. STT chạy tiếp theo toàn bộ (trang 2 bắt đầu từ 11). Popup phân trang theo dòng, mặc định 20; popup gia hạn/phiếu thu không phân trang. Sort chạy trên toàn bộ rồi mới cắt trang → đổi sort phải về trang 1. BE: sort ở server, cấp sâu nhất lazy load (1 NV có tới 151 mã), In/Excel lấy toàn bộ.
  **PHÂN QUYỀN (chốt 13/09/2026):** báo cáo dùng **ĐÚNG 1 quyền** `Xem báo cáo giữ hàng theo tổng công ty` — có quyền thì ô Công ty hiện kèm mục "Tất cả công ty", không quyền thì **ẩn hẳn ô** và khoá theo công ty trong hồ sơ nhân sự. ⚠️ **Quyền này CHƯA TỒN TẠI trong bảng `permissions`** (gần nhất là `Xem phiếu hàng giữ theo tổng công ty` id 100839 — của màn PHIẾU, đừng dùng nhầm), phải thêm vào `PermissionsTableSeeder`. KHÔNG dùng bộ 3 quyền phạm vi mà `PrepickStockReportService` đang áp cho màn cũ. BE phải tự ép `company_id` theo hồ sơ, không đọc giá trị FE gửi lên; nút "Xoá lọc" KHÔNG được reset `company` (mở rộng quyền xem bằng 1 cú bấm). Mockup demo trạng thái không quyền bằng `?noPerm=1`. **KHÔNG gate vào màn** — màn mới KHÔNG dùng quyền `Quản lý giữ hàng` (id 100427) của màn cũ; mọi user đăng nhập đều vào được. **Không giới hạn phòng ban**: không có quyền thì vẫn xem toàn bộ hàng giữ của công ty mình. Tức quyền duy nhất đó chỉ quyết định PHẠM VI CÔNG TY, không quyết định được vào màn hay không.
  **Lối tắt "Hàng giữ của tôi"**: nút bật/tắt đầu thanh lọc, ép tiêu chí Theo nhân viên + công ty/phòng ban/nhân viên của người đăng nhập + bung tới cấp Hàng hoá; tắt bằng chính nút đó thì khôi phục bộ lọc trước khi bật, còn đổi tay ô khác thì tắt cờ nhưng giữ lựa chọn mới. BE lấy `auth()->id()`, KHÔNG dùng `auth()->user()->info->id`.
  ⚠️ **KHÔNG gọi dòng `prepick_details` là "LÔ"** — hệ thống đã có lô hàng THẬT ở `warehouse_import_lots` (36.613 bản ghi, `lot_number` UNIQUE, `remain_qty`), còn hàng giữ không gắn lô nhập / không gắn kho / không có số lô. 1 dòng `prepick_details` = tổ hợp duy nhất (NV × KH × hàng hoá × công ty × HẠN GIỮ), đã kiểm 2.412 dòng / 0 nhóm trùng. Giao diện chỉ đếm theo **YÊU CẦU GIỮ** (chứng từ gốc) và **MÃ HÀNG**.
  ⚠️ **ĐỊNH NGHĨA CHỐT 13/09/2026 — "1 yêu cầu giữ = PHIẾU + MÃ HÀNG + NHÂN VIÊN"** (1 phiếu xin giữ 5 mã = 5 yêu cầu). Đây là đơn vị đếm CHI TIẾT, không phải đếm chứng từ: thật là **2.412 dòng / 2.410 yêu cầu / chỉ 593 phiếu** — gần như mỗi dòng là một yêu cầu, chỉ 2 trường hợp một yêu cầu còn nhiều dòng (gia hạn tách một phần số lượng). Khoá đếm `source|product_id|employee_id` phải dùng CHUNG ở tổng hợp và ở bộ lọc popup, nếu không con số 2 nơi lệch nhau. Cột popup đổi thành **"Phiếu giữ gốc"** vì nó hiện mã chứng từ.
  ⚠️ **BE BẮT BUỘC lần ngược chuỗi gia hạn về CHỨNG TỪ GỐC trước khi đếm** — gia hạn đẻ bản ghi `prepick_details` MỚI. Đếm thô theo `objectable` của chính bản ghi ra 2.411 vs đếm đúng 2.410 (chồng ít vì gia hạn thường rút HẾT bản ghi cũ), NHƯNG **1.111/2.412 bản ghi còn hàng (46%) mang `objectable_type = PrepickExtendRequestDetail`** → đếm thô làm cột "Phiếu giữ gốc" hiện mã phiếu GIA HẠN ở 46% số dòng, sai chứng từ. Nếu recursive CTE nặng thì cân nhắc denormalize `root_objectable_id/type` ghi trong `moveToExpireDate()` — nhưng `prepick_details` là bảng DÙNG CHUNG với ERP, phải hỏi trước khi thêm cột.
  ⚠️ **Popup phiếu thu KHÔNG hiện "Còn phải thu"** — nó chỉ gom phiếu thu, chưa phải công nợ; `giá trị HĐ − đã thu` không bằng công nợ (còn giảm giá, thuế, bù trừ). Công nợ phải đọc từ nghiệp vụ công nợ.
  ⚠️ **Bẫy đã trả giá khi port style:** `.rsum-tb { min-width: 1280px }` là số cứng của bảng **10 cột** màn TKT — bảng 7 cột giữ nguyên số đó thì màn 1200px sinh cuộn ngang và **cắt mất 2 cột cuối**; 3 cột hạn giữ tô màu xanh/vàng/đỏ phải **trả lại màu teal ở ô TIÊU ĐỀ**, không thì chữ trắng trên nền header sáng, tàng hình; `.minutes-modal__body` là **flex column** nên nhiều `.drill-wrap` xếp chồng bị co sập còn **2px** (bảng bên trong cao 297px) — phải bọc mỗi nhóm trong 1 flex item `flex: 0 0 auto`; và `.drill-table { min-width: 1740px }` (số cứng bảng 14 cột màn mẫu) làm bảng 7 cột tràn ngang, mọi chỉnh `colgroup` vô tác dụng — **đúng cái bẫy đã ghi ở feature `bao-cao-ke-hoach-lam-viec-nhan-vien`**; đổi thứ tự cột trong `colgroup` mà quên đổi thứ tự render ô làm **toàn bảng lệch 1 nhịp** (cột Mã hiện ra tên hàng, cột tên bị bóp còn 1 chữ/dòng); và `.drill-table { min-width: 1740px }` **dính lần 2** ở popup phiếu thu thêm sau — mỗi popup mới đều phải thêm selector override, nếu không bảng bị cắt cột cuối im lặng.
  **03/10:** nhánh `gop_db-bao-cao-theo-doi-giu-hang` cả 3 repo (CHƯA push/merge), worktree `websites/wt-giu-hang/`; checkpoint + số đo + sổ Ruling ở `plan.md` / `sdd-ledger.md`. ⚠️ Deploy: migrate + `prepick:backfill-root` TRƯỚC khi deploy code ERP/HRM, sau deploy chạy lại `--all`.
  **Bước tiếp theo:** user quyết nguồn "Tổng thanh toán" (local = 0 mọi HĐ) · 3 chỗ lệch mockup · merge `gop_db` mới (đi trước 74 commit) vào nhánh rồi merge về `gop_db`.
  **~~Blocked~~ (đã chốt 02/10, giữ để tra cứu):** (1) quyền `Xem báo cáo giữ hàng theo tổng công ty` CHƯA tồn tại, phải thêm `PermissionsTableSeeder` · (2) cách lấy chứng từ gốc: recursive CTE mỗi lần chạy hay denormalize `root_objectable_id/type` — cột mới trên bảng DÙNG CHUNG với ERP nên phải hỏi trước · (3) chốt cỡ trang + ngưỡng lazy load sau khi đo thời gian phản hồi trên dữ liệu thật · (4) hỏi nghiệp vụ về kế hoạch gán **bộ phận** cho NV kinh doanh (hiện 2,6% dòng có bộ phận → ô lọc gần như luôn ở trạng thái khoá).

- dieukhoan-per-company (GIAI ĐOẠN 2) → @namdangit → .plans/gop-db/dieukhoan-per-company/plan.md
  Trạng thái: **G1 XONG + COMMIT/PUSH gop_db; G2 ĐÃ VIẾT SPEC + PLAN (Task 14-22) — chờ user duyệt plan + chốt 1 điểm mở trước khi code (24/09/2026). Chưa code G2.** Plan G2 (9 task: migration→ERP đọc/ghi→HRM service→FE ẩn field→e2e) append trong plan.md, self-review sạch. **ĐIỂM MỞ cần user chốt:** tab `chung` (logo/header, KHÔNG trong 17 field) buộc cũng flip per-company vì migration bỏ singleton — đề xuất flip luôn (transparent UI); cần OK trước Task 20. Cơ chế đã khoá: config-store giữ `scope_type='global'` làm bộ chọn store, chỉ đổi `scope_id` 0→companyId + thêm `WHERE company_id` (KHÔNG remap sang scope_type='company' — sẽ vỡ store-routing). G1 (2 thư viện điều khoản per-company + tweak bảng) đã nghiệm thu. G2 = migrate 17 field regulation-config từ configs-singleton (global) sang configs-per-company. Spec: `docs/superpowers/specs/gop-db/2026-09-24-config-per-company-g2-design.md`. **5 quyết định chốt (24/09):** (1) `configs` ADD `company_id`, backfill singleton→cty1, clone mọi công ty trong `companies` + clone `contract_rows`; (2) `Config::getConfig($col,$companyId)` resolve param→auth company→fallback cty1, sửa 1 chỗ gốc + 4 điểm `Config::first()`; (3) ConfigsController ERP → per-company (hướng A, giữ màn admin); (4) 17 field sang cơ chế company-scope sẵn có (version scope_type='company'); (5) ẩn 2 cột chết `quotation_footer`+`coefficient_cost_price_service` khỏi UI HRM, KHÔNG drop. Console BorrowWarning/PrepickWarning lặp per-company = điểm regression trọng yếu. **Bước tiếp:** user duyệt plan G2 + chốt điểm mở (flip `chung`) → chọn execution mode (subagent-driven / inline) → Task 14 (migration).

- warehouse-import-request-list-actions → @namdangit → .plans/gop-db/warehouse-import-request-list-actions/plan.md
  Trạng thái: **CODE + VERIFY PLAYWRIGHT XONG, chờ user duyệt commit/push (19/09/2026).** Ticket "[ERP => HRM] Phiếu đề nghị nhập kho - Danh sách": bổ sung cột hành động đầy đủ ở `/finance/warehouse-import-requests`. **FE-only** (`pages/finance/warehouse-import-requests/index.vue`) — BE `WarehouseImportRequestResource` đã trả đủ 5 cờ. 3 quyết định user chốt: (1) GIỮ header "Thao tác", chỉ bổ sung nút; (2) "duyệt nhanh" = Option A deep-link ERP (nút "Tạo phiếu nhập kho" mở `warehouse_imports/create?warehouse_import_request_id=`, HRM không có route duyệt); (3) gom nút vào menu ⋮ theo màn chuẩn. Dùng `V2BaseRowActions` (maxInline 3): Sửa · Tạo phiếu nhập kho · Từ chối(danger) · In · Hủy(danger), mỗi nút `visible` theo cờ; Mã phiếu → `nuxt-link` chi tiết; Từ chối/Hủy dùng `base-confirm-modal`, In dùng `reportPrintPreviewMixin`+`ReportPrintPreviewModal`. **Verify Playwright:** danh sách trống với emp 48 (thiếu quyền) → bơm 4 mock row client-side (KHÔNG đụng DB) đủ tổ hợp cờ; xác nhận A/B = 3 inline, C (5 cờ) = 2 inline + menu ⋮ chứa Từ chối/In/Hủy, D = 1 inline, Mã phiếu là link, nút danger có class `is-danger`. FE giữ LF. CÒN: KHÔNG commit/push tới khi user duyệt.

- warehouse-export-request-list-functions → @namdangit → .plans/gop-db/warehouse-export-request-list-functions/plan.md
  Trạng thái: **ĐANG LÀM ticket mới "Bảng danh sách - 8 cải tiến" (19/09/2026) — CODE + VERIFY PLAYWRIGHT XONG, chờ user duyệt commit/push.** Ticket "[ERP => HRM] Phiếu đề nghị xuất kho - Danh sách" (Nguyễn Minh Hằng → Trần Cư): 8 yêu cầu Bảng danh sách. Đã code cả 8 (BE 5 file: Service+history, CatalogHistoryService, Entity `updater`, Resource 3 field, Controller eager-load+`$sortMap`; FE 2 file: `index.vue` cột/sort/lịch sử/nhãn + `_id/index.vue` SystemInfoSection). Item 4 (Lịch sử) làm ĐỦ 2 nơi (popup danh sách + SystemInfoSection chi tiết, cả 2 gọi catalog-histories 200). **Verify Playwright đầy đủ (emp 48):** header "Người tạo" + 4 cột mới; sort Loại→`type_name` 200 đúng thứ tự type; Mã YCXH `v2-cell-link` xanh không icon; ô trống render "" không "—"; popup + block Lịch sử mở OK 200. DB test reassign 3 phiếu `created_by=48` đã REVERT (13/13/202), `catalog_histories` 0 dòng. `php -l` sạch 5 file, FE LF. CÒN: KHÔNG commit/push tới khi user duyệt. Chi tiết task ở cuối plan.md.
  Ticket TRƯỚC (thiếu chức năng, 4 chức năng) đã **HOÀN THÀNH + COMMIT/PUSH (18/09/2026)**: API `6c49752a4` (feature `077e5ddce`), Client `a83e986b9` (feature `821fa4865`) — merge `origin/gop_db` không conflict, push OK cả 2 repo.
  Ticket Redmine "[ERP => HRM] Đề nghị xuất kho - Danh sách - Thiếu chức năng" (Nguyễn Minh Hằng → Trần Cư, Cao). Màn `/finance/warehouse-export-requests` (module Assign) thêm 4 chức năng **Cài đặt bộ lọc · Xuất excel danh sách · In bộ giấy tờ đi đường · In đề nghị** + dọn vi phạm quy ước. Mirror sibling `product-export-requests`. Quyết định §1 (In giấy tờ đi đường = Lệnh điều động 55 + Phiếu xuất kho đi đường 59, bỏ passport PDF) ĐÃ CHỐT hướng A+A1.
  **Đã xong:** BE cả 4 chức năng + route (session trước). FE `index.vue` rewrite hoàn chỉnh (V2BaseSmartFilterPanel floating 11 ô lọc, ExportFieldsModal+ExcelJS, reportPrintPreviewMixin, 5 nhóm task 1-5 = [x], LF 0 CRLF) + `components/export-excel.js`.
  **Verify Playwright ĐẦY ĐỦ:** (a) màn render đủ; API index/type-options/customizations 200; org block ẩn = ĐÚNG fail-closed (DNS Admin thiếu quyền id 1531-1534). (b) **In đề nghị** (print-data) + **In giấy tờ đi đường** (print-move-data) HTTP 200, template hợp lệ — đề nghị có letterhead đúng công ty, move gồm 2 tài liệu Lệnh điều động + Phiếu xuất kho nối page-break. (c) **Xuất Excel**: BE `/export` trả đúng 11 field khớp FE columns, dựng file ExcelJS đọc lại đúng cấu trúc/format/data. (d) **Filter keys**: 12 key FE khớp 100% BE `applyFilters`. (e) `php -l` sạch 4 file BE, LF giữ nguyên. Verify data-dependent chạy bằng 3 phiếu tạm reassign `created_by=13` (35230/35232/35235), đã **revert về gốc** (205/318/209) + verify DB sạch. Ghi nhận cũ: bấm Tìm kiếm bắn 2 request trùng = pattern DÙNG CHUNG canonical, không tự sửa lệch 1 màn; console error `GET /menu-settings 400` là global.
  **Còn lại:** không. Đã commit + push lên `gop_db` cả 2 repo (user duyệt "Tất cả thay đổi"). Kèm trong commit có thay đổi liền kề: API `WarehouseImportRequestResource` (is_can_deny loại type 11), Client `product-export-requests` (tách `ProductExportRequestForm.vue`).

- product-export-request-print-export → @namdangit → .plans/gop-db/product-export-request-print-export/plan.md
  Trạng thái: **HOÀN THÀNH CẢ 3 CHỨC NĂNG — verify Playwright (18/09/2026). Chưa commit/push.** Port 3 chức năng menu ⚙ màn "Danh sách yêu cầu xuất hàng" ERP sang HRM (`/finance/product-export-requests`, module Assign).
  **Phase 1 (In yêu cầu)** ✅: mẫu ERP `report_templates` id 13 · BE `ProductExportRequestPrintService` (9 cột + footer suy line-sum, nhánh Giảm giá/VAT có điều kiện) + `printData()` (scopedQuery) + route `GET /{id}/print-data` · FE nút "In yêu cầu" + `reportPrintPreviewMixin` + `ReportPrintPreviewModal`. Verify: bản in đủ field, số quốc tế, ca có/không Giảm giá đúng math.
  **Phase 2 (Xuất excel Bkav 22 cột)** ✅: BE `ProductExportRequestBkavExport` (FromView + WithColumnWidths; DonGia = price+extra_price mirror mẫu 13; 3 ô số = SỐ THẬT + data-format `#,##0`) + blade `exports/assign/product_export_request_bkav` + `exportProductList($id)` + route `GET /{id}/export-product-list` · FE nút "Xuất excel danh sách hàng" (`ri-file-excel-2-line`) + `downloadExcel`. Verify Playwright: click dòng PYCXH-40338 → tải đúng file, đọc lại PhpSpreadsheet: 22 header đúng, ô SL/ĐG/TT kiểu SỐ fmt `#,##0`, bề rộng cột khớp, endpoint 200 xlsx.
  **Phase 3 (In biên bản giao nhận, `print_templates` type 12)** ✅: BE `ErpPrintTemplate` + `handoverTemplates()` (mẫu type 12) + `handoverEmployees()` (NV cùng cty, format `Tên - Mã phòng - Mã NV`) + `ProductExportRequestHandoverPrintService` (4 biến thể bảng chi tiết) + `printHandoverData($id, Request)` 5 tham số + 3 route `handover-templates|handover-employees|print-handover-data` · FE `components/HandoverPrintModal.vue` (V2BaseModal + V2BaseSelectInModal, chỉ thu tham số → `@preview`) + nút "In biên bản giao nhận" (`ri-file-list-3-line`) + `openHandoverPrint`/`onHandoverPreview` dùng lại `ReportPrintPreviewModal`. Verify Playwright PYCXH-40338: modal 5 trường; select mẫu nạp 8 (type 12), select NV nạp 394 đúng format; bấm In rỗng → đủ 4 lỗi bắt buộc (employee_id không bắt buộc); điền hợp lệ + chọn mẫu 160 → `@preview` payload đúng → render bản in thật "BIÊN BẢN BÀN GIAO THIẾT BỊ SƠ BỘ".
  (Test tạm cấp quyền role 18/perm 100870/cty 1 phục vụ cả 3 phase → **đã hoàn tác cuối Phase 3** (deleted 1, remaining 0) + flush Spatie cache; DB sạch, hành vi phân quyền production khôi phục; file test đã xóa.)
  **Bước tiếp theo:** không còn — chờ yêu cầu mới (chưa commit/push theo ràng buộc).

- bao-cao-ke-hoach-lam-viec-nhan-vien → @namdangit → .plans/gop-db/bao-cao-ke-hoach-lam-viec-nhan-vien/plan.md
  Trạng thái: **ĐANG LÀM (Phase 4) — Task 9/10 xong, ĐÃ MERGE `gop_db` (22/09/2026)**.
  Toàn bộ tính năng xong: quyền 3 cấp (id **1612-1614**) · gom **5 nguồn** thành cặp (phiếu × người) ·
  cây 3 cấp Phòng ban ▸ Bộ phận ▸ Nhân viên · popup gộp theo phiếu + drawer · in (trần 2.000 dòng) +
  Excel. **39 unit test xanh (122 assertions).**
  Merge fast-forward vào `gop_db`: `hrm-api bf0711d6e` · `hrm-client 07a9a6dc4`. **CHƯA PUSH.**
  Worktree `wt-bao-cao-klv` (nhánh `gop_db-bao-cao-ke-hoach-lam-viec`) vẫn còn, server kiểm chạy ở
  `:8010` (API) / `:3010` (client).
  ⚠️ **CÒN TASK 10** — e2e + rà chuẩn bàn giao, **chưa chạy**. 4 việc quan trọng: xác nhận đúng role
  bộ e2e dùng (Task 1 tự suy `role_id=18`) · kiểm **index** `assign_requests.from_time` &
  `meetings.start_date` & `assign_jobs.time_start_request` · chạy thử **seeder trọn bộ trên DB nháp**
  (cả phase chỉ INSERT tay 3 dòng) · viết 2 spec e2e.
  ⚠️ Nợ bàn giao: **letterhead chỉ kiểm được tới mức URL** ở local (thiếu `ERP_URL`) · `tasks.start_time`
  vẫn thiếu · bảng `issues` **rỗng toàn DB local** nên nhánh issue chưa từng chạy với dữ liệu thật ·
  `EmployeeWorkPerformancePrintService` **mirror logic cột của FE** (FE đổi `ALL_COLUMNS` mà quên sửa
  BE thì bản in lệch với màn, im lặng).
  Chi tiết + **~25 ruling** đã chốt trong phase: `.sdd/progress.md`. Spec code-level: `design-phase4.md`.
  Màn báo cáo **MỚI**, không thay `meeting-by-employees` hay `task-manager-by-employees`. Theo dõi **khối lượng công việc** của Phòng ban ▸ Bộ phận ▸ Nhân viên, gom **5 nguồn** đang nằm rải rác: `meetings` · `tasks` · `issues` · `assign_business` · `assign_jobs`. Định nghĩa chỉ tiêu bám đúng hằng số trạng thái trong `hrm-api/Modules/Assign` (có bảng tra trong `design.md`).
  Style port nguyên khối từ `../../bao-cao-phat-trien-thi-truong-khach-hang/`; danh mục tổ chức dùng chung bộ **2 công ty · 10 phòng ban · 2 bộ phận · 43 nhân viên** của màn đó.
  **5 quyết định lõi:** 10 cột (5 loại + Tổng · Đã HT · Tỷ lệ HT) · tính vào kỳ theo **GIAO NHAU (overlap)**, không theo ngày tạo · 1 đầu việc tính cho **MỌI người tham gia** (đếm cặp chứng từ × người nên dòng cha luôn = tổng dòng con) · nháp + huỷ/từ chối **vẫn nằm trong Tổng** ⇒ tách **4 nhóm trạng thái chia hết tổng** · **bỏ mọi chỉ số bình quân**.
  Kỳ mặc định 09/2026: **1.040 đầu việc · 37/43 NV có việc · hoàn thành 51,0%**.
  ⚠️ **Nợ backend:** `tasks` có `due_time` nhưng **KHÔNG có `start_time`** → muốn giờ bắt đầu của Task đúng như mockup thì phải bổ sung cột, nếu không BE chỉ trả `00:00`.
  ⚠️ **Bẫy đã trả giá (chi tiết ở `design.md` mục "Gotcha"):** `.drill-table { min-width: 1740px }` là số cứng của bảng **14 cột** màn mẫu — port sang bảng ít cột hơn thì nó ép giãn và khiến **mọi chỉnh `colgroup` vô tác dụng**; `scrollWidth` của phần tử chứa icon ⓘ luôn bị tooltip `::after` thổi phồng nên **không dùng để kết luận chữ bị cắt** (đo bằng `Range` thay thế); đặt `overflow:hidden` lên nhãn có icon ⓘ sẽ **cắt mất tooltip**.
  ℹ️ Feature nằm trong `.plans/gop-db/` để ở cạnh cụm mockup báo cáo anh em (design.md trỏ đường dẫn tương đối sang đó), **nhưng 2 repo đang đứng ở nhánh `tpe`** — không phải nhánh con của `gop_db`. Mockup không đụng code repo nên không ảnh hưởng; khi port sang Vue thật cần chốt lại nhánh.
  **Bước tiếp theo:** chờ user chốt mockup → SRS + testcase (nếu cần) → port Vue `pages/assign/report/` → API BE.

- theo-doi-thuc-hien-hop-dong → @namdangit → .plans/gop-db/theo-doi-thuc-hien-hop-dong/plan.md
  Trạng thái: **PHASE 1 XONG — MOCKUP HTML 7 TAB + VERIFY PLAYWRIGHT 1440×900 (02/09/2026)**. Chưa động vào code thật.
  Nguồn: `THEO DÕI THỰC HIỆN HỢP ĐỒNG.docx` (họp 25/08/2026). Màn **mới, độc lập** với `/assign/contracts/{id}`.
  6 tab: Thông tin chung · **Cung ứng** · **Giao hàng & nghiệm thu** · Tài chính (4 tab con) · Thiết kế & giám sát · Bảo hành.
  Khảo sát: module HĐ **đã có sẵn** 4 trạng thái + `sign_date`/`effective_date`/`expiry_date`/`execution_deadline_days`/`EFFECTIVE_COND_*`/`EXEC_BASE_*` + `ContractPaymentTermsTable` + guard `getCanExportAttribute` → mockup bám vào, không vẽ lại.
  Nghiệp vụ lõi tab Cung ứng: `Giữ hàng + Đang đi mua ≥ SL ký` cho từng mã, chưa đủ thì tô đỏ + **chặn tạo YC xuất hàng**.
  ⚠️ Phát hiện lỗi có sẵn ở `mockup-chi-tiet-bao-gia`: `thead` sticky **không bao giờ dính** vì `.tblwrap{overflow-x:auto}` không cuộn dọc (đo `theadTop: -124`) — cần sửa kèm khi port sang code thật.
  **Vòng 2 (02/09/2026):** sidebar thu gọn rail 62px (burger bật/tắt) · **bỏ stepper** (màn chỉ áp dụng HĐ *Có hiệu lực*) · rút nhãn tab bỏ số thứ tự (7 tab vừa khít, dư 0px) · **thiết kế lại khối tổng hợp 7 tab theo mockup `bao-cao-ket-qua-cham-soc-khach-hang-tiem-nang.html`** (card `.rsum` có Thu gọn + box tint `.rsum-blk` + hàng `.rsum-kpi` border-left, track 5px). Sửa lỗi số liệu: tổng *Đang đi mua* 218→**217**, *Đã phân bổ* 1.676→**1.675** (cân đúng 1.675+92=1.767=tổng SL ký).
  **Vòng 3 (02/09/2026):** tab Thông tin chung **bỏ hết summary tài chính** (chỉ theo dõi ở tab Tài chính) · gỡ trùng lặp với thanh tiêu đề (mã HĐ / khách hàng / trạng thái / giá trị / số ngày còn lại — đo được 0 lần trong tab) · **chia lưới thông tin HĐ thành 4 nhóm chủ đề** (6·6·3·3 ô, không nhóm nào lẻ ô).
  **Vòng 4 (02/09/2026):** card đổi tên **Thông tin chung** với 4 nhóm *Thông tin hợp đồng (9 ô) · Thông tin khách hàng (6) · Hiệu lực & thời hạn (9) · File đính kèm (bảng 4 file)* · card timeline → **Tiến độ thực hiện theo các mốc thời gian** · **bỏ hết note điều hướng sang tab khác** (đo 0 lần toàn trang). Không còn bảng nào phải cuộn ngang ở cả 7 tab.
  **Vòng 5 (02/09/2026):** nhóm *Thông tin hợp đồng* 12 ô (**Số hợp đồng đứng đầu**), *Thông tin khách hàng* 9 ô (**Mã KH · Tên KH · MST lên trước**) — **nới nguyên tắc gỡ trùng lặp**: trường định danh vẫn nằm trong nhóm của nó · **tô màu nhận diện 7 tab** (`--tc`/`--tcl`: xanh dương · teal · cam · xanh lá · tím · hồng · hổ phách), chiều cao 7 tab đồng đều 35px, không tràn khung.
  **Vòng 6 (03/09/2026):** bỏ meta *Người lập/Tạo lúc* · thanh tiêu đề thêm **KD phụ trách** · bỏ 4 trường *Mẫu in · Người nhận cảnh báo · Cảnh báo giao hàng · Cảnh báo hết hiệu lực* → nhóm 10·9·6 ô (ô *Thời gian bảo hành* tràn hết hàng để không lẻ dòng; gộp *Ngày bàn giao mặt bằng* vào *Mốc tính thời hạn*).
  **Vòng 7 (03/09/2026):** **mở ô nhập tay** đúng các trường tài liệu ghi bắt buộc — Thông tin chung 6 ô (Ngày ký · Điều kiện hiệu lực · Ngày có hiệu lực · Mốc tính thời hạn · Ngày đạt mốc · Thời hạn thực hiện) + **Ngày hết hiệu lực khoá `TỰ TÍNH`** kèm công thức; Tài chính 5 ô (lý do vượt dự toán — dòng chưa nhập viền đỏ; ngày đạt mốc + nút đính kèm biên bản); Thiết kế 2 ô; Giao hàng 6 ô. **Không** mở nhập ở tab Cung ứng (SL sinh từ phiếu giữ / đơn mua).
  **Vòng 8 (03/09/2026):** **bỏ tab *Hàng hoá ký***, gộp dịch vụ vào tab **Cung ứng & dịch vụ** (2 bảng: phương án cung ứng 9 mã + *Dịch vụ đã ký* 4 gói với % tiến độ & trạng thái hạch toán) → còn **6 tab**; timeline **bỏ chip Đúng hạn ở mốc Ký hợp đồng** (chỉ kiểm soát đúng hạn từ các mốc sau khi ký). ⚠️ Tự bắt lỗi: card dịch vụ chèn rơi ngoài `pane#p3` (hiện ở mọi tab) — đã sửa.
  **Chốt 03/09/2026:** **bỏ hẳn đơn giá / thành tiền / VAT từng đầu mục** — màn theo dõi chỉ giữ số lượng ở cấp đầu mục, tiền chỉ ở cấp tổng (thanh tiêu đề + tab Tài chính).
  **Vòng 9 (03/09/2026):** bảng cung ứng — header có viền đồng nhất thân bảng · dòng *Đang đi mua* thêm **số YCĐH** (PO xuống dòng phụ) · dòng *Giữ hàng* thêm **Hạn giữ** (có chip cảnh báo sắp hết hạn) · cột **Đã về kho → Tồn kho khả dụng** (đổi cả nội dung thành số tồn dùng được, để quyết Giữ hàng hay Đặt hàng) · dòng đủ phương án bỏ nút *Sửa phương án* · bảng chi tiết thêm tiêu đề 8 cột. ⚠️ Tự bắt lỗi: cùng số PO ghi 2 NCC khác nhau giữa tab Cung ứng và Tài chính — đã gán lại theo bảng công nợ NCC.
  **Vòng 10 (03/09/2026):** **logic Hiệu lực & thời hạn chạy thật** — *Kể từ ngày ký* → ngày hiệu lực = ngày ký; *Theo bảo lãnh* → hiện thêm **Số bảo lãnh + Ngày bảo lãnh duyệt**, hiệu lực lấy theo ngày bảo lãnh; *Theo đặt cọc lần đầu* → lấy ngày phiếu thu đặt cọc đầu tiên (nguồn ở tab Tài chính, **nối sau**). Ngày có hiệu lực + Ngày hết hiệu lực đều là ô `TỰ TÍNH` có dòng nguồn/công thức động. Chạy thử 8 kịch bản Playwright.
  **Vòng 11 (03/09/2026):** tab Cung ứng — hàng KPI đổi sang **“Tình hình đặt mua”** (Tổng đặt mua 4 đơn mua · **Số lượng đã về kho 121** · **Số lượng đang mua 96**, 2 ô sau bấm ra **popup chi tiết từng mã**); thêm 2 cột **SL đã xuất / SL còn lại**, dựng lại bảng để **mọi cột sau tính theo SL còn lại** (mã đã giao đủ → trạng thái *Đã xuất đủ*). Cân bằng số học 9/9 dòng, 0 lỗi; tổng 1.767/1.458/309/1/216/217/92.
  **Vòng 12 (03/09/2026):** dòng *Giữ hàng* tình trạng **chỉ còn Còn hạn / Quá hạn** (suy từ Hạn giữ) · **bỏ toàn bộ 7 dòng ghi chú quy tắc** (toàn trang 0 lần chữ “Quy tắc”) · **popup dựng lại theo khung `.ticket-drawer` của mockup Báo cáo CSKH tiềm năng** (drawer trượt phải, header gradient + icon tròn + chip trắng mờ) · khối *Hàng hoá cần cung ứng* đổi **Đã phân bổ → Số lượng đã giao 1.458 (82,5%)**, sửa luôn số cũ 1.675 đã lỗi thời.
  **Vòng 13 (03/09/2026):** popup đổi từ drawer trượt phải sang **`.minutes-modal` căn giữa màn hình** (đúng khung popup của mockup mẫu) · bảng trong popup **cuộn được + tiêu đề cột dính** (`max-height:56vh`) · **Tồn kho khả dụng ≤ 0 thì bỏ nút *Giữ hàng***, chỉ còn *Đặt hàng*.
  **Vòng 14 (03/09/2026):** **tab Tài chính chia 4 tab con** — *Giá trị & thanh toán* · *Công nợ NCC* · *Công nợ KH* · *Dự toán*, mỗi tab con có **thống kê + cảnh báo riêng**; bổ sung **bảng phiếu chi NCC** (7 dòng) và **bảng phiếu thu KH** (6 dòng); tách bảng công nợ cũ thành *điều khoản* (tab 1) và *tình hình thu* (tab 3). Cân bằng số học khớp 100% (phiếu chi = đã trả · phiếu thu = đã thu · tổng 5 đợt = giá trị HĐ).
  **Vòng 15 (03/09/2026):** **tab Giao hàng & nghiệm thu lên vị trí 3** · cột *Nội dung giao* rút thành `N mã · M đơn vị` **bấm ra popup chi tiết mã + SL trong đợt** · demo **1 đợt nhiều PXK** (đợt 2: PXK-1326 + PXK-1331) · cột *Đã giao* **bấm ra popup serial** (mã vật tư không quản lý serial thì popup nói rõ). 12 popup bấm thử toàn bộ, 0 lỗi. ⚠️ Tự bắt 2 lỗi: link serial gắn nhầm cột *SL ký* ở 3 dòng; đợt 3 còn 5 ngày chứ không phải 6.
  **Vòng 16 (03/09/2026):** header popup **dùng chung 1 gradient xanh** `#0a1c3d → #0e7490` (đúng `.minutes-modal__header` của mockup CSKH), bỏ màu theo ngữ cảnh — đo 12/12 popup chỉ còn 1 gradient.
  **Vòng 17 (03/09/2026):** đổi nhãn tab **“Cung ứng & dịch vụ” → “Cung ứng”** (nội dung giữ nguyên).
  **[06/09 wrap up]** Mockup chốt ở **vòng 17**. Mở bằng `file://` (file tự chứa, 0 tham chiếu ngoài) hoặc HTTP **cổng cố định 8700**. Thư mục có thêm `QLHD_mockup.html` = bản sao user tự đặt tên.
  **CÒN:** (a) user duyệt UI mockup vòng 17; (a2) nối ngày đặt cọc thật từ phiếu thu ở tab Tài chính (đang hard-code) + chốt có bỏ ô *NV kinh doanh* trong nhóm HĐ không (đã có ở tiêu đề); (b) mockup nhóm A (trường + luồng 7 trạng thái trong form HĐ) và nhóm C (3 báo cáo) — user chốt làm sau; (c) màn danh sách HĐ đang thực hiện — làm sau.

- **prod-cutover — Đưa `gop_db` lên PROD (1 nhánh, 2 môi trường)** → @cuong61n →
  `.plans/gop-db/prod-cutover/design.md` · `plan.md` ·
  spec `docs/superpowers/specs/gop-db/2026-09-04-prod-cutover-design.md`
  Trạng thái: **SPEC XONG (Phase 0), CHƯA CODE** (2026-09-04).
  Kịch bản: ERP chạy code `master`, HRM chạy `gop_db`, **dùng chung 1 DB gộp**; PROD và dev
  **chung 1 nhánh** — PROD chỉ mở 7 phân hệ HRM đã nghiệm thu, dev thấy đủ để port tiếp.
  ⚠️ **Khảo sát phát hiện bản gộp `local_hrm_erp` đang có lỗi dữ liệu THẬT, âm thầm**:
  FK của ERP **2.313 → 10** (556 bảng có FK còn 7); **736 dòng ERP trỏ NHẦM sang vai trò HRM**
  + 1.820 mồ côi sau khi `ReconcileAuthSeeder` dời `roles.id +100000` mà chỉ remap 4/15 bảng —
  gồm `companies.deputy_role` sai ở **8/8 công ty** (VD: đáng lẽ "Tổng giám đốc" → đang trỏ
  "Quản lý Giải pháp DATKT SG"); `MergeProdSeeder` **DROP 14 bảng ERP** thay bằng bản HRM
  (`majors` 156 dòng → **0**, `areas` → **1/20**, ERP `master` vẫn dùng cả hai);
  `notifications` bị TRUNCATE (154k + 688k → **299**); nhóm `SHARE` ghi đè chéo theo id làm
  **77 khách hàng** bị ghi dữ liệu của khách khác.
  Nguồn lỗi nằm trong `Modules/Timesheet/Database/Seeders/GopDb/` → chạy pipeline đó lên PROD
  sẽ tái hiện y hệt. **Phải vá pipeline + dựng cổng nghiệm thu trước khi cut-over.**
  Đã chốt: cấu hình bật/tắt phân hệ **lưu trong DB (runtime)**, cắt **theo phân hệ** + chặn
  link lẻ; nhánh PROD hiện tại là `tpe`; ranh giới = 17 thư mục `pages/` mới + 3 màn
  (`/assign/contracts`, `/human/districts`, `/human/hamlets`); mức chặn BE **hoãn**.
  **PROD CHƯA gộp DB** (user xác nhận 2026-09-04) → còn kịp vá pipeline trước khi chạy thật.
  ✅ Đã có **cổng nghiệm thu**: `php artisan gopdb:health-check` (`app/Console/Commands/GopDb/HealthCheckCommand.php`)
  — CHỈ SELECT, chạy trên PROD an toàn. `--mode=pre` cảnh báo cái gì sắp mất, `--mode=post` đo cái gì đã hỏng,
  exit code 0/1/2 cắm được vào pipeline deploy. Danh sách nhóm bảng đọc từ `MergeProdSeeder` bằng Reflection.
  Bước tiếp: Phase 1 (vá pipeline gộp) hoặc Phase 3 (ẩn menu PROD) — chờ chọn.

- **finance-bill-adjust-dept — Phiếu kế toán (ERP `bill_adjust_dept` → HRM)** → @khoipv →
  `.plans/gop-db/finance-bill-adjust-dept/design.md` · `plan.md` ·
  spec `docs/superpowers/specs/gop-db/2026-08-28-finance-bill-adjust-dept-design.md`
  Trạng thái: **CODE XONG BE + FE (52/54 task) — CHỜ USER MỞ TRÌNH DUYỆT** (2026-08-28).
  BE 20 file mới + 4 file sửa · FE 9 file mới + 1 file sửa (menu) · 0 bảng mới · 2 quyền mới
  (id 1551-1552) · 4 morphMap bổ sung.
  Kiểm chứng: **150 phiếu ERP / 403 dòng bút toán / 33 cột khớp tuyệt đối với sổ cái ERP**;
  phạm vi quyền khớp SQL 6/6 NV; vòng đời đầy đủ chạy trong transaction rồi rollback;
  4/5 luật validate chặn đúng; 10 endpoint smoke test 200; FE 9/9 compile sạch.
  **ĐÃ TEST PLAYWRIGHT + ĐỐI CHIẾU TRỰC TIẾP VỚI ERP (2026-08-28)**: 20/20 bộ lọc khớp tuyệt đối;
  bấm thật danh sách / sort / phân trang / ghi nhớ lọc / 3 popup / cửa vào từ Phiếu YCĐC /
  duyệt-ghi-sổ / xoá / in / xuất Excel. **Tìm và sửa 7 lỗi** (ô lọc NVKD chết, Excel danh sách
  mất 9/11 cột, cột Phòng ban sai nguồn, bản in lệch ERP 6 điểm, ô chỉ-đọc còn là input, popup
  xuất không đóng, popup hợp đồng trả id thay vì tên). Chứng minh được ô lọc "STK ngân hàng"
  của ERP nổ HTTP 500. Chi tiết ở `plan.md` Phase 10.
  Còn lại: phần chưa kiểm chứng được (nhánh code chết + 2 cửa vào chưa có màn nguồn + phiếu ngoại tệ).
  **Checkpoint 2026-09-30**: fix validate bắt buộc theo skill form-validate — kiểm hết 1 lượt, toast
  chung + tự cuộn tới ô lỗi đầu, câu lỗi bỏ trống đổi thành "Bắt buộc phải nhập" (5 ô), thêm lỗi
  inline Loại tiền + bảng định khoản rỗng. FE only, compile sạch, CHƯA mở trình duyệt.
  Mắt xích cuối của luồng đã port dở: Đề nghị điều chỉnh công nợ / Hạch toán bổ sung → **Phiếu kế
  toán → ghi sổ cái `account_details`**. User chốt *"làm hệt ERP"*: đủ 5 cửa vào tạo phiếu, quyền
  xem 2 cấp, sửa/xóa = Đang tạo + đúng người lập, ô chọn hợp đồng bán lấy **cả `hrm_contracts` lẫn
  `firm_contracts`**.
  ⚠️ Feature này **gỡ ràng buộc "HRM không ghi sổ cái"** mà `finance-bill-adjust-dept-request` từng
  chốt (quyết định #3) — sổ cái dùng chung với cổng ERP, sai/trùng là lệch số kế toán thật.
  Nền: 12.628 phiếu · 33.409 dòng chi tiết · 0 bảng mới · 2 quyền mới · 4 morphMap phải bổ sung.

- org-filter-locked-options → @namdangit → .plans/gop-db/org-filter-locked-options/plan.md
  Trạng thái: **XONG BE + FE, ĐÃ VERIFY PLAYWRIGHT trên :3002/:8003** (2026-08-24). Chưa commit.
  Mục tiêu: bộ lọc chung `V2BaseCompanyDepartmentFilter` (Công ty/Phòng ban/Bộ phận/Nhân viên) có công tắc 🔒 theo TỪNG ô để hiện cả mục đã khoá; mặc định vẫn chỉ hiện mục đang hoạt động.
  BE: `OrgOptionController` + route `GET /api/v1/org-options?type=company|department|part|employee` (trả full kèm `is_locked`); `Employee::getAll($onlyActive = false)` + `userProfile()` gọi `getAll(true)` → store.employees bỏ nhân sự đã nghỉ.
  FE: prop `keepLockedOptions` cho `V2BaseSelect`/`V2BaseSelectInModal`; component lazy load khi bật công tắc, KHÔNG cache danh mục khoá vào Vuex; tắt công tắc vẫn giữ giá trị đang chọn.
  Bước tiếp: commit lên `gop_db`.

- thiet-ke-lai-phan-quyen → @namdangit → .plans/gop-db/thiet-ke-lai-phan-quyen/plan.md
  Trạng thái: **PHASE 1 XONG — ĐÃ CÓ MÀN THẬT TRÊN `hrm-client` + `hrm-api`, VERIFY PLAYWRIGHT 1440** (2026-09-02). Chưa commit.
  Màn: `/admin/roles` (danh sách chức vụ) + `/admin/roles/{id}` (ma trận). Menu: Quản trị hệ thống → Phân quyền. 3 route cũ (`timesheet/setting/roles`, `.../add/{id}`, `human/roles`) đã redirect sang màn mới.
  **Mở rộng phạm vi so với kế hoạch cũ: phục vụ CẢ HRM LẪN ERP** (DB đã gộp). Danh sách gộp 120 chức vụ + cột `Hệ`; form ma trận nạp đúng bộ quyền theo `guard` của chức vụ — KHÔNG cho gán chéo guard (quyền `web` gán vào role `api` sẽ ăn bên HRM nhưng câm bên ERP vì spatie lọc guard), BE chặn bằng validate.
  **Mô hình chốt: 1 DÒNG = 1 `group`** (đo 3 cách trên 1.687 quyền: suy tên 848 dòng · suy+gộp 721 · theo `group` **288**). Ô gói nhiều quyền gốc thành nút `n/N` mở popup nên KHÔNG mất độ mịn: 285 ô checkbox + 200 ô popup. Bất biến `selfCheck()`: **1.687/1.687 quyền có chỗ, không rơi dòng nào**.
  Phân hệ quyền ERP: map `group_category` → registry (`Danh mục`→9 · `Kinh doanh`→23 · `Kho`→21 · `Kế toán`→25 · `Mua hàng`→20 · `CSKH`→24 · `Cấu hình hệ thống`→10). Quyền `api` `type = NULL` (78 quyền Chấm công) quy về type 1 ở BE — trước đó chúng KHÔNG hiện trên màn phân quyền cũ.
  `approve_scope`: `hrm-api/config/permission_scopes.php` khoá theo **permission ID**, khai sẵn **20 bản ghi** (17 quyền ERP + 3 bản HRM của chức năng đã chuyển: `Duyệt hợp đồng` 100041/1141, `TP duyệt đề nghị thanh toán` 100203/1154, `TP duyệt yêu cầu nhập hàng` 100984/1166). 122 quyền duyệt còn lại hiện nhãn `Toàn công ty` + viền đứt ⚠ "chưa khai".
  Verify 18 ca đo bằng số từ DOM/DB, 0 lỗi console — gồm cả **ca không có quyền** (matrix/lưu đều `403`) và **ca chặn chéo guard** (DB không đổi). 3 lỗi tự phát hiện & sửa: sticky chết do `#wrapper`/`.content-page` `overflow:hidden`; dải phân hệ đặt `top` nhầm trên `<tr>`; cột "Quyền đang có" lệch 82 vì đếm cả dòng trỏ quyền đã xoá.
  **[03/09/2026] Màn danh sách chức vụ chuyển sang CHUẨN LIST-PAGE** (1 file FE `pages/admin/roles/index.vue`, chưa commit): `V2BaseFilterPanel` (tìm nhanh + lọc *Hệ*) · `V2BaseDataTable` (title, columns, rowActions, `getNumericalOrder`, cột *Chức vụ* là link mở ma trận, `V2BaseBadge` cho *Hệ*) · `V2BaseButton` trong slot `#actions` · thêm `PageTitleMixin`, gỡ 138 dòng CSS `rl-*`. Sửa kèm lỗi có sẵn: `exportExcel` bỏ sót `guard` nên xuất Excel không theo bộ lọc Hệ. **KHÔNG bật sortable** vì `RoleService::index` chỉ nhận `keyword`+`guard`, sắp xếp cứng `roles.id desc`. ⚠️ Tự bắt 2 lỗi: `V2BaseBadge variant="secondary"` không hợp lệ (25 warning console → đổi `brand`/`muted`); `pageSize=25` không có trong `pageSizeOptions [5,10,20,50,100]` → đổi về 10. Verify Playwright 1440: 0 class `rl-*` còn lại, lọc/tìm/làm mới/phân trang/đổi số dòng/popup/2 nút hành động đều đúng, console 0 lỗi. **Còn treo:** chạy ca không có quyền bằng tài khoản thứ hai.
  **[03/09/2026] Màn phân quyền 1 chức vụ chuyển sang CHUẨN PHÂN HỆ** (3 file, chưa commit): tiêu đề bỏ khối tự chế `pr-head`, đẩy lên **topbar qua `PageTitleMixin`** (`pageTitle` + `pageTitleInfo`) · bộ lọc ma trận `pm-filter` → **`V2BaseFilterPanel`** (tìm nhanh + 3 lọc nâng cao bằng `V2BaseSelect`), tách *Mở tất cả/Thu gọn* và *Cấp hàng loạt* ra thanh `.pm-tools` riêng (thao tác, không phải điều kiện lọc) · nút *Lưu* từ `GrantedPanel` xuống **`V2Footer` sticky** (`submit_form` + `url-back`) — vì `V2Footer` không có disabled nên chốt `!dirty` chuyển vào trong `save()` (toast cảnh báo, không bắn request rỗng), gỡ nút chết + 2 prop `saving`/`dirty` ở `GrantedPanel` · **màu phân hệ về MỘT tông** (`SUBSYSTEM_HUE`, bỏ bảng 12 `HUES`). Verify Playwright 1440: 0 class `pr-*` còn lại · 7 dải phân hệ đo được **1 màu nền / 1 màu chữ / 1 màu viền** · cuộn hết xuống hở 16px **không bị footer đè** (`body.has-v2-footer` padding 66px) · bấm Lưu khi chưa sửa ra toast đúng (chứng minh footer gọi đúng `save()`) · tick 84→104 rồi bỏ tick về 84 · console 0 lỗi. **Còn treo:** chưa chạy POST lưu thật (tránh sửa quyền chức vụ 100123 trên DB local).
  **[03/09/2026] Bố cục màn phân quyền:** bộ lọc **trải trọn chiều ngang** (1195/1205px), panel *Quyền đã phân* **chia màn cùng cấp với bảng** — panel đưa vào slot `side` của `PermissionMatrix`, trong component tách `.pm-split` 2 cột (`.pm-col-main` = công cụ + bảng · `.pm-col-side` = panel), gỡ `.pr-grid`. ⚠️ Tự gây & tự bắt lỗi: `align-items: start` làm cột phải co bằng chiều cao panel → **`position: sticky` của panel mất khoảng dính**, đo được `panelTop: -469` khi cuộn; sửa thành `stretch`. Verify: 2 cột cùng `top=182` không chồng nhau · `thead` dính 60 · panel dính 96→64 khi cuộn · cuộn hết hở 16px không bị footer đè · console 0 lỗi.
  **[06/09 wrap up]** Kiểm lại sau khi session khác sửa thêm `pages/admin/roles/index.vue` + `_id.vue` (05/09 11:15–11:16, khả năng là Phase 2 `code`): **toàn bộ phần chuẩn hoá 2 màn vẫn nguyên và chạy đúng** — list-page 7 cột + phân trang 1–10/119, màn ma trận bộ lọc full width 1267/1277px, 2 cột cùng cấp, 7 dải phân hệ 1 màu, footer 2 nút; **0 class tự chế còn sót**, console 0 lỗi cả 2 màn. Vẫn **CHƯA COMMIT**.
  ⚠️ **Seeder chạy lại 2026-09-02**: quyền `api` 597 → 722. Seeder **xoá 3 quyền khách hàng cũ** (166/168/169) không tạo lại → **49 dòng gán của 12 chức vụ thành mồ côi** (Super admin 15, Admin_TPE 6…). Bộ thay thế là `Quản lý khách hàng` type 9 (id 1517–1522). **Chưa có migration chuyển đổi** — cần quyết định viết migration hay cấp lại tay.
  ⚠️ **2 việc RIÊNG vẫn treo, không phụ thuộc Phase 1:** (a) **89 quyền "ma"** — gate trỏ vào quyền không tồn tại trong seeder nên vĩnh viễn trả `false` (HRM 28/44 chỗ · ERP 61/120 chỗ), danh sách ở `.plans/gop-db/thiet-ke-lai-phan-quyen/gate-quyen-ma.md`; (b) seeder khai **trùng tên** `Quản lý danh mục tiền tệ` (id 1115 và 1117) + `Xem danh mục tiền tệ` (1116 và 1118) — DB hiện KHÔNG có `unique(name,guard_name)` nên seeder chạy lọt, nhưng 2 bản trùng vẫn hiện 2 dòng giống hệt trên màn.
  **[09/09/2026] ĐÃ COMMIT (tài liệu trước đó ghi "chưa commit" là SAI):** `hrm-api` `38f616746` "step 1" (51 file, +2555/−267) · `hrm-client` `b6b4b0763` "step1" (30 file, +2873/−56), cùng ngày 06/09 16:36, nhánh `permiss_manager` (con của `gop_db`), mỗi repo 1 commit ahead, cây sạch, **chưa push**.
  **[09/09/2026] PHASE 3 HOÀN THÀNH 13/13 TASK — 18 commit local, CHƯA PUSH.** `hrm-api` 14 commit (`38f6167..3afdefb9d`+) · `hrm-client` 4 commit (`b6b4b0763..45decc4df`), cây sạch cả 2 repo, nhánh `permiss_manager`.
  **Nghiệm thu:** `permission:audit` 720 quyền khai · **8/10 chốt sạch** (còn chốt1=21 quyền ma, chốt5=37 quyền duyệt — nợ có sẵn) · `phpunit tests/` **67/67** · **seeder chạy THẬT 2 lượt trên `hrm_erp`: checksum KHÔNG ĐỔI**, `api=720 web=965 role_has_permissions=15087` nguyên vẹn · `/admin/roles/8` = **176 quyền (16/135/16/9)** khớp tuyệt đối baseline · ca fail-closed đúng.
  **Kết quả cốt lõi:** seeder permission trước đây KHÔNG AI DÁM CHẠY (3 seeder Finance ghi thẳng trong docblock "KHÔNG chạy file đó" vì nó `delete()` sạch rồi tạo lại — từng làm 49 dòng gán của 12 chức vụ thành mồ côi) nay **chạy nhiều lần vô hại trên DB thật**. Kiến trúc: lớp cơ sở `PermissionSeeder` (7 luật kiểm TĨNH trước khi chạm DB, `updateOrInsert` theo id, không bao giờ xoá, cuối lượt BÁO quyền lạ chứ không xoá) + `TimesheetPermissionSeeder` (78 quyền) + `LegacyPermissionSeeder` (642 quyền/11 phân hệ) + orchestrator ~30 dòng. Chốt 2 hạ **2→0**, thêm chốt **8/9/10**, tất cả đã chứng minh "biết đỏ" bằng tiêm lỗi thật.
  **Gate nay hiểu CẢ `name` LẪN `code`:** 21 file BE (14 bản sao `isCurrentEmployeeHasPermission` + middleware + trait Finance) — KHÔNG gom 14 bản làm một vì chúng khác ngữ nghĩa thật (2 bản lọc `current_company_role`, 12 bản dùng `getAllPermissions()`). Reviewer quét **toàn bộ 1.685 quyền × 2 nhân viên × 2 nhánh dữ liệu**: gọi bằng tên vẫn true, bằng code cũng true, **LOST = 0**. Sau đó 78 hằng số `TimesheetPermission` đổi sang code, **không đụng 253 chỗ gọi**; đối chiếu 78/78 khớp DB.
  ⚠️ **LỖI NGHIÊM TRỌNG chỉ Playwright mới bắt được:** 12 task + >20 lượt review + 67/67 test xanh đều KHÔNG thấy — mở trình duyệt thì **menu Chấm công trả 404 cho người có đủ 78/78 quyền**. `components/menu.js` khai `isShow` bằng hằng số (nay là code), `middleware/checkPermission.js:51` chỉ so `.name`. Vòng sửa 1: 11 file. Re-review tìm thêm `pages/timesheet/dashboard/index.vue` tự định nghĩa hàm kiểm quyền riêng → **4 thẻ thống kê bị ẩn IM LẶNG**; vòng 2 chữa nốt + phòng ngừa `hub.js` (dùng chung 16 phân hệ). **Bài học: "vào được trang" KHÔNG chứng minh gate bên trong còn sống — phải đo nội dung render ra DOM.**
  ⚠️ **4 lỗi trong chính spec/plan, do review bắt:** (a) `MD5(GROUP_CONCAT(...))` bị MySQL cắt ở **1024 byte** trong khi chuỗi thật **302.131 byte** → mọi phép "khớp" trước đó là GIẢ, phải `SET SESSION group_concat_max_len` cùng kết nối; (b) chú thích "mảng PHP không cho trùng khoá" SAI — PHP nuốt im lặng dòng trùng id, đã đổi sang soi mã nguồn + **fail-closed khi mất khả năng soi**; (c) test mẫu dùng model không implement `Authenticatable`; (d) `expectsOutputToContain()` chỉ có từ Laravel 9.
  ⛔ **3 seeder Finance CỐ Ý KHÔNG đăng ký vào orchestrator** (ngược bản spec đầu, đã sửa spec+plan): `AdditionAccountingRequestPermissionSeeder` khai id **1177–1180**, mà trên DB đó là 4 quyền phân hệ Giao việc (`type=4`), **1179/1180 mỗi cái có 2 dòng gán thật** (role 18, 100124) → gọi vào là âm thầm đổi ý nghĩa quyền đang dùng. Cả 3 **không kế thừa `PermissionSeeder`** (kế thừa `Seeder` trơn + `const PERMISSIONS`) nên **10 chốt không bảo vệ chúng** — đây là đường DUY NHẤT còn lại có thể phá dữ liệu quyền. Xử lý đúng: cấp lại id theo dải finance **2700–2799** rồi mới đăng ký (task riêng).
  🔎 **[10/09/2026] NGHIỆM THU VỚI USER — 2 lỗi phát hiện thêm, ĐÃ SỬA** (`hrm-client` `1be777456` + `80ca37862`, nâng client lên 7 commit). User hỏi *"quyền Phân ca chưa thấy ở bản mới"*. Kết quả điều tra: **KHÔNG mất quyền** (78/78 quyền Chấm công đều trong ma trận, 3 quyền phân ca 412/413/414 đủ cả) nhưng **UI giấu mất**: BE gom 3 quyền thành 1 mục "Phân ca" 3 cấp → FE có quy tắc `>1 mục → nút n/N` nên *1 mục 3 cấp* rơi vào nhánh **checkbox trơn KHÔNG NHÃN, KHÔNG TOOLTIP**, mà lại nằm ở cột "Quyền khác" — cột duy nhất không suy được tên từ tiêu đề. Đo toàn hệ: **23 ô** kiểu này, 1 ô giấu nhiều cấp.
  ⚠️ **Lỗi thứ hai nghiêm trọng hơn: tự hạ cấp quyền âm thầm.** `itemPatch()` khi bật mục có phạm vi thì thêm cấp **hẹp nhất** + xoá các cấp còn lại. Ngữ nghĩa 3 quyền phân ca là **thang loại trừ** (gate xét công ty → phòng ban → bộ phận, trúng trước thì dừng), nhưng dữ liệu thật có **12/15 cặp (chức vụ × công ty) đang giữ CẢ 3 cấp** (Super admin 5 công ty, Admin_TPE, Admin_CN Sài Gòn/Vinh/Hải Phòng, HCNS_CN Sài Gòn) → một cú **"Cấp tất cả"** hạ quyền phân ca của họ **từ toàn công ty xuống chỉ bộ phận**, KHÔNG mở popup nên không ai biết. (Mở màn rồi bấm Lưu mà không đụng gì thì an toàn — có chốt `dirty`.)
  **Đã sửa theo 2 hướng user chốt:** (1) mọi checkbox đơn có **tooltip tên quyền gốc**, mục **nhiều cấp** đổi thành **nút `n/N`** mở popup chọn phạm vi — đo thật role 19: nút `3/3`, tooltip *"Phân ca — 3 cấp: Công ty · Phòng ban · Bộ phận"*; (2) **không tự hạ cấp** — bật lại mục ĐÃ có quyền thì giữ nguyên cấp đang có, chỉ mục CHƯA có quyền mới mặc định cấp hẹp nhất. Áp cho **cả hai** đường: `PermissionMatrix.itemPatch()` và `ItemListModal.toggle()` (nút bật-tất-cả trong popup — lỗ hổng thứ hai). `pickLevel()` giữ nguyên vì đó là user chủ động chọn bậc.
  🔴 **[10/09/2026] LỖ HỔNG CÓ SẴN phát hiện khi trả lời user — CHƯA SỬA, chờ quyết:** quyền **"Quản lý ca làm việc" (id 8)** chỉ có tác dụng ở FE (ẩn/hiện nút Thêm mới · Sửa · Khoá · Mở khoá · Xoá ở `/timesheet/timeworking/working-shift`, và chặn vào màn thêm/sửa ca). **BE KHÔNG kiểm quyền này ở đâu cả** — grep cả tên lẫn code trong `hrm-api` ra 0 chỗ, và nhóm route `Modules/Timesheet/Routes/api.php:80-89` chỉ có `auth:api`, không `checkPermission` → **ai đăng nhập được cũng gọi thẳng API để thêm / xoá / khoá ca làm việc**. Vi phạm 2 quy định CLAUDE.md ("FE không được coi là đã chặn"; route store/update/destroy/toggle phải gắn `checkPermission`). **KHÔNG do Phase 3** (Phase 3 không đụng route, `git log` xác nhận). Vá đề xuất: gắn `checkPermission:CA_LAM_VIEC_MANAGE` cho 3 route ghi, giữ route đọc; rà 9 chức vụ đang giữ quyền trước khi siết. (Lưu ý đính chính: hệ thống KHÔNG có quyền tên "Quản lý phân ca"; id 8 là quyền ĐỊNH NGHĨA ca làm việc, còn 412/413/414 là quyền XẾP nhân viên vào ca — hai việc khác nhau.)
  📌 **Quy tắc id quyền MỚI (chốt Phase 3):** `2000 + (type−1)×100`, rộng 100 (timesheet 2000–2099 · payroll 2100–2199 · human 2200–2299 · assign 2300–2399 …); dải **1565–1999 để trống** làm đệm cho nhánh chưa merge. Quyền cũ giữ nguyên id lộn xộn. `permission_scopes.php` nay khoá **hai kiểu**: 11 quyền HRM theo `code`, 17 quyền ERP theo `id`.
  **Việc PHẢI làm trước khi tách phân hệ tiếp theo:** (1) sửa **14 dòng Transformer** Training/Assign (`getAllPermissions()->pluck('name')` truyền xuống `canXxx()`) — chưa hỏng vì 0 dòng chạm quyền Chấm công, nhưng vỡ ngay khi đổi hằng số của chính 2 module đó; (2) **37 quyền duyệt chưa khai `approve_scope`** (chốt 5) — nợ DUY NHẤT cấp quyền RỘNG hơn dự kiến, ngược fail-closed.
  ⚠️ `.env` đã đổi `DB_DATABASE` `hrm_tpe` → **`hrm_erp`** (DB gộp). Dump an toàn 643K + bản `.env` cũ nằm trong scratchpad session.
  Spec Phase 3: docs/superpowers/specs/gop-db/2026-09-09-seeder-permission-cau-truc-design.md (mục **7b** = lý do không đăng ký Finance) · Plan: mục "Phase 3" cuối `.plans/gop-db/thiet-ke-lai-phan-quyen/plan.md` · Ảnh: `.plans/gop-db/thiet-ke-lai-phan-quyen/screenshots/2026-09-09-phase3-admin-roles-8.png`
  Lịch sử: **[09/09/2026] mở Phase 3** — brainstorm + spec + plan 13 task. 6 quyết định chốt: seeder phục vụ **cả cài mới lẫn đồng bộ DB đang chạy** · quyền DB không còn khai thì **chỉ BÁO, không xoá** · upsert khoá theo **`id`** (đo được: 590 id chung giữa `hrm_tpe` và `hrm_erp`, **0 id lệch tên**), `code` là khoá duy nhất thứ hai · **1 file seeder / phân hệ** đặt trong module · id quyền mới theo công thức **2000 + (type−1)×100**, chừa trống 1565–1999 làm đệm · gate nhận **cả name lẫn code**, sửa **cả 14 bản sao + middleware + trait Finance + 3 hàm FE**, KHÔNG gom 14 bản (2 bản lọc `current_company_role`, 12 bản dùng `getAllPermissions()` — khác ngữ nghĩa thật).
  Quyền cũ **giữ nguyên 100%** đợt này (user tự rà lại theo từng màn sau); ngoại lệ duy nhất là bỏ 2 dòng khai trùng tiền tệ 1117/1118 — không bỏ thì seeder không chạy nổi.
  ⚠️ 3 cái bẫy đã ghi vào spec/plan: (a) `PermissionAuditService::declaredPermissions()` đọc seeder bằng **regex `Permission::create`** → tách file mà quên sửa là báo 78 quyền ma GIẢ, mốc kiểm chứng "722 quyền khai, chốt 1 vẫn 21"; (b) 644 quyền legacy phải khai thêm **`code` + `type` theo dòng**, không thì DB cài mới có `code = NULL` (unique cho phép nhiều NULL → **không nổ**, chỉ âm thầm chết mọi gate theo code); (c) bỏ `delete()` phải làm **cùng lượt** với tách file, không thì ai chạy seeder cũ sẽ xoá sạch 78 quyền Chấm công.
  ⚠️ `.env` đang trỏ `DB_DATABASE=hrm_tpe` — DB HRM thuần (593 quyền, **chưa có cột `code`**). DB gộp đúng là **`hrm_erp`** (965 web + 720 api, code backfill đủ). Task 1 đổi `.env` + `mysqldump` 2 bảng trước khi chạy gì.
  Số nền đo 09/09: audit 722 quyền khai · chốt 1 = 21 quyền ma (Assign 8 · Decision 6 · Training 5 · Human 2, **Chấm công 0**) · chốt 2 = 2 · chốt 5 = 37 · phpunit **7/7 xanh**. Còn dùng chuỗi tên quyền: BE Assign 235 · Training 156 · Human 79 · Payroll 35 · Decision 33 · Rice 16 · Finance 5; FE 365 chỗ.
  Spec Phase 3: docs/superpowers/specs/gop-db/2026-09-09-seeder-permission-cau-truc-design.md · Plan: mục "Phase 3" cuối `.plans/gop-db/thiet-ke-lai-phan-quyen/plan.md`
  Bước tiếp: user rà màn thật → chốt hình → viết e2e tự động; rà gate 122 quyền duyệt để khai `approve_scope`.

- menu-quan-ly-cong-viec → @namdangit → .plans/gop-db/menu-quan-ly-cong-viec/plan.md
  Trạng thái: **IMPLEMENT XONG + VERIFY PLAYWRIGHT 1440 — ĐÃ COMMIT + PUSH lên `gop_db`** (2026-08-10).
  Mục tiêu: đưa phân hệ Quản lý công việc (`assign`) + Đào tạo (`training`) sang sidebar hub navy+teal như các phân hệ mới.
  **Phase 2 (Đào tạo):** thêm `'training'` vào `HUB_SUBSYSTEMS` (training không có nút lẻ → chỉ 1 dòng). Verify `/training/courses`: rail "ĐÀO TẠO" + 12 nhóm, panel bung OK. Cùng file `hub.js`.
  Đã làm: (1) thêm `'assign'` vào `HUB_SUBSYSTEMS`; (2) 3 màn lẻ cấp 1 (my-todo/my-job/tasks daily-report) → nút rail đi thẳng qua `deriveHubNavLinks`+`hubNavLinksFor` (hub.js) + render trong `SaleHubSidebar.vue`, KHÔNG đổi mảng groups; (3) 6 nhóm ERP xám mờ tự động. Dashboard overview ngoài phạm vi.
  Verify: assign my-todo rail navy+teal + 3 nút lẻ + highlight đúng; click nhóm bung panel (12 chức năng); nhóm ERP xám; regression Bán hàng (/sale/dashboard) 0 error, không nút lẻ.
  File đụng: `components/subsystem-menu/hub.js`, `components/sale/SaleHubSidebar.vue`.
  Bước tiếp: user review giao diện → OK thì commit 2 file lên `gop_db`.
  Spec: docs/superpowers/specs/gop-db/2026-08-10-menu-quan-ly-cong-viec-design.md | Tóm tắt: .plans/gop-db/menu-quan-ly-cong-viec/design.md

- ke-hoach-phat-trien-thi-truong → @namdangit → .plans/gop-db/ke-hoach-phat-trien-thi-truong/plan.md
  Trạng thái: **THÊM FILE BÁO CÁO THỨ 2 — "Báo cáo tổng hợp nhu cầu khách hàng" (Task 60→66)** (wrap up 2026-08-20, verify Playwright 1440, 0 lỗi console). Desktop DONE, chờ user review; RESPONSIVE vẫn hoãn.
  **File MỚI:** `bao-cao-ket-qua-cham-soc-khach-hang-tiem-nang.html` (xem qua `python3 -m http.server 8952` trong thư mục feature) — layout bám ảnh Excel "Báo cáo tổng hợp nhu cầu khách hàng", style tái dùng nguyên token + component của file báo cáo meeting. Nội dung: **toolbar 7 bộ lọc** (Kỳ xem theo thời gian bắt đầu họp · Lĩnh vực KD · Khách hàng · cascade Công ty ▸ Phòng ban ▸ Bộ phận ▸ Kinh doanh chủ trì) · **KPI** (tổng nhu cầu / tổng giá trị đầu tư / khách hàng / chưa có dự án TKT) + 3 khối phân bổ · **bảng outline 3 cấp** `I` Lĩnh vực KD → `1` Thị trường → `1.1` Khách hàng, 10 cột, sticky header + TỔNG CỘNG · **2 chế độ cột** (CHI TIẾT 10 cột ↔ TỔNG HỢP 4 cột, ẩn hết cột rỗng) · nút **"+ TẠO MỚI"** cột Dự án TKT → popup tạo dự án (mã `TKT.YYYY.<viết tắt KH>`) → trạng thái **"Đã lập dự án TKT"** · **click tên meeting → drawer chi tiết meeting** (khung `.ticket-drawer` của file báo cáo meeting, 4 khối + nút Tạo dự án TKT) · Xuất Excel + In báo cáo (tổng hợp/chi tiết, A4 ngang) bám chế độ đang xem · data demo **26 nhu cầu / 18 KH / 4 lĩnh vực / 3 thị trường**.
  Treo thêm: chốt Lĩnh vực KD có cần **chọn nhiều** không (hiện select đơn theo yêu cầu "dùng đúng select như file mẫu", ảnh Excel ghi "select chọn nhiều").
  **File báo cáo ĐỘC LẬP:** `bao-cao-ket-qua-meeting-theo-thi-truong.html` (xem qua `python3 -m http.server 8931` trong thư mục feature). File `...-mockup-meeting.html` nay chỉ còn **2 tab** (Công việc của tôi · Lịch meeting) — tab 3 đã gỡ.
  **Task 44→59 (2026-08-19):** bảng OUTLINE 3 cấp `I / 1 / 1.1` (bỏ rowspan) + cột STT · **2 chế độ cột**: TỔNG HỢP (mặc định tới cấp Khách hàng, mỗi phòng ban 1 cột + Tổng, ẩn cột chi tiết; dòng meeting hiện dấu tick, dòng nhóm hiện số) ↔ CHI TIẾT (13 cột) · cột **Phòng ban** (của người chủ trì) + bộ lọc cascade **Công ty ▸ Phòng ban ▸ Người chủ trì** (lọc phòng/công ty → chỉ hiện cột phòng đó ở bảng/summary/Excel/bản in) · **sắp xếp mọi cột dữ liệu** (từ "Thời gian" sang phải, asc→desc→mặc định; giữ cấu trúc nhóm) · **sticky** hàng tiêu đề + dòng TỔNG CỘNG (dời lên đầu bảng) · click cả dòng meeting → panel chi tiết (drawer của Lịch meeting) · click số ở dòng TỔNG CỘNG → **popup danh sách meeting** kèm nút In + Xuất Excel riêng · **nút In báo cáo** (popup chọn In tổng hợp / In chi tiết, A4 ngang, bám bộ lọc) · **dải tổng hợp thiết kế lại** (4 ô KPI + thanh xếp chồng trạng thái + thanh ngang phòng ban/thị trường), bộ lọc chuyển LÊN TRÊN dải này + nút Ẩn/Hiện tổng hợp · bỏ hẳn nhận dạng "KH mới", tên meeting chữ thường, tăng tương phản 3 cấp màu · **data demo 30 meeting / 11 KH / 3 thị trường** (Hà Nội 14 · TP.HCM 8 · Đà Nẵng 8), phòng ban cân đối 11/11/8.
  Treo: chốt tên 2 công ty demo (tạm Tân Phát ETEK / Tân Phát Sài Gòn) · xử lý bản copy lệch `quan_ly_cong_viec_ca_nhan.html`.
  **Task 43 (2026-08-11):** cột Khách hàng nâng thành ô gộp `rowspan` (đặt sau Thị trường, bỏ khỏi từng dòng meeting, header vẫn 13 cột) → nhóm meeting theo khách hàng; meeting trong 1 KH xếp **cũ→mới**; KH mới vẫn nổi đầu; ô gộp giữ badge KH mới + nút "Xem lịch sử meeting"; Xuất Excel đồng bộ thứ tự. Chỉ sửa `...-mockup-meeting.html` (bản copy `quan_ly_cong_viec_ca_nhan.html` nay đã LỆCH). Helper mới: `groupTicketsByCustomer()`/`buildCustomerGroupCellHtml()`.
  → File chính `...-mockup-meeting.html` (bản copy `quan_ly_cong_viec_ca_nhan.html`): **3 tab** — (1) **Công việc của tôi** (My To Do, tab đầu mặc định: Task/Issue/Cá nhân, nhóm theo thời gian thu gọn/mở rộng đúng màn thật) · (2) **Lịch meeting** (màu nền thẻ theo trạng thái, nút Thêm meeting, drawer nút theo trạng thái) · (3) **Kết quả meeting theo thị trường** (bảng + lọc Thị trường/Trạng thái/Loại/Kỳ + Xuất Excel + KH mới phát triển + cột Dự án TKT + chấm công GPS chỉ Hoàn thành + summary lưới text). Bản `...-mockup.html` (gốc 3 loại) giữ nguyên.
  File: `ke-hoach-phat-trien-thi-truong-mockup.html` (self-contained). Style navy+teal đồng bộ menu Bán hàng.
  **PIVOT v2:** bỏ tab → **1 màn LỊCH phiếu công việc** (Tháng/Tuần). 4 loại phiếu thẻ màu: Phiếu công tác (teal) · Meeting (xanh dương) · Phiếu giao việc (tím) · Task (cam), mỗi thẻ = màu loại + giờ + badge trạng thái (Chờ duyệt/Đang thực hiện/Hoàn thành/Từ chối). 32 phiếu mock.
  Toolbar: Tháng/Năm · Phòng ban · Nhân viên · Người theo dõi · Thị trường · **Loại phiếu · Trạng thái** · Tìm kiếm + **Xóa lọc** — TẤT CẢ lọc thật (re-render lịch + 4 box đếm theo loại). Click thẻ → popover → "Xem chi tiết" → drawer đầy đủ. Đã BỎ footer Đánh giá/Ghi chú.
  v1 (2 tab: accordion thị trường + KPI trạng thái KH) giữ làm phụ lục trong spec.
  **Phase 6 (bám style thật + visual):** khảo sát UI thật `/sale/quotations` → dựng lại filter theo `V2BaseFilterPanel` (card trắng + header teal + quick search + [Tìm kiếm]/[Làm mới] + khối nâng cao lưới 4 cột), lọc AND chạy đúng; 4 box compact; calendar nâng cấp header teal + phân biệt cuối tuần/hôm nay.
  **Phase 7 (tinh chỉnh — feedback lần 2):** (1) chip góc phải = **lọc nhanh theo loại**. (2) **Summary ngữ cảnh**: Loại=Tất cả→box; Loại=1 loại→dải breakdown. (3) **De-bold** chữ ô ngày. (4) **Thiết kế lại** hôm nay/T7/CN tinh tế.
  **Phase 8 (bám dữ liệu THẬT — khảo sát app):** BỎ Phiếu giao việc → **3 loại** (Phiếu công tác/Meeting/Task). Mỗi loại dùng **trường + trạng thái THẬT** khảo sát từ `/assign/assign_business`, `/assign/meeting`, `/assign/tasks`: Công tác(6 tt)/Meeting(4)/Task(4+Quá hạn). Card/popover/drawer đổ đúng bộ trường riêng theo loại; badge màu semantic. Filter Trạng thái **động theo loại**; summary breakdown theo bộ trạng thái thật của loại. Verify Playwright 1440. (Data spec: mục 3B/5B/9B.)
  Concern nhỏ chờ user: khi lọc đồng thời Loại + 1 Trạng thái, dải breakdown chỉ còn 1 mục ≠0.
  **Phase 9 (single-user + gọn filter):** BỎ card bộ lọc trên; màn theo dõi **1 user** (topbar "Lịch công việc — Nguyễn Văn A"); chỉ giữ **Thị trường + Trạng thái** trong **header card calendar**.
  **Phase 10 (màu + card + data + summary):** (1) Task KHÔNG lọc theo Thị trường (chip Task → disable Thị trường). (2) Đổi màu 3 loại tương phản mạnh: công tác `#0d9488` / meeting `#4f46e5` / task `#ea580c`. (3) Thẻ item: dòng1 **icon tròn loại** + tiêu đề, dòng2 **thời gian "Từ - Đến"** + badge trạng thái. (4) Data demo chuẩn: ngày tương lai KHÔNG Hoàn thành/Quá hạn. (5) Summary chọn 1 loại thành **stat-card ấn tượng** (số lớn + pills trạng thái). Verify Playwright 1440.
  **Phase 11 (drawer):** Bỏ popover — click thẻ mở **thẳng drawer**; redesign drawer ấn tượng (header banner gradient theo loại + khối card per-type, meeting có link Meet); **thu nhỏ font + nén gọn** drawer (460px). Verify Playwright 1440.
  **Bổ sung filter:** "Loại meeting" (`#filter-meeting-type`) chỉ hiện khi chọn Meeting (Tất cả + 8 loại distinct), lọc thật, ẩn/reset khi đổi loại — cùng cơ chế disable Thị trường cho Task.
  **Phase 12 (phiếu nhiều ngày):** thêm `endDate` + phiếu multi-day 3 loại (có vắt tuần). View Tháng: **thanh trải** theo lane toàn cục, cắt theo tuần, bo góc/mũi tên ‹› khi còn tiếp, DOM 6 khối tuần (lane layer + day layer chung grid → thẳng hàng). View Tuần: span cột dải "Cả ngày". Drawer "Từ dd/MM – dd/MM", đếm 1 lần/phiếu. Sau đó: multi-day NẰM DƯỚI số ngày, "+N khác" chỉ khi >3, nền transparent bớt chói, **border chia ngày rõ** (liền mạch qua 3 lớp). Verify Playwright 1440.
  **Phase 13 (biến thể CHỈ-MEETING):** clone `...-mockup-meeting.html` (bản gốc 3 loại giữ nguyên) rồi rút gọn về chỉ Meeting: bỏ 3 chip/legend/logic loại, filter luôn hiện Thị trường+Trạng thái(meeting)+Loại meeting, summary luôn stat-card Meeting, topbar "Lịch Meeting", màu indigo, giữ multi-day/drawer/border. Verify Playwright 1440.
  **2 file mockup:** `...-mockup.html` (3 loại, meeting = **tím** indigo) + `...-mockup-meeting.html` (chỉ Meeting, màu = **xanh ngọc** `#06b6d4`). Đã thêm Tên khách hàng trên thẻ (cả 2). Chạy qua http.server (vd port 8912).
  **Bản meeting — 2 TAB:** (1) **Lịch meeting** (calendar như cũ) · (2) **Meeting theo thị trường** = **BẢNG** meeting-centric (theo mẫu mới): header 2 tầng navy, gộp rowspan **Thị trường**; cột: Meeting(Tên/Loại/Thời gian/Địa điểm) · Người chủ trì · Thành phần tham gia(Khách hàng/Thành phần công ty/Thành phần bên KH) · Kết quả meeting(Trạng thái/Biên bản họp-Lý do huỷ). Mỗi meeting 1 dòng; địa điểm online→"Trực tuyến"+link. Field `ketQua`, `nguoiChuTri`, `bienBan`.
  **Bảng tab2 tinh chỉnh (Task 32):** header 2 hàng đồng màu navy; Thị trường = **tỉnh/thành** (bỏ vùng miền + bỏ meeting nội bộ khỏi tab2); chỉ click **Tên meeting** (link) mở drawer; trạng thái dạng **badge**; meeting **Hoàn thành → nút "Xem biên bản" → popup biên bản** đúng mẫu app thật (bảng Nội dung-vấn đề/Phương án xử lý/Người đề xuất/Người thực hiện/Hạn dự kiến + Kết luận cuộc họp); summary thêm **thống kê theo thị trường**.
  **Tinh chỉnh (Task 33):** summary 2 nhóm "Theo trạng thái" + "Theo thị trường" cùng 1 hàng; header bảng tab2 = màu header lịch (teal); +3 meeting Hoàn thành có thị trường (4 nút "Xem biên bản"); thành phần Cty/KH = **chip avatar**; drawer chi tiết: nhãn + tiêu đề khối **chữ thường** (bỏ uppercase), font nhỏ, ít bold.
  **Task 34:** Thành phần công ty = chip **avatar**; Thành phần bên KH = tên + **chức vụ**; ô Khách hàng có nút **"Xem lịch sử meeting"** → popup liệt kê các lần meeting với KH đó.
  **Phase 15 (2026-08-10):** (Task 35) popup lịch sử meeting sort mới→cũ + cột nhân sự + header teal chung + nút Xem biên bản. (36) header bảng 1 cấp + cột "Phiếu công tác/Lịch sử chấm công" (popup chấm công GPS tab theo người) + hover row đậm hơn. (37) lọc Thị trường/Trạng thái/Loại + **Kỳ** (Hôm nay/Tuần/Tháng/Quý/Năm/Tuỳ chọn) + **Xuất Excel**. (38) nút "Thêm meeting" quick-add + drawer nút theo trạng thái (Sửa/Duyệt/Xem biên bản). (39) **KH mới phát triển** (badge+highlight, đưa lên đầu) + cột **Dự án TKT** (chỉ Hoàn thành). (40) summary nhóm Tổng hợp (dự án/KH mới/tỷ lệ HT) + đổi **lưới text** (bỏ chip); chấm công CHỈ meeting Hoàn thành; đổi tên tab2 → "Kết quả meeting theo thị trường". (41) thêm tab **Công việc của tôi** (My To Do) làm tab đầu + đổi tên màn **"Quản lý lịch làm việc cá nhân"** + topbar gọn; group thu gọn/mở rộng đúng `TodoGroupHeader.vue`/`TodoMainList.vue`; chỉ Task/Issue/Cá nhân. (42) lịch meeting **màu nền thẻ theo trạng thái**.
  Bước tiếp: user review desktop → chỉnh → chốt (có tách file riêng cho "Công việc của tôi"?) → responsive → port Vue + đồng bộ My To Do với data thật.
  Spec: docs/superpowers/specs/gop-db/2026-08-08-ke-hoach-phat-trien-thi-truong-design.md | Tóm tắt: .plans/gop-db/ke-hoach-phat-trien-thi-truong/design.md

- menu-ban-hang → @namdangit → .plans/gop-db/menu-ban-hang/plan.md
  Trạng thái: **PORT STYLE "CHỐT" VÀO CODE THẬT — DONE + VERIFY PLAYWRIGHT** (wrap up 2026-08-08). Client nhánh `update_sidebar_menu` (con `gop_db`), API `menu_phan_he_2026`. Tất cả CHƯA commit.
  Áp style navy+teal (port từ mockup chi-tiet-bao-gia) cho **14 phân hệ hub** (`HUB_SUBSYSTEMS`) qua `.sale-theme`, KHÔNG sửa V2 chung:
  · Sidebar navy + ribbon lụa (bg data-URI) + box tên phân hệ sát đỉnh nổi bật + icon phân hệ tô trắng glow + **màu icon menu theo mockup** (palette `CAT_COLORS`).
  · Topbar navy gradient + **wave line sáng mép dưới** (`::after`). Header bảng **#20d9ea** (gradient nhẹ + viền + `nowrap`). Tiêu đề card teal.
  · Panel menu: icon ngữ cảnh cấp 2 (`SCAT_ICONS` trong `SaleHubSidebar.vue`) + nền gradient + accent **xanh** đồng bộ (override `--acc`).
  · Form báo giá (tạo/sửa/xem): Thông tin chung lưới ô + "Loại tiền tệ" 1 dòng + **chip Bảng giá (xanh) / Giảm giá (cam)** + Giảm giá đưa lên header card "Chi tiết báo giá".
  File đụng: `assets/scss/sale-theme.scss`, `components/sale/SaleHubSidebar.vue`, `pages/sale/quotations/_id/index.vue` (client) + `Modules/Assign/Routes/api.php` (API — **alias route `sale/quotations`** fix 404 "không tìm được báo giá": FE gọi sale/quotations nhưng BE chỉ có assign/quotations).
  Bước tiếp: user review 14 phân hệ hub + form báo giá → OK thì báo @junfoke + commit/merge về `gop_db`; BE làm migration route `sale/*` đúng bài (thay cho alias tạm).
  Spec: docs/superpowers/specs/gop-db/2026-08-04-menu-ban-hang-design.md | Tóm tắt: .plans/gop-db/menu-ban-hang/design.md

- mockup-chi-tiet-bao-gia → @namdangit → .plans/gop-db/mockup-chi-tiet-bao-gia/plan.md
  Trạng thái: **MOCKUP ĐÃ QUA 6 PHASE TINH CHỈNH UI — chờ duyệt/định hướng tiếp** (2026-08-06, nhánh `gop_db`).
  File mockup HTML tĩnh mô phỏng màn Chi tiết báo giá thật (`/assign/quotations/80` = BG-2026-00080, *Đang tạo*):
  `chi-tiet-bao-gia-mockup.html`, self-contained (inline CSS + SVG, không CDN). Đủ 8 khối + menu flyout đầy đủ (port từ menu-mockup).
  Đã tinh chỉnh qua các phase (xem plan.md P0–P6):
  · **Màu nhận diện = NỀN màn chọn phân hệ** (navy `#0a1c3d→#1e57a0` + chủ đạo `#2E71C3`), KHÔNG dùng màu nhóm tím.
  · Topbar + sidebar navy hiện đại: glow mềm, active pill phát sáng, icon menu mỗi mục 1 màu.
  · Nền sidebar: **bó ~44 đường sóng ribbon** (SVG sinh bằng script, giống ảnh minimalistic gradient wave user gửi).
  · Card Thông tin chung **thu gọn được** (chevron → summary 1 hàng → đẩy bảng lên).
  · Tiêu đề card teal `#0a99a7`; header bảng teal nhạt + chữ teal (phương án B); button primary/outline/ghost.
  Verify bằng Playwright (qua http.server, Playwright chặn file://). Chạy tại `http://127.0.0.1:8899/`.
  Mục đích: SÂN THỬ NGHIỆM UI — CHƯA áp vào code thật; việc áp vào Vue thật thuộc `update-style-ban-hang`.
  Bước tiếp: tinh chỉnh bó sóng/animation/responsive, hoặc chốt để chuyển sang áp code thật.
  Spec: docs/superpowers/specs/gop-db/2026-08-06-mockup-chi-tiet-bao-gia-design.md | Tóm tắt: .plans/gop-db/mockup-chi-tiet-bao-gia/design.md

- update-style-ban-hang → @namdangit → .plans/gop-db/update-style-ban-hang/plan.md
  Trạng thái: **✅ DESIGN + SPEC + PLAN ĐÃ DUYỆT — chưa code (chờ chạy Phase 0 / note phần đầu tiên)** (2026-08-06, nhánh `gop_db`).
  Đổi style màn Bán hàng thật (`pages/assign/*`, dùng component V2 chung) theo **MISA**, **Cách A**: gate `.sale-theme` ở `default-sidebar.vue` (`isSaleSubsystem`) + 1 file `assets/scss/sale-theme.scss` (tokens teal từ demo kế toán). Chỉ Bán hàng, portable sau. KHÔNG sửa V2 dùng chung. Working mode: tăng dần theo ảnh MISA user note, verify Playwright.
  Plan: Phase 0 (Task 0.1–0.4 setup scaffold, cụ thể) + Phase 1+ backlog (bảng/filter/nút/badge/card/topbar — cụ thể hoá khi user note).
  Bước tiếp: chạy **Phase 0** → chờ user note phần đầu tiên (ảnh MISA + tên thành phần).
  Spec: docs/superpowers/specs/gop-db/2026-08-05-update-style-ban-hang-design.md | Tóm tắt: .plans/gop-db/update-style-ban-hang/design.md

- redesign-man-chon-phan-he → @namdangit → .plans/gop-db/redesign-man-chon-phan-he/plan.md
  Trạng thái: **CODE DONE + ĐÃ VERIFY TRÊN APP THẬT** (2026-08-03, nhánh `menu_phan_he_2026`). Còn: báo @junfoke + merge về `gop_db`.
  Thiết kế lại giao diện màn chọn phân hệ (`pages/index.vue`) sang **bố cục BÔNG HOA** trên nền xanh gradient tối:
  **nhụy tròn** ở giữa (hexagon TP pulse + vòng conic 4 màu xoay + **3 nhị** = lõi Thông tin NS/Danh mục/Quản trị, BỎ ERP),
  **4 cánh** = 4 nhóm nghiệp vụ (panel kính mờ, mũi nhọn hướng tâm, màu riêng, tagline, bỏ số thứ tự), gân sáng nối tâm→cánh,
  hiệu ứng glass/glow/float/hover. CHỈ đổi trình bày, registry vẫn là nguồn dữ liệu. Đã sửa: `subsystems.js` (`tagline`/`desc`/`erpGhost`/`erpLink`),
  `pages/index.vue` (viết lại bố cục hoa), `layouts/system.vue` (nền tối; chỉ index.vue dùng).
  ⚠️ 2 điểm đã xử lý: (1) **ghi đè có chủ đích** quyết định "ẩn hẳn" Mua hàng/Kho/Vận chuyển của `bo-sung-menu-phan-he` →
  hiện BÌNH THƯỜNG (không mờ) + desc riêng, click hiện toast "Tính năng đang phát triển" (chờ ERP làm xong gắn `erpLink`) — **CẦN BÁO @junfoke**.
  (2) Remix Icon: đã đo codepoint 26/26 LỆCH giữa v2.4.0 bundled & v4.3.0 CDN → **không dùng `ri-*`**, badge dùng SVG `image` tô trắng (`brightness(0) invert(1)`),
  nút Đăng xuất inline SVG. Verify desktop bằng mockup dùng chính SVG dự án (nhiều vòng, user đã duyệt concept).
  **Đã polish nhiều vòng (v3):** điểm sáng spark thay hexagon; **2 vòng nhụy xoay ngược chiều**; lá almond + **viền ánh sáng** (mask-composite); fit **1 màn không scroll** + greeting sát top;
  **icon nhóm** (gom vào `SUBSYSTEM_GROUP_META.icon`, dùng chung màn hoa + switcher); tăng tương phản chữ; box-shadow lá chỉ khi hover; nền lá mờ hơn.
  **Popup chuyển phân hệ (SubsystemSwitcher)** cũng đồng bộ: mỗi nhóm full-width + phân hệ 3 cột, badge tròn màu nhóm, icon nhóm, ghim **sát mép phải + sát topbar**, shortLabel, ghost→toast, bỏ nhóm ERP + bỏ số thứ tự.
  File thêm: `components/SubsystemSwitcher.vue`, `components/BasicSubsystem.vue` (CSS ghim dropdown).
  Bước tiếp: **user chạy hrm-client (Node 14)** soi 2 màn thật (chọn phân hệ sau login + popup icon lưới topbar): animation, hover, sát topbar/phải, toast; test cờ use_rice/use_erp/is_use_decision.
  ⚠️ Môi trường phiên làm là Node 12 → chưa chạy Nuxt dev để test end-to-end.
  Spec: docs/superpowers/specs/gop-db/2026-08-03-redesign-man-chon-phan-he-design.md | Tóm tắt: .plans/gop-db/redesign-man-chon-phan-he/design.md

- customer-export-file (Phase 7) → @khoipv → .plans/gop-db/customer-export-file/plan.md
  Trạng thái: **XONG CODE, CHỜ USER TEST TRÌNH DUYỆT** (2026-08-17). Chuyển việc dựng file
  CSV/Excel/PDF của `/assign/customers` từ BE sang **build ở FE** theo yêu cầu user.
  BE thêm `GET assign/customers/export-rows` (JSON theo trang, dùng chung bảng cột với 3 endpoint
  xuất file cũ — 2.000 dòng/lượt ~0,85s, RAM 60MB). FE thêm `utils/export/customerExportFile.js`
  (ExcelJS + jsPDF/autoTable + font DejaVu subset 78KB, import động).
  ⚠️ Team phải `npm install` sau khi kéo nhánh (thêm `jspdf` + `jspdf-autotable`).
  ⚠️ Chưa đo được thời gian DỰNG file ở trình duyệt với 17.5k dòng — nhất là PDF (~600 trang).
  3 endpoint export cũ của BE vẫn giữ nguyên, chưa xoá.

- filter-customization → .plans/gop-db/filter-customization/plan.md
  Trạng thái: **CODE DONE Phase 1–3 — chờ chạy migration + user test** (2026-08-12, nhánh `gop_db`, cả 2 repo).
  Cho user tự chọn trường lọc hiển thị + **kéo thả sắp xếp vị trí** (popup "Cài đặt bộ lọc"), giống "Tuỳ chỉnh cột" nhưng cho bộ lọc; mặc định hiện đủ. UX tham chiếu demo kế toán `demo 3/assets/app.js` (`setupFilterSettings` chưa kéo thả + `setupColumnConfig` có kéo thả) → ghép 2 cái, lưu BE thay localStorage.
  Chốt: bảng mới **generic** `filter_customizations (created_by, table, config json)` unique(created_by, table) — KHÔNG copy schema cột-mỗi-màn của `column_customizations` (Entity đó 25 cột trong `$casts`, thêm màn là phải migration); khoá màn = tên bảng chính (`'customers'`); `config = [{key,isVisible}]`, thứ tự mảng = thứ tự hiển thị, không lưu label; bỏ tick = **ẩn hẳn + reset giá trị lọc** (tránh lọc ngầm); không có field locked; **component mới**, KHÔNG sửa `V2BaseFilterPanel`.
  BE (`gop_db-api`): migration + `FilterCustomization` (có khai `$table`) + Service + FormRequest + Controller + 2 route `human/filter-customizations`, không thêm quyền.
  FE (`gop_db-client`): `components/V2BaseSmartFilterPanel.vue` (schema field + slot escape hatch `#field-<key>` + `wrapperClass`/`hideLabel`/`resetKeys` cho field gom nhiều control) + `components/modal/filter-customization-modal.vue` (checkbox + vuedraggable). **Merge DB ↔ schema nằm trong component**: key mất khỏi FE → bỏ hẳn, key mới → append cuối và hiện ⇒ bổ sung trường lọc sau này không lỗi.
  Pilot: `pages/assign/customers/index.vue` — 15 field khai báo bằng `filterFields`, khối Công ty/PB/NV và CascadePairSelect đi qua slot. Class wrapper đổi `advanced-filters` → `smart-advanced-filters` để dropdown CascadePairSelect không bị cắt (rule scoped cũ ở page đã bỏ).
  Spec: docs/superpowers/specs/gop-db/2026-08-12-filter-customization-design.md
  Bước tiếp: chạy `php artisan migrate` (module Human) → build FE → user test popup Cài đặt bộ lọc trên `/assign/customers`.

- customer-list-empty-placeholder → .plans/gop-db/customer-list-empty-placeholder/plan.md
  Trạng thái: **CODE DONE — CHỜ USER TEST TRÌNH DUYỆT** (2026-08-12, nhánh `gop_db`, 2 file).
  Ô "không có dữ liệu" ở màn `/assign/customers` hiển thị không đồng nhất: mọi cột ra `—` (em dash),
  riêng **SĐT ra `-`** vì `CustomerListResource` tự chèn sẵn chuỗi `'-'` từ BE (cả khi trống lẫn khi
  bị che do không phải KH của mình) → FE nhận chuỗi khác rỗng nên `|| '—'` không chạy.
  Fix: BE trả `null`, placeholder do FE quyết định; popup chọn KH thêm slot fallback `#cell()`
  (7 cột trước đây để ô trắng, riêng SĐT ra `-`) → tất cả về `—`.
  Giữ nguyên `'-'` trong file xuất CSV/Excel (`CustomerExportFormatter::taxCodeOrMobile`) — theo mẫu ERP,
  ngữ cảnh file bàn giao khác màn hình. Không migration, không quyền mới.

- khai-quy-che-cau-hinh → @namdangit → .plans/gop-db/khai-quy-che-cau-hinh/plan.md
  05/12/2026 (@nguyentrancu97): Task #20 lịch sử bậc thang thưởng quý hiện chuỗi đọc được — ✓push hrm-api develop `28cd4260f`; bỏ bắt buộc bậc thang đã trên develop từ 04/12. 07/12 ✓push gop_db `8132cc865` (phần bỏ bắt buộc gop_db có sẵn). Chờ deploy, chưa verify UI.
  **#24 Giới hạn bề rộng cột bảng "Lịch sử thay đổi" — ✅ XONG + ĐÃ COMMIT/PUSH gop_db** (03/10/2026):
  Cột "Nội dung thay đổi" không khai width + table-layout auto + mọi ô nowrap → nở theo nội dung, đẩy bảng tràn ngang.
  Fix CSS scoped trong `.history` (không đụng bảng hoa hồng cùng `.grid`): `table-layout: fixed` + khai width 4 cột
  (Thời gian/Người/Phạm vi/Ghi chú), cột nội dung nhận phần dư; ô nội dung + old/new `white-space: normal` + `word-break: break-word`.
  1 file FE `RegulationConfigScreen.vue` (+8/−4). VERIFY Playwright MCP (đo JS + 2 screenshot): hết tràn ngang cả bảng lẫn trang,
  nội dung tự xuống dòng, cột khác giữ nguyên. **Commit + push (pull --rebase sạch, KHÔNG force):** hrm-client `1d92bd08e`.
  **#18 Thêm field "Ngày khai báo công nợ đầu kỳ" tab Công nợ + dựng lại modal Hoa hồng theo ERP — ✅ XONG + ĐÃ COMMIT/PUSH gop_db** (26/09/2026):
  Field `debt_calculation_date` (store=config, PER-COMPANY theo `where company_id`, type=date, required) là FIELD ĐẦU tab `congno`,
  khớp màn ERP `Config::getConfig()` → hiển thị dưới nhãn tab "Theo công ty", KHÔNG có tag "Áp dụng toàn hệ thống" (đúng).
  Đổi `congno` scope SCOPE_COMPANY→SCOPE_MIXED để `saveTabVersions()` chạy nhánh config-store (nếu không `normalizeValues(...,'company')` sẽ drop field config).
  4 file: `RegulationTabRegistry.php` (field + scope), `RegulationConfigService.php` (castValue case 'date' + fix 500 lịch sử formatHistoryValue array→string),
  `ScheduleRegulationVersionRequest.php` (rule case 'date'), `data.js` (dateField đầu congno + sửa comment). FE cũng dựng lại modal Hoa hồng theo form ERP.
  Đã verify Playwright + MySQL round-trip trên `erp_new` local: POST versions 200, `configs.debt_calculation_date` cty1 đổi 2025-08-01→2025-08-20, persist qua hard reload.
  **Commit + push (rebase sạch lên origin/gop_db, KHÔNG force-push):** hrm-api `c4dadb993` (3 file) · hrm-client `3b590255a` (2 file, gồm modal hoa hồng).
  Lưu ý hạ tầng: 2 repo remote đã đổi `minhth1905/*`→`DNS-Media/*`, đã `git remote set-url` sang địa chỉ mới (fetch sạch, hết redirect).
  Trạng thái: **Slice 1 (Công nợ versioning) + Slice 2 (tổng quát hoá + 2 tab scalar chietkhau/kythuat)
  + Slice 3a (hạ tầng scope `global` → bảng `configs` singleton, chứng minh qua tab baogia ở tầng service/cron)
  ĐỀU ĐÃ CODE + test XONG. Final whole-branch review (opus) từng slice CLEAN/SẠCH, không finding chặn** (2026-09-14).
  Chờ USER QA trình duyệt + quyết định commit (git chưa được uỷ quyền).
  Test Slice 3a: 4 suite xanh — GlobalScope 4/4 · Congno 14/14 byte-identical · Scalar 5/5 · Registry 6/6 (CR=0 cả 8 file).
  Slice 3a thực thi bằng SDD, ledger: `hrm-api/.superpowers/sdd/2026-09-14-khai-quy-che-slice3a-global-scope-infra/progress.md`.
  Kiến trúc: `RegulationTabRegistry` (registry-driven, per-field store config/company) + `RegulationConfigService` generic
  theo `tab_key` + scope (company→`companies`/`company_regulation_histories`; global→`configs`/`regulation_config_histories` MỚI)
  + controller/route generic `regulation-config/{tabKey}` (mới cho scope company) + FormRequest rule động.
  Slice 3a thêm: 2 migration (3 cột `companies` cho hanghoa/dieukhoan 3b + bảng `regulation_config_histories`).
  Backlog Slice sau (từ review, non-blocking): [Slice 3b] snapshot-wipe — global version ghi TRỌN 10 field config,
  field thiếu = null xoá cột → controller/FE 3b PHẢI round-trip đủ 10 field config; getTabConfig trả kèm `payload`
  cho modal hẹn; field non-API bị drop âm thầm ở modal hẹn; congnoLoading race.
  Data-hygiene ĐÃ XONG (user chốt "làm như ERP có"): đã `UPDATE configs SET customer_register_expiry=30`
  (khớp ERP ConfigSeeder); 5 cột nullable vốn đã NULL đúng ERP-fresh, is_equipment=1 giữ nguyên.
  Đã fix test (backup đủ 10 cột store=config) nên không làm bẩn DB thêm.
  Spec hoàn thiện 13 tab: `docs/superpowers/specs/gop-db/2026-09-14-khai-quy-che-hoan-thien-cac-tab-design.md`.
  Plan Slice 2: `docs/superpowers/plans/gop-db/2026-09-14-khai-quy-che-slice2-generalize-scalar-tabs.md`.
  Plan Slice 3a: `docs/superpowers/plans/gop-db/2026-09-14-khai-quy-che-slice3a-global-scope-infra.md`.
  **Slice 3d — tab `khac` (scope PHÒNG BAN) XONG BE + FE** (2026-09-14): thêm scope `department` (ghi thẳng 3 cột
  `departments` risk_fund/profit_percent/max_value_contract của 1 phòng ban; lịch sử → `regulation_config_histories`
  scope_type='department' scope_id=department_id, KHÔNG dùng company_regulation_histories vì cột buộc company_id).
  BE: `RegulationConfigService` (SCOPE_DEPARTMENT + storeForScopeType + applyVersion/applyDueVersions/updateVersion/
  recomputeDiffChain nhánh department) · controller (`departments()` endpoint + resolveScopeId/refreshScopeId/
  assertDepartmentInCompany, tab scope=department đọc/ghi theo department_id, gate PB thuộc công ty hiện tại) ·
  route `regulation-config-departments` · FormRequest thêm `department_id`. Test: RegulationKhacDepartmentTest 3/3 +
  registry unit (khac=department scalar) — full MasterData suite 61 passed. FE: `index.vue` fetchTab/applyTabToModel/
  onSave/curTabIsApi/watch curGroup scope-aware (DEPT_API_TABS=['khac'], gửi department_id GET+POST, đổ vào
  model.department.groups); picker phạm vi thay mock SCOPE_UNITS bằng phòng ban THẬT (endpoint mới, selectedDeptId int,
  re-fetch khi đổi phòng); `data.js` nhãn khac khớp registry BE. CR=0 index.vue+data.js.
  **Slice 3d — tab `themquy` (ladder, scope PHÒNG BAN) XONG BE + FE** (2026-09-14): `departments.conditions_quarter_bonus`
  (json bậc thang GIỮ ĐÚNG khoá ERP money_from/money_to/percent + comparator) + `rate_reward_progressive_tp/tbp/nv`.
  **Ruling B**: lịch sử → `RegulationConfigHistory` scope=department (KHÔNG dual-write bảng audit ERP
  `department_condition_quarter_bonus_histories` — test assert count=0). BE: registry themquy (type=json input='ladder',
  item_rules percent 0-100, 3 decimal) + FormRequest `validateQuarterBonusLadder` (per-row from<to + ∑tp/tbp/nv=100).
  FE `index.vue`: DEPT_API_TABS=['khac','themquy']; verbar inline "Ngày áp dụng" + pending-queue cancel-only (ẩn nút sửa
  vì ladder không dùng modal hẹn); bảng bậc thang V2BaseSelect(ladderFromOps/ToOps)+V2BaseCurrencyInput(money rỗng=INF)+
  V2BaseInput%; addLadderRow/removeLadderRow; applyTabToModel/collectTabValuesFromModel nhánh themquy (ladder+progressive);
  ladderRateValid tô đỏ #dc2626 + chặn onSave; cancelPending nhận cả DEPT_API_TABS. `data.js` mock ladder → object khoá ERP.
  Test: RegulationThemquyDepartmentTest 3/3 + registry unit `registers_themquy_as_department_ladder_tab` — MasterData suite
  65 passed. CR=0 index.vue+data.js.
  **Slice 3d — tab `hoahong` (GRID per-dòng, scope PHÒNG BAN) XONG BE + FE (2026-09-15) → Slice 3d ĐÓNG**:
  tab phức tạp nhất, mỗi dòng lưới = 1 bản ghi `regulations` (objectable_type App\Model\Common\Department,
  objectable_id=department_id), KHÔNG staging version — 2 cột nullable effective_date/status ghi THẲNG `regulations`.
  BE: migration đã chạy; registry SHAPE_GRID 18 field metadata (loại khỏi mọi helper scalar); controller show() rẽ
  getGridConfig + storeGridRow/updateGridRow/destroyGridRow (gate currentCompanyId + assertDepartmentInCompany, ownership
  403, actorId=auth()->id()), route version rẽ 404 cho tab grid; RegulationCommissionRowRequest (condition_sale_type
  required_if type=1; value_end gt start; ∑department/part/employee=100 VÀ ∑*_bonus_contract=100; conditions_commissions
  [from_day<to_day, receive_percent 0..100]); ScheduleRegulationVersionRequest guard isGridTab; service statusForEffective/
  fillGridRow (sale_type=0 khi type≠1, after_commission_type ép=1)/presentGridRow (is_applied/is_pending/status_text)/
  getGridConfig/CRUD/applyDueGridRows (cron flip pending→applied theo dòng); history buildGridHistoryDiff numeric-aware
  TRƯỚC save (đã FIX bug false-diff decimal Laravel-8). Routes POST/PUT/DELETE `regulation-config/{tabKey}/grid[/{rowId}]`.
  Test: RegulationHoahongGridTest 10/10 + registry unit `registers_hoahong_as_department_grid_tab` — full MasterData suite
  **76/76**. CR=0 (4 file BE LF nguyên trạng). NOT committed (rule gop_db).
  **FE grid wiring hoahong XONG (2026-09-15)** — đủ 6 bước bàn giao: GRID_DEPT_TABS=['hoahong'] (ngoài DEPT_API_TABS);
  fetchGridTab GET `.../hoahong?department_id=` → applyGridConfig {fields→gridFieldOptions, rows OBJECT}; tbody row-object
  (gridOptLabel/gridNetText/fmtPercent/fmtDate + pill is_pending/is_applied, cột Thao tác gate canEditRegulation); modal reg
  bind 18 key BE + effective_date (condition_sale_type chỉ khi Number(condition_type)===1, condition_compare_type disabled
  'Giá net', conditions_commissions sub-table); openReg/saveReg (guard 2 nhóm ∑=100, POST/PUT `.../grid[/{id}]`, map 422
  inline)/deleteReg ($confirm→apiDelete `.../grid/{id}?department_id=`); import V2BaseCheckbox. **Ruling**: KHÔNG gọi
  markFormSaved (trang KHÔNG dùng unsavedChangesMixin — sibling scalar-tab onSave cũng không). CR=0 index.vue+data.js (LF).
  Chưa QA trình duyệt (code chưa deploy dev).
  **Slice 3f — Lịch sử quy chế THẬT (①A) + Dirty-guard rời trang (②A) XONG (2026-09-15) → Slice 3f ĐÓNG**:
  ①A thay mock `HIST` ở FE bằng endpoint BE thật `GET /v1/master-data/regulation-config-history?scope=company|department[&department_id=]`
  (gate `checkPermission:Cài đặt cấu hình` + `guard()` 403 + `currentCompanyId()`; scope ∉ {company,department}→422;
  department bắt buộc department_id + assertDepartmentInCompany). `RegulationConfigService::getHistory()` GỘP 4 nguồn/scope,
  sort created_at desc (tie-break `_seq` ổn định vì PHP 7.4 usort không stable), cắt 50 SAU sort, trả MẢNG VỊ TRÍ 6 phần tử
  `[timeStr, whoName, contentStr, scopeAppliedName, noteStr, isScheduledBool]`. Nguồn: company =
  `regulation_config_histories`(company scope_id + global 0) + `company_regulation_histories`(company_id) +
  `regulation_scheduled_versions` pending(company+global); department = `regulation_config_histories`(department) +
  `regulation_histories`(department_id, logs json) + scheduled pending(department). Format: time `d/m/Y H:i`,
  who="code - fullname" (join employees↔employee_infos 1 query, KHÔNG N+1), content "{label}: {old} → {new}" nối "; ",
  number_format QUỐC TẾ, bool→Có/Không, null/''→"—", >3 field → 3 + " …(+N)", scheduled prefix "Hẹn phiên bản mới — ".
  ②A: `index.vue` dùng `unsavedChangesMixin` (unsavedSnapshotSource→this.model), `guardLeaveDirty()` $confirm khi đổi
  tab/scope/phòng ban lúc đang sửa → xác nhận thì `revertCurrentTab()` re-fetch bỏ edit dở RỒI `markFormPristine()`
  (KHÔNG markFormSaved — cảnh báo vẫn bật cho lần sửa sau); reset baseline sau onSave/onCancel/saveVer/cancelPending/
  saveReg/deleteReg; beforeRouteLeave built-in. `data.js` gỡ export HIST + SCOPE_UNITS (CURRENT_COMPANY giữ, còn dùng).
  Review độc lập (opus) APPROVED không blocker (2 MEDIUM + 3 LOW + 2 NIT) → fix round 1 xử M1(sort stable)/M2(revert thật)/
  L1($type company field)/L2(null-safe created_at)/L3(3 test HTTP 403/422). Test: RegulationHistoryTest 6 (3 service + 3 HTTP)
  → full MasterData suite **82/82 PASS**. CR=0 cả 6 file (4 BE + 2 FE). NOT committed (rule gop_db).
  **FEATURE KHÉP VỀ MẶT CODE**: đủ 14 tab đều BE (registry 14 key) + FE (API_TABS 11 company + DEPT_API_TABS khac/themquy +
  GRID_DEPT_TABS hoahong) + test — KHÔNG còn tab mock. Slice 3b/3c (mixed/json/subtable) đã gộp vào wiring registry chung
  (đóng cùng 3d), Slice 3e (rà quyền + số quốc tế + line-ending + review cuối whole-branch) đã `[x]` hết. Lịch sử thật (①A)
  + dirty-guard (②A) có đủ.
  Chưa làm (đều NGOÀI PHẠM VI theo spec mục 11 — YAGNI): bước duyệt phiên bản (change_approver), diff JSON per-dòng,
  lưu version_id trên chứng từ, version-hoá 2 field fixed (Thuế vận tải/Ngày khai báo công nợ đầu kỳ), due_configs matrix.
  Backlog nhỏ non-blocking (LOW/NIT): comment double-limit-50, test HTTP cap-50/join>3 ở tầng service.
  Bước tiếp: user QA trình duyệt toàn màn (chưa deploy dev) → quyết định commit/merge về gop_db.
  **#13 Quy chế thưởng năm (port ERP "Cấu hình thưởng cuối năm công ty") — ✅ HOÀN THÀNH + ĐÃ COMMIT/PUSH gop_db**
  (24/09/2026): slice độc lập ĐÃ XONG và ĐÃ đẩy remote (khác phần còn lại của feature cha còn chờ QA/commit).
  Chi tiết đầy đủ chuyển xuống mục **## Hoàn thành** — hrm-api `bd3366c07` / hrm-client `4fbe1fc1f`

- **PCT chờ duyệt lộ phiếu mọi công ty** — @cuong61n · `.plans/gop-db/pct-cho-duyet-lo-phieu-cac-cty/plan.md` · hrm-api `279e72452` · đã deploy PROD 01/12
- dong-bo-form-xuat-nhap → @namdangit → .plans/gop-db/dong-bo-form-xuat-nhap/plan.md
  Đồng bộ màn Tạo/Sửa/Chi tiết 8 luồng xuất nhập (YCXH, ĐNXK, PXH, YCNH, ĐNNK, PNK, PXBHM, YCXBHM) về khuôn chi tiết
  PXG-02188 bằng component mới `V2BaseFormCard`; BE 5 resource trả `status_color`. Spec:
  `docs/superpowers/specs/gop-db/2026-10-10-dong-bo-form-xuat-nhap-design.md`.
  XONG + merge: gop_db client `358a6ead2` / api `61179896c` → develop client `df1d74307` / api `df767f197`;
  CLAUDE.md + skill `erp-to-hrm-screen` (config `887b9d5`).
  ### Checkpoint — 2026-10-12
  Vừa hoàn thành: danh sách ĐNNK lọc Ngày tạo gộp 1 ô + mặc định 10 dòng (gop_db client `164b2461c` → develop `88fd54695`)
  Đang làm dở:
  Bước tiếp theo: (tuỳ user) minor đã hoãn — xem plan.md mục "Việc còn lại"
  Blocked:

  (đều rebase sạch lên origin/gop_db, đã push, HEAD = origin/gop_db).
  --- (lịch sử) ---
  **UI mock XONG · MAPPING ERP XONG · đang brainstorm cơ chế "hẹn ngày áp dụng"** (2026-09-09).
  Gộp 1 màn HRM `/master-data/regulation-config` 3 miền cấu hình/quy chế ERP: (1) Cấu hình chung công ty
  (11 nhóm form), (2) Quy chế kinh doanh theo phòng ban (hoa hồng/lũy tiến/khác), (3) MỚI: "hẹn ngày áp dụng".
  Hướng A (port bảng ERP có sẵn). UI đã xong (mock): `pages/master-data/regulation-config/index.vue` + `data.js`
  + menu master-data. **Mapping ERP (đã dò 2026-09-09)**: Miền 1 = `configs` (singleton toàn hệ thống) +
  `companies`/`company_rule_commissions` (company_id) + `due_configs`/`company_due_configs` (công nợ); Miền 2 =
  `regulations` (polymorphic objectable_type Department/Part) + cột trực tiếp trên `departments`.
  ⚠️ **Phát hiện then chốt**: ERP KHÔNG có versioning theo ngày hiệu lực — chỉ overwrite + audit-log diff
  (`company_regulation_histories`, `regulation_histories`, `due_config_histories`). → "Hẹn ngày áp dụng" là phần
  HRM thiết kế mới hoàn toàn. Bước tiếp: chốt schema versioning → viết spec đầy đủ → duyệt → code (slice đầu:
  Cấu hình chung). Spec: docs/superpowers/specs/gop-db/2026-09-09-khai-quy-che-cau-hinh-design.md

- xuat-ban-hang-muon → @namdangit → .plans/gop-db/xuat-ban-hang-muon/plan.md
  Trạng thái: **CODE DONE Phase 1 (SDD) — FINAL REVIEW CLEAN, chờ USER QA + quyết định commit** (2026-09-04). Review tổng nhánh ra 1 defect D1 (escalation vượt hạn mức không kích hoạt) → đã fix (BE tự tính giá trị phiếu server-side `computeAmounts()` + persist cột `sum_amount_*`) → scoped re-review PASS. Port luồng "xuất bán
  hàng mượn" ERP → HRM (Module Finance) cho cả 3 loại HĐ (Firm/WrService/HĐ mới `hrm_quotation_id` — HĐ mới đi
  chung nhánh Firm). **Phase 1** = phiếu YC xuất bán hàng mượn (`BorrowSellRequest`, `PYCXBHM`), KHÔNG hạch toán/tồn.
  Execute qua subagent-driven (ledger `.plans/gop-db/xuat-ban-hang-muon/sdd/progress.md`). **XONG toàn bộ 13 task**:
  T1–T8 BE, T9 api.js, T10 list, T11a BE 2 endpoint nguồn + siết canBorrowSell (fix R-T11a-FIX-1), T11b FE create
  page (create.vue + 2 picker modal + BorrowSellRequestForm), T12 FE detail/print/deny/history, T13 unit test
  Calculator PASS + doc. Mọi task review SPEC PASS / QUALITY APPROVED, KHÔNG load-bearing defect. **CHƯA commit** (chờ user).
  Còn lại: (1) review tổng nhánh (broad whole-branch, model mạnh) — đang chạy; (2) **USER QA trên browser**:
  đăng nhập từng cấp quyền tạo Firm/WrService/HĐ mới, vượt/không vượt hạn mức (TP→BGD), duyệt/từ chối, in,
  xác nhận `account_details`/tồn KHÔNG đổi + regression type-9 (Nhập bán mượn trả lại); (3) hỏi user commit.
  Footprint chưa commit — hrm-api: `Modules/Finance/{Entities/BorrowSellRequest,Services/BorrowSellRequest,
  Http/Controllers/V1/BorrowSellRequestController,Http/Requests/BorrowSellRequest,Transformers/BorrowSellRequestResource,
  Tests/Unit/BorrowSellRequestCalculatorTest}` + `Routes/api.php` + hợp nhất type-9 (xoá
  `Entities/ProductImportRequest/BorrowSellRequest.php`, sửa `ProductImportRequestService.php`,
  `Entities/Concerns/ChecksEmployeePermission.php`); hrm-client: `pages/finance/borrow-sell-requests/*` +
  `components/subsystem-menu/finance.js`.
  **Phase 2** = `BorrowSell` (phiếu BÁN thực tế, `PXBHM-`) + hạch toán bán: **CODE DONE 14/14 task (SDD) + final whole-branch review XONG (SHIP-with-nits) đã adjudicate** (2026-09-07). Ledger `sdd/progress-phase2.md`, report `sdd/final-review-report.md`. BE đã commit 10 commit (c562527e0^..8b9e77bd6). Final review: 0 Blocker/0 High/1 Medium(F1)/3 Low. **F1 FIXED** (updateWarehouse nhánh WrService bổ sung cộng `exported_qty` cấp-2 lồng — map 3 FQN→bảng + increment atomic + unit test 4/4; Firm sub-claim = false-positive nhánh tabs/KM đã bỏ) — **CHƯA commit** (2 file: BorrowSellService.php + BorrowSellStoreTest.php). F2 park (FU-6 comment sai vị trí gate), F3/F4 đóng by-design. Delta additive objectable_id/type (uncommitted). FE uncommitted (quy ước Phase 1 FE): `pages/finance/borrow-sells/**` + nút "Lập phiếu bán" + menu link. QA V1-V8 PASS. Bước tiếp: **chờ user cho phép commit BE fix F1 + QA browser** (FE giữ uncommitted; Phase 1 BE staged không đụng).

- product-import-list → @namdangit → .plans/gop-db/product-import-list/plan.md
  Trạng thái: **CODE DONE Phase 1-4 — chờ user QA** (2026-08-28). Bổ sung cho màn **Phiếu nhập hàng**
  (`/finance/product-imports`, `Modules/Finance`): (1) **bộ quyền 4 cấp** hiện trong màn Phân quyền —
  id **1543-1546** guard `api` group "Phiếu nhập hàng" (tổng công ty / công ty / phòng ban / bộ phận),
  đã thêm id 1546 vào `PermissionsTableSeeder` + chèn thẳng 4 dòng vào DB gộp (trước đó 1543-1545 có trong
  seeder nhưng CHƯA có trong DB nên nhóm quyền không hiện); (2) **bộ lọc** viết lại mirror màn Phiếu xuất
  hàng — `V2BaseCompanyDepartmentFilter` (công ty/phòng ban/bộ phận/người lập) + loại + trạng thái + khoảng
  ngày lập + keyword; (3) **tuỳ chỉnh cột** (`ColumnCustomizationModal` table `finance_product_imports`) +
  cột **Người lập** (`creator_name`).
  BE: `ProductImport` thêm nhánh **bộ phận** vào `applyViewScope()`/`canView()` (`isPartManager`/`managePartIds`
  mirror `ProductImportRequest`); `searchByFilter()` nhận thêm company/department/part/employee/start_date/end_date
  + `->with('creator.info')`; route mới `GET finance/product-imports/filter-options`. `php -l` sạch.
  **Phase 5 (2026-08-28)**: BỎ role-18 bypass — trước đó `canView()` + `isBigBoss/isBoss/isManager/isPartManager`
  có vế `currentEmployeeIsSuperAdmin()` khiến role 18 (DNS admin) tự thấy hết, song song với 4 quyền → user
  chốt bỏ, để 4 quyền điều khiển hoàn toàn. Vẫn GIỮ trait `ChecksEmployeePermission` làm hàm đọc quyền (query
  theo TÊN quyền mọi guard — ĐÚNG cho gop_db, khớp với FE `hasAPermission`; KHÔNG đổi sang helper global
  `isCurrentEmployeeHasPermission` vì nó bị bug model_type='App\Employee' trên DB gộp).
  ⚠️ Hệ quả: **role 18 KHÔNG còn tự thấy hết** — phải gán "Xem phiếu nhập hàng theo tổng công ty" qua màn
  Phân quyền (nhóm "Phiếu nhập hàng" nay đã hiện). Còn giữ 2 nhánh nghiệp vụ hợp lệ ngoài 4 quyền: kế toán
  kho cùng công ty (chi tiết) + người tạo phiếu (`created_by`).
  **Phase 7 (Redmine #11401, 2026-09-28)**: sửa UI màn Phiếu nhập hàng — đổi nhãn "Người lập"→"Người tạo",
  "Ngày lập"→"Ngày tạo"; thêm cột Người yêu cầu (YCNH.created_by) / Người đề nghị (ĐNNK.created_by) /
  Người cập nhật / Ngày cập nhật (resolve BATCH bằng `DB::table` trong Service, tránh N+1); sort Mã/Loại/Đối tác;
  badge trạng thái chuyển sang `V2BaseBadge` (BE trả `status_text`+`status_color`); relabel "Hoàn thành"→"Đã hoàn thành".
  Áp cho cả danh sách + chi tiết.
  **Phase 8 (Lịch sử thay đổi, skill entity-history)**: dùng chung `catalog_histories` qua trait `LogsCatalogHistory`
  ở CẢ 2 nơi — modal ở danh sách (⋮ "Xem lịch sử" → CatalogHistoryModal) + mục nhúng ở chi tiết (SystemInfoSection).
  BE: `ProductImportService` thêm `catalogTable/catalogColumns/catalogDisplay/detailRows/logStatusChanged` + hook
  trong store()/update() (create + update + change_status là dòng log RIÊNG, KHÔNG nhét `status` vào catalogColumns);
  đăng ký `product_imports` trong `CatalogHistoryService::TABLES`. `php -l` sạch.
  **Verify (Playwright MCP, 2026-09-28)**: list + detail + history modal/section render đúng, endpoint
  `catalog-histories/product_imports/{id}` = 200; bản ghi cũ hiện "Chưa có lịch sử thao tác nào." (đúng, log mới thêm).
  Bước tiếp: (Phase 1-4) user QA lọc/tuỳ chỉnh cột + gán 4 quyền qua màn Phân quyền; (Phase 7-8) nếu user đồng ý
  → tạo/sửa 1 phiếu BAN_TRA_LAI thử để xác nhận log write-path (cần OK vì ghi DB). Chưa commit/push.

- de-nghi-nhap-kho → @namdangit → .plans/gop-db/de-nghi-nhap-kho/plan.md
  Trạng thái: **P1 (Backend) XONG · P2 (Frontend) XONG — chờ user QA** (2026-08-25). Port màn **Đề nghị nhập kho** (ERP
  `WarehouseImportRequest`, mã `PDNNK`) — tầng 2 luồng nhập kho 3 tầng (cha `ProductImportRequest`/PYCNH đã port).
  Scope A: chỉ chứng từ (Lập từ YCNH + list + chi tiết + Thủ kho duyệt + Từ chối + Hủy + In); KHÔNG đụng tồn/hạch toán (tầng 3 tách sau).
  Mirror sibling **Đề nghị xuất kho** (Module Assign) sang **Module Finance**. Bộ status WIR riêng (1..7),
  đổi status cha YCNH inline theo ERP: lập→7, gửi→1, thủ kho duyệt→4, từ chối→7, hủy→6 (giết YCNH — đúng ERP nhập).
  GÁC tầng 3: tabs cha-con, `warehouse_exported_qty` type 4/9, `WarehouseImportRequestDetailAccounting`, tồn/sổ.
  Spec: `docs/superpowers/specs/gop-db/2026-08-25-de-nghi-nhap-kho-design.md`.
  Bước tiếp: **user QA trên trình duyệt** (login Kế toán kho lập/sửa/hủy; thủ kho duyệt/từ chối) rồi đóng feature (tầng 3 tách sau). FE đã xong: 4 trang `pages/finance/warehouse-import-requests/` + rewire nút ở màn YCNH.

- nhap-ban-tra-lai-hd21 → @namdangit → .plans/gop-db/nhap-ban-tra-lai-hd21/plan.md
  Trạng thái: **Phase 1 CODE DONE · Phase 2 SPEC XONG — chờ user review spec** (2026-08-27). Phase 2 = màn **Phiếu nhập hàng
  (ProductImport)** HRM (chưa từng có bên HRM), khung generic mở rộng mọi loại nhập, đợt này xử lý type 4 loại 21.
  Spec Phase 2: `docs/superpowers/specs/gop-db/2026-08-27-product-import-hrm-design.md` (2 đường vào: A qua kho ERP redirect / B nhập thẳng).
  Phase 1 BE+FE xong: migration `emplement_contract_*`,
  `searchForImportType`/`dataForSaleReturn`/`guardBusinessRules`/`fillFromExportRequest` nhánh loại 21, modal +cột "Số HĐ".
  Verify bằng DB smoke test dữ liệu thật (phiếu 35676/HĐ13). CHỜ: chưa có phiếu xuất loại-21 status=5 để E2E store()→duyệt TP.
  Mở luồng **Nhập hàng bán trả lại** (import type 4 `BAN_TRA_LAI`) cho hàng bán theo **HĐ HRM loại 21** (`XUAT_BAN_HOP_DONG`),
  bắt chước nguyên quy tắc loại **xuất bán hãng 14 ERP**, chỉ đổi nguồn HĐ ERP (`firm_contract`) → HĐ HRM (`Contract` polymorphic).
  Đã xác nhận: HĐ 21 có đủ tương đương type 14 (`support_accounting` chung bảng `firm_support_accountings`,
  quyết toán qua `Contract.status` 11/12, dòng `product_export_request_tab_products` có `qty/exported_qty/returned_qty`);
  khác: HRM PER không có status 13 (loại 21 hoàn tất = status **5**), query quyết toán dùng khóa thường.
  **Phase 1** = nửa trước (lập+validate+duyệt giá), tận dụng code type-4 đã port. **Phase 2** = màn ProductImport (nhập kho thực+returned_qty+hạch toán) — SPEC XONG.
  **PENDING**: type 9 (bán mượn trả) loại 21 — chờ phiếu xuất bán hàng mượn loại 21.
  Bước tiếp: user review spec Phase 2 → writing-plans → code (Entities → Service → hạch toán → Controller/FE → nút entry → E2E).

- hop-dong-xuat-hang → @namdangit → .plans/gop-db/hop-dong-xuat-hang/plan.md
  Trạng thái: **HẠCH TOÁN XUẤT HÀNG (task 9.15) — BE DONE + TEST E2E PASS** (2026-08-20, nhánh `hop-dong` con của `gop_db`).
  Phiếu xuất hàng HĐ HRM loại **20** (xuất sản xuất) + **21** (xuất bán) khi Hoàn tất (status=1): trừ tồn kế toán+vật lý,
  tính giá vốn FIFO (ghi đè export_price), ghi sổ `account_details` bám sát ERP "bán hàng theo hãng".
  - Loại 21: đủ 8 cụm (doanh thu 1311/5111/33311, giảm trừ 5213/33311/1311, giá vốn **Nợ632/Có155** — dùng 155 thay 1561,
    thưởng 5211/35241, TNCN 35241/3335, hoa hồng tháng/quý 6411/35241, quỹ rủi ro 6411/35241).
  - Loại 20: chỉ giá vốn **Nợ1541/Có1561**; auto sinh phiếu nhập cha **Nợ155/Có1541** (khép vòng WIP→thành phẩm).
  - **Accuracy gate**: đối chiếu phiếu bán-hãng ERP thật (PXH id=4) → khớp TỪNG ĐỒNG. Cost engine khớp 6 ca thật (P2).
  - **E2E**: dựng data mới (kho+tồn+BOM), chạy trọn `ProductExportService::createFromWarehouseExport(status=1)` → cả 2 loại cân đối ΣNợ=ΣCó lệch 0.
  Files: `Modules/Assign/Services/{ProductExportPostingService,WarehouseExportAccountingService,ProductExportService,ContractParentImportService}.php`,
  `Modules/Finance/Entities/Account/{AccountDetail,AccountDetailRef}.php`.
  **HOÃN** (tách feature): DebtRemindersJob (cần model `ContractStateDelivery` HRM chưa có), hạch toán bốc xếp (arrange_delivery).
  Bước tiếp: FE màn tạo/hoàn tất phiếu xuất hàng (2 nút Lưu nháp status=3 / Hoàn tất status=1 → `POST /assign/warehouse-exports/{id}/product-exports`) — CHƯA có.

- base-popup-bao-cao → @namdangit → .plans/gop-db/base-popup-bao-cao/plan.md
  Trạng thái: **XONG PHASE 1 + PHASE 2, ĐÃ CHẠY E2E THẬT** (18/09/2026), chờ user quyết 1 file chưa commit.
  Tách vỏ dùng chung cho popup báo cáo: `components/report/V2BaseReportModal.vue` (481 dòng) +
  `utils/mixins/reportDrillListMixin.js` (146 dòng); thêm slot `header` + prop `noEnforceFocus` vào
  `components/modal/V2BaseModal.vue` (dùng chung 30 màn, mặc định giữ nguyên hành vi cũ).
  Chuyển 3 popup: CSKH tiềm năng (1307→871), phát triển thị trường (1204→1050), kết quả dự án TKT
  (888→916 — có bổ sung nút "Xoá lọc" + chip lọc nhanh vốn bị thiếu). 3 popup GIỮ NGUYÊN 3 chiến
  lược dữ liệu khác nhau: lọc server / lọc client / BE lo hết (popup TKT KHÔNG dùng mixin).
  17 commit trên `gop_db` của `hrm-client`, **chưa push**.
  ⚠️ **`hrm-api/database/e2e_provision.php` đã sửa nhưng CHƯA COMMIT**: nó trỏ 5 bảng `hrm_*` đã bị
  `ReconcileEmployeesSeeder` gộp và xoá, khiến `api-setup` đổ và **mọi spec UI của HRM không chạy được**.
  Sửa về tên thật (`employees`, `roles`, `company_employees`, `employee_has_roles`,
  `role_has_permissions`) là gỡ tắc cho cả team — cần user duyệt diff.
  ⚠️ Đã đụng DB local: gán quyền 1187 cho role 18 (báo cáo phát triển thị trường vốn gán cho 0 role
  → không ai xem được ở cấp trên "self"); lệnh gỡ nằm trong `.sdd/progress.md`.
  Test: `tkt-result-report` 22/22 xanh; `customer-market-development` 7 xanh + 2 đỏ sẵn;
  `potential-customer-care` 25+ xanh khi loại ca đỏ sẵn, 3 ca của đợt này đều xanh. 5 ca đỏ còn lại
  đều là ĐỎ SẴN (2 ca API, 1 ca màn tạo dự án TKT, 2 ca test bám giả định dữ liệu cũ) — có bằng chứng
  từng ca trong `.sdd/progress.md`.
  Nhật ký thực thi + toàn bộ quyết định (21 ruling) + 8 lỗi tìm thấy trong chính các bài test:
  `.plans/gop-db/base-popup-bao-cao/.sdd/progress.md`.
- **finance-addition-accounting-request — Sửa lỗi + chuẩn hoá màn (Phase 12-20)** → @khoipv →
  `.plans/gop-db/finance-addition-accounting-request/plan.md`
  **Đợt 2026-09-30 (Phase 31) — CODE XONG, CHỜ USER MỞ TRÌNH DUYỆT. Chưa commit.** Loại Khác: popup
  **Chọn nhân viên** có sort Mã/Tên + gộp 2 ô tìm thành 1 ô "Mã / Tên nhân viên"; popup **Chọn nhà cung cấp**
  có sort Mã/Tên — ⚠️ popup này DÙNG CHUNG, user chốt bật cho mọi màn (Đề nghị thu/chi tiền, Báo có, Điều chỉnh
  công nợ…). BE 2 file (whitelist sort) · FE 3 file. Đã kiểm hàm tìm kiếm với dữ liệu thật + compile FE.
  **Phase 32**: ô Loại yêu cầu có nút × xoá nhanh (bỏ `:allowClear="false"`, xoá đi qua `onChangeType`).
  **Phase 33**: URL phiếu không tồn tại (vd `/31658`) báo lỗi 2 lần — trang Chi tiết + form con cùng nạp phiếu;
  nay trang Chi tiết chỉ dựng form sau khi nạp thành công, 404 → "Không tìm thấy dữ liệu" + về danh sách
  (cả màn Sửa). FE 2 file, chỉ compile — chưa mở trình duyệt.
  **Phase 34**: 3 popup tra cứu (Phiếu xác nhận bảo hành / Phiếu xử lý hàng thiếu / Nhân viên — `RecordSearchModal`)
  + popup **Chọn nhà cung cấp** (⚠️ DÙNG CHUNG các màn Tài chính) chuyển sang `V2BaseDataTable` — phân trang theo base
  như popup "Hàng đang giữ" (20/50/100 dòng). FE 3 file, chỉ compile — chưa mở trình duyệt.

  **Đợt 2026-09-21 (Phase 14-20) — CODE XONG, CHỜ USER NGHIỆM THU. Chưa commit, chưa push (cả 2 repo).**

  | Phase | Nội dung | Phạm vi |
  | --- | --- | --- |
  | 14 | **Nền header xám trên cổng dev, local nhìn đúng.** Class `section-header` chỉ nằm trong `<style>` **non-scoped** của `V2BaseFormSection.vue`/`CustomerForm.vue` → bản `nuxt dev` nạp sẵn nên "ăn ké", build production tách chunk theo route thì rule biến mất. **Local KHÔNG tái hiện được**, đừng dùng local nghiệm thu nhóm lỗi này | FE 3 file |
  | 15 | Màn **Chi tiết** bỏ badge trạng thái ở header card (cả 2 nhánh: loại 7 và form readonly); giãn dòng `mb-3` → `mb-2` (15 chỗ) | FE 2 file |
  | 16 | Ô **Diễn giải** lên cùng hàng với **Tỷ giá** (chuyển sang `form-row` thứ nhất — Bootstrap tự lấp chỗ trống, không cần `v-if` riêng cho loại 1) | FE 1 file |
  | 17 | **Vá ERP**: `getInformationDiscrepancy()` nổ 500 khi chọn Phiếu xử lý hàng thiếu — `groupBy` trên truy vấn `SUM` làm `first()` trả null rồi `->toArray()` fatal. Bỏ `groupBy` + chặn null. Đối chiếu dữ liệu thật: có dòng khớp thì SUM **y hệt bản cũ** | **repo `erp`** 1 file |
  | 18 | **Lưu nháp chỉ bắt buộc Loại yêu cầu.** BE đã rẽ `required` theo `status` từ trước nhưng **sót `gt:0`**, mà form khởi tạo `money: 0` → nháp luôn 422. Nháp dùng `min:0` | BE 1 · FE 1 |
  | 19 | Lỗi hiện qua **`V2BaseError`** thay `<div class="invalid-feedback">` thô (14 khối); bỏ `focusFirstError()` tự viết → util chung `utils/scrollToFirstError.js` (`V2BaseError` render `.v2-error`, giữ hàm cũ là mất luôn tính năng cuộn) | FE 3 file |
  | 20 | Câu lỗi `required` thống nhất **"Bắt buộc phải nhập"** đúng như BE trả về; ô vừa bắt buộc vừa phải > 0 tách 2 câu theo trạng thái ô | FE 3 file |

  Không migration, không quyền mới. Bản ghi test sinh ra khi nghiệm thu lưu nháp: **`PYCHTBS-002065`** (phiếu nháp, user xoá được ở màn danh sách).

  **⚠️ 6 việc chờ user quyết:**
  1. Bỏ badge trạng thái ở **màn Sửa** nữa không (Phase 15 chỉ bỏ ở màn Chi tiết)
  2. Vá 2 màn **Bán hàng mượn** (`borrow-sell-requests`, `borrow-sells`) dính đúng lỗi nền header xám của Phase 14
  3. Hằng **`insurance_plan_id = 1`** nghi lọc sai → loại 5 luôn ra Số tiền 0 ở cả ERP lẫn HRM (xem `design.md` mục Rủi ro)
  4. Bên ERP: chặn null cho truy vấn đầu của `getInformationDiscrepancy()` + `supplier[0]` trong blade (cùng loại lỗi, chưa sửa vì đổi hợp đồng trả về)
  5. Việt hoá message rule `gt` — sửa `resources/lang/vi/validation.php` là đụng **lang dùng chung toàn hệ thống**, hay khai `messages()` cục bộ trong FormRequest?
  6. Có chuyển màn sang **vee-validate realtime** (bỏ cờ `touched`) theo skill `form-validate` không — đụng ~20 ô ở 3 file

  **Đợt trước (Phase 12-13, 2026-09-10) — vẫn chờ user nghiệm thu trình duyệt:**
  Trạng thái: **CODE XONG — CHỜ USER MỞ TRÌNH DUYỆT NGHIỆM THU** (2026-09-10). Yêu cầu user: (1) ô trống thì để trống, bỏ dấu `—`;
  (2) cột *Ngày gửi* / *Ngày duyệt* hiện thêm giờ (2 cột DB vốn là `datetime`, resource cắt mất giờ);
  (3) cột *Số tiền* in kèm đơn vị tiền như màn Phiếu đề nghị thanh toán; (4) **bỏ ô *Bộ phận*** khỏi
  bộ lọc tổ chức, chỉ còn Công ty – Phòng ban.
  **Phase 13 (2026-09-10)**: popup chọn hợp đồng ở màn Tạo thiếu nguồn `firm_contracts` → KH gốc ERP
  gần như không chọn nổi hợp đồng (firm 19.936 HĐ/4.102 KH so với `hrm_contracts` 34 HĐ/29 KH), lại
  còn hiện nhầm phiếu bảo hành và hợp đồng của người khác. Thêm nhánh `usage=addition_accounting_request`
  vào `BillIncomeRequestService::searchSellContracts()` port đúng nhánh ERP
  `addition_accounting_request_sell_contract`. Đối chiếu tay đôi với service ERP: 3/4 cặp KH-NV trùng
  khớp tuyệt đối, cặp còn lại lệch có chủ đích (hợp đồng HRM tự sinh).
  Phạm vi: 2 file (BE `AdditionAccountingRequestListResource` · FE `pages/finance/addition-accounting-requests/index.vue`),
  không migration, không quyền mới. File Excel danh sách hiện giờ luôn (user đồng ý), ô Số tiền trong
  Excel vẫn là số thuần vì đã có cột *Loại tiền* riêng.

## Hoàn thành

- assign / **YCGP – Tiếp nhận: "Ngày dự kiến xong GP" chọn từ hôm nay, bỏ chặn theo ngày KH cần (HRM issue #104)** → @cuong61n → .plans/gop-db/issue104-ycgp-ngay-du-kien-xong-gp/
  Trạng thái: CODE + TEST UI XONG 04/12 (FE popup Tiếp nhận + BE after_or_equal:today), chưa commit.
- decision-transfer-part-mismatch — chưa có số Redmine → @cuong61n → .plans/gop-db/decision-transfer-part-mismatch/plan.md
  Trạng thái: 🟢 Đã push gop_db + deploy PROD (31/10/2026). QĐ điều chuyển: đổi phòng ban tự bỏ bộ phận phòng cũ, BE chặn bộ phận không thuộc phòng; đã sửa dữ liệu prod (14 QĐ, 14 PLHĐ, 8 hồ sơ NV → bộ phận để trống).

- 11945-dinh-bien-het-hieu-luc — Redmine #11945 → @cuong61n → .plans/gop-db/11945-dinh-bien-het-hieu-luc/plan.md
  Trạng thái: 🟢 Code + test xong (30/10/2026), chưa commit (worktree gop_db). QĐ định biên có trạng thái tính động Hết hiệu lực 1 phần / Hết hiệu lực; tab phòng đã bị thay tô đỏ + tooltip.

- sidebar-hub-hien-du-chu — phản hồi nhóm chat 30/10 → @cuong61n → .plans/gop-db/sidebar-hub-hien-du-chu/plan.md
  Trạng thái: 🟢 Code + test xong (30/10/2026), chưa commit (worktree gop_db). Menu hub (rail + panel nhóm con) hiện đủ chữ, xuống dòng thay vì cắt "…".

- 11937-popup-chon-hang-sl-km-lap-rap (#11937) → @junfoke → .plans/gop-db/11937-popup-chon-hang-sl-km-lap-rap/plan.md
  Chuyển Hoàn thành: 2026-10-30. Trạng thái: 🟢 Đã push — hrm-api `task_11937` → `develop` (`c224f04cc`), ERP → `develop_02` (`f67c7f0304`); merge `develop` → `gop_db` hrm-api + client. 13/11: TPE test đạt → ERP `task_11937` vào `gop_db` (`0bbafa8ba7`), xong cả 3 repo.

- 11932 chức danh người ký — phía HRM (#11932) → @junfoke → erp/.plans/chuc-danh-nguoi-ky-hop-dong/plan.md
  Chuyển Hoàn thành: 2026-10-30. Trạng thái: 🟢 HĐ SC-BH + HĐ bán HRM đã lên `develop` (api `d8bce2a3c`, client `9395a6bbc`). Rule mới: người ký/duyệt lấy Chức danh HRM, không lấy Chức vụ (`hrm/CLAUDE.md`).

- Đợt QA 30/10 (#11916 #11910 #11925 #11929 #11923 #11930 #11836; #11865 không sửa) → @junfoke → van-chuyen-bao-cao / finance-product-import-direct-transfer / finance-product-import-request / ton-kho-dau-ky / product-import-form-rework (plan.md mục 30/10)
  Chuyển Hoàn thành: 2026-10-30. Trạng thái: 🟢 client `137f82d43` đã lên origin/develop, API không đổi. #11865: cần cấp quyền "Xem giá vốn hàng hoá" cho TK test dev.

- quan-ly-hang-hoa #11906 (thêm nhanh NCC + Hình ảnh bắt buộc) → @junfoke → .plans/gop-db/quan-ly-hang-hoa/viec-con-lai.md
  Chuyển Hoàn thành: 2026-10-30. Trạng thái: 🟢 api `49e6fdf42`, client `5172d8dc3` đã lên gop_db + develop.

- fix-loc-pct-theo-hop-dong (không Redmine) → @junfoke → .plans/gop-db/fix-loc-pct-theo-hop-dong/plan.md
  Chuyển Hoàn thành: 2026-10-30. Trạng thái: 🟢 api `c2d9376dc` đã lên gop_db + develop.

- finance-bill-income-request — Redmine #11918 (Phase 17) → @khoipv → .plans/gop-db/finance-bill-income-request/plan.md (mục "Phase 17")
  Trạng thái: 🟢 **Đã push `develop` (29/10/2026)** — api `423116a46`, client `9e93e61be`. Bước tiếp: deploy dev → QA test lại #11918.
  Scope: form (Lý do thu → textarea full ngang, hàng đầu phủ kín, cột +/xóa sticky phải) · bản in (cột cố định `colgroup`, chừa chỗ ký 15px) · popup hợp đồng Thu bán hàng lọc theo người lập như ERP `create_bill_income` (`usage=bill_income_request`, opt-in).
  ⚠️ GOTCHA: CSS chung popup in ép `padding !important` cho ô `.no-border` → giãn vùng ký phải chèn div `signature-space` + inline `!important`, padding inline vô tác dụng. 3 file, không migration.
  Chuyển Hoàn thành: 2026-10-29.

- xuat-tai-lieu-chuyen-doi → @junfoke → .plans/gop-db/xuat-tai-lieu-chuyen-doi/plan.md
  Trạng thái: 🟢 **Đợt 1–3 xong, đã đẩy Drive (02/11/2026)**: 7 danh mục kho + 5 báo cáo + 7 phiếu (SRS + HDSD + tab TC 44–62). Còn: user điền sheet Checklist; rà `NGHI_LOI.md` cùng user.

- so-chi-tiet-cong-no-ncc → @junfoke → .plans/gop-db/so-chi-tiet-cong-no-ncc/plan.md
  Trạng thái: 🟢 **Xong + đối chiếu ERP khớp 7 ca + review (04/11/2026)**, nhánh `feat/so-chi-tiet-cong-no-ncc`, đã commit (api `e8773a469` + `eaf6fc507`, client `21a7df575` + `e05d27860`), ĐÃ merge develop + push 04/11 (merge api `5465d9946`, client `5e2fb0997` — gộp xung đột seeder với quyền Quyết toán thưởng NS quý; dev cần `permission:sync` + gán 2 quyền NCC vào vai trò). Test 37/37. Seeder +2 quyền. Tách khung sổ chi tiết `AccountLedgerService` + trait `AccountDebtCommon` dùng chung với 2 màn NV; sửa kèm 2 màn NV (chuyển trang / In / Excel theo bộ lọc đã áp).
  Scope: màn Sổ chi tiết công nợ phải trả NCC + In (ERP không có) + Excel; màn 4/4 nhóm công nợ.
  Spec: docs/superpowers/specs/gop-db/2026-11-04-so-chi-tiet-cong-no-ncc-design.md | Tóm tắt: .plans/gop-db/so-chi-tiet-cong-no-ncc/design.md

- cong-no-khach-hang → @junfoke → .plans/gop-db/cong-no-khach-hang/plan.md
  2 màn ERP Kế toán công nợ › Khách hàng, làm từng màn. Nhánh `feat/cong-no-khach-hang` (2 repo, từ `gop_db` 10/11/2026).
  Trạng thái: ✅ 2 màn KH (`/finance/customer-ledger-details`, `/finance/customer-debt-balances`) + chuyển 3 màn NV/NCC sang
  kiểm quyền theo mã — đã merge + push develop 10/11 (api `df407199e`, client `39c427075`), đã chạy trên dev-hrm. Chưa lên gop_db.
  Deploy: `permission:catalog-sync` (mã KH thêm `hrm`). Spec: docs/superpowers/specs/gop-db/2026-11-10-so-chi-tiet-cong-no-kh-design.md
- yeu-cau-xuat-tach-ghep → @junfoke → .plans/gop-db/yeu-cau-xuat-tach-ghep/plan.md
  Port 2 màn ERP Phiếu yêu cầu xuất tách + xuất ghép (1 khung chung) + nối chuỗi ĐNXK/PXK/PXH/Phiếu nhập (5 phase).
  Trạng thái: 🟢 Code xong toàn bộ chuỗi (Phase 1-5 + 4b) 13/11/2026, đã push nhánh + merge vào `develop` để test (api `7a10f899d`, client `d488578fd`), CHƯA lên gop_db. Deploy: permission:catalog-sync. Nhánh `feat/yc-xuat-tach-ghep` (thư mục chính 2 repo), cuối: api `067bf9445`, client `f86e7c9fc` (13/11 chiều: rà toàn chuỗi + bù phần thiếu so với ERP — trừ hàng nhập thẳng & chặn vượt SL ở hàm PXH dùng chung, loại 19 TK Có).
  14/11: fix QA #12160 #12161 #12163 #12165 → develop (client `27d347314`, api `6266c272c`); chờ user: bỏ Người duyệt/Ngày duyệt ở chi tiết?
  Spec: docs/superpowers/specs/gop-db/2026-11-12-yeu-cau-xuat-tach-ghep-design.md | Tóm tắt: .plans/gop-db/yeu-cau-xuat-tach-ghep/design.md
- tuyen-duong-xa-moi-sau-sap-nhap → @junfoke → .plans/gop-db/tuyen-duong-xa-moi-sau-sap-nhap/plan.md
  Trạng thái: 🟡 **Đã xuất Excel đề xuất (05/11/2026)**: `D:\CompanyProject\DB\tuyen_duong\tuyen_duong_moi_de_xuat.xlsx` — Lớp 1 1.826 tuyến (301 cần khảo sát) + Lớp 2 1.847 tuyến (102 cần khảo sát), km gợi ý Goong. Chờ nghiệp vụ duyệt km → viết lệnh nhập → khoá tuyến cũ.

- loc-nhan-vien-theo-quyen-company-department-filter → @junfoke → .plans/gop-db/loc-nhan-vien-theo-quyen-company-department-filter/plan.md
  Trạng thái: ✅ **Đã push gop_db + develop (05/11/2026)** — client `50ea799f7`. `CompanyDepartmentFilter.vue` ô Nhân viên lọc theo quyền xem của màn. Chưa thử Đơn xin nghỉ / quyền phòng ban, bộ phận.

- Ghi nhanh 07/11/2026 (@junfoke), chi tiết ở plan từng màn: fix phản hồi #12063 bản in công nợ NV + #12066 tab Bốc xếp phiếu nhập hàng (api `18e72f6b9`, client `1af092419`) · #12068 Bảng cân đối công nợ NV (api `ebaa18a76`, client `72ff17b3a`), đã lên develop · #12069 đang làm (ô NV đã nghỉ, sửa `V2BaseCompanyDepartmentFilter` được user đồng ý).

- Ghi nhanh 06/11/2026 (@junfoke), chi tiết ở plan từng màn: fix phản hồi #12042/#12040 Phiếu phân chia thị trường + #12020 YC nhập hàng (api `fb890c98d`, client `8b6321dbc`) · #12056/#12057/#12051 (client `4269cf7cc`, đã lên develop) · popup chọn hàng ERP thêm cột Thời gian bảo hành (api `36269786a` + ERP `5e6cb6bdf4`) · testcase Sổ chi tiết công nợ NCC (111 TC) + Bảng cân đối công nợ NV (106 TC).

- Ghi nhanh 05/11/2026 (@junfoke), chi tiết ở plan từng màn: #12013 Sổ chi tiết công nợ NV + #12014/#12016 Công nợ đầu kỳ KH-HĐ (api `280c343e6`, client `fcde078c1`, chờ user xác nhận 2 chỗ đổi quyết định cũ) · #11996 lọc Ghi chú 6 màn hàng hoá (`viec-con-lai.md`) · giảm RAM build FE 6,1 → 2,2 GB `e212d0cfb` (`fe-build-toi-uu`) · merge task_11694/11695 vào develop (`division-market-employee`).

- bang-can-doi-cong-no-nv → @junfoke → .plans/gop-db/bang-can-doi-cong-no-nv/plan.md
  Trạng thái: ✅ **Xong, đã merge develop + push (03/11/2026)** — api `9b12040ae`, client `f2831eb45` (nhánh `feat/bang-can-doi-cong-no-nv`, kéo theo cả Sổ chi tiết `d1d77cadd` / `3e6581b38` + ô số chuyến xe `d59dec8d8`); merge develop api `66ce147dd`, client `66a3d7d47`. Test 16 (+15 Sổ chi tiết). Làm mới hết gọi tải 2 lần (cả 2 màn). Seeder +2 quyền — dev cần `permission:sync`. Tách phần chung 2 màn ra trait `EmployeeDebtCommon`.
  Scope: màn Bảng cân đối phát sinh công nợ nhân viên + In + Excel (ERP không có) + drill-down sang Sổ chi tiết; màn 3/4 nhóm công nợ NV.
  Spec: docs/superpowers/specs/gop-db/2026-11-03-bang-can-doi-cong-no-nhan-vien-design.md | Tóm tắt: .plans/gop-db/bang-can-doi-cong-no-nv/design.md

- so-chi-tiet-cong-no-nv → @junfoke → .plans/gop-db/so-chi-tiet-cong-no-nv/plan.md
  Trạng thái: ✅ **Xong, đã lên origin/develop 03/11/2026** (đi cùng merge Bảng cân đối), nhánh `feat/so-chi-tiet-cong-no-nv`, commit api `d1d77cadd`, client `3e6581b38`; kèm client `d59dec8d8` sửa ô số chuyến xe. Seeder +2 quyền. Chờ user: index `account_details` (TK lớn 6 tháng 6s → 2,7s).
  Scope: màn Sổ chi tiết công nợ nhân viên (Tài chính › Kế toán công nợ › Nhân viên) + In + Excel; màn 2/4 nhóm công nợ NV.
  Spec: docs/superpowers/specs/gop-db/2026-11-02-so-chi-tiet-cong-no-nhan-vien-design.md | Tóm tắt: .plans/gop-db/so-chi-tiet-cong-no-nv/design.md

- hach-toan-cpvc-nhanh → @junfoke → .plans/gop-db/hach-toan-cpvc-nhanh/plan.md
  Trạng thái: 🟢 **BE + FE xong, test 18/18 + bấm thử local + review toàn nhánh (02/11/2026)**, nhánh `feat/hach-toan-cpvc-nhanh` (2 repo, từ origin/develop), đã commit (api `1afcdb68c`, client `bb317da69`), **đã lên origin/develop 02/11** (client merge `48477d3e8`). Seeder +5 quyền — lên dev/prod chạy `permission:sync` rồi gán quyền kế toán.
  Scope: màn Danh sách cần hạch toán chi phí vận chuyển nhanh (Tài chính › Nhập hàng) + sửa nguồn giao nhanh của phiếu KT giống ERP (loại tiền, NV, popup HĐ).
  Spec: docs/superpowers/specs/gop-db/2026-11-02-hach-toan-cpvc-nhanh-design.md | Tóm tắt: .plans/gop-db/hach-toan-cpvc-nhanh/design.md

- chuyen-xe-cho-hang → @junfoke → .plans/gop-db/chuyen-xe-cho-hang/plan.md
  13/11: fix #12149 #12150 → develop (api `7109ca401`, client `2e11a108a`).
  Trạng thái: 🟢 **BE + FE xong, test + bấm thử local (31/10/2026)**, nhánh `feat/chuyen-xe-cho-hang` (2 repo), đã commit + vào origin/develop (api `e009c9b7f`, client `d833b045b`); sửa ô số đồng nhất (cả Chuyến xe khác + khối chuyến xe phiếu kho) chuyển sang nhánh `feat/so-chi-tiet-cong-no-nv` — client `d59dec8d8` (user chốt 03/11: không sửa nhánh cũ đã merge). Còn: thử lưu PXK gắn chuyến trên dev (ĐNXK local lỗi dữ liệu lô có sẵn).
  Scope: màn Chuyến xe chở hàng trọn luồng (trừ phiếu hạch toán — giữ ERP) + PXK HRM gắn chuyến + popup tạo nhanh chuyến ở PXK/PNK. Giữ nguyên cách tính ERP (kể cả CXK về lại không ×2 cước).
  Spec: docs/superpowers/specs/gop-db/2026-10-31-chuyen-xe-cho-hang-design.md | Tóm tắt: .plans/gop-db/chuyen-xe-cho-hang/design.md

- chuyen-xe-khac → @junfoke → .plans/gop-db/chuyen-xe-khac/plan.md
  Chuyển Hoàn thành: 2026-10-29. Trạng thái: 🟢 Đã lên origin/develop (api `4fcd3b774` + merge `8ef8d7842`, client `015d86f34`), có Excel 1 phiếu. Còn: test tuyến cố định với bảng giá hiệu lực thật; xem ảnh nút Xuất Excel.
  Scope: màn Chuyến xe khác trọn luồng (DS, thêm/sửa/chi tiết 3 kiểu, xuất phát → kết thúc → duyệt, không duyệt, in, Excel) ở phân hệ Vận chuyển; phiếu hạch toán giữ ERP.
  ⚠️ GOTCHA: ERP không kiểm quyền ở BE (chỉ ẩn nút) — HRM chặn đúng điều kiện nút; `is_bulky` = "Nhân viên chịu phí"; `activity_has_other_delivery_trip_accounting.employee_id` TINYINT.
  Spec: docs/superpowers/specs/gop-db/2026-10-27-chuyen-xe-khac-design.md | Tóm tắt: .plans/gop-db/chuyen-xe-khac/design.md

- phieu-theo-form-quoc-gia → @junfoke → .plans/gop-db/phieu-theo-form-quoc-gia/plan.md
  Chuyển Hoàn thành: 2026-10-29. Trạng thái: 🟢 SRS + HDSD 16 màn "DNS đang fix" theo form Danh mục quốc gia đã đẩy lên Drive (32 file, giữ ID). Lần sau đẩy bằng `push_drive.py`. Còn: đổi trạng thái 16 dòng trên sheet theo dõi.

- nhap-khac-ghi-chu-dong-hang (#11908) → @junfoke → .plans/gop-db/nhap-khac-ghi-chu-dong-hang/plan.md
  Chuyển Hoàn thành: 2026-10-29. Trạng thái: 🟢 Xong ERP + HRM. ERP đã merge + push `develop_02`; HRM đã lên origin/develop (api `52a17fa86`, client `b489fb882`). 30/10: đã merge `task_11908` vào `gop_db` ERP (+ migration cột note đặt ở cả 2 repo).
  Scope: cột Ghi chú từng dòng hàng loại Nhập khác — YCNH sửa được + chặn trùng trên cả phiếu; ĐNNK / dự kiến / PNK / PNH chỉ xem.

- fix-don-nghi-14505-doi-loai-nghi (không Redmine) → @cuong61n → .plans/gop-db/fix-don-nghi-14505-doi-loai-nghi/plan.md
  Chuyển Hoàn thành: 2026-10-29. Trạng thái: 🟢 Đã sửa dữ liệu PROD 29/10/2026 (đổi loại nghỉ BHXH → Nghỉ phép, tính lại công 28–29/10), không đổi code.

- fix-rice-trung-nhan-vien-bao-cao (không Redmine) → @cuong61n → .plans/gop-db/fix-rice-trung-nhan-vien-bao-cao/plan.md
  Chuyển Hoàn thành: 2026-10-29. Trạng thái: 🟢 Đã dọn dữ liệu PROD 29/10/2026 (36 dòng cơm trùng ở hrm_erp_gop + hrm_toyota), không đổi code; Toyota để nguyên theo quyết định user.
  Scope: Báo cáo cơm chi tiết hiện trùng nhân viên do dòng rice_employee_infos mồ côi (lưu hồ sơ lỗi trước fix 08/09/2026).

- 11567-duyet-tai-ql-don (#11567 web + #11568 app) → @cuong61n → .plans/gop-db/11567-duyet-tai-ql-don/plan.md
  Chuyển Hoàn thành: 2026-10-28 (code xong/đã test/đã push từ trước, trước đó quên chuyển mục).
  Trạng thái: 🟢 Đã push GitHub 19/10/2026 nhánh `develop` cả 3 repo (hrm-api bd3d9866a, hrm-client 73c591228, TPE_APP 68d2b71); CHƯA kéo về server. Test: BE 61/61, web 44/44, app iOS+Android đạt.
  Scope: Duyệt/Từ chối ở 6 màn QL đơn chấm công (mở màn duyệt sẵn có, như màn Phê duyệt) + siết quyền API duyệt theo phạm vi phòng quản lý.

- 11741-chuc-vu-sua-cap-bac (#11741) → @cuong61n → .plans/gop-db/11741-chuc-vu-sua-cap-bac/plan.md
  Chuyển Hoàn thành: 2026-10-28 (code xong/đã test/đã push từ trước, trước đó quên chuyển mục).
  Trạng thái: 🟢 Đã push (16/10/2026) nhánh `fix-11741-chuc-vu-sua-cap-bac` cả 2 repo, chờ PR về `gop_db`; worktree đã xoá.
  Scope: sửa cấp bậc chức vụ → cảnh báo QĐ định biên (hết hiệu lực) / QĐ quy chế lương (chỉ cảnh báo) / phòng đã định biên. Tóm tắt: .plans/gop-db/11741-chuc-vu-sua-cap-bac/design.md

- permission-seeder-sync → @cuong61n → .plans/gop-db/permission-seeder-sync/plan.md
  Chuyển Hoàn thành: 2026-10-28 (code xong/đã test/đã push từ trước, trước đó quên chuyển mục).
  Seeder quyền HRM + ERP chuyển từ "xoá hết tạo lại theo id" sang upsert theo `(guard, name)`, khai rõ `RENAMED`/`REMOVED`, có `--dry-run`. Bắt đầu 14/10/2026.
  Spec: docs/superpowers/specs/gop-db/2026-10-14-permission-seeder-sync-design.md
  Trạng thái: 🟢 ĐÃ merge gop_db + deploy PROD 15/10/2026 (api 180147fab, ERP bd2a8d4c6a); quyền thực tế prod trước = sau. Đã cleanup prod. Còn: deploy dev, báo team cách khai quyền mới (skill permission-seeder), xoá permission_legacy_ids.php sau khi mọi môi trường đã sync.

- quotation-no-project → @cuong61n → .plans/gop-db/quotation-no-project/plan.md
  Chuyển Hoàn thành: 2026-10-28 (code xong/đã test/đã push từ trước, trước đó quên chuyển mục).
  Báo giá không gắn Dự án TKT (tester 13/10 + #11651): tạo → duyệt → chốt Trúng thầu → Lập hợp đồng. Bắt đầu 13/10/2026.
  Trạng thái: 🟢 Đã push gop_db 13/10 (api b61be531f, client fc94827b6) + 14/10 phản hồi tester (api feb3e4cd6, client b98d50568). Deploy nhớ chạy migration 2026_10_13_000001.

- task-11566-audit-name (#11566) → @cuong61n → .plans/gop-db/task-11566-audit-name/plan.md
  Chuyển Hoàn thành: 2026-10-28 (code xong/đã test/đã push từ trước, trước đó quên chuyển mục).
  Trạng thái: code xong trên `gop_db`, CHƯA commit (03/10/2026) — 202 file BE + 13 FE. Chờ user review, chốt mã 255/50, test.

- admin-tra-soat-theo-phieu (#11523) → @cuong61n → .plans/gop-db/admin-tra-soat-theo-phieu/plan.md
  Chuyển Hoàn thành: 2026-10-28 (code xong/đã test/đã push từ trước, trước đó quên chuyển mục).
  Trạng thái: đã push nhánh `task_11523` + merge vào `develop` (30/09/2026). Chưa merge về gop_db; server cần chạy migration.

- department-lead-employee-id → @cuong61n → .plans/gop-db/department-lead-employee-id/plan.md
  Chuyển Hoàn thành: 2026-10-28 (code xong/đã test/đã push từ trước, trước đó quên chuyển mục).
  Trạng thái: ✅ **Đã deploy PROD + migrate (25/09/2026)** — commit `484ee95fd` + `32246d20c` trên `gop_db`. Còn: nghiệp vụ chốt 14 phòng ERP ghi khác HRM cũ.
  PROD sau gộp DB: `departments.department_lead_id`/`parts.part_lead_id` là `employees.id` (nghĩa ERP) nhưng HRM đọc như
  `employee_infos.id` → 75/84 phòng, 20/25 bộ phận hiện sai trưởng. Chốt: giữ nghĩa ERP, HRM quy đổi bằng custom cast.

- vehicle-catalogs → @cuong61n → .plans/gop-db/vehicle-catalogs/plan.md
  Chuyển Hoàn thành: 2026-10-28 (code xong/đã test/đã push từ trước, trước đó quên chuyển mục).
  Trạng thái: 🟢 **BE + FE xong, đã test API thật (22/09/2026). Chưa verify trình duyệt, chưa commit.**
  Port 5 danh mục Xe từ ERP sang nhóm menu "Danh mục xe" của phân hệ Danh mục chung:
  Hãng xe · Dòng xe · Phân loại xe · Model xe · Đời xe (dùng lại bảng ERP `vehicle_*` trên DB gộp).
  Chốt: thêm cột `code` + sinh mã cho 1.730 bản ghi cũ; **giữ nguyên `status` 1/0 của ERP**, HRM
  ánh xạ 0 ⇄ 2 ở Entity; xóa bị chặn khi còn danh mục con hoặc còn bản ghi nghiệp vụ tham chiếu
  (`products.model_id` gần 39.000 dòng); đủ Xuất Excel + Import 5 màn; 10 quyền mới id 1590–1599.
  Có sửa 1 file dùng chung (user duyệt): thêm hook `duplicateNameScopeColumns()` vào
  `ImportsCatalogRows` để giữ luật trùng tên theo cấp cha của ERP.

- smart-filter-panel-migration → @cuong61n → .plans/gop-db/smart-filter-panel-migration/plan.md
  Chuyển Hoàn thành: 2026-10-28 (code xong/đã test/đã push từ trước, trước đó quên chuyển mục).
  Trạng thái: 🟢 **XONG Phase 0–6, đã verify trên trình duyệt** (21/09/2026). **Chưa commit, chưa push.**
  Gom toàn bộ bộ lọc về **một** panel: 56 file chuyển `V2BaseFilterPanel` → `V2BaseSmartFilterPanel`,
  51 file đã dùng Smart nhưng thiếu `floating` được bật + dọn placeholder trùng nhãn.
  `components/V2BaseFilterPanel.vue` **đã xoá**.
  4 component dùng chung được bổ sung (user duyệt từng cái): panel truyền `required`;
  panel + `V2BaseFilterFieldControl` nhận `in-modal` (→ `V2BaseSelectInModal`);
  control nhận `field.multiple`; `V2BaseFieldCategoryApplicationFilter` nhận `floating`.
  Skill `list-page` đã chốt: panel duy nhất · `floating` bắt buộc · khoảng cách trên/dưới khối lọc `pb-2` (12px).
  **Đã verify Playwright** (20 màn): sửa thêm 6 lỗi UI — nhãn float đè chip, viền đôi ô chọn nhiều,
  ô chọn nhiều 42px, 62 ô ngày 32px, 9 ô tìm-từ-xa thiếu `height`, ô Tag 32px (gốc chung:
  CSS `.ff` thua specificity CSS riêng của control). Gộp nốt 31 cặp "từ ngày – đến ngày" ở 30 màn.
  Kết quả: 0 màn thiếu `floating`, 0 màn tách ô ngày, mọi ô lọc cao đúng 36px. Tổng 113 file.
  Bước tiếp: user duyệt rồi commit/push.

- **cai-dat-phan-he — Cài đặt phân hệ (ẩn/hiện phân hệ + từng mục menu)** → @cuong61n →
  Chuyển Hoàn thành: 2026-10-28 (code xong/đã test/đã push từ trước, trước đó quên chuyển mục).
  `.plans/gop-db/cai-dat-phan-he/design.md` · `plan.md` ·
  spec `docs/superpowers/specs/gop-db/2026-09-14-cai-dat-phan-he-design.md`
  Trạng thái: **XONG TOÀN BỘ, ĐÃ TEST TAY** (2026-09-14) — chưa commit.
  Màn mới `/timesheet/setting/subsystems` liệt kê đủ 24 phân hệ + ~600 mục menu để tick ẩn/hiện,
  mặc định có tick. Bảng mới `menu_settings` chỉ lưu mục BỊ TẮT; key = đường dẫn nhãn
  (`finance::Thu chi::Phiếu thu`) vì ~345 mục placeholder không có link.
  Màn đọc thẳng registry `components/subsystems.js` → **menu thêm mới sau này tự có mặt**, không phải sửa gì.
  Lọc cắm vào 6 bề mặt sẵn có (topbar · sidebar cây · sidebar hub · lưới Tổng quan hub · màn chọn phân hệ ·
  dropdown chuyển phân hệ) + middleware FE chặn gõ thẳng URL → `/feature-unavailable`.
  3 checkbox ERP/Quyết định/Cơm rời khỏi màn Cài đặt (vẫn ghi song song key cũ `use_erp`/`use_decision`/`use_rice`);
  **"Sử dụng CRM" ở lại** vì `use_crm` là cờ đồng bộ CRM Mate, không phải phân hệ.
  ⚠️ **Trùng mục đích với `prod-cutover` Phần B** (allowlist fail-closed cho PROD, chưa code) —
  cut-over PROD phải seed sẵn danh sách ẩn, không dựng cơ chế thứ hai. Xem mục 6 của spec.

- wr-service-quotation (chứng từ 3) → @cuong61n → .plans/gop-db/wr-service-quotation/plan.md
  Chuyển Hoàn thành: 2026-10-28 (code xong/đã test/đã push từ trước, trước đó quên chuyển mục).
  📌 24/09/2026 — user chốt 4 việc treo: **bỏ** khối "Người duyệt" ở phiếu bảo hành · **không sửa**
  phạm vi Super Admin · **chưa làm** testcase/mô tả nghiệp vụ bản HRM · **giữ** phiếu thử id 10370.
  Luồng dịch vụ hết việc nhỏ treo; còn Phụ lục bổ sung/giảm + 4 mảng hợp đồng phụ thuộc phân hệ khác.
  Trạng thái: **HOÀN THÀNH CODE + ĐÃ TEST BE VÀ GIAO DIỆN** (2026-08-21). Chưa sinh testcase /
  mô tả nghiệp vụ. Cột "Giá vốn" khoá sau quyền `Xem giá vốn hàng hoá` (user chốt) — đã cấp quyền
  đó cho vai trò Super admin trên DB local để test.
  Port màn ERP "Phiếu cung cấp thông tin làm báo giá" — chứng từ THỨ 3 của dây chuyền dịch vụ.
  Phạm vi user chốt 2026-08-21: **chỉ chứng từ 3** (chứng từ 4 Báo giá dịch vụ để đợt sau), tiền
  **tính ở giao diện như ERP**, khối Phiếu bảo hành **giữ dữ liệu nhưng chưa dựng màn**.
  BE: 11 entity + service + notifier + print service + request + controller + 2 resource,
  13 route, 3 quyền mới (id 1515–1517), **KHÔNG migration** (12 bảng ERP đã có trên DB gộp).
  FE: 11 file `pages/customer-care/wr-information-requests/` + `utils/wrServiceQuotationMoney.js`
  + 1 mục menu; nút "Tạo phiếu cung cấp thông tin" ở chứng từ 2 đã nối sang màn này.
  ⚠️ Bảng dữ liệu **dùng chung với Báo giá dịch vụ** qua cột `type` — mọi truy vấn phải kèm `type`.
  Verify: toàn luồng chạy thật trên DB gộp (danh sách/lọc/xuất/in · prefill · lưu nháp · gửi đi kèm
  thông báo đúng người · từ chối · xoá trả trạng thái 2 chứng từ trước); module tính tiền FE đối
  chiếu **39 phiếu thật** khớp tuyệt đối với bản tính ở máy chủ; 11 file `.vue` compile sạch.
  Test GIAO DIỆN trên cổng 3002: lập phiếu · sửa số lượng · thêm dịch vụ · thêm thiết bị bảo dưỡng
  + gói · chuyển Sửa chữa ↔ Bảo hành · lưu · in · xoá · cảnh báo chưa lưu — **tìm và sửa 2 lỗi**:
  thiếu cờ quyền giá vốn ở màn lập mới, và **Lưu nháp luôn thất bại** vì cột `quotation_term`
  NOT NULL nhận `null` (đã thêm `fillDefaults()`).
  ⚠️ Nút "Tạo báo giá dịch vụ" chưa điều hướng được (chứng từ 4 chưa port) — tạm báo toast.

- warranty-repair-handle-request → @cuong61n → .plans/gop-db/warranty-repair-handle-request/plan.md
  Chuyển Hoàn thành: 2026-10-28 (code xong/đã test/đã push từ trước, trước đó quên chuyển mục).
  Trạng thái: **HOÀN THÀNH CODE + ĐÃ TEST + ĐÃ GIAO TÀI LIỆU** (2026-08-21).
  Tài liệu kèm theo: `testcase.xlsx` (87 TC), `Mô tả nghiệp vụ - Phiếu xử lý yêu cầu.docx`,
  testcase bản ERP ở `erp/.plans/warranty-repair-handle-request-erp/` (57 TC).
  Nút "Tạo phiếu cung cấp thông tin" nay đã nối sang chứng từ 3 (không còn báo toast).
  Port màn ERP "Phiếu xử lý yêu cầu" (`/admin/customer-care/warranty_repair_handle_requests`) —
  chứng từ THỨ 2 của dây chuyền dịch vụ, lập từ Phiếu yêu cầu kiểm tra sửa chữa – bảo hành.
  Đã khảo sát: 6 trạng thái · 4 quyền · 3 bảng (`warranty_repair_handle_requests` 5.259 dòng) ·
  mỗi dòng thiết bị chọn LỖI THIẾT BỊ (nhiều) + HÀNH ĐỘNG (Tư vấn điện thoại / CCTT làm báo giá).
  Mọi dòng đều "Tư vấn điện thoại" → phiếu và phiếu yêu cầu gốc đều thành "Đã tư vấn điện thoại";
  ngược lại → "Chờ CCTT", báo cho người có QUYỀN "Tạo phiếu cung cấp thông tin", phiếu yêu cầu gốc
  thành "Đã xử lý".

- warranty-repair-request → @cuong61n → .plans/gop-db/warranty-repair-request/plan.md
  Chuyển Hoàn thành: 2026-10-28 (code xong/đã test/đã push từ trước, trước đó quên chuyển mục).
  Trạng thái: **HOÀN THÀNH CODE + ĐÃ TEST + ĐÃ GIAO TÀI LIỆU** (2026-08-20).
  Code đã chuyển về đúng phân hệ CSKH (`Modules/CustomerCare`, `/customer-care/warranty-repair-requests`,
  menu CSKH → Kiểm tra bảo hành sửa chữa). Tài liệu kèm theo: `testcase.xlsx` (97 TC),
  `Mô tả nghiệp vụ - …docx` (11 chương), testcase bản ERP ở `erp/.plans/warranty-repair-request-erp/`.
  Port màn ERP "Yêu cầu kiểm tra sửa chữa – bảo hành" (`/admin/customer-care/warranty_repair_requests`)
  — chứng từ ĐẦU TIÊN của dây chuyền 9 chứng từ phân hệ Dịch vụ.
  Scope user chốt: **full như ERP** (3 tab · CRUD · Chuyển phòng tiếp nhận · Từ chối · In phiếu ·
  In danh sách · Xuất Excel), giữ đủ **9 trạng thái**, bảng thiết bị đủ **3 nguồn** tp/tpc/ncck,
  **copy nguyên tên quyền ERP**.
  BE: 8 file `Modules/CustomerCare` + 12 route + 4 quyền (id 1177–1180). **KHÔNG có migration** —
  2 bảng `warranty_repair_requests` (5.625 dòng) / `warranty_repair_request_products` đã có sẵn.
  FE: 9 file `pages/customer-care/warranty-repair-requests/` + 1 mục menu.
  Dùng lại đồ có sẵn: popup KH `ChooseErpCustomerModal`, thiết bị KH
  `assign/customers/{id}/equipment`, 2 mẫu in ERP `report_templates` 277/278.
  Verify: 3 tab + Resource + 2 mẫu in chạy thật trên DB gộp; 9 file `.vue` compile sạch.
  ⚠️ Nút "Tạo phiếu xử lý yêu cầu" chưa điều hướng được (màn đó chưa port) — tạm báo toast.
  📌 Session này còn sửa **tài sản chung**: bổ sung quy tắc "BE trả `status_color`" + bảng 9 mã màu
  chuẩn vào `.claude/skills/list-page/SKILL.md` (mục 3c-1, 3c-2) và `CLAUDE.md` → cần PR riêng.

- history-action-groups → @cuong61n → .plans/gop-db/history-action-groups/plan.md
  Chuyển Hoàn thành: 2026-10-28 (code xong/đã test/đã push từ trước, trước đó quên chuyển mục).
  Trạng thái: **CODE DONE + ĐÃ TEST (2026-08-15)**. Chuẩn hoá bộ lọc "Loại hoạt động" của khối/popup
  Lịch sử về **đúng 3 nhóm cố định dùng chung cho cả 10 màn**: `create` Tạo mới · `update` Thay đổi
  thông tin · `status` Thay đổi trạng thái. Trước đây mỗi entity tự khai danh mục riêng (KH 5 loại,
  task 3, phiếu bàn giao 8) + nhãn gắn tên đối tượng nên mỗi màn một dropdown.
  Mấu chốt: **nhóm chỉ dùng để LỌC, nhãn chi tiết từng dòng vẫn giữ trên timeline** → không màn nào
  mất khả năng lọc (7 hành động của Phiếu bàn giao đều là chuyển trạng thái → gom vào `status`).
  BE: `SystemLogService` thêm `ACTION_GROUP_LABELS`/`ACTION_GROUP_MAP`/`groupOfAction()`, `finalize()`
  gắn `action_group` cho mọi log, `getFilterOptions()` trả 3 nhóm cho mọi type.
  ⚠️ Bẫy đã tránh: mở cố định cả `performers` thì `performerOptions()` không lọc được công ty cho 9 loại
  còn lại → liệt kê **toàn bộ 783 nhân viên**; nên `performers` vẫn chỉ trả cho `customer`.
  FE: `SystemInfoSection.vue` + `CustomerHistoryModal.vue` lọc theo `action_group`, options hard-code 3 nhóm.
  Đã ghi vào tài sản chung: skill `entity-history` §0a + `CLAUDE.md` (nguyên tắc **bản ghi đã khoá thì
  không cho sửa/xoá — chặn ở BE bằng 423, FE chỉ ẩn nút**).
  Bước tiếp: user review. **Chưa port sang `tpe-develop-assign`** (nhánh đó cũng có khối Lịch sử) — chờ chốt.

- theo-doi-theo-kho → @khoipv → .plans/gop-db/theo-doi-theo-kho/plan.md (design: .plans/gop-db/theo-doi-theo-kho/design.md · spec: docs/superpowers/specs/gop-db/2026-10-27-theo-doi-theo-kho-design.md)
  Port màn ERP "Kho › Theo dõi theo kho" (`warehouse.forActivities` → `warehouse.{id}.activities`): danh sách kho → bảng hoạt động nhập/xuất của 1 kho. Bắt đầu 27/10/2026, nhánh `develop` (cả 2 repo).
  Trạng thái: 🟢 ĐÃ PUSH `develop` 28/10 (api `1731d3a4c`, client `6f0ece1ba`). CHƯA bấm thử trình duyệt. Tiếp: user bấm thật; deploy cần quyền "Quản lý kho" trong seeder + gán role.
  Chuyển Hoàn thành: 2026-10-28.

- phieu-xuat-kho-dieu-chinh-kiem-ke → @khoipv → .plans/gop-db/phieu-xuat-kho-dieu-chinh-kiem-ke/plan.md (design: .plans/gop-db/phieu-xuat-kho-dieu-chinh-kiem-ke/design.md · spec: docs/superpowers/specs/gop-db/2026-10-27-phieu-xuat-kho-dieu-chinh-kiem-ke-design.md)
  Port màn ERP "Kho › Xuất kho › Phiếu xuất kho điều chỉnh kiểm kê" (`warehouse_inventory_exports`, mã PXKĐCKK) — đối xứng màn Phiếu nhập kho điều chỉnh kiểm kê. Bắt đầu 27/10/2026, nhánh `develop` (cả 2 repo).
  28/10: fix #11893 (Lưu nháp chỉ bắt Phiếu kiểm kê · Lưu và tiếp tục · link phiếu kiểm kê) ĐÃ PUSH `develop` (api `ddd23d04c`, client `f8f362a51`). Store đầu-cuối chưa test (DB local không còn phiếu kiểm kê lập được).
  Chuyển Hoàn thành: 2026-10-28.

- phieu-xuat-dieu-chinh-sai-so-lieu → @khoipv → .plans/gop-db/phieu-xuat-dieu-chinh-sai-so-lieu/plan.md (design: .plans/gop-db/phieu-xuat-dieu-chinh-sai-so-lieu/design.md · spec: docs/superpowers/specs/gop-db/2026-10-27-phieu-xuat-dieu-chinh-sai-so-lieu-design.md)
  Port màn ERP "Kho › Xuất kho › Phiếu xuất điều chỉnh sai số liệu" (`warehouse_reexports`). Bắt đầu 27/10/2026, nhánh `develop` (cả 2 repo).
  Trạng thái: 🟢 ĐÃ PUSH `develop` 27/10 (api `1c1f73892`, client `ce0107575`) — smoke test API 2 góc nhìn OK; CHƯA bấm thử trình duyệt. Tiếp: deploy chạy `PermissionsTableSeeder` → admin gán 4 quyền xem.
  28/10: fix #11890 (8/9 mục) ĐÃ PUSH `develop` (api `ddd23d04c`, client `f8f362a51`). Còn treo: "Bốc xếp chọn NCC xong vỡ font/lệch ô" — cần mở trình duyệt tái hiện.
  Chuyển Hoàn thành: 2026-10-28.

- hoat-dong-kho → @khoipv → .plans/gop-db/hoat-dong-kho/plan.md (spec: docs/superpowers/specs/gop-db/2026-10-26-hoat-dong-kho-design.md)
  28/10: fix #11894 (vạch màu mép trái thay tô cả dòng) · #11895 (Excel giãn dòng) · #11904 (width cột khi sort) ĐÃ PUSH `develop` (client `6f0ece1ba`).
  Port ERP `warehouseInfo.activities` (Kho › Hoạt động kho). Bắt đầu 26/10/2026.
  Chuyển Hoàn thành: 2026-10-27.

- bao-cao-hang-thua-thieu-sau-tong-kiem-ke → @khoipv → .plans/gop-db/bao-cao-hang-thua-thieu-sau-tong-kiem-ke/plan.md (spec: docs/superpowers/specs/gop-db/2026-10-25-bao-cao-hang-thua-thieu-sau-tong-kiem-ke-design.md)
  28/10: fix #11886 (ô Kỳ, ô chọn chữ thường, công ty thuê hiện tên) ĐÃ PUSH `develop`.
  Port ERP `warehouseReport.selfInventoryReport` (Kho › Báo cáo kho) → `/warehouse/self-inventory-report`. Bắt đầu 25/10/2026; không quyền + phạm vi y ERP (user chốt).
  Chuyển Hoàn thành: 2026-10-27.

- the-kho → @khoipv → .plans/gop-db/the-kho/plan.md (spec: docs/superpowers/specs/gop-db/2026-10-22-the-kho-design.md)
  Chuyển Hoàn thành: 2026-10-27.

- bao-cao-ton-kho-chi-tiet-mat-hang → @khoipv → .plans/gop-db/bao-cao-ton-kho-chi-tiet-mat-hang/plan.md (spec: docs/superpowers/specs/gop-db/2026-10-22-bao-cao-ton-kho-chi-tiet-mat-hang-design.md)
  Chuyển Hoàn thành: 2026-10-27.

- bao-cao-ton-kho-tong-hop-mat-hang → @khoipv → .plans/gop-db/bao-cao-ton-kho-tong-hop-mat-hang/plan.md (spec: docs/superpowers/specs/gop-db/2026-10-23-bao-cao-ton-kho-tong-hop-mat-hang-design.md)
  Port ERP `warehouseReport.stockGeneralProduct` → `/warehouse/stock-general-product`. Bắt đầu 23/10/2026; tách query tồn chung `WarehouseStockReportService` (user chốt).
  Chuyển Hoàn thành: 2026-10-27.

- bao-cao-ton-kho-theo-vi-tri → @khoipv → .plans/gop-db/bao-cao-ton-kho-theo-vi-tri/plan.md (spec: docs/superpowers/specs/gop-db/2026-10-23-bao-cao-ton-kho-theo-vi-tri-design.md)
  Port ERP `warehouseReport.stockLocationProduct` → `/warehouse/stock-location-product`. Bắt đầu 23/10/2026; tách thêm 3 hàm vào `WarehouseStockReportService` (user chốt) — Thẻ kho + màn Chi tiết gọi lại, số không đổi.
  Chuyển Hoàn thành: 2026-10-27.

- bao-cao-ton-theo-kho → @khoipv → .plans/gop-db/bao-cao-ton-theo-kho/plan.md (spec: docs/superpowers/specs/gop-db/2026-10-24-bao-cao-ton-theo-kho-design.md)
  Port ERP `warehouseReport.stockWareshouseProduct` → `/warehouse/stock-warehouse-product`. Bắt đầu 24/10/2026; khuôn màn Tổng hợp theo mặt hàng, chi tiết theo KHO. ĐÃ PUSH develop 24/10 (api `f637713a6`, client `612fede85`); Playwright đã test.
  Chuyển Hoàn thành: 2026-10-27.

- tong-hop-xuat-nhap-ton → @khoipv → .plans/gop-db/tong-hop-xuat-nhap-ton/plan.md (spec: docs/superpowers/specs/gop-db/2026-10-24-tong-hop-xuat-nhap-ton-design.md)
  Port ERP `warehouseReport.changeSummaryReport` (Kho › Báo cáo kho) → `/warehouse/change-summary-report`. Bắt đầu 24/10/2026.
  Chuyển Hoàn thành: 2026-10-27.

- chan-tab-lech-cong-ty — Fix lỗ hổng: công ty đang làm dùng chung mọi tab ⇒ tab cũ đọc/ghi nhầm công ty (lộ ở Cập nhật giá bán: TPE sửa giá mã TPE bị sàn "của TPE"). BE middleware `EnsureSameCompany` 409 khi `X-Company-Id` lệch; FE popup bắt tải lại + báo tab khác qua storage. Bắt đầu 27/10/2026 → @namdangit → .plans/gop-db/chan-tab-lech-cong-ty/plan.md (spec: docs/superpowers/specs/gop-db/2026-10-27-chan-tab-lech-cong-ty-design.md)
  Chuyển Hoàn thành: 2026-10-27. Đã push `gop_db` (api `bf24b5f5b`, client `4eb26ea7d`); deploy cần 2 repo cùng lúc + restart Nuxt. Còn treo: `update-company-role` không kiểm chủ hồ sơ / quyền công ty.

- bien-ban-xu-ly-thua-thieu-kiem-ke — Port màn Biên bản xử lý hàng thừa, thiếu sau kiểm kê ERP (`inventory_audit_reports`) sang Tài chính › Kiểm kê — Duyệt ghi bút toán 3381/3341/711, 3341/1381/811. Bắt đầu 21/10/2026 → @khoipv → .plans/gop-db/bien-ban-xu-ly-thua-thieu-kiem-ke/plan.md (spec: docs/superpowers/specs/gop-db/2026-10-21-bien-ban-xu-ly-thua-thieu-kiem-ke-design.md)
  Chuyển Hoàn thành: 2026-10-22.

- due-configs — Cấu hình chặn luồng hàng quá hạn. Mở lại 20/10/2026 cho Redmine #11722 phản hồi (tester: HRM chưa chặn YC nhập hàng + "check luôn các phần khác") → @khoipv → .plans/gop-db/due-configs/plan.md (spec: docs/superpowers/specs/gop-db/2026-10-13-due-configs-design.md)
  Chuyển Hoàn thành: 2026-10-22.

- kiem-ke-theo-hang-hoa — Port màn PHIẾU Kiểm kê theo hàng hóa ERP (`self_inventories`, Kho › Kiểm kho) sang HRM — màn con của Kế hoạch kiểm kê theo hàng hóa, bám màn anh em Kiểm kê theo vị trí. Bắt đầu 20/10/2026 → @khoipv → .plans/gop-db/kiem-ke-theo-hang-hoa/plan.md (spec: docs/superpowers/specs/gop-db/2026-10-20-kiem-ke-theo-hang-hoa-design.md)
  28/10: fix #11887 (popup kế hoạch: KH tổng theo điều kiện ngày của nút Lập phiếu) ĐÃ PUSH `develop` (api `ddd23d04c`).
  Chuyển Hoàn thành: 2026-10-22.

- ke-hoach-tong-kiem-ke-hang-hoa — Port màn Kế hoạch tổng kiểm kê hàng hóa ERP (`self_inventory_request_alls`) sang Tài chính › Kiểm kê — bám màn anh em Kế hoạch kiểm kê theo hàng hóa. Bắt đầu 20/10/2026 → @khoipv → .plans/gop-db/ke-hoach-tong-kiem-ke-hang-hoa/plan.md (spec: docs/superpowers/specs/gop-db/2026-10-20-ke-hoach-tong-kiem-ke-hang-hoa-design.md)
  Chuyển Hoàn thành: 2026-10-22.

- ke-hoach-kiem-ke-theo-hang-hoa — Port màn Kế hoạch kiểm kê theo hàng hóa ERP (`self_inventory_requests`) sang Tài chính › Kiểm kê — bám màn anh em Kế hoạch kiểm kê theo vị trí. Bắt đầu 20/10/2026 → @khoipv → .plans/gop-db/ke-hoach-kiem-ke-theo-hang-hoa/plan.md (spec: docs/superpowers/specs/gop-db/2026-10-20-ke-hoach-kiem-ke-theo-hang-hoa-design.md)
  Chuyển Hoàn thành: 2026-10-22.

- phieu-dieu-chuyen-vi-tri — Port màn Phiếu điều chuyển vị trí ERP (`position_transfers`) sang phân hệ Kho — ghi tồn vật lý qua `PhysicalStockWriter::transferLot()`. Bắt đầu 19/10/2026 → @khoipv → .plans/gop-db/phieu-dieu-chuyen-vi-tri/plan.md (spec: docs/superpowers/specs/gop-db/2026-10-19-phieu-dieu-chuyen-vi-tri-design.md)
  Chuyển Hoàn thành: 2026-10-22.

- kiem-ke-theo-vi-tri — chuyển màn ERP "Kiểm kê theo vị trí" (phiếu kiểm kê — `position_inventories` type=1, `positionInventoryResult.*`) sang HRM → @khoipv → .plans/gop-db/kiem-ke-theo-vi-tri/plan.md (spec: docs/superpowers/specs/gop-db/2026-10-19-kiem-ke-theo-vi-tri-design.md)
  Chuyển Hoàn thành: 2026-10-19.

- ke-hoach-kiem-ke-theo-vi-tri — chuyển màn ERP "Kế hoạch kiểm kê theo vị trí" (`position_inventories`, Kế toán › Kiểm kê) sang HRM → @khoipv → .plans/gop-db/ke-hoach-kiem-ke-theo-vi-tri/plan.md (spec: docs/superpowers/specs/gop-db/2026-10-17-ke-hoach-kiem-ke-theo-vi-tri-design.md)
  Chuyển Hoàn thành: 2026-10-19.

- lookup-product-arrived-notifies — chuyển màn ERP "Tổng hợp phiếu báo hàng về" sang HRM (`/lookup/product-arrived-notifies`, Tra cứu - thông báo › Thông báo) → @khoipv → .plans/gop-db/lookup-product-arrived-notifies/plan.md (spec: docs/superpowers/specs/gop-db/2026-10-14-lookup-product-arrived-notifies-design.md)
  Chuyển Hoàn thành: 2026-10-15.

- report-limit-debt-employees — chuyển màn ERP "Báo cáo hạn mức công nợ nhân viên" sang HRM (`/finance/report-limit-debt-employees`, Kế toán Công nợ › Nhân viên) → @khoipv → .plans/gop-db/report-limit-debt-employees/plan.md (spec: docs/superpowers/specs/gop-db/2026-10-14-report-limit-debt-employees-design.md)
  Chuyển Hoàn thành: 2026-10-15.

- declare-limit-debts — chuyển màn ERP "Khai báo hạn mức công nợ khách hàng" sang HRM (`/finance/declare-limit-debts`, Kế toán Công nợ › Khách hàng) → @khoipv → .plans/gop-db/declare-limit-debts/plan.md (spec: docs/superpowers/specs/gop-db/2026-10-14-declare-limit-debts-design.md)
  Chuyển Hoàn thành: 2026-10-15.

- report-limit-debts — chuyển màn ERP "Báo cáo hạn mức công nợ khách hàng" sang HRM, phân hệ Kế toán → Kế toán Công nợ → Khách hàng → @khoipv → .plans/gop-db/report-limit-debts/plan.md (spec: docs/superpowers/specs/gop-db/2026-10-13-report-limit-debts-design.md)
  Chuyển Hoàn thành: 2026-10-13.
  13/10: BE + FE code xong, đã push develop (api 759f6e652, client 78f4e5ac0), smoke test API pass, compile FE pass. Không quyền, không migration. Sửa 4 lỗi ERP (dư nợ luôn 0, lọc KH sai id, chỉ tiêu đọc cột không tồn tại, popup NVKD sai). Chờ user mở trình duyệt kiểm.

- legacy-master-data-cleanup — dọn bộ danh mục cũ trùng mã (Nhóm ngành / Nhóm giải pháp) → @khoipv → .plans/gop-db/legacy-master-data-cleanup/plan.md
  Chuyển Hoàn thành: 2026-10-13.
  19 NN + 117 NGP đổ thẳng DB ngày 24/04/2026 → trùng mã/tên trên prod + dev; dọn bằng seeder `CleanupLegacyDuplicateCatalogsSeeder`.

- benefit-rates — chuyển màn ERP "Hệ số công nghệ theo nhóm hàng hóa" sang HRM, phân hệ Quản trị hệ thống → @khoipv → .plans/gop-db/benefit-rates/plan.md (spec: docs/superpowers/specs/gop-db/2026-10-13-benefit-rates-design.md)
  Chuyển Hoàn thành: 2026-10-13.
  13/10: BE + FE code xong, đã push develop (api 6f573d9fe, client 75edefacc), smoke test API pass, compile FE pass. Không quyền, không migration. Chờ user mở trình duyệt kiểm.

- list-bill-accounting — chuyển màn ERP "Danh sách loại phiếu hạch toán" (chỉ xem) sang HRM, phân hệ Quản trị hệ thống → @khoipv → .plans/gop-db/list-bill-accounting/plan.md (spec: docs/superpowers/specs/gop-db/2026-10-13-list-bill-accounting-design.md)
  Chuyển Hoàn thành: 2026-10-13.
  13/10: BE + FE code xong, đã push develop (api d07b353f6, client 6c3b2fb2c), smoke test API 5/5, compile FE pass. Không quyền, không migration. Chờ user mở trình duyệt kiểm.

- doi-ten-khu-vuc-thanh-vung — đổi tên danh mục Khu vực → Vùng (chỉ chữ hiển thị, không đổi DB) → @khoipv → .plans/gop-db/doi-ten-khu-vuc-thanh-vung/plan.md
  Chuyển Hoàn thành: 2026-10-13.

- delivery-request — chuyển màn ERP "Phiếu yêu cầu vận chuyển, bốc xếp" sang HRM → @khoipv → .plans/gop-db/delivery-request/plan.md (spec: docs/superpowers/specs/gop-db/2026-10-08-delivery-request-design.md)
  Chuyển Hoàn thành: 2026-10-13.
  08/10: BE + FE code xong (chưa commit), smoke test API pass, compile FE pass. Chờ user mở trình duyệt kiểm + chạy seeder quyền 1695-1698.

- buy-service-accounting — chuyển màn ERP "Hạch toán mua dịch vụ" (màn 4/4 chuỗi Mua dịch vụ) sang HRM → @khoipv → .plans/gop-db/buy-service-accounting/plan.md (spec: docs/superpowers/specs/gop-db/2026-10-12-buy-service-accounting-design.md)
  Chuyển Hoàn thành: 2026-10-13.
  12/10: BE + FE code xong (chưa commit), smoke test API 42/42 + test âm quyền, test Playwright luồng danh sách / tạo / duyệt (ghi sổ) / xoá / bảo hiểm, dữ liệu test đã dọn.
  Chờ: khởi động lại dev server để kiểm 4 sửa ở màn Yêu cầu · gán quyền 1703-1705 · seeder dev/prod.

- buy-service-accounting-request — chuyển màn ERP "Yêu cầu hạch toán mua dịch vụ" sang HRM → @khoipv → .plans/gop-db/buy-service-accounting-request/plan.md (spec: docs/superpowers/specs/gop-db/2026-10-12-buy-service-accounting-request-design.md)
  Chuyển Hoàn thành: 2026-10-13.
  12/10: BE + FE code xong (chưa commit), smoke test API + test race 2 tiến trình pass, compile FE pass, final review đã sửa.
  Chờ: user mở trình duyệt kiểm · gán 4 quyền 1699-1702 cho vai trò (local đã insert) · seeder trên dev/prod.

- du-an-tkt-chi-nguoi-tao-duoc-sua → @namdangit → .plans/gop-db/du-an-tkt-chi-nguoi-tao-duoc-sua/plan.md
  Hoàn thành: 2026-10-08 — **ĐÃ PUSH gop_db** hrm-api `b7083c389` · hrm-client `72a537559`.
  Dự án TKT: chỉ NGƯỜI TẠO được sửa form + lưu phiếu thu thập; 4 quyền "Xem danh sách dự án TKT theo …" chỉ còn xem. Đóng / Chốt GP / Gia hạn giữ quy tắc NV KD phụ trách.
  Kiểm API + Playwright MCP 2 chiều; e2e mới `prospective-project-can-edit.api.spec.ts` 6/6 (e2e/ không nằm trong git). Còn: cập nhật SRS Dự án TKT (BR-10) nếu cần.
  Spec: docs/superpowers/specs/gop-db/2026-10-08-du-an-tkt-chi-nguoi-tao-duoc-sua-design.md | Tóm tắt: .plans/gop-db/du-an-tkt-chi-nguoi-tao-duoc-sua/design.md

- sale-transport-cost-by-staff → @junfoke → .plans/gop-db/sale-transport-cost-by-staff/plan.md
  Chuyển Hoàn thành: 2026-10-06 — đã push `develop` cả 2 repo. Còn: chạy SQL quyền 1680-1682 trên server · kế toán xác nhận cước không mã công việc.
  Trạng thái: 🟢 **CODE XONG BE + FE, khớp ERP + Playwright (05/10/2026)**, nhánh `develop`. **Đã push `develop`.**
  Port "Báo cáo chi phí vận chuyển theo NV kinh doanh" → `/sale/transport-cost-by-staff`, quyền 1680-1682 (chỉ mở rộng phạm vi).
  Còn lại: chạy SQL quyền 1680-1682 trên server.
  Spec: docs/superpowers/specs/gop-db/2026-10-05-sale-transport-cost-by-staff-design.md | Tóm tắt: .plans/gop-db/sale-transport-cost-by-staff/design.md

- presale-division-market-report → @junfoke → .plans/gop-db/presale-division-market-report/plan.md
  Chuyển Hoàn thành: 2026-10-06 — đã push `develop` cả 2 repo. Còn: chạy SQL quyền 1679 trên server + gán vai trò.
  Trạng thái: 🟢 **CODE XONG BE + FE, đã đối chiếu ERP + Playwright (05/10/2026)**, nhánh `develop`. **Đã push `develop`.**
  Port "Báo cáo phân chia thị trường" → `/assign/report/division-market` (CSKH trước bán), quyền mới id 1679.
  Còn lại: chạy SQL quyền 1679 trên server + gán cho vai trò.
  Spec: docs/superpowers/specs/gop-db/2026-10-05-presale-division-market-report-design.md | Tóm tắt: .plans/gop-db/presale-division-market-report/design.md

- finance-bill-adjust-dept-request (fix 03/10, Phase 47) → @khoipv → .plans/gop-db/finance-bill-adjust-dept-request/plan.md
  Hoàn thành: 2026-10-05 — đã fix lỗi popup chọn hợp đồng hiện HĐ của khách bên kia (popup mở trước khi prop objectId kịp cập nhật).

- bao-cao-tong-hop-cskh-tiem-nang → @namdangit → .plans/gop-db/bao-cao-tong-hop-cskh-tiem-nang/plan.md
  Hoàn thành: 2026-10-04 — **ĐÃ MERGE + PUSH gop_db + DEPLOY VPS (user xác nhận)**. hrm-api `85a1c59d7` · hrm-client `a6ad678d0`; nhánh feature `gop_db-bao-cao-tong-hop-cskh-tiem-nang` đã push.
  Màn `/assign/report/potential-customer-tracking` (CSKH trước bán › Báo cáo thị trường): nhu cầu Đang theo dõi + dự án TKT tiến trình 2→9 theo Phòng ▸ Sales ▸ KH, tại thời điểm xem. Quyền 1676–1678 (type 29) + nới `Meeting::canView` cho quyền báo cáo; 4 nhóm quyền báo cáo thị trường chuyển type 4 → 29.
  PHPUnit 21 ca (+45 dịch vụ xanh) · e2e 13/13. Spec: docs/superpowers/specs/gop-db/2026-10-04-bao-cao-tong-hop-cskh-tiem-nang-design.md

- finance-declare-debt-beginning → @junfoke → .plans/gop-db/finance-declare-debt-beginning/plan.md
  Chuyển Hoàn thành: 2026-10-03 — đã push `develop` cả 2 repo. Còn: chạy SQL quyền 1615-1622 trên server · bấm thử Import + tải Excel.
  Trạng thái: 🟢 **CODE XONG BE + FE, đã kiểm API + Playwright (01/10/2026)**, nhánh `develop`. **Đã commit vào `develop`** (soát git 03/10). Port 2 màn Khai báo đầu kỳ công nợ KH + NCC.
  Còn lại: chạy SQL quyền 1615-1622 trên server · bấm thử Import + tải Excel trên giao diện.
  Spec: docs/superpowers/specs/gop-db/2026-10-01-finance-declare-debt-beginning-design.md | Tóm tắt: .plans/gop-db/finance-declare-debt-beginning/design.md

- catalog-usage-check → @junfoke → .plans/gop-db/catalog-usage-check/plan.md
  Chuyển Hoàn thành: 2026-10-03 — đã merge + push `develop` cả 2 repo. Còn: QA test theo file Excel.
  Trạng thái: 🟢 **CODE XONG BE + FE, đã kiểm tinker + API + Playwright (03/10/2026)**, nhánh `feat/catalog-usage-check` → **ĐÃ MERGE vào `develop` (03/10/2026), chưa push.** Commit `hrm-api` e84617c28 (merge 06f166850) · `hrm-client` 0c39eb2e9 (merge c6ae8dc30).
  Check Xóa/Khóa cho 20 danh mục chuyển ERP→HRM theo khảo sát màn đang dùng (Excel ở thư mục gốc). Xóa: chặn khi đã dùng; Khóa: chỉ chặn khi còn danh mục con Hoạt động.
  Spec: docs/superpowers/specs/gop-db/2026-10-03-catalog-usage-check-design.md | Tóm tắt: .plans/gop-db/catalog-usage-check/design.md

- lookup-stock-companies → @junfoke → .plans/gop-db/lookup-stock-companies/plan.md
  Chuyển Hoàn thành: 2026-10-03 — đã push `develop` cả 2 repo. Còn: đối chiếu popup trên dev · chốt quyền xuất Excel.
  Trạng thái: 🟢 **CODE XONG BE + FE, đã đối chiếu ERP + Playwright (02/10/2026)**, nhánh `develop`. **Đã commit vào `develop`** (soát git 03/10).
  Port màn ERP "Báo cáo hàng có thể bán theo công ty" → `/lookup/stock-companies` (phân hệ Thông báo) + popup Hàng đang về.
  Còn lại: đối chiếu popup trên dev (local `order_stock_progress` = 0 dòng) · chốt quyền xuất Excel (ERP id 507 không có trên DB gộp).
  Spec: docs/superpowers/specs/gop-db/2026-10-02-lookup-stock-companies-design.md | Tóm tắt: .plans/gop-db/lookup-stock-companies/design.md

- buy-service-request → @junfoke → .plans/gop-db/buy-service-request/plan.md
  Chuyển Hoàn thành: 2026-10-03 — code đã vào `develop` + `gop_db` (verify trọn luồng + đối chiếu ERP 292/298 từ 23/09); dòng "bắt đầu code" bên dưới là cũ. Còn: nghiệm thu cột NCC trên cổng dev.
  Trạng thái: 📄 **Xong Phase 0 (design + plan + spec), đã tạo nhánh, bắt đầu code** (22/09/2026).
  Scope: port màn **Yêu cầu mua dịch vụ** (ERP `buy_service_requests`) — đầu chuỗi 4 màn Mua dịch vụ.
  BE `Modules/Finance`, FE `/finance/buy-service-requests`, menu phân hệ **Bán hàng** (`sale-hub.js:153`).
  3 màn sau (HĐ mua dịch vụ · YC hạch toán · Hạch toán) **giữ ở ERP**; nút "Lập hợp đồng" trỏ `ERP_URL`.
  ⚠️ GOTCHA: `syncDetails()` xóa-rồi-insert dòng chi tiết → phải GIỮ `contracted_qty` (cột do ERP ghi),
  không thì phiếu đã lập hợp đồng bị reset tiến độ. Trạng thái 6/7 cũng chỉ đọc.
  Có làm **Lịch sử thay đổi** đủ 2 nơi → thêm bảng MỚI `buy_service_request_history` (không đụng bảng ERP).
  ⚠️ Dump `gop_db` ở local THIẾU `customers` (user xác nhận) → cột NCC trống ở local là bình thường,
  phải nghiệm thu trên cổng dev. Phase 1 xong: migration history + 5 quyền (1586-1590) + 3 entity.
  Phase 1-3 XONG: 5 quyền (1586-1590) · bảng history · 3 entity · 14 route · service đọc+ghi ·
  history + notify. Test end-to-end 2 kịch bản đã chạy, DB dọn sạch về 81 phiếu / 98 dòng.
  Phase 1-4 XONG (BE đủ: đọc · ghi · 2 nấc duyệt · lịch sử · thông báo · in 417/416 · xuất Excel).
  Đã rà tài liệu pull 22/09: bỏ `messages()` khỏi FormRequest (dùng lang file), xuất Excel theo
  4 mắt xích `ExportColumnRegistry` + `DynamicExport`; plan Phase 5/6 cập nhật theo skill mới.
  Phase 1-5 XONG. Màn danh sách đã verify trên trình duyệt (lọc, badge, xuất Excel, menu Bán hàng).
  ⚠️ Ô lọc đo ra 32px trong khi skill list-page ghi 36px — màn khuôn `product-natures` cũng 32px
  trên cùng bản `gop_db`, chờ user quyết có sửa component dùng chung không.
  Phase 6 + 6b XONG, đã verify TRỌN LUỒNG trên trình duyệt (lưu, 2 nấc duyệt, in, lịch sử 2 nơi,
  xóa) — console 0 lỗi, dọn sạch dữ liệu test. 5 lỗi thật tự phát hiện đã sửa (chi tiết ở plan.md).
  ⚠️ Lịch sử dùng bảng CHUNG `catalog_histories` + trait `LogsCatalogHistory` ⇒ KHÔNG còn migration.
  Phase 8 XONG: đối chiếu HRM vs ERP trên 149 nhân viên x 2 preset → 292/298 khớp; 6 chỗ lệch đều
  do cơ chế dùng chung (5 Super admin - chủ ý; 1 do trait cộng phòng của chính mình - chờ quyết).
  Tìm ra + sửa 1 lỗi: preset 'chờ tôi duyệt' không lọc phòng ban cho TP. Checklist grep sạch 8/8.
  2/3 điểm treo đã chốt (23/09): ô lọc 32px là TÀI LIỆU sai → đã sửa 3 file skill theo code;
  trait cộng phòng của chính mình → GIỮ NGUYÊN (quy ước chung phân hệ Tài chính), đã ghi docblock+spec.
  Còn lại: cột NCC trống ở local do dump thiếu `customers` → nghiệm thu trên cổng dev rồi merge gop_db.
  Spec: docs/superpowers/specs/gop-db/2026-09-22-buy-service-request-design.md | Tóm tắt: .plans/gop-db/buy-service-request/design.md

- finance-product-import-request → @junfoke → .plans/gop-db/finance-product-import-request/plan.md
  Chuyển Hoàn thành: 2026-10-03 — xong Phase 1-16 (lần cuối 22/09). Còn: user review trên dev + đóng 16 issue Redmine; mục [ ] lẻ xem plan.md.
  Trạng thái: **XONG PHASE 1-15** (2026-08-21) — gồm 16 bug tester redmine 11074-11089, các đợt phản hồi bổ sung,
  Phase 15 bỏ tab preset + 2 nút mở sang ERP (màn Kho chưa port).
  Port màn "Phiếu Yêu cầu nhập hàng" sang Tài chính; 8 loại phiếu + 4 luồng duyệt, 0 migration.
  Còn nợ: `V2Footer` dùng chung vẫn để nút In xanh + chữ "Không duyệt" (lệch chuẩn, ảnh hưởng mọi màn).
  Bước tiếp: user review trên dev rồi đóng 16 issue Redmine.
  Chi tiết + gotcha: plan.md

- finance-accounting-prepick-cancel → @junfoke → .plans/gop-db/finance-accounting-prepick-cancel/plan.md
  Chuyển Hoàn thành: 2026-10-02 (dọn mục Đang làm) — code đã vào nhánh chung; mục [ ] lẻ còn lại xem plan.md.
  Trạng thái: 🟢 **Code xong + verify (29/09), CHƯA commit.** Worktree `.worktrees/accounting-prepick-cancel`
  (cả 2 repo, nhánh `feat/finance-accounting-prepick-cancel`). Còn: user commit, đối chiếu 2 cổng trên dev.
  Port màn ERP `accounting_prepick_cancels` (Kế toán → Giữ hàng) — màn cuối nhóm Giữ hàng. GHI TỒN THẬT.
  ⚠️ GOTCHA: `prepick_logs` ghi `AccountingPrepickCancelDetailCustomer` + **id dòng KH** (không phải id phiếu);
  lô tra theo công ty NV chủ lô, `company_id` phiếu = công ty người lập.
  Spec: `docs/superpowers/specs/gop-db/2026-09-28-finance-accounting-prepick-cancel-design.md` | Tóm tắt: `design.md`

- dong-bo-luu-va-tiep-tuc → @junfoke → .plans/gop-db/dong-bo-luu-va-tiep-tuc/plan.md
  Chuyển Hoàn thành: 2026-10-02 (dọn mục Đang làm) — code đã vào nhánh chung; mục [ ] lẻ còn lại xem plan.md.
  Trạng thái: **CODE XONG (FE), đang verify tay** (2026-09-05). Redmine #11177.
  Mục tiêu: mọi màn Tạo mới đều có nút "Lưu và tiếp tục" — lưu xong ở lại màn, form về trắng.
  Phạm vi: 3 popup danh mục (vụ việc, mã phí, nguồn vốn) + 26 trang Tạo mới của Tài chính & CSKH.
  Hạ tầng mới: `utils/mixins/saveAndContinueMixin.js` (form) + `saveAndContinuePageMixin.js` (trang vỏ, remount bằng `:key`).
  Không áp dụng: màn không có Tạo mới (Cập nhật nhanh giá dịch vụ, Danh sách hàng giữ, Danh mục serial) và màn Tạo bắt buộc đi từ yêu cầu nguồn trên URL (Phiếu xuất hàng, Nhập/Xuất kho, Phiếu giữ hàng kho).
  Spec: docs/superpowers/specs/gop-db/2026-09-05-dong-bo-luu-va-tiep-tuc-design.md | Tóm tắt: .plans/gop-db/dong-bo-luu-va-tiep-tuc/design.md

- product-classification-catalogs (Redmine #11421) → @junfoke → .plans/gop-db/quan-ly-hang-hoa/product-classification-catalogs/plan.md
  Chuyển Hoàn thành: 2026-10-02 (dọn mục Đang làm) — code đã vào nhánh chung; mục [ ] lẻ còn lại xem plan.md.
  Trạng thái: 🟢 **XONG CẢ 5 PHASE (29/29 task), đã verify trên trình duyệt** (18/09/2026).
  **Chưa commit, chưa push.**
  ⚠️ 1 điểm lệch checklist chờ user quyết: `V2BaseImportToolbar` (component DÙNG CHUNG) chỉ cho
  Import khi hết dòng lỗi, khác rule "vẫn import được, chỉ lấy dòng hợp lệ".
  Import/Xuất Excel: 18 route mới, payload import dùng khoá chung `rows`.
  BE: 7 bảng + 12 quyền (id 1574-1585, group 'Danh mục hàng hóa', type 9) + 36 route + 11/11 test xanh.
  FE: menu nhóm "Hàng hóa" + 6 màn `pages/master-data/*` (index + modal) theo khuôn customer-scopes.
  6 danh mục mới phân hệ Danh mục chung: Tính chất hàng hóa · Nhóm chức năng · Nhóm sản phẩm ·
  Loại sản phẩm · Chính sách kinh doanh · Đặc tính sản phẩm. 7 bảng mới, **không đụng cây cũ**
  `scopes/chapters/job_groups/job_clusters/groups`. Danh mục để trống, dùng chung toàn hệ thống,
  giao diện danh sách + modal theo khuôn `pages/assign/customer-scopes/`.
  ⚠️ `product_families` (mới, Nhóm sản phẩm) KHÁC `groups` (nhóm hàng hóa cũ của ERP, 886 dòng).
  Nhánh: `feat/11421-danh-muc-quy-hoach-hang-hoa` từ `gop_db` ở cả 2 repo.
  Spec: docs/superpowers/specs/gop-db/2026-09-18-product-classification-catalogs-design.md

- **catalog-import-export — Import + Export cho các màn Danh mục đã chuyển ERP → HRM** → @junfoke →
  Chuyển Hoàn thành: 2026-10-02 (dọn mục Đang làm) — code đã vào nhánh chung; mục [ ] lẻ còn lại xem plan.md.
  `.plans/gop-db/catalog-import-export/design.md` · `plan.md` ·
  spec `docs/superpowers/specs/gop-db/2026-09-10-catalog-import-export-design.md`
  Trạng thái: **XONG TOÀN BỘ 20/20 TASK, CHỜ NGHIỆM THU** (2026-09-11). Nhánh
  `feat/catalog-import-export` (tách từ `gop_db`), **chưa commit**.
  Kết quả: **13 màn có Import**, **9 màn có thêm Export**. Mỗi màn đã chạy thật: validate ra đúng
  số dòng hợp lệ/lỗi với đúng thông báo, import ghi đúng DB + Lịch sử thay đổi, không đẻ danh mục
  cha, export khớp `total` của danh sách; dữ liệu thử đều đã xoá.
  Không dựng framework mới: mixin `FinanceImportMixin` đổi tên thành `CatalogImportMixin` dùng chung,
  file mẫu **sinh động tại FE** từ chính `importColumns` qua hàm mới `buildImportTemplate()`.
  Có 19 unit test PHPUnit (`CurrencyImportValidationTest` 10, `ProvinceImportValidationTest` 9).
  ⚠️ **GOTCHA phải biết khi sửa tiếp** (chi tiết trong `plan.md`):
  · 3 lớp `ApiController` khác nhau — **9/13 controller KHÔNG có `responseBadRequest()`**;
  · `nations` không có cột `code`, mã nằm ở `country_code`;
  · khoá chống trùng thật: Tiền tệ/Quốc gia/Ngân hàng/Ghi chú BD trùng **2 khoá**, Tỉnh/TP theo
    (quốc gia+khu vực), Phường/xã theo (tỉnh+tên), Costs theo nhóm `type IS NULL`;
  · cột trạng thái trên bảng đặt key riêng (`workStatus`, `nationStatus`…) nên phải khai
    `exportFieldKeyMap`, không thì popup rớt cột Trạng thái.
  🐞 **Đã sửa 3 lỗi CÓ SẴN gặp dọc đường** (ngoài phạm vi feature, user duyệt sửa):
  · `NationService` sort `nations.code` → cột thật `country_code`, bấm sắp xếp cột Mã quốc gia trả
    500 (nay 200);
  · màn Phường/xã **chưa bao giờ ghi được Lịch sử thay đổi** — `wards.id` không AUTO_INCREMENT
    nhưng model khai `incrementing = true` nên `getKey()` = 0 làm `logCatalogCreate()` thoát sớm;
  · N+1 `Ward::canDelete()` (1 query/dòng) khiến API danh sách Phường/xã mất 23s/5.000 dòng →
    gom 1 query còn **3s**; đã đối chiếu 200 bản ghi, 0 sai lệch kết quả `can_delete`.

- **finance-product-transfer — Phiếu điều chuyển hàng (ERP `product_transfers` → HRM)** → @junfoke →
  Chuyển Hoàn thành: 2026-10-02 (dọn mục Đang làm) — code đã vào nhánh chung; mục [ ] lẻ còn lại xem plan.md.
  `.plans/gop-db/finance-product-transfer/khao-sat.md` · `design.md` · `plan.md`
  Trạng thái: **MỚI KHẢO SÁT XONG — chưa có dòng code nghiệp vụ nào** (2026-09-04).
  Nhánh riêng `feat/finance-product-transfer` (hrm-api + hrm-client, tách từ `gop_db`).
  Màn ERP `Warehouse\ProductTransfersController`, mã `PDCH-`, bảng đã có sẵn 309 phiếu trên DB gộp
  (không cần migration bảng chính). Chuyển hàng giữa 2 **kho kế toán** trong cùng 1 kho vật lý;
  2 trạng thái, "Duyệt" = hạch toán ngay (ghi `accounting_stocks` + `accounting_stock_logs` + bút toán
  Nợ 156/Có 156), hạch toán rồi khoá vĩnh viễn.
  ⚠️ GOTCHA: mục menu "Phiếu điều chuyển hàng" TRƯỚC ĐÂY bị gán nhầm link sang màn **Phiếu yêu cầu
  chuyển hàng** (`product-transfer-requests`) — 2 màn KHÁC nhau, ERP để ở 2 nhóm menu khác nhau.
  Đã trả về đúng chỗ 2026-09-04 (Task 0.2). Đừng gán link màn khác vào mục đó nữa.
  ⚠️ GOTCHA: **KHÔNG** mở rộng `AccountingStockService` cho màn này — `in_acc_warehouse` chỉ là SUM
  thô của kho kế toán đang chọn, không trừ pending; màn tự query. (Bản khảo sát đầu ghi sai.)
  Chốt với user: sửa 13 lỗi ERP theo chuẩn HRM · tách 2 method FIFO khỏi
  `WarehouseExportAccountingService` (chỉ 1 caller) · CÓ làm lịch sử thao tác (ERP không có) ·
  KHÔNG làm huỷ phiếu/đảo bút toán.
  Bước tiếp theo: viết spec → Phase 1 tách FIFO + test hồi quy màn Phiếu xuất hàng.

- finance-prepick-expiring → @junfoke → .plans/gop-db/finance-prepick-expiring/plan.md
  Chuyển Hoàn thành: 2026-10-02 (dọn mục Đang làm) — code đã vào nhánh chung; mục [ ] lẻ còn lại xem plan.md.
  Trạng thái: **XONG — ĐÃ MERGE VÀO `gop_db`** (2026-09-04), cả 2 repo ahead origin/gop_db 2 commit,
  **chưa push** (user tự đẩy lên dev).
  Nhánh `feat/finance-prepick-expiring` (cả 2 repo, tách từ `gop_db`), worktree
  `.worktrees/finance-prepick-expiring` — tái sử dụng worktree cũ của finance-product-import-request.
  Port màn "Hàng sắp hết hạn giữ" bản KẾ TOÁN (`warehouseInfo.accountingExpiringPrepick`) sang
  Tài chính / nhóm Giữ hàng. Dùng lại ~90% `PrepickStockReportService` — chỉ thêm cờ `expiring_only`.
  ⚠️ User chốt **GIỮ NGUYÊN điều kiện ngày ngược nghĩa của ERP** (lô đã quá hạn trong `warning_day`
  ngày qua, KHÔNG phải sắp tới hạn) → cột Trạng thái không bao giờ ra "Trong hạn". Đừng sửa nhầm.
  Không migration (dùng lại quyền 100427 + 100839/840/841). Đã nghiệm thu: bấm thật trên trình duyệt,
  5 nhánh phân quyền qua HTTP, và đối chiếu bộ cột/bộ lọc + ngữ nghĩa cửa sổ ngày trên ERP dev.
  ⚠️ Merge có 2 xung đột đều do nhánh export-request vào trước, đã gộp cả 2 phía:
  `PrepickExtendRequestService` (thêm cả `PrepickApprovalRouteService` lẫn `PrepickConfigService`)
  và `subsystem-menu/finance.js` (giữ cả link màn mới lẫn 2 link Yêu cầu/Phiếu xuất giữ).
  ⚠️ `vendor` của worktree `.worktrees/gop-db` là SYMLINK sang checkout chính -> chạy PHP ở đó là
  nạp code nhánh khác, số liệu sai. Test code sau merge phải làm ở worktree có vendor riêng.

- finance-prepick-export-request → @junfoke → .plans/gop-db/finance-prepick-export-request/plan.md
  Chuyển Hoàn thành: 2026-10-02 (dọn mục Đang làm) — code đã vào nhánh chung; mục [ ] lẻ còn lại xem plan.md.
  Trạng thái: **XONG BE + FE, ĐÃ VERIFY PLAYWRIGHT LUỒNG ĐẦY ĐỦ** (lập YCXG → duyệt 3 cấp → lập
  PXG → duyệt → sinh lô giữ hàng đúng). Nhánh `feat/finance-prepick-export-request` (cả 2 repo,
  tách từ `gop_db`) — **chưa commit**.
  Port CẶP màn "Yêu cầu xuất giữ" + "Phiếu xuất giữ" sang Tài chính / nhóm Giữ hàng, đủ 6 loại.
  ⚠️ Hai màn phải đi CÙNG ĐỢT: PXG duyệt là nơi DUY NHẤT sinh lô `prepick_details` mà 4 màn giữ
  hàng đã port đang tiêu thụ.
  ⚠️ Có đụng 2 thứ dùng chung: `AccountingStockService` (thêm `in_promotion`) và tách
  `PrepickApprovalRouteService` — đã test lại Gia hạn + Điều chuyển, lệch 0/300 phiếu.
  ⛔ Chưa nghiệm thu được loại 1-4: local 0 phiếu (4 bản dump ERP đều vậy, nghi nhánh code chết).
  **Vòng QA 04-05/09/2026 (#11302 · #11304 · #11308 · #11311 · #11312 · #11313)**: đã sửa 11 điểm —
  link YCXG mở tab mới; lịch chặn ngày quá khứ/quá trần; mẫu in đổi width px sang %; khối Lịch sử
  có Thu gọn/Xem lịch sử (cả 2 màn); gộp 2 tầng header "Số lượng"; bổ sung Mã KH/SĐT/Địa chỉ/ĐC
  giao hàng/Phòng ban ở màn Thêm; cột "Có thể giữ" mất số (buildQueryString sinh `product_ids=`
  không có `[]`); chặn SL đề nghị vượt tồn ngay lúc gửi duyệt; xoá lỗi cũ khi đổi hợp đồng; chặn
  tệp > 13 MB ngay ở FE. **Chưa chạy thử trên trình duyệt** (code chưa deploy lên dev).
  **Vòng QA 05/09 đợt 2 (#11314 · #11315)** — ô ĐVT: (a) select dùng `v-model` trên BẢN SAO dòng của
  `visibleRows` nên ĐVT chọn xong không vào `form.products`, payload vẫn gửi đơn vị cũ; (b) BE trả
  "Có thể giữ" theo ĐƠN VỊ GỐC, thiếu phép chia hệ số của ERP `updateInStock()`; (c) FE tự điền
  ĐVT đầu danh sách nên "không chọn" vẫn lưu được. Đã sửa cả 3, thêm nhãn ĐVT kèm hệ số, nạp lại
  danh sách ĐVT ở màn Sửa, và trừ tồn khuyến mại cho khớp bước Duyệt giữ hàng.
  **Vòng QA 07/09 (#11321 · #11322)** — #11321 (2 thùng duyệt ra 2 lọ) đã hết nhờ bản 05/09, kiểm
  trực tiếp trên dev. #11322 (bấm Sửa mất ĐVT) là lỗi MỚI do bản 05/09 lộ ra: select2 tự bắn
  `change` rỗng lúc options chưa nạp xong -> handler xoá sạch ĐVT/đơn giá của phiếu dù màn vẫn
  hiện "Lọ". Đã chặn ở `onUnitChange` (bỏ qua khi chưa có options + bỏ qua cú change lặp).
  **Vòng QA 09/09 (#11365 · #11368 · #11370)** — #11368: cấp duyệt của dòng từ chối nay đọc từ
  bảng lịch sử (trạng thái ngay trước hành động) thay vì gán vào dòng cuối có dấu duyệt.
  #11365: URL id sai -> toast tiếng Việt + đưa về danh sách (câu "Item Not Found!" nằm ở
  `Handler` dùng chung, chưa đụng). #11370: ẩn ô khoá rỗng (Hợp đồng/Địa chỉ), bỏ toast trùng với
  dòng trống của bảng; nút "Không duyệt" của ERP là bản sao nút Lưu (cùng `submit(3)`) nên KHÔNG
  port — chờ user trả lời QA.
  Bước tiếp: chạy migration `2026_09_03_000001_...` trên dev · gỡ 3 quyền tạm của emp 781 ·
  commit (chi tiết ở cuối Phase 13 của plan.md).
  Chi tiết + gotcha: plan.md | Tóm tắt: .plans/gop-db/finance-prepick-export-request/design.md
  Spec: docs/superpowers/specs/gop-db/2026-09-03-finance-prepick-export-request-design.md

- finance-prepick-stock-list → @junfoke → .plans/gop-db/finance-prepick-stock-list/plan.md
  Chuyển Hoàn thành: 2026-10-02 (dọn mục Đang làm) — code đã vào nhánh chung; mục [ ] lẻ còn lại xem plan.md.
  Trạng thái: **XONG PHASE 0-8** (2026-08-21) — Phase 8 là đợt vá QA redmine 11116. Nhánh `feat/finance-prepick-stock-list`.
  Port màn **Danh sách hàng giữ** sang Tài chính / nhóm Giữ hàng — báo cáo CHỈ ĐỌC, bảng 3 tầng
  Hàng hoá → Nhân viên → Khách hàng, không migration.
  Bước tiếp: user đối chiếu 2 cổng trên dev + test quyền `Xem phiếu hàng giữ theo phòng ban`.
  Chi tiết + gotcha: plan.md

- finance-prepick-cancel (hủy theo công ty của lô + người duyệt) → @dnsnamdang → .plans/gop-db/finance-prepick-cancel-request/plan.md — 08/12/2026 ĐÃ DEPLOY PROD TPE (api `d4d972e84` · ERP `f2b97fd622`), đã gỡ quyền khỏi TPE_Nhân viên kinh doanh; còn bấm thử giao diện
- finance-prepick-cancel → @junfoke → .plans/gop-db/finance-prepick-cancel-request/plan.md
  Chuyển Hoàn thành: 2026-10-02 (dọn mục Đang làm) — code đã vào nhánh chung; mục [ ] lẻ còn lại xem plan.md.
  Trạng thái: **XONG PHASE 0-13** (2026-09-04) — Phase 10 vá QA redmine 11094/11149/11150/11151/11152/11154,
  Phase 11 bỏ tab preset (1 màn = `all` của ERP, nút duyệt theo quyền), Phase 12 rà màn Phiếu hủy
  theo quy tắc chung (bỏ tự kéo số về trần, duyệt xong về danh sách, nút In trắng, 4 icon ⓘ),
  Phase 13 vá QA redmine 11295/11296.
  Nhánh `feat/finance-prepick-cancel`. Port 2 màn `Yêu cầu hủy hàng giữ` + `Phiếu hủy hàng giữ` sang
  Tài chính / nhóm Giữ hàng — **màn đầu tiên của HRM ghi tồn kho thật** (duyệt = trừ FIFO
  `prepick_details` + ghi `prepick_logs`). 2 migration (2 bảng lịch sử).
  **Tài liệu bàn giao ĐỦ CẢ 2 MÀN** — mỗi màn 1 bộ 3 file: màn Yêu cầu hủy hàng giữ (05/09)
  `SRS - Yeu cau huy hang giu.docx` + `HDSD_Yeu cau huy hang giu.docx` + `testcase.xlsx`;
  màn Phiếu hủy hàng giữ (09/09) `SRS - Phieu huy hang giu.docx` (33 trang) +
  `HDSD_Phieu huy hang giu.docx` (26 trang) + `testcase - Phieu huy hang giu.xlsx` (111 TC).
  ⚠️ GOTCHA màn Phiếu hủy khác màn Yêu cầu: chỉ 2 cấp phạm vi (không có cấp phòng ban),
  không có Sửa/Xóa, và có 2 lối vào màn lập phiếu.
  Bước tiếp: user bấm tay trên dev + test bằng tài khoản `Quản lý giữ hàng` không phải Super admin;
  giữ 6 bảng `bak_*_20260815` tới lúc đó. BA đọc duyệt 3 tài liệu màn Phiếu hủy.
  Chi tiết + gotcha: plan.md

- finance-product-import-direct-transfer → @junfoke → .plans/gop-db/finance-product-import-direct-transfer/plan.md
  Chuyển Hoàn thành: 2026-10-02 (dọn mục Đang làm) — code đã vào nhánh chung; mục [ ] lẻ còn lại xem plan.md.
  Trạng thái: **XONG PHASE 0-9 + ĐỦ 3 TÀI LIỆU BÀN GIAO** (2026-09-03) — Phase 8 vá 9 bug QA redmine 11092-11108,
  Phase 9 bỏ tab preset; 28/08 sinh testcase 157 TC + HDSD 29 trang; 03/09 bổ sung SRS 45 trang và
  sửa lại TC/HDSD mục ô Số lượng theo hành vi mới (lọc ký tự ngay khi gõ, không còn báo đỏ).
  Port màn "Phiếu chuyển hàng nhập thẳng" sang Tài chính / nhóm Điều chuyển; 1 migration (bảng lịch sử).
  Tài liệu: `testcase - Phieu chuyen hang nhap thang.xlsx` | `HDSD_Phieu chuyen hang nhap thang.docx` |
  `SRS - Phiếu chuyển hàng nhập thẳng.docx` (13 chức năng FR-01..FR-13, 17 quy tắc nghiệp vụ)
  ⚠️ GOTCHA: bản in phiếu bị tràn khối ký ra ngoài khung giấy; ô rỗng danh sách còn hiện dấu `—`.
  Bước tiếp: user so cạnh nhau 2 cổng trên dev + test bằng tài khoản Kế toán kho không phải Super admin.
  Chi tiết + gotcha: plan.md

- unsaved-changes-catalogs → @junfoke → .plans/gop-db/unsaved-changes-catalogs/plan.md
  Chuyển Hoàn thành: 2026-10-02 (dọn mục Đang làm) — code đã vào nhánh chung; mục [ ] lẻ còn lại xem plan.md.
  Trạng thái: **CODE DONE, CHƯA TEST TRÌNH DUYỆT** (2026-08-12). Popup "Thông tin chưa lưu" khi thoát
  form — đợt 1: 14 màn danh mục CSKH + Tài chính, thêm 2 mixin mới, không sửa mixin cũ.
  Bước tiếp: ~147 form trang + ~180 modal của các phân hệ cũ (đợt 2/3).
  Chi tiết + gotcha: plan.md | Spec: docs/superpowers/specs/gop-db/2026-08-12-filter-customization-design.md

- list-page-action-column → @cuong61n → .plans/gop-db/list-page-action-column/plan.md
  Chuyển Hoàn thành: 2026-10-02 (dọn mục Đang làm) — code đã vào nhánh chung; mục [ ] lẻ còn lại xem plan.md.
  Trạng thái: **CODE DONE — CHỜ USER VERIFY UI** (2026-08-12). Chuẩn hoá cột "Hành động" màn danh sách
  (mẫu `/assign/customers`) + component dùng chung `V2BaseRowActions.vue`.
  Chi tiết + gotcha: plan.md

- fix-employee-fk-remap → @cuong61n → .plans/gop-db/fix-employee-fk-remap/plan.md
  Chuyển Hoàn thành: 2026-10-02 (dọn mục Đang làm) — code đã vào nhánh chung; mục [ ] lẻ còn lại xem plan.md.
  Trạng thái: **CODE DONE, DRY PASS — CHƯA CHẠY THẬT** (2026-08-04). Vá 42 cột / 20.231 dòng FK
  `employees` bị `ReconcileEmployeesSeeder` bỏ sót khi gộp DB (trỏ SAI NGƯỜI, hỏng im lặng).
  ⚠️ TUYỆT ĐỐI không chạy lại `ReconcileEmployeesSeeder` trên DB đã gộp khi `hrm_employees` còn tồn tại
  (164 id vừa là id HRM cũ của người này vừa là id ERP mới của người khác).
  Bước tiếp: user backup DB → chạy `GOP_DB_APPLY=1` cho `FixMissedEmployeeFkSeeder`.
  Chi tiết + gotcha: plan.md | Spec: docs/superpowers/specs/gop-db/2026-08-04-fix-employee-fk-remap-design.md | Tóm tắt: .plans/gop-db/fix-employee-fk-remap/design.md

- customer-cut-mysql2 → .plans/gop-db/customer-cut-mysql2/plan.md
  Chuyển Hoàn thành: 2026-10-02 (dọn mục Đang làm) — code đã vào nhánh chung; mục [ ] lẻ còn lại xem plan.md.
  Trạng thái: **HOÀN TẤT + ĐÃ TEST** (2026-08-01, nhánh `gop_db`). Khách hàng còn ĐÚNG 1 luồng `/assign/customers`.
  Gồm: cắt hết `mysql2` khỏi luồng KH (35 file) · xoá 6 bảng `hrm_customer_*` + migration `2026_08_01_000001_drop_hrm_customer_tables` (đã test round-trip) ·
  gỡ toàn bộ tầng sync 2 chiều · xoá màn `/human/customers` + `/timesheet/setting/customers` · chuyển 10 picker sang luồng mới · thêm `GET assign/customers/search`.
  Test: 52/52 endpoint HTTP + 12 màn browser + luồng ghi (tạo/sửa/thêm liên hệ, có rollback). **7 lỗi thật đã sửa** (xem plan.md Phase 11-12).
  ⚠️ Đọc trước khi làm tiếp trên nhánh này: `.plans/gop-db/design.md`.

- finance-bill-adjust-dept-request (đợt fix 30/09, Phase 43-46) → @khoipv → .plans/gop-db/finance-bill-adjust-dept-request/plan.md
  Hoàn thành: 2026-10-02 — xong đợt fix 30/09. Lỗi "Phải lớn hơn 0" ở ô Số tiền tự ẩn realtime; câu lệch tổng tiền dùng V2BaseError; link mã HĐ trong popup Chọn nhanh + Chọn hợp đồng (ContractSearchModal dùng chung 5 màn); link Số phiếu báo có ở danh sách; Excel chi tiết phiếu sửa bề rộng cột, dòng ký và logo. Không migration.

- borrow-export-request (đợt fix 30/09) → @khoipv → .plans/gop-db/borrow-export-request/plan.md
  Hoàn thành: 2026-10-02 — xong đợt 6 fix 30/09. Ô tìm nhanh chỉ theo mã; validate SL xuất từng hàng tại ô nhập (FE + BE); từ chối xong về danh sách đã mở; id không tồn tại báo "Không tìm thấy dữ liệu"; bỏ "Đang tạo" khỏi ô lọc; nút "Quay lại" về màn trước đó.

- customer-care-service-import — import Excel nhiều sheet cho màn Danh mục gói bảo dưỡng (`/customer-care/services`) → @khoipv → .plans/gop-db/customer-care-service-import/plan.md
  Hoàn thành: 2026-09-22 — user xác nhận đã xong (code + chạy thật trên trình duyệt, import 4 gói test `ZZTEST-GBD-A/B/C/D` id 244/245/247/248). Nhánh `gop_db` cả 2 repo, đã commit + push (`hrm-api` 7450ca1e2 · `hrm-client` 54a584c68, cùng ngày 2026-09-22), không migration, không quyền mới — gate bằng quyền sẵn có `Thêm danh mục gói bảo dưỡng`. Màn này từng bị loại khỏi scope `catalog-import-export` vì có bảng chi tiết; file mẫu 5 sheet (gói · cấp bảo dưỡng · nội dung kiểm tra · hệ số công ty · hàng hoá) nối nhau bằng khoá Mã gói, sinh động ở FE từ chính cấu hình cột của modal. BE: `ServiceImportService.php` mới + 2 route `import/validate` / `import`, ghi bằng cách gọi lại `ServiceService::store()` nên `logCatalogCreate()` vẫn chạy, mỗi gói 1 transaction riêng. FE: `ServiceImportModal.vue` riêng nhưng dùng lại `V2BaseImportToolbar` + `V2BaseImportTable` — **không sửa component dùng chung của 15 màn kia** — thêm `utils/import-multi-sheet-helper.js`; file mẫu dựng bằng ExcelJS (SheetJS bản cộng đồng không ghi được định dạng ô): header nền `D9E1F2` đậm + viền, dòng gợi ý nền `FFF2CC`, đóng băng 2 dòng đầu + cột Mã gói, bộ lọc trên tiêu đề, bám file mẫu tĩnh của màn `finance/type-accounts`. Không đính kèm PDF trong luồng import (user chốt 22/09): gói import xong để trống hồ sơ, bổ sung file ở màn Sửa. 🐞 Chạy thật bắt được `service_levels.benefit_coefficient` NOT NULL không default → ô "Hệ số công nghệ" để trống truyền null làm SQL nổ 1048, đã sửa thành trống quy về 1. ⚠️ Tồn: chưa xoá 4 gói test id 244/245/247/248; cột "Dung lượng" khối đính kèm luôn `—` là nợ có sẵn của `V2BaseAttachmentSection`, không phải do import. Spec: docs/superpowers/specs/gop-db/2026-09-22-customer-care-service-import-design.md

- khai-quy-che-cau-hinh #13 — Quy chế thưởng năm (port ERP "Cấu hình thưởng cuối năm công ty") → @namdangit → .plans/gop-db/khai-quy-che-cau-hinh/plan.md (#13)
  Hoàn thành: 2026-09-24 — code BE+FE XONG, test 7/7 PASS, Playwright verify, **đã commit + push gop_db** cả 2 repo:
  hrm-api `bd3366c07` · hrm-client `4fbe1fc1f` (rebase sạch lên origin/gop_db, HEAD = origin/gop_db). Đây là 1 slice
  ĐỘC LẬP của feature lớn `khai-quy-che-cau-hinh` (feature cha vẫn ở "Đang làm" — các slice khác còn chờ user QA/commit).
  Nhóm MỚI "Quy chế thưởng năm" trong scope **Theo công ty** của màn `khai-quy-che-cau-hinh`. User chốt: khai **theo
  công ty**, **KHÔNG hẹn ngày**, **Approach A** = `SHAPE_DEPT_GRID` (registry const mới) + lưu **replace-all theo
  company_id** vào bảng ERP `company_bonus_end_year_configs` có sẵn (0 dòng) — KHÔNG migration/bảng mới. Lưới 6 cột:
  department_id · bonus_rate · settlement_type (1=DSTC quyết toán · 2=Lợi nhuận phòng · 3=Lợi nhuận công ty) ·
  reserve_fund_percent **XOR** reserve_fund_value (không cùng >0) · max_risk_reserve_fund. GIỮ gate `Cài đặt cấu hình`
  (khác ERP ungated — HRM fail-closed). KHÔNG ghi lịch sử (ERP cũng không). Entity buộc `extends Model` (bảng ERP) →
  service tự gán created_by/updated_by = actorId ở MỌI đường ghi. BE: `RegulationTabRegistry` (SHAPE_DEPT_GRID) ·
  `CompanyBonusEndYearConfig` entity · `RegulationConfigService` (getDeptGridConfig/saveDeptGrid replace-all trong
  transaction + nullIfBlank) · controller `saveDeptGrid` + route POST `regulation-config/{tabKey}/dept-grid` (trong
  group middleware `checkPermission:Cài đặt cấu hình`) · `RegulationDeptGridRequest` (dept required + không trùng,
  settlement_type in:1,2,3, reserve XOR, thông báo tiếng Việt kèm số dòng). FE: `data.js` thêm nhóm `thuongnam`
  (name "Quy chế thưởng năm", type dept-grid) + renderer dept-grid. **Kèm theo**: RENAME nhóm scope-phòng "Quy chế hoa
  hồng / năng suất" → "Quy chế thưởng" (data.js) — user chốt "Giữ, gộp vào commit #13". Test:
  `RegulationDeptGridTest` 7 test / 29 assertions PASS (chạy DB thật erp_hrm_check, companyId=1, actorId=999,
  setUp snapshot + tearDown restore vì test replace-all/empty xoá sạch dòng công ty). Spec:
  docs/superpowers/specs/gop-db/2026-09-24-khai-quy-che-thuong-nam-design.md

- bom-list-list-page-standard — chuẩn hoá màn Danh sách BOM List (`/assign/bom-list`) theo skill `list-page` → @khoipv → .plans/gop-db/bom-list-list-page-standard/plan.md
  Hoàn thành: 2026-09-10 — user xác nhận đã xong (code + kiểm chứng API/compile 2026-09-07). Nhánh `gop_db` cả 2 repo, chưa commit, không migration, không quyền mới. BE: 6/6 mã màu trạng thái nằm ngoài bảng 9 mã chuẩn quy về đúng nhóm; thêm `isCanEdit()`/`isCanDelete()` khớp guard của service; whitelist `SORTABLE_COLUMNS` + chốt `id desc` (trước `orderBy($request->sort_field)` trần); ngày bỏ giây; registry `bom_lists` 23 cột + `exportList()` chuyển sang `DynamicExport` — bỏ blade phải tự map từng khoá cột (đổi tên cột trên lưới là file ra rỗng đúng cột đó). FE: `V2BaseSmartFilterPanel`, tách cột gộp `code_name` và gỡ tối đa 6 icon thao tác khỏi ô mã, cột Hành động cuối bảng (Sửa · Xóa + `⋮` Sao chép · In · Lịch sử), thêm 3 cột Phòng của người tạo · Người/Ngày cập nhật, `fixed-layout` 17 cột đủ `width` = `minWidth`, `columnCustomizationMixin`, lần đầu có popup chọn trường xuất file, 2 request `per_page=10000` hoãn tới khi mở panel lọc, `loadSeq`, `handleSort`/`handleReset` hết bắn 2 request. Kiểm chứng trên 11 BOM thật: index 200 (32 query/10 dòng), 2 khoá sort đúng + key lạ về mặc định, export .xlsx 18 dòng = 11 dữ liệu + 7 dòng khung, `exportFields` ↔ registry 23 = 23. Màn đã có sẵn hành động Lịch sử (`BomListLogModal`) nên không nợ như các màn khác. Spec: docs/superpowers/specs/gop-db/2026-09-07-bom-list-list-page-standard-design.md

- contract-list-page-standard — chuẩn hoá màn Danh sách hợp đồng (`/assign/contracts`) theo skill `list-page` → @khoipv → .plans/gop-db/contract-list-page-standard/plan.md
  Hoàn thành: 2026-09-10 — user xác nhận đã xong (code + kiểm chứng API/compile trên dữ liệu thật 2026-09-07). Nhánh `gop_db` cả 2 repo, chưa commit, không migration, không quyền mới. BE: 10/10 mã màu trạng thái quy về bảng 9 mã chuẩn; 4 cờ `is_can_edit`/`is_can_delete`/`is_can_approve`/`is_can_liquidate` = quyền AND trạng thái, hỏi quyền **1 lần cho cả trang** thay vì 4 truy vấn mỗi dòng; thêm `updater_name` + 3 ngày dạng chữ; tách `buildListQuery()` dùng chung index/export + whitelist sort nhận cả khoá `*_text` của FE và **chốt `id desc`**; registry `contracts` 13 cột + route/`export()` mới. FE: `V2BaseSmartFilterPanel` (nhóm Công ty/Phòng ban/Bộ phận/Người lập gom 1 field `org`); **bộ lọc trạng thái liệt kê đủ 10 trạng thái** — bản cũ chỉ 4 nên không lọc được các bước xuất hàng / quyết toán dù dữ liệu thật có đủ; Mã hợp đồng thành `nuxt-link`; cột Hành động cuối bảng (Sửa · Xóa · Duyệt · Thanh lý, "Không duyệt" không đưa vào); thêm 5 cột; `fixed-layout` 15 cột đủ `width` = `minWidth`; **lần đầu có cấu hình cột hiển thị và nút Xuất Excel**; `loadSeq`. Kiểm chứng trên 42 hợp đồng thật: index 200 (47 query/10 dòng), 4 khoá sort đúng, export .xlsx 49 dòng, `exportFields` ↔ registry 13 = 13; cờ thao tác đúng theo từng trạng thái và **fail-closed** với tài khoản không có 4 quyền; điều kiện hiện nút ở danh sách khớp màn chi tiết. Chưa làm: hành động Lịch sử (module Assign chưa có `LogsCatalogHistory`; hợp đồng có bảng `contract_histories` riêng dùng ở màn chi tiết). Spec: docs/superpowers/specs/gop-db/2026-09-07-contract-list-page-standard-design.md

- meeting-list-page-standard — chuẩn hoá màn Danh sách meeting (`/assign/meeting`) theo skill `list-page` → @khoipv → .plans/gop-db/meeting-list-page-standard/plan.md
  Hoàn thành: 2026-09-10 — user xác nhận đã xong (code + kiểm chứng API/compile trên dữ liệu thật 2026-09-07). Nhánh `gop_db` cả 2 repo, chưa commit, không migration, không quyền mới. 🐞 3 lỗi có sẵn: `MeetingController::index()` dùng biến `$sortMapping` **không tồn tại**; `MeetingCriteria` chạy trước nên `orderByDesc('updated_at')` ở đó luôn thắng, mọi `orderBy` của controller chỉ là khoá phụ (bấm sort cột Tên/Mã không ăn); meeting của nhân viên đã xoá quan hệ gây **500** vì thiếu null-guard `creator`. Ô lọc **Nhân viên** ghi vào `employee_id` mà BE không đọc (ô lọc chết) → tắt, thay bằng ô Người tạo đúng khoá; `initialStateForm` sửa `company_name` → `company_id` (bấm "Làm mới" trước đây không xoá được ô Công ty). BE thêm `STATUS_COLORS` + `MODES` (trước `STATUS` chỉ có tên class CSS `text-brand`, không dùng được cho badge), whitelist sort 9 khoá, registry `meetings` 21 cột + export `.xls` → `.xlsx` cột động, eager load 8 quan hệ + bỏ `TpCustomer::find(null)` → **175 → 70 truy vấn/10 dòng**. FE: panel 11 mục/13 ô; tách ô gộp `meetingInfo` (mã + tên + 3 dòng phụ + 6 icon) thành 6 cột; cột Hành động cuối bảng; **bỏ toàn bộ `v-html` + 4 hàm dựng HTML + listener `document.addEventListener('click')`**; thêm cột Địa điểm; `fixed-layout` 18 cột đủ `width` = `minWidth`; lần đầu có popup chọn trường xuất file; `loadData()` là request đầu tiên (bản cũ chờ `customers/search?limit=20000` xong mới nạp danh sách). Kiểm chứng trên 37 meeting thật: 70 query, 4 trạng thái đúng bảng màu, 4 khoá sort + 3 bộ lọc đều ăn, export .xlsx 44 dòng, `exportFields` ↔ registry 21 = 21. ⚠️ `MeetingResource` còn dùng chung ở `MyJobController`/`SolutionController`/`SolutionModuleController` → 3 màn đó hưởng lây khoá mới + định dạng ngày. Spec: docs/superpowers/specs/gop-db/2026-09-07-meeting-list-page-standard-design.md

- pricing-request-list-page-standard — chuẩn hoá màn Danh sách yêu cầu xây dựng giá (`/assign/pricing-requests`) theo skill `list-page` → @khoipv → .plans/gop-db/pricing-request-list-page-standard/plan.md
  Hoàn thành: 2026-09-10 — user xác nhận đã xong (code + kiểm chứng API/compile 2026-09-07). Nhánh `gop_db` cả 2 repo, chưa commit, không migration, không quyền mới. 🐞 3 chức năng CHẾT có sẵn: nút "Làm mới" gọi `this.loadData()` — hàm không tồn tại nên ném TypeError, ô lọc bị xoá mà danh sách giữ nguyên kết quả cũ; nút "Sửa nháp" ở danh sách **không bao giờ hiện** vì FE so `item.created_by` mà Resource không trả khoá đó (`Number(undefined)` = NaN); màn **Sửa** và màn **chi tiết** khoá toàn bộ form với MỌI phiếu do đọc `$store.state.auth?.user?.id` không tồn tại — nay cả 3 chỗ đọc cờ `is_can_edit` của máy chủ. BE: whitelist sort 10 khoá + chốt `id desc`, tách `buildListQuery()` dùng chung index/export, tìm nhanh thêm Người yêu cầu bằng EXISTS, 6 mã màu về bảng chuẩn, Resource trả khoá phẳng + `is_can_edit`/`is_can_delete`, registry `pricing_requests` 20 cột + route export đặt TRƯỚC `/{id}`. FE: panel 5 ô, Mã YCBG thành `nuxt-link`, cột Hành động cuối bảng (Sửa · Xóa · Tạo báo giá) — **thêm hành động Xóa lần đầu** (endpoint `DELETE` có sẵn, FE chưa từng gọi), thêm 3 cột, `fixed-layout` 16 cột đủ `width` = `minWidth`, lần đầu có cấu hình cột + Xuất Excel; màn chi tiết thêm nút Xóa cho khớp danh sách. Kiểm chứng: bảng `pricing_requests` đang rỗng → dựng dữ liệu thật trong transaction rồi rollback; 5 khoá sort đúng, tìm nhanh theo mã và theo tên người yêu cầu đều ăn, export .xlsx kể cả khi 0 dòng, `exportFields` ↔ registry 20 = 20; cờ quyền 3 chiều fail-closed. ⚠️ **Chờ user quyết (chưa sửa)**: người có quyền "Xây dựng giá bán theo công ty/phòng" KHÔNG thấy phiếu nháp của chính mình — nhánh phạm vi ở `index()` thay điều kiện "của tôi" bằng `whereIn('status', [2..6])` mà nháp là status 1; sửa là đổi phạm vi dữ liệu người dùng nhìn thấy nên không tự quyết. Spec: docs/superpowers/specs/gop-db/2026-09-07-pricing-request-list-page-standard-design.md

- product-project-list-page-standard — chuẩn hoá màn Danh sách hàng hoá làm dự án (`/assign/product-project`) theo skill `list-page` → @khoipv → .plans/gop-db/product-project-list-page-standard/plan.md
  Hoàn thành: 2026-09-10 — user xác nhận đã xong (code + kiểm chứng API/compile trên dữ liệu thật 2026-09-07). Nhánh `gop_db` cả 2 repo, chưa commit, không migration, không quyền mới. 🐞 2 lỗi có sẵn: `sort_field` bị **bỏ qua hoàn toàn** — bấm sort cột nào cũng chỉ đổi chiều theo ngày tạo (nay whitelist 3 khoá + `resolveSortKey()`); `dedupUnionRows()` không chốt khoá cuối nên 2 dòng cùng giá trị có thứ tự không xác định → lật trang thấy bản ghi lặp/mất (nay chốt `row_id desc`). BE thêm `erp_sync_status_color` (3 mã chuẩn) + `product_attributes_text` (hạ HTML TSKT về chữ cho file Excel), registry `product_projects` 19 cột, export `.xls` → `.xlsx` cột động. FE: `V2BaseSmartFilterPanel` 7 ô; `fixed-layout` 17 cột đủ `width` = `minWidth` **đo trên 181 dòng thật** (max + phân vị 95, không ước lượng); ô tham chiếu ghép `MÃ - Tên`; thêm cột Ngày tạo; Trạng thái đồng bộ bỏ `.pp-chip` tự chế sang `V2BaseBadge`; `columnCustomizationMixin`; lần đầu có popup chọn trường xuất file; `loadData()` bắn đầu tiên + `loadSeq`; bỏ 15 chỗ `'—'` và 4 khối CSS chết; màu chữ trong ô đồng bộ màn mẫu `/assign/customers` (rà cùng đợt 4 màn: customers 18 ô · solutions 21 · prospective-projects 10 · product-project 13). Kiểm chứng: index 200 với 181 dòng, 3 khoá sort đúng + key lạ về mặc định, export .xlsx thật, `fields=` còn đúng 3 cột, `exportFields` ↔ registry 19 = 19. ⚠️ **Màn chỉ đọc, không có cột Hành động** (routes chỉ có index + export + picker); TSKT trong file Excel nối dòng bằng " · " vì blade dùng chung `exports/dynamic.blade.php` in bằng `{{ }}` — muốn xuống dòng thật phải sửa file chung của 18 màn, cần hỏi trước. Spec: docs/superpowers/specs/gop-db/2026-09-07-product-project-list-page-standard-design.md

- prospective-project-list-page-standard — chuẩn hoá màn Danh sách dự án tiền khả thi (`/assign/prospective-projects`) theo skill `list-page` → @khoipv → .plans/gop-db/prospective-project-list-page-standard/plan.md
  Hoàn thành: 2026-09-10 — user xác nhận đã xong (code + kiểm chứng API/compile trên dữ liệu thật 2026-09-07). Nhánh `gop_db` cả 2 repo, chưa commit, không migration, không quyền mới. BE: whitelist sort 13 khoá + chốt `id desc` (trước `orderBy($request->sort_field)` trần); subquery `creator_name`/`updater_name` không leftJoin; `STATUS_COLORS` + `PARENT_STATUS_COLORS` theo bảng 9 mã chuẩn; ngày `d-m-Y` → `d/m/Y H:i` và **bỏ khoá trùng `customer_need_solution_date`** đang ghi đè bản đã format; gỡ N+1 + eager load 12 quan hệ → **147 → 56 query/10 dòng**; 3 danh mục cứng chuyển từ FE/blade về hằng trên Entity; registry `prospective_projects` 32 cột + export ép `tree = false` để file phẳng có cả dự án con. FE: tách cột gộp `projectInfo`, thêm 7 cột, cột Hành động cuối bảng (Sửa · Xóa + `⋮` Tạo giải pháp · Tạo yêu cầu làm GP), `V2BaseBadge` thay 5 rule CSS `.pj-status-*`, `columnCustomizationMixin` thay ~80 dòng viết tay, lần đầu có popup chọn trường xuất file, giữ nguyên cây cha–con. Phase 4 theo phản hồi user cùng ngày: cột Khách hàng/Khách hàng cuối 240 → 260px, dòng phụ đổi xám `#6b7280` (`.text-muted` bị 4 file scss toàn cục ép thành ĐỎ), cột Mã 170 → 210px vì mã dài tới 26 ký tự, **gộp NV KD phụ trách + Phòng ban + Bộ phận thành 1 cột** (bảng 29 → 27 cột, file xuất vẫn giữ 3 cột riêng), thử ghim cột Tên rồi bỏ theo yêu cầu user. Kiểm chứng: 27/27 cột đủ `width` = `minWidth`, `exportFields` ↔ registry 32 = 32 và 32/32 khoá có thật trong Resource, sort 3 khoá đúng + chuỗi tiêm SQL về mặc định, export 109 KB, `fields=` còn 3 cột. ⚠️ **Bộ lọc giữ nguyên `V2BaseFilterPanel`** (user chốt 2026-09-07) nên 3 quy tắc của skill chưa áp cho màn này. Spec: docs/superpowers/specs/gop-db/2026-09-07-prospective-project-list-page-standard-design.md

- quotation-list-page-standard — chuẩn hoá màn Danh sách báo giá (`/assign/quotations`) theo skill `list-page` → @khoipv → .plans/gop-db/quotation-list-page-standard/plan.md
  Hoàn thành: 2026-09-10 — user xác nhận đã xong (code + kiểm chứng API/compile trên dữ liệu thật 2026-09-07). Nhánh `gop_db` cả 2 repo, chưa commit, không migration, không quyền mới. BE: 6/7 mã màu trạng thái báo giá + bảng trạng thái báo giá tổng quy về bảng 9 mã chuẩn, thêm `APPROVAL_LEVEL_COLORS`; whitelist `QUOTATION_SORTABLE_COLUMNS` + `applyQuotationSort()` chốt `id desc`; Resource `updated_at` format lại (trước trả THÔ chuỗi ISO) + `updater_name` + 4 khoá phẳng `bom_code`/`bom_name`/`project_code`/`project_name` (blade xuất file không đọc được mảng lồng); registry `quotations` 20 cột + route `exportList()` mới đặt TRƯỚC `/{id}` — ⚠️ khác hẳn `exportExcel()` sẵn có là xuất CHI TIẾT 1 báo giá để sửa rồi nạp lại. FE: `V2BaseSmartFilterPanel`, tách cột gộp `code_name` và gỡ 6 icon thao tác khỏi ô mã, cột Hành động cuối bảng (Sửa · Xóa + `⋮` Sao chép · In · Lịch sử phê duyệt), thêm 3 cột, Cấp duyệt + Đồng bộ ERP đổi sang `V2BaseBadge` (bỏ 3 class `.badge-level-*` nền đậm chữ trắng), `fixed-layout` 20 cột đủ `width` = `minWidth`, **lần đầu có nút Xuất Excel danh sách**, `loadSeq`. 🐞 Sửa lỗi "Làm mới" ném TypeError (`this.loadData()` không tồn tại, tên đúng là `fetchData`) — rà bằng grep phát hiện **màn thứ ba cùng lỗi là `/assign/quotations/pending-approval`**, đã sửa luôn. Kiểm chứng trên 75 báo giá thật: index 200 (57 query/10 dòng), 5 trạng thái đúng bảng màu, `updated_at` = `27/07/2026 16:55`, 3 khoá sort đúng, export .xlsx 82 dòng, `exportFields` ↔ registry 20 = 20. ⚠️ `/assign/quotations/pending-approval` và `/assign/summary-quotations` dùng chung `QuotationResource` nên hưởng lây phần sửa. Spec: docs/superpowers/specs/gop-db/2026-09-07-quotation-list-page-standard-design.md

- request-solution-list-page-standard — chuẩn hoá màn Danh sách yêu cầu làm giải pháp (`/assign/request-solution`) theo skill `list-page` → @khoipv → .plans/gop-db/request-solution-list-page-standard/plan.md
  Hoàn thành: 2026-09-10 — user xác nhận đã xong (code + kiểm chứng API/compile trên dữ liệu thật 2026-09-07). Nhánh `gop_db` cả 2 repo, chưa commit, không migration, không quyền mới. BE: 5 mã màu lệch bảng chuẩn quy về đúng nhóm (đáng chú ý "Yêu cầu bổ sung" `#DC2626` → `#F59E0B` — đỏ là ngôn ngữ của từ chối, không phải "cần bổ sung"); thêm 3 quan hệ + `isCanEdit()`/`isCanDelete()`; whitelist sort + chốt `id desc`; Resource trả `solution_code`/`solution_pm_name`/`solution_pm_phone` — **2 cột trên bảng vốn in cứng dấu gạch**; Người tạo/cập nhật chỉ còn TÊN, ngày bỏ giây; registry `request_solutions` 24 cột + export `.xls` → `.xlsx`. Hiệu năng đo bằng số: bỏ `find()` từng dòng, bỏ `->load()` thừa, cache static quyền + `departmentsManager()` → **115 → 54 truy vấn và 5,4s → 0,28s** trên 10 dòng. FE: panel gom nhóm `org`, tách cột gộp `request` + gỡ 4 icon thao tác khỏi ô mã, cột Hành động cuối bảng (Sửa · Xóa · Làm giải pháp · Hủy yêu cầu), 2 cột Mã GP / PM làm GP render dữ liệu thật, thêm 4 cột người/ngày, `fixed-layout` 22 cột đủ `width` = `minWidth`, `columnCustomizationMixin` + popup chọn trường xuất file, `loadData()` bắn đầu tiên + `loadSeq`, xoá hàm chết `deleteOne()` dùng `confirm()` trình duyệt + toast giả "(demo)". Kiểm chứng trên 18 yêu cầu thật: 4 khoá sort đúng, export .xlsx 25 dòng, `exportFields` ↔ registry 24 = 24, cờ quyền fail-closed với người khác. ⚠️ `/assign/request-solution/pending` dùng chung Resource nên hưởng lây (giao diện màn đó đã chuẩn hoá 2026-09-08). Spec: docs/superpowers/specs/gop-db/2026-09-07-request-solution-list-page-standard-design.md

- solution-module-list-page-standard — chuẩn hoá màn Danh sách hạng mục dự án (`/assign/solution-modules`) theo skill `list-page` → @khoipv → .plans/gop-db/solution-module-list-page-standard/plan.md
  Hoàn thành: 2026-09-10 — user xác nhận đã xong (code + kiểm chứng API/compile trên dữ liệu thật 2026-09-07). Nhánh `gop_db` cả 2 repo, chưa commit, không migration, không quyền mới. BE: 2 mã màu lệch bảng chuẩn ("Chờ duyệt hồ sơ trình duyệt" `#F59E0B` → `#D97706` vì `#F59E0B` là nhóm Cảnh báo, khác nghĩa; "Đã duyệt" `#10B981` → `#16A34A`); whitelist sort + chốt `id desc`; eager load `employee_create.info`/`employee_update.info`; Resource trả `creator_name`/`updater_name`/`updated_at` chỉ lấy `fullname`; registry `solution_modules` 13 cột + route/`export()` mới đặt TRƯỚC `/{solutionModule}`. FE: `V2BaseSmartFilterPanel`, tách cột gộp `solutionModuleInfo` + gỡ 3 icon thao tác khỏi ô mã, cột Hành động cuối bảng (Sửa · Lưu và duyệt) — **bỏ hành động "Quản lý" trùng với link ở cột Mã** và bỏ `@row-click` điều hướng; thêm 4 cột người/ngày; `fixed-layout` 13 cột đủ `width` = `minWidth` (Mã hạng mục lấy bậc L 260px vì mã dài tới 35 ký tự); **lần đầu có cấu hình cột và nút Xuất Excel**; `loadData()` bắn ĐẦU TIÊN — bản cũ `await loadFilterOptions()` tải `assign/solutions/getAll?per_page=10000` xong mới nạp bảng, chỉ để đổ options cho 1 ô lọc trong panel đang thu gọn (nay hoãn tới khi mở panel, `per_page` hạ còn 1.000). Kiểm chứng trên dữ liệu thật (5 hạng mục, tài khoản test thấy 3): index 200 trả đủ trường mới, `status_color` đúng bảng, 2 khoá sort đảo đúng + key lạ về `created_at desc`, export .xlsx 10 dòng, `exportFields` ↔ registry 13 = 13. ⚠️ **Không tài khoản nào đang có 4 quyền "Xem danh sách hạng mục dự án theo tổng công ty / công ty / phòng ban / bộ phận"** (kiểm bằng SQL) — mọi người chỉ thấy hạng mục mình liên quan; không phải lỗi đợt này nhưng nghiệp vụ cần thì phải gán quyền. Spec: docs/superpowers/specs/gop-db/2026-09-07-solution-module-list-page-standard-design.md

- task-list-page-standard — chuẩn hoá màn Danh sách task (`/assign/tasks`) theo skill `list-page` → @khoipv → .plans/gop-db/task-list-page-standard/plan.md
  Hoàn thành: 2026-09-10 — user xác nhận đã xong (code + kiểm chứng API/compile trên dữ liệu thật 2026-09-07). Nhánh `gop_db` cả 2 repo, chưa commit, không migration, không quyền mới. 🐞 `TaskService` sắp xếp bằng `orderBy($request->sort_field, $request->sort_dir)` nhận thẳng chuỗi từ URL → nay whitelist 12 khoá + chốt `id desc`. BE: 5/10 mã màu trạng thái về bảng chuẩn + thang màu ưu tiên RIÊNG; Resource thêm `status_color`, `priority_name`/`priority_color`, `deadline_state_text`/`_color`, ngày bỏ giây, `updated_by_name` bỏ tiền tố mã nhân viên; bỏ N+1 (3 chỗ `Employee::find()->info`, `->load('priorityLevel')` chạy từng dòng phá luôn eager load) + hằng `LIST_RELATIONS` 15 quan hệ dùng chung index/export → **325 → 67 truy vấn/10 dòng**; registry `tasks` 27 cột + export thay `TaskExport` blade 13 cột cứng. FE: panel 15 mục/17 ô; tách ô gộp `taskInfo` (mã + tên + 3 dòng phụ + chip tag + 6 icon) thành 7 cột; cột Hành động cuối bảng (Sửa · Xóa + `⋮` Nhập kết quả · Duyệt · Lịch sử); bỏ 4 hàm tô màu tự chế → `V2BaseBadge` với màu BE trả; thêm 5 cột (Tình trạng hạn · Tag · Ngày tạo · Người/Ngày cập nhật); `fixed-layout` 22 cột đủ `width` = `minWidth` + bỏ đoạn tự gán `sticky: index < 3` (cột kéo đi đâu cũng ghim → offset `left` sai); lần đầu có popup chọn cột xuất file và **lọc nhiều tag mới gửi được hết** (trước `buildQueryString` chỉ gửi tag cuối); `loadSeq` + `suppressFilterWatch`; **xoá ~450 dòng code chết**. ⚠️ Khối lọc nhanh chuyển từ slot `toolbar` sang `left-actions` — `toolbar` thay cả khối tiêu đề nên **màn đang mất tiêu đề bảng**. Kiểm chứng trên 14 task thật: 67 truy vấn (trước 325), 4 trạng thái + 3 mức ưu tiên đúng thang màu, 4 khoá sort + 3 bộ lọc đều ăn, export .xlsx 21 dòng / 28 cột, `exportFields` ↔ registry 27 = 27. ⚠️ `TaskResource` còn dùng ở `MyJobController` và báo cáo → hưởng lây khoá mới + định dạng ngày. Spec: docs/superpowers/specs/gop-db/2026-09-07-task-list-page-standard-design.md

- finance-prepick-transfer-request — port màn **Phiếu yêu cầu điều chuyển hàng giữ** (ERP `warehouse/prepick_transfer2` → HRM `/finance/prepick-transfer-requests`) → @junfoke → .plans/gop-db/finance-prepick-transfer-request/design.md · plan.md
  Hoàn thành: 2026-09-10 — user xác nhận đã xong (code + Playwright bấm thật 2026-08-25, vá QA redmine 11279/11296 ngày 2026-09-04). Nhánh riêng `feat/finance-prepick-transfer-request` (cả 2 repo, tách từ `gop_db`). Dùng chung bảng ERP `prepick_transfer2` + `prepick_transfer2_details` giữ nguyên schema, **chỉ 1 migration thêm bảng lịch sử của HRM** (`2026_08_24_000001_create_prepick_transfer_request_history_table`, đã chạy); không tạo quyền mới. Đủ luồng: danh sách + bộ lọc, form lập/sửa, chi tiết + 3 cấp duyệt, in, xuất Excel, đính kèm, lịch sử. Kiểm chứng Playwright: 10 cột đúng thứ tự, 3 badge đúng mã màu chuẩn, cột Hành động đổi theo trạng thái, 4 bộ lọc đối chiếu SQL khớp từng con số (16 = 16 · 230 = 230 · 2 = 2), sort + phân trang + cấu hình cột + popup Lịch sử đều đúng, mọi lần test đều hoàn nguyên DB và đối chiếu 4 bảng `bak_*_20260824` **0 chênh lệch**. 🐞 Bắt được bug `markFormSaved()` gọi ngay sau khi nạp dữ liệu → cờ `unsavedIgnore` bật vĩnh viễn nên cảnh báo "chưa lưu" không bao giờ hiện; **đã vá luôn cho 2 màn đang chạy** (Gia hạn + Phiếu hủy hàng giữ) và bỏ 43 chỗ `|| '—'` + 7 `placeholder="—"` ở 3 màn Giữ hàng cũ. Thêm util dùng chung `utils/scrollToFirstError.js` (bấm Lưu là nhảy tới đúng dòng lỗi) gom 4 khối cuộn viết tay của nhóm Giữ hàng. QA 11279: một hàng đang giữ cho 2 khách/2 hạn phải thêm được 2 dòng — popup đổi từ loại theo `product_id` sang **loại theo LÔ** (`exclude_lot_ids[]`), 2 màn Hủy/Gia hạn giữ nguyên cách cũ. Tồn: xoá 4 bảng `bak_*_20260824` sau khi user nghiệm thu. Spec: docs/superpowers/specs/gop-db/2026-08-24-finance-prepick-transfer-request-design.md

- bom-list-customer-filter-remote — sửa lỗi ô lọc Khách hàng màn BOM List → chưa ghi người phụ trách → .plans/gop-db/bom-list-customer-filter-remote/plan.md
  Hoàn thành: 2026-09-10 — user xác nhận đã xong (code 2026-08-19). Bỏ `assign/customers/search?limit=20000` ở `pages/assign/bom-list/index.vue` — nạp 43k khách hàng làm **BE PHP fatal "Allowed memory size exhausted"**; đổi ô lọc sang `V2BaseSelectRemote` + `fetchCustomers(q, limit=30)` theo khuôn `/sale/warranty-repair-requests`; giữ nhãn KH khi tự điền theo dự án TKT hoặc quay lại màn (`customerInitialOption` + localStorage). Không migration, không quyền mới.

- fe-build-toi-uu — giảm thời gian `yarn run build` của `hrm-client` mỗi lần deploy lên `hrm-crm.eteksofts.com` → chưa ghi người phụ trách → .plans/gop-db/fe-build-toi-uu/plan.md
  Hoàn thành: 2026-09-10 — user xác nhận đã xong Phase 1 (đo 2026-08-17). Bật `build.cache` + `build.parallel` trong `nuxt.config.js` (trước cả 2 đang bị comment); đo thật trên bản clone `gop_db-client` (Node 14.21.3, 10 core): **baseline 223s → dựng cache 195s → sửa 2 file 134s → sửa 1 file 96s**; kiểm chứng cache không trả bundle cũ bằng chuỗi marker. Còn lại: cập nhật `~/build_hrm_crm.sh` trên server (bỏ qua build khi không có file FE đổi; chỉ `yarn install --frozen-lockfile` khi `package.json`/`yarn.lock` đổi; **bỏ `npm install` vì trộn npm với yarn làm xoá `node_modules/.cache`**) — file này nằm ngoài repo. Phase 2 chờ user quyết: gỡ 11 thư viện 0 import, gộp 4 bộ chart về `apexcharts`, đổi `node-sass@4` → dart-sass.

- quotation-pending-approval-list-page-standard — chuẩn hoá màn Báo giá chờ duyệt (`/assign/quotations/pending-approval`) theo skill `list-page` → @khoipv → .plans/gop-db/quotation-pending-approval-list-page-standard/plan.md
  Hoàn thành: 2026-09-10 — user xác nhận đã xong (code + kiểm chứng API/compile trên dữ liệu thật 2026-09-08). BE 4 file · FE 1 file, không migration, không quyền mới; dùng chung `QuotationResource` + `applyListFilters()` với màn `/assign/quotations` nên phần truy vấn hưởng sẵn. Sửa 3 lỗi có sẵn: whitelist sort thiếu đúng khoá MẶC ĐỊNH của màn (`sort_field = 'submitted_at'` không có trong `QUOTATION_SORTABLE_COLUMNS` → âm thầm rơi về `created_at desc`) cùng `customer_name`/`price_approval_level`/`status` — bổ sung 6 khoá; Resource trả `submitted_at` thô trong khi các mốc khác đã format ở BE; registry `quotations` thiếu hẳn khoá `submitted_at` nên cả 2 màn báo giá không xuất được cột Ngày gửi duyệt. Thêm `pendingApprovalExport()` + route export gắn cùng middleware quyền với route danh sách. FE: `V2BaseSmartFilterPanel` 6 mục (bản cũ 2 ô trong khi BE nhận sẵn 12 khoá lọc), tách cột gộp "Mã BG • BOM" và gỡ nút thao tác khỏi ô mã, cột Hành động cuối bảng (Duyệt + Lịch sử phê duyệt), Cấp duyệt bỏ 2 class badge tự chế sang `V2BaseBadge`, `fixed-layout` 17 cột đủ `width` = `minWidth`, lần đầu có xuất Excel, `columnCustomizationMixin`, `loadSeq`, `$safeLoading*`, `fetchData()` bắn ngay thay vì chờ 2 request không liên quan. Bỏ 2 cột "Người duyệt"/"Ngày duyệt" — ⚠️ bài học đo đạc: đếm thô `status IN (3,4)` ra 38 dòng (38 có `approved_at`) suýt cho kết luận ngược, chạy đúng `getPendingApproval()` với tài khoản có quyền duyệt mới ra 13 dòng (0 `approved_at`, 13/13 `submitted_at`); các màn "chờ duyệt" còn lại phải chạy đúng hàm service của màn chứ không đếm `WHERE status = X`. Spec: docs/superpowers/specs/gop-db/2026-09-08-quotation-pending-approval-list-page-standard-design.md

- handover-pending-list-page-standard — chuẩn hoá màn Phiếu bàn giao chờ duyệt (`/assign/handover/pending`) theo skill `list-page` → @khoipv → .plans/gop-db/handover-pending-list-page-standard/plan.md
  Hoàn thành: 2026-09-10 — user xác nhận đã xong (code + kiểm chứng API/compile 2026-09-08). BE 3 file · FE 1 file, không migration, không quyền mới; màn thứ 3 (cuối) của cụm phiếu bàn giao, trước giờ là nhánh code song song nên không hưởng gì từ 2 đợt chuẩn hoá 2026-09-07. Sửa 3 lỗi có sẵn: bộ lọc "Ngày gửi duyệt từ/đến" lọc nhầm cột `updated_at` thay vì `submitted_at` (mà `updated_at` đổi mỗi lần sửa phiếu nên khoảng ngày người dùng chọn ra sai phiếu); `pending()` chốt cứng `orderBy('created_at','desc')` nên màn không sắp xếp được cột nào dù `applyHandoverSort()` whitelist 13 khoá đã có sẵn cùng service (⚠️ service này đặt tên `applyHandoverSort`, không phải `applySort`); nút Xuất Excel là nút chết — gọi lại chính API danh sách rồi báo "đang phát triển", nay dùng `DynamicExport` + registry `handovers` chung với màn danh sách. FE: `V2BaseSmartFilterPanel` 8 mục (trước không có auto-search), ô Giải pháp bỏ `disabled` cứng thành ô chọn thật cascade theo Dự án, Mã phiếu đổi sang `nuxt-link` và gỡ nút thao tác khỏi ô đó, cột Hành động cuối bảng (Duyệt + Lịch sử), lần đầu có sắp xếp cột / cấu hình cột / giữ bộ lọc / popup chọn trường xuất file, `fixed-layout` 15 cột đủ `width` = `minWidth`, `loadSeq`, `$safeLoading*`. Bỏ hẳn 6 khoá vì trạng thái của màn quyết định (`approver_name`/`approved_at`/`reject_reason` và 3 con số nhận/từ chối/chờ luôn 0/0/tổng). ⚠️ Bảng `handovers` RỖNG trên DB dev → kiểm chứng bằng 3 phiếu giả trong transaction rồi rollback; chưa thử 4 bộ lọc đi qua `items` (câu lọc giữ nguyên bản cũ). Spec: docs/superpowers/specs/gop-db/2026-09-08-handover-pending-list-page-standard-design.md

- request-solution-pending-list-page-standard — chuẩn hoá màn Yêu cầu làm giải pháp chờ duyệt (`/assign/request-solution/pending`) theo skill `list-page` → @khoipv → .plans/gop-db/request-solution-pending-list-page-standard/plan.md
  Hoàn thành: 2026-09-10 — user xác nhận đã xong (code + kiểm chứng API/compile trên dữ liệu thật 2026-09-08). BE 3 file · FE 1 file, không migration, không quyền mới; dùng chung `RequestSolutionResource` với màn `/assign/request-solution` nhưng trước giờ là nhánh code song song. Sửa 6 lỗi có sẵn: `pending()` đẩy thẳng `$request->sort_field` vào `orderBy()` (không whitelist, không chốt `id desc`) dù `applySort()` có sẵn cùng service; thiếu 5 eager load mà `index()` đã bổ sung → 4 cột luôn rỗng + N+1; không có quyền thì `pending()` trả mảng `[]` còn `exportPending()` gọi `->get()` trên đó → fatal 500; FE `canReceive()` hard-code `return true` dù entity đã có `isCanReceive()`; `handleFilterChange()` nhận sai kiểu payload nên nhét 2 khoá rác `key`/`value` vào filters rồi gửi lên API; `handleSort`/`handleReset` bắn 2 request mỗi thao tác. Export chuyển từ `RequestSolutionPendingExport` (.xls cột cứng) sang `DynamicExport` + registry `request_solutions` dùng chung. FE: `V2BaseSmartFilterPanel` 5 mục, tách cột gộp "Mã • Tên yêu cầu" và gỡ 4 icon thao tác khỏi ô đó, cột Hành động cuối bảng chỉ còn Tiếp nhận + Yêu cầu bổ sung thông tin (bỏ Xem, bỏ Từ chối và Hủy yêu cầu — 2 hành động phủ quyết chỉ đặt ở màn chi tiết), `fixed-layout` 19 cột đủ `width` = `minWidth`, lần đầu có cấu hình cột + popup chọn trường xuất file, `loadSeq`, `$safeLoading*`. Bỏ hẳn 3 cột (Người tiếp nhận YC · Mã GP · PM làm GP) và ô lọc `receiver_by` vì rỗng theo ĐỊNH NGHĨA của màn — `receive_id` chỉ ghi từ trạng thái Đã tiếp nhận trở đi. Spec: docs/superpowers/specs/gop-db/2026-09-08-request-solution-pending-list-page-standard-design.md

- issue-list-page-standard — chuẩn hoá màn Quản lý Issue (`/assign/issues`) theo skill `list-page` → @khoipv → .plans/gop-db/issue-list-page-standard/plan.md
  Hoàn thành: 2026-09-10 — user xác nhận đã xong (code + kiểm chứng API/compile 2026-09-08). BE 6 file · FE 1 file, không migration, không quyền mới. Sửa 3 lỗi có sẵn: `IssueService::index()` đẩy thẳng `$request->sort_field` vào `orderBy()` — gõ tay tên cột lạ trên thanh địa chỉ là 500, nay có `SORTABLE_COLUMNS` 5 khoá + chốt `orderByDesc('issues.id')`; bản đồ nhãn "Loại issue"/"Nguồn phát hiện" viết lại ở FE thiếu 3 giá trị nên issue mang giá trị đó in ra mã thô (nay dùng chung `DetailIssueResource::ENUM_MAPS` đổi `private` → `public`); `creator.info` + `employee_update.info` không eager load → N+1 ngay trên câu danh sách. Thêm `issue_type_text`/`detected_from_text`/`due_status_text` + màu/`tags_text` ở Resource, `creator_name` đọc đúng quan hệ mà bộ lọc dùng, ô tìm nhanh thêm người tạo bằng `EXISTS`, `Issue::STATUS_DATA` sửa 4 mã màu về bảng 9 màu chuẩn, registry `issues` 25 cột + export chuyển từ `IssueExport` (.xls cột cứng) sang `DynamicExport`. FE: `V2BaseSmartFilterPanel` 13 mục (thêm ô Loại issue mà BE nhận `issue_type` từ lâu), tách cột gộp "Mã-Tên issue" và gỡ 5 nút thao tác khỏi ô Mã, cột Hành động cuối bảng (Sửa · Xóa + `⋮` Xử lý · Lịch sử), thêm 6 cột gồm cả Ngày tạo (cột bắt buộc trước không có), `fixed-layout` 25 cột đủ `width` = `minWidth`, lần đầu có popup chọn trường xuất file, `columnCustomizationMixin`, `loadSeq` + `suppressFilterWatch` (4 nút lọc nhanh trước bắn 2 request mỗi lần bấm), `$safeLoading*`. ⚠️ Bảng `issues` RỖNG trên DB dev → kiểm chứng bằng issue giả trong transaction rồi rollback. Spec: docs/superpowers/specs/gop-db/2026-09-08-issue-list-page-standard-design.md

- finance-addition-accounting-request — sửa màn Phiếu yêu cầu hạch toán bổ sung theo yêu cầu user (Phase 11) → @khoipv → .plans/gop-db/finance-addition-accounting-request/plan.md
  Hoàn thành: 2026-09-10 — user xác nhận đã xong (code + smoke test API 18/18 pass 2026-09-07). BE 5 file · FE 5 file, không migration, không quyền mới. Yêu cầu user: màn Tạo bỏ 2 ô "Người tạo"/"Phòng ban" — người lập chuyển sang góc phải header card "Thông tin chung" dạng `Người lập - Ngày lập` như ERP; dropdown Loại yêu cầu đủ 7 loại chọn được y hệt ERP (`EDITABLE_TYPES` nay gồm cả loại 7, và ERP cũng không có nhánh form riêng cho loại này). Lòi ra 2 lỗi nặng ngoài yêu cầu ban đầu: 2 FormRequest dùng `$this->get()` mà FE gửi JSON body → `type`/`object_type`/`status` luôn null nên rule rẽ theo loại KHÔNG BAO GIỜ chạy — loại 2/6 (1.894/1.937 phiếu) không lập nổi vì bị đòi `money` + `note` là 2 trường màn hình không có, và từ chối không cần nhập lý do; vá xong thì nhánh lưu nháp lần đầu được chạy, lộ tiếp `exchange_rate` là cột NOT NULL → lưu nháp bỏ trống tỷ giá là 500. ⚠️ Hệ quả đã biết của loại 7 nhập tay (giống hệt ERP): 3 bảng riêng của loại 7 rỗng nên màn Chi tiết/In vẫn rẽ sang layout Phối hợp kinh doanh, phiếu không có phòng hỗ trợ nên người chỉ có quyền xem cấp công ty không thấy nó trong danh sách và 2 nút Từ chối / Lập phiếu kế toán không hiện. Còn nợ: rà nốt 18 FormRequest khác cùng lỗi `$this->get()` (Finance 7 · CustomerCare 7 · Payroll 4). Spec: docs/superpowers/specs/gop-db/2026-08-25-finance-addition-accounting-request-design.md

- handover-receiving-list-page-standard — chuẩn hoá màn Phiếu bàn giao chờ tiếp nhận (`/assign/handover/receiving`) theo skill `list-page` → @khoipv → .plans/gop-db/handover-receiving-list-page-standard/plan.md
  Hoàn thành: 2026-09-10 — user xác nhận đã xong (code + kiểm chứng API/compile 2026-09-07). BE 4 file sửa + 1 file mới (`ReceivingHandoverResource.php`) · FE 1 file, không migration, không quyền mới. Lỗi gốc: đơn vị dòng sai nên phân trang hỏng — màn hiển thị theo PHIẾU nhưng API trả từng CÔNG VIỆC đã phân trang rồi FE gom `handover_id` bằng JS, hệ quả là số dòng mỗi trang không đều, cột "Số công việc" chỉ đếm phần việc rơi vào trang đó, 1 phiếu hiện lại ở trang sau với con số khác, `meta.total` và ô "Tổng" sai theo 2 kiểu, và con số đếm không phân biệt người nhận; nay `HandoverService::receivingHandovers()` trả thẳng `Handover` + 4 `withCount` dùng lại đúng closure lọc → `my_total_items`/`my_accepted_items`/`my_rejected_items`/`my_pending_items` (`Handover::items()` không có điều kiện `receiver_id`, quên là đếm cả việc của người khác). 2 lỗi khác: nút Xuất Excel là nút chết (nay có route + `receivingExport()` + registry `handover_receiving` 15 cột) và ô lọc Giải pháp bị `disabled` cứng. Thêm whitelist sắp xếp 7 khoá + chốt `id desc`, ô tìm nhanh thêm mã phiếu. FE: bỏ đoạn gom `handover_id` bằng JS, `V2BaseSmartFilterPanel` 6 mục, Mã phiếu đổi sang `nuxt-link` và gỡ nút thao tác khỏi ô đó, cột Hành động cuối bảng (Tiếp nhận + Lịch sử), thêm 4 cột, nhãn ô đếm ghi rõ "Công việc của tôi", `fixed-layout` 14 cột đủ `width` = `minWidth`, lần đầu có cấu hình cột / giữ bộ lọc / sắp xếp cột, ô "Tổng" lấy `pagination.total`. ⚠️ Dùng Resource riêng chứ không đụng `HandoverResource` của 2 màn kia vì ngữ nghĩa đếm khác; 2 bảng `handovers` + `handover_items` RỖNG trên DB dev → kiểm chứng bằng dữ liệu giả trong transaction rồi rollback. Spec: docs/superpowers/specs/gop-db/2026-09-07-handover-receiving-list-page-standard-design.md

- handover-list-page-standard — chuẩn hoá màn Danh sách phiếu bàn giao (`/assign/handover`) theo skill `list-page` → @khoipv → .plans/gop-db/handover-list-page-standard/plan.md
  Hoàn thành: 2026-09-10 — user xác nhận đã xong (code + kiểm chứng API/compile 2026-09-07). BE 6 file · FE 1 file sửa + 1 file mới (`HandoverHistoryModal.vue`), không migration, không quyền mới. Sửa 3 lỗi có sẵn: `handleFilterChange(filters)` nhận sai kiểu payload nên mỗi lần đổi ô lọc lại nhét 2 khoá rác `key`/`value` vào filters và gửi lên API trong khi ô lọc thật không được gán giá trị; `HandoverService::index()` sắp xếp bằng chuỗi nhận thẳng từ URL, không whitelist, không chốt `id desc` (nay 13 khoá); ô lọc Bộ phận ghi vào `part_id` mà bảng `handovers` không có cột đó → ô lọc chết, đã tắt. BE thêm: màu Từ chối `#B91C1C` → `#DC2626` (giữ "Đã duyệt" `#2563EB` vì duyệt xong phiếu mới BẮT ĐẦU giao/nhận việc), chuyển nguyên điều kiện Sửa/Xóa từ FE về BE thành `isCanEdit()`/`isCanDelete()`, Resource thêm `updated_by_name` + 2 cờ quyền + 4 mốc thời gian bỏ giây, bổ sung eager load, và route + `export()` + registry `handovers` 19 cột — màn này trước giờ không có xuất Excel. FE: `V2BaseSmartFilterPanel` 5 mục, tách ô gộp "Mã phiếu • Nhân viên BG" thành 4 cột, cột Hành động cuối bảng (Sửa · Xóa + Lịch sử trong `⋮`, bỏ Xem) với popup `HandoverHistoryModal` bọc `SystemInfoSection` dùng chung với màn chi tiết, thêm 5 cột, `fixed-layout` 18 cột đủ `width` = `minWidth`, lần đầu có cấu hình cột hiển thị / xuất Excel / giữ bộ lọc, nút toolbar chuyển sang slot `actions` (slot `toolbar` thay cả khối tiêu đề nên màn đang mất tiêu đề). ⚠️ Sửa `HandoverResource` dùng chung nên 2 màn `/assign/handover/pending` + `/receiving` hưởng lây khoá mới và ngày bỏ giây; bảng `handovers` RỖNG trên DB dev → kiểm chứng bằng 5 phiếu giả trong transaction rồi rollback. Spec: docs/superpowers/specs/gop-db/2026-09-07-handover-list-page-standard-design.md

- assign-list-page-standard (loạt 15 màn) — chuẩn hoá danh sách `assign/*` theo skill `list-page` → @khoipv → .plans/gop-db/<màn>-list-page-standard/plan.md (solution, industry-group, application, customer-scope, meeting-type, survey-question, attachment-type, internal-business-scope, solution-group, customer-scope-group, project-item, project-role, form-template, reason-project-failure, discount-type)
  Hoàn thành: 2026-09-05 — user xác nhận đã xong. FE theo skill đầy đủ + BE mức tối thiểu (whitelist sort, tên người tạo/cập nhật bằng subquery, popup chọn trường xuất file qua `ExportColumnRegistry` + `DynamicExport`); hành động dòng = Sửa + Xóa là 2 nút chính, còn lại vào `⋮`; cố ý KHÔNG làm "Lịch sử thay đổi" và cấu hình cột mặc định hiện HẾT cột (2 ngoại lệ user chốt so với skill); bề rộng cột theo mục 15b, bảng bật `fixed-layout`. Không migration, không quyền mới. Sửa luôn loạt lỗi CÓ SẴN gặp dọc đường: `scopes` vs `hrm_scopes` ở màn nhóm ngành (500 ở Create/Edit/lọc, cả local lẫn dev) và `InternalBusinessScope::isCanLockUpdate()` cùng họ; thiếu cờ `is_can_delete`/`is_can_edit`/`is_can_lock_update` ở vài Resource; `ignoredFields` khai cả trong `data` lẫn `computed` (Vue 2 che computed); cột chết "Dùng ở dự án" ở màn vai trò dự án; 2 lỗi N+1 ở `FormTemplatesResource` (`whenLoaded()` trả object nên LUÔN truthy → nạp lười cả cây section từng dòng; `questions_count` đếm bằng cách nạp hết câu hỏi) — 4 query/dòng về 0; `ReasonProjectFailureResource` 43 query về 7; `DiscountTypeResource` cùng lỗi đó, ảnh hưởng cả `getAll` của dropdown báo giá; màn Loại giảm giá chưa từng có Xuất Excel nên thêm mới route + controller export; `$refs...?.loadData?.()` và id modal sai tên ở 2 màn (popup không mở, im lặng). Kiểm chứng mỗi màn: compile SFC + AST đối chiếu định danh template, cột bảng ↔ trường xuất FE ↔ registry BE, mọi cột đủ `width` + `minWidth`, smoke test API (index/sort/keyword/export).

- project-phase-list-page-standard — chuẩn hoá màn Danh sách giai đoạn dự án theo skill `list-page` → @khoipv → .plans/gop-db/project-phase-list-page-standard/plan.md
  Hoàn thành: 2026-09-05 — user xác nhận đã xong; làm theo khuôn 2 màn user chỉ định (nhóm ngành + ứng dụng), BE 6 file sửa · FE 1 file viết lại, không migration. BE: whitelist sort 4 cột; subquery người tạo/cập nhật; tìm nhanh thêm người tạo (EXISTS); thêm lọc Mã/Tên/Mức độ ưu tiên; `status_text` + ngày `d/m/Y H:i`; `is_can_delete` tính từ subquery đếm (bỏ 1 query/dòng); export chuyển sang `DynamicExport` (`.xls` → `.xlsx`, cột động) và nới quyền route export cho người chỉ có quyền xem. FE: `V2BaseSmartFilterPanel` 8 ô; tách cột Mã (link mở modal Xem) / Tên; cột Hành động cuối bảng với `V2BaseRowActions` (bỏ "Xem", Khoá/Mở khoá rời khỏi ô Trạng thái); `V2BaseBadge`; 4 cột Người tạo/Ngày tạo/Người cập nhật/Ngày cập nhật; cấu hình cột + nhớ bộ lọc + popup chọn trường xuất file; `fixed-layout` đủ 12 cột; gỡ code chọn nhiều dòng. Cố ý bỏ hành động Lịch sử (module Assign chưa có `LogsCatalogHistory`, giống 2 màn mẫu). Kiểm chứng: compile + AST, smoke test API, đọc lại file xuất, đối chiếu cột bảng ↔ file ↔ registry 10 = 10.

- borrow-export-request — Yêu cầu xuất hàng mượn, port ERP `borrow_export_requests` → HRM → @khoipv → .plans/gop-db/borrow-export-request/design.md · plan.md
  Hoàn thành: 2026-09-05 — user xác nhận đã xong (code + test Playwright toàn luồng 2026-09-04). BE 12 file mới + 4 file sửa · FE 7 file mới + 2 file sửa (menu) · 0 bảng mới · KHÔNG migration · 3 QUYỀN MỚI guard `api` id 1565-1567 (trùng tên quyền ERP guard `web` 100890-100892). User chốt: port đầy đủ như ERP; nút "Tạo phiếu xuất hàng mượn" báo "chưa triển khai" (màn `borrow_exports` chưa port); chỉ 2 mục menu — bỏ mục `Chờ duyệt → Hàng mượn` của ERP, người duyệt lọc bằng ô Trạng thái (preset `for-approve` giữ chạy cho link cũ). Tách `BorrowStockService` dùng chung để tính "Đang mượn" cho 3 luồng tranh cùng lượng hàng (port `ProductExportRequestDetail::getReturningQty()` mà HRM chưa từng có). ⚠️ Sửa CÓ CHỦ Ý 3 chỗ so với ERP: màu trạng thái (nháp xám / chờ duyệt vàng thay vì đỏ hết); bỏ dòng ép cứng `company_id` cuối `searchByFilter()` (nó triệt tiêu quyền "tổng công ty"); `canView()` cộng 3 nhánh quyền cấp (ERP cho trưởng phòng thấy phiếu ở danh sách nhưng bấm vào ra `not_found`). ⚠️ Khối File đính kèm dùng LẠI `AttachmentSection.vue` của màn Đề nghị thanh toán — component chung được thêm 3 prop (`apiBase`/`allowedExtensions`/`maxSizeMb`) với mặc định đúng giá trị cũ nên màn Đề nghị thanh toán không đổi hành vi. Kiểm chứng trên dữ liệu thật: 11 endpoint (10× 200, 1× 422 đúng nghiệp vụ); phạm vi danh sách ↔ `canView()` khớp 100% trên 60 nhân viên; vòng đời ghi 7/7 chạy trong transaction rồi rollback sạch; bản in lấy letterhead theo `company_id` trên phiếu; `export-request-data` không lộ giá vốn. Playwright bấm thật tìm và sửa 4 lỗi: sort "Ngày duyệt" chết do FE gửi `approved_time` còn BE khai `approvedTime`; tiêu đề tab hiện nguyên thẻ HTML của badge; tên người lập trống ở màn Tạo (sai khoá store, đúng là `current_employee_info.fullname`); toast lỗi upload ra tiếng Anh (câu tiếng Việt nằm trong `errors`, không phải `message`). Vòng đời ghi chạy thật rồi dọn sạch, DB về đúng 292 phiếu / 686 dòng / 990 chi tiết. Chưa kiểm chứng được: đổi ĐVT khi hàng có nhiều đơn vị (dữ liệu thật chỉ 1 ĐVT/hàng) và bản in trên máy in thật. Còn nợ 2 việc chờ user quyết: `ProductExportRequest::dataForBorrowReturn()` của màn Yêu cầu nhập hàng thiếu phép trừ `returning_qty` so với ERP (đề xuất trả nhiều hơn số thực còn mượn); gộp 3 bản chép `manageableDepartmentIds()` ở nhóm Prepick về trait dùng chung (đã đưa lên trait, chưa gỡ bản cũ). Spec: docs/superpowers/specs/gop-db/2026-09-04-borrow-export-request-design.md

- finance-bill-payment-authorization — bộ tài liệu bàn giao (SRS + testcase + HDSD) màn Phiếu ủy nhiệm chi → @khoipv → .plans/gop-db/finance-bill-payment-authorization/plan.md (mục "Phase T")
  Hoàn thành: 2026-09-05 — sinh 3 tài liệu cùng thư mục feature, kèm 3 generator `gen_srs.py`/`gen_testcase.py`/`gen_hdsd.py` commit cùng chỗ để tái sinh: `SRS - Phiếu ủy nhiệm chi.docx` (form chuẩn 2026-08-28, 4 chương, 11 chức năng FR-01…FR-11, 38 bảng, 23 ảnh, 43 trang), `testcase.xlsx` (149 TC, P0 63%, 20 TC phân quyền + 10 section La Mã, bộ kiểm tra thuật ngữ sạch), `HDSD_Phiếu ủy nhiệm chi.docx` (13 Heading 1, 13 bảng, 23 ảnh, 38 trang, có mục hướng dẫn riêng cho từng quyền). 25 ảnh thật ở `unc_shots/` chỉ để local, KHÔNG commit; chụp bằng tài khoản DNS Admin trên cổng dev, chỉ mở form/hộp thoại rồi Hủy nên không ghi dữ liệu.

- finance-prepick-extend-request — port màn **Yêu cầu gia hạn hàng giữ** (ERP → HRM `/finance/prepick-extend-requests`) → @junfoke → .plans/gop-db/finance-prepick-extend-request/design.md · plan.md
  Hoàn thành: 2026-09-04 — user test tay 2026-08-24 ("tạm ổn"), Phase 10 vá QA redmine 11276/11277/11278/11296 xong 2026-09-04. Nhánh riêng `feat/finance-prepick-extend-request` (cả 2 repo, tách từ `gop_db`); dùng chung bảng ERP, **chỉ 1 migration thêm bảng lịch sử của HRM** (`2026_08_22_000001_create_prepick_extend_request_history_table`, đã chạy), **không tạo quyền mới** (đọc qua `ChecksEmployeePermission`). Đủ luồng: danh sách, form thêm/sửa, chi tiết + duyệt 3 cấp TP → BGĐ → KT, lịch sử, in (khổ ngang theo user chốt), xuất Excel, đính kèm theo mẫu `BillPaymentAttachmentService` (S3 `prepick_extend_request`, ≤ 13 MB). Playwright chạy thật luồng Lưu nháp → Gửi duyệt → TP duyệt → (BGĐ) → KT duyệt, đối chiếu `prepick_details` + `prepick_logs` trước/sau bằng SQL; 6 lệnh grep tự kiểm của skill sạch. QA: **11276** cột "Cần gia hạn" mặc định = số ĐANG GIỮ (ERP làm việc này trong class JS nên nhìn DB thấy 0 mà màn ERP vẫn hiện số); **11277** lịch chọn "Hạn giữ mới" mất cột Chủ nhật — gốc ở component dùng chung `V2BaseDatePicker` ghim `left` không kẹp mép phải màn hình, đã kẹp trong `[8px, innerWidth - popupWidth - 8px]` (⚠️ sửa file dùng chung); **11278** thêm nút Sửa/Xóa cho phiếu nháp ở màn Chi tiết. 📏 Phần "giá trị vượt ngưỡng" của 11278 **KHÔNG PHẢI LỖI — tester báo nhầm**: đối chiếu code ERP thì ERP cũng không chặn tạo phiếu vượt ngưỡng (ngưỡng tiền chỉ dùng để RẼ NHÁNH DUYỆT) và cũng không cho TP/BGĐ/KT sửa số lượng lúc duyệt; chạy thật `needBoardApproveByLines()` trên `gop_db` cho đúng kết quả — lô của tài khoản test toàn hàng giá 1đ nên tester không dựng được dữ liệu đủ tiền. Tồn: soát nốt checklist A→H của skill và xoá 4 bảng `bak_*_20260822`. Spec: docs/superpowers/specs/gop-db/2026-08-22-finance-prepick-extend-request-design.md

- finance-addition-accounting-request (port gốc) — port màn ERP **Phiếu yêu cầu hạch toán bổ sung** sang phân hệ Tài chính, route `/finance/addition-accounting-requests` → @khoipv → .plans/gop-db/finance-addition-accounting-request/plan.md
  Hoàn thành: 2026-08-26 — user xác nhận xong. 6 loại tạo mới + loại 7 chỉ xem/in, dừng ở *Chờ duyệt*. BE 17 file mới · FE 10 file mới · 24 route · **4 quyền id 1177–1180** · **0 migration** (dùng chung 5 bảng ERP). Vá **10 lỗi/lỗ hổng của ERP** — nặng nhất: route xoá là **GET** không gate, `store()` gán thẳng `status` — cùng 7 lỗi FE chỉ Playwright bắt được. (Đợt sửa theo yêu cầu user sau đó là mục Phase 11 hoàn thành 2026-09-10 ở trên.) Spec: docs/superpowers/specs/gop-db/2026-08-25-finance-addition-accounting-request-design.md

- catalog-docs (loạt 10 màn danh mục) — bộ tài liệu SRS + HDSD + Testcase cho 6 màn Địa lý · 3 màn Tài chính · 1 màn Công việc-lỗi thiết bị → @junfoke → .plans/gop-db/geo-catalogs-docs/plan.md · finance-catalogs-docs/plan.md · device-error-catalog-docs/plan.md
  Hoàn thành: 2026-08-20 — user chốt phạm vi 2026-08-17, giao **30 file = 10 SRS + 10 HDSD + 10 testcase, tổng 587 TC** (Địa lý 327 · Tài chính 147 · Lỗi thiết bị 113), kèm generator `gen_srs.py`/`gen_testcase.py`/`gen_hdsd.py` + file cấu hình commit cùng thư mục để tái sinh. ⚠️ **Phát hiện phải nêu trong tài liệu: 6 màn địa lý (`/human/nations` · `areas` · `provinces` · `districts` · `wards` · `hamlets`) KHÔNG gắn quyền ở bất kỳ endpoint nào** — kể cả Thêm/Sửa/Xóa/Khóa, ai đăng nhập cũng sửa được danh mục dùng chung toàn hệ thống; ngược lại 3 màn Tài chính (`works` · `cost-debts` · `source-capitals`) mỗi màn đúng 1 quyền cho cả xem lẫn sửa. Nghiệp vụ đáng nhớ của màn lỗi thiết bị: **trùng tên xét theo TỪNG LOẠI** (6 loại) nên đổi ô Loại khi sửa sẽ kiểm tra lại trùng tên trong loại mới; nút Xóa cần CẢ HAI điều kiện đang Hoạt động VÀ chưa phát sinh chứng từ; 4 ô để trống thì hệ thống tự điền, trong đó 2 ô lấy theo cấu hình công ty nên **hai người ở hai công ty khác nhau ra kết quả tính khác nhau** — đúng thiết kế. ⚠️ Lúc chụp ảnh, bảng `catalog_histories` chưa migrate trên local nên cửa sổ Lịch sử phải chụp ở cổng dev.

- dong-bo-quy-tac-chung — đồng bộ bộ quy tắc chung (đã chốt ở màn Khách hàng) sang **20 màn danh mục** → @dnsnamdang → .plans/gop-db/dong-bo-quy-tac-chung/plan.md
  Hoàn thành: 2026-08-17 — bắt đầu 2026-08-15, user soi lại nhiều đợt và chốt bổ sung 3 lần giữa chừng. Áp 2 quy tắc nghiệp vụ (lọc "Loại hoạt động" của Lịch sử = 3 nhóm cố định; **bản ghi đã khoá không cho sửa/xoá — chặn ở BE bằng 423 qua middleware dùng chung**, FE ẩn nút + chặn vào thẳng URL `/edit`) và 15 quy tắc giao diện của skill `list-page`/`button-convention` cho: 6 màn CSKH (`device-errors`, `services`, `levels`, `note-maintenances`, `costs`, `service-price-config`, `serials`) · 6 màn địa lý · 3 màn tài chính + `banks`/`account-banks`/`product-transfer-requests`. Kèm 4 hạ tầng dùng chung mới: **lịch sử thay đổi cho 18 màn danh mục** (bảng `catalog_histories` + trait `LogsCatalogHistory` + `CatalogHistoryModal`), popup chuẩn hoá, **popup "Chọn trường xuất file" cho 10 màn có nút Xuất**, và bộ lọc "Người thực hiện" trong lịch sử. 🐞 Lỗi gốc đáng nhớ tìm ra khi user báo "cột Người cập nhật vẫn trống": `Nation` kế thừa `Model` THUẦN nên không có hook audit → `nations.updated_by` luôn NULL; còn `Area`/`Province`/`Ward` giữ 2 hook đồng bộ ERP thời chưa gộp DB — sau khi gộp, `TpArea` trỏ về CHÍNH bảng `areas` nên hook ghi đè và đóng dấu `updated_by` bằng **id bảng `employee_infos`** trong khi cột lưu `employees.id` → join ra rỗng. Đã gỡ hẳn 3 hook + set tay `created_by`/`updated_by` trong `NationService`, đo lại bằng tinker. Có migration (bảng `catalog_histories` + 2 migration bổ sung người tạo cho danh mục tài chính). Đợt cuối rà lại 20/20 màn theo toàn bộ skill + xử lý phản hồi Redmine #11073 (ghi chú #12–#27).

- finance-bill-adjust-dept-request — Phiếu yêu cầu điều chỉnh công nợ → @khoipv → .plans/gop-db/finance-bill-adjust-dept-request/plan.md
  Hoàn thành: 2026-09-03 — user nghiệm thu đã xong (18 phase gốc xác nhận 2026-08-24; mở lại 2026-09-03 fix 4 việc, 2 FE + 2 BE, không migration). Phase 20: đổi khách hàng/NCC ở một dòng phải XOÁ hợp đồng cũ — ERP xoá ở 4 chỗ (`BillAdjustDeptRequestDetail`/`DetailItem` × `chooseCustomer`/`chooseSupplier`), HRM thiếu hẳn nên phiếu lưu xuống DB là cặp "KH A + hợp đồng của KH B", `contractable_id` trỏ sai, bước tạo phiếu kế toán ghi sổ nhầm công nợ (lỗi dữ liệu, không phải hiển thị). Phase 21: lệch tổng tiền báo inline ở cột Số tiền bên "Điều chỉnh đến" (dòng cuối của nhóm) kèm số thiếu/thừa, trước chỉ 1 toast chung nên bảng nhiều nhóm không biết nhóm nào. Phase 22 + 22b + 22c: lỗi 422 của BE đổ về đúng từng ô (`details.1.items.0.customer_new_id` → ô Khách hàng dòng "đến" nhóm 1, viền đỏ); dịch câu lỗi `gt`/`integer`/`array`/`string`/`boolean` ngay trong Request (user chốt KHÔNG sửa `lang/vi/validation.php` dùng chung); toast rút về "Vui lòng kiểm tra dữ liệu nhập", chỉ lỗi không có chỗ inline (vd `status`) mới đọc nguyên văn. Phase 22d: Từ chối xong về màn danh sách — `changeStatus()` (dùng chung Gửi duyệt + Từ chối) thêm cờ `backToList`, Gửi duyệt vẫn `$router.go(0)`; popup lý do chỉ đóng khi thành công (trước lỗi cũng đóng, mất lý do vừa gõ). Kiểm chứng Playwright bấm Gửi duyệt thật: 422 hiện đúng ô, 2 ô Số tiền báo "Phải lớn hơn 0", 4 ca toast ra câu chung, nhóm khớp tiền không báo gì. Chưa kiểm chứng: phiếu NCC ngoại tệ (16 cột) · màn sửa phiếu có dữ liệu thật. Còn nợ: Excel phiếu lệch ERP · nút "Chọn nhanh hợp đồng" · SRS/testcase/HDSD · dọn 6 phiếu `TEST.DNDCCN.*` · `lang/vi/validation.php` còn ~52 khoá tiếng Anh. ⚠️ Bài học: lượt đầu user báo "vẫn chưa được" là do HMR Nuxt 2 giữ component cũ, code đã đúng — sửa FE mà trình duyệt không đổi thì Ctrl+Shift+R trước khi nghi code. Spec: docs/superpowers/specs/gop-db/2026-08-17-finance-bill-adjust-dept-request-design.md

- finance-bill-income-report — bộ tài liệu bàn giao (SRS + HDSD + testcase) → @khoipv → .plans/gop-db/finance-bill-income-report/plan.md (mục "Phase T")
  Hoàn thành: 2026-09-05 — sinh 3 tài liệu cho màn Phiếu báo có + màn phụ Tổng hợp tiền về ngân hàng, kèm 3 generator commit cùng chỗ: `SRS - Phieu bao co.docx` (form 2026-08-28, 4 phần, 16 chức năng FR-01…FR-16, 14 quy tắc nghiệp vụ, 58 trang), `HDSD_Phieu_bao_co.docx` (8 phần + TỔNG QUAN, click-by-click từng trường + giá trị điền sẵn + mục hướng dẫn theo từng quyền, 44 trang), `testcase.xlsx` (204 TC, P0 54%, 13 section La Mã + 13 TC phân quyền gồm 5 TC gọi thẳng chức năng bỏ qua giao diện). Ảnh chụp thật 27 tấm trong `bir_shots/` — KHÔNG commit. ⚠️ Cổng dev hrm-crm thiếu 3 chunk giao diện nên không mở được màn Tạo/Sửa/Chi tiết; ảnh form + popup + chi tiết + màn tổng hợp phải chụp trên bản chạy local (cùng DB gộp). Cấu hình cột của tài khoản DNS Admin đã đưa về mặc định để ảnh đúng chuẩn.

- finance-bill-income-report — sửa lỗi màn Phiếu báo có (Phase F) → @khoipv → .plans/gop-db/finance-bill-income-report/plan.md (mục "Phase F")
  Hoàn thành: 2026-09-03 — user xác nhận đã xong. 9 việc báo trong 1 phiên: tách cột Số tài khoản / Tên tài khoản ở bảng chi tiết (trước đó cả 2 cột đều in "số - tên"); nút Duyệt màn chi tiết về teal #1abc9c; nút thứ 2 của form đổi nhãn "Lưu và duyệt" (cờ `save_and_approve`, trước khai nhầm `save_and_submit_approve`); toast mở phiếu đã bị xóa ở tab khác → "Không tìm thấy dữ liệu" (chỉ với 404); dựng lại file mẫu import (viền, tiêu đề teal, ngày dd/mm/yyyy, ô tiền `#,##0`); nút Quay lại màn Điều chỉnh công nợ về đúng phiếu qua `?back_url=`. 3 lỗi validate: cột Số tiền chưa bao giờ báo bắt buộc (`min:0` + FE quy ô rỗng thành 0 → đổi `gt:0`, dữ liệu thật 10.207 dòng không có dòng nào money=0); ô Diễn giải đầu phiếu thiếu `:invalid` + `<V2BaseError>` nên chỉ ra toast chung → nối lỗi inline; nới trần Diễn giải 255 → 500 ký tự cả 2 ô. CÓ MIGRATION `2026_09_03_000001_widen_note_on_bill_income_reports_table` (đã chạy, 0 dòng ảnh hưởng); cột chi tiết là TEXT nên chỉ thêm rule. ⚠️ Bảng dùng chung 2 cổng — diễn giải > 255 ký tự hiện nguyên vẹn bên ERP, chưa rà bố cục màn/bản in ERP.

- ⚠️ base-confirm-modal — sửa COMPONENT DÙNG CHUNG, cả team cần biết → @khoipv → components/modal/base-confirm-modal.vue
  Hoàn thành: 2026-09-03 — user chốt sửa ở component chung thay vì vá từng màn. Popup xác nhận tự bật `danger` (nút đỏ + icon cảnh báo) khi `text-accept` bắt đầu bằng "Xóa"/"Xoá", trừ "Xóa trắng"; prop `danger` đổi mặc định false → null (chưa chỉ định) nên màn nào truyền thẳng `:danger` vẫn được tôn trọng. Lý do: ~101 chỗ hỏi xóa qua popup này quên truyền `danger`. Đã chạy hàm suy luận trên toàn bộ `text-accept` đang có: chỉ nhóm "Xóa" đổi màu, Khóa/Mở khóa/Duyệt/Xác nhận/Xóa trắng giữ nguyên.

- finance-bill-payment-request — nới validate Lưu nháp → @khoipv → .plans/gop-db/finance-bill-payment-request/plan.md (mục "Nới validate LƯU NHÁP")
  Hoàn thành: 2026-09-03 — user xác nhận đã xong. Lưu nháp (`status = 1`) chỉ còn bắt buộc Loại chi; bỏ `required` của lý do chi, hình thức TT, tiền tệ, tỷ giá, ngày chốt, đối tượng nhận tiền và toàn bộ `details.*`, rule định dạng giữ nguyên. Sửa BE 2 file (`BillPaymentRequestStoreRequest` — Update kế thừa; `BillPaymentRequestService::masterPayload()`), FE không đụng vì mọi thông báo "Bắt buộc nhập" đều do BE trả. Không migration. Quyết định này THAY ràng buộc 2026-08-22 (dòng chi tiết đã thêm phải đủ hợp đồng + số tiền). Nút Lưu và gửi duyệt (`status = 2`) không đổi. ⚠️ 4 cột `reason`/`type_payment`/`type_money_id`/`exchange_rate` NOT NULL không default → service phải đổ mặc định (TM · VNĐ · tỷ giá 1 · lý do rỗng), thiếu là lưu nháp trả 500.

- finance-bill-payment-authorization — lịch sử thay đổi màn Ủy nhiệm chi (Phase L) → @khoipv → .plans/gop-db/finance-bill-payment-authorization/plan.md (mục "Phase L")
  Hoàn thành: 2026-09-03 — VERIFIED Playwright. Màn này trước đó CHƯA có gì (không nằm trong whitelist, BE chỉ ghi log cho màn Đề nghị, FE trống) → bổ sung đầy đủ như 2 màn phiếu trước, dùng bảng chung `catalog_histories` + trait `LogsCatalogHistory`, FE `CatalogHistoryModal` + `SystemInfoSection`. Không quyền riêng, không migration. Khác 2 màn kia: UNC không có Gửi duyệt / Duyệt / Hủy (RULING U-UNC-6) — chỉ Lưu (status 1) và Lưu và duyệt (status 3) nên dòng `change_status` chỉ sinh ở `update()`; bảng không có cột tổng; dòng chi tiết nhận diện bằng hợp đồng / nhân viên, không có khách hàng - NCC.

- finance-bill-payment — lịch sử thay đổi màn Phiếu chi tiền (Phase L) → @khoipv → .plans/gop-db/finance-bill-payment/plan.md (mục "Phase L")
  Hoàn thành: 2026-09-03 — VERIFIED Playwright. Trước đó chỉ log đổi trạng thái; nay đầy đủ: tạo / sửa / bảng chi tiết theo từng dòng / duyệt kèm số chi / hủy kèm lý do / xóa. Không migration. ⚠️ Điểm rủi ro đã kiểm: `BillPaymentDetailResource` ĐỌC NGƯỢC `catalog_histories` (bảng `bill_payments` không có cột `note`) để dựng `cancel_reason` / `cancel_note` / `approve_note` — đã chụp baseline 2 dòng log thật trước/sau khi sửa whitelist, diff rỗng.

- finance-bill-income — lịch sử thay đổi màn Phiếu thu tiền (Phase L) → @khoipv → .plans/gop-db/finance-bill-income/plan.md (mục "Phase L")
  Hoàn thành: 2026-09-03 — VERIFIED Playwright. Làm theo skill `entity-history` §5.1 + màn danh sách khách hàng, phạm vi ĐẦY ĐỦ như màn Phiếu báo có (không theo bản rút gọn của Phiếu chi tiền): tạo mới / thay đổi thông tin / bảng chi tiết theo từng dòng / duyệt kèm số thực thu (tách 2 dòng log) / hủy kèm lý do / xóa. Không quyền riêng, không migration — bảng chung `catalog_histories` + trait `LogsCatalogHistory`, FE `CatalogHistoryModal` (popup màn danh sách) + `SystemInfoSection` (khối trong màn chi tiết).

- finance-bill-income-report — Phiếu báo có, port ERP `bill_income_report` → HRM → @khoipv → .plans/gop-db/finance-bill-income-report/design.md + plan.md
  Hoàn thành: 2026-09-03 — user xác nhận đã xong (nghiệm thu 2026-08-24, Phase 8 xong code 2026-08-28). Port `admin/income-expenditure/bill_income_report` sang phân hệ Tài chính, route `/finance/bill-income-reports` + `/summarize-money`. Phạm vi: danh sách; tạo/sửa/xóa nháp; duyệt kèm ghi bút toán sổ cái; chi tiết + cờ "Không báo tiền về"; 3 loại thu; Tổng hợp tiền về ngân hàng + xuất Excel chọn trường; Import Excel sao kê; Lịch sử thay đổi. KHÔNG thay đổi schema (lịch sử dùng bảng chung `catalog_histories`); 3 quyền mới id 1539-1541 (guard `api`, tên trùng ERP). Bút toán HRM sinh khớp 100% bút toán ERP đã ghi (7 phiếu thật / 38 bút toán / 24 cột denormalize). Phase 8 sửa theo phản hồi, chỉ màn danh sách: "Ngày lập/Người lập" → "Ngày tạo/Người tạo"; "Diễn giải" → "Ghi chú" (cột + ô lọc, áp cả màn Tổng hợp tiền về ngân hàng); thêm cột Người cập nhật (BE trả `updated_by_name`) + Ngày cập nhật mặc định ẩn trong popup Cấu hình cột — 2 file BE + 2 file FE, không migration, không quyền mới. Spec: docs/superpowers/specs/gop-db/2026-08-24-finance-bill-income-report-design.md

- finance — sửa nhanh 3 màn Phiếu thu / Phiếu chi / Ủy nhiệm chi → @khoipv →
  `.plans/gop-db/finance-bill-income/plan.md` · `.plans/gop-db/finance-bill-payment/plan.md` ·
  `.plans/gop-db/finance-bill-payment-authorization/plan.md`
  Trạng thái: **HOÀN THÀNH — user xác nhận xong** (2026-08-28). Commit `gop_db`: client `5e4d559` · api `d00a4c0`.
  Icon nút Duyệt 2 màn danh sách về `ri-checkbox-circle-line` · Ủy nhiệm chi: mặc định Loại chi
  "Chi trả nhà cung cấp", Lưu nháp chỉ bắt buộc Loại chi (nới RULING U-UNC-3) · Phiếu thu: bỏ popup
  duyệt, "Số tiền thực thu" vào bảng chi tiết màn xem, duyệt không ghi đè `sum_money` (hết lệch cột
  "Số tiền" so ERP, không nắn dữ liệu cũ) · Phiếu chi màn Tạo bám lại ERP: Số phiếu đề nghị lên đầu,
  xếp lại 10 trường, Loại chi 5 → 7, thêm 3 khối chỉ đọc (Đối tượng nhận tiền / Tài khoản nhận tiền /
  Ngân hàng trung gian). Không migration. Màn Đề nghị thanh toán: user chốt KHÔNG sửa.

- finance-bill-payment-request → @khoipv → .plans/gop-db/finance-bill-payment-request/plan.md
  Trạng thái: **HOÀN THÀNH — user xác nhận xong** (2026-08-26).
  Phase 11 sửa xuất Excel loại chi 12: `paidMoneyForDetail()` chọn `billable_type` theo dòng
  (hết lệch 254 ô / 70 phiếu; ăn sang màn chi tiết + màn in — 3 đầu ra 1 số) · ô tiền ghi **CHUỖI**
  kiểu VN qua `WithCustomValueBinder` (user chốt, đánh đổi: mất SUM/lọc/pivot) · letterhead nhúng
  `companies.header` theo `company_id` của phiếu + trải hết bề rộng bảng.
  BE 3 file + 1 blade · không migration · không đụng FE.
  📄 Bộ tài liệu bàn giao (Phase 15 — 2026-08-28): `testcase - Phiếu đề nghị thanh toán.xlsx`
  (191 TC) · `HDSD_Phiếu đề nghị thanh toán.docx` (54 trang, 30 ảnh thật) ·
  `SRS - Phiếu đề nghị thanh toán.docx` (67 trang, FR-01…FR-15, BR-01…BR-18).
  3 generator kèm theo; ảnh nguồn `dntt_chi_shots/` chỉ để local, không commit.

- finance-bill-income-request → @khoipv → .plans/gop-db/finance-bill-income-request/plan.md
  Trạng thái: **HOÀN THÀNH — user xác nhận xong** (2026-08-26).
  Port màn ERP "Phiếu đề nghị thu tiền" (7 phase, xong 2026-08-14) + 6 đợt sửa sau nghiệm thu:
  cấu hình cột hiển thị + 2 cột Người/Ngày cập nhật · bỏ hẳn "Người nộp" (cột · ô lọc · bản in),
  đổi nhãn "Lý do nộp" → "Lý do thu" · popup Chọn khách hàng: SĐT khớp từ **đầu số**, ẩn dòng bị che
  SĐT (`hide_masked_mobile`), ô MST và ô SĐT lọc **độc lập** (`tax_code_only`, MST khớp đầu mã).
  ⚠️ Đánh đổi user đã chốt: gõ mảnh giữa/đuôi SĐT-MST **không ra kết quả** — phải gõ đủ số.
  Spec: docs/superpowers/specs/gop-db/2026-08-13-finance-bill-income-request-design.md
  📄 Bộ tài liệu bàn giao (Phase 14 — 2026-08-28): `testcase - Phiếu đề nghị thu tiền.xlsx`
  (156 TC) · `HDSD_Phiếu đề nghị thu tiền.docx` (40 trang, 25 ảnh thật) ·
  `SRS - Phiếu đề nghị thu tiền.docx` (50 trang, FR-01…FR-12, BR-01…BR-17).
  3 generator kèm theo; ảnh nguồn `dntt_shots/` chỉ để local, không commit.

- finance-3-man-sua-theo-phan-hoi (2026-08-22) → @khoipv → **HOÀN THÀNH — user xác nhận xong**.
  Plan: `finance-bill-income-request` (8.8-8.11) · `finance-bill-income` (K, L, M) ·
  `finance-bill-payment-request` (5 task phụ) — sửa theo phản hồi trên 3 màn đã nghiệm thu.
  **Lịch sử thay đổi** cho Đề nghị thu tiền + Đề nghị thanh toán (popup ⋮ + khối Lịch sử, ghi vào
  `catalog_histories`, không migration/permission mới); mở rộng `CatalogHistoryService` hỗ trợ khoá
  dạng BẢNG (diff `~ / - / +`) — thuần thêm, đã test hồi quy màn danh mục cũ.
  **Đề nghị thu tiền:** cột + ô lọc Người nộp, dòng Tổng cộng, mở 2 tab trả **409** thay vì báo thiếu
  quyền, bỏ nút Xem chi tiết. **Phiếu thu:** in/Excel lấy `bill_incomes.payer`, preview khớp bản in,
  mã phiếu đề nghị mở tab mới. **Đề nghị thanh toán:** Lưu nháp bỏ bắt buộc chi tiết/file/ngân hàng,
  loại chi 6+CK tự đổ ngân hàng người lập, loại chi 6 port nguồn hợp đồng `bonus-contracts`.
  Đụng 7 file `hrm-api` + 7 file `hrm-client`. Bước tiếp: commit lên `gop_db` (lúc nghiệm thu chưa commit).

- finance-bill-payment (Phiếu chi — logo bản in) → @khoipv → .plans/gop-db/finance-bill-payment/plan.md
  Trạng thái: **HOÀN THÀNH — user xác nhận xong** (2026-08-21).
  Áp cùng cách xử lý logo như Phiếu thu (dùng nguyên `companies.header`, lấy công ty theo
  `bill_payments.company_id`) → 162/1.305 phiếu hết in nhầm logo công ty khác.
  Sửa 1 file `BillPaymentPrintService.php`; `BillPaymentExport` đã có sẵn trait letterhead.

- finance-bill-income (Phiếu thu — logo bản in/Excel) → @khoipv → .plans/gop-db/finance-bill-income/plan.md
  Trạng thái: **HOÀN THÀNH — user xác nhận xong** (2026-08-21). Xong code + data local.
  Logo bản in/Excel phiếu thu chuyển sang dùng chung cách của màn Báo giá (dùng nguyên
  `companies.header`, chỉ ghép `ERP_URL` khi giá trị còn tương đối) và lấy công ty theo
  `bill_incomes.company_id` thay vì công ty người tạo → 133 phiếu `TPSG.*` hết mất logo,
  497 phiếu về đúng logo công ty trên phiếu. Sửa 1 file `BillIncomePrintService.php`.
  **Chuẩn hoá dữ liệu dùng chung**: 8 dòng `companies.header` + 8 dòng `companies.logo` trên
  `gop_db` local đổi từ `/uploads/...` sang `https://erp.eteksofts.com/uploads/...` — vì file ảnh
  nằm trên đĩa ERP, gộp DB không kéo file sang, mà domain HRM không phục vụ `/uploads` (404).
  Hưởng lợi cả màn Báo giá (đang mất logo trên `gop_db` vì lý do y hệt).
  ⚠️ **Dev/production chưa chạy 2 câu UPDATE** — rollback ở
  `.plans/gop-db/finance-bill-income/rollback-companies-header-logo.sql`.

- customer-permission-to-master-data → @khoipv → .plans/gop-db/customer-permission-to-master-data/plan.md
  Trạng thái: **HOÀN THÀNH — user xác nhận xong** (2026-08-21). Chuyển nhóm quyền khách hàng sang
  phân hệ **Danh mục chung** (11 quyền id 1517-1526 + giữ 167), chỉ sửa `PermissionsTableSeeder.php`.
  ⚠️ Seeder vẫn còn lỗi trùng id 1117/1118 (dòng ~1130) → phải bỏ 1 cặp mới seed được trên DB sạch.

- finance-bill-income + finance-bill-payment (xuất Excel) → @khoipv → .plans/gop-db/finance-bill-income/plan.md (F1-F5) · .plans/gop-db/finance-bill-payment/plan.md (G1-G6)
  Trạng thái: **HOÀN THÀNH — user xác nhận xong** (2026-08-21). Vá 3 lỗi file Excel (thiếu logo,
  cột hẹp, "number formatted as text") cho Phiếu thu + Phiếu chi, cả 3 bố cục 1/4/12: số thô +
  `data-format="#,##0"`, `WithColumnWidths`, trait `EmbedsCompanyLetterhead`.
  Quy tắc gói thành skill `.claude/skills/export-excel/SKILL.md` — **tài sản chung, cần PR**.

- finance-bill-payment-authorization → @khoipv → .plans/gop-db/finance-bill-payment-authorization/plan.md
  Trạng thái: **HOÀN THÀNH — user xác nhận xong** (2026-08-21). Port màn **Phiếu ủy nhiệm chi**
  (`/finance/bill-payment-authorizations`) — cặp song sinh chuyển khoản của Phiếu chi.
  BE 11 file mới + 3 sửa · FE 6 mới + 1 sửa menu · 2 quyền api 1515-1516 · không migration.
  Test Playwright 25/25 · replay sổ cái 62/63 · dọn dữ liệu test 8/8 chỉ số về baseline.
  🚨 **6 ruling cố ý giữ điểm hở (U-UNC-1…6)** — đọc §8 spec trước khi "sửa lỗi", nặng nhất là
  U-UNC-1 giữ nguyên lỗi cộng dồn của ERP (bút toán Có = tiền DÒNG CUỐI, lệch 111,3 tỷ / 433 phiếu).
  ⚠️ Có sửa file dùng chung `PaymentEmployeeTable.vue` (thêm prop `excludeFields`) và vá lỗi 403
  chọn đề nghị cho cả Phiếu chi lẫn Phiếu thu (2 endpoint mới gate bằng `isAccountant()`).
  📌 Còn lại: nhánh loại 4 + bảng phân bổ phiếu xuất hàng chưa có dữ liệu thật · SRS/testcase/HDSD.
  Spec: docs/superpowers/specs/gop-db/2026-08-20-finance-bill-payment-authorization-design.md | Tóm tắt: .plans/gop-db/finance-bill-payment-authorization/design.md

- finance-bill-payment → @khoipv → .plans/gop-db/finance-bill-payment/plan.md
  Trạng thái: **HOÀN THÀNH — user test trình duyệt xong** (2026-08-20). Port màn ERP
  `admin/income-expenditure/bill_payments` (Phiếu chi tiền) sang HRM phân hệ Tài chính, 23/23 task,
  đủ 5 loại chi: nhánh A (1/2/6/12) lập từ đề nghị duyệt 1 cấp · nhánh B (loại 4 Chi thu nhập nhân viên)
  lập trực tiếp, duyệt 2 cấp KT trưởng → Thủ quỹ, ghi sổ cái gộp theo `identify_number`.
  1 màn danh sách duy nhất, in 2 liên 3 mẫu ERP, xuất Excel, chuông.
  BE 21 file mới + 7 sửa · FE 9 mới + 2 sửa · 18/18 unit test PASS · không migration.
  Sổ cái diff từng trường với ERP: nhánh A khớp 20/20 phiếu, nhánh B 5/5.
  📌 Còn treo: 5 điểm chờ user quyết + 1 lỗi feature CŨ (Phiếu thu in "đồng đồng",
  `BillIncomePrintService:155`) — xem design.md.
  **Bộ tài liệu bàn giao (Phase N, 2026-09-03)**: `testcase.xlsx` **152 TC** (P0 70%, form 17 cột),
  `HDSD_Phiếu chi tiền.docx` **47 trang**, `SRS - Phiếu chi tiền.docx` **57 trang** (form 2026-08-28,
  14 chức năng FR-01→FR-14, 17 quy tắc BR). 25 ảnh chụp thật → `pc_shots/` (chỉ để local);
  riêng màn IN chụp trên cổng LOCAL vì trang in tự bật hộp thoại in và khoá phiên điều khiển.
  **KHÔNG ghi gì vào DB dev** — dev đã sẵn phiếu Đang tạo + Chờ chi tiền; các popup Duyệt/Hủy/Xóa
  chỉ mở để chụp rồi Đóng.
  Spec: docs/superpowers/specs/gop-db/2026-08-19-finance-bill-payment-design.md | Tóm tắt: .plans/gop-db/finance-bill-payment/design.md

- cut-erp-sync → @khoipv → .plans/gop-db/cut-erp-sync/plan.md
  Trạng thái: **HOÀN THÀNH — user test trình duyệt xong** (2026-08-20). Dọn phần đồng bộ HRM → ERP
  trong module Nhân sự sau khi gộp DB (các khối `use_erp` ghi lại chính bảng vừa ghi, có nguy cơ đè
  nhầm tài khoản). Gỡ 5 khối `boot()` · sync password/status ở `EmployeeService` · `setConnection('mysql2')`
  ở 2 model · 6 lệnh `Config::set(database.default)` ở `AuthController` · 2 job sync → no-op.
  Giữ có chủ đích `Group`↔`TpGroup`, nhánh `use_crm`, các chỗ `use_erp` chỉ đọc.
  Diff 13 file, -557/+105 · không migration · không đụng FE.
  📌 Bug tiềm ẩn CHƯA sửa: `Group::boot()` gọi `TpGroup::find($model->code)` → có thể thêm dòng thừa
  vào `department_groups`.
  Spec: docs/superpowers/specs/gop-db/2026-08-19-cut-erp-sync-design.md | Tóm tắt: .plans/gop-db/cut-erp-sync/design.md

- employee-create-bank-null → @khoipv → .plans/gop-db/employee-create-bank-null/plan.md
  Trạng thái: **HOÀN THÀNH — user test trình duyệt xong** (2026-08-20). Fix lỗi 500
  `Creating default object from empty value` khi tạo mới nhân viên có nhập tài khoản ngân hàng
  (`EmployeeInfoService.php:1317`) — `TpEmployeeInfo` chạy connection `mysql2` nằm ngoài transaction
  nên không đọc được dòng `employee_infos` vừa INSERT. Sửa 3 file BE, không migration, không đụng FE.
  📌 Nợ kỹ thuật cố ý: nhánh `use_erp` / model `Tp*` vẫn đọc-ghi qua connection thừa (đã xử ở cut-erp-sync).
  Spec: docs/superpowers/specs/gop-db/2026-08-19-employee-create-bank-null-design.md | Tóm tắt: .plans/gop-db/employee-create-bank-null/design.md

- finance-bill-income → @khoipv → .plans/gop-db/finance-bill-income/plan.md
  Trạng thái: **HOÀN THÀNH — user test trình duyệt xong** (2026-08-20). Port màn ERP
  `admin/income-expenditure/bill_incomes` (Phiếu thu tiền) sang HRM phân hệ Tài chính, 18/18 task:
  BE đầy đủ (entity, quyền, lọc, CRUD, dựng + ghi bút toán sổ cái, duyệt/hủy, in 2 liên, Excel);
  FE 1 màn danh sách gộp 4 chế độ (bỏ `?mode=`) + form + chi tiết + trang in + menu.
  Task 17 đối chiếu ngược ERP: 11/11 cột · 10/10 ô lọc, sửa 2 lệch (thiếu nút Sửa/Xóa ở chi tiết,
  danh sách chưa dùng mixin CheckPermission). Verify: phpunit 36 tests OK · php -l sạch · parse 8/8 Vue ·
  baseline DB khớp tuyệt đối.
  📌 Ruling U4 (user chốt 2026-08-19): đồng bộ ngược trạng thái sang Phiếu đề nghị thu tiền GIỮ NGUYÊN
  LOGIC ERP — 3 điểm hở (xóa không trả trạng thái · hủy là ngõ cụt · lưu nháp không đổi trạng thái)
  KHÔNG phải bug, đừng sửa ở lượt review sau.
  📌 Còn lại: 1 lượt review tổng toàn nhánh + phân loại ~45 minor đã park · chưa kiểm chứng 2 nhánh phân bổ
  (DB 0 dòng) và in phiếu loại thu 3 · 4 file sửa ở Task 17 chưa commit.
  **Bộ tài liệu bàn giao (Phase M, 2026-09-03)**: `testcase.xlsx` **169 TC** (P0 61%, form 17 cột),
  `HDSD_Phiếu thu tiền.docx` **44 trang**, `SRS - Phiếu thu tiền.docx` **52 trang** (form 2026-08-28,
  13 chức năng FR-01→FR-13, 16 quy tắc BR). 26 ảnh chụp thật → `pt_shots/` (chỉ để local); 3 ảnh mục
  Lịch sử chụp trên cổng LOCAL vì cổng dev chưa deploy Phase L. Đã tạo + xóa 1 phiếu nháp
  `TPE.PT0926.00001` trên dev để chụp Sửa/Xóa (dữ liệu trả nguyên trạng 2.379 phiếu);
  **KHÔNG bấm Duyệt/Hủy trên phiếu thật** vì 2 thao tác đó không hoàn tác được.
  Spec: docs/superpowers/specs/gop-db/2026-08-18-finance-bill-income-design.md

- customer-export-file (Phase 7) → @khoipv → .plans/gop-db/customer-export-file/plan.md
  Trạng thái: **HOÀN THÀNH — user test trình duyệt xong** (2026-08-20). Chuyển việc dựng file
  CSV/Excel/PDF của `/assign/customers` từ BE sang build ở FE: BE thêm `GET assign/customers/export-rows`
  (JSON theo trang, 2.000 dòng/lượt ~0,85s, RAM 60MB) · FE thêm `utils/export/customerExportFile.js`
  (ExcelJS + jsPDF/autoTable + font DejaVu subset 78KB, import động).
  ⚠️ Team phải `npm install` sau khi kéo nhánh (thêm `jspdf` + `jspdf-autotable`).
  📌 3 endpoint export cũ của BE vẫn giữ nguyên, chưa xoá.

- finance-bill-payment-request → @khoipv → .plans/gop-db/finance-bill-payment-request/plan.md
  Trạng thái: **HOÀN THÀNH — user test trình duyệt xong** (2026-08-18). Đã commit:
  `hrm-api` `decc26df7` · `hrm-client` `ba4518877` (đợt sửa UI danh sách 2026-08-18);
  port gốc xong 2026-08-15, commit `hrm-api` `6eed9d2a6` · `hrm-client` `8c0ffb424`.
  Port màn ERP "Phiếu đề nghị thanh toán" → `/finance/bill-payment-requests` (phân hệ Tài chính),
  **duyệt 5 cấp**, 4 loại chi. 8 phase / 29 task · 17 route BE · 12 file FE · 9 quyền id 1153–1161 ·
  dùng chung bảng ERP `bill_payment_requests`. Đợt sửa UI gồm 6 việc màn danh sách (bỏ nút Xem chi tiết ·
  popup Cấu hình cột · 2 cột Người/Ngày cập nhật · chuẩn hoá 3 cột ngày · đổi tiêu đề cột KH/NCC ·
  sửa sắp xếp cột) — chi tiết + số liệu đo ở Checkpoint cuối `plan.md`.
  ⚠️ Có sửa component dùng chung `components/V2BaseSelectRemote.vue` (18 màn) — chỉ Việt hoá chữ
  Select2, không đổi hành vi (user chốt 2026-08-18).
  ⚠️ DB local còn dữ liệu test: `employee_manage_departments` id 368 · `departments.id = 111` ·
  8 phiếu `TEST.DNTT-CHI.*` (seeder có câu lệnh dọn).
  📌 Chưa làm: SRS / testcase / HDSD · chưa đối chiếu trực tiếp giao diện ERP.
  📌 Nợ ghi sổ (KHÔNG tự làm): `bill_payment_request_details` thiếu index `bill_payment_request_id`
  — bảng dùng chung ERP+HRM, muốn thêm phải hỏi user.
  🔧 **Đang sửa tiếp (2026-08-24)**: bổ sung cột **"Số tiền chi"** cho bảng chi tiết màn xem (thiếu
  từ đợt port — Task 7.1 Bước 2 có ghi nhưng chưa làm). BE đọc `payment_money_approve` sang uỷ nhiệm
  chi / phiếu chi gắn với phiếu. Code xong, **chờ user test trình duyệt, chưa commit**.
  Đã làm luôn cho **màn IN + file Excel** (đối chiếu ERP: cả 2 đầu ra bên đó đều có cột này);
  tiêu đề cột Excel đổi `Số tiền duyệt` → `Số tiền chi` cho khớp ERP.
  🔧 **Đang sửa tiếp (2026-08-24, đợt 2)**: bug user báo — màn tạo mới, **loại chi 12** (CP vận chuyển
  NCC) chọn NCC **nước ngoài** (`customer_type = 3`, ca `KORSOL`) thì khối ngân hàng trắng trơn và
  **không gửi duyệt được**. Nguyên nhân ở **nguồn dữ liệu**: `party-banks` chỉ đọc
  `customer_has_bank_accounts` + cột cũ trên `customers`, còn tài khoản NCC nước ngoài nằm ở
  **`supplier_banks`** — bảng này chỉ nhánh hiển thị "NCC nước ngoài" (loại chi 1) mới dùng. ERP dính y hệt.
  **User chốt giữ nguyên giao diện cũ** (khối trong nước 5 ô), chỉ sửa BE: `partyBanks()` thêm nguồn
  dự phòng `supplier_banks` khi 2 nguồn kia rỗng (map cả danh sách → NCC nhiều tài khoản vẫn có
  dropdown chọn), `StoreRequest` nới đúng 3 ô Chi nhánh/Tỉnh-TP mà bảng đó không có.
  BE 2 file · FE 0 thay đổi hành vi · không migration. Code xong, **chờ user test trình duyệt, chưa commit**.
  📌 Nợ ghi sổ (cần user quyết): bản in loại 12 + NCC nước ngoài thừa 3 dòng Phí/IBAN/Swift toàn `—` ·
  mở lại phiếu NCC nước ngoài loại 1 ở màn xem/sửa bị mất khối ngân hàng (lỗi có sẵn).
  🔧 **Đang sửa tiếp (2026-08-24, đợt 3)** — XUẤT EXCEL + MÀN IN, 3 việc:
  · **Yêu cầu user:** cột "Số tiền chi" chỉ in khi phiếu ở trạng thái **Duyệt phiếu chi** (status 8);
    dòng Tổng cộng **gộp** các cột mô tả đầu bảng (STT + [chuyến xe] + [NCC] + [hợp đồng]) thành 1 ô.
  · **Bug user báo:** cột "Nhà cung cấp" trống trên Excel/bản in phiếu 4197. Gốc: FE lưu phiếu chỉ gửi
    `supplier_id`, KHÔNG gửi `*_code`/`*_name` (`BillPaymentRequestForm.vue` :1436) → snapshot dòng chi
    tiết luôn NULL với phiếu tạo từ HRM (1/1593 dòng, phần còn lại là dữ liệu port từ ERP).
    Màn danh sách + màn chi tiết đã có fallback sẵn, chỉ nhánh in/Excel thì không → đã thêm fallback
    sang quan hệ trong `detailObjectName()` + `objectName()`.
  · **Bám lại cấu trúc ERP** (user chốt qua 4 câu hỏi): tiêu đề bảng **2 dòng** (ô đơn vị tiền ở dòng
    dưới) · phiếu **ngoại tệ dùng bảng riêng** của ERP (2 cặp nguyên tệ/VND, bỏ 3 cột duyệt theo cấp,
    lấy cấp duyệt cao nhất > 0) · đổi nhãn `KT trưởng/BGD` + `Số hợp đồng nhập mua` / `Số đơn hàng/Hợp đồng` ·
    **bỏ cột Khách hàng/Nhân viên** (3 nhánh `type_*_cash()` của ERP xét khoá không tồn tại → luôn false,
    là code chết) · thêm dòng "Nhà cung cấp:" đầu phiếu cho loại 12 và loại 1 + HĐ + CK ·
    định dạng số `#,##0.##` khớp `formatCurrency($n, 2)`, riêng 2 cột quy đổi VND dùng `#,##0`.
  Toàn bộ cờ bố cục gom vào `BillPaymentRequestPrintResource::columns` làm nguồn duy nhất cho cả FE lẫn Excel.
  BE 3 file (`PrintResource`, `Service`, blade export) + `BillPaymentRequestExport` · FE 1 file (`_id/print.vue`) ·
  không migration. Verify: đối chiếu bộ cột FE↔BE trên **15 phiếu** đủ loại 1/2/6/12 × TM/CK × VND/RUPEE/IDR
  × 7 trạng thái — **lệch 0**; dựng file .xlsx thật đọc lại bằng PhpSpreadsheet (merge tiêu đề, dòng đơn vị,
  kiểu ô số đều đúng). Code xong, **chờ user test trình duyệt, chưa commit**.
  📌 Nợ ghi sổ đợt 3 (cần user quyết): (1) snapshot `*_code`/`*_name` dòng chi tiết vẫn không được ghi khi
  lưu phiếu → phiếu không giữ tên đối tượng tại thời điểm lập, nên vá ở BE; (2) loại chi 6 có 0/537 dòng
  gắn `employee_id` (đối tượng ở cấp phiếu); (3) nhánh loại 1 không hợp đồng + loại chi 3 chưa test được
  (DB 0 dòng); (4) khối 5 chữ ký vẫn chiếm cứng 10 cột, chưa rải `colspan` theo số cột bảng.
  Spec: docs/superpowers/specs/gop-db/2026-08-14-finance-bill-payment-request-design.md | Tóm tắt: .plans/gop-db/finance-bill-payment-request/design.md

- form-validate-base → @khoipv → .plans/gop-db/form-validate-base/plan.md
  Trạng thái: **HOÀN THÀNH — user test đủ 23/23 màn** (2026-08-14).
  Gắn được `v-validate` thẳng lên `V2Base*` → lỗi hiện realtime. 2 mixin mới (`v2ValidateMixin`,
  `formValidateMixin`), 7 component base, 7 rule mới ở `plugins/vee-validate.js` (thuần thêm).
  Theo skill `form-validate`: FE chỉ `required` ô **Tên**, còn lại BE trả 422; **message BE chuẩn hoá
  đúng bằng câu FE nói** (14 FormRequest).
  Còn lại (không chặn): PR cập nhật `.claude/skills/form-validate/SKILL.md` (bỏ `data-vv-value-path`).
  Spec: docs/superpowers/specs/gop-db/2026-08-14-form-validate-base-design.md | Tóm tắt: .plans/gop-db/form-validate-base/design.md

- device-errors-load-data → @khoipv → .plans/gop-db/device-errors-load-data/plan.md
  Trạng thái: **HOÀN THÀNH — user test xong** (2026-08-13). Màn `customer-care/device-errors` hiện
  "không có dữ liệu" oan do `loading` khởi tạo `false` và 2 API dropdown chạy tuần tự trước `loadData()`.
  Sửa 1 file FE, không đụng BE.
  Spec: docs/superpowers/specs/gop-db/2026-08-13-device-errors-load-data-design.md

- pagination-100-rows → @khoipv → .plans/gop-db/pagination-100-rows/plan.md
  Trạng thái: **HOÀN THÀNH — user test xong** (2026-08-13). Thêm option **100** dòng/trang: sửa đúng
  1 chỗ — default `pageSizeOptions` của `components/V2BaseDataTable.vue` (user chốt sửa thẳng component
  dùng chung, 93 file cùng ăn). BE không phải sửa.
  ⚠️ Muốn thêm `200`/`500` sau này phải sửa BE trước — 3 chỗ cap `min(100, …)` sẽ âm thầm ghim lại 100.
  📌 Repo có **2 component phân trang song song** default lệch nhau (`V2BaseDataTable` vs `V2BasePagination`).
  Spec: docs/superpowers/specs/gop-db/2026-08-13-pagination-100-rows-design.md

- customer-date-no-future → @khoipv → .plans/gop-db/customer-date-no-future/plan.md
  Trạng thái: **HOÀN THÀNH — user test xong** (2026-08-13). Chặn ngày tương lai ở 3 ô ngày màn KH,
  **2 lớp** (FE `:disabled-date` + BE `before_or_equal:today`) vì `V2BaseDatePicker` cho gõ tay.
  📌 Không phải sửa component dùng chung — `disabledDate` đã có sẵn prop. Sửa 1 chỗ `CustomerForm.vue`
  → 5 màn cùng ăn. KH đang có ngày tương lai vẫn hiện, chỉ chặn từ lần sửa sau.
  Spec: docs/superpowers/specs/gop-db/2026-08-13-customer-date-no-future-design.md

- chuyen-menu-nhom-giai-phap → @khoipv → .plans/gop-db/chuyen-menu-nhom-giai-phap/plan.md
  Trạng thái: **HOÀN THÀNH — user xác nhận** (2026-08-12). Đưa **Nhóm giải pháp** + **Ứng dụng** từ
  Bán hàng sang **Danh mục dùng chung** (chỉ menu, 3 file `subsystem-menu/*`).
  📌 Lần sau **không đề xuất tách** `/assign/customer-scope-groups` lên cấp 1 — đã thử, user đổi ý, đã hoàn tác.
  ⚠️ Nợ chung với đợt Nhóm ngành: 4 quyền vẫn `group = 'Danh mục'` nên màn Phân quyền vẫn xếp ở tab Giao việc.
  Spec: docs/superpowers/specs/gop-db/2026-08-12-chuyen-menu-nhom-giai-phap-design.md

- chuyen-menu-nhom-nganh → @khoipv → .plans/gop-db/chuyen-menu-nhom-nganh/plan.md
  Trạng thái: **HOÀN THÀNH — user test xong** (2026-08-12). Đưa **Nhóm ngành** từ Bán hàng sang
  **Danh mục dùng chung** (chỉ menu, 3 file).
  ⚠️ KHÔNG đổi `type` quyền 983/998: `Permission.vue` gom khối chỉ theo `group`, đổi sẽ kéo nhầm cả
  29 quyền Giao việc.
  📌 Bẫy khi test: tài khoản dev đang đăng nhập có **0 quyền** → mọi màn gated bị đẩy về 404.
  Spec: docs/superpowers/specs/gop-db/2026-08-12-chuyen-menu-nhom-nganh-design.md

- customer-history → @khoipv → .plans/gop-db/customer-history/plan.md
  Trạng thái: **HOÀN THÀNH — user test xong** (2026-08-12). Lịch sử thay đổi KH ở cả màn danh sách
  (modal) và chi tiết (`SystemInfoSection`), dùng lại base của báo giá: bảng `customer_history` +
  endpoint chung `GET /assign/system-logs/{type}/{id}`. Không permission riêng.
  🐛 Phát hiện khi test, CHƯA sửa gốc: `CustomerForm.buildPayload()` gửi cố định `district_id: null`
  ⇒ **mỗi lần lưu KH cũ là xoá Quận/Huyện trong DB** (mới chỉ ẩn khỏi log qua `CUSTOMER_HIDDEN_FIELDS`).
  Spec: docs/superpowers/specs/gop-db/2026-08-11-customer-history-design.md

- customer-lock → @khoipv → .plans/gop-db/customer-lock/plan.md
  Trạng thái: **HOÀN THÀNH — user test xong** (2026-08-12). Khóa/Mở khóa KH (`status` 0/1), gate bằng
  quyền ERP `Xóa khách hàng`, không thêm permission/migration. 2 route POST (ERP dùng GET).
  📌 Popup chọn KH dùng chung đã lọc `status: 1` sẵn; các ô LỌC vẫn hiện KH khóa (user chốt).
  Spec: docs/superpowers/specs/gop-db/2026-08-11-customer-lock-design.md

- customer-care-service-price-config → @junfoke → .plans/gop-db/customer-care-service-price-config/plan.md
  Trạng thái: **HOÀN THÀNH — user test trình duyệt xong** (2026-08-12), nhánh `gop_db`.
  Chuyển "Cập nhật nhanh giá dịch vụ" từ ERP sang CSKH — màn danh mục thứ 6 của phân hệ.
  Chi tiết + gotcha: plan.md | Spec: docs/superpowers/specs/gop-db/2026-08-06-customer-care-service-price-config-design.md | Tóm tắt: .plans/gop-db/customer-care-service-price-config/design.md

- customer-column-config → @khoipv → .plans/gop-db/customer-column-config/plan.md
  Trạng thái: **HOÀN THÀNH — user test xong** (2026-08-11). Cấu hình cột hiển thị cho
  `/assign/customers` (18 cột, lưu DB qua `column-customizations`), khoá STT + Mã-Tên bằng cách không
  truyền vào modal dùng chung.
  ⚠️ 4 cột cần 5 leftJoin làm COUNT chậm 3,7 lần → gate sau cờ `with_extra_columns`.
  ⚠️ Modal chung dùng `:value="column.key"` ⇒ cột hiện mặc định PHẢI khai `isVisible: '<đúng key>'`.
  📌 Ghi nhận không sửa: `ColumnCustomizationService` nhét thẳng `$request->table` vào tên cột SQL.
  Spec: docs/superpowers/specs/gop-db/2026-08-10-customer-column-config-design.md

- customer-form-group → @khoipv → .plans/gop-db/customer-form-group/plan.md
  Trạng thái: **HOÀN THÀNH — user test xong** (2026-08-11). Thêm trường **Nhóm khách hàng** vào
  `CustomerForm.vue` (5 màn cùng ăn) + nối dữ liệu thật cho cột "Nhóm KH" ở danh sách.
  🐛 Sửa kèm lỗi MẤT DỮ LIỆU có sẵn: `syncGroups()` xoá-rồi-ghi vô điều kiện trong khi form chưa bao
  giờ gửi `groups` ⇒ mỗi lần sửa KH trên HRM là xoá sạch nhóm do ERP gán.
  Spec: docs/superpowers/specs/gop-db/2026-08-10-customer-form-group-design.md

- customer-export-file → @khoipv → .plans/gop-db/customer-export-file/plan.md
  Trạng thái: **HOÀN THÀNH — user test xong** (2026-08-11). 3 nút Xuất CSV / Excel / PDF cho
  `/assign/customers`, dùng quyền ERP có sẵn. Sửa 3 lỗi của bản ERP (thiếu header, CSV không BOM,
  mất số 0 đầu). 17.542 KH: CSV ~13s · XLSX ~44s (mẫu chuẩn HRM), RAM đỉnh 266 MB.
  ⚠️ Team phải `composer install` sau khi kéo nhánh (thêm `barryvdh/laravel-dompdf ^1.0`).
  ⚠️ **CÒN NỢ**: PDF không xuất nổi toàn bộ 17.544 KH (dompdf memory exhausted, fatal không bắt được);
  chọn 1 trong 3 hướng: chặn số dòng / nâng `memory_limit` riêng / đẩy queue + mail.
  Spec: docs/superpowers/specs/gop-db/2026-08-10-customer-export-file-design.md

- customer-import-excel → @khoipv → .plans/gop-db/customer-import-excel/plan.md
  Trạng thái: **HOÀN THÀNH — user test xong** (2026-08-11). Import Excel 25 cột cho `/assign/customers`
  (`V2BaseImportModal` 4 bước, gọi lại `CustomerService::save()`); danh mục tra theo tên, KHÔNG tự tạo
  mới; trùng MST/CCCD báo lỗi, chỉ tạo mới.
  Spec: docs/superpowers/specs/gop-db/2026-08-10-customer-import-excel-design.md

- customer-care-serial-catalog → @junfoke → .plans/gop-db/customer-care-serial-catalog/plan.md
  Trạng thái: **CODE DONE + ĐÃ VERIFY (BE + trình duyệt)** (2026-08-06). Chuyển "Danh mục serial thiết bị
  làm dịch vụ" (21.632 dòng) sang CSKH — 1 màn READ-ONLY + Xuất Excel, quyền 1126.
  Còn treo: user rà bằng mắt; chốt cách lọc 13 bản ghi `status` 0/3.
  Chi tiết + gotcha: plan.md | Spec: docs/superpowers/specs/gop-db/2026-08-06-customer-care-serial-catalog-design.md | Tóm tắt: .plans/gop-db/customer-care-serial-catalog/design.md

- chuyen-code-phan-he → @junfoke → .plans/gop-db/chuyen-code-phan-he/plan.md
  Trạng thái: **XONG 3 phân hệ + Phase 17-19 (chuẩn hub 14/17 phân hệ), ĐÃ VERIFY TRÌNH DUYỆT** (2026-08-06).
  Giai đoạn 2 của `tach-phan-he-erp-hrm`: đưa CODE về đúng phân hệ (Danh mục chung 10 màn, BHXH 7 màn,
  Bán hàng 27 màn — 98 cặp redirect giữ URL cũ, 6 migration quyền).
  Còn nợ: 7 màn địa lý-ngân hàng chưa có permission; bộ quyền KH cũ của HRM (166-169) còn song song.
  Bước tiếp: các phân hệ còn lại chưa tới lượt chuyển code.
  Chi tiết + gotcha: plan.md | Spec: docs/superpowers/specs/gop-db/2026-08-04-chuyen-code-phan-he-master-data-insurance-design.md
  và docs/superpowers/specs/gop-db/2026-08-06-hub-menu-customer-care-finance-design.md | Tóm tắt: .plans/gop-db/chuyen-code-phan-he/design.md

- customer-docs → @junfoke → .plans/gop-db/customer-docs/plan.md
  Trạng thái: **DONE** (2026-08-15) — bộ 3 tài liệu (TC 235 case / SRS / HDSD 38 trang) cho màn
  Danh mục khách hàng `/assign/customers` (code do @khoipv làm).
  Chi tiết + gotcha: plan.md

- customer-care-cost-catalog → @junfoke → .plans/gop-db/customer-care-cost-catalog/plan.md
  Trạng thái: **BE + FE DONE, verify BE xong** (2026-08-03). Chuyển "Danh mục dịch vụ sửa chữa và chi phí
  khác" (`costs`, `kind_of=2`) sang CSKH; Phase 5 cắt luôn `erp-cost-catalog` sang luồng mới.
  ⚠️ Còn nhiều chỗ dùng `mysql2` ngoài phạm vi danh mục chi phí (AssignBusinessController, QuotationService…).
  Bước tiếp: user verify bằng mắt `/customer-care/costs`.
  Chi tiết + gotcha: plan.md | Spec: docs/superpowers/specs/gop-db/2026-08-03-customer-care-cost-catalog-design.md | Tóm tắt: .plans/gop-db/customer-care-cost-catalog/design.md

- finance-product-transfer-request → @khoipv → .plans/gop-db/finance-product-transfer-request/plan.md
  Trạng thái: **HOÀN THÀNH — user xác nhận** (2026-08-07), đã commit `hrm-api 3a0acce08` ·
  `hrm-client ed0abb049`. Port màn ERP "Phiếu yêu cầu chuyển hàng" sang Tài chính, 2 cổng song song
  cùng bảng, HRM chỉ ghi status 2↔3. SQL DEPLOY đã chạy môi trường thật (quyền 1129–1133).
  ⚠️ **CHƯA mở task, còn nợ team**: middleware `CheckPermission` hỏng trên `gop_db` (spatie bỏ sót role
  gán từ ERP do `model_type` mismatch) → cần TASK RIÊNG rà mọi route đang gắn `checkPermission`.
  **Đợt chỉnh 2026-08-13 (Phase 8) — CHỜ USER TEST**: chuẩn hoá footer 2 màn sang `V2Footer`
  (nhãn "Lưu nháp"/"In"/"Quay lại", popup xác nhận khi Gửi duyệt; mất icon spinner ở 3 nút).
  **Bộ tài liệu bàn giao (Phase 9, 2026-09-03)**: `testcase.xlsx` **188 TC** (P0 50%, form 17 cột —
  đã XÓA bản 15 cột cũ ngày 07/08 theo yêu cầu user), `HDSD_Phiếu yêu cầu chuyển hàng.docx`
  **48 trang**, `SRS - Phiếu yêu cầu chuyển hàng.docx` **52 trang** (form 2026-08-28, 14 chức năng
  FR-01→FR-14, 16 quy tắc BR). 31 ảnh chụp thật trên `hrm-crm.eteksofts.com` → `pycch_shots/`
  (chỉ để local). 3 generator `gen_testcase.py` / `gen_hdsd.py` / `gen_srs.py` commit kèm.
  Spec: docs/superpowers/specs/gop-db/2026-08-05-finance-product-transfer-request-design.md

- customer-care-services-catalog → @khoipv → .plans/gop-db/customer-care-services-catalog/plan.md
  Trạng thái: **CODE DONE P1–P5, user xác nhận** (2026-08-05). Port "Danh mục gói bảo dưỡng"
  (207 dòng + 5 bảng con) sang `/customer-care/services`: 12 route, form 5 khối, in template 191.
  🐛 Đã sửa 2 lỗi CRITICAL `key_word` shape `{text}` (88/207 gói có nguy cơ hỏng màn báo giá DV ERP).
  ⚠️ Bug HỆ THỐNG chưa sửa (file chung, cần báo team): `V2BaseSelect.vue:59` rớt option `id = 0`.
  ⚠️ **Khi DEPLOY phải chạy tay 3 SQL** (chi tiết `sdd-progress.md` Task 1.5).
  **Đợt chỉnh 2026-08-13 (Phase 11j–11l) — CHỜ USER TEST**: Excel hết cảnh báo "Number stored as text",
  đổi chữ "dịch vụ" → "gói bảo dưỡng", form dùng `V2Footer` (nút Lưu mất icon spinner — user đã chốt).
  Tồn: checklist "Verify tổng thể" cuối plan.md chưa tick.
  **Phase 12 (2026-08-17) — BỘ TÀI LIỆU BÀN GIAO XONG**: `testcase.xlsx` (171 TC, P0 63%, engine
  17 cột), `SRS - Danh mục gói bảo dưỡng.docx` (form 4 chương, FR-01…FR-11, 37 trang),
  `HDSD_Danh muc goi bao duong.docx` (31 trang) — sinh lại được bằng `gen_testcase.py` /
  `gen_srs.py` / `gen_hdsd.py`. Chờ user chốt 2 điểm: xuất Excel + in + xem danh sách hiện KHÔNG
  gắn quyền, và xuất Excel không áp bộ lọc màn hình (giữ nguyên như ERP).
  Spec: docs/superpowers/specs/gop-db/2026-08-04-customer-care-services-catalog-design.md | Ledger: .plans/gop-db/customer-care-services-catalog/sdd-progress.md

- bo-sung-menu-phan-he → @junfoke (Phase 11: @khoipv) → .plans/gop-db/bo-sung-menu-phan-he/plan.md
  Trạng thái: **CODE DONE + KIỂM THỬ TỰ ĐỘNG PASS** (Phase 0-9: 2026-08-03; Phase 11 dọn nhãn menu
  Danh mục chung: 2026-08-12; Phase 13 gán link nhóm `Yêu cầu` phân hệ Bán hàng: 2026-09-22).
  Khai 355 mục menu trên 14 phân hệ, chỉ đụng `hrm-client`.
  ⚠️ Bug đã phát hiện, CHƯA SỬA (không thuộc feature): mục "Khách hàng" khai TRÙNG ở `master-data.js`
  và `sale.js` → `/assign/customers` luôn ra sidebar Danh mục chung.
  ➕ **Redmine #11408 (22/09/2026)**: mục cấp 1 ĐI THẲNG ("Ngân hàng", "Ngân hàng câu hỏi khảo sát") không vào được
  Gần đây / Yêu thích — `allScreens` của rail và màn Tổng quan chỉ dựng từ `groups`, bỏ qua `navLinks`.
  Đã sửa + verify: `hrm-client` **4e972236c** (chưa push).
  Bước tiếp: Phase 10 — verify trình duyệt thật.
  Chi tiết + gotcha: plan.md | Spec: docs/superpowers/specs/gop-db/2026-08-01-bo-sung-menu-phan-he-design.md | Tóm tắt: .plans/gop-db/bo-sung-menu-phan-he/design.md

- customer-care-maintenance-catalogs → @junfoke → .plans/gop-db/customer-care-maintenance-catalogs/plan.md
  Trạng thái: **CODE DONE + VERIFIED (BE)** (2026-08-03). 2 màn ĐẦU TIÊN của phân hệ CSKH: "Cấp dịch vụ
  bảo dưỡng" + "Danh mục ghi chú kiểm tra bảo dưỡng", quyền 1115-1118.
  Còn nợ: `ErpPermissionHelper` + `Modules/Assign` vẫn qua `mysql2`.
  Bước tiếp: user verify `/customer-care/levels` + `/customer-care/note-maintenances`.
  Chi tiết + gotcha: plan.md | Spec: docs/superpowers/specs/gop-db/2026-08-03-customer-care-maintenance-catalogs-design.md | Tóm tắt: .plans/gop-db/customer-care-maintenance-catalogs/design.md

- finance-currency-catalog → @junfoke → .plans/gop-db/finance-currency-catalog/plan.md
  Trạng thái: **CODE DONE + VERIFIED (BE + cron)** (2026-08-03) — màn thứ 3 của phân hệ Tài chính.
  Kèm chuyển cron tỷ giá sang HRM (`finance:update-exchange-rate`, 03:00) và đã tắt lịch bên ERP.
  ⚠️ Trước khi lên thật: `hrm-api/.env` chưa cấu hình mail nên `emailOutputTo` chưa gửi được.
  Bước tiếp: user verify bằng mắt `/finance/currencies`.
  Chi tiết + gotcha: plan.md | Spec: docs/superpowers/specs/gop-db/2026-08-03-finance-currency-catalog-design.md | Tóm tắt: .plans/gop-db/finance-currency-catalog/design.md

- finance-account-catalog → @junfoke → .plans/gop-db/finance-account-catalog/plan.md
  Trạng thái: **PHASE 1-10 CODE DONE + VERIFIED** (2026-09-04; Phase 10 đưa form Tạo/Sửa về bố cục
  ERP — redmine 11300) — 2 màn "Danh mục tài khoản" +
  "Danh mục loại tài khoản"; màn đầu tiên của phân hệ Tài chính nên dựng luôn khung `Modules/Finance`.
  Bước tiếp: Phase 7 đối chiếu 2 cổng (cần bật ERP local) + tạo 2 file mẫu Excel trong `hrm-client/static/`.
  Chi tiết + gotcha: plan.md | Spec: docs/superpowers/specs/gop-db/2026-07-30-finance-account-catalog-design.md | Tóm tắt: .plans/gop-db/finance-account-catalog/design.md

- tach-phan-he-erp-hrm → @cuong61n → .plans/gop-db/tach-phan-he-erp-hrm/plan.md
  Trạng thái: **XONG GIAI ĐOẠN 1 (khung phân hệ + menu)** (2026-07-30), đã test thật 9 màn trên dev.
  Quy hoạch lại 24 phân hệ / 5 nhóm theo Sơ đồ tổng thể v1.6; dựng base 17 phân hệ mới.
  Bước tiếp: user test 17 màn edit/detail. Giai đoạn 2 = `chuyen-code-phan-he`.
  Chi tiết + gotcha: plan.md | Spec: docs/superpowers/specs/gop-db/2026-07-30-tach-phan-he-erp-hrm-design.md | Tóm tắt: .plans/gop-db/tach-phan-he-erp-hrm/design.md
- 06/12/2026 Họp trực tuyến: ĐÃ PUSH thêm GĐ5a bảng trắng + ghi âm chỉ lưu/gửi chuyển chữ tay (api d9cc71458 · client a5e417a51 · app d8a21a87). Chưa merge. Đọc meeting-online/plan.md mục Checkpoint 06/12.

- 09/12/2026 HĐ In biên bản giao nhận - bàn giao từ danh sách (giống ERP) → @nguyentrancu97 → .plans/gop-db/hd-in-bien-ban-giao-nhan-tu-danh-sach/plan.md — ✓push gop_db 09/12 (api 813b8a86c, client 5600d63f7)
  Trạng thái: xong, đã push gop_db.
- 09/12/2026 HĐ Hủy duyệt khi chưa phát sinh chứng từ — mọi loại HĐ, theo ERP → @nguyentrancu97 → .plans/gop-db/huy-duyet-hop-dong-theo-erp/plan.md — ✓push gop_db 09/12 (api 1ef52fb79, client a5a2815da)
