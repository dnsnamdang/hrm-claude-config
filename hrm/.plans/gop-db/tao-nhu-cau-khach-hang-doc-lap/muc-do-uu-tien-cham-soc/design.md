# Mức độ ưu tiên chăm sóc + Lịch sử chăm sóc nhu cầu KH

Thuộc hồ sơ lớn `tao-nhu-cau-khach-hang-doc-lap/` (cùng đợt app CSKH trước bán + danh mục Nguồn KH).
Trạng thái: **HỒ SƠ ĐÃ DUYỆT (04/12/2026), ĐÃ VẼ PEN — chờ duyệt bản vẽ; chưa code** — code phải xin phép riêng.

## 1. Mục đích
Kinh doanh không bỏ quên khách: mỗi nhu cầu có **mức độ ưu tiên chăm sóc** (Hot / Warm / Cold) và
**phương thức liên hệ** (Gọi điện / Nhắn tin / Trực tiếp). Phần mềm tự nhắc liên hệ theo chu kỳ của mức,
tự thêm khách vào danh bạ cá nhân, và mỗi lần liên hệ xong được lưu thành **lịch sử chăm sóc** của nhu cầu.

Tình huống mẫu (user): tạo nhu cầu KH A, SĐT 09xx, mức Hot, liên hệ Gọi điện ⇒ Việc của tôi có nhắc
"Gọi điện KH A" + KH A vào danh bạ cá nhân ⇒ user đánh dấu xong ⇒ lưu về lịch sử chăm sóc.

## 2. Quyết định user chốt (04/12/2026)
| # | Nội dung |
|---|---|
| P1 | **Nhắc lặp tới khi nhu cầu kết thúc**: xong 1 lần ⇒ tự tạo nhắc kế tiếp sau N ngày theo mức; dừng khi nhu cầu Đóng / Đã lập dự án TKT / tự hết hạn. |
| P2 | Bấm Xong nhắc chăm sóc ⇒ mở ô **Kết quả liên hệ BẮT BUỘC**, đổi được mức ưu tiên (+ phương thức) tại chỗ; nhắc kế tiếp tính theo mức mới. Nhắc việc thường vẫn tick 1 chạm như cũ. |
| P3 | Cấu hình mức đặt trong **menu phân hệ CSKH trước bán** (nhóm cấu hình của phân hệ). |
| P4 | **Bàn giao nhu cầu ⇒ chuyển nhắc đang chờ sang người mới** (+ thêm KH vào danh bạ của họ); lịch sử cũ giữ nguyên, ghi rõ ai chăm sóc. |
| P5 | Có nút **"Ghi chăm sóc"** ở chi tiết nhu cầu (liên hệ ngoài lịch nhắc) ⇒ ghi 1 dòng lịch sử và **dời nhắc đang chờ** về hôm nay + N ngày. |
| P6 | Nhu cầu cũ (trước tính năng) **để trống mức, chưa nhắc**; thẻ hiện nhãn "Chưa đặt mức ưu tiên"; chọn mức khi Sửa / Ghi chăm sóc thì bắt đầu nhắc. Tổng quan thêm ô đếm "Chưa đặt mức ưu tiên". |
| P7 | Cách làm: **dùng lại nhắc việc cá nhân (`personal_todos`) + bảng lịch sử chăm sóc mới** (phương án 1 — xem §4). |

## 3. Quyết định của Claude (user chưa xác nhận — xem khi duyệt)
- Nhóm menu mới **"Thiết lập"** cuối menu CSKH trước bán (`components/subsystem-menu/presale.js`, hiện chưa có nhóm cấu hình; đặt tên như nhóm "Thiết lập" của Bán hàng), mục **"Mức độ ưu tiên chăm sóc"**.
- Màn cấu hình là **danh sách sửa được theo công ty**: tên, màu, số ngày nhắc, thứ tự, đang dùng/ngừng. Dữ liệu khởi tạo mỗi công ty: Hot 1 ngày (đỏ) · Warm 3 ngày (cam) · Cold 7 ngày (xanh). Không xoá mức đã có nhu cầu dùng — chỉ ngừng dùng.
- Phương thức liên hệ là **danh sách cố định trong code** (Gọi điện / Nhắn tin / Trực tiếp) — kèm icon và nút hành động tương ứng (gọi `tel:`, nhắn `sms:`, trực tiếp không có nút).
- Hai trường mới **bắt buộc khi tạo nhu cầu**, trên **cả web lẫn app**, cả TPE lẫn Toyota; đặt cùng hàng với nhau, ngay dưới hàng Nguồn khách hàng.
- Nhắc giao cho **Kinh doanh chủ trì** của nhu cầu, vào danh sách hệ thống **"Việc công ty"**. Ngày nhắc đầu = ngày tạo + N (Hot 1 ⇒ hôm sau), giờ nhắc 08:00. Tiêu đề: "{Phương thức} {Tên KH} – {SĐT}" (vd "Gọi điện Công ty A – 0912…").
- Danh bạ: SĐT lấy từ người liên hệ của nhu cầu (KH cá nhân / Toyota: SĐT KH). Đã có số trong danh bạ người đó (khớp `phone_normalized`) thì dùng lại, không tạo trùng; tạo mới với `source = SOURCE_CUSTOMER (3)` + `source_customer_id`. Không có SĐT ⇒ vẫn tạo nhắc, không gắn danh bạ.
- Nhu cầu Đóng / Lập dự án TKT / hết hạn ⇒ **xoá nhắc chăm sóc chưa xong** của nhu cầu (lịch sử giữ nguyên). Mở lại nhu cầu (nếu có luồng) ⇒ tạo lại nhắc.
- Sửa nhu cầu đổi mức ⇒ dời nhắc đang chờ = **ngày lần chăm sóc gần nhất (hoặc ngày tạo) + N mới**; nếu ngày đó đã qua thì = hôm nay.
- Nhắc chăm sóc **không bỏ Xong được** và **không tự xoá/sửa ngày tay ở Việc của tôi** (khoá giống việc hệ thống) — muốn đổi nhịp thì đổi mức trên nhu cầu. Mỗi nhu cầu chỉ có **tối đa 1 nhắc chưa xong**.
- Quyền xem lịch sử chăm sóc = **quyền xem nhu cầu** (ai xem được nhu cầu thấy toàn bộ lịch sử của nó). Ghi chăm sóc / hoàn thành nhắc: **Kinh doanh chủ trì** hiện tại (người khác không ghi thay).
- Dòng lịch sử **không sửa / không xoá** (là nhật ký), sai thì ghi dòng mới.

## 4. Các cách đã cân nhắc
1. **Dùng lại `personal_todos` + bảng lịch sử mới** — CHỌN. Thêm cột nullable trỏ nhu cầu vào nhắc việc ⇒ dùng lại thẻ, nút Gọi/Nhắn, danh bạ (`contact_id`), lịch, nhắc hạn trên web + app. Đổi luồng nhắc việc chỉ là **thêm có điều kiện** (chỉ nhắc có gắn nhu cầu), đúng ràng buộc "không ảnh hưởng luồng nhắc việc".
2. Lịch chăm sóc bảng riêng, hiện thành **loại việc thứ 7** trong Việc của tôi — cách ly tuyệt đối nhưng làm lại thẻ/nút/nhắc hạn/đẩy thông báo cả 2 nền tảng, không dùng lại được danh bạ gắn nhắc việc; ~gấp đôi khối lượng.
3. (Loại) Ghi lịch sử vào nhật ký thay đổi nhu cầu (CS-16) — nhật ký là ai sửa trường nào, trộn kết quả chăm sóc vào khó đọc, không gom được theo KH.

## 5. Dữ liệu
**Bảng mới `customer_care_priorities`** (danh mục mức): `id, company_id, name, color, remind_days (≥1), sort_order, is_active, created_by, updated_by, timestamps`.

**`meeting_investment_demands` thêm**: `care_priority_id` (nullable — nhu cầu cũ để trống, P6), `care_contact_method` (tinyint nullable: 1 Gọi điện · 2 Nhắn tin · 3 Trực tiếp), `last_cared_at` (datetime nullable). Bắt buộc ở tầng validate khi tạo mới, không ở DB.

**`personal_todos` thêm**: `customer_demand_id` (nullable, index). Nhắc thường để trống ⇒ hành vi cũ.

**Bảng mới `customer_care_logs`** — đặt theo **khách hàng**, để tab "Lịch sử trao đổi KH" (hướng chốt 22/11, xem `HRM/.plans/agent-chat/chat/ket-noi-phan-mem-ngoai/`) dùng chung về sau:
`id, company_id, customer_id, customer_demand_id (nullable), employee_id (người chăm sóc), contact_method, result (text, bắt buộc), care_priority_id (mức SAU lần này), care_priority_name (snapshot), source (1 Hoàn thành nhắc · 2 Ghi chăm sóc tay · 3 Hệ thống: bàn giao/đổi mức…), todo_id (nullable), cared_at, created_by, timestamps`.

## 6. Luồng
- **Tạo nhu cầu (web/app)**: lưu mức + phương thức ⇒ tìm/tạo danh bạ của Kinh doanh chủ trì ⇒ tạo 1 nhắc (`customer_demand_id`, `contact_id`, list "Việc công ty", start = hôm nay + N 08:00).
- **Hoàn thành nhắc** (API mới, vd `POST my-todo/todos/{id}/complete-care` nhận `result, contact_method, care_priority_id`): đánh dấu xong nhắc ⇒ ghi `customer_care_logs` ⇒ cập nhật mức/phương thức + `last_cared_at` trên nhu cầu ⇒ nhu cầu còn Đang theo dõi thì tạo nhắc kế tiếp (hôm nay + N mới). `toggleTodo` cũ **từ chối** nhắc có `customer_demand_id` (báo dùng hoàn thành chăm sóc).
- **Ghi chăm sóc tay** (P5): ghi log (source 2) ⇒ cập nhật nhu cầu ⇒ dời nhắc đang chờ về hôm nay + N (không có thì tạo).
- **Bàn giao** (`CustomerDemandHandoverService::handover`): chuyển `user_id` nhắc đang chờ sang người mới, gắn danh bạ của người mới (tạo nếu chưa có); ghi log hệ thống "Bàn giao từ A sang B".
- **Đóng / Lập dự án TKT / cron hết hạn**: xoá nhắc chưa xong của nhu cầu.

## 7. Giao diện (vẽ vào `meeting-mobile.pen` khu CSKH + màn web)
- **App** — CS-13 form: thêm hàng "Mức ưu tiên chăm sóc *" (chip màu) + "Liên hệ bằng *" (3 chip icon). CS-10 thẻ: chấm/nhãn mức màu + "Lần chăm sóc tới dd/mm"; nhãn xám "Chưa đặt mức ưu tiên". CS-12 chi tiết: dòng mức + phương thức + lần tới; khối **Lịch sử chăm sóc** (dòng thời gian: ngày giờ · người · icon phương thức · kết quả · đổi mức nếu có), nút **Ghi chăm sóc**. Màn mới: sheet **Hoàn thành chăm sóc / Ghi chăm sóc** (phương thức · kết quả * · mức sau lần này). CS-01 Tổng quan: ô "Chưa đặt mức ưu tiên" + "Cần chăm sóc hôm nay". Thẻ nhắc trong Việc của tôi: nhãn nhỏ "Chăm sóc nhu cầu" + bấm mở nhu cầu.
- **Web** — form nhu cầu thêm 2 ô; chi tiết nhu cầu thêm tab/khối Lịch sử chăm sóc + nút Ghi chăm sóc; Việc của tôi: tick nhắc chăm sóc mở modal kết quả; màn danh mục "Mức độ ưu tiên chăm sóc" (khuôn danh mục BaseCatalog).
- Mỗi màn app 2 bản TPE / Toyota như A6.

## 8. Ràng buộc
- **Không ảnh hưởng luồng nhắc việc** (feedback 15/11): mọi thay đổi ở nhắc việc chỉ áp khi `customer_demand_id` có giá trị; kiểm bằng chạy thật tạo/tick nhắc thường trên web + app.
- Cổng Toyota tách theo cấu hình cổng, không đổi TPE.
- `personal_todos.user_id` là **users.id**, nhu cầu lưu **employee** (`host_employee_id`) — phải ánh xạ employee → user khi tạo/chuyển nhắc.

## 9. Để lại cho người viết plan
- Ánh xạ employee ↔ user chính xác; NV không có tài khoản ⇒ bỏ qua nhắc, ghi log cảnh báo.
- Đẩy thông báo nhắc hạn: dùng cơ chế nhắc hạn sẵn có của personal_todos (kiểm xem đã có push chưa).
- Nhu cầu từ meeting (không độc lập): người nhận nhắc = Kinh doanh chủ trì hiện tại theo logic web; kiểm cột nào.
- Quyền màn danh mục mức (theo [[hrm-them-permission-moi]]: seeder theo tên).
- Có cần lọc danh sách nhu cầu theo mức ưu tiên không — đề xuất thêm vào filterFields `assign_customer_demands`.

## 10. Bản vẽ (04/12/2026 tối)
`meeting-mobile.pen` (sao lưu trước khi vẽ: `meeting-mobile.backup-20261204-truoc-uu-tien-cham-soc.pen`).
- **Sửa màn cũ** (TPE + Toyota): CS-13 form (2 ô chip + dòng gợi ý) · CS-12 chi tiết (dải chăm sóc, khối Lịch sử chăm sóc, đáy [✎][Ghi chăm sóc][Lập báo giá]) · CS-10 thẻ (dòng mức · phương thức · lần nhắc tới; "Chưa đặt mức ưu tiên") · CS-01 Tổng quan (ô Cần chăm sóc · Chưa đặt mức ưu tiên).
- **Nhóm ⑤ mới** (y 7052…9672): CS-40 Việc của tôi — nhắc chăm sóc · CS-41 sheet Hoàn thành chăm sóc · CS-42 sheet Ghi chăm sóc · CS-43 Lịch sử chăm sóc đầy đủ.
- Các hàng nhóm ② Toyota, ③, ⑤ đã dời xuống cho hết chồng lấn (CS-12/13 dài ra).
- **Màn web cấu hình mức**: không vẽ — chép khuôn danh mục Nhiên liệu (`pages/master-data/fuels/`, như danh mục Nguồn KH) + cột Màu, Số ngày nhắc.
- **04/12 tối v2 — thẻ danh sách nhu cầu (CS-10/10b) làm lại** theo góp ý "mức ưu tiên chưa nổi, nút gọi nhỏ, còn rối": vạch màu mức dọc mép trái + nhãn đặc HOT/WARM/COLD (icon lửa/nắng/bông tuyết) góc trái; góc phải = lần nhắc tới; tên KH to; 1 dòng phụ; hàng liên hệ + nút **Gọi / Nhắn 40px có chữ**; chân thẻ Chủ trì · Còn N ngày · báo giá. Bỏ badge "Đang theo dõi" khỏi thẻ (mặc định đã lọc trạng thái này).
- **v3 (góp ý "chưa thể hiện KH cá nhân/tổ chức, chưa hiện phương thức")**: cạnh nhãn mức thêm nhãn phương thức (icon + chữ); trước tên KH có icon tòa nhà / người + nhãn "Tổ chức" / "Cá nhân" đầu dòng phụ; hàng liên hệ: Tổ chức = tên người liên hệ / SĐT, Cá nhân = "SĐT khách hàng".
- **v4 (góp ý "nút gọi to quá đè nội dung", "thể hiện thêm Nguồn")**: nút liên hệ = nút tròn 40px chỉ icon; dòng nhãn dưới tên: "Tổ chức"/"Cá nhân" + "Nguồn: …" (nhu cầu từ meeting hiện "Từ meeting"); nhóm ngành/loại xe · giá trị lên dòng riêng ngay dưới tên.
- 04/12: user OK màn danh sách nhu cầu (thẻ v4). Bảng lọc CS-11 thêm Khách hàng (CustomerPickerPage) + Mức ưu tiên (chọn nhiều) — BE: tham số lọc customer_id + care_priority_ids (kèm 'chưa đặt'). Toyota không có trạng thái Đã lập dự án TKT (xem A17 hồ sơ app).
- 04/12 (góp ý màn xem nhu cầu): **Lịch sử chăm sóc thành POPUP** — CS-12 bỏ khối lịch sử trong thân màn, thêm nút "Lịch sử chăm sóc [số lần] · gần nhất dd/mm ›" ở đầu màn (dưới dải mức · phương thức · lần nhắc tới); CS-43 đổi từ màn đầy đủ thành bottom sheet trên nền CS-12, đáy [Đóng | Ghi chăm sóc] (Ghi chăm sóc chỉ hiện với Kinh doanh chủ trì hiện tại).
- 04/12 **Đồng nhất thiết kế mức ưu tiên ở mọi màn** (user): (a) NHÃN hiển thị = nền đặc màu (Hot #DC2626 · Warm #D97706 · Cold #0EA5E9) + icon trắng (flame / sun / snowflake) + chữ IN HOA HOT/WARM/COLD — dùng ở thẻ danh sách, đầu chi tiết, Việc của tôi, popup lịch sử (tóm tắt + dòng đổi mức); (b) NÚT CHỌN (form tạo/sửa, sheet Hoàn thành/Ghi chăm sóc, bảng lọc) = chưa chọn: nền trắng viền xám, icon màu mức; đã chọn: nền đặc màu mức, icon + chữ trắng. "Chưa đặt mức ưu tiên" = viền xám + icon circle-dashed. Đầu màn chi tiết nhu cầu (và các màn dùng chung đầu đó: menu ⋮, Đóng nhu cầu, Ghi chăm sóc, popup lịch sử) thêm nhãn loại KH "Tổ chức" (icon tòa nhà) / "Cá nhân" (icon người) trước dòng nhóm ngành / loại xe.
- 04/12 (user): nút chọn **Liên hệ bằng** cũng nền đặc khi chọn (#2E71C3, icon + chữ trắng; chưa chọn: nền trắng viền xám, icon xanh) — cùng quy tắc với nút chọn mức ưu tiên. Áp luôn cho nút chọn Loại khách hàng ở form tạo nhanh KH (CS-18/18b). Quy tắc chung: mọi nút chọn trong form/sheet/bảng lọc đã chọn = nền đặc.
- 05/12 (góp ý màn danh sách): thẻ nhu cầu CS-10/10b (TPE + Toyota) thêm dòng nền xám **"Chăm sóc dd/mm – dd/mm/yyyy"** (từ ngày bắt đầu theo dõi tới hạn đăng ký chăm sóc = `trackingStartDate()` → `deadlineDate()`) + bên phải **"Mỗi N ngày"** (icon repeat, N = số ngày nhắc của mức ưu tiên; chưa đặt mức ⇒ "Chưa có tần suất" màu cam). Đặt dưới hàng tag, trên hàng liên hệ. Chân thẻ giữ "Còn N ngày". Nút gọi/nhắn trên mọi thẻ đồng bộ nền đặc #2E71C3.
