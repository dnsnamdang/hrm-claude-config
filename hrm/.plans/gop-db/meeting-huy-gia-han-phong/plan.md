# Đăng ký phòng họp — Hủy + Gia hạn — Implementation Plan — @khoipv

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:executing-plans (user chọn code luôn trong phiên 07/12). Checkbox `- [ ]`.

**Goal:** Thêm nút Hủy phiếu ở cột Hành động + popup Sửa; thêm Gia hạn (kéo dài `end_at` phiếu đang diễn ra, không duyệt).

**Architecture:** Hủy chỉ FE (dùng `cancelItem()` sẵn có). Gia hạn: `isCanExtend()` trên Entity, `extend()` trong `MeetingRoomBookingService` (khoá Room→Booking, luật phòng/giờ tách từ `validateBookingRules()`, chặn trùng Đã duyệt + Chờ duyệt), route `PUT meeting/room-bookings/{id}/extend`, cờ `is_can_extend`; FE popup `ExtendBookingModal.vue`.

**Tech Stack:** Laravel 8 / PHP 7.4 · Nuxt 2 / Vue 2, V2Base components.

**Spec:** `docs/superpowers/specs/gop-db/2026-12-07-meeting-huy-gia-han-phong-design.md`

## Global Constraints
- Nhánh `gop_db` cả 2 repo; KHÔNG commit (user chưa yêu cầu).
- Không migration. Không `checkPermission` cho route extend (chặn theo actor người đặt/chủ trì).
- Lỗi nghiệp vụ dạng `ValidationException` gắn field `end_at` (controller đã có `responseValidationError`); trạng thái sai → 423; sai người → 403.
- Ngày gửi lên BE dạng `YYYY-MM-DD HH:mm:ss` (không dd/mm/yyyy).
- Nút: Gia hạn `ri-time-line` (thường), Hủy phiếu `ri-forbid-line` danger; thứ tự footer Lưu → Hủy phiếu → Đóng (button-convention mục 5).

## Review Focus
1. Gia hạn vướng phiếu **Chờ duyệt** của người khác → 422 tại `end_at`, câu nêu tên phiếu.
2. `end_at` mới ≤ `end_at` cũ → 422.
3. Phòng cần duyệt + khung trống → gia hạn ngay, phiếu vẫn Đã duyệt.
4. Phiếu đã hết giờ / chưa tới giờ / `source = 2` → không có nút, gọi API → 423.
5. `validateBookingRules()` sau khi tách: đăng ký mới vẫn báo "thời điểm đã qua" + "hạn đặt trước" như cũ.

---

### Task 1: BE — tách luật phòng/giờ khỏi `validateBookingRules()`
**Files:** Modify `hrm-api/Modules/Meeting/Services/MeetingRoomBookingService.php` (~1455-1533)
- [x] Thêm `public function validateRoomTimeRules(MeetingRoom $room, Carbon $startAt, Carbon $endAt, $bookerCompanyId, $regulation): void` chứa mục 5 (phòng hoạt động), 6 (chéo công ty), 2 (giờ cửa / 72h). `validateBookingRules()` giữ mục 3, 4, 7 và gọi hàm con đúng vị trí cũ → thứ tự lỗi không đổi.
- [x] Verify: `php -l`; smoke tinker gọi `validateBookingRules` với start quá khứ → vẫn ném `start_at` "Không thể đặt phòng cho thời điểm đã qua".

### Task 2: BE — Gia hạn
**Files:** Entity `MeetingRoomBooking.php`, Service, Controller, `Routes/api.php`, Request mới `MeetingRoomBookingExtendRequest.php`, 2 Resource.
**Interfaces (Produces):** `MeetingRoomBooking::isCanExtend(): bool`; `MeetingRoomBookingService::extend(MeetingRoomBooking $b, Carbon $newEndAt)`; route `PUT meeting/room-bookings/{id}/extend` body `{end_at}`; cờ `is_can_extend` ở list + detail resource.
- [x] Entity `isCanExtend()`: Đã duyệt, `source != 2`, `start_at <= now < end_at`.
- [x] Request: `end_at` `required|date`.
- [x] Service `extend()`: transaction; khoá Room rồi Booking; actor `isCheckinActor` sai → 403; `!isCanExtend()` → 423; `newEnd <= end_at` → 422 "Giờ kết thúc mới phải sau giờ kết thúc hiện tại (HH:mm)"; `validateRoomTimeRules(room, start_at, newEnd, booker company, regulation)`; `assertNoOverlap(room, oldEnd, newEnd, id)`; query phiếu Chờ duyệt cùng phòng giao `[oldEnd,newEnd)` khác id → 422 `Khung giờ này đã có phiếu "<title>" (HH:mm - HH:mm) đang chờ duyệt`; snapshot → `end_at=newEnd` → `logCatalogUpdate`; thông báo participants + quản lý phòng nhóm "Thay đổi lịch" (`sendBookingNotification`, note "Gia hạn tới HH:mm dd/mm", type `meeting_room_booking_updated`).
- [x] Controller `extend()` khuôn `checkin()` + bắt `ValidationException` như `update()`; message "Gia hạn thành công".
- [x] Route đặt cạnh checkin/checkout.
- [x] Resource: `'is_can_extend' => $this->isCanExtend() && $this->resource->isCheckinActor(auth()->id())`.
- [x] Verify: `php -l` mọi file; smoke HTTP kernel trong tinker (transaction rollback): gia hạn OK; vướng Chờ duyệt → 422; end ≤ cũ → 422; người khác → 403.

### Task 3: FE — Hủy phiếu ở cột Hành động + popup Sửa
**Files:** `hrm-client/pages/meeting/bookings/index.vue` (getRowActions/handleRowAction ~705-724), `components/BookingFormModal.vue` footer (~964-993)
- [x] Row action `cancel` (`danger: true`, visible `is_can_cancel`) sau Gia hạn; thay ghi chú 19/09 (Từ chối vẫn chỉ ở popup Xem).
- [x] Popup Sửa: nút `Hủy phiếu` (`v-if="!isShow && id && viewDetail && viewDetail.is_can_cancel"`) giữa Lưu và Đóng, emit `cancel`.
- [x] Verify: vue-template-compiler compile 0 lỗi.

### Task 4: FE — Gia hạn
**Files:** Create `hrm-client/pages/meeting/bookings/components/ExtendBookingModal.vue`; modify `index.vue`, `BookingFormModal.vue`.
- [x] `ExtendBookingModal`: `V2BaseModal` modal-id `modal-booking-extend`; method `open(item)`; hiện Phòng, Thời gian hiện tại; ô `Giờ kết thúc mới` (V2BaseDatePicker datetime, format `DD/MM/YYYY HH:mm`, value-type `YYYY-MM-DD HH:mm:ss`, mặc định end_at + 30'); `PUT .../extend` qua `apiPutMethod`; 422 → lỗi inline `end_at` (`is-invalid` + V2BaseError); thành công toast "Gia hạn thành công", đóng, emit `extended`.
- [x] `index.vue`: row action `extend` (`ri-time-line`, visible `is_can_extend`); mount modal, `@extended` → đóng popup phiếu + `loadData()`.
- [x] `BookingFormModal` chế độ Xem: nút `Gia hạn` cạnh Check-out khi `viewDetail.is_can_extend`, emit `extend`.
- [x] Verify: compile 0 lỗi; smoke API. Trình duyệt: user tự kiểm.

### Task 5: Tài liệu
- [x] Đánh [x] plan, checkpoint, STATUS.

### Ghi chú khi làm (07/12/2026)
- Task 1: tách `validateRoomTimeRules()`; mục 4 (hạn đặt trước) giờ kiểm TRƯỚC mục 5/6 — chỉ đổi thứ tự câu báo khi sai nhiều luật cùng lúc.
- Task 2: lỗi từ `validateRoomTimeRules`/`assertNoOverlap` được đổi khoá về `end_at` để hiện dưới ô của popup Gia hạn.
- Thông báo gia hạn: nhóm "Thay đổi lịch" (type `meeting_room_booking_updated`) tới người đặt + người tham dự + quản lý phòng, bỏ người bấm.
- Smoke BE (transaction rollback, local không có phòng nên tạo tạm): 7/7 ca đúng (giờ sớm hơn 422, +20' OK giữ Đã duyệt, vướng Chờ duyệt 422, vướng Đã duyệt 422, phiếu chưa tới giờ 423, người khác 403, đăng ký mới quá khứ vẫn 422); HTTP route: thiếu end_at 422, OK 200 + cờ `is_can_extend`.
- FE: compile template + babel 3 file 0 lỗi. CHƯA kiểm trên trình duyệt.

### Checkpoint — 07/12/2026
Vừa hoàn thành: Task 1-4 (BE gia hạn + FE nút Hủy ở cột Hành động/popup Sửa + popup Gia hạn).
Đang làm dở: —
Bước tiếp theo: user mở trình duyệt kiểm `/meeting/bookings` (cần phiếu Đã duyệt đang diễn ra của chính mình để thấy nút Gia hạn).
Blocked:

---

## Đợt 2 (07/12/2026) — yêu cầu khách mục Meeting
- [x] Đổi tên menu "Tổng hợp meeting" → "Meeting" (`components/subsystem-menu/meeting.js`)
- [x] Đổi chữ nút "Tạo phiếu công tác khác" → "Tạo phiếu công tác": `pages/assign/meeting/index.vue`, 3 tab `MeetingsTab.vue` (my-job, solution-modules/_id, solutions/manager), `components/V2Footer.vue` (nút `create_other_task` — chỉ MeetingForm bật). KHÔNG đụng "Tra soát phiếu công tác khác" của Chấm công (khác nghiệp vụ).
- [x] Cảnh báo trùng thời gian meeting của nhân viên trên form Tạo/Sửa (cảnh báo, vẫn cho lưu). User chốt: kiểm **Chủ trì + toàn bộ thành phần tham dự nội bộ**.
  - BE: `GET v1/assign/meeting/employee-conflicts` (`MeetingController::employeeConflicts`) — params start_date, end_date, employee_ids, exclude_id; tính meeting trạng thái Đang tạo/Lên lịch/Chốt lịch, giao nhau `start < end AND end > start`; vai trò Chủ trì/Tham dự; chỉ trả mã + giờ (không trả tên meeting).
  - FE: `GeneralInfo.vue` — khung vàng dưới hàng Bắt đầu/Kết thúc/Chủ trì, debounce 400ms, ẩn ở chế độ Xem.
- [x] Test trình duyệt (07/12): menu "Meeting" + nút "Tạo phiếu công tác" đạt; màn Sửa TEST-MT-02 hiện "DNS Admin: chủ trì TEST-MT-01 (09:00–10:00 08/12)"; đổi 11:00–12:00 cảnh báo mất; đổi 09:45 hiện lại; meeting đang sửa không tự báo trùng với chính nó.
  - Ghi chú môi trường: DB local thiếu ~70 migration (bảng `meeting_online_rooms` → danh sách meeting 500) → đã chạy `php artisan migrate` toàn bộ theo đồng ý của user. API local `php artisan serve` đơn luồng → màn Sửa meeting mất 1–2 phút mới nạp xong (không phải lỗi code).

### Checkpoint — 07/12/2026 (Đợt 2)
Vừa hoàn thành: 3 yêu cầu Meeting + test trình duyệt đạt.
Đang làm dở: —
Bước tiếp theo: dọn dữ liệu test khi user đồng ý (meeting_rooms 4; meeting_room_bookings 8,9,10; meetings 43,44,45 + meeting_employees của 44; catalog_histories mới của các bản ghi này).
Blocked:

---

## Đợt 3 (07/12/2026) — task #155 (ISS-202612-0053): đặt phòng dài ngày
Yêu cầu: màn Tạo/Sửa/Xem đăng ký phòng họp thay "Ngày + Từ giờ + Đến giờ" bằng 2 ô **Bắt đầu / Kết thúc (ngày + giờ)** như form Tạo meeting.
Quyết định (user chốt 07/12): **giữ trần 72 giờ** của BE (`validateRoomTimeRules`) → chỉ sửa FE, không đụng BE.
- [x] `BookingFormModal.vue`: `data.from_time/to_time` → `data.start_at/end_at` (`YYYY-MM-DD HH:mm:ss`); `data.date` suy từ `start_at` (panel giờ bận/rảnh + nạp phiếu bận dùng ngày bắt đầu).
- [x] 2 ô `V2BaseDatePicker type=datetime` (format `DD/MM/YYYY HH:mm`); khoá giờ quá khứ; khoá ngoài giờ mở cửa CHỈ khi Bắt đầu và Kết thúc cùng ngày (khớp luật BE: qua đêm bỏ giờ mở cửa).
- [x] Sửa `slotRange`, `confirmTimeText`, `applyAlternativeSlot`, `loadData`, payload lưu.
- [x] `pages/meeting/room-board/index.vue`: bấm ô trống điền `start_at/end_at` thay cho `from_time/to_time`.
- [x] Verify: compile template + babel 0 lỗi; user tự kiểm trình duyệt.

Ghi chú: thêm tiêu đề panel "Giờ bận / giờ rảnh trong ngày dd/mm/yyyy" (ngày bắt đầu); dòng "Phòng đã bị giữ" in kèm ngày phiếu vướng; hint ô giờ nói rõ luật qua đêm ≤ 72 giờ. Giới hạn còn lại: panel giờ bận/rảnh chỉ xét NGÀY BẮT ĐẦU (kiểm trùng thật vẫn do BE trên toàn khoảng).

### Checkpoint — 07/12/2026 (#155)
Vừa hoàn thành: FE Bắt đầu/Kết thúc ngày+giờ ở popup Đăng ký phòng (Tạo/Sửa/Xem) + room-board điền sẵn; compile 0 lỗi.
Đang làm dở: —
Test trình duyệt local 07/12 (Playwright, theo yêu cầu user): 2 ô ngày+giờ nhận khác ngày (08/12 14:00 → 09/12 10:00), lịch Kết thúc khoá ngày trước Bắt đầu, panel ghi ngày 08/12. Sau đó user tự test trên cửa sổ Playwright: quá 72h → 422 `end_at` "Phiếu đặt qua đêm không được vượt quá 72 giờ"; lưu phiếu → 200 (phiếu #11 của user). Dọn: đã xoá phòng tạm id 5; mục đích tạm `meeting_room_purposes` id 1 GIỮ LẠI vì phiếu #11 của user đang dùng.
Bước tiếp theo: user kiểm trình duyệt `/meeting/bookings` (đặt 2 ngày → lưu OK; > 72 giờ → lỗi dưới ô Kết thúc; trong 1 ngày vẫn khoá giờ ngoài giờ mở cửa).
Blocked:

### Checkpoint — 07/12/2026 (push)
Vừa hoàn thành: commit + push gop_db (api 978e1dba3, 88c2460c8 · client e4ae6c9e0, 8bdfbab20) và cherry-pick sang develop (api e84b12a9a, 7210ef903 · client 66201c176, b372b17d6) theo yêu cầu user.
Đang làm dở: —
Bước tiếp theo: build/deploy khi user yêu cầu; cập nhật trạng thái task #155 trên hrm.eteksofts.com (user tự làm).
Blocked:

---

## Đợt 4 (07/12/2026) — khoá giờ đã có người đặt trên ô Bắt đầu / Kết thúc
Yêu cầu khách: phòng có phiếu 14:00–16:00, người khác đặt lúc 14:30 → ô giờ chỉ cho chọn từ 16:00 (hiện chọn được 14:30, lưu mới báo hết trống).
Quyết định (user chốt 07/12, phương án A): chỉ khoá theo phiếu **Đã duyệt** (khớp `assertNoOverlap` BE — Chờ duyệt không giữ chỗ); chỉ sửa FE.
- [x] `BookingFormModal.vue`: cache phiếu Đã duyệt theo `phòng|ngày` (gọi `meeting/room-bookings?meeting_room_id&date_from=date_to=ngày`, BE lọc giao nhau nên có cả phiếu dài ngày), nạp theo ngày đang mở trên lịch; reset khi mở modal; bỏ chính phiếu đang sửa.
- [x] Ô Bắt đầu: khoá mốc t nếu có phiếu đã duyệt `s <= t < e` (14:00–15:59 khoá, 16:00 mở).
- [x] Ô Kết thúc: khoá mốc t nếu có phiếu đã duyệt `s < t && e > Bắt đầu` (không đặt đè qua phiếu kế tiếp; kết thúc đúng 14:00 vẫn được). So theo ngày+giờ đầy đủ (qua đêm / dài ngày).
- [x] Verify compile 0 lỗi + test trình duyệt (phiếu Đã duyệt 14:00–16:00 ngày 08/12, phòng TEST id 4): ô Bắt đầu khoá 14h, 15h, mở 16h; Bắt đầu 13:00 → Kết thúc chọn tối đa 14:00 (14:01+ khoá).

Ghi chú:
- Nguồn dữ liệu đổi từ `meeting/room-bookings` sang **`meeting/rooms/{id}/week?start_date=`** — API danh sách có luật nhìn thấy (`applyVisibilityScope`): NV không quyền "Xem tất cả" chỉ thấy phiếu mình đặt / được mời / phòng mình quản lý → phiếu người khác không khoá được. `/week` là lịch phòng cho mọi NV (như Sơ đồ đặt phòng), đã cắt phiếu trả phòng sớm.
- Nạp sẵn lịch 7 ngày khi chọn phòng (watcher `data.meeting_room_id`); ô lịch tự vẽ lại khi dữ liệu về.
- Phát hiện thêm (CHƯA sửa, chờ user): panel "Giờ bận / giờ rảnh" (`loadBusySlots`) vẫn đọc `meeting/room-bookings` → NV thường không thấy phiếu người khác ở panel.

### Checkpoint — 07/12/2026 (Đợt 4)
Vừa hoàn thành: khoá giờ đã có người đặt (phiếu Đã duyệt) trên ô Bắt đầu / Kết thúc, test trình duyệt đạt.
Đang làm dở: —
Bước tiếp theo: hỏi user có sửa panel Giờ bận sang `/week` không; dọn dữ liệu test (thêm booking id 12).
Blocked:

---

## Đợt 5 (07/12/2026) — gia hạn sang PHÒNG KHÁC khi phòng đang họp bị người khác đặt nối tiếp
Yêu cầu khách: gia hạn theo logic đặt phòng; phòng đang họp có người đặt nối tiếp thì không gia hạn đúng phòng đó được nhưng có thể chọn gia hạn sang phòng khác.
Quyết định (user chốt 07/12): **1a** — giữ nguyên phiếu cũ, tạo **phiếu mới** ở phòng mới cho phần giờ kéo dài (oldEnd → newEnd), chép nội dung / mục đích / chủ trì / người tham dự / người đặt; **2b** — phiếu mới **Đã duyệt ngay** (phòng đang trống), không qua duyệt.
- [x] BE `MeetingRoomBookingService::extendToRoom(booking, targetRoom, newEnd)`: khoá phòng đích → phiếu; cùng điều kiện như `extend()` (403 actor, 423 `isCanExtend`, 422 end_at ≤ cũ); phòng đích ≠ phòng cũ; `validateRoomTimeRules(phòng đích, oldEnd, newEnd, company phiếu)` + `assertNoOverlap` + vướng Chờ duyệt → 422 gắn `meeting_room_id`; tạo phiếu (code DPH, status Đã duyệt, source Tự đặt, company/department theo phiếu cũ, không chép dịch vụ); chép participants + host; log tạo mới; thông báo "Đã duyệt" (người đặt + tham dự) + quản lý phòng đích.
- [x] BE route `PUT meeting/room-bookings/{id}/extend-to-room` (`end_at`, `meeting_room_id` required) + Request + Controller.
- [x] FE `ExtendBookingModal.vue`: gia hạn tại chỗ bị chặn (422 `end_at`) → hiện khối "Gia hạn sang phòng khác": nạp `meeting/rooms/availability?start_at=oldEnd&end_at=newEnd`, liệt kê phòng trống (≠ phòng cũ, availability free, không ngoài giờ), chọn 1 phòng → "Gia hạn sang phòng này"; đổi giờ kết thúc mới thì ẩn khối, phải bấm Gia hạn lại.
- [x] Verify: smoke BE 7/7 (transaction rollback): tại chỗ bị chặn; chọn lại phòng cũ → 422; phòng vướng Chờ duyệt → 422; giờ sớm hơn → 422 end_at; sang phòng B OK (phiếu mới Đã duyệt 16:45→17:15, chép người đặt/chủ trì/tham dự, phiếu cũ giữ nguyên); lặp lại → trùng; người khác → 403. Compile FE 0 lỗi. Trình duyệt: DPH-TEST-00005 (phòng TEST, người khác đặt nối tiếp DPH-TEST-00006) → bấm Gia hạn bị chặn → khối "Gia hạn sang phòng khác" gợi ý "Phòng họp TEST B" → bấm "Gia hạn sang phòng này" → tạo DPH-2026-00019 (phòng B, Đã duyệt, 16:46→17:16, tham dự 13,72).

Ghi chú: tách `assertCanExtendNow()` (403/423/422 giờ cũ) dùng chung cho `extend()` + `extendToRoom()`; thông báo phiếu mới `notifyExtendedToRoom()` (nhóm "Đã duyệt", ghi "Gia hạn từ phiếu <mã cũ>") gửi người đặt + tham dự + quản lý phòng đích. Không chép yêu cầu dịch vụ sang phiếu mới. Danh sách phòng trống dùng `meeting/rooms/availability` (lọc free, không ngoài giờ, khác phòng cũ).

### Checkpoint — 07/12/2026 (Đợt 5)
Vừa hoàn thành: gia hạn sang phòng khác (BE + FE), test trình duyệt đạt.
Đang làm dở: —
Bước tiếp theo: chờ user kiểm; dọn dữ liệu test khi user đồng ý (meeting_rooms 4, 9; meeting_room_bookings 8,9,10,12,17,18,19; meetings 43,44,45 + meeting_employees của 44; catalog_histories mới của các bản ghi này). Còn treo: panel "Giờ bận" đọc API có luật nhìn thấy (Đợt 4).
Blocked:

---

## Kiểm tra yêu cầu khách (07/12/2026) — chỉ điều tra, không sửa code
- [x] "Cho phép hủy phòng khi không có nhu cầu" → ĐÃ CÓ (Đợt 1): nút Hủy phiếu ở cột Hành động + popup Sửa; người đặt / quản lý phòng có quyền duyệt; phiếu Chờ duyệt/Đã duyệt CHƯA tới giờ bắt đầu (`isCanCancel`); phiếu sinh từ Meeting hủy ở màn Meeting. Đã tới giờ: đã check-in → Check-out (trả phòng sớm); chưa check-in → không có nút, chờ job tự nhả phòng. Đã đề xuất bổ sung "hủy khi đang trong giờ mà chưa check-in" — chờ user.
- [x] "Meeting đã chọn phòng thì ở menu Đặt phòng không gán được nữa" → ĐÃ CÓ: ô "Cuộc họp" (hướng Gắn với cuộc họp) lấy `GET meeting/room-bookings/bookable-meetings`, BE lọc `whereNull('meeting_room_id')` + chưa hủy + chưa kết thúc + mình tạo/chủ trì. Đổi phòng của meeting đã có phòng đi qua màn Meeting (menu ⋮ "Đổi phòng họp"). Kẽ hở nhỏ: `assignMeeting()` không chặn meeting đã có phòng (vì "Đổi phòng họp" dùng chung) → mở popup đặt phòng trước, người khác gán phòng cho meeting đó rồi mới bấm Lưu thì phòng bị đổi âm thầm. Đã đề xuất chặn — chờ user.

## Đợt 6 (07/12/2026) — chặn gán phòng từ menu Đặt phòng khi meeting đã có phòng (user đồng ý vá)
- [x] FE `BookingFormModal.vue`: gán cuộc họp chọn ở ô "Cuộc họp" (KHÔNG phải mở từ màn Meeting — `presetMeeting`) → gửi thêm `only_if_no_room: true`; lỗi 422 `meeting_id` hiện dưới ô Cuộc họp + nạp lại danh sách cuộc họp.
- [x] BE `assignMeeting()`: `only_if_no_room` + meeting đã có phòng → 422 `meeting_id` "Cuộc họp này đã có phòng họp "<tên>". Muốn đổi phòng, vào màn Meeting → Đổi phòng họp". Nút "Đổi phòng họp" của màn Meeting (không gửi cờ) chạy như cũ.
- [x] Verify: smoke BE 3/3 (rollback) — meeting đã có phòng + cờ → 422 meeting_id "Cuộc họp này đã có phòng họp "Phòng họp TEST gia hạn". Muốn đổi phòng…"; chưa có phòng + cờ → gán OK; đã có phòng KHÔNG cờ (Đổi phòng họp ở màn Meeting) → đổi OK như cũ. Compile FE 0 lỗi. Chưa test trình duyệt (khó dựng race 2 người; luồng thường không đổi).

### Checkpoint — 07/12/2026 (Đợt 6)
Vừa hoàn thành: chặn gán phòng từ menu Đặt phòng khi meeting đã có phòng.
Đang làm dở: —
Bước tiếp theo: chờ user; còn treo: panel "Giờ bận" (Đợt 4), hủy khi đang trong giờ chưa check-in (đề xuất), dọn dữ liệu test.
Blocked:

## Kiểm tra mục 12 tài liệu khách (Google Doc "NỘI DUNG CHỊ LÝ NOTE") — 07/12/2026, chỉ điều tra
- [x] Mục 12 (danh sách đánh số num4 — dòng "⇨ Hiện tại vừa phải vào check in…" là gạch đầu dòng, không tính số): "Khi attached file vào nhiệm vụ, muốn ấn xem đúng file chưa mà ko mở được" + ảnh popup **Thêm mới nhiệm vụ** (Giao việc), chip file Word "Menu phòng họp và Meeting… 1 MB" chỉ có icon xoá, không có icon mắt.
  Kết luận: ĐÃ ĐƯỢC SỬA bởi commit `f298bbd04` (25/11/2026, Manh Cuong — "xem trước PDF/Office ở tệp đính kèm + bình luận"), sau thời điểm khách chụp (task hạn 20/11). Hiện `TaskForm.vue` (khối Tệp đính kèm): bấm tên / icon mắt → ảnh mở trình xem ảnh, pdf/doc/docx/xls/xlsx/ppt/pptx mở `FilePreviewModal` (utils/attachmentOpen.js); file upload S3 ngay lúc chọn (`uploadTaskFiles`) nên có URL công khai cho Office Viewer. Cần xác nhận bản đã deploy lên server khách đang dùng.

## Kiểm tra: đặt phòng họp qua đêm tối đa bao nhiêu ngày — 08/12/2026, chỉ điều tra
- [x] Kết luận: trần **72 giờ** (tính theo phút, không theo số ngày lịch) — `MeetingRoomBookingService::validateRoomTimeRules()` (`diffInMinutes > 72*60` → 422 `end_at` "Phiếu đặt qua đêm không được vượt quá 72 giờ"). Chỉ áp khi Bắt đầu/Kết thúc khác ngày; trong ngày thì kiểm giờ mở cửa. Không có cấu hình, số cứng. Áp cho Tạo/Sửa phiếu, gán cuộc họp (sync), Gia hạn (tính từ start_at gốc → giờ mới). Kẽ hở: "Gia hạn sang phòng khác" chỉ kiểm đoạn old_end→new_end nên tổng có thể vượt 72 giờ. FE `BookingFormModal.vue` chỉ ghi chú, không chặn trước.
- [x] Hỏi thêm: Meeting có chặn 72 giờ không → CHỈ khi cuộc họp có giữ phòng (`MeetingRoomBookingSyncService::syncFromMeeting()` gọi `validateBookingRules()` khi tạo / đổi phòng-giờ; lỗi đẩy về form Meeting). Meeting không chọn phòng / Online / nháp thiếu giờ: không có trần thời lượng (`MeetingCreateApiRequest` chỉ `end_date after:start_date`, Update `after_or_equal:start_date`).

## Đợt 7 (08/12/2026) — bỏ trần 72 giờ của phiếu đặt phòng qua đêm (user yêu cầu)
- [x] BE `MeetingRoomBookingService::validateRoomTimeRules()`: bỏ nhánh chặn > 72 giờ; qua đêm chỉ còn bỏ kiểm giờ mở cửa. Sửa docblock liên quan (Gia hạn / Gia hạn sang phòng).
- [x] FE `BookingFormModal.vue`: bỏ câu "tối đa 72 giờ" ở hint; `approvedBookingsBetween()` bỏ giới hạn 5 ngày (dựa vào trần cũ) → quét tới ngày Kết thúc (chặn an toàn 370 ngày).
- [x] Verify: php -l, smoke BE phiếu > 72 giờ lưu được (rollback), compile FE.
  Kết quả: php -l OK; smoke gọi `validateRoomTimeRules()` (không ghi DB): qua đêm 120 giờ OK, 73 giờ OK, phiếu trong ngày ngoài giờ mở cửa vẫn 422 đúng. Compile FE 0 lỗi. Chưa test trình duyệt.

### Checkpoint — 08/12/2026 (Đợt 7)
Vừa hoàn thành: bỏ trần 72 giờ phiếu đặt phòng qua đêm (BE + FE). ĐÃ PUSH 08/12 — gop_db: api 9ac995b07 · client 3e706a014; develop (cherry-pick): api 1589c3971 · client c122ac88d. Chưa build prod.
Đang làm dở: —
Bước tiếp theo: user thử trên trình duyệt (đặt phòng > 3 ngày, Gia hạn, Meeting có phòng dài ngày).
Blocked:
