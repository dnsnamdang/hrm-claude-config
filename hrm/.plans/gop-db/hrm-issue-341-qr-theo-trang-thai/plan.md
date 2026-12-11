# QR bản in HĐ chỉ hiện ở trạng thái đã được TP/BGĐ duyệt (issue HRM #341) — @khoipv

Nguồn: issue 341 trên hrm.eteksofts.com (`/assign/issues?open_issue=341`), người giao: Đào Thị Thúy (tin nhắn 13:36 11/12).
Yêu cầu: "Mã QR chỉ xuất hiện trên bản in sau khi Trưởng phòng/BGĐ phê duyệt". Các trạng thái in có QR: 6 Có hiệu lực ·
19 Đang thực hiện · 22 Chờ quyết toán · 12 Đang quyết toán · 11 Đã quyết toán · Chờ KH ký (16) · KH đã ký (17) ·
Đã thanh lý (10) · Hết hiệu lực (20). 4 màn: `/assign/contracts`, `/assign/principle-contracts`, `/assign/principle-orders`,
`/customer-care/wr-service-contracts?type=all`.
Nối tiếp #267 (`.plans/gop-db/hrm-issue-267-qr-in-hop-dong/`) — #267 lọc LOẠI TRỪ (mọi trạng thái sau Chờ TP duyệt), nay đổi
về DANH SÁCH CHO PHÉP.

## Phase 1 — Sửa (11/12)
- [x] 11/12 Khảo sát: cờ `qr` do BE quyết ở 2 chỗ — `ContractPrintService::NO_QR_STATUSES` (HĐ bán / HĐNT / ĐHNT / phụ lục) và
  `WrServiceContract::NO_QR_STATUSES` (HĐ dịch vụ SC-BH). FE chỉ đọc cờ, không cần sửa.
- [x] 11/12 BE `ContractPrintService`: `NO_QR_STATUSES` → `QR_STATUSES` = [6, 19, 22, 12, 11, 16, 17, 10, 20]. Bỏ QR ở
  Chờ pháp chế (14), Chờ BGĐ (15), Đóng (18), Gia hạn chờ duyệt (21) + các mã cũ deprecated.
- [x] 11/12 BE `WrServiceContract` (bộ trạng thái riêng, không có Chờ KH ký / Đang thực hiện…): `QR_STATUSES` = Có hiệu lực (3) ·
  Đang quyết toán (4) · Đã quyết toán (5) · Đã hoàn thành (6, ≈ Đã thanh lý). Bỏ QR ở Đóng (10) cho khớp HĐ bán.
- [x] 11/12 FE: chỉ sửa comment mô tả quy tắc ở `contractPrintMixin.js` + `wrServiceContractPrintMixin.js` (tên hằng mới).
- [x] 11/12 `php -l` 3 file OK; tinker in cờ QR theo từng hằng trạng thái HĐ bán + HĐDV — khớp danh sách task.
- [ ] Mở trình duyệt in thử 1 HĐ Chờ BGĐ (không QR) + 1 HĐ Có hiệu lực (có QR). Chưa commit.

### Checkpoint — 11/12/2026
Vừa hoàn thành: đổi cờ QR sang danh sách trạng thái cho phép (HĐ bán/HĐNT/ĐHNT + HĐ dịch vụ SC-BH)
Đang làm dở: —
Bước tiếp theo: user kiểm bản in trên trình duyệt, chốt HĐDV "Đóng" có cần QR không, rồi commit
Blocked:
