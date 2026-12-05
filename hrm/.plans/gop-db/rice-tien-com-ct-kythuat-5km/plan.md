# Tiền hỗ trợ cơm: phiếu công tác kỹ thuật ≥ 5km + thiết lập theo danh sách nhân sự — @cuong61n

Code nằm ở worktree chung `HRM/worktrees/gop_db-api` + `gop_db-client` (nhánh `gop_db`, chưa commit). Ban đầu làm ở worktree riêng `com5km-*` — 30/11 đã chuyển sang worktree gop_db theo yêu cầu "sửa thẳng gop_db + test :3002", worktree/nhánh riêng đã gỡ.
Yêu cầu (30/11/2026): (1) phiếu công tác kỹ thuật, khoảng cách từ 5km trở lên thì không tính tiền cơm; (2) tab "Thiết lập khi không ăn cơm" cho chọn thêm danh sách nhân sự (hiện chỉ chọn theo chức vụ).

## Hiện trạng (đã đọc code)
- Tiền hỗ trợ cơm khi không đăng ký ăn tính bằng lệnh `rice:store-rice-subsidy` (`app/Console/Commands/Rice/StoreRiceSubsidy.php`), chạy cho ngày hôm qua.
- Đang loại NV đi công tác > 40km (đường chim bay từ trụ sở TPE `config('rice.place_lat_tpe/lng')`) cho: Phiếu đi công tác (`business_trip_assigns`), Phiếu giao việc trong ngày (`job_assignment_notes`), Phiếu giao công tác **khác** (`assign_requests` type=2, business_type=2). **Phiếu công tác kỹ thuật (business_type=1) chưa được xét** — địa điểm của loại này nằm ở `assign_business_tasks.places` (JSON), không ở `assign_requests.place_lat`.
- Người được tính tiền = tất cả công ty / tất cả chức vụ của công ty / chức vụ được chọn.

## Phase 1 — BE (hrm-api)
- [x] Config ngưỡng khoảng cách: `rice.distance_no_subsidy_km` = 40, `rice.technical_trip_distance_no_subsidy_km` = 5
- [x] `StoreRiceSubsidy`: thêm phiếu công tác kỹ thuật (type=2, business_type=1, trạng thái thuộc `PCT_APPROVED_STATUSES`), lấy toạ độ ở `assign_business_tasks.places` + `assign_requests.place_lat/places`; khoảng cách **≥ 5km** ⇒ không tính tiền
- [x] Thiết lập mới `not_eating_employee_ids` (JSON id `employees`, lưu ở `rice_settings`) + validate `exists:employees,id` + trả kèm nhãn `not_eating_employees` (NV đã nghỉ vẫn hiện, có 🔒)
- [x] Lịch sử thiết lập: tên trường "Nhân sự được tính tiền cơm khi không đăng ký", giá trị hiển thị tên NV
- [x] `StoreRiceSubsidy`: NV nằm trong danh sách nhân sự ⇒ đủ điều kiện (cộng thêm vào điều kiện theo công ty/chức vụ)

## Phase 2 — FE (hrm-client)
- [x] `pages/rice/setting/components/RiceNotEating.vue`: thêm mục "Nhân sự được tính tiền cơm khi không đăng ký ăn" — `V2BaseSelect` chọn nhiều, copy pattern từ `AgentQuick.vue` (mergeSaved + toIds)
- [x] `pages/rice/setting/index.vue`: luôn gửi mảng `not_eating_employee_ids`, bỏ `not_eating_employees` (nhãn) khỏi payload

## Phase 3 — Kiểm (30/11/2026, DB local, chạy lệnh thật trong transaction rồi rollback)
- [x] Chạy lệnh trên DB local với ngày có phiếu kỹ thuật: NV có phiếu ≥ 5km bị loại, < 5km vẫn tính
- [x] Lưu thiết lập có/không danh sách nhân sự, mở lại thấy đúng, lịch sử ra tên

Kết quả kiểm (ngày 2026-07-24, NV rice #1809 vốn được tính tiền):
- Không phiếu → tính tiền · PCT kỹ thuật 4,9km → tính · 5,0km → tính (đường chim bay ra 4,99… do làm tròn toạ độ test) · 5,2km → KHÔNG · 12km trạng thái 11 (đã lập ĐNTT) → KHÔNG · 12km chờ duyệt → tính
- PCT khác 20km → tính, 45km → KHÔNG (luật 40km cũ giữ nguyên)
- NV rice #7 (chức vụ không nằm trong thiết lập): ngoài danh sách → 0, có trong danh sách nhân sự → 1
- Lưu thiết lập qua SettingService: trả id + nhãn chuẩn NV; lịch sử "Nhân sự được tính tiền cơm khi không đăng ký" ghi tên NV; lưu y nguyên không sinh lịch sử; xoá hết → "-"; id không tồn tại → 422 "Không tồn tại"
- FE: chưa test trên trình duyệt (chờ user quyết)

## Phase 4 — Đo từ "Nơi xuất phát" của phiếu kỹ thuật (user chốt 30/11/2026)
- [x] (30/11/2026) `StoreRiceSubsidy`: phiếu kỹ thuật đo khoảng cách từ `assign_config_place_origins` theo `assign_requests.place_origin_id`; nơi xuất phát trống / đã xoá khỏi cấu hình ⇒ đo từ trụ sở (config). `calculateDistance()` nhận thêm toạ độ gốc (mặc định vẫn trụ sở → 3 loại phiếu còn lại không đổi)
- [x] (30/11/2026) Đối chiếu prod (chỉ đọc, DB hrm_erp_gop): phiếu KT từ 09/2026 trỏ nơi xuất phát 28 (189 PTT) 886 · 29 (Km15) 240 · 21 (VP Sài Gòn) 120 · 27 (CN Vinh) 13; còn 89 phiếu cũ trỏ id 9/12 đã xoá ⇒ rơi về trụ sở
- [x] (30/11/2026) Kiểm lại toàn bộ ca cũ (không đổi) + ca mới: nơi xp Km15 cách 3km về phía nam (8,6km tới trụ sở) → VẪN tính; cùng điểm nhưng không có nơi xp → KHÔNG tính; Km15 cách 6km → không; VP Sài Gòn cách 3km → tính, 8km → không; nơi xp đã xoá 4km → tính, 6km → không

## Phase 5 — Test kỹ (30/11/2026, user yêu cầu "test thật kỹ")
- [x] BE chặn thêm: gửi `not_eating_employee_ids = null` ⇒ lưu `[]` kiểu mảng (trước đó lần đầu gửi null sẽ tạo dòng thiết lập kiểu string); id chuẩn hoá về số, bỏ trùng
- [x] So sánh CẢ NGÀY code cũ (origin/gop_db) vs code mới, bật "Tất cả công ty": 24/07 (260→226), 21/07 (291→251), 25/06 (289→252), 15/07 (270→235), 23/06, 09/06, 07/11 — mọi người bị loại đều có PCT KT ≥5km tính từ nơi xuất phát; không ai có PCT KT ≥5km mà vẫn được tính tiền; không ai được thêm sai
- [x] So sánh cả ngày có danh sách nhân sự [13,25,31,33,34,35,1139,999999999]: chỉ thêm đúng người trong DS (24/07 +1, 21/07 +2); id không tồn tại bỏ qua; người vốn đủ ĐK không bị tính 2 suất
- [x] 36 ca biên (1 NV, transaction rollback): phiếu nhiều ngày / kết thúc hôm trước / bắt đầu hôm sau; nhiều công việc, nhiều địa điểm/công việc; places rỗng/chuỗi rỗng/JSON hỏng/thiếu lat; không công việc; đầu phiếu có place_lat; trạng thái 1,6 (tính) và 3,5,7,8,9,10,11 (không tính); phiếu đề xuất; phiếu người khác; nơi xp lat rỗng; 2 phiếu gần+xa; PCT khác 10/30km vẫn theo 40km; DS + đi KT 8km vẫn không tính; DS rỗng / "null" / id chuỗi; đã đăng ký cơm / đăng ký rồi huỷ — 36/36 đúng
- [x] API HTTP (:8003): không quyền `rice.thong_so_quan_ly_com.configure` ⇒ 403; trùng id / id không tồn tại / chuỗi / object ⇒ 422 gắn đúng trường; payload thiếu key (FE cũ) không xoá dữ liệu; lưu y nguyên không sinh lịch sử
- [x] UI Playwright :3002 (namdangit): hiện tên chuẩn "Tên - Mã phòng - Mã NV", NV đã nghỉ có 🔒; thêm/bỏ người ⇒ Lưu ⇒ toast thành công, payload chỉ gửi mảng id; F5 vẫn đúng; popup Lịch sử ghi tên cũ → mới mỗi người 1 dòng; bỏ hết ⇒ lưu [] và lịch sử "→ -"; thiết lập khác không đổi
- [x] Rà app TPE_APP: chỉ đọc vài cột thiết lập (get-column, location), không có màn thiết lập ⇒ không phải sửa
- [x] Trả DB local về nguyên trạng (restore bảng rice_setting* từ bản sao lưu trước test)
- Ghi nhận ngoài phạm vi (KHÔNG sửa): `LogModal.vue` có sẵn cảnh báo Vue "mutating prop dataLog"; PCT khác (business_type=2) chỉ xét đúng trạng thái 3

## Phase 6 — Đẩy lên prod (30/11/2026, user yêu cầu)
- [x] Commit qua worktree tạm sạch từ origin/gop_db (worktree chung đang có sửa dở của phiên khác), push `gop_db`: api `246ab4087`, client `7cf8fc83a`
- [x] Dọn worktree chung: 7 file đã khớp origin ⇒ checkout, `merge --ff-only origin/gop_db` cả 2 repo; sửa dở của phiên khác giữ nguyên
- [x] Deploy PROD `~/build_tpe.sh` (log `~/build_tpe_20261130_rice5km.log`): BE pull + migrate (không có gì) + route:cache + catalog-sync + restart worker — xong
- [x] FE build prod xong, pm2 hrm-client-tpe online, deployed client `7cf8fc83a` / api `246ab4087`; /rice/setting 200, config prod đọc được 5/40 km

Trạng thái: ĐÃ DEPLOY PROD 30/11/2026. Lệnh rice:store-rice-subsidy tự chạy theo lịch — từ lần chạy tới, phiếu công tác kỹ thuật ≥5km tính từ nơi xuất phát sẽ không được tính tiền cơm.

## Phase 7 — Điều tra "đã thiết lập tính tiền cơm mà báo cáo không tính" (01/12/2026, user chuyển tin nhắn của chị Lý)
- [x] 01/12 Đọc code: ô "0-H" ở Báo cáo cơm chi tiết = đăng ký cơm thường bị HUỶ (status_regular=2), không phải tiền cơm; tiền hỗ trợ hiện bằng dòng "(TC)" lấy từ `rice_registration_rice_supports`, bảng này chỉ do lệnh `rice:auto-store-rice-subsidy` ghi, lịch 02:00 hằng ngày (RiceKernel), quét từ đầu tháng tới hôm nay, bỏ qua ngày có `timesheet_summaries.labour_day <= 0`
- [x] 01/12 Đối chiếu PROD (chỉ đọc qua tinker): thiết lập "Nhân sự được tính tiền cơm khi không đăng ký" lưu 30/11 15:45 (13 NV kho LN/KTCN, gồm Nguyễn Văn Thường 11510112, Bùi Văn Phát 12010253); lần chạy 01/12 02:01 đã sinh (TC) 36,000 cho 24/11, 26/11 của 2 người này ⇒ thiết lập theo DS nhân sự ĐANG ăn trên prod
- [x] 01/12 Ngày 01/12: 2 người đã huỷ cơm (đủ ĐK) nhưng labour_day ngày 01/12 hiện = 0 (ngày chưa kết thúc/chưa tổng hợp công) ⇒ chưa có (TC). Các ngày 02–08/12 là ngày tương lai, chưa tính. Không phải lỗi — 02:00 ngày 02/12 job tự tính lại 01/12 nếu ngày đó có công
- [x] 01/12 Ghi nhận: thiết lập chức vụ cty TPE bị lưu lại 09:40 01/12 (không có "Nhân viên Kho hàng") — không ảnh hưởng vì NV kho được tính qua DS nhân sự đích danh
- [ ] Sáng 02/12 kiểm lại báo cáo: ngày 01/12 của các NV trong DS đã hiện (TC) chưa

## Phase 8 — PCT không có chấm công vẫn xét tiền cơm (05/12/2026, @junfoke)
- [x] 05/12/2026 — Xử lý yêu cầu bổ sung điều kiện tiền cơm: có phiếu công tác (PCT khác > 40km, PCT kỹ thuật từ 5km) nhưng nhân viên **không có ít nhất 1 dữ liệu chấm công theo phiếu đó** thì vẫn xét hỗ trợ tiền cơm như ngày không có PCT. `StoreRiceSubsidy.php`: trước khi xét khoảng cách, bỏ qua các phiếu mà nhân viên không có lượt chấm công nào gắn với phiếu (xét trên **cả phiếu, của riêng nhân viên đó** — user chốt; không xét theo từng ngày); đọc chấm công bằng 1 truy vấn gom cả ngày. Chưa áp cho phiếu đi công tác cũ bên Chấm công và phiếu giao việc (vẫn chặn như trước). Thử local trong transaction rồi hoàn tác: ngày 06/11 + 07/11 kết quả như cũ với thiết lập local; bật tạm "áp dụng toàn công ty" ngày 06/11 thêm đúng 1 người (NV 948, phiếu 14801 cách 144,6km, không chấm công), 4 người khác vẫn bị chặn đúng vì còn PCT kỹ thuật khác cùng ngày có chấm công.
- [x] 05/12/2026 — Đưa lên `develop` (user: "commit vào dev, cần check dev trước"): `develop` chậm origin 7 commit → fast-forward; file tiền cơm trên `develop` thiếu commit 03/12 `069223cf3` (bỏ ngày lễ / cắt phép / không thực đơn). User bảo merge `gop_db` vào `develop` nhưng merge vướng 34 file xung đột (phần lớn không phải code của mình) ⇒ dừng hỏi, chỉ cherry-pick. Đã push `develop`: api `939c81fc7` (PCT không chấm công) + `487bdd166` (cherry-pick `069223cf3`).
- [ ] `gop_db` CHƯA có `939c81fc7` — khi cần lên bản chính thì cherry-pick sang. Tính lại ngày cũ: `php artisan rice:store-rice-subsidy <từ ngày> <đến ngày>`.
