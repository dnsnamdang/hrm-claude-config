# Phiếu yêu cầu vận chuyển, bốc xếp — plan

Thiết kế: [`./design.md`](./design.md) · Người phụ trách: @khoipv · Nhánh `develop` (từ `gop_db`)

Khuôn bám: BE `BillAdjustDeptRequest*` + `AdditionAccountingRequestWriteService` (lịch sử + đính kèm);
FE `bill-adjust-dept-requests` (form/chi tiết/footer) + `borrow-extend-requests` (danh sách) +
`wr-information-requests` (xuất Excel `exportListFile`).

## Phase 0 — Khảo sát & chốt hướng ✅ (2026-10-08)

- [x] Đọc ERP: controller, model, StoreRequest, 9 blade, 2 class JS, SearchContractService, SearchRequest
- [x] Menu ERP: 1 chỗ duy nhất (Khởi tạo → Hàng hóa → Vận chuyển - bốc xếp), link trần
- [x] Đo dữ liệu `gop_db`: `delivery_requests` 0 phiếu; `warehouses.stocker_id` rỗng 23/23 kho
- [x] Chốt 4 điểm với user (design.md)

## Phase 1 — BE ✅ (2026-10-08)

- [x] Seeder quyền: 4 quyền xem theo cấp id 1695-1698, type 23
- [x] Entity `DeliveryRequest` + `DeliveryRequestDetail` (scope, canView/Edit/Delete/Approve, generateCode)
- [x] `DeliveryRequestService` (đọc: list, show, meta, popup HĐ, popup YCXH, nạp YCXH, KH, export-rows)
- [x] `DeliveryRequestWriteService` (store/update/destroy/approve/reject/deleteFile + lịch sử)
- [x] `DeliveryRequestAttachmentService` + `DeliveryRequestNotifyService`
- [x] FormRequest store/reject, Resource list/detail, Controller, routes
- [x] Đăng ký `catalog_histories` (`CatalogHistoryService::TABLES`) + `ExportColumnRegistry`
- [x] Smoke test API bằng tinker (HTTP kernel, bọc transaction rollback, chặn notify): nháp → gửi duyệt → từ chối (bắt buộc lý do) → gửi lại → duyệt; 409 khi trạng thái đổi; YCXH `transition_type = 2`; người ngoài không thấy; lịch sử ghi đúng dòng hàng sửa
- [x] Sửa lỗi phát hiện khi test: super admin không thấy phiếu (closure `where` rỗng bị Laravel bỏ)

## Phase 2 — FE ✅ (2026-10-08, chưa mở trình duyệt)

- [x] `pages/finance/delivery-requests/index.vue` (danh sách, lọc, cấu hình cột, xuất Excel, lịch sử)
- [x] `components/DeliveryRequestForm.vue` + `RecordPickerModal` (dùng cho cả popup Hợp đồng lẫn YCXH) + `RejectModal`
- [x] `create.vue` · `_id/edit.vue` · `_id/index.vue`
- [x] Menu `sale-hub.js` → link
- [x] Compile kiểm tra (vue-template-compiler + babel)

## Phase 3 — Tự kiểm

- [x] Grep checklist skill `erp-to-hrm-screen`
- [x] Cập nhật spec + STATUS
- [x] Test Playwright (user yêu cầu 08/10, tài khoản DNS Admin — Super admin): danh sách, validate trống, 2 popup chọn (tìm + chọn), điền từ YCXH (18 dòng), ô số chặn chữ, datepicker gõ tay, Lưu nháp, cảnh báo chưa lưu, Gửi duyệt, Từ chối (bắt buộc lý do), sửa lại + gửi lại, Duyệt (xác nhận), tìm nhanh, lọc Trạng thái, Làm mới, Xuất Excel (logo + 8 cột + khối ký), Lịch sử 2 nơi, Lưu và tiếp tục, Xóa — đều đạt. Đã dọn sạch dữ liệu test (phiếu, lịch sử, thông báo, trả YCXH 35667 về transition_type 3)
- [x] Sửa sau test: ô trống ở màn Chi tiết bỏ placeholder; câu lỗi popup từ chối theo khuôn "Tên trường – Nội dung"
- [x] (user yêu cầu 08/10) Ô chọn Đơn hàng/Hợp đồng + Phiếu YCXH theo khuôn ô "Phiếu xác nhận bảo hành" của `addition-accounting-requests`: ô readonly nền trắng, bấm vào ô mở popup, bỏ nút "Chọn"; popup `size="xl"`. Compile OK — chưa xem được trên trình duyệt (watcher Nuxt dev ngừng nạp file, cần khởi động lại `npm run dev`)
- [ ] Chưa test bằng tài khoản THƯỜNG (thủ kho không phải Super admin, người không quyền) trên giao diện — phần này mới kiểm bằng API
- [ ] Chạy `PermissionsTableSeeder` trên môi trường deploy (local `gop_db` chưa có quyền 1695-1698) rồi admin gán quyền

## Fix bug

- [x] (user yêu cầu 12/10) Khoảng cách giữa các dòng thông tin: `mb-3` → `mb-2` ở các ô trong `DeliveryRequestForm.vue` (khối Thông tin vận chuyển + Bốc xếp)
- [x] (user yêu cầu 12/10) Bố cục khối Thông tin vận chuyển: Người liên hệ - SĐT - Địa điểm giao hàng 1 hàng (4/4/4); Thời gian vận chuyển - Ghi chú 1 hàng (4/8); hàng đầu có Mã phiếu (sửa/chi tiết) thì chia 1/4 (`topColClass`) để các hàng dưới không lệch
- [x] (user yêu cầu 12/10) Màn Chi tiết (`readonly`): mọi ô `col-md-4` (cả hàng đầu lẫn khối Bốc xếp — `topColClass`/`carryColClass`), riêng Ghi chú `col-12`; màn Tạo/Sửa giữ bố cục trên → (user yêu cầu tiếp) màn Sửa cũng y màn Chi tiết (điều kiện `isEdit`, bỏ `topColClass`); chỉ màn Tạo giữ Ghi chú `col-md-8` + Bốc xếp `col-md-3`
- [x] (user báo 12/10) ERP `/admin/delivery_requests` không vào được: phiếu HRM lưu `contractable_type = Modules\Assign\Entities\Contract\Contract` → datatable ERP nổ "Class not found" ở `$record->contractable->link`, 1 phiếu làm hỏng cả danh sách. Sửa ở repo ERP (`D:\laragon\www\erp`, user chọn hướng 1): thêm model `App\Model\Assign\HrmContract` (bảng `hrm_contracts`, `customer()`, `link` → `HRM_URL_FE/assign/contracts/{id}`) + `Relation::morphMap` trong `AppServiceProvider::boot()`. Verify: searchData trả 200, phiếu id 9 ra link HĐ-TEST-DNTT-37
- [x] (user yêu cầu 12/10 "sửa giống bên ERP") Popup chọn Đơn hàng/Hợp đồng: ERP ra 12.640 dòng (10 nguồn — nhánh `type=delivery_request` của `SearchContractService` không có `return` riêng, rơi xuống union mặc định), HRM chỉ 1.390 (hrm_contracts + BH-SC). Sửa HRM ra đủ 10 nguồn ERP + giữ hrm_contracts, lọc y ERP (HĐ bán ERP/BH-SC: hiệu lực + cùng công ty; xử lý hàng thiếu status 5; XN BH hãng 3/5/6; còn lại không lọc; 4 loại HĐ mua khớp thêm mã qua account_details TK 99). Đồng bộ whitelist `contractable_type` (FormRequest) + `contractCode()` (WriteService). Verify: so ERP từng mã tìm (trống/HĐ/TEST/2024/MH/PO) → HRM trừ 6 HĐ bán HRM khớp tuyệt đối (12.640/6.222/16/111/64/217); contractCode ra mã đủ 11 loại, loại lạ bị chặn
- [x] (user yêu cầu 14/10) Popup chọn Phiếu YCXH không cho chọn phiếu trạng thái "Đang tạo" (3) — khác ERP (ERP `[1,2,3,10,11]`): bỏ 3 khỏi `DeliveryRequest::EXPORT_REQUEST_STATUSES` → áp cho cả popup, lấy dữ liệu, lưu, duyệt. Verify tinker: popup 141 phiếu, 0 phiếu Đang tạo (DB có 326); `exportRequestData` phiếu Đang tạo bị chặn; 0 phiếu VC chưa duyệt đang gắn YCXH Đang tạo (không vỡ dữ liệu cũ)
- [x] (Redmine #11696, 15/10) Popup chọn Phiếu YCXH: mã phiếu thành link mở tab mới (`/finance/product-export-requests/{id}`), bấm link không chọn dòng
- [x] (Redmine #11696) Danh sách: Số hợp đồng/đơn hàng có link cả loại HĐ mở sang ERP (`href` của `contractLink`) — trước chỉ dựng link HRM (`to`) nên HĐ ERP ra chữ trơn
- [x] (Redmine #11696) Danh sách thêm cột Ngày cập nhật, Người cập nhật (BE resource `updated_at`/`updater_name`, sort `updatedAt`, xuất Excel)
- [x] (Redmine #11696) Popup Từ chối: nút Hủy thêm icon
- [x] (Redmine #11696) Sửa phiếu + bấm Gửi duyệt: trạng thái tách sang mốc "Thay đổi trạng thái" riêng, không nằm trong "Thay đổi thông tin" (khuôn `AdditionAccountingRequestWriteService::update`)
- [x] (Redmine #11696 phản hồi 16/10) Popup "Chọn đơn hàng/hợp đồng": số HĐ thành link mở tab mới (theo `contractLink` — HĐ HRM mở màn HRM, HĐ ERP mở ERP), bấm link không chọn dòng
- [x] (Redmine #11696 phản hồi 16/10) Form chi tiết: ô Đơn hàng/Hợp đồng có link cả HĐ ERP (`href`) — trước chỉ dựng `to` nên HĐ ERP ra chữ trơn
- [x] (Redmine #11696 phản hồi 16/10) "Vẫn đổi trạng thái trong Thay đổi thông tin": ảnh tester là log 13/10 16:18 — ghi TRƯỚC bản sửa 15/10 (`c603ad3e2`), log cũ giữ nguyên; code hiện tại đã tách mốc

- [x] (Redmine #11852, 26/10) Popup "Chọn đơn hàng/hợp đồng" thêm ô lọc **Loại hợp đồng** (`V2BaseSelectInModal`); BE nhận `contractable_type` (chỉ khoá trong `CONTRACT_SOURCES`), trả kèm `sources`. Verify: tất cả 12.646, lọc HĐ mua dịch vụ 72, loại lạ 0
- [x] (Redmine #11852) Bấm mã PYCXH báo "không có quyền": màn chi tiết YCXH lọc theo 4 quyền "Xem yêu cầu xuất hàng theo …" (`ProductExportRequestController::scopedQuery`), popup thì liệt kê mọi phiếu. Thêm `DeliveryRequest::viewableExportRequestIds()` (chép đúng scopedQuery) → mã YCXH chỉ là link khi mở được, còn lại chữ trơn — áp ở popup (`can_view`), danh sách + form chi tiết (`objectable_can_view`). Verify: DNS Admin local chỉ xem được 1/100 phiếu ở trang đầu popup
- [x] (Redmine #11852) ERP 501 phiếu vs HRM 101: do bỏ trạng thái "Đang tạo" (3) hôm 14/10 → user chốt 26/10 trả lại giống ERP, `EXPORT_REQUEST_STATUSES = [1, 2, 3, 10, 11]` (popup, nạp dữ liệu, lưu, duyệt). Verify local: popup 141 → 467; YCXH Đang tạo 33680 nạp được
- [x] (Redmine #11852) Phiếu YCXH chưa gắn khách hàng: chặn NGAY lúc chọn (`exportRequestData` 422) → báo dưới ô Phiếu YCXH + toast, không điền form. Verify: YCXH 410 bị chặn, 35546 vẫn nạp được
- [x] (Redmine #11852) Khối Bốc xếp màn Sửa 4 ô 1 hàng như màn Tạo (`carryColClass` theo `readonly`); màn Chi tiết giữ 1/3
- [x] (Redmine #11852 phản hồi 26/10) Popup chọn phiếu YCXH ẩn luôn phiếu chưa gắn khách hàng (`searchExportRequests` thêm `customer_id > 0`); chặn ở `exportRequestData` giữ làm lưới an toàn. Verify local: 467 → 249 (218 phiếu không KH), YCXH 410 không còn trong popup
- [x] (Redmine #11852 phản hồi 27/10) "Gắn link tất cả các phiếu": user chốt 29/10 link hết + nới quyền xem màn chi tiết YCXH theo ERP `ProductExportRequest::canView()` (Kế toán kho cùng `company_id` / người tạo / quyền TP hoặc BGĐ duyệt vượt hạn mức công nợ), cộng dồn với 4 quyền theo cấp. Áp cho show + in + xuất DS hàng + biên bản bàn giao. FE popup/danh sách/form luôn là link; bỏ `viewableExportRequestIds`/`can_view`/`objectable_can_view`. Helper `ProductExportRequestController::findViewable()` + `ProductExportRequest::canViewLikeErp()` (bỏ nhánh "TP duyệt hàng mượn" — chưa có trong seeder). Verify local (giả lập quyền qua RequestCache): 0 quyền → 404; Kế toán kho cùng cty 200 / khác cty 404; BGĐ vượt HM 200 cả 2; compile FE OK

- [x] (Redmine #11854, 26/10) Tiêu đề màn Chi tiết + Sửa có tag trạng thái (`buildStatusTitle`, khuôn `product-export-requests/_id`); BE `STATUSES` thêm `color` (hex theo `statusBadgeVariant.js`), detail trả `status_color`. Verify: phiếu Chờ duyệt → `#D97706`
- [x] (Redmine #11854) Tên chuẩn "Chi tiết/Sửa phiếu yêu cầu vận chuyển, bốc xếp: {mã}" — top-menu + tab trình duyệt (`plainTitle`, tab không dính HTML badge)
- [x] (Redmine #11854) Câu lỗi validate theo skill form-validate: bỏ tiền tố tên trường, câu nguyên văn `locales/vi.json` (Bắt buộc phải nhập / Vui lòng nhập tối đa N ký tự. / Vui lòng nhập số nguyên. / Không hợp lệ / Định dạng file không hợp lệ / File quá lớn) — FE form + popup Từ chối, BE StoreRequest/RejectRequest/upload/Service/WriteService. Toast lỗi validate đổi thành câu nhắc chung "Vui lòng kiểm tra lại thông tin đã nhập". Verify: Validator payload rỗng ra đúng câu

### Checkpoint — 2026-10-08
Vừa hoàn thành: BE + FE màn Phiếu yêu cầu vận chuyển, bốc xếp (`/finance/delivery-requests`), smoke test API pass, compile FE pass.
Đang làm dở: không.
Bước tiếp theo: test UI bằng tài khoản thủ kho thường ; chạy seeder quyền 1695-1698 ; review code.
Blocked:

## Tài liệu SRS + HDSD + Testcase theo form Danh mục quốc gia (2026-10-30) @khoipv

Cấu trúc phẳng như `bank-account-catalog/`; nội dung theo skill + `../phieu-theo-form-quoc-gia/CHECKLIST.md`.

- [x] Chụp ảnh trên dev-hrm (DNS Admin) bằng `ycvc_shots/_capture/capture.js` — dev có đủ phiếu 4 trạng thái
      (00006 Đang tạo, 00004 Chờ duyệt, 00003 Đã duyệt 8 mốc lịch sử, 00001 Từ chối). Chỉ mở / Hủy, không ghi dữ liệu
- [x] `gen_srs.py` → `SRS - Phiếu yêu cầu vận chuyển, bốc xếp.docx` (56 trang, 14 chức năng, Phần 5; selfcheck khớp mẫu)
- [x] `gen_hdsd.py` → `HDSD_Phieu yeu cau van chuyen boc xep.docx` (21 trang, 11 phần)
- [x] `gen_testcase.py` → `testcase.xlsx` (69 TC, P0 46%, kiểm thuật ngữ / emoji sạch)
- [ ] User soát → đẩy Drive

### Checkpoint — 2026-10-30 12:00
Vừa hoàn thành: 3 tài liệu SRS / HDSD / testcase màn Phiếu yêu cầu vận chuyển, bốc xếp
Đang làm dở: không
Bước tiếp theo: user soát tài liệu, đẩy Drive
Blocked:

## Check — testcase đối chiếu skill + mẫu Danh mục quốc gia + góp ý tester 07/10 (2026-10-30) @khoipv
- [x] Đạt: khung 9 mục mô tả, Test Summary 2 khối, header 17 cột, dropdown check, font/độ rộng cột, không freeze, không emoji,
      không thuật ngữ code, ô nhiều ý xuống dòng, P0 ≥ 40%
- [x] Lệch (chưa sửa, chờ user): tiêu đề thiếu "- Cập nhật ngày dd/mm/yyyy"; thiếu case theo góp ý tester ý 1 (Lưu và tiếp
      tục khi dữ liệu lỗi), ý 3 (Expected mở màn đủ số dòng/trang + lựa chọn + thứ tự + khuôn dòng tổng), ý 4 (bước "Bấm Tìm
      kiếm nâng cao" ở case lọc ô nâng cao), ý 5 (nhớ bộ lọc trước/sau 10 phút, đổi tài khoản, tab mới), ý 6 (kết hợp tiêu chí
      + độ dài ô tìm nhanh); nhiều case tiền điều kiện "—" (skill bắt có số liệu); thiếu case tham số lạ trên thanh địa chỉ

## Fix — testcase theo chuẩn skill + mẫu Danh mục quốc gia + góp ý tester 07/10 (2026-10-30) @khoipv
- [x] Bộ hàm dùng chung `../phieu-theo-form-quoc-gia/tc_phieu_bosung.py` (case mở màn, nhớ bộ lọc, kết hợp tiêu chí, ô cha–con,
      tham số lạ, chèn bước "Bấm Tìm kiếm nâng cao", điền tiền điều kiện) — hành vi đọc từ code chung (V2BaseDataTable,
      filterStateMixin, V2BaseCompanyDepartmentFilter)
- [x] `gen_testcase.py`: tiêu đề "- Cập nhật ngày 30/10/2026"; đủ 6 ý tester áp dụng được (1, 2, 3, 4, 5, 6); tiền điều kiện
      không còn "—"; số TC 69 → 82; P0 ≥ 40%; kiểm thuật ngữ / emoji / xuống dòng sạch

## Fix — SRS: bảng "Mô tả chi tiết giao diện" mỗi đối tượng 1 hàng (2026-10-30) @khoipv
User báo (ảnh SRS Hạch toán bổ sung): các dòng gộp kiểu "Cột Người tạo / Phòng ban / Người duyệt / Người cập nhật" phải tách.
- [x] Hàm dùng chung `../phieu-theo-form-quoc-gia/srs_split_rows.py` (`split_ui_rows`): tách theo " / ", phần sau tự nhận
      tiền tố Cột/Nút/Ô; mô tả mặc định cho nút chung; chặn còn dòng gộp (assert)
- [x] `gen_srs.py`: gọi `split_ui_rows` trong `fr()` + khai `UI_OVER` (mô tả / phạm vi / giá trị ban đầu riêng cho từng hàng
      sau tách) và `UI_EXPLICIT` (dòng gộp không theo dấu "/")
- [x] Kiểm trên .docx: 0 hàng gộp, 0 hàng trùng, STT liên tục; selfcheck khớp bản mẫu

### Nâng chi tiết SRS theo SRS_MAU (31/10/2026) @khoipv
- [x] Đối chiếu lại code nhánh develop (FE `pages/finance/delivery-requests/**` + component chung: V2BaseDataTable,
      V2BaseSmartFilterPanel, filter/column/export modal, CatalogHistoryModal, AttachmentSection, unsavedChangesMixin;
      BE Controller, StoreRequest/RejectRequest, Service, WriteService, NotifyService, Entity, Resource)
- [x] `gen_srs.py`: viết lại 14 chức năng — Giới thiệu (Mô tả 2–3 câu, Điều kiện ban đầu đánh số, bước "Ghi nhận …
      trong lịch sử của phiếu", thông báo gửi ai, toast nguyên văn, sự kiện phụ Đóng / (x) / click ngoài); bảng giao diện
      mỗi đối tượng 1 hàng (tiêu đề, nút, từng cột + sắp xếp / khóa, ô nhập + phạm vi + lỗi nguyên văn, trạng thái rỗng,
      toast, hộp xác nhận); event Before / During / After (quyền người lập / thủ kho, 409 trạng thái đổi, lỗi 422 nguyên văn)
- [x] Sửa sai lệch bản cũ: Người tạo / Người cập nhật dạng "Họ tên - Mã phòng ban", Người duyệt chỉ họ tên; Xuất Excel
      tích sẵn theo cột đang hiện (không phải tích tất cả); chi tiết ngoài phạm vi → trang không tìm thấy (không toast);
      sắp xếp tăng → giảm; trạng thái YCXH ghi tên (Đã đề nghị, Chờ duyệt, Đang tạo, Đợi TP duyệt, Đợi BGD duyệt)
- [x] Thêm ảnh có sẵn: 10_create, 10b_validate (2.5), 17b_detail_rej (2.10), 15b_reject_err (2.12)
- [x] Phần 4: 9 → 13 BR (thêm nguồn hợp đồng, trường bắt buộc, phiếu đổi trạng thái giữa chừng, lịch sử)
- [x] Sinh lại docx, selfcheck khớp bản mẫu, 115 trang
- Số liệu (metrics.py): trước fn=14 ui=9.6 ev=1.8 evch=429 intro=720, 25 event / 15 thiếu Before / 19 thiếu During /
  0 dòng quyền → sau fn=14 ui=15.6 ev=6.9 evch=2105 intro=1439, 96 event / 0 thiếu Before / 66 thiếu During (đều là
  event chỉ đọc / thao tác giao diện; mọi event ghi dữ liệu đủ 3 cụm) / 6 dòng quyền

### Xuất lại theo checklist Mẫu tài liệu.xlsx (02/11/2026) @khoipv
Checklist tester: `../phieu-theo-form-quoc-gia/checklist_mau_tai_lieu.json` (Testcase 324 dòng, SRS 163 dòng).
- [x] Đối chiếu lại code nhánh develop cho các điểm checklist hỏi (tìm kiếm: hoa/thường, Đ ≠ D, ký tự % _ hiểu đúng
      nghĩa đen, bỏ khoảng trắng; bộ lọc chỉ nhớ khi mở Chi tiết / Sửa, không nhớ số trang, không tách tài khoản; cột
      Hành động kéo được nhưng không ẩn; cấu hình cột lưu máy chủ theo tài khoản; lưu không đổi gì không ghi lịch sử;
      không có trường duy nhất; ô số bỏ ký tự lạ khi gõ; phiếu đã bị xóa → câu lỗi tiếng Anh "Item Not Found!")
- [x] `gen_testcase.py` viết lại: section theo đúng thứ tự + tên nhóm checklist (I Hiển thị … XIII Không duyệt phiếu
      (Từ chối)), rồi XIV Cài đặt bộ lọc, XV Chọn đơn hàng/hợp đồng và phiếu YCXH; khối TC-ROLE giữ đầu file. Mỗi TC khai
      stt checklist nó kiểm (COVER). Sửa TC-ROLE-09 theo code (ngoài phạm vi → trang không tìm thấy, không phải toast),
      Số kiện "1.5" → ô thành "15", câu lỗi file đính kèm nguyên văn. Feature "- Cập nhật ngày 02/11/2026"
- [x] `gen_srs.py` bổ sung: Phần 1 (phạm vi chức năng, mục đích sử dụng dữ liệu, ràng buộc quan trọng; thuật ngữ từng
      trạng thái, trường đặc thù, cấu trúc phân cấp); Phần 2 (cột Tác dụng, dòng Khóa/Import "màn không có", điều kiện
      hiển thị và thao tác); 2.1 (cột mặc định / bắt buộc, sắp xếp, phân trang), 2.2 (kiểu khớp, giới hạn ký tự, ghi nhớ
      bộ lọc), 2.4 (Hành động là cột bắt buộc kéo được, lưu theo tài khoản / trình duyệt khác), 2.5 (trùng dữ liệu, chuẩn
      hóa, Lưu và tiếp tục, đóng màn), 2.8 (trường được / không được sửa, không kiểm trùng, lịch sử), 2.9 (ràng buộc con /
      đang dùng), 2.10 (giữ bộ lọc về trang 1), 2.13 (mọi trang, rỗng không ra file), 2.14 (chưa có lịch sử, giữ trạng
      thái danh sách); Phần 4 thêm BR-14 (duy nhất + chuẩn hóa), BR-15 (cha / con); Phần 5 thêm bảng chi tiết tham chiếu
      6 cột. Sửa lệch code: bộ lọc KHÔNG nhớ khi rời sang màn Tạo mới (bản cũ ghi có)
- [x] `gen_checklist.py` mới → `Đối chiếu checklist.xlsx` (TC_MAP dựng từ COVER + N/A + ghi chú lệch; SRS_MAP khai tay)
- [x] Chạy sạch: SRS selfcheck khớp bản mẫu (121 trang); tc_engine sạch thuật ngữ / emoji / xuống dòng; đối chiếu đủ dòng
- Số liệu: TC 82 → 272 (P0 115 = 42%). Checklist Testcase: 254 dòng có TC / 70 N/A (Khóa/Mở khóa 20 + 10 dòng lẻ,
  Import 37 + 2 dòng lẻ, 1 dòng "bộ lọc màn liên quan"). SRS: 133 dòng có mục / 30 N/A (FR Khóa/Mở khóa 10, FR Import 18,
  xem bản ghi khóa, điều kiện khóa).
- Lệch checklist (ghi theo code): xuất Excel rỗng không ra file; bộ lọc nhớ theo trình duyệt (tài khoản khác thấy lại);
  quay lại từ Chi tiết giữ bộ lọc nhưng về trang 1; phiếu đã bị xóa ở tab khác báo câu tiếng Anh "Item Not Found!"

### Sửa testcase theo góp ý user (02/11/2026) @khoipv
- [x] Bỏ trùng 2 phần phân quyền + Cài đặt bộ lọc ghép vào nhóm Tìm kiếm và lọc (cùng cách đã duyệt ở màn hạch toán bổ sung): 10 case khối phân quyền đầu file → XI (TC_11.001–010, giữ stt checklist từ ROLE_COVER, P0_UP XI dời +10); 6 case Cài đặt bộ lọc từ XIV → II (thêm tiền tố "Cài đặt bộ lọc:"); XV Chọn đơn hàng/hợp đồng thành XIV
- [x] Sinh lại testcase.xlsx + Đối chiếu checklist.xlsx (số dòng có TC không đổi); 272 TC, P0 42%, không trùng mã

### Sửa Phần 5 SRS theo mẫu YC kiểm tra sửa chữa – bảo hành (04/11/2026) @khoipv
- [x] Phần 5 về khuôn: 1 câu dẫn + 1 bảng 4 cột STT | Nhóm (phân hệ) | Màn hình (giải thích trong ngoặc) | Đường dẫn "Phân hệ -> nhóm menu"; bỏ bảng chi tiết / bảng 7 cột / bảng 2. gen_srs thêm ngắt trang trước Mục lục + căn giữa; gen_checklist dòng 161 → N/A (không có Khóa / Mở khóa); sinh lại SRS (selfcheck khớp) + Đối chiếu checklist
- [x] Drive (bản người dùng tải lên 02/11, 0 nhận xét): sửa TRỰC TIẾP trên Google Docs — thay nội dung dưới tiêu đề Phần 5, thêm ngắt trang trước Mục lục + căn giữa (file nào chưa có), file đang khổ ngang chuyển khổ đứng. Tải về kiểm: Phần 1–4 không đổi chữ, số ảnh không đổi

## Redmine #12605 — Phiếu yêu cầu vận chuyển, bốc xếp: Chọn đơn hàng/hợp đồng (10/12/2026) — @khoipv

- [x] 1. Popup "Chọn đơn hàng/hợp đồng": 2 loại chưa có link — Phiếu xử lý hàng thiếu (HRM chưa có màn → mở ERP `/admin/inventory/discrepancy/{id}/show`) và Xác nhận bảo hành hãng (màn HRM `/finance/firm-warranty-confirms/{id}`, chung bảng nên id khớp). Thêm vào bảng route của `utils/contract-link.js` (hàm dùng chung — chỉ thêm 2 dòng map, logic không đổi; các màn khác gặp 2 loại này cũng có link)
- [x] 2. Popup HĐ ERP 14,723 vs HRM 14,730: KHÔNG phải lỗi. Đếm dev theo từng loại: 8 HĐ bán HRM + 5,278 HĐ bán ERP + 1,737 BH-SC + 2,264 đầu kỳ + 680 + 846 + 2,276 + 92 + 1,480 + 5 xử lý hàng thiếu + 65 XN BH hãng = 14,731; bỏ 8 HĐ bán HRM (`hrm_contracts`, ERP không có nguồn này) ra đúng 14,723. Phần chênh = HĐ bán HRM, user chốt giữ từ 12/10. Không trùng mã với HĐ ERP.
- [x] 3. Popup YCXH tổng ERP ≠ HRM: KHÔNG phải lỗi code. ERP `SearchRequest::searchAllBillRequest` chỉ lọc trạng thái [1,2,3,10,11]; HRM thêm `customer_id > 0` (user chốt 26/10, #11852 — phiếu không KH chọn vào cũng không lưu được). Local: 467 (kiểu ERP) = 249 (HRM) + 218 phiếu không KH. Dev HRM 264.
- [x] 4. Dòng nhắc "Kho của phiếu này chưa có thủ kho…" đổi màu đỏ `#dc3545` (`.field-hint` scoped của `DeliveryRequestForm.vue`, chỉ 1 chỗ dùng)
- [x] 5. Địa điểm giao hàng trống dù YCXH 44485 có: cột `product_export_requests.delivery_place` của 44485 = NULL (lập theo HĐ hãng), màn YCXH suy ra từ hợp đồng (`WarehouseExportRequestService::resolveDeliveryPlace`). Thêm `DeliveryRequest::deliveryPlaceOfExportRequest()` gọi lại hàm đó, dùng ở cả nạp từ YCXH (`exportRequestData`) lẫn lúc lưu (`WriteService`). ERP cũng đọc cột thô (ô này bên ERP cũng trống).
- [x] Verify: `php -l` 3 file sạch; tinker local — YCXH 33680 có sẵn cột vẫn ra đúng; dựng thử trong transaction (xoá cột + gắn HĐ hãng có địa điểm) → popup trả địa điểm của HĐ, rollback xong dữ liệu y cũ; `contractLink` 2 loại mới ra đúng `to`/`href`; 2 file FE compile sạch. **Chưa mở trình duyệt.**

### Checkpoint — 2026-12-10
Vừa hoàn thành: Redmine #12605 — link 2 loại chứng từ ở popup HĐ, nhắc thủ kho chữ đỏ, địa điểm giao hàng theo YCXH; mục 2-3 là chênh lệch theo quyết định cũ (không sửa)
Đang làm dở: —
Bước tiếp theo: user mở /finance/delivery-requests/create kiểm popup + chọn YCXH 44485; quyết định có muốn bỏ 2 chênh lệch (HĐ bán HRM / phiếu không KH) để khớp số ERP không
Blocked:
