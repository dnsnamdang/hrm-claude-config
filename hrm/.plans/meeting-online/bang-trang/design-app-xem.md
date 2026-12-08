# GĐ5b — App xem bảng trắng (07/12/2026, BẢN VẼ ĐÃ DUYỆT; CODE XONG + gộp `develop` TPE_APP `83ddc12e` 08/12/2026)

Bản vẽ: `../hop-truc-tuyen-app.pen`, nhóm "BẢNG TRẮNG (APP CHỈ XEM) — GĐ5b" (node nTQDG): 12a KwhJx · 12b CPIhA · 12c i7v9k · 12d bE3EG.

## Hành vi đề xuất
- Bảng mở ⇒ bảng chiếm khung chính như xem chia sẻ màn hình (`_sharePortrait` / `_shareLandscape`), chỉ xem, không có công cụ vẽ. Cho xoay ngang. Chụm để phóng, kéo để xem, chạm 2 lần để vừa khung.
- Mở bảng / đổi trang ⇒ thu vừa khung để thấy hết hình của trang; màn ngang chừa chỗ cho thanh nút.
- Theo trang chủ trì. Tự lật ⇒ dải "Chủ trì ở trang N · Về trang chủ trì", bấm mới theo lại (như web). Không có khay ảnh nhỏ các trang.
- Chủ trì dùng app: lật trang thì cả phòng theo (như web); menu Thêm có "Đóng bảng trắng" khi bảng đang mở. Không mở bảng từ app.
- Thấy nét người khác đang vẽ, hình đang kéo, con trỏ chỉ (nhận `wb.live` / `wb.move` / `wb.laser` cùng luật nguồn như web).
- Vẽ đủ loại hình của đợt 2, chữ dùng dòng đã ngắt sẵn trong dữ liệu. Ảnh chèn xin link ký qua API.
- Cửa sổ thu nhỏ + PiP: giữ video. Ảnh bảng ở phiếu Meeting trên app: không làm đợt này.

## Phạm vi code dự kiến
- TPE_APP, nhánh mới từ `origin/develop`. Chỉ thư mục `app/lib/ui/meeting/online/`, API service họp trực tuyến và test. Dùng API có sẵn, không migration.

## Quyết định đã chốt (user, 07/12/2026)
- Duyệt bản vẽ 12a–12d như đã vẽ. Chủ trì dùng app được lật trang cho cả phòng và đóng bảng.

## Suy ra từ web (không phải quyết định mới)
- Bảng mở trong lúc có người chia sẻ màn hình ⇒ hiện bảng (`RoomStage.vue`: `board ? 'board' : sharer ? 'share' : 'grid'`).

Kế hoạch: `plan-app-xem.md`.
