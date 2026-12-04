# Popup chọn Invoice — Tạo phiếu tổng hợp chi phí nhập khẩu: bỏ invoice không lập được (04/12/2026)

Báo: chọn invoice TPE-YY-INDIA.ESC 1M-LOT 12 → "Không có quyền!" (getDataForImport chặn vì canOrderImportRequest
= false: tờ khai TKHQ-00926 đang chờ duyệt). Popup chỉ lọc status=5 + phạm vi xem, không xét canOrderImportRequest.

## Tasks
- [x] `Invoice2::searchByFilter`: cờ opt-in `for_order_import_request` → lọc id theo đúng `canOrderImportRequest()`
      (ứng viên ít: prod chỉ 1 invoice status 5) — caller khác không gửi cờ nên không đổi
- [x] Popup create/edit `order_import_requests` gửi `d.for_order_import_request = 1`
- [x] Kiểm tinker local (transaction rollback, tạm set status 5 cho 40 invoice): 15 user, kết quả popup = đúng tập canOrderImportRequest
- [x] Commit+push develop_02 d1cd862ac4 (04/12)
- [x] Cherry-pick lên gop_db 283b73e1db (04/12)
- [ ] Deploy prod (user)

### Checkpoint — 2026-12-04 17:15 (wrap up tự động)
Vừa hoàn thành: lọc popup theo `canOrderImportRequest()` + push develop_02 `d1cd862ac4` / gop_db `283b73e1db`.
Đang làm dở: —
Bước tiếp theo: user deploy prod. Invoice TPE-YY-INDIA.ESC 1M-LOT 12 cần duyệt tờ khai TKHQ-00926 trước.
Blocked: —
