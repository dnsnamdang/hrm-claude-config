# Plan — Demo Quản lý thiết bị theo khách hàng

> @khoipv · Bắt đầu 02/12/2026
> Demo: `demos/demo-quan-ly-thiet-bi-theo-khach-hang.html` · Spec: [2026-12-02-demo-quan-ly-thiet-bi-theo-khach-hang-design.md](../../docs/superpowers/specs/2026-12-02-demo-quan-ly-thiet-bi-theo-khach-hang-design.md)

## Yêu cầu (user 02/12/2026)
- Theo dõi 1 KH đang có những thiết bị nào do công ty cung cấp
- Mỗi hàng hóa xuất cho khách ngày nào, theo HĐ nào, hạn bảo hành tới bao giờ (hạn BH sẽ bổ sung khi lập HĐ)
- Mỗi hàng hóa đã bảo hành mấy lần, thời gian + nhân viên nào làm
- Demo đúng chuẩn UI V2 + skill (list-page, button-convention, modal-popup, form-validate, select-and-input-state)

## Phase 1 — Tìm hiểu & chốt hướng
- [x] 1. Đọc skill list-page / button-convention / modal-popup / form-validate / select-and-input-state + khung demo `demo-phieu-xuat-kho.html`
- [x] 2. Rà code: HĐ bán chưa có trường thời hạn bảo hành (tab "Thiết bị theo dõi thực hiện" ở `contract/contract/components/GeneralComponent.vue` đang comment); `guarantee_types` là loại bảo lãnh, không phải bảo hành → thiết bị lấy từ PXK đã duyệt (seri), hạn BH = mốc + số tháng BH của dòng HĐ (sẽ thêm)

## Phase 2 — FE demo (`demos/demo-quan-ly-thiet-bi-theo-khach-hang.html`)
- [x] 3. Dữ liệu mẫu: 5 KH, 8 mã thiết bị, HĐ (có dòng chưa nhập thời hạn BH), thiết bị theo seri (+1 hàng không seri), lượt bảo hành
- [x] 4. Màn danh sách V2 — tab **Khách hàng** (mỗi KH 1 dòng: số thiết bị, còn / sắp hết / hết / chưa có hạn BH, lượt BH) + tab **Thiết bị** (mỗi seri 1 dòng); bộ lọc đủ cột, cấu hình cột, xuất Excel
- [x] 5. Màn thiết bị của 1 KH: thông tin KH, ô KPI bấm để lọc, bảng thiết bị nhóm theo Hàng hóa / Hợp đồng, mở rộng dòng xem lịch sử bảo hành
- [x] 6. Popup chi tiết thiết bị: thông tin xuất / HĐ / hạn BH + bảng lịch sử bảo hành (Sửa / Xóa lượt của mình)
- [x] 7. Popup Ghi nhận bảo hành: Ngày*, Nhân viên thực hiện* (chọn nhiều), Tình trạng*, Nội dung xử lý*, Kết quả*, Ghi chú; validate realtime; tự báo Trong / Ngoài hạn BH
- [x] 8. Thanh DEMO: người đăng nhập (KTV có quyền ghi nhận / NV kinh doanh chỉ xem), mốc tính hạn BH (ngày xuất kho / ngày giao hàng), ngưỡng sắp hết hạn
- [x] 9. `node --check` phần script + chạy thử jsdom (tab, lọc, pager, KPI, nhóm, mở dòng, popup thiết bị, ghi nhận / sửa / xóa BH, đổi người đăng nhập / mốc / ngưỡng) — không lỗi runtime

## Phase 3 — Tài liệu
- [x] 10. Spec + design tóm tắt + câu hỏi mở
- [x] 11. Cập nhật `demos/README.md` + `STATUS.md`

## Phase 4 — Bổ sung chế độ xem Thu gọn / Chi tiết (user 02/12/2026)
- [x] 12. Màn thiết bị của KH: nút chuyển **Thu gọn | Chi tiết** trên thanh công cụ (mặc định Thu gọn, nhớ lựa chọn khi đổi KH)
- [x] 13. Thu gọn (bảng phẳng, không chia nhóm — ô "Nhóm theo" chỉ hiện ở Chi tiết; thêm 6 seri mẫu cho KH0012): mỗi dòng = 1 hàng hóa × 1 HĐ — SL, ngày xuất (khoảng), thời hạn BH, hạn BH (khoảng), tình trạng BH đếm theo trạng thái, lượt BH, lần BH gần nhất + NV; bấm mở dòng → bảng seri con (link popup, Ghi nhận BH)
- [x] 14. Chi tiết: giữ như cũ (mỗi seri 1 dòng, mở lịch sử BH); nút **Mở tất cả / Thu gọn tất cả** cho cả 2 chế độ
- [x] 15. Xuất Excel theo chế độ đang xem; bộ lọc / KPI / nhóm theo áp dụng cho cả 2 chế độ
- [x] 16. node --check + chạy thử jsdom; cập nhật spec / design / README

## Phase 5 — Bỏ 2 tab ở danh sách (user 02/12/2026: "không nên để 2 tab khách hàng và thiết bị")
User chọn: 1 danh sách, nút **Thu gọn | Chi tiết** như màn KH — Thu gọn: mỗi KH 1 dòng · Chi tiết: mỗi thiết bị 1 dòng (có cột KH); bộ lọc dùng chung, tìm được theo seri ở cả 2 chế độ
- [x] 17. Bỏ thanh tab; thêm nút Thu gọn | Chi tiết trên thanh công cụ danh sách (mặc định Thu gọn)
- [x] 18. Bộ lọc chung lọc trên thiết bị (seri, hàng, KH, HĐ, ngày xuất/giao, hạn BH, lượt BH, NV, công ty, trạng thái, tỉnh…); Thu gọn = gộp các thiết bị đã lọc theo KH (số đếm chỉ tính thiết bị khớp lọc)
- [x] 19. Cấu hình cột / Xuất Excel / phân trang theo chế độ đang xem; Cài đặt bộ lọc chung
- [x] 20. node --check + jsdom; cập nhật spec / design / README
- [x] 21. Thêm ô lọc theo số liệu gộp (Tổng số TB, Còn / Sắp hết / Hết / Chưa có hạn BH, Tổng lượt BH) — chỉ hiện & áp dụng ở Thu gọn; Thu gọn hiện "khớp / tổng thiết bị" khi đang lọc

## Phase 6 — Chi tiết ở danh sách sắp theo KH kiểu báo cáo (user 02/12/2026: "nên sắp xếp theo khách hàng đi, giống mấy màn báo cáo")
- [x] 22. Chi tiết: chia nhóm theo KH (xếp mã KH), dòng tiêu đề nhóm = mã KH (link) - tên · tỉnh · số thiết bị · đếm theo trạng thái BH · lượt BH; trong nhóm xếp mã hàng → ngày xuất mới nhất → seri; STT đánh lại từ 1 mỗi nhóm
- [x] 23. Bỏ cột Khách hàng / Tỉnh khỏi bảng Chi tiết (đã có ở dòng nhóm), Excel vẫn xuất; phân trang theo KH (không cắt nhóm giữa 2 trang)
- [x] 24. Bấm dòng nhóm để đóng / mở + nút Thu gọn tất cả / Mở tất cả
- [x] 25. node --check + jsdom; cập nhật spec / design / README

- [x] 26. Dòng nhóm KH (Chi tiết) có STT số La Mã (I, II, III…) ở cột STT, đánh liên tục qua các trang (user 02/12/2026)

- [x] 27. Màn thiết bị của KH, chế độ Chi tiết: bỏ nút "Mở tất cả / Thu gọn tất cả" (user 02/12/2026, ảnh Screenshot_23) — xem lịch sử BH từng dòng qua "▸ n lần" hoặc popup seri; chế độ Thu gọn giữ nút

- [x] 28. Fix: bấm ô select thấy danh sách trắng, phải rê chuột mới thấy option (user 02/12/2026) — do `.ff select:invalid{color:transparent}` (ẩn chữ để hiện floating label) bị option thừa hưởng; `.selw select.fc:invalid` xám cũng vậy → đặt màu riêng cho `option`

- [x] 29. Tạm bỏ hàng chưa có hạn BH (user 02/12/2026): xóa 4 thiết bị mẫu (GD-2611 ×4, DT12-2609-33, SPH-0201, SPH-0202) + ẩn thẻ KPI / cột / ô lọc / lựa chọn "Chưa có hạn BH" bằng cờ `SHOW_NONE = false` (bật lại = đổi thành true, logic `bhState` 'none' vẫn giữ)

## Câu hỏi mở (chờ user chốt)
- [ ] Q1. Phân quyền theo cấp cho màn này? (demo: có quyền xem là thấy tất cả)
- [ ] Q2. Thiết bị = hàng nào? (demo: hàng quản lý seri xuất qua PXK đã duyệt; hàng không seri vẫn hiện 1 dòng gộp SL)
- [ ] Q3. Hạn BH tính từ mốc nào: ngày xuất kho / ngày giao hàng / ngày nghiệm thu (BBNT)? (demo: chọn được ở thanh DEMO, mặc định ngày xuất kho)
- [ ] Q4. Thời hạn BH nhập ở đâu trên HĐ: theo từng dòng hàng (tháng) hay 1 giá trị cho cả HĐ? (demo: từng dòng hàng, có dòng trống → "Chưa có hạn BH")
- [ ] Q5. Ai được ghi nhận / sửa / xóa lượt bảo hành? `is_can_delete`? (demo: KTV có quyền; chỉ người ghi nhận được sửa / xóa lượt của mình)
- [ ] Q6. Lượt bảo hành có cần nối với phiếu công tác / giao việc (NV đi bảo hành) không? (demo: chọn nhân viên tay)
- [ ] Q7. Thiết bị KH trả / đổi máy / thu hồi có ẩn khỏi danh sách không? (demo: chưa làm)
- [ ] Q8. Menu đặt ở đâu: Danh mục → Khách hàng hay phân hệ Kho / Kinh doanh? (demo: Khách hàng)

### Checkpoint — 02/12/2026
Vừa hoàn thành: Demo `demos/demo-quan-ly-thiet-bi-theo-khach-hang.html` (1178 dòng), node --check + smoke test jsdom đạt; spec đầy đủ + design tóm tắt; README demos + STATUS
Đang làm dở: —
Bước tiếp theo: User xem demo, chốt Q1–Q8 (ưu tiên Q1 phân quyền theo cấp, Q3 mốc tính hạn BH, Q4 thời hạn theo dòng / cả HĐ, Q5 quyền sửa-xóa + is_can_delete) → lên plan màn thật (migration thời hạn BH ở HĐ bán + bảng lần BH)
Blocked: Chờ user chốt Q1–Q8

### Checkpoint — 02/12/2026 (chế độ xem Thu gọn / Chi tiết)
Vừa hoàn thành: Màn thiết bị của KH có nút Thu gọn | Chi tiết + Mở tất cả / Thu gọn tất cả, Excel theo chế độ; node --check + jsdom 2 chế độ (nhóm, KPI, mở dòng, ghi nhận từ bảng con, đổi KH giữ chế độ, NV kinh doanh ẩn Hành động) không lỗi
Đang làm dở: —
Bước tiếp theo: User xem lại demo, chốt Q1–Q8 → lên plan màn thật
Blocked: Chờ user chốt Q1–Q8

### Checkpoint — 02/12/2026 (bỏ 2 tab danh sách)
Vừa hoàn thành: Danh sách bỏ 2 tab → 1 danh sách có nút Thu gọn (mỗi KH 1 dòng, mặc định) | Chi tiết (mỗi thiết bị 1 dòng); bộ lọc chung lọc trên thiết bị (tìm seri ở cả 2 chế độ), ô lọc gộp chỉ ở Thu gọn; cột / trang / Excel riêng theo chế độ. node --check + jsdom 3 bộ test (smoke, smoke2, smoke3) 0 lỗi
Đang làm dở: —
Bước tiếp theo: User xem lại demo, chốt Q1–Q8 → lên plan màn thật
Blocked: Chờ user chốt Q1–Q8

### Checkpoint — 02/12/2026 (Chi tiết nhóm theo KH)
Vừa hoàn thành: Chế độ Chi tiết ở danh sách chia nhóm theo KH kiểu báo cáo (dòng nhóm có mã KH link + tỉnh + số TB + đếm trạng thái BH + lượt BH, bấm để đóng / mở, nút Thu gọn tất cả / Mở tất cả), STT đánh lại mỗi nhóm, dòng nhóm có STT La Mã (I, II, III… liên tục qua trang), phân trang theo KH, bỏ cột KH / Tỉnh khỏi bảng (Excel vẫn xuất). node --check + jsdom 5 bộ test 0 lỗi
Đang làm dở: —
Bước tiếp theo: User xem lại demo, chốt Q1–Q8 → lên plan màn thật
Blocked: Chờ user chốt Q1–Q8

### Checkpoint — 02/12/2026 (tạm bỏ hàng chưa có hạn BH)
Vừa hoàn thành: Task 29 — xóa 4 thiết bị mẫu chưa có hạn BH (DV 11, 15, 20, 21), ẩn thẻ KPI / cột / ô lọc gộp / lựa chọn "Chưa có hạn BH" bằng cờ `SHOW_NONE = false` (KPI màn KH còn 5 ô). node --check + jsdom 7 bộ test 0 lỗi, 0 thiết bị ở trạng thái none
Đang làm dở: —
Bước tiếp theo: User xem lại demo, chốt Q1–Q8 + phương án thời hạn BH → lên plan màn thật
Blocked: Chờ user chốt Q1–Q8
