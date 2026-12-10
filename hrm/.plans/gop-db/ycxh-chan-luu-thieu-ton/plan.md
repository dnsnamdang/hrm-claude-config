# Plan — YCXH chặn lưu khi kho không đủ tồn

- [x] Đối chiếu rule ERP (`ProductExportRequestDetail.is_valid`, `can_submit`, `validateProductExportDirect`)
- [x] BE: `StockService::importDirectQty` + nhánh xuất thẳng trong `getCompanyLineStocks`
- [x] BE: `stock-of-products` trả đủ số liệu + nhận `is_export_direct` / `except_pr`
- [x] BE: `assertExportDirectStock` ở createManual / createFromTransfer / updateTransfer / createFromContract / createFromFirmContract / createFromWrServiceContract / updateFromRequest
- [x] FE: util `ycxhStockRule.js`
- [x] FE: `ProductExportRequestForm` — lỗi đỏ theo dòng cho HĐ HRM (20/21), HĐ hãng (14/15), quà KM (22), trả lại, HĐ DV, ĐC chi nhánh (7 xuất thẳng); chặn cả Lưu nháp
- [x] FE: `ManualLinesTable` — lỗi đỏ thay cảnh báo vàng, hỗ trợ xuất thẳng
- [x] e2e `manual-lines.spec.ts` sửa kỳ vọng "vượt tồn chặn lưu"
- [x] BE test: `DraftRulesTest::test_gui_duyet_20_xuat_thang_khong_can_kho` → kỳ vọng 422 `products`; `DownstreamTest` xuất thẳng seed tồn nhập thẳng (`seedImportDirect` trong fixture)
- [x] Playwright MCP: loại 14 HĐ HĐ_TPE_HN_DAU_25_1000_24122025-C — kho PTT (tồn 178/3) hợp lệ; kho SL (tồn 0) đỏ 2 dòng, Lưu nháp không gửi request
- [x] Commit + push gop_db 10/12: api `7dab3f885`, client `5d54be3f9` (e2e `manual-lines.spec.ts` để local — repo e2e không có remote)

### Checkpoint — 10/12/2026 10:30
Vừa hoàn thành: code BE+FE, kiểm Playwright loại 14, chạy lại bộ test `tests/Feature/ProductExportRequest`.
Đang làm dở: —
Bước tiếp theo: user duyệt → commit + push gop_db (api 4 file + 3 test; client 3 file + e2e).
Blocked: Bộ test `tests/Feature/ProductExportRequest` đỏ hàng loạt Ở CẢ BẢN GỐC (423 chặn luồng quá hạn ở DB local, fixture cũ) — so base từng file: không phát sinh fail mới sau khi sửa 2 test trên.

### Checkpoint — 2026-12-10 (wrap up tự động)
Vừa hoàn thành: đã commit + push gop_db (api `7dab3f885`, client `5d54be3f9`) — checkpoint 10:30 phía trên đã cũ.
Đang làm dở: e2e `HRM/e2e/tests/.../manual-lines.spec.ts` sửa ở local, chưa commit vì repo e2e không có remote.
Bước tiếp theo: deploy; chờ user xác nhận lại quyết định "loại 22 làm theo loại 15"; kiểm trình duyệt các loại 20/21/22/7 (mới kiểm loại 14).
Blocked: —
Ghi chú: trong phiên làm, `git stash pop` lỡ áp nhầm stash cũ "xuat-hang-tab-nhu-erp (trung dnsnamdang 09/12)" → đã trả lại 2 file; stash đó vẫn còn trong danh sách stash của hrm-client.
