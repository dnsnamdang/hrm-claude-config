# Plan
Copy pattern từ `pages/finance/warehouse-imports/components/WarehouseImportForm.vue:9-148` (form) và `warehouse-imports/_id/index.vue:17-112` (chi tiết).

- [x] 1. `pxkFormExtrasMixin`: `headTab` + mở tab có lỗi trước khi cuộn
- [x] 2. PXK Lập, Sửa
- [x] 3. PXK Chi tiết
- [x] 4. PXH Lập (Sửa kế thừa)
- [x] 5. PXH Chi tiết (thêm tab Hạch toán)
- [x] 6. Xuất lại BE: `re-export-data` trả bốc xếp, `re-export` nhận + lưu cho phiếu mới
- [x] 7. Xuất lại FE: 3 tab + Bốc xếp
- [x] 8. Kiểm Playwright 7 màn + kiểm lưu bốc xếp ở Xuất lại

### Checkpoint — 2026-12-09
Vừa hoàn thành: cả 8 task. Playwright 7 màn trên local: tab đúng, không lỗi console; PXK Lập/Sửa, Xuất lại, PXH Lập bấm lưu thiếu dữ liệu thì mở đúng tab lỗi. Xuất lại: lưu nháp kèm bốc xếp + 422 khi thiếu khối lượng (gọi controller trong transaction, rollback). `WarehouseExportTripTest` 5/5; `Phase39WarehouseExportStockerEditTest` 17/17 bị skip trên DB local.
Đang làm dở: không
Bước tiếp theo: KHÔNG đẩy bản này. origin/gop_db đã có bản chia tab của dnsnamdang (VoucherInfoTabs.vue) làm đủ 7 màn + bốc xếp Xuất lại. User chốt bỏ 09/12, bản local đã cất vào git stash
Blocked:
