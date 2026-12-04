# Họp trực tuyến trong HRM (thay Teams / Google Meet) — Thiết kế

Ngày: 03/12/2026 · Trạng thái: USER ĐÃ DUYỆT 03/12/2026 · Chưa code

## 1. Mục đích và lý do

Công ty đang họp online bằng Teams và Google Meet, đa số là họp có khách hàng. Dữ liệu cuộc họp (ai vào, nói gì, chat gì)
nằm ở phần mềm ngoài, nhân viên làm việc phân tán nhiều nơi. **Mục tiêu: dữ liệu họp tập trung trong HRM, nhân viên chỉ
dùng một phần mềm.**

Số liệu thật (DB local `db_gop_6_11` — bản sao dữ liệu thật đầu tháng 11, không phải prod hiện tại), phiếu Meeting hình thức Online:
- ~1.280 cuộc từ 07/2026; 300–570 cuộc/tháng; **99% có khách hàng**.
- Nhân viên mỗi cuộc: đa số 2 (+ khách), lớn nhất 21. Thời lượng phổ biến 30'–2h.
- Giờ cao điểm: 10–15 cuộc bắt đầu trong cùng 1 giờ.
- Chỉ **4/1.282 phiếu có dán link họp** ⇒ HRM gần như không biết cuộc họp online thực tế diễn ra thế nào.

## 2. Mục tiêu / Không làm / Thất bại nếu

**Mục tiêu**
- Phiếu Meeting hình thức Online tự có phòng họp + link của HRM.
- Khách hàng vào bằng link trên trình duyệt, không cài app, không tài khoản; qua phòng chờ.
- Trong phòng: thoại, video, chia sẻ màn hình (từ máy tính), chat, danh sách người tham gia.
- Ghi âm ⇒ tự đưa vào luồng biên bản AI (Whisper) có sẵn của phiếu.
- Sau họp, phiếu có: nhật ký vào/ra, toàn bộ chat, file ghi âm, biên bản AI.

**Không làm (đợt này)**
- Họp không gắn phiếu Meeting ("Họp ngay" từ nhóm chat) — user chốt chỉ làm từ Meeting.
- Ghi hình / ghi màn hình chia sẻ (user chốt chỉ ghi âm).
- Chia sẻ màn hình từ app điện thoại; chia phòng nhỏ; bảng trắng; phụ đề trực tiếp; gọi vào bằng số điện thoại.
- Cổng khác ngoài TPE (theo nguyên tắc tính năng mới chỉ làm cổng TPE trước).

**Thất bại nếu** (dù chạy được)
- Khách gặp khó khi vào (phải cài gì, đăng nhập gì, link lỗi) ⇒ nhân viên quay lại Teams/Meet.
- Người lạ có link vào thẳng phòng họp có khách mà không ai duyệt.
- Chất lượng âm thanh/hình kém hơn Meet rõ rệt ở giờ cao điểm.
- Ghi âm mà khách không được báo.
- Logic chỉ nằm ở web, app TPE / app desktop sau này phải làm lại (nguyên tắc AGENT+CHAT: logic ở BE + API dùng chung,
  tính tải cho 1.000–2.000 người).

## 3. Ràng buộc và nền có sẵn

- **LiveKit tự dựng đã chạy prod**: `wss://call.eteksofts.com` (IP công khai .23 → VM .104, 4 vCPU / 8 GB, đường mạng CMC dùng chung).
  Đang phục vụ gọi 1–1 trong Chat. Tài liệu: `HRM/.plans/agent-chat/chat/goi-thoai-video/` (design.md, ha-tang-lenh.md, chay-thu-local.md).
- **Code gọi 1–1 dùng lại được** (origin/gop_db):
  - BE `Modules/Assign/Services/Chat/Call/LiveKitToken.php` (token vào phòng, token quản trị phòng, `roomServiceUrl`, `verifyWebhook`),
    `CallService.php`, `CallSocket.php`; config `config/chat_call.php`.
  - Web `hrm-client`: `components/chat/call/CallWindow.vue` (+ CallMini, CallLayer), `utils/chat/callRoom.js`, `store/call.js`; gói `livekit-client`.
  - App TPE: gói LiveKit Flutter đã có (nhánh develop).
  - Bảng `chat_calls` / `chat_call_participants` gắn cứng `conversation_id` + `employee_id` ⇒ **không** chứa được khách ⇒ họp trực tuyến dùng bảng riêng (§6).
- **Phiếu Meeting** `Modules/Assign/Entities/Meeting/Meeting.php`: `mode_id` (1 Trực tiếp, 2 Online), `online_link`, `is_customer_meeting`,
  `host_employee_id` (chủ trì), `customer_*`, `start_date`/`end_date`, `status`, `workspace_id`.
  Người tham gia: `meeting_employees` (`employee_id`, `name`, `phone`, `role`, `type`, `attendance_status`).
- **Biên bản AI**: `MeetingAiMinuteController@upload` nhận file âm thanh (webm/ogg/mp3/m4a/wav…, tối đa `meeting_ai.max_upload_mb`)
  ⇒ job `TranscribeMeetingAudio` (Whisper trên VPS) ⇒ tách người nói, sửa người nói, xuất Word.
- **Trang không cần đăng nhập** ở hrm-client: `middleware/authenticated.js` có `publicPaths` ⇒ trang khách thêm vào đó.
  Route middleware toàn cục còn `checkPermission`, `menu-visibility`, `modules`, `force-change-password` — trang khách phải đi qua được cả các middleware này.
- Bật/tắt theo kiểu `CHAT_CALL_MODE` (off/pilot/all) để thử với nhóm nhỏ trước khi mở toàn công ty.

## 4. Các phương án đã cân nhắc

1. **Tự làm trên LiveKit đang chạy — CHỌN (user chốt).** Dùng lại máy chủ + code 1–1, giao diện thống nhất web/app,
   dữ liệu sinh ra ngay trong DB HRM. Đổi lại: tự làm giao diện phòng họp / phòng chờ / chat (2–3 tháng, nhiều GĐ),
   phải nâng hạ tầng, tự chịu chất lượng.
2. **Tự dựng Jitsi Meet rồi nhúng.** Có sẵn đủ tính năng nhưng thành 2 hệ thống gọi song song, giao diện lệch, khó tích hợp app TPE,
   dữ liệu chat nằm trong Jitsi phải kéo về ⇒ lệch mục tiêu "tập trung". Loại.
3. **Nối API Teams / Google Meet** (tự tạo link, kéo bản ghi). Rẻ nhất nhưng nhân viên vẫn họp ở phần mềm ngoài, dữ liệu ở
   Microsoft/Google ⇒ trái lý do làm. Loại.

## 5. Hành vi đã chốt

### 5.1 Tạo phòng từ phiếu Meeting
- Phiếu Online cũ (~1.280): không tự gắn link, không chạy bổ sung hàng loạt. Phiếu đã có link dán tay thì công tắc mặc định TẮT và KHÔNG ghi đè link đó. *(Claude chốt)*
- Phiếu chọn hình thức **Online** ⇒ có công tắc **"Dùng phòng họp HRM"**, mặc định BẬT.
  - BẬT: lưu phiếu thì HRM sinh link `https://<domain cổng>/hop/<mã>` và ghi vào `online_link` (để các chỗ đang hiện/in link dùng luôn).
  - TẮT: dán link ngoài như cũ (trường hợp khách mời họp bằng Teams/Meet của họ). *(Quyết định của Claude — user chưa chốt riêng điểm này.)*
- Mã phòng ngẫu nhiên, khó đoán (≥ 10 ký tự), không suy ra được từ id phiếu.
- Phòng LiveKit chỉ tạo khi có người vào đầu tiên (không giữ phòng rỗng).
- Nút "Sao chép link mời" trên phiếu để gửi khách qua email/Zalo (gửi tự động không thuộc đợt này).

### 5.2 Ai vào, khi nào
- Chỉ phiếu trạng thái **Lên lịch** hoặc **Chốt lịch** mới vào họp được; phiếu **Đang tạo** chưa có phòng. *(Claude chốt)*
- Phòng mở từ **15 phút trước `start_date`**. Đến sớm hơn ⇒ trang báo giờ mở.
- Mã link **cố định theo phiếu**: đổi giờ họp thì link cũ đã gửi khách vẫn dùng được, tự theo giờ mới. *(Claude chốt)*
- Hết hạn vào thêm: **`end_date` + 2 giờ**. Người đang ở trong phòng KHÔNG bị cắt khi tới hạn; chỉ chặn người vào mới. *(Claude chốt — tinh chỉnh từ "trong ngày họp" để không cắt cuộc họp kéo dài.)*
- Phiếu chuyển **Hoàn thành** hoặc **Huỷ** ⇒ đóng link, phòng đang mở kết thúc cho tất cả.
- **Nhân viên có tên trên phiếu** (chủ trì + `meeting_employees` có `employee_id`): bấm **"Vào họp"** trên phiếu / lịch / app TPE ⇒ vào thẳng.
- **Nhân viên khác** (không có tên trên phiếu) mở link: vào phòng chờ. Đã đăng nhập thì hiện tên thật + nhãn "Nhân viên"; chưa đăng nhập thì đi như khách. Không cần quyền xem phiếu — link là lời mời. *(Claude chốt)*
- **Khách**: mở link ⇒ nhập tên (bắt buộc) + số điện thoại (không bắt buộc) ⇒ thử camera/mic ⇒ **phòng chờ**.
  Tên khách hiện kèm nhãn **"Khách"** để không giả được tên nhân viên.
- **Duyệt phòng chờ**: chủ trì hoặc bất kỳ nhân viên có tên trên phiếu đang ở trong phòng bấm **Cho vào / Từ chối**; có thông báo + tiếng
  khi có người chờ. Chưa có nhân viên nào trong phòng ⇒ khách chờ và thấy dòng "Đang chờ người chủ trì".

### 5.3 Trong phòng
- Nút: mic, camera, **chia sẻ màn hình** (trình duyệt máy tính), chat, danh sách người tham gia, ghi âm, rời họp.
- Bố cục: có người chia sẻ màn hình ⇒ màn hình chia sẻ to, camera thu nhỏ; không ai chia sẻ ⇒ lưới camera.
- **Quyền chủ trì** (`host_employee_id`): tắt mic người khác, mời người khác ra khỏi phòng, bật/tắt ghi âm, kết thúc cuộc họp cho tất cả.
  Chủ trì chưa vào / đã rời ⇒ quyền này tạm chuyển cho nhân viên có tên trên phiếu vào phòng sớm nhất; chủ trì vào lại thì nhận lại. Chủ trì có thể trao quyền cho người khác trong phòng. *(Claude chốt — để cuộc họp vắng chủ trì vẫn ghi âm được)*
- **Chat trong họp**: chữ + tệp nhỏ; khách gửi được. Chat thuộc riêng cuộc họp, không trộn vào Chat nội bộ.
- **App TPE**: nhân viên vào họp, nghe/nói/bật camera, xem màn hình người khác chia sẻ, chat; không tự chia sẻ màn hình.

### 5.4 Ghi âm ⇒ biên bản AI
- Chủ trì bật/tắt ghi âm. Khi đang ghi: chấm đỏ + dòng **"Cuộc họp đang được ghi âm"** hiện cho mọi người (cả khách), và khách vào
  sau cũng thấy thông báo này ngay khi vào.
- Mỗi cuộc họp ra **một** file ghi âm: các đoạn bật/tắt ghi trong cùng cuộc họp được nối lại khi phòng kết thúc ⇒ tạo **một bản biên bản AI mới**
  của phiếu, đi đúng luồng `TranscribeMeetingAudio` như file tải tay (tách người nói, sửa người nói, xuất Word dùng lại nguyên). *(Claude chốt)*
- Bản mới thành bản hiện hành giống hành vi tải tay hiện nay (`upload()` đặt `is_current=false` cho bản cũ); bản cũ vẫn còn. Nếu phiếu đang có bản
  đang chuyển chữ (upload trả 409) thì bản ghi âm xếp hàng gửi lại sau, không bỏ. Không sửa `MeetingAiMinuteController@upload` (dùng chung) —
  tách phần tạo biên bản thành service dùng chung nếu cần, phải hỏi user trước khi đụng. *(Claude chốt)*
- File ghi âm lưu cùng chỗ và cùng quy tắc với file biên bản AI hiện có.

### 5.5 Sau họp — lưu vào phiếu
- **Nhật ký vào/ra** từng người (nhân viên + khách, mỗi lần vào/ra một dòng, thiết bị web/iOS/Android).
  Hiện ở phiếu như **gợi ý điểm danh**; KHÔNG tự ghi đè `attendance_status` đã nhập.
- **Toàn bộ chat** (xem lại ở phiếu).
- **File ghi âm + biên bản AI** (§5.4).
- Kết thúc: chủ trì bấm "Kết thúc cho tất cả", hoặc người cuối rời phòng, hoặc phiếu Hoàn thành/Huỷ.

## 6. Dữ liệu (hướng, builder chốt tên/cột)

Bảng riêng, không dùng `chat_calls` (không chứa được khách):
- **Phòng họp online**: gắn `meeting_id`, mã link, tên phòng LiveKit, trạng thái, mốc mở/đóng, ai kết thúc.
- **Người tham gia phiên**: `employee_id` HOẶC thông tin khách (tên, số điện thoại), vai trò (chủ trì / nhân viên / khách),
  trạng thái phòng chờ (chờ / cho vào / từ chối, ai duyệt), các mốc vào/ra, thiết bị.
- **Tin chat trong họp**: người gửi (nhân viên hoặc khách), nội dung, tệp.
- **Bản ghi âm**: liên kết sang bản biên bản AI của phiếu.

Khách không có tài khoản ⇒ BE cấp **token phiên khách** ngắn hạn, chỉ dùng cho đúng phòng đó (vào phòng chờ, chat, nhận token LiveKit sau khi được duyệt).

## 7. Hạ tầng

- Ước tính giờ cao điểm: ~15 cuộc × 4–5 người bật camera ≈ 60–75 người ⇒ **~100–200 Mbps** qua máy chủ. Cần đo lại bằng tải giả
  (`lk load-test`) trước khi mở rộng.
- VM .104 (4 vCPU / 8 GB) đang chạy gọi 1–1 ⇒ dự kiến nâng lên khoảng 8 vCPU / 16 GB hoặc tách máy, và xin băng thông cam kết tại CMC.
- Ghi âm cần thêm dịch vụ ghi của LiveKit (Egress). Dịch vụ này ăn CPU ⇒ đo trong GĐ0 trước khi chọn chạy chung hay tách máy.
- Khách ở mạng công ty khác có thể bị chặn UDP ⇒ phải có đường dự phòng TURN/TCP 443 (đang có cấu hình TCP 7881 / TURN 5349 từ đợt 1–1, cần kiểm lại cho khách ngoài).

## 8. Giai đoạn đề xuất

- **GĐ0 — Thử tải + Egress**: đo tải cuộc họp nhiều người trên VM hiện tại, thử Egress ghi âm, chốt cấu hình máy và băng thông.
- **GĐ1 — Họp nội bộ từ phiếu (web)**: tạo phòng/link từ phiếu Online, nhân viên trên phiếu vào thẳng, video/thoại/chia sẻ màn hình,
  chat trong họp, quyền chủ trì, nhật ký vào/ra hiện ở phiếu. Bật `pilot`.
- **GĐ2 — Khách**: trang vào họp công khai, phòng chờ + duyệt, token phiên khách, nhãn "Khách", đóng link theo ngày/trạng thái.
- **GĐ3 — Ghi âm ⇒ biên bản AI**.
- **GĐ4 — App TPE**: nút "Vào họp" trên phiếu/lịch trong app, phòng họp trên app (không chia sẻ màn hình).

Mỗi GĐ có design/plan con trong thư mục này. Code phải được user cho phép rõ ràng từng GĐ.

## 9. Quyết định user đã chốt (03/12/2026)

- Làm trên LiveKit tự dựng (PA1); chỉ làm từ phiếu Meeting; ghi âm (không ghi hình) ⇒ biên bản AI.
- **Phân quyền**: dùng luôn quyền xem phiếu Meeting hiện có cho chat / nhật ký vào-ra / ghi âm của phiếu — KHÔNG thêm mã quyền mới.
- **Chạy thử**: danh sách nhân viên pilot (kiểu `CHAT_CALL_MODE=pilot` + danh sách id) — phiếu có **chủ trì** nằm trong danh sách mới có công tắc "Dùng phòng họp HRM"; `all` thì mọi phiếu Online.
- **Hạ tầng**: Claude làm trên máy chủ hiện có qua SSH như đợt gọi 1–1; user duyệt chi phí + cấu hình máy. Mọi thao tác trên máy chủ vẫn hỏi trước từng bước.

- **04/12/2026 — Ghi âm (GĐ3):** ghi ở máy chủ bằng LiveKit Egress, làm chuẩn 1 lần (không làm bản ghi ở trình duyệt trước); không gấp go-live. Chi tiết cách chạy: plan.md GĐ3.

## 10. Để builder quyết định

- Tên bảng/cột, cấu trúc API, tách module (Assign hay Meeting).
- Chat trong họp đi bằng data channel LiveKit hay socket sẵn có (yêu cầu: tin phải lưu DB phía BE, đọc lại được ở phiếu).
- Cách ghi âm: một luồng âm thanh trộn chung (Room Composite chỉ âm thanh) hay ghi riêng từng người rồi trộn — chọn sau khi đo ở GĐ0.
  Ghi riêng từng người có thể giúp biên bản AI biết chính xác ai nói.
- Giới hạn kích thước tệp chat, số người tối đa mỗi phòng (đề xuất ban đầu 30), độ phân giải/simulcast.
- Dùng lại / tách component từ `CallWindow.vue` cho phòng họp nhiều người.
- Cách đóng phòng khi phiếu Hoàn thành/Huỷ (hook model hay service), xử lý mất mạng / vào lại.

## 11. Giao diện v2 — chốt 03/12/2026 (sau khi user thử tay GĐ2)

User chê: "Giao diện chưa chuyên nghiệp, chưa thể hiện được thương hiệu riêng. Thông tin nhân viên cần hiển thị đủ như ở CHAT."
Mockup: `mockup-giao-dien-v2.html` (+ `call-logo-tanphat.jpg`). User chốt:
- **PA1 nền navy** cho phòng họp (cùng bề mặt cửa sổ gọi 1–1 + trang /hop), logo Tân Phát cố định (`CallBrandLogo`), thanh đầu dùng gradient thanh đầu app.
- **Thông tin NV như CHAT** ở ô hình, danh sách người, phòng chờ, đầu tin chat: ảnh (`EmployeeProfiles::imageOf`, không có ⇒ chữ tắt gradient theo employee_id; khách màu xám cố định), họ tên, **Chức danh (Mã phòng)** (chức danh teal), **chip vàng mã công ty khi khác công ty của PHIẾU HỌP** (user chốt 2-1: so với công ty của phiếu, áp cho mọi người xem kể cả khách), nhãn Chủ trì / Khách / Bạn.
- **Giữ khối "Người chủ trì"** trên trang /hop công khai (ảnh, tên, chức danh (mã phòng)) — user chốt 3-1.
- **Danh sách người tham gia có ô tìm kiếm nhanh** (user yêu cầu thêm): lọc ngay ở FE theo họ tên / chức danh / mã phòng / mã công ty / nhãn, bỏ dấu tiếng Việt, cả panel desktop và tấm trượt mobile; tìm cả trong tab Phòng chờ.
- Không đưa SĐT vào dữ liệu phát cho cả phòng.
- BE: metadata LiveKit (token NV + token khách được duyệt) mang `{role,label,employee_id,title_name,department_code,department_name,company_id,company_code,avatar}` từ `EmployeeProfiles`; `waitingList()` thêm hồ sơ khi dòng chờ có employee_id; API công khai `info` thêm khối chủ trì + `company_id` của phiếu. Không migration.
