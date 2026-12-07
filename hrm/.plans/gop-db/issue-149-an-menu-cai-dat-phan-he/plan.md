# Issue #149 (ISS-202612-0047) — Bỏ tích ở Cài đặt phân hệ thì ẩn hẳn menu @khoipv

> Nguồn: https://hrm.eteksofts.com/assign/issues?open_issue=149 (Nguyễn Thị Lệ - HN_QTTT, 04/12/2026 13:26)
> "[Web] Chấm công_Cài đặt phân hệ: Ẩn menu Hợp đồng dự án (Bán hàng) khi bỏ tích hiển thị tại Cài đặt phân hệ".
> Thực tế: bỏ tích "Hợp đồng dự án" thì menu vẫn hiện, bấm ra "Tính năng đang phát triển".
> Mong muốn: ẩn hoàn toàn menu khỏi phân hệ Bán hàng.

## Điều tra (07/12)
- Hành vi hiện tại là CỐ Ý: `utils/menuVisibility.js` — 17/09/2026 user chốt "bỏ tick KHÔNG làm mục biến mất,
  vẫn hiện xám + toast 'Tính năng đang phát triển'" (lý do: ẩn hẳn thì người dùng không biết có chức năng, đi hỏi vòng).
  `markMenuTree` / `markHubGroupsByVisibility` / `markHubNavLinks` chỉ gỡ `link`/`erpPath` (`disableNode`).
- Mục "Hợp đồng dự án" (nhóm placeholder: Danh sách HĐ dự án / Phụ lục bổ sung / Phụ lục giảm) đã bị BỎ khỏi menu
  Bán hàng ở commit df1cdc1ed (04/12 14:23, sau lúc báo lỗi) ⇒ đúng mục tester báo thì nay không còn.
- Lỗi thật = mâu thuẫn quy tắc: tester muốn ẩn hẳn, chốt 17/09 là hiện xám.

## Task
- [x] Đọc issue prod + truy cơ chế ẩn menu (utils/menuVisibility.js, sale.js, sale-hub.js)
- [x] User chốt 07/12: "làm riêng mục Hợp đồng dự án này thôi" — các mục khác giữ hành vi xám 17/09.
  Prod (bundle 07/12) không còn "Hợp đồng dự án" cũ ⇒ mục đó nay là **"Hợp đồng (dự án TKT)"** `/assign/contracts`.
- [x] FE `utils/menuVisibility.js`: cờ opt-in `hideWhenOff` + helper `isRemovedWhenOff` — `markMenuTree`,
  `markHubGroupsByVisibility` (markScreens), `markHubNavLinks` bỏ hẳn node có cờ khi bị tắt (kể cả tắt theo nhóm cha).
  Mục không có cờ chạy y như cũ.
- [x] FE `sale-hub.js`: gắn `hideWhenOff: true` cho "Hợp đồng (dự án TKT)"; `sale.js::toLeaf` mang cờ sang cây sidebar.
  Màn Cài đặt phân hệ đọc thẳng registry (không qua mark*) ⇒ vẫn tick lại được.
- [x] Verify: esbuild bundle + node chạy cây thật — tắt mục ⇒ biến mất ở TREE + HUB; tắt "Phụ lục hợp đồng" ⇒ vẫn xám
  như cũ; tắt cả nhóm ⇒ mục có cờ biến mất, mục khác xám; khoá màn cấu hình khớp khoá tree.
- [ ] Chưa mở trình duyệt. Yêu thích / Gần đây / tìm kiếm của rail tra màn từ cây hub ⇒ tự mất theo (chưa kiểm tay).
- [x] Check 07/12 (user báo "bỏ tick rồi vẫn hiện"): KHÔNG phải lỗi code. DB local `menu_settings` đã lưu đúng 2 khoá
  (Hợp đồng (dự án TKT) + Phụ lục hợp đồng). User đăng nhập `namdangit@gmail.com` (id 13) nằm trong
  `MenuSettingService::ALWAYS_FULL_ACCESS_EMAILS` ⇒ getter `effectiveMenuHiddenKeys` trả [] ⇒ thấy menu đầy đủ
  (bằng chứng: Phụ lục hợp đồng cũng không xám). Test phải dùng tài khoản khác. Không sửa code.
- [x] 07/12 commit + push gop_db: client f983aa8c2 (kèm api 94ca409958 / ERP 49e16f47ce của issue #174).
  Cherry-pick sang develop (KHÔNG merge gop_db): client c1a75f53b (gỡ xung đột sale-hub.js: develop còn menu Bán hàng CŨ,
  giữ nguyên, chỉ gắn cờ — khoá trên develop là `sale::Bán hàng::Hợp đồng bán hàng::Hợp đồng (dự án TKT)`, test node đạt),
  api 17c43eb91. ERP develop: user tự làm.

### Checkpoint — 2026-12-07
Vừa hoàn thành: ẩn hẳn "Hợp đồng (dự án TKT)" khi bỏ tick ở Cài đặt phân hệ
Đang làm dở: —
Bước tiếp theo: user mở /timesheet/setting/subsystems bỏ tick mục → kiểm sidebar + Tổng quan Bán hàng; commit khi được yêu cầu
Blocked:
