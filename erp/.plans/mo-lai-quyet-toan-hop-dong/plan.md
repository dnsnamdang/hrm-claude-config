# Plan — Mở lại lập Quyết toán hợp đồng

- [x] Tìm nguyên nhân: `b31e15df50` đóng nhầm route quyết toán
- [x] Mở lại 2 route, trả lại 7 nút + nút Tạo mới (10 file, không migration)
- [x] Kiểm local: trang tạo 403 → 200; nút hiện lại ở danh sách HĐ hãng; form nạp đúng HĐ 32042; POST rỗng tới được validate; tạo HĐ hãng vẫn 403
- [x] Push `gop_db` `2a9721c7d4`, prod ERP chạy bản mới 07/12 21:59, route trên prod đã hết chặn
- [ ] User lập thử 1 phiếu thật trên prod (chưa lưu thật phiếu nào ở local lẫn prod)
- [ ] Báo Tri Lee: màn công khoán HRM không thay được quyết toán HĐ ERP

### Checkpoint — 07/12/2026 22:01
Vừa hoàn thành: mở lại lập quyết toán hợp đồng, đã lên prod ERP (`2a9721c7d4`)
Đang làm dở: không
Bước tiếp theo: user xác nhận lập được phiếu trên prod; báo Tri Lee; chốt có khảo sát màn lập quyết toán HĐ trên HRM không
Blocked:
