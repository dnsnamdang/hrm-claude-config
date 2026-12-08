# Điều tra khách báo không vào được menu Báo giá dịch vụ sửa chữa + phần Kho — @cuong61n

## Tasks
- [x] 08/12 Đọc menu trên origin/gop_db (34a423629): "Danh sách báo giá dịch vụ SC-BD-BT" = `/customer-care/wr-quotations?type=all`, nay chỉ còn ở phân hệ CSKH trước bán (`presale.js:92`). Commit df1cdc1ed (04/12) đã gỡ khỏi Bán hàng (`sale-hub.js`, nhóm "Báo giá dịch vụ SC-BD-BT") → user quen vào qua Bán hàng sẽ mất đường vào.
- [x] 08/12 Kiểm cơ chế ẩn: `resolveSubsystem()` map URL theo menu chứa link → wr-quotations giờ thuộc `presale`; nếu cổng bỏ tick phân hệ CSKH trước bán ở "Cài đặt phân hệ" thì `middleware/menu-visibility.js` chặn luôn cả gõ thẳng URL (redirect /feature-unavailable).
- [x] 08/12 Menu Kho (`warehouse.js`) không đổi từ 09/11 → lỗi Kho không do đổi code menu gần đây; nghi do Cài đặt phân hệ hoặc quyền vai trò (chưa kiểm).
- [ ] Chờ thông tin: cổng/công ty + tài khoản bị lỗi + hiện tượng (mất menu hay báo không có quyền) để đối chiếu DB menu_settings + vai trò.
