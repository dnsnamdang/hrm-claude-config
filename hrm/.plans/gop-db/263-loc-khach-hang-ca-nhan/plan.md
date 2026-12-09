# #263 — Ô lọc Khách hàng ở màn danh sách không tìm được KH cá nhân

@khoipv · nhánh `gop_db` · task prod: https://hrm.eteksofts.com/assign/issues?open_issue=263

## Nguyên nhân
Ô lọc Khách hàng ở màn Yêu cầu xuất hàng (và các màn kho/tài chính cùng khuôn) gọi
`assign/customers?status=1&all_business=1` = luật POPUP chọn KH của form báo giá: KH tổ chức hiện hết,
nhưng KH CÁ NHÂN vẫn qua lớp phạm vi quyền + ownership B2C (chỉ hiện khi gõ đúng full SĐT) → gõ tên
"NGUYỄN THỊ HOA" ra "Không có dữ liệu" dù danh sách có phiếu của khách đó.
Task ghi rõ: màn danh sách search khách phải hiện ĐỦ khách, không áp luật lọc khách như form tạo báo giá.

## Cách sửa (chỉ FE)
Đổi sang cờ `scope_all=1` (BE đã có, bỏ qua lớp quyền + ownership — chuẩn các màn customer-care / sale
đang dùng), bỏ `status=1` (KH đã khoá vẫn phải lọc được phiếu cũ).

## Tasks
- [x] Verify BE (tinker): cùng tên KH cá nhân — all_business ra 0 dòng, scope_all ra 19; 18 file FE parse OK
- [x] Đọc task prod + ảnh, xác định nguyên nhân (CustomerService::index — all_business vs scope_all)
- [x] Finance (`assign/customers` + all_business → scope_all): product-export-requests, product-exports,
      product-prepick-requests, prepick-transfer-requests, borrow-sells, warehouse-export-requests,
      warehouse-exports, warehouse-prepick-requests, bill-incomes
- [x] Assign (`assign/customers/search` thiếu scope_all → thêm): bom-list, contracts,
      contracts/pending-approval, handover-acceptance-records, quotations, settlement_contract,
      report/customer-registers, report/solution-requests-by-department,
      report/solutions-work-summary-by-department
- [ ] Không đổi: meeting/index (cố ý chỉ KH tổ chức `customer_type=2`)
- [ ] User verify trên trình duyệt

## Lượt 2 — ô tìm KH load chậm (09/12)
- [x] Đo: 9 màn Tài chính/Kho gọi `assign/customers` (COUNT phân trang + CustomerListResource, ~80 query/lần, 1,3–4,4s); API `assign/customers/search` 1 query ~0,6s
- [x] FE 9 màn finance → `assign/customers/search?scope_all=1&q=&limit=20` (khuôn các màn danh sách khác). "nguyễn thị hoa": 1,26s → 0,6s
- [ ] (chờ user OK — hàm dùng chung) CustomerService::searchForSelect2 chỉ select id/code/fullname/short_name, bỏ subquery nhóm KH/người tạo + 6 join: gõ "ng" 2,0s → 0,5s
- [x] Đo prod sau deploy 14:55: API search ~1,0s/lần (nền 0,34s) — chậm ở quét WHERE (EXISTS tên người tạo từng dòng), không phải cột
- [x] FE 18 màn thêm `keyword_scope=code_name` (BE có sẵn, chỉ tìm Mã+Tên; SĐT đủ ≥8 số vẫn tìm được): "nguyễn thị hoa" 0,6s → 0,14s local
