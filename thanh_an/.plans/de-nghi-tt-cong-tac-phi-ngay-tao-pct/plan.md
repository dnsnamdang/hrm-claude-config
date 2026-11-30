# DS Phiếu đề nghị thanh toán công tác phí — thêm ngày tạo PCT vào cột "Tiền đề xuất theo từng phiếu"

@khoipv — Bắt đầu 30/11/2026

Màn: `/timesheet/request-payment-working-fee`

## Tasks
- [x] BE `RequestPaymentWorkingFeeResource`: mỗi phần tử `list_business_trip_assigns` (PCT + PĐKLT) thêm `created_at` (d/m/Y)
- [x] FE `pages/timesheet/request-payment-working-fee/index.vue`: cột "Tiền đề xuất theo từng phiếu" hiển thị `PCT-xxxx: số tiền (dd/mm/yyyy)`
- [x] Sửa theo phản hồi: ngày tạo cùng dòng (`text-nowrap`), cùng màu với mã PCT + số tiền (bỏ `text-muted`)
- [x] Đổi trình bày (user chọn): trái `PCT-xxxx (dd/mm/yyyy)`, phải số tiền căn phải thẳng cột (d-flex justify-content-between)
- [x] Push (30/11/2026): API `b2c8e519` (master); Client `a305e234` (master, cherry-pick) + `d4dffb65` (thanhan-dev). Deploy API + client cùng lúc, không migration
- [ ] User test tay
- [ ] (Chưa làm, hỏi user) Xuất Excel có cần thêm ngày tạo PCT không

### Checkpoint — 30/11/2026
Vừa hoàn thành: BE + FE thêm ngày tạo PCT sau số tiền đề xuất
Đang làm dở:
Bước tiếp theo: user test; chốt có thêm vào Excel không
Blocked:
