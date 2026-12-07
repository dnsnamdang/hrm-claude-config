# App CSKH trước bán — Đợt 4b: Khách hàng + Chăm sóc nhu cầu — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Kinh doanh xem danh sách KH mình đã từng đăng ký chăm sóc kèm tình trạng, tìm KH toàn hệ thống theo bảo mật web, xem chi tiết KH; hoàn thành nhắc chăm sóc (ghi kết quả bắt buộc) từ Việc của tôi / Tổng quan; ghi chăm sóc ngoài lịch và xem lịch sử chăm sóc ngay ở chi tiết nhu cầu — cả cổng TPE và Toyota.

**Architecture:** Tiếp khung 4a (`AppModule.cskh`, `CskhApiService`, `CskhPortal`, màn kiểu B). Tab "Khách hàng" thay chỗ giữ tạm (R7). Sheet chăm sóc dùng chung 1 widget cho CS-41 (Hoàn thành) và CS-42 (Ghi). Phân hệ Công việc (`ui/my_todo/`) chỉ thêm nhánh cho nhắc có `customer_demand_id` — nhắc việc thường giữ nguyên.

**Tech Stack:** như 4a — Flutter 3.41.7 (fvm), auto_route 11, injectable/getIt, Dio `authAppServerClient`, `flutter_test`, iOS simulator qua mobile-mcp.

**Spec:** `../app-cskh-truoc-ban/design.md` (A21, A22, A24) · `../muc-do-uu-tien-cham-soc/design.md` (P1–P7, §6, §10) · `../rang-buoc-dang-ky-cham-soc/design.md` · `../api-app-cskh/api.md` §3–§7 · quyết định 4a `quyet-dinh-thiet-ke-4a.md` (A1–A17, ngoại lệ A4 Chat + chuông mọi màn, C1–C9) · quyết định 4b `quyet-dinh-thiet-ke-4b.md` (Q1–Q8 ĐÃ CHỐT 06/12).

**Ảnh chuẩn Pen (xuất 06/12, rộng 393 @2x):** `pen-4b/<id>.png` — bảng dưới. **Điều kiện xong mỗi task UI:** controller chụp simulator đặt cạnh ảnh Pen (TPE + Toyota), khớp từng khối; lệch = chưa xong (memory lam-dung-100-theo-thiet-ke).

| Màn | TPE | Toyota |
|---|---|---|
| CS-30 Khách hàng — KH tôi đã từng đăng ký (5 tình trạng) | LA2N2 | yM0wR |
| CS-30b Lọc nhanh "KH tôi đang đăng ký" | CsYOX | c8wz6 |
| CS-31 Chi tiết KH — tôi đang đăng ký | tLjrU | apxlD |
| CS-31b Chi tiết KH — KD khác đang đăng ký | V58Zp | G60OFy |
| CS-32 Tìm khách hàng (bảo mật web) | zpXL6 | NJS3K |
| CS-40 Việc của tôi — nhắc chăm sóc | HPyR8 | J3yD3 |
| CS-41 Hoàn thành chăm sóc (sheet) | zvtnS | Z4htle |
| CS-42 Ghi chăm sóc (sheet trên CS-12) | HR65C | YuANm |
| CS-43 Lịch sử chăm sóc (sheet trên CS-12) | eFMpw | EToOJ |
| CS-00b Menu trái (Câu 7 — sửa theo bản vẽ) | izsIc | p3FEx0 |

**Đọc trước khi code (bắt buộc):** skill `app-ui-convention` → `app-components` → `app-module-shell`, `app-list-page`, `app-detail-page`, `app-form`, `app-hrm-api`, `app-simulator-test`.

## Global Constraints

- Repo `TPE_APP` nhánh `feature/cskh-truoc-ban` (đã push 06/12, HEAD 8a2ab81e), worktree `wt-tao-nhu-cau-doc-lap/tpe-app`. hrm-api nhánh `gop_db-tao-nhu-cau-doc-lap` (HEAD 70e2f7d96) — CHỈ sửa nếu user cho ở mục Tồn. KHÔNG push / merge khi user chưa cho.
- **Duyệt plan ≠ cho code** — hỏi riêng: repo · nhánh · file · có migration không (dự kiến KHÔNG migration).
- Giữ mọi quy ước 4a: cổng theo `variant` máy chủ; màu Chấm công khai ở `AppModule`; ngoại lệ A4 (Chat + chuông mọi màn CSKH); nút chọn đã chọn = nền đặc (A1); nhãn mức HOT/WARM/COLD viết hoa + icon (A8); số `#,##0` en_US; chữ + màu trạng thái do BE trả; câu lỗi có icon (!) (A12).
- Ghi chăm sóc / Hoàn thành chăm sóc: chỉ Kinh doanh ĐANG phụ trách (BE `assertOwner` 403) — app ẩn nút khi không phải mình phụ trách, không hiện xám.
- **Nhắc việc thường KHÔNG đổi hành vi** (feedback 15/11): mọi nhánh mới ở `ui/my_todo/` chỉ chạy khi `customer_demand_id != null`; kiểm bằng tick thật 1 nhắc thường trên simulator trước/sau.
- Hiện app develop tick nhắc chăm sóc ⇒ BE trả 422 "dùng Hoàn thành chăm sóc" (bug do BE Đợt 2 chặn) — Task 4 sửa luôn.
- KHÔNG `dart format` file có sẵn; agent nền không `make gen` / build / simulator (R3); `app_router.gr.dart` chỉ chèn khối route mới (R6).
- Kiểm: tài khoản namdangit@gmail.com + 1 tài khoản KD thứ 2 (KD khác giữ KH); API :8091 worktree, đổi cổng = khởi động lại CÙNG cổng; dữ liệu thử tiền tố `[TEST-4b]`, dọn sau khi kiểm.

## API dùng (đã có — `../api-app-cskh/api.md`)

| Màn | API |
|---|---|
| CS-30 / 30b | `GET assign/customer-care-app/customers` (`province_id`, `customer_type`, `care_status`, `only_active=1`, `keyword`?*) |
| CS-31 / 31b | `GET assign/customer-care-app/customers/{id}` + `GET assign/customer-demands?customer_id=` (mọi trạng thái) |
| CS-32 | `GET assign/customers` (`keyword` / số ⇒ `tax_code`) |
| CS-40 / 41 | `GET assign/my-todo` (`customer_demand_id`, `contact`) · `POST assign/my-todo/todos/{id}/complete-care` |
| CS-42 / 43 | `GET customer-demands/{id}/care-options` · `GET/POST customer-demands/{id}/care-logs` |

\* CS-30 ô tìm: bản vẽ CS-30 có ô "Tìm tên, mã, SĐT, MST khách hàng" — chạm ⇒ mở CS-32 (A24), không lọc tại chỗ.

## Tồn cần user chốt TRƯỚC KHI CODE (hỏi lần lượt, ghi vào `quyet-dinh-thiet-ke-4b.md`)

| # | Câu hỏi | Đề xuất |
|---|---|---|
| Q1 | CS-40 thẻ nhắc cần nhãn mức (HOT/WARM/COLD + màu); API my-todo chỉ trả `customer_demand_id` | hrm-api: item personal có `customer_demand_id` trả thêm `care_priority{id,name,color}` (MyTodoService normalize + PersonalTodoResource), eager load, không migration, PHPUnit |
| Q2 | CS-43 dòng "Đổi mức: WARM → HOT" + màu nhãn; `care-logs` chỉ trả `care_priority_name` | hrm-api: mỗi dòng trả `care_priority{id,name,color}` + `prev_priority{name,color}` (so với dòng liền trước của cùng nhu cầu); không migration |
| Q3 | CS-31 dòng "Người liên hệ khác · N người ›" — API chi tiết KH chỉ có 1 liên hệ | hrm-api: chi tiết KH trả `contacts[]` (tên, chức vụ, SĐT — SĐT theo luật che của web); chạm ⇒ sheet danh sách, chạm dòng gọi |
| Q4 | CS-31 / 31b nút "Lập báo giá" + khối BÁO GIÁ CỦA TÔI (báo giá là 4c) | giống C1/Câu 5 của 4a: ẩn nút "Lập báo giá" tới 4c; khối BÁO GIÁ CỦA TÔI hiện dữ liệu, dòng chưa chạm được tới 4c |
| Q5 | CS-31 nút ⋮ trên header — bản vẽ không có mục nào | ẩn ⋮ (app-detail-page: ⋮ chỉ khi có mục) |
| Q6 | Menu trái theo bản vẽ (Câu 7): icon ✎ trong ô Phân hệ + vân vòng tròn — bản vẽ không có mục "Khách hàng" | chỉ đổi cho CSKH (style riêng trong `_DrawerHeadStyle`, không đụng phân hệ khác, không đổi icon thẻ phân hệ A15); drawer giữ đúng bản vẽ: Tổng quan · Nhu cầu KH · (Báo giá 4c) — KHÔNG thêm "Khách hàng" |
| Q8 | CS-31b bản vẽ có nút "🔒 Tạo nhu cầu" XÁM, chạm ⇒ toast câu ràng buộc — rule app/web: nút không dùng được thì ẨN | theo bản vẽ (xung đột rule ⇒ user chốt) |
| Q7 | Đụng `ui/my_todo/` (4a đã cam kết không đụng) cho CS-40/41 | cho phép, chỉ nhánh `customer_demand_id`; thẻ nhắc chăm sóc không mở màn sửa nhắc, không vuốt xoá |

## Review Focus

1. **Nhắc việc thường không đổi** — tick 1 chạm, sửa, xoá, bước con của nhắc thường chạy như cũ. Test: `my_todo_care_branch_test.dart` cả 2 nhánh.
2. **Lưu chăm sóc 2 lần / bấm 2 lần** — nút Hoàn thành khoá khi đang gửi; lỗi 422 `result` tô ô Kết quả; 403 (đã bàn giao đi) ⇒ toast câu BE + tải lại.
3. **Câu "Nhắc kế tiếp / Nhắc đang chờ dời sang"** tính đúng từ `remind_days` mức ĐANG CHỌN (đổi mức ⇒ đổi câu ngay); mức chưa có `remind_days` ⇒ không hiện câu.
4. **Tình trạng KH 5 loại** — mỗi `care_status.key` đúng khối màu + nội dung; `other_active` khoá "Tạo nhu cầu" (CS-31b) + toast `care_lock.message`; `tracking` (N = 0) hiện đúng chữ BE.
5. **CS-32 che SĐT** — SĐT `null` ⇒ "-"; KH cá nhân người khác chỉ ra khi gõ đủ SĐT (BE lo).

---

### Task 1: Sheet chăm sóc dùng chung + API service (CS-41 / CS-42 khung)

**Files:**
- Modify: `app/lib/data/lib/src/repository/source/remote/api/api_services/app_server/cskh_api_service.dart` (+ `careOptions(int demandId)`, `careLogs(int demandId)`, `storeCareLog(int demandId, Map body)`, `completeCare(int todoId, Map body)`, `customers(Map q)`, `customer(int id)`)
- Modify: `app/lib/ui/cskh/cskh_models.dart` (+ `CskhCareOptions`, `CskhCareLog`, `CskhCustomerRow`, `CskhCareStatus`, `CskhCustomerDetail`)
- Create: `app/lib/ui/cskh/care/cskh_care_sheet.dart`
- Test: `app/test/ui/cskh/cskh_care_sheet_test.dart`, `app/test/ui/cskh/cskh_models_4b_test.dart` (+ fixtures chụp từ API :8091: care_options, care_logs, customers, customer_detail 5 tình trạng, my_todo_care_item)

**Interfaces:**
- Produces: `Future<bool> showCskhCareSheet(BuildContext, {required CskhCareSheetMode mode /* complete | log */, required int demandId, int? todoId, required String title /* "Gọi điện KCN Đình Vũ — Ban quản lý · Trần Đức Minh" */, String? pendingTodoLabel /* "Gọi điện 05/12" cho CS-42 */})` — trả `true` khi lưu xong; bắn `cskhDemandChanged`.
- Nội dung theo Pen zvtnS / HR65C: tiêu đề "Hoàn thành chăm sóc" | "Ghi chăm sóc"; dòng phụ; "Phương thức liên hệ với KH *" 3 nút (`CskhChoiceButtons`, mặc định = phương thức hiện tại của nhu cầu); "Kết quả liên hệ *" ô nhiều dòng; "Mức ưu tiên sau lần này *" 3 nút "Hot · 1 ngày" (mặc định = mức hiện tại); hộp xanh 🔔 câu nhắc; đáy [× Hủy] [✓ Hoàn thành] | [Hủy] [💾 Lưu].
- Câu nhắc: complete ⇒ "Nhắc kế tiếp: {Phương thức} {dd/MM} 08:00 ({Mức} · {N} ngày)." ; log ⇒ "Nhắc đang chờ '{pendingTodoLabel}' dời sang {dd/MM} 08:00 ({Mức} · {N} ngày)." (không có nhắc chờ ⇒ "Nhắc kế tiếp: …"). Ngày = hôm nay + N.

- [ ] **Step 1: Test đỏ** — model đọc fixture đúng; sheet: Kết quả trống bấm Lưu ⇒ không gọi API + "Bắt buộc phải nhập" dưới ô (icon !); đổi mức ⇒ câu nhắc đổi ngày + tên mức; body gửi `{result, contact_method, care_priority_id}` (complete gửi tới `todos/{id}/complete-care`, log gửi `care-logs`); 422 `result` ⇒ đỏ ô; đang gửi bấm lần 2 không gọi lại.
- [ ] **Step 2: Chạy** `fvm flutter test test/ui/cskh/cskh_care_sheet_test.dart test/ui/cskh/cskh_models_4b_test.dart` — Expected: FAIL.
- [ ] **Step 3: Cài đặt** theo Pen; bàn phím ảo đẩy sheet, không che nút; `showUnsavedChangesDialog` khi vuốt đóng lúc đã gõ.
- [ ] **Step 4: Test PASS + `fvm dart analyze lib/ui/cskh` sạch.**
- [ ] **Step 5: Commit** `feat(cskh): sheet Hoàn thành / Ghi chăm sóc dùng chung`.

### Task 2: Chi tiết nhu cầu — nút Lịch sử chăm sóc + Ghi chăm sóc (CS-12 / CS-42 / CS-43)

**Files:** Modify `app/lib/ui/cskh/demand/cskh_demand_detail_page.dart`; Create `app/lib/ui/cskh/care/cskh_care_history_sheet.dart`; Test `app/test/ui/cskh/cskh_care_history_test.dart`, sửa `cskh_demand_detail_test.dart`

**Interfaces:**
- Consumes: `careLogs`, `showCskhCareSheet(mode: log)`; cờ "mình đang phụ trách" = `host_employee_id == tôi` (đọc trường BE thật khi code; ghi ruling).
- Produces: đầu CS-12 nút "Lịch sử chăm sóc [N] · gần nhất dd/MM ›" (theo Pen v5rxD; 0 lần ⇒ "Chưa có lần chăm sóc"); đáy CS-12 = [✎] [Ghi chăm sóc] (Lập báo giá 4c); sheet CS-43 theo eFMpw: dải tóm tắt (nhãn mức · phương thức · "N lần · gần nhất dd/MM"), timeline mới nhất trên cùng (icon phương thức · "{Phương thức} · {Bạn|Tên}" · chip nguồn "Từ nhắc"/"Ghi tay" · giờ "dd/MM HH:mm" · kết quả · "Đổi mức: A → B" khi Q2 có), dòng Hệ thống xám icon ⇄; đáy [× Đóng] [Ghi chăm sóc] (Ghi chỉ người phụ trách).

- [ ] **Step 1: Test đỏ** — không phải người phụ trách ⇒ không có nút Ghi ở đáy CS-12 lẫn CS-43; nhu cầu meeting / đã đóng ⇒ không Ghi; 0 dòng ⇒ trạng thái rỗng; dòng source 3 hiện "Hệ thống"; employee là tôi ⇒ "Bạn".
- [ ] **Step 2–4:** chạy FAIL → cài đặt → PASS + analyze.
- [ ] **Step 5: Simulator** 2 cổng: ghi tay thật ⇒ toast "Cập nhật thành công", nút đầu màn tăng số lần, danh sách nhu cầu "Lần chăm sóc tới" đổi; kiểm DB `customer_care_logs` + `personal_todos.start_date` dời.
- [ ] **Step 6: Commit** `feat(cskh): lịch sử chăm sóc + ghi chăm sóc ở chi tiết nhu cầu`.

### Task 3: Tổng quan — Hoàn thành chăm sóc + khối KH tôi đang đăng ký chạm được (CS-01)

**Files:** Modify `app/lib/ui/cskh/overview/cskh_overview_page.dart`, `.../overview/cskh_overview_widgets.dart`; sửa `cskh_overview_test.dart`

- [ ] Dòng "CHĂM SÓC HÔM NAY": thêm nút ✓ (C8: Trực tiếp có nút ✓ ở 4b) / chạm ✓ ⇒ `showCskhCareSheet(mode: complete, todoId: todo_id)`; lưu xong tải lại Tổng quan.
- [ ] Khối "KH tôi đang đăng ký chăm sóc" › ⇒ tab Khách hàng bật lọc nhanh (CS-30b). Chip mức giữ chỉ hiển thị (R10).
- [ ] Test đỏ → PASS; simulator: hoàn thành 1 dòng ⇒ dòng biến mất, ô "Cần chăm sóc hôm nay" giảm 1.
- [ ] Commit `feat(cskh): hoàn thành chăm sóc từ Tổng quan`.

### Task 4: Việc của tôi — nhắc chăm sóc (CS-40 / CS-41) — phân hệ Công việc

**Files:** Modify `app/lib/ui/my_todo/widget/work_item_card.dart`, `app/lib/ui/my_todo/my_todo_actions.dart`, model item my-todo (đọc `customer_demand_id`, `care_priority` khi Q1 có); Test `app/test/ui/my_todo/my_todo_care_branch_test.dart`

- [ ] **Step 1: Test đỏ** — item `customer_demand_id != null`: dòng 2 "Chăm sóc nhu cầu" (màu phân hệ) + nhãn mức; dòng liên hệ từ `contact`; nút tròn theo phương thức (☎ `tel:` / 💬 `sms:` / Trực tiếp không nút); tick ⇒ mở sheet complete, KHÔNG gọi `toggleTodo`; chạm thẻ ⇒ `CskhDemandDetailPage(id)`; không vuốt xoá / không mở màn sửa nhắc. Item thường: tick ⇒ `toggleTodo` như cũ (test giữ hành vi).
- [ ] **Step 2–4:** FAIL → cài đặt → PASS + analyze `lib/ui/my_todo`.
- [ ] **Step 5: Simulator** (phân hệ Công việc): tick nhắc thường thật (trước/sau giống nhau); tick nhắc chăm sóc ⇒ sheet ⇒ Hoàn thành ⇒ nhắc biến khỏi Hôm nay, có nhắc mới ngày + N; kiểm DB.
- [ ] **Step 6: Commit** `feat(my-todo): nhắc chăm sóc nhu cầu mở Hoàn thành chăm sóc`.

### Task 5: Danh sách KH + lọc (CS-30 / CS-30b)

**Files:** Create `app/lib/ui/cskh/customer/cskh_customer_list_page.dart`, `.../customer/cskh_customer_card.dart`, `.../customer/cskh_care_status_block.dart`, `.../customer/cskh_customer_filter_sheet.dart`; Modify `app/lib/ui/cskh/cskh_shell_tabs.dart` (tab Khách hàng thật, bỏ "đang xây dựng"); Test `cskh_customer_list_test.dart`, `cskh_care_status_block_test.dart`

- [ ] **Step 1: Test đỏ** — khối tình trạng theo `care_status.key` (Pen LA2N2): `mine_active` xanh "Bạn đang đăng ký chăm sóc" + từ–đến + "· Còn N ngày" (≤ cảnh báo ⇒ cam) + nhãn mức + "⇄ Mỗi N ngày" (chưa đặt mức ⇒ "Chưa đặt mức ưu tiên — mở nhu cầu để đặt"); `other_active` cam "{Tên} đang đăng ký chăm sóc"; `tracking` theo chữ BE; `expired` xám "Hết hạn đăng ký chăm sóc" + từ–đến + "{KD} · chưa lập dự án / chưa chốt ⇒ KH được nhả, ai cũng tạo nhu cầu được"; `contracted` tím "Đã chốt hợp đồng" + "số · ký dd/MM/yyyy · giá trị rút gọn · KD"; `closed` xám "Đã đóng nhu cầu" + "ngày · KD · Lý do: …" (reason project ⇒ chữ BE). Chân thẻ "N nhu cầu · N báo giá" + "+ Tạo nhu cầu" (ẩn khi `other_active`). Lọc nhanh icon người ✓ ⇒ `only_active=1` + dòng "Đang lọc: KH tôi đang đăng ký ×". Lọc ra 0 vẫn có dòng Tổng + bỏ lọc.
- [ ] Menu trái (`ModuleMenus.cskh`): thêm mục "Khách hàng" sau "Báo giá" (icon `Icons.people_alt_outlined` như tab, không badge, chạm = chuyển tab) — Q6 bổ sung, ảnh izsIc / p3FEx0 (đã sửa 06/12).
- [ ] **Step 2–4:** FAIL → cài đặt (bảng lọc: Tỉnh/TP · Loại KH · Tình trạng (5) — kiểu bảng lọc riêng CSKH như CS-11 A3; ô tìm chạm ⇒ CS-32; nút ☎ gọi `mobile`; tải thêm cuối trang) → PASS.
- [ ] **Step 5: Simulator** 2 cổng: đủ 5 tình trạng (tạo dữ liệu `[TEST-4b]` nếu thiếu: hết hạn, đóng, HĐ ký); tổng = `meta.total`; "+ Tạo nhu cầu" mở form điền sẵn KH.
- [ ] **Step 6: Commit** `feat(cskh): tab Khách hàng — KH tôi đã từng đăng ký`.

### Task 6: Chi tiết KH (CS-31 / CS-31b) + Tìm KH (CS-32)

**Files:** Create `app/lib/ui/cskh/customer/cskh_customer_detail_page.dart`, `.../customer/cskh_customer_search_page.dart`; Test `cskh_customer_detail_test.dart`, `cskh_customer_search_test.dart`

- [ ] **Step 1: Test đỏ** — CS-31: chip loại + mã, tên, "MST … · Tỉnh" (Cá nhân: SĐT); khối tình trạng (Task 5); THÔNG TIN: Tổ chức = người liên hệ · chức vụ / SĐT · email ›(gọi); Cá nhân (Toyota apxlD) = "SĐT khách hàng"; địa chỉ + phường, tỉnh; "Người liên hệ khác" (Q3); NHU CẦU · N: mọi nhu cầu KH trong phạm vi xem (TPE nhóm ngành / Toyota loại xe · giá trị rút gọn, "{Bạn|KD} · từ – đến · Còn N ngày", badge BE) chạm ⇒ CS-12; BÁO GIÁ CỦA TÔI · N (rỗng ⇒ "Chưa có báo giá của bạn cho khách này"); đáy [☎] [+ Tạo nhu cầu] [Lập báo giá — Q4]. CS-31b: `care_lock.locked` ⇒ nút "🔒 Tạo nhu cầu" xám, chạm ⇒ toast `care_lock.message` (theo bản vẽ — ngoại lệ "ẩn nút không dùng được", ghi vào quyết định). KH ngoài tập "đã từng đăng ký" (mở từ CS-32) ⇒ không khối tình trạng. CS-32: gõ chữ ⇒ `keyword`, toàn số ⇒ `tax_code`, debounce 300ms; dòng = icon tòa nhà/người + tên + chip loại + "MST … · Tỉnh" / "SĐT · Tỉnh" (null ⇒ "-"); câu chân "KH cá nhân của người khác chỉ hiện khi gõ đúng đủ SĐT." ; đáy "Tạo khách hàng mới" (chỉ khi có quyền Thêm KH) ⇒ CS-18 có sẵn.
- [ ] **Step 2–4:** FAIL → cài đặt → PASS + analyze.
- [ ] **Step 5: Simulator** 2 cổng + 2 tài khoản: KH tôi giữ / KD khác giữ (toast khoá) / KH ngoài tập; tìm tên, mã, SĐT, MST; KH cá nhân người khác chỉ ra khi gõ đủ số.
- [ ] **Step 6: Commit** `feat(cskh): chi tiết khách hàng + tìm khách hàng`.

### ~~Task 7: Menu trái theo bản vẽ~~ — BỎ (Q6 pa 1: giữ app, sửa Pen CS-00b cho khớp app)

<details><summary>bản cũ</summary>

### Task 7 (cũ)

**Files:** Modify `app/lib/custom_view/module_drawer.dart` (chỉ style CSKH trong `_DrawerHeadStyle`), có thể `app/lib/resource/styles/app_module.dart`; Test sửa `module_drawer` test nếu có.
- [ ] Ô Phân hệ CSKH: icon ✎ (edit-square) thay icon người–kính lúp; vân đầu drawer theo izsIc (vòng tròn mảnh + cung); phân hệ khác giữ nguyên (so ảnh trước/sau 1 phân hệ khác).
- [ ] Simulator 2 cổng so izsIc / p3FEx0. Commit `feat(cskh): đầu menu trái theo bản vẽ`.
</details>

### Task 8 (chỉ khi user cho Q1/Q2/Q3): hrm-api bổ sung trường
**Repo:** hrm-api worktree `wt-tao-nhu-cau-doc-lap/hrm-api`, nhánh `gop_db-tao-nhu-cau-doc-lap`. Không migration. Làm TRƯỚC Task 2/4/6.
- [ ] PHPUnit đỏ trước (`tests/Feature/CustomerCareApp/…`): my-todo item chăm sóc có `care_priority`; item thường không có; care-logs có `care_priority{…}` + `prev_priority`; chi tiết KH có `contacts[]` (SĐT che như web).
- [ ] Cài đặt (eager load, không N+1) → `tests/Feature/CustomerCareApp` + `tests/Feature/CustomerDemand` + test MyTodo xanh; cập nhật `../api-app-cskh/api.md`.
- [ ] Commit theo từng phần.

### Task 9: Rà toàn đợt + tài liệu
- [ ] `fvm flutter test test/ui/cskh test/ui/my_todo test/ui/user_role_menu` PASS; analyze cả `lib/` so mức chuẩn.
- [ ] Simulator luồng chính 2 cổng: Tổng quan → Hoàn thành chăm sóc; Việc của tôi → tick nhắc chăm sóc; Chi tiết nhu cầu → Ghi chăm sóc → Lịch sử; tab Khách hàng → lọc nhanh → chi tiết → Tạo nhu cầu; Tìm KH → tạo KH mới. Mọi `step.sh` sạch.
- [ ] Dọn `[TEST-4b]` trên `db_gop_6_11`.
- [ ] Rà tổng (fable) Final Review; sửa Critical/Important kèm test đỏ→xanh.
- [ ] Cập nhật `../app-cskh-truoc-ban/plan.md` (Đợt 4b), memory, `ledger-4b.md`, `HANDOFF-4b.md`.

Thứ tự chạy đề xuất: 8 → 1 → 2 → 3 → 4 → 5 → 6 → 9 (sheet dùng chung trước; lối vào từ màn trước sang màn sau do task sau nối — như R1 của 4a).

---

## Bổ sung 07/12 — Task 10 (hrm-api B1–B6) + Task 11 (app A1–A2)
User cho code (quyết định "Bổ sung 07/12" trong quyet-dinh-thiet-ke-4b.md). Không migration, chưa push.

### Task 10: hrm-api — trường còn thiếu so với Pen
- [ ] B1 `MyCareCustomerService` other_active trả `priority{id,name,color}` (bỏ điều kiện chỉ mine).
- [ ] B2 chi tiết KH: `contacts[].email`; `customer.contact` thêm `id`, `role`, `email`; `my_quotations[].type` + `type_text`; `my_quotation_count` = tổng thật (danh sách vẫn 20 dòng mới nhất).
- [ ] B3 danh sách KH `customers`: `contact{fullname, phone}` liên hệ chính (theo id nhỏ nhất, như chi tiết) cho KH tổ chức — 1 truy vấn gộp, che SĐT theo luật hiện có.
- [ ] B4 my-todo item chăm sóc: `care_contact_method` (int) + `care_contact_method_text`.
- [ ] B5 `PersonalContactService::todoItem`: `customer_demand_id`.
- [ ] B6 `care_status.is_due_soon` (mine_active/other_active) theo cấu hình "Cảnh báo trước khi đóng nhu cầu" của công ty (cùng nguồn cờ is_due_soon danh sách nhu cầu).
- [ ] PHPUnit tests/Feature/CustomerCareApp; cập nhật api-app-cskh/api.md.

### Task 11: TPE_APP — dùng trường mới + A1
- [ ] A1 `cskh_demand_detail_page.dart` `_logCare`: tải lại khi sheet trả false nhưng `cskhDemandChanged` đã đổi (hoặc lắng nghe `cskhDemandChanged`).
- [ ] Badge mức khối KD khác (đã vẽ sẵn khi có priority); "Còn N ngày" cam theo `is_due_soon`; nút ☎ thẻ KH tổ chức theo `contact.phone`; dòng liên hệ "SĐT · email"; dòng báo giá "{type_text} · dd/mm/yyyy"; số "BÁO GIÁ CỦA TÔI · N" theo tổng; nút tròn nhắc chăm sóc theo `care_contact_method` (giữ suy từ tiêu đề làm dự phòng); Danh bạ: nhắc có `customer_demand_id` ⇒ mở thẳng chi tiết nhu cầu.
- [ ] Test + simulator TPE, dữ liệu [TEST-4b] dọn sau.

### Checkpoint — 2026-12-07
Vừa hoàn thành: Task 1–6, 8, 9 (Task 7 bỏ theo Q6) + final review + lượt sửa cuối; bổ sung Task 10 (hrm-api B1–B6 a0ee918cd) + Task 11 (app A1–A2 tới 2974581f). Đã push cả 2 repo (chưa merge).
Đang làm dở: không.
Bước tiếp theo: kiểm cổng Toyota trên máy ảo (API :8091 CUSTOMER_DEMAND_FORM=toyota) hoặc viết plan 4c Báo giá nhanh (CS-20…28).
Blocked:
