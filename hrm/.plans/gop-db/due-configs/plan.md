# Plan — Cấu hình chặn luồng hàng quá hạn (@khoipv)

## Phase 1 — Port màn
### BE (`hrm-api`)
- [x] Quyền 1706 `Cấu hình chặn luồng hàng quá hạn` (type 10) vào `PermissionsTableSeeder` + insert DB local (chưa gán vai trò nào)
- [x] `Modules/Finance/Services/DueConfigService.php` (show: mục theo tab + công ty `status=1` + mục đang tích; update: diff từng công ty, ghi pivot, ghi log)
- [x] `Modules/Finance/Http/Controllers/V1/DueConfigController.php` + route `GET/PUT /v1/finance/due-configs` (checkPermission)
- [x] Đăng ký `CatalogHistoryService::TABLES['company_due_configs']` + nhãn nhóm trong `rowItemLabel()` (thuần thêm)
- [x] Migration dữ liệu `2026_10_13_000001_move_due_config_histories_to_catalog_histories` — đã chạy local: 204 dòng ERP → 212 log, đọc ngược đủ 922 thay đổi
- [x] Smoke test API qua HTTP kernel: không quyền 403 (GET/PUT); có quyền GET 200 (3 nhóm/21 mục, 31 mục, 5 công ty); PUT đổi → 200 + log đúng (+/−); PUT y nguyên → không log; công ty lạ / đã ngừng → 422; payload rỗng → 422; hoàn tác cấu hình công ty 3 về nguyên trạng. Đã xoá 2 log test (id 953, 954) + gỡ quyền tạm.
### FE (`hrm-client`)
- [x] `pages/admin/due-configs/index.vue` — V2BaseFormSection + 2 tầng V2BaseTabNavigation + V2BaseCheckbox + V2Footer (Lưu) + SystemInfoSection theo công ty; unsavedChangesMixin
- [x] Menu `components/subsystem-menu/admin.js` dưới "Hệ số công nghệ theo nhóm hàng hóa", `isShow` theo quyền mới
- [x] Compile FE (vue-template-compiler + babel): OK
- [ ] User gán quyền 1706 cho vai trò rồi mở trình duyệt kiểm (CHƯA bấm thật)

### Checkpoint — 2026-10-13
Vừa hoàn thành: BE + FE + migration lịch sử, smoke test API pass, compile FE pass. Đã push develop (api de0a3a485, client 03d265cd9).
Đang làm dở: không.
Bước tiếp theo: admin gán quyền "Cấu hình chặn luồng hàng quá hạn" → mở `/admin/due-configs` kiểm tích/bỏ tích, Lưu, lịch sử từng công ty, cảnh báo chưa lưu.
Blocked:


## Dời menu sang Bán hàng (15/10)
- [x] Gỡ mục khỏi `components/subsystem-menu/admin.js`, thêm vào `sale-hub.js` › Quy chế - Thiết lập › Thiết lập (route giữ `/admin/...`)
- [ ] User mở trình duyệt kiểm sidebar Bán hàng

## Redmine #11709 (17/10)
- [x] Bug 1: tiêu đề "Chi tiết chặn" thêm `(*)` đỏ như ERP (`edit.blade.php:35`) + bỏ khoảng trống trên khối (padding-top 8px của trang)
- [x] Bug 2 (user chốt "làm như ERP"): màn YC nhập hàng HRM trước đây KHÔNG có chặn hàng quá hạn nào. Port ERP `checkDueConfigs` trên productImportRequest.create/store/update:
  - BE `DueConfigBlockService::importRequestBlockedReason()` (hàm mới) + middleware mới `CheckProductImportRequestDueConfig` gắn vào POST/PUT + `GET /product-import-requests/create-check` (:create)
  - Đúng ERP: mở màn tạo chỉ chặn nhóm hàng giữ + nhập thẳng; lưu loại 3 (mượn trả lại) được miễn nhóm hàng mượn; bỏ tích thì không chặn
  - FE `ProductImportRequestForm` màn tạo gọi create-check, 423 -> toast cảnh báo + về danh sách; lưu bị 423 dùng toast có sẵn
- [x] Smoke test HTTP: emp 27 (hàng giữ QH, cty 1) create-check/lưu -> 423 "Có hàng giữ quá hạn!"; emp 590 (hàng mượn QH) create-check 200, lưu loại 1 -> 423, loại 3 -> lọt qua tới validate 422 (không ghi gì)
- [x] Khớp ERP nhóm hàng nhập thẳng khi công ty chưa khai `overdue_date_export_direct` (user duyệt sửa hàm chung 17/10): `hasOverdue(..., $self)` — tab 1 (chặn chính người lập, ERP middleware `CheckDueConfigs`) coi mọi dòng còn tồn là quá hạn; tab 2 (chặn TP duyệt, ERP `isManagerBlocked` có `> 0`) giữ không tính. Hiện cty 5/6/7 (null) chưa tích cấu hình + không có dòng tồn nên chưa ảnh hưởng thực tế
- [ ] User mở trình duyệt kiểm (chưa bấm thật)

### Checkpoint — 2026-10-17
Vừa hoàn thành: #11709 bug 1 (tiêu đề (*) + bỏ khoảng trống trên khối) + bug 2 (chặn hàng quá hạn ở YC nhập hàng như ERP).
Đang làm dở: không.
Bước tiếp theo: user kiểm trên trình duyệt `/admin/due-configs` và `/finance/product-import-requests/create`.
Blocked:

## Redmine #11722 (17/10) — "chưa chặn luồng bên HRM"
- [x] YC nhập hàng: đã chặn lập ở #11709 (ảnh tester chụp trước khi sửa). Local không tái hiện được (NV 787 không còn hàng quá hạn trên DB local)
- [x] Rà toàn bộ: 11 thao tác đã port mà chưa chặn (xem báo cáo chat 17/10) + lỗi tên `Duyệt kết quả công tác trên HRM)` dư `)` ở Assign/Routes/api.php:1220
- [x] Chờ user chốt phạm vi sửa → 20/10 user chốt: sửa CẢ tab 1 + tab 2 như ERP, code ngay trên nhánh hiện tại `feat/chuyen-doi-hang-hoa`

## Redmine #11722 phản hồi (20/10) — gắn chặn cho mọi thao tác ERP có `checkDueConfigs(Manager)`
Tester 20/10: tích "Hàng giữ quá hạn › Lập YC nhập hàng", tạo YC nhập hàng vẫn lọt + "check luôn các phần khác".
Local: NV 265 (Lại Văn Hiệp, cty 4, 63 dòng giữ quá hạn) create-check/lưu → 423 đúng. Phần còn lại chưa gắn chặn.
### BE
- [x] Service: tab 1 xét nhóm theo thứ tự cố định ERP (giữ → mượn → nhập thẳng); nhóm hàng mượn tab 1 join `warehouse_export_requests` + `warehouses` như ERP `CheckDueConfigs`
- [x] Service: `exportRequestBlockedReason()` — ngoại lệ ERP của YC xuất hàng (mọi hàng trong phiếu đều là hàng mình đang giữ quá hạn, hoặc xuất thẳng → cho qua)
- [x] Service: `createBlockedReason()` cho màn TẠO (YC nhập hàng giữ ngoại lệ cũ; YC xuất hàng ERP không chặn mở màn)
- [x] Endpoint chung `GET /v1/finance/due-configs/create-check?action=...` (không gate quyền)
- [x] Gắn tab 1: báo giá (store/update/create-and-submit/create-from-bom), báo giá DV BH-SC (wr-quotations store/update), hợp đồng (store/update), HĐ DV BH-SC (store/update), YC xuất hàng (store/update + từ HĐ), hàng hoá (store/take/update/admin-data/destroy), duyệt hàng tạm (tempSave/approve/reject), gia hạn + điều chuyển hàng giữ (store/update)
- [x] Gắn tab 2: duyệt YC nhập hàng (3 cấp), gia hạn/điều chuyển hàng giữ approve, hợp đồng bán approve, đề nghị thanh toán (store/update/approve như ERP), xuất bán hàng mượn manager-approve
- [x] Sửa tên `Duyệt kết quả công tác trên HRM)` dư `)` ở Assign/Routes/api.php (assign_business update)
- [x] Smoke test HTTP kernel: NV 265 bị 423 ở từng nhóm route; NV không quá hạn lọt qua
### FE
- [x] Helper/mixin gọi create-check khi mở màn tạo (+ màn sửa hàng hoá / hàng tạm như ERP) → 423 toast + quay về danh sách
- [x] Gắn vào: báo giá, báo giá DV, hợp đồng, HĐ DV, hàng hoá (tạo/sửa), hàng tạm, gia hạn + điều chuyển hàng giữ
- [x] Kiểm form lưu / nút duyệt có hiện message 423 của BE (đều đọc `response.data.message`)
- [x] Compile FE
- [ ] User mở trình duyệt kiểm (CHƯA bấm thật) + đẩy lên dev cho tester

Ghi chú khác ERP / chưa port (không gắn được vì HRM chưa có màn): YC xuất hàng TP duyệt + switchBoardOfManager, YCNH switchBoardManager,
phụ lục HĐ / HĐ nguyên tắc, HĐ mua, YC đặt hàng, lắp đặt bàn giao, giá VC quốc tế, product.copy/restore/deleted.
Super Admin: HRM bỏ qua theo role 18 (`Super admin`, guard api); ERP bỏ qua role `Super Admin` (guard web, id 100002 trên DB gộp) — chưa đổi.

### Checkpoint — 2026-10-20
Vừa hoàn thành: #11722 phản hồi — gắn chặn hàng quá hạn cho toàn bộ route ERP có `checkDueConfigs(Manager)` đã port sang HRM (tab 1 + tab 2) + chặn mở màn tạo ở FE. Smoke HTTP: NV 265 → 423 ở báo giá (4 lối), HĐ, báo giá DV, HĐ DV, YC xuất hàng, create-check; xuất thẳng / xuất đúng hàng đang giữ → lọt; NV 222 (không quá hạn) → 200; TP 233 duyệt gia hạn hàng giữ → 423. Compile FE 10 file OK.
Đang làm dở: không. Đã commit + push nhánh `feat/chuyen-doi-hang-hoa` (api afb74a09d, client bb913e1c8) — chưa vào develop/gop_db.
Bước tiếp theo: user kiểm trình duyệt bằng tài khoản người còn hàng giữ quá hạn (vd Lại Văn Hiệp) → commit/đẩy dev → trả lời tester.
Blocked:

## Redmine #11722 — user báo "vẫn chưa được" (06/11)
Tester trả Phản hồi 21/10 KHÔNG ghi chú. Kiểm lại, chưa sửa code:
- [x] Dev đã có bản fix: `GET /api/v1/finance/product-import-requests/create-check` + `/due-configs/create-check` trên hrm-crm.eteksofts.com trả 200 (DNS Admin)
- [x] Cấu hình dev: cty 4 (TÂN PHÁT SÀI GÒN) đã tích mục 10 "Hàng giữ quá hạn › Lập YC nhập hàng" (cty 1/2/3/8 cũng tích)
- [x] Dữ liệu dev: Lại Văn Hiệp (cty 4) còn 111 dòng giữ hết hạn → đăng nhập Hiệp phải bị chặn; role Hiệp [100007, 42], không phải Super admin
- [x] Tài khoản tester Trịnh Thị Lợi (emp 787, cty 1): 0 dòng hàng giữ quá hạn + có role 100002 (Super Admin bên ERP) → HRM/ERP đều KHÔNG chặn tài khoản này, đúng logic "chặn theo người lập"
- [x] Lượt 2 (06/11, user nhắc "vẫn chưa được"): đối chiếu lại ERP `CheckDueConfigs` — chỉ chặn theo NGƯỜI LẬP (prepick_details.employee_id = user, borrow per.created_by = user, nhập thẳng employee_id = user) + bỏ qua `Super Admin`; KHÔNG có kiểm tra theo mặt hàng ở controller/form YCNH ERP. HRM: POST/PUT/create-check YCNH đều gắn `CheckProductImportRequestDueConfig`; 3 lối tự sinh YCNH (ProductExportService ×2, ProductImportService) là hệ thống sinh, ERP cũng không chặn. Commit fix (api afb74a09d, client bb913e1c8) đã nằm trong origin/develop. Ca của tester (Lợi lập YCNH với mặt hàng Hiệp giữ quá hạn) → ERP cũng không chặn → không phải lỗi; soạn phản hồi Redmine, không sửa code
- [x] Test trình duyệt (có giao diện) trên dev-hrm.eteksofts.com bằng tài khoản tester `loitt.qttt@tanphat.com` (06/11): emp 787, cty 1, role "Super admin (DNS DÙNG)", 0 dòng hàng giữ hết hạn (toàn hệ thống 764 dòng hết hạn của người khác). `/admin/due-configs` → 404 (không có quyền); YC nhập hàng (danh sách + /create) → `/feature-unavailable?reason=hidden` (mục "sale::Yêu cầu::Hàng hóa::YC nhập hàng" + "finance::Nhập hàng" đang ẩn ở Cài đặt phân hệ); API create-check YCNH + báo giá → 200 (không chặn) — đúng logic. Ảnh: scratchpad pw/L*.png
- [x] User yêu cầu "dùng tk admin cấp quyền" (06/11) — DNS Admin trên dev-hrm: (1) Cài đặt phân hệ › thêm Lợi (787) vào "Nhân sự xem đầy đủ"; (2) vai trò 18 "Super admin (DNS DÙNG)" thêm quyền 1706 ở cty 8 (cty 1 đã có sẵn; phiên Lợi đứng cty 8). Test lại trình duyệt có giao diện: Lợi vào được /admin/due-configs + danh sách/tạo YCNH; create-check 200, KHÔNG chặn — vì Lợi là role 18 (bỏ qua mọi chặn, ERP cũng bỏ qua "Super Admin") + 0 dòng giữ quá hạn. Muốn thấy chặn phải dùng tài khoản đang giữ hàng quá hạn, không phải Super admin (vd Lại Văn Hiệp)
- [x] User "cấp quyền khác super admin cho Lợi" (06/11): dev — vai trò Lợi (787) [100002 Super Admin_ERP, 18 Super admin (DNS DÙNG)] → [100007 Nhân viên kinh doanh]. Bản sao lưu vai trò cũ: scratchpad pw/loi_roles_backup.json (departments [50,51], quản lý phòng ban cty 1)
- [x] User "làm 1 cái hàng quá hạn" — chọn tạo trên dev hạn 07/11 (BE bắt hạn giữ phải là ngày tương lai ở cả YC lẫn phiếu): Lợi lập PYCXG-02743 (id 2743, Xuất giữ khác, KH 34, 1 Cái 2Q-INOX300 / product 38213) → admin duyệt (→ Chờ KT) → admin lập + duyệt PXG-02746 (id 2746) hạn giữ 2026-11-07 → lô hàng giữ 1 cái đứng tên Lợi
- [ ] 08/11: đăng nhập Lợi → Tạo YC nhập hàng phải báo "Có hàng giữ quá hạn!" (cty 1 đã tích mục "Hàng giữ quá hạn › Lập YC nhập hàng")
- [ ] Sau test: trả vai trò Lợi [100002, 18]; xử lý lô test (huỷ hàng giữ PXG-02746) — hỏi user trước
- [ ] Chờ tester/user xác nhận: test bằng tài khoản nào, môi trường nào, màn/luồng nào còn lọt (nếu muốn chặn theo MẶT HÀNG thì là nghiệp vụ mới, khác ERP)

### Checkpoint — 2026-11-06
Vừa hoàn thành: kiểm lại #11722 trên dev — code đã deploy, cấu hình + dữ liệu đủ điều kiện chặn với tài khoản Hiệp.
Đang làm dở: không.
Bước tiếp theo: hỏi tester tài khoản/bước tái hiện cụ thể; không sửa code khi chưa có ca lọt thật.
Blocked: thiếu thông tin tái hiện (tester không ghi chú 21/10).

## 10/12 — DNS Admin bấm "Tạo báo giá" từ PCCTT TPE.PCCTT.2026012743 (dev) báo "Có hàng mượn quá hạn!" (@khoipv)
- [x] Kiểm tra: chặn đúng luật (tab 1, nhóm "Hàng mượn quá hạn" › Lập báo giá; ERP cũng chặn `WarrantyRepairServiceQuotations.create/store/update`). Chặn theo NGƯỜI BẤM, không theo phiếu
- [x] Gây chặn trên dev: TPE.PYCXH.2026044476 (DNS Admin, xuất mượn, hạn trả 09/12, đã xuất 2 / trả 1 giá để phụ tùng 2Q-GIADEPHUTUNG). TPE.PYCXH.2026044475 (gioăng AH-WTP-KZ-1A, hạn 10/12, chưa trả) sẽ chặn từ 11/12
- [x] Ghi nhận: comment `CheckDueConfig` "Super Admin bỏ qua" lệch code (code không bỏ qua; ERP tab 1 cũng không) — chưa sửa
- [x] Ghi nhận: chặn mở màn tạo chỉ toast "Có hàng mượn quá hạn!", không liệt kê phiếu mượn nào (popup OverdueEmployeesModal chỉ bắt 403 + là popup tab 2)
- [x] Seeder `Modules/Finance/Database/Seeders/BorrowReturnImportSeeder.php` — trả hàng mượn qua ĐỦ chuỗi bằng HTTP kernel (đúng endpoint FE gọi): YCNH loại 3 (người mượn) → ĐNNK (kế toán kho) → Phiếu nhập kho: lưu + xếp hàng + Lưu và nhập (thủ kho, kèm biên bản PDF) → Phiếu nhập hàng Đã hoàn thành (kế toán kho) ⇒ cộng `borrow_returned_qty`. Mặc định DRY-RUN (rollback)
- [x] Verify local dry-run (fixture quyền tạm + thủ kho tạm trong transaction ngoài): PYCXH-35542 → PYCNH → PDNNK → PNK → PNH, borrow_returned 1/1, borrow_status 3; 2 phiếu (35518+35542) OK; thiếu quyền → báo rõ + rollback; đếm 4 bảng trước/sau không đổi. PDF biên bản dompdf tiếng Việt OK. CHƯA chạy nhánh ghi thật (upload S3 + thông báo thật)
- [ ] Chạy trên dev cho DNS Admin (44476 + 44475) — cần deploy + chạy artisan trên server dev

### Checkpoint — 2026-12-10
Vừa hoàn thành: seeder BorrowReturnImportSeeder (trả hàng mượn qua đủ 4 chứng từ bằng HTTP kernel), verify dry-run local.
Đang làm dở: không.
Bước tiếp theo: deploy gop_db lên dev → trên server dev chạy dry-run (`php artisan db:seed --class=...BorrowReturnImportSeeder`) xem chọn đúng kế toán kho/thủ kho kho SG → `BORROW_RETURN_COMMIT=1` → kiểm DNS Admin tạo báo giá được.
Blocked: (đã commit + push gop_db 10/12, commit 26634e28e) ; local cần `composer dump-autoload` mới thấy helper consignmentWarehouseIds() (API kho kế toán 500 ở local, dev không bị).

#### 10/12 — Chạy seeder trên dev báo "Không còn hàng nào trả được"
- [x] Điều tra: dòng phiếu mượn 44475/44476 có `unit_coefficient` NULL → API nguồn `dataForBorrowReturn` chia ra qty NULL (màn lập YCNH loại 3 tay cũng dính)
- [x] Sửa seeder (cách 1, user chốt): hệ số NULL/0 coi = 1, SL còn trả = đã xuất − đã trả; verify local dry-run với hệ số bị null tạm → đủ 4 phiếu, đã trả 1/1 — commit a2435519f
- [ ] Đề xuất (chưa làm, cần hỏi — hàm dùng chung): `dataForBorrowReturn` chia cho `COALESCE(NULLIF(unit_coefficient,0),1)` + tìm chỗ lập PYCXH bỏ trống hệ số

#### 10/12 — Chạy lần 2 trên dev: 44475 xong, 44476 báo "Có hàng hoá đang trả trên yêu cầu khác"
- [x] Điều tra: DNS Admin tự trả 44476 tay lúc 12:00 (PYCNH-15613) — dừng ở "Đã nhập kho", chưa có Phiếu nhập hàng nên chưa cộng đã trả
- [x] Seeder: dò lượt trả dở (pendingChain) → bỏ qua bước đã làm, làm tiếp từ bước thiếu; còn nợ thì chạy thêm chuỗi mới; trạng thái lưng chừng (nháp/chờ cấp trên/PNK chưa Lưu và nhập/đã có PNH) báo rõ để xử lý tay. Verify local: PYCXH-35180 (giống dev) → 12/12, 8/8 Đã trả; PYCXH-35542 chạy mới vẫn OK
- [x] Lần 3 trên dev vẫn "Có hàng hoá đang trả trên yêu cầu khác" dù dev đã có 603b7a45d — 15613 vẫn duy nhất trỏ 44476 (status 8, is_complete 0); local dựng lại (kể cả lot PNK thiếu hệ số) chạy đúng → chưa tái hiện. Thêm in vết chứng từ khi lỗi + giới hạn 'phần còn lại' 1 lần, chờ user chạy dry-run trên dev gửi vết
