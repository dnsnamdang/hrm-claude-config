# Báo cáo fix: dưới giá net PLBS HĐNT (ĐMGG hiện hành) + tab in duyệt PLBS bán 422

## Fix 1 — hrm-api (XONG, commit 1c2f2a37d)
- `ContractService::principleUnderNetCodes` đọc ĐMGG HIỆN HÀNH qua `loadProductMasterPriceContext` (ProductPriceReader::pricesByUnit,
  ĐVT + `contract.price_type_id` (mặc định 1) + công ty HĐ), nạp lô cả HĐ (không N+1). Thiếu ĐVT/dòng giá/không gắn hàng ERP ⇒ 0 (như ERP `?? 0`).
  Giá niêm yết giữ `quoted_price` như cũ. Docblock cập nhật.
- Test: trait mới `Modules/Assign/Tests/Feature/Concerns/SetsCurrentSaleMaxPercent.php` (chọn 1 ĐVT thật có dòng giá + giá vốn công ty 1,
  UPDATE sale_max_percent trong transaction). PrincipleContractApproveTest: sửa ca under_net + ca mới snapshot≠hiện hành.
  PrincipleAnnexApproveTest: fixture plbs() gắn ĐVT thật (trước đây erp_product_id=null + snapshot 10) + ca mới.
- PHPUnit: `--filter Principle Modules/Assign/Tests/Feature` OK (168 tests, 1059 assertions). `--filter Annex Modules/Assign/Tests` OK (144 tests, 1356 assertions).
- Lưu ý hành vi: dòng không gắn hàng ERP giờ coi ĐMGG = 0 (net = giá niêm yết) — trước đây lấy bản chụp.

## Fix 2 — hrm-client (XONG, commit 4290e1939)
- Thêm `isContractAnnex(type)` ở `utils/contract-link.js` (khớp BE Contract::isAnnex: khác 1 và 4); support-accounting.vue loadPrint
  gửi mode annex cho mọi phụ lục. Màn chỉ có 1 lối gọi print-data (diff modal / legal notes không gọi print-data).
- Playwright (script tay, chặn mọi lệnh ghi) trên PLBS bán thật đang Chờ duyệt id 60440 `HĐ_PL40_E2E_SUP_PLBS3` (sẵn có, không tạo dữ liệu):
  TRƯỚC: print-data?mode=contract 422, 0 tờ, hiện "Phụ lục in theo mẫu phụ lục (chế độ annex)."
  SAU: print-data?mode=annex 200, 2 tờ .pagedjs_page, không lỗi.
- Ghi chú: tab vẫn ghi "Bản in hợp đồng" với PLBS bán (nhãn chỉ đổi cho PLBS HĐNT) — chưa đổi, ngoài phạm vi.
- E2E: thêm ca PR9 vào HRM/e2e/tests/assign/contract-annexes-print.spec.ts (màn Duyệt PLBS bán Chờ duyệt: mode annex, 200, có tờ in, 0 lệnh ghi).
- contract-annexes-print: PR3 + PR4 fail "route.fetch: Timeout 15000ms" (danh sách phụ lục / chờ duyệt) — API :8061 là 1 tiến trình php
  đơn luồng, curl riêng 2.7–4.2s, khi trang bắn loạt request thì xếp hàng >15s; 2 màn này không đụng code sửa. Bỏ PR3/PR4: 7 passed (có PR9); chạy riêng PR3+PR4: 2 passed ⇒ lỗi do tải server, không phải hồi quy.
- Các spec khác: principle-contract-annexes 10 passed · contract-annexes-tab 8 · list 10 · decrease 11 · supplement 9 (0 failed / 0 did not run).
- Spec e2e (HRM/e2e) không nằm trong git — sửa trực tiếp, không commit.
