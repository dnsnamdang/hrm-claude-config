# SDD ledger — plan: /Users/dnsnamdang/Documents/DNSMEDIA/websites/ERP-HRM/HRM/.plans/agent-chat/chat/goi-thoai-video/plan.md
Spec: HRM/.plans/agent-chat/chat/goi-thoai-video/design.md (ĐÃ DUYỆT 25/11). Phạm vi chạy: CHỈ GĐ1 (Task 1–7). GĐ0 xong (spike.md), GĐ2–5 chưa chi tiết.
Worktree: /Users/dnsnamdang/Documents/DNSMEDIA/websites/wt-goi-dien/hrm-api · nhánh gop_db-chat-goi-dien · BASE0 = ce975a34f (origin/gop_db)
DB local db_gop_6_11: đã chạy 5 migration pending của origin/gop_db (user chọn "2", 25/11). Baseline ChatRealtimeTest 4/4 xanh.

## Rulings (pre-flight)
- Ruling: KHÔNG commit (user + CLAUDE.md cấm commit khi chưa yêu cầu). Ranh giới task = INDEX: task xong + review sạch ⇒ controller `git add -A` (stage, không commit). Diff task N = `git diff` (unstaged) + file untracked mới. — vì user cấm commit — sai thì: chỉ mất tiện lợi, không mất code.
- Ruling: Task 3 tạo sẵn 2 job khung `ExpireRingingCall` + `RingCallPush` (handle rỗng) để dispatch biên dịch được; Task 5/6 điền thân. — thứ tự task phụ thuộc ngược — sai thì: sửa nhỏ.
- Ruling: `CallService::finalize()` tạo ở Task 4 (đổi trạng thái atomic + idempotent + socket); Task 5 bổ sung tin lịch sử + lockForUpdate + cancel push. — Task 4 cần finalize để test hủy/cúp — sai thì: sửa nhỏ.
- Ruling: Task 6 KHÔNG sửa `FCMService::sendMany` (luôn dựng notification ⇒ không data-only). `RingCallPush` tự dựng thân message FCM v1 data-only (`android.priority=high`, `ttl="45s"`, mọi giá trị data là STRING) rồi gọi thẳng `FcmConcurrentSender::send($messages)`. — tránh đụng hàm dùng chung (phải hỏi user) — sai thì: push Android hỏng, phát hiện ở GĐ4.
- Ruling: Unit test đặt `Modules/Assign/Tests/Unit/LiveKitTokenTest.php` (thư mục Unit phẳng như hiện có), không tạo Unit/Chat/. — theo khuôn có sẵn.
- Ruling: PHP 7.4 tương thích (local 7.4.33): cấm match/enum/readonly/named args/nullsafe ?->. Chạy test: `php -d error_reporting=0 vendor/bin/phpunit <file>` (bỏ cảnh báo imagick của máy).

## Pre-flight table
| Cặp / task | Chia sẻ | Kết quả |
|---|---|---|
| T1→T3..T7 | Entity ChatCall/Participant/Device, config chat_call, ChatCallAccess | khớp tên ở Interfaces |
| T2→T3,T4,T7 | LiveKitToken::forJoin | khớp |
| T3→T4,T5,T7 | CallService::payload, CallSocket::emit, routes nhóm calls | khớp |
| T3↔T5/T6 | dispatch job chưa tồn tại | Ruling job khung ở T3 |
| T4↔T5 | finalize() | Ruling tách phần |
| T5 | sửa PushChatMessage (bỏ qua type call trừ missed/cancelled) | file dùng chung của chat — trong phạm vi user cho phép |
| T6 | FCMService::sendMany | Ruling không sửa |
| T7 | index chat_call_participants(employee_id, call_id) — T1 chỉ khai (employee_id,status) | Ruling: T1 khai THÊM index (employee_id, call_id) |
| Mỗi task | test liệt kê khớp code mô tả | OK; bước "Commit" thay bằng ruling không commit |

## Tasks
Task 1: dispatched implementer (sonnet) — agent a97b2e069c2f644f9; BASE = working tree sạch tại ce975a34f
Task 1: implementer DONE; migration 2026_11_30_000001 đã chạy db_gop_6_11; test 5/5; review dispatched (a6b0f1ee). Lưu ý cho T6: config('chat_call.apns.bundle_ids') lấy cả mảng rồi [$bundle] (khoá có dấu chấm).
Task 1: complete (staged, review clean). ⚠️ đã tự kiểm: BaseModel hook company_id có hasColumnCached ⇒ bỏ qua; ChatMessage/ChatConversationMember cũng extends BaseModel ⇒ activity log là khuôn có sẵn. Minor ghi nhận: chưa test schema/quan hệ; voip_token varchar(255) unique OK với MySQL 8 DYNAMIC (prod 8.0.46).
Task 2: dispatched implementer (sonnet)
Task 2: implementer DONE 5/5; controller kiểm token PHP với LiveKit 1.13.11 thật: /rtc/validate 200, sửa 1 ký tự 401. Review dispatched.
Task 2: complete (staged, review clean). ⚠️ kiểm: khoá config livekit.key/secret/token_ttl có thật. Minor ghi nhận: json_encode false với UTF-8 hỏng; exp không bắt buộc; thiếu test ngưỡng skew/alg khác. Webhook sha256 sẽ đối chiếu webhook thật ở Task 5.
Task 3 rulings:
- Ruling: khoá dùng `Cache::lock('chat_call:start', 5)->block(3)` trên store MẶC ĐỊNH (FileStore có LockProvider; prod CACHE=file, 1 máy) thay vì ép `Cache::store('redis')` — test fake Redis facade sẽ làm hỏng lock redis; prod 1 server nên file lock đủ — sai thì: nhiều máy chủ sau này phải đổi sang redis.
- Ruling: "Sau commit" = `DB::afterCommit` (khuôn MessageService). Queue cho RingCallPush dùng cùng cách PushChatMessage chọn hàng (config assign.chat_push_queue), không env() trực tiếp.
- Ruling: người nhận bận ⇒ tạo bản ghi chat_calls status=busy (+2 participants) ngay, trả 409 {status:'busy', call}; socket `call.busy` cho người gọi. Tin lịch sử cho cuộc busy do Task 5 thêm (Task 5 phải gọi tạo tin cho cả busy).
- Ruling: 423 khi NGƯỜI GỌI đã ở cuộc active (kể cả là callee đang đổ chuông) — khớp Review Focus 1.
Task 3: dispatched implementer (sonnet)
Task 3: implementer DONE 8/8 (+ChatRealtime 4/4). Concerns: response bọc data; thiếu key LiveKit ⇒ cuộc ringing đã tạo + 500; không RED thật. Review dispatched (opus).
Task 3 review: Spec ✅ · Changes requested. Important: thiếu key LiveKit ⇒ cuộc đã ringing + đổ chuông + 500 + người gọi kẹt 423.
Ruling: nâng Minor 2 (lock timeout trả 423 trùng "đang bận") và Minor 3 (callee của cuộc busy ghi ringing) lên Important — vì là hợp đồng FE + nghĩa dữ liệu lịch sử Task 5/7 — sai thì: thêm 1 vòng sửa nhỏ.
Task 3: minor (deferred): employee_id thiếu min:1; khoá toàn hệ thống chat_call:start (ổn với quy mô hiện tại); response bọc data (FE GĐ2 đọc data.*); prod CACHE_DRIVER cần là file/redis 1 máy.
Task 3: fix round 1 — FIX_BASE = index (đã stage bản review); diff sửa = unstaged.
Task 3: fix round 1/5 (3 addressed, 0 open). Task 3: complete (staged, review clean). ⚠️ STATUS_MISSED có trong ChatCallParticipant (controller kiểm); test 10/10 controller chạy lại.
Task 4 rulings:
- Ruling: Task 4 tạo `CallService::finalize(ChatCall $c, string $status, string $reason): bool` (UPDATE atomic WHERE status IN ACTIVE, trả true nếu chính lượt này chốt; idempotent; cập nhật participants; ghi ended_at/duration; socket `call.<status>` cho 2 người SAU commit; gọi `RingCallPush::cancel($id)` sau commit). Task 5 thêm tin lịch sử + lockForUpdate vào finalize.
- Ruling: `RingCallPush::cancel(int $callId): void` static, tạo khung rỗng ở Task 4, Task 6 điền.
- Ruling: participant: accept ⇒ callee joined (+answered_device, joined_at); decline ⇒ callee declined; cancel ⇒ callee missed; hangup/ended ⇒ ai đang joined thành left (left_at).
Task 4: dispatched implementer (sonnet)
Task 4: implementer DONE (Flow 12/12, Start 10/10, Realtime 4/4). finalize có tham số thứ 4 $from. Review dispatched (opus).
Task 4: complete (staged, review clean). minor (deferred): accept tạo token sau commit (đã pre-check config); finalize không ghi updated_by; test dùng reason 'caller_cancel' lệch 'caller_cancelled'; finalize quote $now vào DB::raw (giá trị server).
Ruling: Minor "payload thiếu answered_device" đưa vào Task 5 (FE cần phân biệt máy nào bắt) — rẻ.
Task 5 rulings: tin lịch sử tạo trong finalize CHỈ khi UPDATE trúng 1 dòng, cùng transaction; cuộc busy (tạo ở start) cũng tạo tin; giữ tham số $from; webhook không auth, tra call theo room_name; ExpireRingingCall ⇒ finalize(missed,'timeout',[ringing]).
Task 5: dispatched implementer (sonnet)
Task 5: implementer DONE; controller chạy lại 8 bộ test xanh (ghi cuối report). Review dispatched (opus).
Task 5 review: Spec ✅ · Approved, nhưng Important ⚠️: participant_left chốt ended ngay ⇒ tải lại trang / vào lại cùng identity làm rớt cuộc, trái spec (30s) và phá nút "Vào lại" (calls/active cấp token để vào lại).
Ruling: xác nhận là lỗi thật, mở fix round 1: participant_left ⇒ KHÔNG chốt ngay; dispatch job `CheckCallPresence($callId)` trễ 30s, job hỏi LiveKit RoomService ListParticipants (Twirp, token roomAdmin) — còn < 2 người (theo identity caller/callee) thì finalize(ended,'participant_left',['ongoing']); LiveKit lỗi/không gọi được ⇒ không chốt (để room_finished lo). Kèm nâng Minor 2 (chặn forward tin call) + Minor 5 (meta['media'] ?? 'audio') — rẻ.
Task 5: minor (deferred): preview danh sách hội thoại chưa phân biệt cuộc nhỡ (FE/presenter GĐ2); cuộc busy tạo tin chưa đọc cho người bận không push (FE vẽ thẻ).
Task 5: fix round 1 dispatched (FIX_BASE = index).
Task 5: fix round 1/5 (3 addressed, 0 open). Controller kiểm forRoomAdmin + ListParticipants trên LiveKit thật: 200. Task 5: complete (staged).
Task 5: minor (deferred, QUAN TRỌNG cho GĐ2): .env local QUEUE_CONNECTION=sync ⇒ delay của ExpireRingingCall/CheckCallPresence bị bỏ qua (chạy ngay ⇒ cuộc gọi bị chốt missed tức thì khi thử tay local). Prod dùng database queue (delay hoạt động). Khi thử tay GĐ2 phải chạy QUEUE_CONNECTION=database + worker, hoặc ghi chú.
Task 6 rulings: RingCallPush tự dựng message FCM v1 data-only (mọi giá trị STRING, android.priority=high, android.ttl="45s"), gửi qua FcmConcurrentSender; topic = env FCM_TOPIC_PREFIX + employee_info_id (EmployeeProfiles::of); KHÔNG gọi NotificationMuteService. handle() chỉ gửi khi call còn ringing. Push data thêm call_uuid (UUID dạng 8-4-4-4-12 suy từ room_name) cho CallKit. APNs ES256: openssl_sign ra DER ⇒ phải đổi sang r||s 64 byte. topic lấy config('chat_call.apns.bundle_ids')[$bundle]['topic'].
Task 6: dispatched implementer (opus — crypto + HTTP/2)
Task 6: implementer DONE (Push 8, Start 10, Flow 12, Finalize 15, Token 6, Config 5). Controller kiểm: 4 file test đều Queue::fake, file gửi có fake sender ⇒ không push thật; log worktree chỉ lỗi giả lập. Review dispatched (opus).
Task 6 review: Spec ✅ · Changes requested. Important: (1) cancel() bắn VoIP call.ended cả khi kết thúc cuộc ĐÃ bắt máy ⇒ iOS rảnh phải báo CallKit giả (nháy màn/cuộc nhỡ ảo); (2) cancel đồng bộ, APNs tuần tự timeout 10s ⇒ request accept/hangup có thể chậm ~20s.
Ruling (fix round 1): cancel chỉ gửi khi cuộc CHƯA từng được bắt (answered_at null) hoặc từ chính accept(); đổi cancel thành job xếp CÙNG hàng với RingCallPush (FIFO ⇒ ended không vượt incoming, request không chờ APNs); APNs timeout 5s/connect 3s. Nâng 2 Minor rẻ: 403 Expired/InvalidProviderToken ⇒ Cache::forget JWT; bundle_id validate `in:` 2 bundle TPE.
Task 6: minor (deferred): POST devices chiếm token người khác (đúng spec); EmployeeProfiles::of gọi 2 lần; caller_avatar có thể là path tương đối (kiểm ở GĐ4 app); prod HTTP/2 đã kiểm ở GĐ0 (curl 7.81 HTTP/2 OK).
Task 6: fix round 1 dispatched.
Task 6: fix round 1 done (Push 9, Flow 14, Finalize 17, Start 10). Controller kiểm log: 29 dòng FCM đều 'Không đọc được FIREBASE_CREDENTIALS' (file không có trên máy) ⇒ không request ra ngoài. Re-review dispatched.
Task 6: fix round 1/5 (4 addressed, 0 open). Task 6: complete (staged).
Ghi cho GĐ4 app: máy iOS vừa bắt máy cũng nhận call.ended (accept gửi cancel) — app bỏ qua theo call_uuid đang active; mọi VoIP push phải báo CallKit; lọc trùng theo call_uuid.
Task 7: dispatched implementer (sonnet)
Task 7: implementer DONE (Query 6/47; all Chat* OK). Review dispatched (sonnet).
Task 7: complete (staged, review clean). minor (deferred): const MISSED_FOR_CALLEE giữa class; next_before_id khác null khi trang đầy đúng limit.
Final review (opus): Ready with fixes. I1 không có lưới cho cuộc kẹt; I2 tin lịch sử tính chưa đọc cả khi đã nghe/từ chối; I3 VoIP call.ended tới chính iPhone vừa thao tác; I4 Expire/CheckPresence ở hàng mặc định hrm (tpe-worker chung) ⇒ trễ.
Controller kiểm I1(a): LiveKit thật trả 200 {"participants":[]} cho phòng không tồn tại (đã thử lúc Task 5) ⇒ presence sẽ chốt được; vẫn xử lý thêm 404/not_found.
Ruling: fix wave gồm I1–I4 + M1 (thời lượng trừ ân hạn khi chốt qua presence/room_finished) + M2 (track_published CAMERA ⇒ media=video, spec §6.3.8) + M3 (DeleteRoom sau finalize) + M7 (participant_left khi ringing của người gọi ⇒ kiểm presence ⇒ cancelled) + M8 (busy: caller participant left) + T4 updated_by + T4 reason test. — các mục đụng hợp đồng API/dữ liệu, rẻ khi chưa có FE — sai thì: thêm việc sửa nhỏ.
Ruling: KHÔNG sửa M4 (409 EnsureSameCompany — FE phân biệt bằng body), M5 (GĐ2: chỉ vào lại khi bấm), M6 (kiểm app cũ trước khi bật all), M9 (ghi checklist deploy: chat-push numprocs=1), M10 (tải hiện tại ổn) — ghi vào ghi chú GĐ2/GĐ4/deploy.
Final fix wave dispatched (opus).
Final fix wave DONE (11 điểm). Controller kiểm LiveKit thật: DeleteRoom cần roomCreate (thiếu ⇒ 401, đủ ⇒ 200), phòng không có ⇒ 404 not_found. Re-review dispatched.
Final fix wave: re-review All addressed. Controller chạy lại 22 file Chat* + LiveKitToken: tất cả OK (CallFinalize 36, CallFlow 19, CallPush 10, CallQuery 6, CallStart 10, CallConfig 5, Token 6 …).
Ruling (park): Minor "accept hẹn CheckCallPresence recheck=false ⇒ đúng mốc 60s người đang tải lại / iPhone khởi động lạnh có thể bị chốt ended" — để sửa đầu GĐ2 (1 dòng recheck=true) vì không còn vòng sửa — sai thì: cuộc rớt ở giây 60 với người vào phòng chậm.
Ruling (park): withoutOverlapping() của chat:calls-sweep không đặt hạn khoá (khuôn chung Kernel) — sửa cùng đợt GĐ2 (withoutOverlapping(5)) — sai thì: tiến trình chết ⇒ quét ngừng tới 24h.
Ghi chú GĐ2/GĐ4/deploy: M4 409 EnsureSameCompany trùng mã (FE phân biệt bằng body); M5 web chỉ vào lại khi bấm; M6 kiểm app Android cũ nhận data kind=call trước khi bật all; M9 worker chat-push giữ numprocs=1; local QUEUE_CONNECTION=sync bỏ qua delay ⇒ thử tay dùng database + worker; app iOS gửi voip_token khi accept/decline; answered/declined phát thêm conversation.read.
GĐ1: COMPLETE — 34 file, +3,771 dòng, staged (chưa commit) trên gop_db-chat-goi-dien.
