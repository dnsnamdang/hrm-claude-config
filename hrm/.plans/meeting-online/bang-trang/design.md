# Bảng trắng trong họp trực tuyến (GĐ5) — thiết kế

> 06/12/2026. Thuộc feature Họp trực tuyến (`../design.md`, `../plan.md`). Bản thiết kế gốc 03/12 để bảng trắng ở
> mục "Không làm (đợt này)"; user 06/12 yêu cầu làm, coi là **rất cần thiết**.
> Làm trên nhánh `gop_db-hop-truc-tuyen` (hrm-api · hrm-client) và `feature/hop-truc-tuyen` (TPE_APP) — GĐ1–GĐ4
> đã push nhưng CHƯA merge/deploy, GĐ5 nối tiếp trên cùng nhánh.

## 1. Ý định

Trong cuộc họp trực tuyến của phiếu Meeting, mọi người cùng nhìn **một bảng trắng chung**, vẽ / viết lên đó và thấy
nét của nhau ngay. Bảng là một phần dữ liệu cuộc họp: họp xong, ảnh bảng nằm ở phiếu cạnh ghi âm, biên bản AI, chat.

## 2. Mục tiêu / Không làm / Thất bại nếu

**Mục tiêu (user chốt 06/12)**
- Mọi người trong phòng (nhân viên + khách vào bằng link) xem và vẽ được trên bảng chung.
- Chủ trì cấm vẽ từng người (người bị cấm vẫn xem); chủ trì cho vẽ lại được.
- Người vào muộn thấy ngay toàn bộ những gì đã vẽ.
- Kết thúc họp ⇒ bảng tự lưu thành ảnh vào phiếu Meeting (cách 2: chỉ ảnh, không mở ra vẽ tiếp).
- Web: xem + vẽ. App TPE: **chỉ xem** (cách 1).

**Không làm (đợt này)**
- Vẽ trên app điện thoại. Nhiều trang / nhiều bảng. Mở lại bảng cũ để vẽ tiếp ở cuộc họp sau.
- Chèn ảnh / tệp vào bảng, chọn-kéo-sửa nét đã vẽ, đổi màu nét đã vẽ, hoàn tác nét của người khác.
- Ghi hình quá trình vẽ.

**Thất bại nếu** (dù chạy được)
- Người bị cấm vẫn vẽ được (lách bằng sửa trang / gọi API).
- Người vào muộn thấy bảng trống hoặc thiếu nét.
- Nét người khác hiện chậm rõ rệt (> 1 giây với nhân viên) ⇒ không dùng để giải thích trực tiếp được.
- Họp xong phiếu không có ảnh bảng dù đã vẽ.
- Bảng làm nặng / giật video của phòng.

## 3. Cách làm đã chọn

**Khung vẽ web: tự làm bằng Konva** (user chọn 06/12; Excalidraw loại vì React trong Vue 2 + phải sửa sâu để có
tên người vẽ / cấm vẽ / hoàn tác riêng; tldraw loại vì giấy phép thương mại + React).

**Đường dữ liệu: theo đúng đường chat hiện có** (POST lên HRM ⇒ ghi DB ⇒ máy chủ phát cho cả phòng bằng
`LiveKitRoomAdmin::sendData`):
- **Nét hoàn chỉnh** (buông chuột / gõ xong chữ): client POST lên BE ⇒ BE kiểm quyền (trong phòng, bảng đang mở,
  không bị cấm) ⇒ lưu ⇒ phát `wb.item.added` cho cả phòng. Máy chủ là nguồn đúng duy nhất ⇒ cấm vẽ không lách được.
- **Nét đang vẽ dở** (xem trước cho mượt): nhân viên phát thẳng qua data channel LiveKit (lossy, topic riêng),
  ~20 lần/giây. Khách KHÔNG có quyền phát data (`canPublishData=false` từ GĐ2, giữ nguyên để khách không giả được sự
  kiện phòng) ⇒ nét của khách chỉ hiện với người khác khi khách buông tay (chậm hơn ~0.3–0.5 s). *(Quyết định của Claude.)*
- Client chỉ nhận `wb.live` từ người tham gia (có identity) và bỏ qua `wb.live` của người đang bị cấm; mọi sự kiện
  `wb.*` khác chỉ nhận khi gửi từ máy chủ (`meetingRoom.js` `onData` trả identity = `null`).
- Payload phát ra chỉ chứa identity + tên hiển thị người vẽ, KHÔNG kèm employee_id (giống chat, R27 — khách không
  được thấy mã nhân viên).

## 4. Hành vi chi tiết

**Mở / đóng**
- Nút "Bảng trắng" trên thanh điều khiển, cạnh Chia sẻ màn hình. Ai trong phòng cũng mở được.
- Mở ⇒ bảng chiếm khung chính (như chia sẻ màn hình), video thu về dải bên. Trạng thái mở **lưu ở DB** (cột trên
  phòng), trả về trong API join / phòng chờ và GET bảng; các thay đổi sau phát bằng `sendData` (`wb.opened/closed`).
  KHÔNG dùng metadata phòng: `meetingRoom.js` cố ý không đọc metadata lúc nối (có thể còn giá trị cũ) và
  `mergeMetadata` đọc-rồi-ghi không nguyên tử, dễ đè cờ ghi âm. *(Quyết định của Claude sau rà soát.)*
- Đang có người chia sẻ màn hình ⇒ nút bảng trắng khoá, và ngược lại (chỉ kiểm ở client — BE không biết chắc trạng
  thái chia sẻ vì webhook track bị lọc sớm). *(Quyết định của Claude.)*
- Chỉ chủ trì đóng bảng. Đóng rồi mở lại ⇒ nội dung còn nguyên (trong cùng phiên họp).

**Công cụ (web)**
- Bút tự do: 5 màu (đen, đỏ, xanh dương, xanh lá, cam), 3 độ dày (2/4/8 px ở tỉ lệ 100%).
- Đường thẳng, mũi tên, chữ nhật, ellipse (cùng màu/độ dày đang chọn, không tô nền).
- Chữ: bấm vào bảng ⇒ ô gõ ⇒ Enter / bấm ra ngoài là xong; 1 cỡ chữ theo độ dày (16/24/36 px).
- Tẩy: bấm/kéo qua nét ⇒ xoá nét đó — **xoá được nét của bất kỳ ai** (như bảng thật). *(Quyết định của Claude.)*
- Hoàn tác (Ctrl+Z): chỉ gỡ nét **mới nhất của chính mình** còn trên bảng; không có "làm lại".
- "Xoá cả bảng": chỉ chủ trì, hộp xác nhận.
- Một trang, toạ độ "thế giới" cố định; kéo dịch (giữ Space hoặc công cụ tay) + phóng to/thu nhỏ (cuộn chuột,
  25%–400%), nút "Vừa khung". Góc nhìn mỗi người độc lập.
- Rê chuột lên nét ⇒ tooltip tên người vẽ.

**Cấm vẽ**
- Danh sách người tham gia ⇒ menu của từng người (chủ trì thấy) ⇒ "Cấm vẽ" / "Cho vẽ lại". Áp cả với khách.
- Lưu theo **identity trong phiên** (bảng riêng `meeting_online_whiteboard_bans`: room, session, identity), không
  theo dòng `MeetingOnlineParticipant` (mỗi lần vào là 1 dòng). Nhân viên `e:<id>` cố định ⇒ vào lại vẫn bị cấm.
  Khách `g:<id>` vào lại sau thời gian chờ là identity mới ⇒ không mang theo lệnh cấm, nhưng phải qua phòng chờ để
  chủ trì duyệt lại. *(Quyết định của Claude.)*
- Nét lưu `identity` + tên hiển thị lúc vẽ ⇒ tooltip và "hoàn tác nét mới nhất của mình" tính theo identity.
- Người bị cấm: thanh công cụ mờ + dòng "Chủ trì đã tắt quyền vẽ của bạn"; vẫn xem, vẫn kéo/phóng to.
- Đổi chủ trì không làm mất danh sách cấm.

**Người vào muộn / tải lại trang**
- Vào phòng ⇒ đọc metadata (bảng có mở không) ⇒ GET toàn bộ nét đang còn ⇒ vẽ ⇒ sau đó áp các `wb.*` tới.
  Sự kiện đến trong lúc đang GET: xếp hàng theo id, bỏ trùng.

**Lưu vào phiếu khi kết thúc**
- Móc vào đúng chỗ kết thúc phiên đã có: `MeetingOnlineService::stopRecordingsAndFinalize` (được gọi từ cả 3 đường:
  chủ trì / phiếu kết thúc, webhook `room_finished`, đường thứ 3 ~dòng 994) ⇒ cùng định nghĩa "phiên" theo
  `session_started_at` như ghi âm, chạy sau commit, chạy lại không tạo ảnh trùng (khoá theo phòng + phiên).
- Bảng có ≥ 1 nét ⇒ BE dựng ảnh ⇒ lưu tệp (cùng đĩa `RecordingDisk` với ghi âm) ⇒ ghi bảng mới
  `meeting_online_whiteboard_snapshots` (room, meeting, session_started_at, file_key, kích thước, số nét). Phiếu
  hiển thị trong **cùng khối với ghi âm** ("Ghi âm & bảng trắng"), ai xem được ghi âm thì xem được ảnh bảng. Tên
  "Bảng trắng – HH:mm dd/mm/yyyy". Không dùng `MeetingAttachment` (chỉ có loại Báo cáo / Chuẩn bị).
  *(Quyết định của Claude sau rà soát.)*
- Sau khi lưu ảnh: xoá nét của phiên (cuộc họp sau của cùng phiếu bắt đầu bảng trống). Phòng trống ngắn giữa chừng
  ⇒ LiveKit báo `room_finished` ⇒ coi là hết phiên, giống ghi âm hiện tại.
- **Định dạng ảnh: SVG dựng ở máy chủ** (PHP ghép chuỗi, giữ đúng nét/chữ tiếng Việt, không cần thư viện vẽ; prod có
  GD nhưng nét dày không khử răng cưa). Ở phiếu hiển thị như ảnh; nút "Tải PNG" chuyển ở trình duyệt.
  *(Quyết định của Claude — user nói "ảnh", SVG xem như ảnh; nếu cần PNG gốc trên máy chủ thì đổi sang GD.)*
- Khung ảnh = hình bao mọi nét + lề 40 px, tối đa 8000×8000 (vượt thì thu tỉ lệ).

**App TPE (chỉ xem)**
- Khi bảng mở: khung chính app hiện bảng (vẽ bằng `CustomPainter` từ cùng dữ liệu nét + `wb.live`), kéo/phóng to
  bằng ngón tay, không có công cụ. PiP: hiện video như cũ, không hiện bảng.
- Phiếu Meeting trên app: nếu app đang có chỗ hiện ghi âm của phiếu thì thêm ảnh bảng (SVG, `flutter_svg`) ở đó; nếu
  chưa có thì GĐ5b KHÔNG làm phần này (chỉ xem bảng khi đang họp).

## 5. Dữ liệu (đề xuất cho người làm)

- Bảng `meeting_online_whiteboard_items`: `id`, `meeting_online_room_id`, `session_started_at`, `identity` + `display_name` (người vẽ), `client_uid` (uuid client sinh, chống gửi trùng), `kind`
  (`pen|line|arrow|rect|ellipse|text`), `data` JSON (điểm/toạ độ, màu, độ dày, chữ), `created_at`, `deleted_at`,
  `deleted_by_identity`.
- Cấm vẽ: bảng `meeting_online_whiteboard_bans` (xem mục 4). Trạng thái mở bảng: cột trên `meeting_online_rooms`.
- Ảnh cuối phiên: bảng `meeting_online_whiteboard_snapshots` (xem mục 4).
- Giới hạn chống quá tải: ≤ 2.000 điểm/nét, điểm gửi dạng mảng số nguyên phẳng `[x1,y1,x2,y2,…]` (toạ độ làm tròn)
  ⇒ nét lớn nhất ~12 KB, dưới giới hạn gói RELIABLE của LiveKit; BE từ chối payload `wb.item.added` > 15 KB. Chữ
  ≤ 500 ký tự, ≤ 5.000 nét/phiên, ≤ 10 nét/giây/người (429). GET bảng trả một lần (không phân trang, nginx nén gzip).
- Nét do chính mình vẽ hiện ngay ở máy mình; khi `wb.item.added` về có cùng `client_uid` ⇒ thay bản tạm bằng bản máy
  chủ (lấy id thật). Lỗi lưu (403 bị cấm / 429) ⇒ gỡ bản tạm + báo.

## 6. Sự kiện & API (phác)

- `GET  …/whiteboard` ⇒ `{open, items[], banned_identities[]}`
- `POST …/whiteboard/open` · `POST …/whiteboard/close` (chủ trì) · `POST …/whiteboard/clear` (chủ trì)
- `POST …/whiteboard/items` (thêm nét) · `DELETE …/whiteboard/items/{id}` (tẩy / hoàn tác)
- `POST …/participants/{id}/draw-ban` `{banned: bool}` (chủ trì)
- Phát qua `sendData`: `wb.opened`, `wb.closed`, `wb.item.added`, `wb.item.removed`, `wb.cleared`, `wb.ban.changed`.
- Client ⇄ client (lossy, chỉ nhân viên): `wb.live {stroke_uid, kind, points|shape, color, width}`, `wb.live.end`.
- Xác thực giống chat của phòng: nhân viên theo JWT, khách theo token khách GĐ2.

## 7. Ràng buộc

- Chỉ cổng TPE (PHP 8.1), Nuxt 2 / Vue 2, LiveKit 1.13, livekit-client 2.23.
- Không làm chậm phần thoại/video: nét đang vẽ gửi lossy, throttle; bảng chỉ dựng lại phần thay đổi.
- Webhook: đã có lọc sớm `public/livekit-webhook.php` — `room_finished` vẫn được chuyển vào Laravel (không phải sửa lọc).
- Quy tắc dự án: FE phải kiểm bằng Playwright đo DOM; quyền phải test cả có/không quyền (chủ trì / người thường / khách
  / người bị cấm).

## 8. Việc để người làm tự quyết

- Thuật toán làm mượt nét, cách chia lớp Konva, phím tắt phụ.
- Cấu trúc JSON `data` cụ thể từng loại nét (miễn đủ để dựng SVG ở máy chủ và vẽ ở app).
- Chia GĐ5a (BE + web) và GĐ5b (app xem).
