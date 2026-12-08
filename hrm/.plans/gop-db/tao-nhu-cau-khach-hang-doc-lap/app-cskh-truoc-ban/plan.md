# CSKH trước bán (web + app) — Lộ trình plan

> Thiết kế: `design.md` (A1–A23) cùng thư mục · `../muc-do-uu-tien-cham-soc/design.md` · `../rang-buoc-dang-ky-cham-soc/design.md`
> · `../danh-muc-nguon-khach-hang/design.md`. Bản vẽ: `meeting-mobile.pen` khu CSKH (user DUYỆT 05/12/2026).
>
> **Duyệt plan ≠ cho code.** Mỗi đợt hỏi riêng: repo · nhánh · file · migration chạy vào DB nào.

## Thứ tự (user dặn 05/12: cấu hình + danh mục trên WEB làm TRƯỚC)

| Đợt | Nội dung | Repo | Plan chi tiết |
|---|---|---|---|
| **1** | **Web: cấu hình + danh mục** — danh mục Nguồn khách hàng · cấu hình Mức độ ưu tiên chăm sóc · nhóm menu "Thiết lập" của CSKH trước bán · quyền | hrm-api + hrm-client | `../cau-hinh-danh-muc-web/plan.md` — **XONG 05/12** (api 063891062 · client 1a51368da, chưa push) |
| 2 | BE + web nhu cầu: cột Nguồn KH / mức / phương thức / màu xe (Toyota, nhiều màu) / `last_cared_at`; validate; **ràng buộc đăng ký chăm sóc** (422 + API `care-lock`); nhắc chăm sóc qua `personal_todos` + `customer_care_logs`; móc vào Bàn giao / Đóng / Lập TKT / cron hết hạn; form + danh sách + chi tiết + bộ lọc web; Việc của tôi web: modal Hoàn thành chăm sóc | hrm-api + hrm-client | `../nhu-cau-cham-soc-web/plan.md` — **CODE XONG 06/12** (api 81e9b74d8 · client f365e51b7, chưa push; migration 2026_12_07_000001 đã chạy db_gop_6_11) |
| 3a | API cho app: danh sách nhu cầu 3 chế độ; KH tôi đã từng đăng ký + tình trạng; Tổng quan (8 ô + chăm sóc hôm nay); tìm KH; tạo nhanh KH | hrm-api | `../api-app-cskh/plan.md` — **CODE XONG 06/12** (api 25a7c0b00 + fix 048935765, chưa push; migration 2026_11_28_000001 đã chạy db_gop_6_11) |
| 3b | API báo giá nhanh (lưu phẳng, Loại xe báo giá Toyota, bộ lọc chọn hàng) | hrm-api + hrm-client | **CODE XONG 06/12** (api aca21d21a · client 36fab25cf, chưa push) — `api-app-cskh/plan-3b.md` |
| 4 | App TPE_APP: phân hệ CSKH trước bán (CS-00…CS-43), 2 biến thể TPE / Toyota — chia 4a / 4b / 4c (T13) | TPE_APP | `../app-cskh/plan-4a.md` — **4a CODE XONG 06/12** (TPE_APP feature/cskh-truoc-ban + hrm-api, chưa push); **4a ĐÃ PUSH 06/12** (TPE_APP origin/feature/cskh-truoc-ban 8a2ab81e · hrm-api 70e2f7d96); **4b CODE XONG 07/12** (TPE_APP 5af2e5ac + hrm-api 9a37a3554, ĐÃ PUSH 07/12; HANDOFF-4b.md); **4c plan viết 07/12** `../app-cskh/plan-4c.md` (chờ chốt Q1–Q3, chưa code) |

Lý do tách: mỗi đợt tự chạy được, test được; đợt sau dựa vào bảng / API của đợt trước. Đợt 1 nhỏ, không đụng
luồng nhu cầu đang chạy, nên làm trước để người dùng khai sẵn danh mục trước khi form bắt buộc chọn.

## Tồn cần user chốt (hỏi lần lượt trước khi code đợt tương ứng)

| # | Đợt | Câu hỏi | Đề xuất |
|---|---|---|---|
| T1 | 1 | "Thời gian đăng ký chăm sóc" ở đâu? | **CHỐT 05/12 (pa 2):** giữ chỗ cấu hình cũ (TPE: Lĩnh vực Công ty kinh doanh · Toyota: Cấu hình hạn); nhóm Thiết lập có mục "Thời gian đăng ký chăm sóc" mở đúng chỗ cũ theo cổng; đổi nhãn TPE "Thời gian hiệu lực nhu cầu" / "Thời hạn theo dõi" ⇒ **"Thời gian đăng ký chăm sóc"** (web + app). Không đổi dữ liệu / luồng. |
| T2 | 1 | Mã Nguồn KH? | **CHỐT 05/12 (pa 3): không có mã**, chỉ Tên (+ Mô tả, Trạng thái) |
| T3 | 1 | Ai được sửa cấu hình mức ưu tiên? | **CHỐT 05/12 (pa 1):** quyền mới `presale.thiet_lap_cskh_truoc_ban.configure` "Cấu hình phân hệ CSKH trước bán", dùng chung cho mọi cấu hình sau này của phân hệ |
| T1b | 1 | User 05/12: "cấu hình theo từng Công ty". Thời gian đăng ký chăm sóc TPE (Lĩnh vực, không có cột công ty) có tách theo công ty? | **CHỐT 05/12 (pa 3): giữ như hiện tại** — TPE theo lĩnh vực, dùng chung cả tập đoàn; Toyota theo công ty; Mức ưu tiên theo công ty. |
| T1c | 1 | Danh mục Nguồn KH theo công ty hay dùng chung? | **CHỐT 05/12 (pa 1): dùng chung mọi công ty trong cổng** (mỗi cổng TPE / Toyota một danh sách). |
| T4 | 2/3 | Mốc "sắp hết hạn" và "vừa hết hạn"? | **CHỐT 05/12 (pa 1):** "sắp hết hạn" dùng lại cấu hình có sẵn "Cảnh báo trước khi đóng nhu cầu (ngày)" (general_regulations theo công ty — cùng số với cron cảnh báo + cờ is_due_soon web); "KH vừa hết hạn" cố định 7 ngày qua. |
| T5 | 3 | Ô "KH vừa hết hạn" đếm cả KH KD khác vừa nhả (trong phạm vi xem)? | ~~CHỐT 06/12 (pa 1): Có~~ (bị T5b thay) — đếm mọi KH vừa hết hạn 7 ngày qua trong phạm vi người xem được thấy (của mình + KD khác). |
| T6 | 3 | Màn Khách hàng CS-30 | **CHỐT 06/12 (user sửa lại):** CS-30 = KH tôi ĐÃ TỪNG đăng ký (từng chủ trì ≥1 nhu cầu, mọi trạng thái). Khối tình trạng 5 giá trị (bỏ "Chưa có nhu cầu"); giữ CS-30b lọc nhanh "KH tôi đang đăng ký" + CS-31b. Bảng lọc Tỉnh/TP · Loại KH · Tình trạng. Thêm **CS-32 Tìm khách hàng** theo logic bảo mật web `CustomerService::index`. |
| T7 | 3 | CS-31b (KD khác giữ KH): vẫn cho Lập báo giá? | Cho (như bản vẽ; ràng buộc chỉ chặn tạo nhu cầu). |
| T5b | 3 | Sau T6: ô Tổng quan "KH vừa hết hạn" mở đâu? | **CHỐT 06/12 (pa 3) — THAY T5:** ô chỉ đếm KH do CHÍNH TÔI vừa nhả (nhu cầu tôi chủ trì bị cron đóng do hết hạn trong 7 ngày qua); chạm ⇒ danh sách nhu cầu CS-10 lọc "Hết hạn 7 ngày qua" (giá trị lọc mới; hết hạn = Đóng bởi cron, lịch sử AUTO_CLOSE_NOTE). |
| T8 | 3 | Nguồn "Đã chốt hợp đồng" | **CHỐT 06/12 (user sửa lại):** HĐ bán `hrm_contracts` trạng thái "KH đã ký", lập từ báo giá gắn nhu cầu (`quotations.customer_demand_id`) DO TÔI TẠO (`created_by`), ký trong tháng (`sign_date`). **Trạng thái (chốt 06/12 pa 1): từ "KH đã ký" trở đi** — đếm cả HĐ đã chuyển tiếp (Có hiệu lực, Đang thực hiện, Hết hiệu lực, quyết toán, thanh lý, Đóng…); KHÔNG đếm Đang tạo / Chờ duyệt (TP, pháp chế, BGĐ) / Không duyệt / Chờ KH ký. Chỉ HĐ gốc (không tính phụ lục). Danh sách trạng thái chính xác chốt khi viết plan theo `Contract::STATUS_*`. |
| T9 | 2 | Lưu nhiều màu xe? | **CHỐT 05/12 (pa 1): bảng phụ `customer_demand_vehicle_colors`** (demand_id, color_code) — khuôn customer_demand_products; lọc bằng join/exists, chạy mọi bản MySQL. |
| T10 | 3b | Loại xe báo giá Toyota (A7) làm ở đâu? | **CHỐT 06/12 (pa 1): cả web + app** — thêm cột Loại xe vào `quotations` (tự lấy theo nhu cầu, chọn tay khi không gắn nhu cầu); cổng Toyota: form báo giá web đổi ô Nhóm ngành ⇒ Loại xe, gửi duyệt bắt buộc Loại xe thay Nhóm ngành; TPE không đổi. Đợt 3b đụng hrm-api + hrm-client. |
| T11 | 3b | Mặc định bộ lọc chọn hàng (CS-25b/25c) theo cổng lưu ở đâu? | **CHỐT 06/12 (pa 1): app tự giữ mặc định theo cổng** (đọc `variant` từ form-options); chỉnh của từng người lưu bằng API web `human/filter-customizations` khoá `quotation_product_picker`. Máy chủ không thêm gì. |
| T12 | 3b | Form báo giá web Toyota cần mockup? | **CHỐT 06/12 (pa 1): không cần** — ô Nhóm ngành ⇒ Loại xe cùng vị trí, cùng kiểu select (vehicle_brands, 🔒 khi khoá), * khi gửi duyệt (nháp không bắt buộc), chọn nhu cầu tự điền Loại xe (đổi tay được); chi tiết / danh sách / bản in Toyota ghi "Loại xe" chỗ Nhóm ngành; TPE giữ nguyên. Kiểm bằng Playwright. |
| T13 | 4 | Chia Đợt 4 (≈40 màn × 2 cổng, app chưa có màn nhu cầu / báo giá)? | **CHỐT 06/12 (pa 1): 3 đợt con**, mỗi đợt kiểm xong trên máy ảo mới sang đợt sau — **4a** khung phân hệ + Tổng quan + Nhu cầu (CS-00…CS-18: danh sách 3 chế độ + lọc, chi tiết, tạo/sửa, đóng, lịch sử, chọn KH + tạo nhanh KH) · **4b** Khách hàng + Chăm sóc (CS-30…32, CS-40…43, Hoàn thành chăm sóc trong Việc của tôi) · **4c** Báo giá nhanh (CS-20…28). |
| T14 | 4 | App nhận biết cổng Toyota bằng gì? (app chưa có cờ cổng; máy chủ trả `variant` qua `customer-demands/form-options`) | **CHỐT 06/12 (pa 1): đọc `variant` từ máy chủ** — gọi 1 lần khi vào phân hệ, giữ dùng chung; không theo flavor. Kiểm Toyota trên `tpeLocal` bằng API chạy `CUSTOMER_DEMAND_FORM=toyota`. |
| T15 | 4 | Ai thấy thẻ phân hệ CSKH TRƯỚC BÁN trên app? | **CHỐT 06/12 (pa 1): mọi người; 07/12 bổ sung: chỉ bản app TPE** (local/dev/prod), công ty khác ẩn tới khi máy chủ có API (như web `isShow: true` + thẻ Công việc / Meeting); dữ liệu do máy chủ lọc theo quyền. Nút tạo nhanh KH ẩn khi không có quyền "Thêm khách hàng"; nút Lập báo giá ẩn khi không có `sale.bao_gia.create`. |
| T16 | 4 | Nhánh TPE_APP? | **CHỐT 06/12 (pa 1): `feature/cskh-truoc-ban` tách từ `origin/develop`**; 4a/4b/4c commit lên nhánh này; gộp develop → tpe chỉ khi user báo (sau khi API Đợt 3 lên gop_db). Tạo nhánh khi được phép code 4a. |
| T17 | 4 | Bật Chat cho app Toyota (A1b) trong Đợt 4? | **CHỐT 06/12 (pa 1): KHÔNG** — việc ngoài luồng, làm khi cập nhật app Toyota (bật `chatEnabled` cho `toyotasonglam` + kiểm chat/socket/push máy chủ Toyota). Thẻ CSKH vẫn chèn ngay dưới Công việc ở cả 2 bản. |

## Ghi chú chung
- Nhánh `gop_db-tao-nhu-cau-doc-lap` (worktree `websites/wt-tao-nhu-cau-doc-lap`) đang chậm `origin/gop_db`
  25 commit (api) / 19 commit (client) — menu CSKH trước bán đã sắp lại 04/12 trên gop_db. Đợt 1 bắt đầu bằng gộp
  `origin/gop_db` vào nhánh (hỏi trước).
- Toyota tách theo cấu hình cổng `CUSTOMER_DEMAND_FORM=toyota`; không đổi hành vi TPE vì Toyota.
- Không đổi luồng nhắc việc thường (chỉ nhánh có `customer_demand_id`).
