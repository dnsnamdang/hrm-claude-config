# Plan — Báo giá không gắn Dự án TKT (@namdangit)

## Phase 1 — BE
- [x] Migration: quotations.project_id + hrm_contracts.project_id nullable
- [x] QuotationStoreRequest: project_id nullable, customer_id bắt buộc khi không dự án
- [x] Controller prepareStoreData: bỏ gate Sale phụ trách khi không dự án; ensureSaleOfProject → người lập khi không dự án (chốt/hủy chốt/hàng tạm)
- [x] QuotationService::create: nhánh không dự án (snapshot KH từ customers, VNĐ mặc định)
- [x] assertSubmittable: giai đoạn chỉ bắt buộc khi có dự án
- [x] finalize: bỏ kiểm "dự án đã có báo giá trúng thầu" khi không dự án
- [x] copy / updateSalesNote: không dự án ⇒ người lập
- [x] Resource trả cờ can_finalize / can_unfinalize cho báo giá không dự án

## Phase 2 — FE
- [x] Form tạo: bỏ chặn "Vui lòng chọn dự án", chọn KH qua ChooseErpCustomerModal khi không dự án, ẩn Giai đoạn
- [x] Chi tiết + danh sách: nút Chốt báo giá (Trúng thầu) / Hủy chốt cho báo giá không dự án (dùng lại popup chốt)
- [x] Lập hợp đồng chạy với báo giá không dự án

## Phase 2b — Lỗi phát hiện thêm
- [x] BE ContractService: chép dòng báo giá → HĐ lọc theo cột bảng đích (thiếu `internal_note` làm Lập HĐ lỗi 500 ở MỌI báo giá, PROD hrm_contracts = 0 bản ghi)
- [x] FE FinalizeQuotationModal: prop `withoutProject` ẩn câu "Mỗi dự án chỉ có 1 báo giá trúng thầu"

## Phase 3 — Verify
- [x] BE: tinker chạy thông tạo → gửi duyệt → duyệt → chốt → lập HĐ (rollback)
- [x] Test API 53/53 (3 TK: A sale+TP/BGĐ, B, C sale thường): luồng mới 33 case + hồi quy luồng có dự án 20 case
- [x] Test UI Playwright 25/25 (:3002): form tạo/chọn KH/bỏ dự án/lưu, chi tiết chốt-hủy chốt, danh sách, form từ dự án, Quay lại HĐ
- [x] Dọn dữ liệu test + khôi phục DA 161 + mật khẩu TK test
- [x] Test tay Playwright từng bước (13/10 14:00) — sửa thêm 4 lỗi: ô Dự án còn dấu * (không bắt buộc nữa); VNĐ mặc định hiện chậm do chờ cả nhóm danh mục → chỉ chờ danh mục tiền tệ; Địa chỉ KH rỗng khi `address_text` trống → ghép số nhà + phường/xã + tỉnh như danh mục KH; `rows="4"` sai kiểu prop ở popup Hủy chốt

## Phase 4 — Tài liệu
- [x] Sinh SRS màn Báo giá: 12 chức năng, phân quyền, điều kiện ban đầu, bảng công thức/logic giá, xóa, import Excel, duyệt/từ chối, in, xuất Excel và lịch sử.

### Checkpoint — 2026-10-13
Vừa hoàn thành: BE + FE luồng báo giá không gắn dự án (tạo/chọn KH/gửi duyệt/chốt/hủy chốt/lập HĐ), fix Lập HĐ lỗi cột internal_note.
Đang làm dở: không.
Bước tiếp theo: user review → commit; migration 2026_10_13_000001 cần chạy khi deploy.
Blocked:

### Checkpoint — 2026-10-13 14:20
Vừa hoàn thành: commit + push gop_db — hrm-api b61be531f, hrm-client fc94827b6.
Đang làm dở: không.
Bước tiếp theo: deploy dev/prod phải chạy migration 2026_10_13_000001 (không có route mới).
Blocked:

## Phase 4 — Phản hồi tester 14/10/2026 (sheet "Test báo giá" dòng 3, 4)
- [x] BE: chọn Người liên hệ cho báo giá không dự án (customer_contact_id → snapshot tên + SĐT từ customer_contacts), trait ValidatesStandaloneCustomer chặn liên hệ khác KH / đã có Sales khác đăng ký + KH cá nhân đã có người đăng ký (cùng luật ProspectiveProjectRequest)
- [x] BE: update() cho đổi người liên hệ khi còn Đang tạo (báo giá không dự án); lịch sử đã ghi "Người liên hệ", "SĐT liên hệ"
- [x] BE: QuotationResource trả customer_code + customer_contact_name/phone; DetailQuotationResource trả customer_type (báo giá không dự án)
- [x] FE form: ô Người liên hệ (V2BaseSelectRemote, khuôn CustomerBlock: liên hệ của mình + gõ đủ SĐT, 🔒 đã có người đăng ký thì chặn), ẩn với KH cá nhân; màn Sửa hiện đúng liên hệ đang lưu
- [x] FE danh sách: cột Dự án TKT link sang /assign/prospective-projects/{id}/manager; cột Khách hàng "Mã - Tên" + "Người liên hệ: Tên • SĐT" (khuôn danh sách Dự án TKT)
- [x] Test: API 8/8 + 2 case liên hệ bị khoá; Playwright từng bước (tạo, tìm SĐT, sửa, chặn liên hệ khoá, KH cá nhân ẩn ô); dọn dữ liệu test
- [x] Commit + push gop_db 14/10: hrm-api feb3e4cd6, hrm-client b98d50568 (client commit qua worktree tạm, không đụng file pages/decision/* của phiên khác)

## Phase 5 — Tester note thêm 14/10/2026: KH không phải Cá nhân thì Người liên hệ bắt buộc
- [x] BE assertSubmittable: báo giá không dự án + KH khác cá nhân thiếu người liên hệ → chặn Gửi duyệt (kể cả preview/create-and-submit); Lưu nháp vẫn cho trống (skill form-validate: nháp chỉ cần trường định danh)
- [x] FE: dấu * ở "Người liên hệ" + lỗi inline "Vui lòng chọn người liên hệ" trong validateForm (strict = Gửi duyệt)
- [x] Test API 7/7 (nháp qua, gửi duyệt chặn, có liên hệ qua, KH cá nhân qua, có dự án như cũ) + UI lỗi inline cùng lúc với ô khác; dọn dữ liệu
- [ ] Commit + push (chờ user)

## Phase 6 — Thêm nhanh KH / liên hệ trong báo giá độc lập (task Redmine, 03/11/2026) — @cuong61n
- [x] 03/11 Rà gop_db: popup Dịch vụ đã có cột "Tính doanh thu" (CostCatalogPanel, GAP 0308) → không làm lại; "Thêm nhanh" chưa có → làm
- [x] 03/11 FE popup chọn KH (`ChooseErpCustomerModal`): prop `quickAdd` → nút "Thêm nhanh khách hàng" (V2BaseQuickAddButton); bấm → đóng popup, mở `QuickAddCustomerModal`, tạo xong tự chọn KH vừa tạo. Chỉ hiện khi có quyền tạo KH (`assign/customers/my-permissions`). Copy pattern từ `prospective-projects/components/CustomerBlock.vue` + `CustomerInfoSection.vue`
- [x] 03/11 FE ô Người liên hệ (`quotations/_id/edit.vue`): nút "Thêm nhanh liên hệ" + khối nhập Họ tên/Chức vụ/SĐT → "Lưu & chọn" (POST `assign/customers/{id}/contacts`), chỉ khi báo giá không dự án + KH doanh nghiệp (cùng `canPickContact`)
- [ ] Chưa kiểm trên giao diện (chờ user quyết có cần test); chưa commit/push, chưa deploy

## Phase 7 — Task #277 (10/12/2026): Sao chép báo giá báo "chưa chọn người liên hệ" dù đã có — @khoipv
Nguyên nhân: báo giá chỉ lưu TÊN + SĐT liên hệ (không lưu id) ⇒ bản nháp sao chép có `customer_contact_name` nhưng `customer_contact_id` = null. FE hiện tên (id tạm 'current'), lúc Lưu/Gửi duyệt không gửi `customer_contact_id` ⇒ BE `contactSnapshot()` ghi tên = null ⇒ `assertSubmittable` chặn.
- [x] FE `quotations/_id/edit.vue`: tạo từ bản sao, user KHÔNG đổi liên hệ, bản sao đang có tên ⇒ gửi `keep_copied_contact: 1`; initCopyMode reset `contactTouched`
- [x] BE `QuotationStoreRequest` nhận `keep_copied_contact`; `QuotationService::create()` báo giá không dự án + có cờ + cùng KH với báo giá nguồn ⇒ giữ tên + SĐT liên hệ của báo giá nguồn
- [x] Verify: php -l + compile FE + test `inheritCopiedContact` 4 case (giữ / không cờ / đã chọn liên hệ mới / đổi KH) trên dữ liệu tạm, rollback
- [x] 10/12 Check lại theo yêu cầu user: chạy previewSubmit thật (rollback) — câu INSERT: không cờ ⇒ customer_contact_name NULL, có cờ ⇒ giữ tên + SĐT nguồn; dừng ở lỗi thiếu cột delivery_place_id (DB local chưa chạy migration 2026_12_09_100001/100002) nên chưa tới assertSubmittable
- [ ] Hỏi user: liên hệ kế thừa từ bản gốc KHÔNG qua luật khoá "liên hệ đã có Sales khác đăng ký" (trait ValidatesStandaloneCustomer chỉ kiểm khi có customer_contact_id)
- [x] Commit + push gop_db 10/12 16:22 (user tự commit): hrm-api a302230e7, hrm-client c7d0bf187
- [ ] Chưa test trên giao diện; chưa xác nhận đã deploy dev

### Checkpoint — 10/12/2026
Vừa hoàn thành: fix #277 (BE QuotationService::inheritCopiedContact + QuotationStoreRequest; FE edit.vue gửi keep_copied_contact)
Đang làm dở: —
Bước tiếp theo: user mở /assign/quotations/create?copy_from=<id> báo giá có liên hệ → Gửi duyệt; rồi xác nhận deploy dev
Blocked:
