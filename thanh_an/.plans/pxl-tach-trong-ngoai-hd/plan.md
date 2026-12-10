# PXL — Tách Cần cung ứng thành phần Trong HĐ / Ngoài HĐ — Plan

> Người phụ trách: @khoipv · Bắt đầu: 10/12/2026
> Design: [design.md](design.md) · Spec: [docs/superpowers/specs/2026-12-10-pxl-tach-trong-ngoai-hd-design.md](../../docs/superpowers/specs/2026-12-10-pxl-tach-trong-ngoai-hd-design.md)

## Yêu cầu (10/12/2026)
Hàng A: SL còn lại HĐ 10.000, lần này Cần cung ứng 11.000 → người lập phải tách rõ 10.000 phục vụ HĐ + 1.000 ngoài HĐ.
Ma trận nguồn: phần HĐ = Tồn kho / Khách đang vay / Chốt mua thêm; phần Ngoài HĐ = chỉ Tồn kho / Chốt mua thêm (ảnh phác tay của user).
User: "ok bạn cứ sửa đi" (giao tự quyết) → sau đó: "chỗ xuất kho hiện tại mới chỉ đang xuất theo hđ bán, hiện tại bạn cứ sửa màn pxl cung ứng trước cho tôi chỗ bảng hàng hóa đi đã".

## Hỏi đáp
- 10/12/2026 — "1.000 thừa trừ vào HĐ đâu?" → Đính chính: ĐNXK lấy SL còn xuất của dòng PXL = SL Xuất bán trên PXL
  (WarehouseExportRequestService.php:477), không chặn theo SL còn lại HĐ; khi duyệt xuất, addContractExported
  (WarehouseExportService.php:1540) chia vào các dòng HĐ, phần dư DỒN VÀO DÒNG HĐ CUỐI → exported_qty 11.000 > qty 10.000
  (sai số liệu). Lý do cần tách phần ngoài HĐ ra ô riêng (ĐNXK chỉ đọc alloc_ton_ban + alloc_buy_ban).

## Phase 0 — Brainstorming
- [x] Chốt phạm vi + quy tắc nghiệp vụ (user giao tự quyết — xem design.md)
- [x] Viết spec + design
- [x] Lên plan chi tiết BE / FE

## Phase 1 — Bảng hàng hóa PXL (xong code, chờ user test)
### BE
- [x] Migration thêm 8 cột alloc_oton_{ban,xgui,tgui,xvay}, alloc_obuy_{ban,xgui,tgui,xvay} (decimal 15,3, default 0, không khóa ngoại)
- [x] SupplyHandling: MATRIX_CUSTOMER thêm oton/obuy, MATRIX_SOURCE_LABELS, MATRIX_CELLS
- [x] SupplyHandlingService::normalizeMatrix: obuy → alloc_mua; oton → alloc_<pa>
- [x] DetailSupplyHandlingResource trả 8 ô mới
- [x] (tự động) StoreSupplyHandlingRequest validate theo MATRIX_CELLS; Excel export theo matrixOf
### FE
- [x] constants.js: nguồn oton/obuy (outside: true, pool ton/buy), MATRIX_CELLS, deriveLegacyAllocs, matrixRowStats dùng chung pool, helper contractSplit / rowSources / sumByScope
- [x] HandlingGoodsTable.vue: số dòng nguồn theo từng hàng (khối Ngoài HĐ chỉ hiện khi Cần cung ứng > SL còn lại HĐ hoặc đã nhập ô ngoài HĐ), cột "Phạm vi" (Trong HĐ x / Ngoài HĐ y), gridR theo offset, gợi ý placeholder theo phần, lỗi vượt phần
- [x] add.vue: luật chặn L4 — Σ ô Trong HĐ ≤ SL còn lại HĐ; Σ ô Ngoài HĐ ≤ phần ngoài HĐ; cảnh báo vượt HĐ (dòng không đổi) bỏ vì đã tách
- [x] HandlingSummaryTabs.vue: Nhu cầu mua = buy + obuy; Đề nghị xuất kho chỉ tính phần Trong HĐ
- [x] Kiểm cú pháp (php -l, eslint/build nhanh)

### Sửa theo feedback
- [x] Bỏ note đỏ dưới bảng "Có N mặt hàng có Cần cung ứng vượt SL còn lại theo hợp đồng ... Ngoài HĐ" (user yêu cầu 10/12/2026)

### Hỏi đáp 10/12/2026 — sửa Cần cung ứng 12 → 20 (PXL từ đề xuất 115)
- Không được, đúng thiết kế ma trận PXL (spec 2026-10-23, luật L1):
  - FE: ô Cần cung ứng của dòng thuộc đề xuất bị khóa (`HandlingGoodsTable.vue` datDonLocked, :960) = SL đề xuất − SL các PXL khác đã xử lý.
  - FE add.vue overProposalLimit + BE SupplyHandlingService (:699–735): Σ phân bổ quy về hàng gốc theo product_id ≤ còn lại đề xuất,
    áp cả cho hàng cùng mã chọn thêm → không lách bằng "Chọn hàng hóa".
- Chờ user chốt có nới L1 không (vd cho phép vượt, phần vượt bắt buộc vào Ngoài HĐ / cảnh báo thay vì chặn).

## Phase 2 — Luồng sau (chưa làm, chờ user)
- [ ] Xuất kho phần ngoài HĐ (hiện ĐNXK chỉ xuất theo HĐ bán)
- [ ] Mục đích nhập kho của phần mua ngoài HĐ (hiện vẫn "Giữ cho KH (HĐ)" vì đọc alloc_mua)
- [ ] BE chặn vượt phần trong HĐ (hiện chỉ FE chặn)

### Checkpoint — 10/12/2026 (2)
Vừa hoàn thành: Phase 1 — BE (migration đã chạy local riêng bằng --path, entity, normalizeMatrix, resource) + FE (constants, HandlingGoodsTable, add.vue L4, SummaryTabs).
  Kiểm: php -l; biên dịch template/script bằng vue-template-compiler + @babel/parser; chạy thử contractSplit/matrixRowStats/deriveLegacyAllocs (node) và normalizeMatrix (php) với ví dụ 10.000/11.000 — khớp.
Đang làm dở: —
Bước tiếp theo: user test màn PXL loại "Cung ứng cho KH" (hàng có Cần cung ứng > SL còn lại HĐ); sau đó chốt Phase 2.
Blocked:
