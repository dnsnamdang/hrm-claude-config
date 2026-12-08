# Mockup app GĐ4 — Họp trực tuyến (Task 27) — ghi chú

File: `hop-truc-tuyen-app.pen` (bản sao meeting-mobile.pen đã dọn). Vẽ 04/12/2026, sửa theo chốt 05/12/2026 (thêm 6 khung mới).
Ảnh PNG từng khung + PDF cả nhóm: scratchpad session `gd4-mockup/` (tên file = node id).

## Dọn file (bước 0)
- Trước: 363 khung cấp 1 (16 component C/* + 347 màn cũ). Sau: 16 component + 1 nhóm mới. Biến/theme (32 biến, theme `phanhe`) giữ nguyên.
- 2 màn cũ dùng làm nền trước khi xoá: Hub meeting (HUB-R) và Tổng quan Meeting (00h).
- `C/BottomNav` dời về cột component (x -1300).

## Khung (nhóm `HỌP TRỰC TUYẾN (APP) — GĐ4`, id TqQfM)
| Khung | Node id |
|---|---|
| 1a Hub — đang họp | PmLfZ |
| 1b Tổng quan — thẻ lịch vào nhanh | U0F7LE |
| 1c Trạng thái dải Họp trực tuyến (chưa mở / đã mở / đang họp / đã đóng) | EXqPl |
| 2 Chuẩn bị vào họp — thêm logo Tân Phát (sửa 05/12) | MNwuf |
| 3a Chỉ có mình | B0WXB |
| 3b 2 người | MdwPf |
| 3c 3–4 người (2×2) | j9p0H |
| 3d 5+ người (trang 1/2) — ô mình nổi góc (sửa 05/12) | heJEE |
| 3e Đang kết nối lại (mới 05/12) | peAxK |
| 4a Chia sẻ màn hình — dọc | ficlG |
| 4b Chia sẻ màn hình — ngang | xjOrh |
| 5a Menu Thêm (chủ trì) | vOqXc |
| 5b Thanh nút — các trạng thái | t0RDa |
| 5c Chủ trì bấm Rời họp — tấm trượt (mới 05/12) | woRvV |
| 6a Mọi người + phòng chờ (chủ trì) | R8iZHR |
| 6b Menu chủ trì cho 1 người | U5om7 |
| 6c Thẻ nổi xin vào phòng — 1 người (mới 05/12) | ezUev |
| 6c Thẻ nổi xin vào phòng — nhiều người (mới 05/12) | kgxx0 |
| 7 Chat trong cuộc họp — có nút kẹp giấy gửi tệp (sửa 05/12) | I5WHB |
| 8a Đang ghi âm — chủ trì | Aa7MR |
| 8b Đang ghi âm — người thường | n6RWS |
| 8c Xác nhận bắt đầu ghi âm | UuH1r |
| 8d Xác nhận dừng ghi âm (mới 05/12) | PCqwL |
| 9a Thu nhỏ — có video | WhMK7 |
| 9b Thu nhỏ — chỉ tiếng | LtW6V |
| 10a Phòng chưa mở | G6PPp |
| 10b Phòng đã đủ người | jAO1P |
| 10c Bị mời ra — thêm logo (sửa 05/12) | VXTsk |
| 10d Cuộc họp đã kết thúc — thêm logo (sửa 05/12) | Nj3SW |
| 11a PiP Android — người đang nói có video (mới 05/12) | OG8Q9 |
| 11b PiP — chạm vào: lớp điều khiển hệ thống + 2 nút app khai (mới 05/12) | zpRDh |
| 11c-1 PiP — người đang nói tắt camera, ảnh chữ (mới 05/12) | aiHfj |
| 11c-2 PiP — có người chia sẻ màn hình, 16:9 ngang (mới 05/12) | dWbHm |
| 11d Thông báo nền "Đang trong cuộc họp" cạnh PiP (mới 05/12) | D9xQ2o |
| 11 Bảng đề xuất PiP (chờ duyệt) | FUv1o |

## Đã chốt 05/12/2026
1. **Thanh nút 6 nút giữ nguyên**: Mic · Camera · Mọi người · Chat · Thêm · Rời họp. Loa + Đổi camera ở hàng trên (cạnh ⌄).
2. **Ô video của mình**: 1–2 người (3a/3b) và **5+ người (3d)** ô mình NỔI ở góc trên phải, kéo được; lưới 2×3 ở 3d chỉ gồm người khác, vẫn phân trang (9 người ⇒ trang 1: 6, trang 2: 2). **3–4 người (3c) giữ ô mình NẰM TRONG lưới 2×2** — chỉ từ 5 người mới nổi.
3. **Chip mã công ty** màu xám kiểu app CHAT (#F1F3F5), không dùng kiểu vàng của web v2.
4. **Chat trong họp ĐƯỢC GỬI TỆP**: khung 7 có nút kẹp giấy bên trái ô nhập (theo khuôn ô nhập CHAT), nút gửi bên phải.
5. **Phòng tối đa 30 người** (10b ghi "30/30").
6. **Rời họp của chủ trì** (5c, mới): tấm trượt đáy "Rời cuộc họp?" — Rời họp (họp vẫn tiếp tục) · Kết thúc cuộc họp cho tất cả (kiểu dòng nguy hiểm giống menu Thêm) · Huỷ ở cuối. Người thường bấm Rời họp là rời luôn.
7. **Dừng ghi âm** (8d, mới): hộp "Dừng ghi âm?" — phần đã ghi giữ lại, bản ghi tạo biên bản AI sau khi kết thúc; nút Dừng ghi (chính) · Huỷ bên phải.
8. **Thẻ nổi xin vào phòng** (6c, mới): chủ trì đang ở lưới video thấy thẻ trắng nổi trên thanh nút — ảnh + "Phạm Thị Lan xin vào phòng" + chip Khách + tên công ty; nút Cho vào (chính, xanh ngọc) · Xem (viền, mở 6a). Từ 2 người: chồng ảnh + "3 người xin vào phòng" + Cho tất cả vào · Xem danh sách. Nút Mọi người có số chấm vàng.
9. **Đang kết nối lại** (3e, mới): chip vàng "Đang kết nối lại…" (khuôn chip cảnh báo gọi 1–1: chữ/icon #FBBF24, nền #FBBF24 14%, cao 26–28) ngay dưới hàng trên, các ô video mờ 35%.
10. **Logo Tân Phát** (CallBrandLogo, trắng mờ 85%, vector từ `TPE_APP/app/assets/images/tanphat_logo_2026_vector.svg`; bản gộp path để Pen đọc ở `hrm-claude-config/hrm/.plans/meeting-online/assets/tanphat-logo-2026.txt`): khung 2 (rộng 190, giữa dòng "Vào với tên…" và nút Vào họp — khung camera thu từ 380 xuống 330 để không đè hình video), 10c/10d (rộng 220, khoảng trống trên nút "Về phiếu Meeting").
11. Màu chữ đỏ: chỉ dùng cho dòng hành động nguy hiểm theo khuôn đã có (Kết thúc cho tất cả / Mời ra khỏi phòng) và nút tròn Rời họp; trạng thái thường (ghi âm, kết nối lại, xin vào) không dùng chữ đỏ.

## Giữ nguyên từ bản 04/12 (chưa có ý kiến khác)
- Ghi âm: nút bắt đầu ở menu Thêm (8c); đang ghi thì chủ trì có nút "Dừng ghi" cạnh chỉ báo (8a); người thường nhận toast "… đã bật ghi âm".
- Phòng chờ trong 6a: từng dòng Cho vào (chính) + Từ chối (viền); hàng loạt Cho tất cả vào + Từ chối tất cả.
- Thu nhỏ trong app: 9a/9b trên Hub và Tổng quan; dải Họp trực tuyến khi đang ở trong phòng đổi nút thành "Mở lại phòng".
- Ngoài phòng dùng gradient Meeting (#2CC3D6→#0E8FA8) cho nút chính; trong phòng nút "Vào họp"/"Về phiếu Meeting"/"Cho vào" dùng xanh ngọc #1ABC9C như web.
- 10a/10b là hộp thoại trên Hub; 10c/10d là màn navy riêng.
- Chưa vẽ riêng trạng thái "Mạng yếu" (dùng cùng chip vàng như 3e, chữ khác).

## PiP — ĐÃ DUYỆT 05/12 (× chỉ đóng cửa sổ, các đề xuất giữ nguyên) — vẽ 05/12/2026, nhóm 11 (wrap ntHeG)
User chốt 05/12 làm PiP Android trong GĐ4. Các điểm dưới là ĐỀ XUẤT, chưa chốt:
1. **Nút × trên khung PiP**: chỉ đóng cửa sổ, VẪN ở trong phòng (giống Google Meet); tiếng giữ nhờ thông báo nền "Đang trong cuộc họp", bấm thông báo để mở lại phòng. Khác gọi 1–1 hiện tại: × = cúp máy (`call_controller.dart` `_onPipDismissed()` → `hangup()`).
2. **Rời họp từ PiP / thông báo**: người thường rời ngay; chủ trì ⇒ mở app toàn màn + tấm trượt 5c (Rời họp / Kết thúc cho tất cả / Huỷ), không rời ngay.
3. **Tỉ lệ khung**: 3:4 dọc (168×224) khi hiện người nói, có hay không camera; đổi 16:9 ngang khi có người chia sẻ màn hình, hết chia sẻ về 3:4. (Gọi 1–1 hiện dùng 2:3 video / 3:4 thoại — `MainActivity.pipParams()`.)
4. **Ai hiện trong khung**: màn hình chia sẻ › người đang nói gần nhất (không phải mình) › chủ trì; chỉ còn mình ⇒ ảnh chữ của mình + "Chỉ có bạn".
5. **Đang ghi âm**: chấm đỏ nhỏ + chữ TRẮNG "REC" góc trên trái; không chữ đỏ.
6. **Nút trong PiP** (Tắt/Bật mic, Rời họp) là remote action — việc native MỚI: PiP gọi 1–1 hiện chưa khai nút nào (`pipParams()` không `setActions`). Không vẽ nút trong khung; chỉ hiện khi chạm (lớp hệ thống: bánh răng, ×, mở rộng giữa khung, 2 nút ở đáy).
- 11d: thông báo nền đúng chữ đang có trong app (`meeting_room_system.dart`): tiêu đề = tên cuộc họp, chữ "Đang trong cuộc họp", dòng phụ "Cuộc họp trực tuyến" + đồng hồ, 2 nút Tắt mic / Rời họp. Vẽ màn kéo thông báo thu gọn để thấy cạnh PiP.

## GĐ5b — Bảng trắng app chỉ xem (07/12/2026, đã duyệt + code xong 08/12)
Nhóm nTQDG: 12a dọc KwhJx · 12b tự lật trang CPIhA · 12c ngang i7v9k · 12d menu Thêm bE3EG. Hành vi: `bang-trang/design-app-xem.md`.
