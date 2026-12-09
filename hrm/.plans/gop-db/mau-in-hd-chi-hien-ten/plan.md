# Ô chọn mẫu in HĐ bán chỉ hiện tên (bỏ mã) — 09/12/2026

Yêu cầu: Bán hàng › Hợp đồng › tab Mẫu in: ô chọn mẫu hiện "MÃ - Tên" chiếm chỗ, khó theo dõi.

- [x] `pages/assign/contracts/_id/edit.vue` contractTemplateOptions → `t.name || t.code`
- [x] `pages/assign/contract-annexes/components/DecreaseAnnexForm.vue` templateOptions (PLG) → như trên
- [x] `pages/assign/contracts/components/ContractPrintModal.vue` handoverOptions (mẫu biên bản giao nhận) → như trên
- [x] Kiểm Playwright màn Sửa HĐ 13 (tạm status 3, đã trả về 1): danh sách + ô đã chọn chỉ còn tên

### Checkpoint — 2026-12-09
Vừa hoàn thành: sửa 3 chỗ + kiểm Playwright
Đang làm dở: —
Bước tiếp theo: đã push gop_db (client b5f319d74), chờ deploy
Blocked:
