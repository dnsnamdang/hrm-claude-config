# Plan — Sắp lại menu CSKH trước bán + Bán hàng

Người phụ trách: @dnsnamdang · Design: [design.md](design.md)

## Phase 1 — FE (hrm-client, gop_db)
- [x] `components/subsystem-menu/presale.js` — thêm Nhu cầu KH, bỏ Nhiệm vụ/Vấn đề, Báo giá thành nhóm, thêm Kế hoạch thị trường
- [x] `components/subsystem-menu/meeting.js` — bỏ Nhu cầu khách hàng
- [x] `components/subsystem-menu/sale-hub.js` — 3 nhóm hợp đồng cấp 1, bỏ Bán hàng/Bán dịch vụ/Phê Duyệt, Kế hoạch trước Báo cáo, đổi tên Thiết lập
- [x] `components/subsystem-menu/sale.js` — GROUP_ICON mới + `ROUTE_ONLY_ITEMS` gate `/assign/contracts/pending-approval`
- [x] Kiểm cấu trúc bằng node import (thứ tự cấp 1 đúng)
- [ ] Kiểm Playwright — user bảo dừng kiểm local; chưa xem trên trình duyệt
- [x] Commit `df1cdc1ed` + push origin/gop_db
- [x] Deploy PROD TPE (client `e50570d94`, kèm fix mẫu in của phiên khác; api `049a8a65f` không đổi, 0 migration) — site 200
- [x] Dev hrm_crm đã có sẵn (phiên khác build 14:37)

## Việc tay còn lại
- [ ] Prod "Cài đặt phân hệ": tắt lại mục cũ nếu trước đó đang tắt; quyết hiện/tắt nhóm HĐNT (2 mục mờ)
- [ ] Merge nhánh HĐNT: đưa `/assign/principle-contracts` vào nhóm "Hợp đồng nguyên tắc bán hàng" mới

### Checkpoint — 2026-12-04
Vừa hoàn thành: sửa menu + push gop_db + deploy prod TPE (dev đã có sẵn)
Đang làm dở: —
Bước tiếp theo: user xem menu trên prod/dev; xử lý Cài đặt phân hệ; khi merge HĐNT thì gắn màn thật vào nhóm HĐNT
Blocked:
