# Đợt 4a — Bảng lệch Bản vẽ Pen ↔ App hiện tại (CS-00…CS-18)

Ngày: 06/12/2026 · Chỉ đọc, không sửa code.
Nguồn so: 40 ảnh `pen/*.png` (20 màn × TPE/Toyota) · ảnh máy ảo `scratchpad/shots/*.png` · code `app/lib/ui/cskh/**`, `module_switcher.dart`, `module_shell_pages.dart`, `module_menus.dart` · fixtures `fixtures/*.json` · `api-app-cskh/api.md` · BE (chỉ đọc) `hrm-api/Modules/Assign/Transformers/CustomerDemandResource/{CustomerDemandListResource,CustomerDemandDetailResource}.php`, `Http/Controllers/Api/V1/CustomerDemandController.php` (histories), `Services/CustomerDemandService.php` (keyword), `Services/CustomerDemandWriteService.php` (ghi lịch sử).

Ký hiệu dữ liệu: **[L]** = có trong dòng danh sách `GET customer-demands` · **[D]** = có trong chi tiết `GET customer-demands/{id}` · **[O]** = overview · **[C]** = care-today · **[FO]** = form-options · **[K]** = tìm KH `GET assign/customers` · **THIẾU** = API chưa trả, cần BE (Global constraints đợt 4a: KHÔNG sửa hrm-api ⇒ mọi THIẾU là câu hỏi cho user).

Đã kiểm bằng: đọc resource PHP (danh sách khoá trả về), đối chiếu fixture API thật 06/12. Các mục ghi "chưa kiểm" là chưa lần tới nơi tính giá trị.

---

## Lệch trong CHÍNH bản vẽ (cần user chốt bản nào đúng)

| # | Chỗ lệch |
|---|---|
| P1 | CS-01b Tổng quan rỗng chỉ có **4 ô** (Sắp hết hạn · Chưa có báo giá · Báo giá đang tạo · Báo giá chờ duyệt — khuôn A3 cũ), CS-01 có **8 ô** + khối "KH tôi đang đăng ký" (A22). |
| P2 | Nền của CS-00c (sheet Tạo mới) là Tổng quan CŨ (4 ô + "NHU CẦU MỚI CẬP NHẬT · Xem tất cả"). Chỉ là nền, không ảnh hưởng sheet. |
| P3 | Nền CS-12b / CS-15 khác CS-12: TPE dòng "Nguồn" = "Tạo trực tiếp" (CS-12 tách "Nguồn khách hàng" + "Tạo từ"); Toyota nền CS-12b/15 có "Người liên hệ" 2 SĐT + "Khánh thành dự án" — CS-12 Toyota không có 2 dòng này (A17/design.md: Toyota không có Khánh thành). ⇒ Lấy CS-12 làm chuẩn. |
| P4 | Nhãn số tiền Toyota: chi tiết CS-12 "Giá trị dự kiến" · form CS-13 "Giá trị đầu tư dự kiến". Nhãn hạn: CS-12 TPE "Thời gian đăng ký chăm sóc", CS-12 Toyota "Đăng ký chăm sóc" (Ruling R9 đã chốt nhãn đầy đủ). |
| P5 | CS-10c/10d: nhóm KHÁC mình đang gập (›), nhóm của mình mở (⌄) — design.md A20 ghi "mặc định mở" (app đang mở hết). |

---

## CS-00a · Chọn phân hệ (TPE dmWaK · Toyota ZPI49 — giống hệt nhau)

1. **Bản vẽ**: nền tối vân xanh · "Xin chào, DNS Admin!" + "Chọn phân hệ để bắt đầu làm việc" + nút đăng xuất kính · nhãn "PHÂN HỆ LÀM VIỆC" · khung kính 7 dòng: Trao đổi công việc · Công việc · **CSKH TRƯỚC BÁN** (ô tròn xanh dương, icon người + kính lúp, dòng phụ **"Khách hàng tiềm năng"**) · Chấm công · Meeting · Đào tạo - Đánh giá · Quản lý cơm · "Phiên bản …".
2. **App**: đúng vị trí (sau Công việc). Sai: icon `Icons.support_agent_rounded` (nhìn như đồng hồ đo) ≠ icon người-kính lúp; dòng phụ "Nhu cầu & chăm sóc khách hàng" ≠ "Khách hàng tiềm năng" (`module_switcher.dart:38-41`). App có thêm dòng "TPE SMART AGENT" riêng — ngoài 4a, ghi để biết (A1b vẽ gộp vào "Trao đổi công việc").
3. **Dữ liệu**: không.
4. **Xung đột**: không. (Đổi icon cũng đổi icon ô phân hệ ở drawer `module_shell_pages.dart:364`.)
5. **4b/4c**: không.

## CS-00b · Menu trái (TPE izsIc · Toyota p3FEx0 — giống nhau)

1. **Bản vẽ**: đầu xanh (avatar DA · tên · "HN_KD2 · 11010057") · thẻ "PHÂN HỆ / CSKH trước bán" icon ✎-vuông + nút "Đổi" · **nút CTA "+ Tạo mới"** to, gradient · mục: Tổng quan (icon lưới) · **Nhu cầu khách hàng (đang chọn, badge xanh "3")** · **Báo giá (badge đỏ "1")** · chân: Cài đặt · Đăng xuất (đỏ) · Phiên bản. Không có mục "Khách hàng".
2. **App** (`module_menus.dart:333-338`, `module_shell_pages.dart:360-367`): không truyền `cta` ⇒ **thiếu nút "+ Tạo mới"** (widget `ModuleDrawer` có sẵn tham số `cta`, phân hệ Đào tạo đang dùng); chỉ 2 mục Tổng quan + Nhu cầu, **không badge**; icon Nhu cầu `assignment_ind_outlined` ≠ clipboard-list; icon phân hệ `support_agent` ≠ ✎-vuông.
3. **Dữ liệu**: badge "3" ở Nhu cầu — **chưa rõ đếm gì**, không có API riêng (có thể = `tiles.care_today.count` hoặc `due_soon.count` [O]) ⇒ hỏi. Badge Báo giá = 4c.
4. **Xung đột**: CTA "Tạo mới" trong drawer song song nút giữa — `app-module-shell` §2: "Nút giữa = lối tạo mới DUY NHẤT của phân hệ" (`app-module-shell/SKILL.md:26`) và `app-ui-convention` 1c-2 "Mỗi hành động chỉ 1 lối vào trên 1 màn" (`app-ui-convention/SKILL.md:125-127`). Thực tế `ModuleDrawer.cta` đã có và Đào tạo đang dùng ⇒ xung đột nhẹ.
5. **4b/4c**: mục "Báo giá" + badge đỏ = 4c ⇒ theo ruling plan-4a (dòng 40 global-constraints) KHÔNG hiện ở 4a.

## CS-00c · Sheet Tạo mới (TPE bu37a · Toyota k7qdj)

1. **Bản vẽ**: thanh kéo · "Tạo mới" · dòng 1: ô icon xanh nhạt clipboard · "Nhu cầu khách hàng" · "Ghi nhận nhu cầu của khách để chăm sóc" · › · dòng 2: ô icon xanh ngọc nhạt tài liệu · "Báo giá" · "Lập báo giá nhanh cho khách hàng" · ›. Không kẻ ngăn dòng.
2. **App** (`create_menu_sheet.dart`): 1 dòng; mô tả "Ghi nhận nhu cầu và đăng ký chăm sóc khách hàng" (≠ bản vẽ); có kẻ dưới mỗi dòng; icon `assignment_outlined`.
3. **Dữ liệu**: không.
4. **Xung đột**: không.
5. **4c**: dòng "Báo giá" — ruling: ẩn tới 4c (đã đúng).

## CS-01 · Tổng quan (TPE AteNV · Toyota M5kggI)

1. **Bản vẽ** (trên→dưới):
   - Header: ☰ · "Tổng quan" · **chỉ chuông** (không icon chat).
   - "Chào Nam!" (đậm 17) + "Thứ Sáu, 04/12/2026".
   - Khối xanh nhạt viền xanh "KH tôi đang đăng ký chăm sóc": icon người tròn xanh · tiêu đề · dòng phụ "Đang trong thời hạn đăng ký" · số to xanh **18** · › ; hàng chip: **HOT 4** (nền đỏ đặc, icon lửa) · **WARM 9** (nền cam đặc, icon mặt trời) · **COLD 3** (nền xanh trời đặc, icon bông tuyết) · **Chưa đặt 2** (viền cam, nền trắng).
   - "CẦN LÀM": lưới 2×4 thẻ trắng; mỗi thẻ: ô icon màu nhạt góc trái · **số to góc phải** (màu riêng) · tiêu đề đậm · dòng phụ xám:
     - Cần chăm sóc (chuông, số xanh 6) "hôm nay · 2 trễ hẹn"
     - Chưa đặt mức ưu tiên (vòng nét đứt, số xám 2) "nhu cầu đang theo dõi"
     - Sắp hết hạn chăm sóc (đồng hồ báo thức cam, số cam 3) "KH của tôi · trong 7 ngày"
     - KH vừa hết hạn (đồng hồ gạch, số xám đậm 5) "KH của tôi · 7 ngày qua"
     - Báo giá đang tạo (tài liệu ✎, số đen 2) "chưa gửi duyệt"
     - Báo giá chờ duyệt (đồng hồ cát cam, số đen 1) "TP / BGĐ"
     - Chưa có báo giá (tài liệu +, số đen 5) "nhu cầu đang theo dõi"
     - Đã chốt hợp đồng (bắt tay tím, số tím 2) "từ nhu cầu tôi tạo · tháng này"
   - "CHĂM SÓC HÔM NAY · 6" + link phải "Việc của tôi".
   - Khung trắng 5 dòng: [badge mức (icon+chữ hoa)] + tên KH đậm · dòng 2: icon phương thức + "Gọi điện · Trần Đức Minh · **Trễ 1 ngày**" (đỏ) hoặc "· **Hôm nay**" (đậm) · nút tròn xanh đặc bên phải theo phương thức: ☎ (Gọi điện) / ✓ (Trực tiếp) / 💬 (Nhắn tin).
   - Toyota: dòng 2 là **SĐT** (KH cá nhân) thay tên người liên hệ.
   - Thanh đáy 5: Tổng quan · Nhu cầu · (+ Tạo mới) · Báo giá · Khách hàng.
2. **App** (`overview/cskh_overview_page.dart`, `cskh_overview_widgets.dart`, ảnh 65): thiếu lời chào + ngày; khối held trắng, không icon, không dòng phụ, không ›, số căn giữa, chip ưu tiên không icon/không nền đặc; ô CẦN LÀM: không icon, không dòng phụ, số xanh cùng màu đặt trên; nhãn "Cần chăm sóc hôm nay" (bản vẽ "Cần chăm sóc" + phụ "hôm nay · N trễ hẹn"); "CHĂM SÓC HÔM NAY" không có "· N", không link "Việc của tôi"; dòng chăm sóc: "Trễ hẹn N ngày" tách dòng riêng (bản vẽ gộp cuối dòng 2 "Trễ 1 ngày"/"Hôm nay"), nút là `IconButton` viền không nền, **không có nút cho Trực tiếp** (`contactIcon` chỉ 1/2), ẩn nút khi không SĐT. Header có thêm icon chat.
3. **Dữ liệu**: held.customers + by_priority{id,name,color,count} [O] ✔ · 8 ô count [O] ✔, "· N trễ hẹn" = care_today.overdue [O] ✔ · dòng chăm sóc: customer_name, priority{name,color}, contact_method(_text), contact_name, contact_phone, days_overdue [C] ✔ · tên chào = hồ sơ user (app có) · **icon lửa/mặt trời/bông tuyết: THIẾU** (danh mục mức ưu tiên chỉ có name+color; phải map theo tên/id ở app).
4. **Xung đột**:
   - Header không icon chat ↔ `PrimaryAppBar` tự thêm `ChatShortcutButton` ở flavor có chat (`primary_app_bar.dart:83-89`, mọi phân hệ đang có).
   - Chip "HOT/WARM/COLD" viết HOA + icon ↔ "Badge chữ + màu do BE trả, hiển thị nguyên văn" (`app-list-page/SKILL.md:77-78`, `app-ui-convention/SKILL.md:102`) — BE trả "Hot".
5. **4b/4c**: link "Việc của tôi" (CS-40) = 4b · nút ✓ Hoàn thành chăm sóc (Trực tiếp) = 4b · › khối held → CS-30b = 4b · ô Báo giá đang tạo / chờ duyệt / Đã chốt HĐ: hiện số, không chạm (ruling) · chip ưu tiên: chỉ hiển thị (R10).

## CS-01b · Tổng quan rỗng (TPE iVd88 · Toyota rH8Rr)

1. **Bản vẽ**: lời chào · CẦN LÀM 4 ô số 0 xám (khuôn cũ — P1) · thẻ trắng lớn: ô icon clipboard tròn xanh nhạt · "Bạn chưa có nhu cầu khách hàng nào" · đoạn xám (TPE: "Gặp khách xong, ghi lại nhu cầu ngay để không quên chăm sóc. Hệ thống sẽ nhắc khi nhu cầu sắp hết hạn theo dõi."; Toyota: "Tư vấn hoặc lái thử xong, ghi lại nhu cầu xe ngay… sắp hết thời gian đăng ký chăm sóc.") · nút xanh "+ Tạo nhu cầu". Không khối held, không "Chăm sóc hôm nay".
2. **App**: `AppEmptyWidget` "Chưa có việc cần làm" / "Khi có nhu cầu cần chăm sóc, việc sẽ hiện ở đây." thay CẢ màn (mất lưới ô). Không nút.
3. **Dữ liệu**: điều kiện rỗng = app tự suy (mọi số 0 + care_today rỗng). Đúng nghĩa "chưa có nhu cầu nào" thì **THIẾU** (overview không trả tổng số nhu cầu của tôi).
4. **Xung đột**: nút "Tạo nhu cầu" trong thân ↔ "Nút giữa = lối tạo mới DUY NHẤT" (`app-module-shell/SKILL.md:26`) + 1c-2 (`app-ui-convention/SKILL.md:125`). Ngoại lệ được phép chỉ ghi cho màn picker (`app-ui-convention/SKILL.md:132-133`).
5. **4b/4c**: 2 ô báo giá trong lưới — hiện số, không chạm.

## CS-10 · Danh sách nhu cầu — Lịch chăm sóc (TPE vXwFA · Toyota fQp3i)

1. **Bản vẽ**:
   - Header ☰ · "Nhu cầu khách hàng" · chuông (không chat).
   - Ô tìm "**Tìm theo tên, mã khách hàng**" + nút lọc vuông.
   - Thanh 3 chế độ **có icon**: 📅 Lịch chăm sóc · 👥 Kinh doanh · 📍 Thị trường.
   - Dòng "Tổng **128** nhu cầu · lịch chăm sóc gần nhất trước" + nút icon người-✓ viền (lọc nhanh).
   - Thẻ (bo 12, **dải màu trái theo mức ưu tiên**: đỏ/cam/xanh trời; không dải khi chưa đặt):
     - Hàng 1: badge mức nền đặc + icon (🔥 HOT / ☀ WARM / ❄ COLD) **hoặc** chip viền "◌ Chưa đặt mức ưu tiên" · chip xanh nhạt phương thức (☎ Gọi điện / 💬 Nhắn tin / 👥 Trực tiếp) · phải: 🔔 "05/12" (lịch chăm sóc kế tiếp).
     - Hàng 2: icon tòa nhà (Tổ chức) / người (Cá nhân) + **tên KH** đậm 17.
     - Hàng 3 TPE: "Chiếu sáng công nghiệp · 1.2 tỷ" · Toyota: "Loại xe · Hilux · ● Bạc · 2.52 tỷ" / "● ● 2 màu · 955 triệu".
     - Hàng 4 chip xám: "Tổ chức"/"Cá nhân" · "📡 Nguồn: Khách giới thiệu" (hoặc "Từ meeting").
     - Ô xám: "📅 Chăm sóc **07/11 – 07/12/2026**" · phải "⇄ **Mỗi 1 ngày**" (xanh) hoặc "Chưa có tần suất" (cam).
     - Khối liên hệ (kẻ trên): ô icon danh thiếp + tên người liên hệ + SĐT · nút tròn xanh đặc ☎/💬 bên phải. Toyota KH cá nhân: icon điện thoại + "SĐT khách hàng" + số.
     - Chân: "💼 Kinh doanh: **Bạn**" · "⏰ **Còn 2 ngày**" (cam khi sắp hết, xám khi còn xa) · "📄 1 báo giá".
     - **Không có badge trạng thái** trên thẻ.
2. **App** (`cskh_demand_card.dart`, ảnh 42): thẻ 4 dòng đơn giản: tên KH HOA · badge mức chữ thường viền nhạt · "nhóm ngành · 150,000,000" · "Chăm sóc 07/12/2026" · "Kinh doanh: DNS NamDang" + badge trạng thái "Đang theo dõi". Thiếu: dải màu, icon mức, chip phương thức, 🔔 ngày, icon loại KH, chip loại KH, chip nguồn, ô khoảng chăm sóc + tần suất, khối liên hệ + nút gọi, "Còn N ngày" ở chân, "N báo giá". Placeholder tìm "Tìm theo khách hàng, meeting, nhóm n…"; thanh chế độ không icon; icon lọc nhanh khác (thẻ người).
3. **Dữ liệu** (đã đọc `CustomerDemandListResource.php`):
   - care_priority{name,color} [L] ✔ · care_contact_method(_text) [L] ✔ · next_care_date [L] ✔ · customer_name [L] ✔ · sector_name, expected_amount [L] ✔ · vehicle_brand_name, vehicle_colors{code,name} [L] ✔ (**mã màu hex để vẽ chấm: THIẾU** — form-options cũng chỉ có code+name; app tự map 9 màu cố định A23) · customer_source_name [L] ✔ · meeting_code [L] ✔ ("Từ meeting") · due_date, due_days_left, is_due_soon [L] ✔ · host_employee_id/host_name [L] ✔ ("Bạn" = so id user) · "Mỗi N ngày" = remind_days lấy từ [FO].care_priorities theo id ✔.
   - **THIẾU — cần BE thêm vào dòng danh sách**: `customer_type` (icon + chip Tổ chức/Cá nhân) · `customer_contact_name`, `customer_contact_phone` (khối liên hệ + nút gọi; Toyota "SĐT khách hàng") · ngày bắt đầu đăng ký chăm sóc `tracking_start_date` (vế trái "07/11 –") · số báo giá của nhu cầu (`quotation_count`).
   - Ô tìm theo **mã KH**: **THIẾU** — BE `keyword` chỉ lọc `meetings.customer_name`, `demands.customer_name`, `meetings.code`, `meetings.name`, `scope_name` (`CustomerDemandService.php:387-395`), không lọc mã KH.
4. **Xung đột**:
   - Không badge trạng thái ↔ `app-list-page/SKILL.md:75-78` "Dòng đầu: loại · vai trò · badge trạng thái bên phải". (Lọc Trạng thái = Đóng thì thẻ không cho biết đóng.)
   - Số tiền rút gọn "1.2 tỷ / 955 triệu" ↔ "Số theo chuẩn quốc tế `#,##0` en_US" (`app-ui-convention/SKILL.md:183-184`).
   - "Kinh doanh: Bạn" ↔ "Nhân viên hiển thị `Tên - Mã phòng - Mã NV`" (`app-ui-convention/SKILL.md:179`).
   - "HOT" viết hoa + icon ↔ chữ BE nguyên văn (như CS-01).
   - Header không chat (như CS-01).
   - Nút ☎/💬 trên thẻ = hành động ngay trên thẻ — skill không cấm; ghi để biết.
   - Placeholder theo bản vẽ ↔ "Placeholder ô tìm nói đúng trường BE lọc" (`app-list-page/SKILL.md:20`) — chỉ đúng khi BE thêm lọc mã KH.
5. **4b/4c**: "📄 1 báo giá" = dữ liệu báo giá (4c) — hiện số ở 4a được nếu BE trả.

## CS-10b · Lọc nhanh "Nhu cầu tôi theo dõi" (TPE dCgMy · Toyota qhoCZ)

1. **Bản vẽ**: như CS-10; nút người-✓ **tô nền xanh nhạt + viền xanh**; dưới dòng Tổng: "Đang lọc: **Nhu cầu tôi theo dõi** ✕" (chữ xanh). Toyota thẻ 1: KH tổ chức + màu "● Xám".
2. **App** (ảnh 45): có "Đang lọc: Nhu cầu tôi theo dõi ✕" ✔, nút bật ✔ (icon khác). Thẻ lệch như CS-10.
3. **Dữ liệu**: `only_mine=1` ✔.
4. **Xung đột**: không (khớp `app-list-page` §2 WorkTotalLine).
5. —

## CS-10c · Chế độ Kinh doanh (TPE ZYTo5 · Toyota SCW8f)

1. **Bản vẽ**: dòng "Tổng 128 nhu cầu · 5 nhân viên" · đầu nhóm **không khung**, nền xám trang: avatar tròn chữ tắt (xám; **của mình nền xanh đặc**) · "Đỗ Minh Khoa" / "Hoàng Minh Tuấn · **Bạn**" · dòng phụ "3 nhu cầu · sắp hết hạn 06/12" · bên phải › (gập) / ⌄ (mở). Mở thì thẻ như CS-10 nằm bên dưới. Thẻ "Chưa đặt mức ưu tiên" có chip "📋 Từ meeting", "Chưa có tần suất" (cam).
2. **App** (ảnh 43): nhóm trong khung trắng viền, dải xanh trái, ⌄ bên trái, avatar chữ "B" nhỏ, "26 nhu cầu" (không "sắp hết hạn"), không "· Bạn"; mặc định mở hết (P5).
3. **Dữ liệu**: groups{name,count,nearest_deadline,is_me} ✔ (`groups_owner.json`).
4. **Xung đột**: không (khuôn nhóm không có quy định cứng; `app-list-page` §3 nhóm theo hạn khác bối cảnh).
5. —

## CS-10d · Chế độ Thị trường (TPE jiUTp · Toyota raizG)

1. **Bản vẽ**: "Tổng 128 nhu cầu · 6 phường/xã" · đầu nhóm: ô tròn icon 📍 (xám; nhóm mở = xanh đặc) · "Phường An Biên" · "Hải Phòng · 3 nhu cầu · sắp hết hạn 08/12" · ›/⌄.
2. **App** (ảnh 45 chế độ TT): khung + dải xanh, "Phường Đống Đa · Thành phố Hà Nội" cùng dòng, "2 nhu cầu" dòng dưới, không "sắp hết hạn".
3. **Dữ liệu**: groups{name, sub_name, count, nearest_deadline} ✔ (`groups_ward.json`). Bản vẽ ghi "Hải Phòng" (rút "Thành phố") — BE trả "Thành phố Hải Phòng" ⇒ cắt chữ ở app hay giữ nguyên văn? (nhỏ).
4. **Xung đột**: không.
5. —

## CS-11 · Bảng lọc (TPE xPIyy · Toyota JHzyg)

1. **Bản vẽ** (thứ tự): "Bộ lọc" + "⚙ Cài đặt bộ lọc" · Công ty – Phòng ban – Bộ phận (giá trị xanh "P. Kinh doanh 2" ›) · **Khách hàng** ("Tất cả" + 🔍; đã chọn = tên + ✕) · Kinh doanh · TPE: Lĩnh vực Công ty kinh doanh ("Năng lượng" xanh) · Nhóm ngành / Toyota: **Loại xe** ("Corolla Cross, Vios") · **Màu xe** ("Trắng ngọc trai, Đen") · Nguồn khách hàng · **Mức ưu tiên chăm sóc** ("chọn nhiều"; chip có icon: Hot đang chọn = **nền đỏ đặc chữ trắng**, Warm ☀, Cold ❄, ◌ Chưa đặt) · **Trạng thái** ("chọn 1 · mặc định Đang theo dõi"; chip chọn = viền xanh + ✓; TPE 3 chip, Toyota 2 chip) · **Hạn đăng ký chăm sóc** (TPE: Sắp hết hạn · Hết hạn 7 ngày qua; **Toyota chỉ "Sắp hết hạn"**) · đáy [↻ Làm mới] [✓ Xem 42 nhu cầu].
2. **App** (`cskh_demand_filter.dart`, ảnh 48): thứ tự Công ty · **Kinh doanh · Khách hàng** (đảo) · Lĩnh vực · Nhóm ngành · **Trạng thái · Nguồn · Mức ưu tiên** (đảo) · nhãn cuối "**Thời gian đăng ký chăm sóc**" (≠ "Hạn đăng ký chăm sóc"); Khách hàng hiện › không 🔍; chip ưu tiên không icon, không tô màu mức; nhãn phụ "chọn nhiều"/"chọn 1 · mặc định…" không có (app hiện giá trị "Đang theo dõi" bên phải); nút "Xem 756 nhu cầu" không icon ✓; "Làm mới" mờ khi chưa lọc. Toyota app có cả "Hết hạn 7 ngày qua" (cần kiểm — code `cskh_demand_filter.dart:62-63` không tách cổng).
3. **Dữ liệu**: mọi tham số có ở api.md §1 ✔ (`vehicle_brand_ids`, `vehicle_colors`, `care_priority_ids` 0=Chưa đặt, `is_due_soon`, `expired_recent`). Đếm "Xem N" ✔ (meta.total).
4. **Xung đột**:
   - Thứ tự trường ↔ "Cài đặt bộ lọc đồng bộ web… cùng key, cùng nhãn, **cùng thứ tự** filterFields web" (`app-list-page/SKILL.md:51-55`) — bảng lọc theo layout `assign_customer_demands` của web, không theo Pen.
   - Chip ưu tiên có icon + tô màu mức; chip Trạng thái kiểu viền+✓; nhãn phụ "chọn nhiều / chọn 1 · mặc định" ; nút "✓ Xem" có icon ↔ đây là widget chung `showFilterSheet`/`FilterChipsField` (`app-components/SKILL.md:45-46`) — đổi là đổi MỌI màn lọc của app; `app-ui-convention/SKILL.md:46-48` "Sửa widget chung… hỏi user trước".
   - Toyota bỏ "Hết hạn 7 ngày qua": không có quy tắc, chỉ lệch nghiệp vụ (Toyota N=0 thì không có hết hạn?) — hỏi.
5. —

## CS-12 · Chi tiết nhu cầu (TPE v5rxD · Toyota JvwBP)

1. **Bản vẽ**:
   - Header ‹ · "Chi tiết nhu cầu" · ⋮ (không chuông, không chat).
   - Khối đầu trắng: pill "● Đang theo dõi" (xanh trời) · phải "⏰ **Còn 2 ngày · tự đóng 06/12**" (cam) · **tên KH** đậm 19 (không mã KH, không chip loại·mã) · meta: chip "🏢 Tổ chức"/"👤 Cá nhân" + TPE "≋ Năng lượng › Chiếu sáng công nghiệp" / Toyota "🚗 Corolla Cross · ○● Trắng ngọc trai +1" · hàng: badge 🔥HOT/☀WARM + chip phương thức · phải "🔔 **Gọi lại 05/12**" (Toyota "Hẹn gặp 07/12") · thanh xanh nhạt "🕘 **Lịch sử chăm sóc** (5) gần nhất 04/12 ›".
   - THÔNG TIN (mỗi dòng icon trái · nhãn xám · giá trị đậm phải):
     - TPE: Người liên hệ (tên + ☎ SĐT xanh bấm được) · Giá trị đầu tư dự kiến "1,200,000,000 đ" · Khánh thành dự án "**06/2027**" (tháng/năm) · Kinh doanh "**Bạn**" · Thời gian đăng ký chăm sóc "30 ngày / theo lĩnh vực" · Nguồn khách hàng · Tạo từ "Tạo trực tiếp" · Ngày tạo "06/11/2026".
     - Toyota: SĐT (xanh) · Giá trị dự kiến · Màu xe (○ Trắng ngọc trai ● Đen) · Địa chỉ · Kinh doanh · Đăng ký chăm sóc "30 ngày / theo cấu hình" · Nguồn khách hàng · Tạo từ · Ngày tạo.
   - GHI CHÚ (khối riêng) · Toyota: HÀNG HOÁ QUAN TÂM · 2 (ô icon xe/hộp · tên · "CC18HEV · Chiếc" · phải "SL 1") · BÁO GIÁ · 1 (BG.26.0412 · 486,500,000 đ · "Tự nhập · 28/11/2026" · badge "Chờ TP duyệt") · TPE: DỰ ÁN TKT "🖥 Chưa lập · lập dự án TKT trên web".
   - Thanh đáy: **[✎ nút vuông chỉ icon] [Ghi chăm sóc (viền)] [Lập báo giá (đặc)]**.
2. **App** (`cskh_demand_detail_page.dart`, ảnh 57): đầu màn `WorkHero` "65TPHPTA-1 [Nhu cầu]" + nhóm ngành mờ bên phải + tên HOA + pill trạng thái — thiếu hạn còn/tự đóng, chip loại KH, dòng lĩnh vực có icon, badge mức + chip phương thức, "Gọi lại dd/mm". THÔNG TIN dạng `WorkInfoRow` nhãn trái nhiều dòng, không icon; có thêm dòng Khách hàng (mã - tên), Mức ưu tiên, Phương thức, Lịch chăm sóc kế tiếp, **Người tạo**; Ghi chú nằm trong THÔNG TIN; "Thời gian đăng ký chăm sóc: Từ 06/12/2026" (không "30 ngày / theo lĩnh vực"); Kinh doanh "DNS NamDang - CTV_NV - DNS01"; khánh thành dạng ngày; **không có thanh đáy** (Sửa nằm ở ⋮); dòng "Lịch sử nhu cầu ›" nằm cuối thân.
3. **Dữ liệu**:
   - status_text/color, due_date, due_days_left, next_care_date, host_*, created_at, meeting_code, prospective_project_* — chỉ có ở [L] (Ruling R5: gọi thêm danh sách lọc `customer_id`) ✔.
   - customer_type, customer_contact_name/phone, customer_address, scope/field name, vehicle_brand_name, vehicle_colors, expected_amount, expected_start_date, due_days_snapshot ("30 ngày"), customer_source_name, care_priority_*, care_contact_method, note, products{code,name,unit,qty} — [D] ✔.
   - "theo lĩnh vực / theo cấu hình" = suy từ cổng ✔. "Hẹn gặp / Gọi lại" = suy từ phương thức ✔ (Nhắn tin = chữ gì? hỏi).
   - **THIẾU**: lịch sử chăm sóc (số + ngày gần nhất) — 4b · danh sách báo giá của nhu cầu — 4c · cờ/tham số trong [D] để khỏi gọi 2 API (R5 đã chấp nhận).
4. **Xung đột**:
   - Không có chip "loại · mã" ↔ `app-detail-page/SKILL.md:15-19,68` "Đầu màn đủ: chip loại · mã, badge BE, tên, meta có icon" (bản vẽ bỏ cả mã KH).
   - "Kinh doanh: Bạn" ↔ `app-ui-convention/SKILL.md:179`.
   - Nút ✎ chỉ icon ở thanh đáy ↔ `app-ui-convention/SKILL.md:122-123` + `app-detail-page/SKILL.md:51-52` "Hành động phụ (Sửa, Hủy, Xóa, In, **Lịch sử**) → nút ⋮" ; nút bấm luôn có chữ (`PrimaryButton/SecondaryButton(text:)`, `app-ui-convention/SKILL.md:115-120`).
   - Header không chuông ↔ "Chuông thông báo có ở MỌI màn" (`app-module-shell/SKILL.md:18`).
   - Khánh thành "06/2027" (tháng) ↔ form app chọn ngày dd/mm/yyyy; BE lưu `Y-m-d` (`expected_start_date`) — chưa kiểm web nhập ngày hay tháng.
   - Bỏ dòng "Người tạo" — không có quy tắc bắt buộc; ghi để biết.
5. **4b/4c**: thanh "Lịch sử chăm sóc" (CS-43) = 4b · nút "Ghi chăm sóc" (CS-42) = 4b · nút "Lập báo giá" + khối BÁO GIÁ = 4c. ⇒ Ở 4a thanh đáy chỉ còn ✎ — cần chốt cách hiển thị.

## CS-12b · Menu ⋮ (TPE bAFsT · Toyota JgBnE)

1. **Bản vẽ**: sheet "Hành động" (không dòng phụ dưới tiêu đề) · dòng 1: ô icon xám 🕘 "**Lịch sử**" + phụ "Các lần tạo, sửa, đổi trạng thái" · dòng 2: ô icon đỏ nhạt ⊗ "**Đóng nhu cầu**" (đỏ) + phụ TPE "Ngừng theo dõi, không lập được dự án TKT nữa" / Toyota "Ngừng theo dõi, dừng nhắc chăm sóc". **Không có "Sửa"**.
2. **App** (ảnh 58): "Hành động" + phụ "TRẦN QUANG TRUNG · Đang theo dõi" · "✎ Sửa" · "🔒 Đóng nhu cầu" (đỏ, icon khoá) · không dòng phụ từng mục · không có Lịch sử (đặt ở thân).
3. **Dữ liệu**: can_edit [D], can_close [L] ✔.
4. **Xung đột**: Sửa ra thanh đáy (xem CS-12). `ActionMenuItem` đã có tham số `subtitle` (`action_menu_sheet.dart:12`) ⇒ dòng phụ làm được không đổi widget.
5. —

## CS-15 · Đóng nhu cầu (TPE bQeOy · Toyota I90pi)

1. **Bản vẽ**: sheet "Đóng nhu cầu" · mô tả TPE: 'Nhu cầu "KCN Đình Vũ — Ban quản lý · Chiếu sáng công nghiệp" sẽ chuyển sang trạng thái Đóng và không tạo được Dự án TKT nữa.' / Toyota: '… "Nguyễn Văn Hùng · Corolla Cross" … và không nhắc chăm sóc nữa.' · "Ghi chú *" · ô nhiều dòng placeholder "Lý do đóng nhu cầu" (trạng thái lỗi viền đỏ + "(!) Bắt buộc phải nhập") · đáy **[✕ Hủy (trắng)] [⊗ Đóng nhu cầu (nền đỏ nhạt, chữ đỏ)]**. **Không có hộp xác nhận thứ 2.**
2. **App** (ảnh 59, 61): tiêu đề "Xác nhận đóng nhu cầu" + phụ mã-tên · nhãn "Ghi chú chi tiết" · placeholder "Nhập lý do đóng nhu cầu" · nút "✓ Xác nhận đóng" (xanh chính) · bấm xong bật thêm `showAppConfirm` "Đóng nhu cầu?" [Xác nhận đóng][Hủy]. Câu Toyota app: "…chuyển sang trạng thái Đóng." (thiếu "và không nhắc chăm sóc nữa"); tên trong câu dùng "mã - tên KH" thay "tên KH · nhóm ngành/loại xe".
3. **Dữ liệu**: tên KH + sector/vehicle_brand ✔.
4. **Xung đột**:
   - Nút đỏ "Đóng nhu cầu" ↔ "`DangerButton` CHỈ Xóa · Từ chối · Hủy phiếu" (`app-ui-convention/SKILL.md:73`) và `danger: true` chỉ cho Xóa/Từ chối/Hủy phiếu (`:165`).
   - Bỏ hộp xác nhận ↔ không bắt buộc theo danh sách `:160-161` (Đóng không có trong danh sách) — app đang hỏi thêm 1 lần (thừa so với bản vẽ).
   - Chữ nút "Đóng nhu cầu" khớp quy tắc `acceptText` = chữ nút ✔.
5. —

## CS-16 · Lịch sử (TPE g2Lc6h · Toyota LTQgO)

1. **Bản vẽ**: header ‹ · "**Lịch sử**" (không chuông) · dải trắng: tên KH đậm + TPE "Năng lượng › Chiếu sáng công nghiệp" / Toyota "Loại xe · Corolla Cross" · **timeline dọc** (đường nối): ô tròn icon theo loại (📄 xanh "Lập báo giá", ✎ "Sửa nhu cầu", + xanh lá "Tạo nhu cầu") · tiêu đề đậm · người làm · thời gian "dd/MM/yyyy HH:mm" bên phải · thẻ nội dung mỗi thay đổi 1 dòng ("Giá trị đầu tư dự kiến: 900,000,000 → 1,200,000,000"; Toyota "Hàng hoá quan tâm: + Toyota Corolla Cross 1.8HEV (SL 1)"); tạo: "Nguồn: Tạo trực tiếp (app)" · "Thời gian đăng ký chăm sóc: 30 ngày".
2. **App** (ảnh 63): tiêu đề "Lịch sử nhu cầu"; dải "📋 mã - tên KH" + "Xem nhu cầu ›"; gom theo ngày "06/12/2026"; thẻ: badge "Tạo mới"/"Đóng" + tên + giờ + note 1 dòng; không timeline/icon.
3. **Dữ liệu** (`CustomerDemandController::histories`, `CustomerDemandWriteService.php:100-128`): action, action_text, note, created_by_name, created_at, from/to_name ✔. Nội dung sửa nằm trong `note` nối bằng " · " (app tách dòng được) ✔. **THIẾU**: sự kiện "Lập báo giá" (BE không ghi lịch sử nhu cầu khi lập báo giá — 4c) · nội dung dòng Tạo ("Nguồn… (app)", "Thời gian đăng ký chăm sóc: 30 ngày") — BE ghi cố định "Tạo mới nhu cầu khách hàng" (`CustomerDemandWriteService.php:62`).
4. **Xung đột**: nhãn dòng "Tạo nhu cầu / Sửa nhu cầu" ↔ BE `ACTION_TEXT` "Tạo mới / Thay đổi thông tin" theo `entity-history/SKILL.md:56-62` (không gắn tên đối tượng vào nhãn) + "chữ BE hiển thị nguyên văn" (`app-ui-convention/SKILL.md:102`). Tiêu đề header "Lịch sử" vs app "Lịch sử nhu cầu" — không quy tắc. Header không chuông ↔ `app-module-shell/SKILL.md:18`.
5. **4c**: mục "Lập báo giá" trên timeline.

## CS-13 · Form tạo nhu cầu (TPE di9bP · Toyota Ko6P6)

1. **Bản vẽ**:
   - Header ‹ · "Tạo nhu cầu khách hàng" (không chuông).
   - "Khách hàng *" + link phải "**👤+ Khách hàng mới**" · ô 2 dòng: tên đậm + TPE "MST 0201234567 · Hải Phòng" / Toyota "KH cá nhân · 0912 668 205" · ›.
   - TPE: Người liên hệ * (ô "Trần Đức Minh · 0904 112 358" ›) · **Lĩnh vực Công ty kinh doanh *** (ô chọn riêng ⌄) · **Nhóm ngành *** (ô chọn riêng ⌄) · hàng 2 cột: Giá trị đầu tư dự kiến (đuôi "đ") | Khánh thành dự án (📅 "06/2027") · hàng 2 cột: Nguồn khách hàng * ⌄ | Thời gian đăng ký chăm sóc (ô xám "30 ngày") · ghi chú xám "Theo cấu hình Lĩnh vực, tính từ ngày tạo. Hết hạn mà chưa lập dự án TKT thì nhu cầu tự đóng."
   - Toyota: **không có Người liên hệ** · SĐT * · Địa chỉ * · hàng 2 cột Loại xe * | Giá trị đầu tư dự kiến · Màu xe ("chọn nhiều" xám cạnh nhãn; chip "○ Trắng ngọc trai ✕" "● Đen ✕") · Nguồn | Thời gian ĐK chăm sóc · (không ghi chú xám).
   - **Mức ưu tiên chăm sóc *** (đứng TRƯỚC phương thức): 3 nút rời: "🔥 Hot · 1 ngày" / "☀ Warm · 3 ngày" / "❄ Cold · 7 ngày" — nút chọn **tô đặc màu mức** (đỏ / cam).
   - **Phương thức liên hệ với KH ***: 3 nút rời ☎ Gọi điện / 💬 Nhắn tin / 👥 Trực tiếp — nút chọn tô xanh đặc · ghi chú xám "Tự tạo nhắc 'Gọi điện' trong Việc của tôi sau 1 ngày và thêm khách vào danh bạ cá nhân. Nhắc lặp lại tới khi nhu cầu đóng." (Toyota "'Gặp trực tiếp' … sau 3 ngày").
   - Ghi chú (nhiều dòng).
   - Toyota: "Hàng hoá quan tâm" + link phải "**+ Thêm hàng hoá**" · mỗi dòng thẻ: tên đậm + "mã · ĐVT" · ô SL vuông · 🗑 đỏ.
   - Đáy [✕ Hủy] [💾 Lưu].
2. **App** (ảnh 35, 07): KH ô 1 dòng có 🔍, không link "Khách hàng mới" (tạo nhanh chỉ vào được từ picker); "Người liên hệ" có ở **cả Toyota**; TPE gộp "**Lĩnh vực › Nhóm ngành**" 1 ô; Giá trị + Khánh thành mỗi ô 1 hàng, khánh thành chọn **ngày**; Toyota Loại xe, Giá trị mỗi ô 1 hàng; Màu xe placeholder "(chọn nhiều)"; **Phương thức đứng trước Mức ưu tiên**; 2 nhóm dùng `MeetingSegmented` (rãnh xám, nền trắng trượt), không "· N ngày", không tô màu; không 2 ghi chú xám; ô ĐK chăm sóc trống ghi "Tự tính theo lĩnh vực"/"Không thời hạn".
3. **Dữ liệu**: KH từ picker: tax_code, province_name, mobile, customer_type_text [K] ✔ — **khi SỬA** dòng phụ KH: [D] không có tax_code/province ⇒ **THIẾU** (nhỏ). Lĩnh vực / nhóm ngành tách 2 ô: danh mục `scopes` app đang dùng (cần kiểm có trả cha-con để tách) — chưa kiểm. remind_days [FO] ✔. Màu xe hex THIẾU (như CS-10). Hàng hoá: `product-picker/search` ✔.
4. **Xung đột**:
   - Nút rời tô đặc màu ↔ `app-form/SKILL.md:26` + `app-components/SKILL.md:71` "Nút gạt 2–3 lựa chọn: `MeetingSegmented` — nền trắng TRƯỢT" và `app-module-shell/SKILL.md:49`.
   - Header không chuông ↔ `app-module-shell/SKILL.md:18` (áp mọi màn form/chi tiết/lịch sử/picker trong bản vẽ; riêng picker skill cho tắt chuông).
   - Link "Khách hàng mới" ↔ chữ chuẩn "**Thêm nhanh <đối tượng>** CHỈ khi tạo mới bản ghi danh mục ngay tại chỗ (Thêm nhanh khách hàng…)" (`app-ui-convention/SKILL.md:134-135`); bản vẽ dùng 3 chữ khác nhau: "Khách hàng mới" (CS-13) · "Tạo khách hàng mới" (CS-17) · "Tạo nhanh khách hàng" (tiêu đề CS-18).
   - "+ Thêm hàng hoá" đặt ở tiêu đề khối ↔ `app-ui-convention/SKILL.md:131` "Màn 1 danh sách đang sửa → nút/dòng có chữ ở **cuối danh sách**" (tiêu đề nhóm chỉ khi màn có NHIỀU nhóm).
   - Khánh thành chọn tháng ↔ `app-form` §1 ngày `dd/mm/yyyy`; BE `Y-m-d`.
5. —

## CS-13c · KH đang được KD khác đăng ký (TPE bTjjB · Toyota TfE2D)

1. **Bản vẽ**: như CS-13; ô KH **viền đỏ**; ngay dưới: hộp nền hồng viền đỏ, icon người-khoá đỏ, câu đỏ "KH KCN Đình Vũ — Ban quản lý đã được Kinh doanh Nguyễn Văn An đăng ký chăm sóc từ ngày 01/12/2026 tới ngày 31/12/2026." + dòng 2 nhỏ "Không lưu được nhu cầu. Liên hệ quản lý nếu cần bàn giao khách." Nút Lưu vẫn hiện.
2. **App**: `CskhCareLockNote(message)` — chưa có ảnh; cần đo khớp (viền đỏ ô KH, icon, dòng 2).
3. **Dữ liệu**: care-lock {locked, message, owner_name, from, to} ✔. Dòng 2 không có trong API ⇒ chữ cố định ở app (hoặc BE thêm) — hỏi gộp.
4. **Xung đột**: chữ đỏ cho câu thông báo — CLAUDE.md HRM "CHỮ MÀU ĐỎ CHỈ DÙNG CHO LỖI VALIDATE" (`HRM/CLAUDE.md`, mục chữ đỏ). Ở đây là chặn lưu (gần lỗi) ⇒ xung đột nhẹ.
5. —

## CS-14 · Lỗi validate (TPE ZAf2X · Toyota a1dpz)

1. **Bản vẽ**: toast tối "✕ Vui lòng kiểm tra dữ liệu nhập" · ô lỗi viền đỏ + dòng "**(!)** Bắt buộc phải nhập" (có icon) · TPE: placeholder "Chọn lĩnh vực Công ty kinh doanh", "Chọn nhóm ngành", "Chọn tháng", Người liên hệ khoá "Chọn khách hàng trước" › · Toyota: Loại xe lỗi ở cột trái hàng 2 cột, "Nhập giá trị" cột phải.
2. **App** (ảnh 08): toast ✔, viền đỏ ✔, câu lỗi **không icon (!)**; bố cục 1 cột như CS-13.
3. **Dữ liệu**: 422 errors ✔.
4. **Xung đột**: icon (!) trước câu lỗi = sửa widget chung `MeetingFieldError` (mọi form app) ↔ `app-ui-convention/SKILL.md:46-48`.
5. —

## CS-17 · Chọn khách hàng (TPE hxpre · Toyota Luwqw)

1. **Bản vẽ**: header ‹ · "Chọn khách hàng" · ô tìm xám có ⊗ xoá · dòng "Tìm theo tên, mã, SĐT, MST · **3 kết quả**" · **khung trắng bo góc** chứa dòng: **ô avatar tròn** (tòa nhà / người) · tên đậm (không mã) · chip "Tổ chức"/"Cá nhân" + "MST 0200456712 · Hải Phòng" / "0936 552 118 · Hà Nội" · **›** · dưới khung: "Không thấy khách hàng cần tìm? / Tạo nhanh khách hàng mới bằng nút bên dưới." · đáy nút xanh "👤+ Tạo khách hàng mới".
2. **App** (ảnh 09, `cskh_customer_picker_page.dart`): danh sách phẳng `AppPickTile`: "mã - TÊN" + "Cá nhân · SĐT" + dòng địa chỉ; không avatar, không chip, không ›, không dòng số kết quả, không câu gợi ý; nút đáy ✔.
3. **Dữ liệu**: fullname, customer_type_text, tax_code, mobile, province_name [K] ✔; tổng kết quả = meta.total (chưa kiểm khoá tổng ở API khách hàng). SĐT KH cá nhân người khác = null (api.md §7) ⇒ dòng phụ còn tỉnh.
4. **Xung đột** (mạnh): `app-list-page/SKILL.md:102-111` "Màn chọn — 1 khuôn chung… danh sách PHẲNG trên nền trắng… KHÔNG thẻ / khối gom nhóm, KHÔNG avatar, KHÔNG dấu ›… Không dòng 'KẾT QUẢ · n'". Bản vẽ trái cả 4 điểm. Bỏ mã KH khỏi dòng — không có quy tắc; ghi để biết (2 KH trùng tên khó phân biệt).
5. —

## CS-18 · Tạo nhanh KH Tổ chức (TPE kpKBC · Toyota ZRBiT)

1. **Bản vẽ**: header "Tạo nhanh khách hàng" · "Loại khách hàng *": **2 nút rời có icon** (👤 Cá nhân viền / 🏢 Tổ chức tô xanh) · "Loại hình tổ chức *" ⌄ · Tên khách hàng * · Mã số thuế * · vạch chia **"NGƯỜI LIÊN HỆ"** · Họ tên * · hàng 2 cột **SĐT * | Chức vụ *** · vạch chia **"ĐỊA CHỈ"** · hàng 2 cột **Tỉnh/TP * | Phường/Xã *** · Địa chỉ (placeholder "Số nhà, tên đường") · **hộp xanh ⓘ** "Người đại diện và địa chỉ xuất hoá đơn tự lấy theo người liên hệ và địa chỉ. Bổ sung đầy đủ trên web khi cần." · đáy [✕ Hủy] [💾 **Lưu**].
2. **App** (`cskh_quick_customer_page.dart`, chưa có ảnh): `MeetingSegmented` không icon; nhãn "Loại hình", "Số điện thoại", "Tỉnh/Thành phố"; placeholder Chức vụ "VD: Trưởng phòng Mua hàng", Địa chỉ "Số nhà, đường (không bắt buộc)"; không vạch chia nhóm (cần kiểm trên máy); 1 cột; không hộp ⓘ; nút "**Lưu và chọn**".
3. **Dữ liệu**: api.md §8 ✔.
4. **Xung đột**: 2 nút rời ↔ `MeetingSegmented` (như CS-13). Nút "Lưu" bản vẽ **khớp** `app-form/SKILL.md:69` "[Hủy][Lưu]" — app "Lưu và chọn" đang lệch cả bản vẽ lẫn bảng chữ (`app-ui-convention/SKILL.md:97` chỉ cho "Lưu và …" khi có bước sau thật — ở đây Lưu xong tự chọn KH, nên "Lưu" là đủ).
5. —

## CS-18b · Tạo nhanh KH Cá nhân, lỗi khi Lưu (TPE Iv6c4 · Toyota Mbdu4)

1. **Bản vẽ**: Cá nhân tô xanh · Tên khách hàng * · SĐT * viền đỏ + "(!) Đã có khách hàng dùng SĐT này" · dải xám: "👤 Trần Đức Minh · KCN Đình Vũ" (Toyota "Nguyễn Văn Hùng · KH cá nhân") · link phải "**Chọn KH này**" · "ĐỊA CHỈ" · Tỉnh/TP | Phường/Xã (Phường lỗi "Bắt buộc phải nhập") · Địa chỉ · [Hủy][Lưu].
2. **App**: có nút "Chọn KH này" (`cskh_quick_customer_page.dart:305`) — dạng nút hay link chưa đo; nhãn "Số điện thoại".
3. **Dữ liệu**: `duplicate_customer{id, fullname}` ✔ (`CustomerController.php:170`). Phần sau dấu "·" ("KCN Đình Vũ" = tên tổ chức của người liên hệ / "KH cá nhân") **THIẾU** — BE chỉ trả id + fullname. Câu lỗi "Đã có khách hàng dùng SĐT này" — do BE trả ở `errors.phone` (chưa kiểm nguyên văn câu BE).
4. **Xung đột**: icon (!) như CS-14.
5. —

---

## Tổng hợp thiếu dữ liệu BE (đợt 4a cấm sửa hrm-api)

| # | Trường | Dùng ở | Nơi thêm |
|---|---|---|---|
| B1 | `customer_type`, `customer_contact_name`, `customer_contact_phone` | Thẻ CS-10/10b/c/d (icon, chip loại KH, khối liên hệ + nút gọi, Toyota "SĐT khách hàng") | `CustomerDemandListResource` + select trong `CustomerDemandService` |
| B2 | `tracking_start_date` | "Chăm sóc 07/11 – 07/12/2026" trên thẻ | như B1 |
| B3 | số báo giá của nhu cầu | "📄 1 báo giá" trên thẻ | như B1 (`withCount`) |
| B4 | lọc `keyword` theo mã KH | ô tìm "Tìm theo tên, mã khách hàng" | `CustomerDemandService.php:387-395` |
| B5 | lịch sử nhu cầu: dòng "Lập báo giá"; nội dung dòng Tạo | CS-16 | ghi log khi lập báo giá (4c) / note lúc tạo |
| B6 | mã màu hex của màu xe | chấm màu CS-10/11/12/13 | form-options `vehicle_colors` (hoặc app giữ bảng 9 màu) |
| B7 | icon mức ưu tiên | badge HOT/WARM/COLD | không có trường icon trong danh mục mức ưu tiên |
| B8 | đếm cho badge "3" ở drawer | CS-00b | chưa rõ đếm gì |
| B9 | tax_code/province KH trong chi tiết (form Sửa) | dòng phụ ô KH CS-13 khi sửa | `CustomerDemandDetailResource` |
| B10 | thông tin phụ của KH trùng | CS-18b "· KCN Đình Vũ" | `duplicate_customer` |

---

## CÂU HỎI CHO USER

(Xếp theo mức ảnh hưởng. Mỗi câu 1 lựa chọn; ★ = đề xuất.)

1. **Nguyên tắc chung khi bản vẽ trái skill app** — `app-ui-convention/SKILL.md:50-56` chốt 29/10: "QUY TẮC CHUNG + COMPONENT CHUNG > file thiết kế". Yêu cầu mới "app khớp bản vẽ 100%" đảo thứ tự đó.
   1. Bản vẽ thắng cho phân hệ CSKH (chỉ trong màn CSKH, không đổi widget chung) — các câu dưới vẫn hỏi từng điểm. ★
   2. Bản vẽ thắng toàn app — sửa luôn widget chung + skill (ảnh hưởng mọi màn đang có).
   3. Giữ skill thắng, chỉ lấy bố cục/nội dung từ bản vẽ (như cũ).
2. **Dữ liệu BE còn thiếu cho thẻ danh sách** (B1–B3: loại KH, người liên hệ + SĐT, ngày bắt đầu chăm sóc, số báo giá) — đợt 4a đang cấm sửa hrm-api; thiếu thì thẻ không thể giống bản vẽ (mất khối liên hệ + nút gọi, chip loại KH, vế "từ ngày").
   1. Cho phép sửa hrm-api nhánh `gop_db-tao-nhu-cau-doc-lap` (chỉ thêm trường vào `CustomerDemandListResource` + select, không migration). ★
   2. Không sửa BE: ẩn các phần thiếu, ghi việc BE sang 4b.
   3. App gọi thêm `GET customer-demands/{id}` cho từng thẻ (N+1, không khuyến nghị).
3. **Thanh đáy màn chi tiết ở 4a** (bản vẽ [✎][Ghi chăm sóc][Lập báo giá]; 2 nút sau thuộc 4b/4c; skill: Sửa nằm ở ⋮, nút phải có chữ).
   1. 4a: thanh đáy chỉ 1 nút "✎ Sửa" (có chữ, nút trắng); 4b/4c thêm 2 nút kia và Sửa thu về nút vuông chỉ icon như bản vẽ. ★
   2. Làm đúng bản vẽ ngay: nút vuông chỉ icon ✎ đứng một mình ở 4a.
   3. Giữ Sửa trong menu ⋮, không thanh đáy tới 4b.
4. **Nút đơn chọn trong form (Mức ưu tiên, Phương thức liên hệ, Loại khách hàng)**: bản vẽ = 3 nút rời tô đặc màu (Hot đỏ, Warm cam, phương thức xanh) + "· N ngày"; skill = `MeetingSegmented` nền trắng trượt.
   1. Theo bản vẽ, dựng 1 widget mới dùng chung (vd `AppChoiceButtons`) + ghi vào `app-components`. ★
   2. Giữ `MeetingSegmented`, chỉ thêm "· N ngày" và đổi thứ tự (Mức ưu tiên trước).
5. **Màn chọn khách hàng CS-17**: bản vẽ có khung thẻ, avatar, chip loại KH, ›, dòng "3 kết quả", câu gợi ý; skill khuôn PK (chốt 06/11) cấm cả 4.
   1. Theo bản vẽ riêng cho CSKH. 
   2. Giữ khuôn PK, chỉ thêm chip loại KH + dòng phụ "MST/SĐT · tỉnh" và câu gợi ý khi tìm không ra. ★
   3. Theo bản vẽ và đổi khuôn PK toàn app.
6. **Bảng lọc CS-11**: thứ tự trường + chip ưu tiên có icon/tô màu + nhãn phụ "chọn nhiều / chọn 1 · mặc định" + icon ✓ ở nút Xem. Skill: thứ tự = layout "Cài đặt bộ lọc" web `assign_customer_demands`; kiểu chip/nút = widget chung `showFilterSheet`.
   1. Thứ tự theo web (người dùng tự sắp bằng Cài đặt bộ lọc); kiểu chip giữ widget chung. ★
   2. Đổi thứ tự mặc định web theo bản vẽ (Khách hàng trước Kinh doanh, Nguồn + Mức ưu tiên trước Trạng thái) + đổi widget chung cho mọi màn.
   3. Theo bản vẽ chỉ ở app (lệch web).
7. **Header không có icon Chat** (mọi màn trong bản vẽ chỉ có chuông; `PrimaryAppBar` tự thêm Chat ở bản có chat, mọi phân hệ đang có). Màn chi tiết / form / lịch sử bản vẽ còn **không có chuông** (skill: chuông ở mọi màn).
   1. Giữ Chat + chuông như mọi phân hệ (bản vẽ vẽ thiếu). ★
   2. Ẩn Chat trong phân hệ CSKH; màn con ẩn cả chuông như bản vẽ.
8. **Số tiền rút gọn trên thẻ** ("1.2 tỷ", "955 triệu") vs quy tắc số `1,200,000,000`.
   1. Thẻ danh sách rút gọn (tỷ/triệu, dấu "." thập phân, tối đa 2 số lẻ), chi tiết + form giữ số đủ. ★
   2. Mọi nơi số đủ `#,##0`.
9. **"Kinh doanh: Bạn"** (thẻ, chi tiết, đầu nhóm) vs quy tắc hiển thị NV `Tên - Mã phòng - Mã NV`.
   1. Là mình thì ghi "Bạn", người khác ghi tên (thẻ: tên ngắn; chi tiết: `Tên - Mã phòng - Mã NV`). ★
   2. Luôn ghi đủ `Tên - Mã phòng - Mã NV`.
10. **Thẻ danh sách không có badge trạng thái** (skill: badge trạng thái bên phải dòng đầu). Khi lọc Đóng / Đã lập dự án TKT thẻ sẽ không cho biết trạng thái.
    1. Ẩn badge khi "Đang theo dõi", hiện badge BE khi trạng thái khác. ★
    2. Đúng bản vẽ: không bao giờ hiện.
    3. Luôn hiện (như app hiện tại).
11. **Badge mức ưu tiên "HOT/WARM/COLD" viết hoa + icon 🔥☀❄** (BE trả "Hot" + màu, danh mục không có icon; danh mục sửa được trên web).
    1. Viết hoa + icon map theo `sort_order` 1/2/3, mức thêm mới không icon. ★
    2. Thêm cột icon vào danh mục mức ưu tiên (BE + web).
    3. Giữ chữ BE nguyên văn, không icon.
12. **Đầu màn chi tiết không có mã KH** (skill: chip loại · mã). Màn chọn KH bản vẽ cũng bỏ mã.
    1. Thêm mã KH nhỏ xám cạnh chip "Tổ chức" (không chip "Nhu cầu"). ★
    2. Đúng bản vẽ: không mã ở đâu cả.
13. **Đóng nhu cầu CS-15**: bản vẽ nút đỏ "⊗ Đóng nhu cầu" và không hỏi lại; skill: nút đỏ chỉ Xóa/Từ chối/Hủy phiếu; app đang nút xanh "Xác nhận đóng" + hỏi thêm hộp thoại.
    1. Theo bản vẽ: nút đỏ "Đóng nhu cầu", bỏ hộp xác nhận thứ 2, ghi bổ sung "Đóng nhu cầu" vào danh sách DangerButton của skill. ★
    2. Nút xanh "Đóng nhu cầu", bỏ hộp thứ 2.
    3. Giữ như app (nút xanh + hộp xác nhận).
14. **CS-01b Tổng quan rỗng** — bản vẽ 4 ô cũ + thẻ rỗng có nút "+ Tạo nhu cầu" (trùng nút giữa); CS-01 có 8 ô.
    1. Giữ lưới 8 ô (số 0) + thẻ rỗng như bản vẽ kèm nút "Tạo nhu cầu" (ngoại lệ được phép cho màn rỗng). ★
    2. Lưới 8 ô + thẻ rỗng không nút.
    3. Đúng bản vẽ 4 ô.
    — Và điều kiện "rỗng": app suy từ mọi số = 0 (không có tổng nhu cầu của tôi trong overview). Chấp nhận? (★ chấp nhận ở 4a.)
15. **Lịch sử CS-16**: nhãn "Tạo nhu cầu / Sửa nhu cầu" (bản vẽ) vs "Tạo mới / Thay đổi thông tin" (BE theo skill entity-history); dòng Tạo bản vẽ có "Nguồn… (app) · Thời gian ĐK chăm sóc: 30 ngày" nhưng BE ghi "Tạo mới nhu cầu khách hàng".
    1. Dựng timeline + icon như bản vẽ, nhãn giữ chữ BE, nội dung giữ note BE (tách " · " thành dòng). ★
    2. App đổi nhãn theo bản vẽ.
    3. Sửa BE ghi thêm nội dung lúc tạo (cần cho phép sửa BE).
16. **Ô tìm "Tìm theo tên, mã khách hàng"** — BE `keyword` hiện không lọc mã KH (lọc tên KH, mã/tên meeting, nhóm ngành).
    1. BE thêm lọc mã KH, placeholder theo bản vẽ. ★ (gộp với câu 2)
    2. Không sửa BE, placeholder ghi đúng "Tìm theo tên khách hàng, nhóm ngành, meeting".
17. **Form TPE: Lĩnh vực và Nhóm ngành tách 2 ô** (bản vẽ) vs app gộp "Lĩnh vực › Nhóm ngành" 1 ô.
    1. Tách 2 ô như bản vẽ (chọn Lĩnh vực xong mới mở Nhóm ngành). ★
    2. Giữ 1 ô gộp.
18. **Khánh thành dự án** — bản vẽ chọn **tháng/năm** "06/2027"; app + BE dùng ngày.
    1. Chọn tháng, lưu ngày 01 của tháng, hiện "MM/yyyy" ở app (web vẫn ngày). 
    2. Giữ chọn ngày, chỉ đổi nhãn "Khánh thành dự án" + hàng 2 cột. ★ (đỡ lệch web)
19. **Form Toyota: Người liên hệ** — bản vẽ Toyota không có ô này (design.md: "KH cá nhân ẩn Người liên hệ"); app đang hiện cho cả Toyota.
    1. Toyota: ẩn khi KH cá nhân, hiện khi KH tổ chức. ★
    2. Toyota: ẩn luôn.
20. **Chữ lối tạo nhanh KH**: bản vẽ dùng 3 chữ "Khách hàng mới" (link CS-13) · "Tạo khách hàng mới" (nút CS-17) · "Tạo nhanh khách hàng" (tiêu đề CS-18); skill: "Thêm nhanh khách hàng".
    1. Giữ đúng chữ bản vẽ. ★ (user đã vẽ có chủ đích)
    2. Đồng nhất "Thêm nhanh khách hàng" ở cả 3 chỗ.
    — Kèm: nút lưu tạo nhanh: bản vẽ "Lưu", app "Lưu và chọn" ⇒ ★ đổi về "Lưu".
21. **Thanh đáy / 4b–4c trong 4a**: tab Báo giá + Khách hàng (app đang có, nội dung "Chức năng đang được xây dựng." — Ruling R7) vs ruling plan-4a "phần chưa có màn → KHÔNG hiện"; drawer bản vẽ có "Báo giá" (badge) nhưng không "Khách hàng".
    1. Giữ 2 tab rỗng (ModuleShell bắt 4 tab), drawer ẩn Báo giá tới 4c. ★
    2. Ẩn 2 tab (phải sửa `ModuleShell` chung).
22. **Drawer CS-00b**: nút CTA "+ Tạo mới" (trùng nút giữa, nhưng Đào tạo đang có CTA) và badge "3" ở Nhu cầu khách hàng (chưa rõ đếm gì).
    1. Thêm CTA mở cùng sheet Tạo mới; badge = số "Cần chăm sóc hôm nay" (`tiles.care_today.count`). ★
    2. Thêm CTA; badge = "Sắp hết hạn chăm sóc".
    3. Không CTA, không badge.
23. **Icon (!) trước câu lỗi đỏ** (CS-14, CS-15, CS-18b) — phải sửa widget chung `MeetingFieldError` (mọi form app).
    1. Thêm icon vào widget chung (toàn app đồng bộ). ★
    2. Chỉ CSKH dùng biến thể có icon.
    3. Không icon.
24. **Bảng lọc Toyota không có "Hết hạn 7 ngày qua"** (TPE có) — app đang hiện cho cả 2.
    1. Theo bản vẽ: Toyota ẩn (Toyota thời hạn = 0 thì không có hết hạn) — nhưng ô Tổng quan "KH vừa hết hạn" Toyota vẫn có và mở đúng lọc này.
    2. Giữ cho cả 2 cổng (ô Tổng quan Toyota cần lối này). ★
25. **Dòng chăm sóc hôm nay / thẻ: nút Trực tiếp** — bản vẽ Tổng quan nút ✓ (Hoàn thành chăm sóc = 4b), thẻ danh sách nút ☎ cho Trực tiếp.
    1. 4a: Gọi điện ☎ gọi máy, Nhắn tin 💬 mở SMS, Trực tiếp ẩn nút ở Tổng quan (4b thêm ✓), thẻ danh sách Trực tiếp hiện ☎. ★
    2. 4a hiện ✓ nhưng chạm báo "chưa có" (nút chết — không khuyến nghị).
26. **Nhóm ở chế độ Kinh doanh / Thị trường mặc định gập** (bản vẽ: chỉ nhóm của mình / nhóm đầu mở) vs A20 "mặc định mở".
    1. Nhóm của mình mở, nhóm khác gập (Thị trường: nhóm đầu mở). ★
    2. Mở hết (A20, app hiện tại).
27. **Chấm màu xe** — API chỉ có code + tên màu, không mã hex.
    1. App giữ bảng 9 màu cố định code → hex (A23 đã chốt danh sách cố định). ★
    2. BE trả thêm hex trong form-options.
28. **Câu thứ 2 ở hộp ràng buộc CS-13c** "Không lưu được nhu cầu. Liên hệ quản lý nếu cần bàn giao khách." (không có trong API) + hộp chữ đỏ (quy tắc HRM: chữ đỏ chỉ cho lỗi).
    1. App thêm câu cố định, giữ đỏ như bản vẽ (là lỗi chặn lưu). ★
    2. BE trả câu trong `message`.
29. **Chữ cạnh ngày nhắc ở đầu chi tiết** — bản vẽ "Gọi lại dd/mm" (Gọi điện), "Hẹn gặp dd/mm" (Trực tiếp); Nhắn tin chưa vẽ.
    1. Nhắn tin = "Nhắn lại dd/mm". ★
    2. Nhắn tin chỉ "🔔 dd/mm".
30. **Thẻ phân hệ CS-00a**: dòng phụ "Khách hàng tiềm năng" + icon người-kính lúp (app: "Nhu cầu & chăm sóc khách hàng" + icon `support_agent`).
    1. Theo bản vẽ (cả ô phân hệ trong drawer). ★
    2. Giữ app.
