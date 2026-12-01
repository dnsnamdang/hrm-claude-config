# GĐ41 — App CHAT: tối ưu + giao diện kiểu Telegram (TPE_APP)

> Trạng thái: **THIẾT KẾ ĐÃ DUYỆT 24/11/2026** — CHƯA code. User gom thêm việc rồi code 1 lượt; khi code phải hỏi riêng phạm vi.
> Tài liệu kèm: `khao-sat.md` (số đo + điểm nghẽn hiệu năng) · mockup chốt `mockup-tab-day-v4.html` (v1–v3 để so).

## 1. Mục tiêu & lý do

- App chat chạy **mượt và nhanh hơn** (mở phòng, cuộn tin, danh sách hội thoại, ảnh).
- Đổi khung app chat sang **hướng Telegram**: thanh tab đáy để sắp tới gắn **gọi thoại / video** và **cấu hình cá nhân**.
- Không làm: tính năng Cuộc gọi / Cá nhân / Cài đặt (đợt này chỉ là màn "Đang phát triển"); không đổi BE; không đổi web.

## 2. Phương án đã cân nhắc (thanh tab)

| | Cách | Kết luận |
|---|---|---|
| PA1 | Thanh tab RIÊNG trong `ui/chat/` kiểu Telegram (4 ô đều) | **Chọn** — đúng hướng Telegram, không đụng code dùng chung |
| PA2 | Dùng lại `custom_view/module_shell.dart` (nút giữa Tạo mới) | Bỏ — phải sửa widget dùng chung 5 phân hệ, nút giữa chia tab 2+2, khác Telegram |

Header: user chọn **giữ như app hiện tại** (không lấy header PA1 có tiêu đề "Chat").

## 3. Giao diện đã chốt (mockup v4)

**Thanh tab đáy** — Chat · Cuộc gọi · Cá nhân · Cài đặt
- Thanh **nổi** hình viên thuốc: cách mép trái/phải 12, nằm trên vạch Home, **cao 56, bo 28**, padding 4.
- Nền kính mờ (trắng ~62% + làm mờ nền 20), danh sách cuộn chạy bên dưới; cuối danh sách chừa khoảng trống để dòng cuối không bị che.
- Viền kính: viền sáng mép trên-trái → mờ → sáng lại mép dưới-phải; vệt phản chiếu nửa trên; bóng đổ **ánh xanh nhạt** (`#225AA6` ~10%), KHÔNG đen.
- Ô chọn: **viên nền xanh nhạt trượt** sang ô mới (lò xo ~0,45s), viên như thấu kính (viền sáng + bóng trong), vệt sáng lướt ngang khi chuyển.
- Icon 25, chữ 10; chưa chọn: nét 1.6 xám `#7b8494`; chọn: chữ `#225AA6` đậm.
- Ô Chat có **số hội thoại chưa đọc** (nguồn như badge hiện tại); chạm lại khi đang ở Chat → cuộn lên đầu.
- 3 tab chưa làm → chuyển sang màn **"Đang phát triển"** (vòng icon + "Tính năng sẽ có trong bản cập nhật tới."), header còn ‹ + tiêu đề tab.

**Bộ icon** — chọn = 2 lớp: gradient xanh `#5B9BF2 → #2F6BC4 → #1B478F` + lớp phụ `#CFE1FB → #9DBFF0`, bóng đổ nhẹ; nét mờ đi, hình đặc bung ra từ giữa (lò xo). Hiệu ứng chạy **1 lần** khi chuyển sang tab:

| Tab | Icon | Hiệu ứng |
|---|---|---|
| Chat | 2 bong bóng (bóng phụ trái-trên, tránh số chưa đọc) + 3 chấm trắng | bóng sau trượt vào, bóng trước bóp–giãn, 3 chấm gợn sóng |
| Cuộc gọi | ống nghe + 2 vạch sóng | ống nghe reo lắc ~0,8s, sóng toả 2 nhịp |
| Cá nhân | huy hiệu tròn: nền nhạt + đầu + vai | nền phập phồng, đầu rơi xuống nảy, vai nhô lên |
| Cài đặt | bánh răng 8 răng + lõi nhạt | quay 180° có nảy, lõi quay ngược |

**Header** — giữ như hiện tại: ‹ · ô tìm "Tìm theo tên, mã nhân viên" · nút **Tạo mới** đổi thành **vòng tròn kính 40** (nền trắng 16%, viền trắng 28%) + icon bút-trên-khung **nét mảnh 1.5**; chạm co lại rồi bật về → bảng Tạo mới (Tin nhắn mới · Tạo nhóm mới · Đóng) — 2 mục giữ đúng luồng hiện có (Danh bạ / tạo nhóm).

## 4. Tối ưu hiệu năng (từ `khao-sat.md` mục B, D)

- Đợt 1: key bong bóng theo id tin + `findChildIndexCallback`; tách `BlocBuilder` phòng chat (header / danh sách / ô soạn) có `buildWhen`; `memCacheWidth` cho ảnh tin, avatar, sticker; danh sách hội thoại `ListView.builder`; Presence chỉ emit khi đổi.
- Đợt 2: cache danh sách hội thoại + ~30 tin cuối mỗi phòng trong `ChatHub` (hiện ngay, tải lại êm); ⓘ dùng lại members/workspace đã có.
- Đợt 3: cờ UI sang `ValueNotifier`, hạ `cacheExtent`, gọn markRead/unread-count, `_rows`/regex @ tính lại theo thay đổi.

## 4b. Ô soạn (thêm 24/11, số đo `khao-sat.md` mục F)

- Xuống dòng: ô nhập cao lên ngay theo số dòng, chữ không nhảy / không bị cắt (bỏ `AnimatedSize` bọc TextField; muốn hiệu ứng thì chỉ nền ô giãn).
- Mở bàn phím: ô soạn đi lên CÙNG lúc với bàn phím, không bị che rồi nhảy. Đo iPhone thật trước: insets về theo khung thì bám insets; về 1 lần thì app tự trượt theo đường cong bàn phím iOS rồi nắn theo số thật.

**24/11 user CHỐT phạm vi đợt = mục 3 + 4 + 4b.**

## 5. Ràng buộc & ghi chú cho người code

- Repo TPE_APP, nhánh mới tách từ `origin/develop`; code trong `app/lib/ui/chat/` — KHÔNG sửa `custom_view/module_shell.dart` hay widget dùng chung (muốn thì hỏi).
- App **chưa có lottie** ⇒ icon động dựng bằng `AnimationController` + `Transform`/`CustomPainter`, không thêm thư viện.
- Kính mờ: `BackdropFilter` + `ClipRRect`; đo lại hiệu năng khi cuộn (BackdropFilter tốn GPU) — nếu giật trên máy yếu thì giảm sigma hoặc nền đặc hơn.
- Lối vào chat (nút 💬 màn chính, push, banner) mở thẳng tab Chat; ‹ vẫn thoát về màn chính.
- Đo trước/sau: phòng 300+ tin có ảnh (tạo dữ liệu `[TEST-perf]` local — cần user cho phép), profile mode trên iPhone thật.
- Kiểm theo skill `app-simulator-test` (bấm từng tab, chuyển nhanh liên tục, chạm lại Chat, mở/đóng bảng Tạo mới, xoay vòng giữa tab chưa làm và Chat, bàn phím ở ô tìm).

## 6. Để người code tự quyết

Thời lượng/đường cong hiệu ứng có thể tinh chỉnh ±20% cho cảm giác trên máy thật; tên widget/thư mục con; cách vẽ icon (path SVG → `Path` Flutter hay `CustomPainter`).

## 7. Chỉnh theo video app Claude (24/11, user gửi `ScreenRecording_11-24-2026 19-09-22_1.MP4`)

Tách khung 120fps (`claude-tab-lens-120fps.png`, `claude-tab-switch-30fps.png`) — một lần chạm chuyển tab ≈ 450ms:
- 0–100ms: viên chọn ở ô CŨ hoá **thấu kính trong** (mất nền xám), mép uốn méo nội dung.
- 100–325ms: thấu kính chạy sang ô mới, **to hơn viên** (cao vượt mép thanh ~6pt, rộng hơn ~15%), nội dung bên dưới **phóng to ~1.1×**, mép trên/dưới có **viền tán sắc** (vệt đỏ/xanh mảnh), cả thanh **phồng nhẹ** (~2–3% rộng).
- 325–450ms: thu về đúng cỡ viên, nền xám trung tính hiện lại.
- Nghỉ: thanh trắng rất nhạt kính, viên xám trung tính, icon/chữ đen, nhãn chọn đậm.
- Của mình giữ khác: icon chọn màu xanh thương hiệu — user yêu cầu **xanh đậm, nổi hơn**.
- Đã làm (24/11 tối): thấu kính 450ms (phóng 1.10× bằng BackdropFilter + ImageFilter.matrix, rộng +15%, vượt mép 6pt, viền sáng + tán sắc + bóng trong, thanh phồng 2.5%); chạm lại Chat = nhịp 240ms.
- Màu chọn MỚI (thay mục 3): icon gradient `#2A6BE0 → #1A4FB8 → #0F3A8C`, chữ ô chọn `#1A4FB8` w700; nền thanh trắng 32% + blur 14 + bão hoà 1.6; viên nghỉ đen 6% (trung tính).
