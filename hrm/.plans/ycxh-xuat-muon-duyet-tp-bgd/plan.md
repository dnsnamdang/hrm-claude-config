# YCXH loại 3 (Xuất mượn) — thêm bước TP / BGĐ duyệt như ERP (11/12/2026)

Yêu cầu: "Loại xuất mượn - Thiếu logic chuyển duyệt, đang auto lên kế toán luôn — xử lý cho đúng với ERP" (bên HRM).

## Hiện trạng
- HRM: "Lưu và gửi duyệt" loại 3 gửi status 2 (Chờ duyệt) → thẳng Kế toán kho. `canManagerApprove/canBoardOfManagerApprove`
  loại hẳn type 3 ("HRM chưa port"); Definition ApprovalCenter để approvable=false cho type 3 ở bước 1/2.
- Prod: 50179 (41tr, cty1 hạn mức 20tr) đang ở 2 — lẽ ra phải qua TP → BGĐ.
- HRM ghi `product_export_request_details.total_amount = 0` cho phiếu lập trên HRM (mã TPE.PYCXH…), ERP ghi = qty×price.

## ERP (bằng chứng)
- create/edit.blade: type 3 nút "Lưu & Gửi" submit(10) (các loại khác submit(2)). store/update :939-946 báo quyền `finance.hang_muon_truong_phong.approve`.
- show.blade: TP (canManagerApprove type 3: quyền hang_muon_truong_phong + status 10 + phòng phiếu ∈ employee_manage_departments) thấy nút "TP duyệt" (không có "Chuyển BGD duyệt").
  BGĐ (canBoardOfManagerApprove type 3: quyền hang_muon_ban_giam_doc + status 11) thấy "BGD duyệt". "Không duyệt" cho cả 2.
- managerApprove :1421: type 3 + status gửi lên 2 → checkSwitchApprove() (Σ products.total_amount > company.borrow_limit_value, bỏ qua khi phiếu đang 11)
  → vượt: trả "Tổng giá trị hàng mượn vượt quá giới hạn cho phép (X VNĐ), cần chuyển Ban giám đốc duyệt?" type borrow_limit_over_value;
  FE xác nhận → gửi status 11 → phiếu 11 + báo `finance.hang_muon_ban_giam_doc.approve`. Không vượt → 2 + send(). BGĐ duyệt → 2 + send().
- Hạn mức prod: cty 1-4,9 = 20tr, cty 8 = 30tr, cty 5,6,7,10,11 = 0 (mọi phiếu > 0 đều qua BGĐ — y ERP).

## Quyết định
- Tổng tiền tính Σ(qty × price) mọi dòng (đúng công thức FE ERP `total_amount`) — không đọc cột total_amount vì HRM ghi 0.
- Hạn mức đọc theo công ty của phiếu (ERP: công ty đang thao tác của người duyệt; TP/BGĐ cùng công ty phiếu → cùng số; tiền lệ BorrowExtendRequestService::needBoardApprove).
- BE tự đổi "gửi duyệt" (2) của type 3 thành 10 ở store/update (FE không phải đổi payload).

## Tasks
- [x] BE Entity: canManagerApprove / canBoardOfManagerApprove nhánh type 3 (mã quyền mới) + canViewLikeErp + borrowOverLimitMessage()
- [x] BE Catalog: thêm 'hrm' vào platforms 2 mã finance.hang_muon_truong_phong/ban_giam_doc.approve
- [x] BE Controller: rule status cho type 3 nhận 10; store/update đổi 2→10; managerApprove nhánh type 3 (TP: vượt → 409 / xác nhận → 11 + báo BGĐ; không vượt → 2; BGĐ → 2)
- [x] BE Route manager-approve: thêm 2 mã hàng mượn vào checkPermission
- [x] BE OverLimitService notifyManagers/notifyBoard nhánh type 3 theo mã hàng mượn
- [x] ApprovalCenter Definition: type 3 bước 1/2 theo mã hàng mượn, bỏ blocked_reason; chạy approval-inbox:verify
- [x] FE chi tiết: type 3 → nút "TP duyệt" (gọi manager-approve, 409 borrow_limit_over_value → xác nhận → confirmed); ẩn "Chuyển BGĐ duyệt" cho type 3
- [x] FE danh sách: nhãn hành động "TP duyệt" cho type 3
- [x] Test feature BE + kiểm Playwright

## Kết quả kiểm (11/12/2026)
- phpunit: ProductExportBorrowApproveTest 6/6 OK; OverLimitApi, ContractMissingBase, Phase39 ApproveRoute/Deny/DetailExtraView, TotalAmount, HrmKeToanKhoNhomXuat OK.
- ProductExportRequestDefinitionTest: sửa 2 test cũ khẳng định "loại 3 không ai duyệt" theo luồng mới → qua. Còn 2 test lỗi do phiếu 35662 (loại 14, cty 4) của DB local — lỗi này có sẵn trên code gốc (đã stash để đối chứng), không do lần sửa này.
- approval-inbox:verify product_export_request: chỉ lệch 4 cặp ở phiếu 35662, giống hệt khi chạy trên code gốc.
- permission:catalog-sync local OK.
- Playwright (NV 13, phiếu local 39304): chi tiết hiện "TP duyệt" (không còn "Chuyển BGĐ duyệt"); 41tr > 20tr → popup "…vượt quá giới hạn cho phép (20,000,000 VNĐ), cần chuyển Ban giám đốc duyệt?" → Xác nhận → 11 → "BGĐ duyệt" → 2; không vượt → TP duyệt thẳng → 2; danh sách hiện "TP duyệt" + "Không duyệt" như chi tiết. Đã trả dữ liệu phiếu local về như cũ.
- Deploy: chạy permission:catalog-sync (2 mã hàng mượn thêm platform hrm) + approval-inbox:backfill product_export_request.

## Commit / dữ liệu
- [x] Push gop_db 11/12: hrm-api `eb00f7481`, hrm-client `d83a449f3` — CHƯA deploy
- [x] Prod: PYCXH-50167 trả 2 → 10 (để đi đúng luồng TP → BGĐ)
- [ ] Deploy: `php artisan permission:catalog-sync` + `php artisan approval-inbox:backfill product_export_request`; gán 2 mã `finance.hang_muon_truong_phong.approve` / `finance.hang_muon_ban_giam_doc.approve` cho vai trò TP/BGĐ ở /admin/roles. Hạn mức sửa ở HRM /finance/regulation-config tab "Xuất – nhập hàng" (`companies.borrow_limit_value`).

### Checkpoint — 2026-12-11 17:20 (wrap up tự động)
Vừa hoàn thành: luồng TP → BGĐ → KT cho YCXH xuất mượn (loại 3) như ERP; test 6/6, Playwright 10→11→2 và 10→2. api `eb00f7481` + client `d83a449f3`, nhánh `gop_db`, ĐÃ push.
Đang làm dở: không.
Bước tiếp theo: deploy + 2 lệnh artisan + gán quyền như mục trên; 50179 (41tr, đang ở 2) cân nhắc trả về 10 nếu user muốn đi lại luồng.
Blocked: chờ deploy.
