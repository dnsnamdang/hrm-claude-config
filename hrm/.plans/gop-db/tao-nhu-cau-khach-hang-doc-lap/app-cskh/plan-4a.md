# App CSKH trước bán — Đợt 4a: khung phân hệ + Tổng quan + Nhu cầu KH — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Kinh doanh mở app, vào phân hệ "CSKH TRƯỚC BÁN", xem Tổng quan việc cần làm, xem / lọc / tạo / sửa / đóng nhu cầu KH (chọn KH có sẵn hoặc tạo nhanh) — cả cổng TPE và Toyota.

**Architecture:** Phân hệ mới `AppModule.cskh` trong TPE_APP (Flutter), màn kiểu B (StatefulWidget + `CskhApiService` `@LazySingleton`), gọi NGUYÊN API hrm-api Đợt 2–3a (không sửa BE). Cổng TPE / Toyota đọc `variant` từ `customer-demands/form-options` 1 lần khi vào phân hệ (`CskhPortal`), mọi màn rẽ nhánh theo đó.

**Tech Stack:** Flutter 3.41.7 (fvm), auto_route 11, injectable/getIt, Dio `authAppServerClient`, widget test `flutter_test`, kiểm trên iOS simulator bằng mobile-mcp (`app-simulator-test`).

**Spec:** `../app-cskh-truoc-ban/design.md` (A1–A24) + Pen `~/Documents/demo giao dien/pencil_design/meeting-mobile.pen` khu x 35540+ (user DUYỆT 05/12, sửa 06/12) + `../api-app-cskh/api.md` (hợp đồng API) + lộ trình `../app-cskh-truoc-ban/plan.md` (T13–T17).

**Đọc trước khi code (bắt buộc):** skill `app-ui-convention` → `app-components` → `app-module-shell`, `app-list-page`, `app-form`, `app-detail-page`, `app-hrm-api`, `app-new-screen`, `app-simulator-test`.

## Global Constraints

- Repo `TPE_APP`, nhánh `feature/cskh-truoc-ban` tách từ `origin/develop` (T16); KHÔNG push / merge khi user chưa cho.
- **Duyệt plan ≠ cho code** — hỏi riêng: repo · nhánh · file. Đợt này KHÔNG sửa hrm-api, KHÔNG migration.
- Cổng theo máy chủ `variant` (`tpe` | `toyota`), KHÔNG theo flavor (T14). Toyota KHÔNG có trạng thái "Đã lập dự án TKT", không khối Dự án TKT, không câu nhắc TKT khi Đóng (A17).
- Thẻ phân hệ hiện với mọi người (T15), chèn ngay dưới "Công việc" trong `moduleOptions()`; tên "CSKH TRƯỚC BÁN". Không bật Chat cho Toyota (T17).
- Màu = màu Chấm công: `color #2E71C3`, `color2 #4C90D9`, hero `#2763B5 → #17457F → #0B254F` (A5) — khai trong `AppModule`, không viết mã màu trong màn.
- Nhu cầu không có Xóa, chỉ Đóng (ghi chú bắt buộc) (A4). Form app KHÔNG có ô Kinh doanh chủ trì — tạo = người tạo (A13). Toyota: Loại xe ngay sau Địa chỉ (A13); Màu xe chọn nhiều, danh sách màu lấy `form-options.vehicle_colors` (A23).
- Ràng buộc đăng ký chăm sóc: chọn KH ⇒ gọi `care-lock`; `locked` ⇒ hiện câu `message` dưới ô KH, nút Lưu vẫn bấm được (BE 422 là chốt chặn).
- Nhãn chuẩn (A23): "Kinh doanh" (không "Chủ trì"), "Phương thức liên hệ với KH", "Thời gian đăng ký chăm sóc" (dòng chi tiết rút "Đăng ký chăm sóc").
- Chữ nút / hộp thoại / toast theo `app-ui-convention` 1b, 2, 6a; số `NumberFormat('#,##0','en_US')`; trạng thái chữ + màu do BE trả.
- Cờ quyền fail-closed: "Tạo nhanh khách hàng" chỉ hiện khi `v1/assign/customers/my-permissions` trả `create` (T15).
- KHÔNG `dart format` file đang có; chỉ format file mới. `fvm dart analyze` không thêm lỗi / cảnh báo so với mức chuẩn.
- Agent chạy nền không `make gen` / build / simulator — phiên chính làm.
- Kiểm: tài khoản namdangit@gmail.com; app `tpeLocal` + `--dart-define=APP_API_BASE_URL=http://127.0.0.1:8091/api/` trỏ API worktree `wt-tao-nhu-cau-doc-lap/hrm-api` (DB `db_gop_6_11`). Đổi cổng = khởi động lại CÙNG cổng 8091 với `CUSTOMER_DEMAND_FORM=toyota|tpe`, `PHP_CLI_SERVER_WORKERS=4` (không mở cổng thứ 2). Dữ liệu thử đặt tiền tố `[TEST-4a]`, dọn sau khi kiểm.
- Không đổi luồng Việc của tôi / nhắc việc thường (đợt này không đụng `ui/my_todo/`).

## Phạm vi màn (Pen, mỗi màn 2 hàng TPE / Toyota)

| Nhóm | Màn trong 4a | Ngoài 4a |
|---|---|---|
| ① Vào phân hệ | CS-00a thẻ phân hệ · CS-00b menu trái · CS-00c sheet Tạo mới · CS-01 Tổng quan · CS-01b Tổng quan rỗng | — |
| ② Nhu cầu | CS-10 / 10b / 10c / 10d danh sách 3 chế độ + lọc nhanh · CS-11 bảng lọc · CS-12 chi tiết · CS-12b menu ⋮ · CS-13 / 13c / 14 tạo-sửa + ràng buộc + lỗi · CS-15 Đóng · CS-16 lịch sử · CS-17 chọn KH · CS-18 / 18b tạo nhanh KH | Lịch sử chăm sóc / Ghi chăm sóc (CS-42/43 → 4b) |
| Khác | — | Khách hàng CS-30…32, Hoàn thành chăm sóc CS-40/41 (4b) · Báo giá CS-20…28 (4c) |

**Ruling khi màn trỏ sang phần chưa làm** (chép ra ledger): tab đáy / dòng Tạo mới / mục drawer của phần chưa có màn → KHÔNG hiện (quy tắc `app-module-shell` §2 "chỉ đưa loại app đã có màn"); ô Tổng quan "Báo giá đang tạo / chờ duyệt / Đã chốt hợp đồng" hiện số nhưng không chạm được tới 4c; khối "Chăm sóc hôm nay" chạm dòng ⇒ mở chi tiết nhu cầu, nút "Hoàn thành chăm sóc" thêm ở 4b.

## Review Focus

1. **Đổi cổng giữa phiên / `form-options` lỗi** — `CskhPortal` chưa có `variant` thì màn chờ (skeleton), lỗi thì hiện lỗi + Thử lại; KHÔNG ngầm coi là TPE (lộ ô sai cổng). Test: `cskh_portal_test.dart`.
2. **Danh sách nhóm (Kinh doanh / Thị trường) tải nhiều trang** — đầu nhóm lấy từ API `groups`, dòng lấy theo trang `group_by`; nhóm vắt qua 2 trang không được tách đôi / lặp đầu nhóm; nhóm `key=null` ("Chưa có phường/xã") cuối. Test: `cskh_demand_grouping_test.dart`.
3. **Lọc ra 0 dòng / lọc nhanh "Nhu cầu tôi theo dõi" ra 0** — vẫn còn dòng Tổng + nút bỏ lọc (bài học 31/10). Test widget + simulator.
4. **Lỗi 422 lồng (`contact.phone`, `products.0.quantity`, `vehicle_colors.1`) và 423 / 403** — tô đúng ô, ô không có trên màn ⇒ toast "<Tên trường>: <câu>"; tạo nhanh KH trùng SĐT ⇒ lỗi dưới ô + "Chọn KH này" mở đúng KH `duplicate_customer`. Test: `cskh_save_error_test.dart`.
5. **KH đang bị KD khác giữ** (`care-lock.locked`) — câu báo dưới ô KH, đổi KH khác thì câu mất; Lưu vẫn gửi, 422 của BE tô vào ô KH. Simulator với 2 tài khoản.

---

### Task 1: Khung phân hệ + cổng + API service

**Files:**
- Modify: `app/lib/resource/styles/app_module.dart` (thêm `cskh` + 3 switch `heroColors` / `heroGlow` / `watermark`)
- Modify: `app/lib/custom_view/module_switcher.dart` (`moduleOptions()` chèn sau Công việc; icon `Icons.support_agent_rounded`)
- Modify: `app/lib/ui/module_shell/module_shell_pages.dart` (+ `CskhShellPage`), `app/lib/ui/module_shell/module_menus.dart` (+ `ModuleMenus.cskh`), `app/lib/navigation/routes/app_router.dart`
- Create: `app/lib/data/lib/src/repository/source/remote/api/api_services/app_server/cskh_api_service.dart`
- Create: `app/lib/ui/cskh/cskh_portal.dart`, `app/lib/ui/cskh/cskh_models.dart`
- Create: `app/lib/ui/cskh/create_menu_sheet.dart` (khuôn `showCongViecCreateMenu`; 4a chỉ 1 dòng "Nhu cầu khách hàng")
- Test: `app/test/ui/cskh/cskh_portal_test.dart`, `app/test/ui/cskh/cskh_models_test.dart`, sửa `app/test/ui/user_role_menu/user_role_module_card_test.dart`

**Interfaces:**
- Produces:
  - `class CskhApiService` (`@LazySingleton`, khuôn `WorkApiService`): `Future<Map<String,dynamic>> formOptions()`, `Future<CskhPage<CskhDemand>> demands(Map<String,dynamic> q)`, `Future<List<CskhDemandGroup>> demandGroups(String groupBy, Map<String,dynamic> q)`, `Future<CskhDemandDetail> demand(int id)`, `Future<int> createDemand(Map body)`, `Future<void> updateDemand(int id, Map body)`, `Future<void> closeDemand(int id, String note)`, `Future<List<CskhDemandHistory>> demandHistories(int id)`, `Future<CskhCareLock> careLock(int customerId)`, `Future<CskhOverview> overview()`, `Future<List<CskhCareTodayItem>> careToday()`, `Future<CskhPage<CskhCustomerPick>> searchCustomers(String text, int page)`, `Future<Map<String,dynamic>> quickCreateCustomer(Map body)`, `Future<bool> canCreateCustomer()`, danh mục: `provinces()`, `wards(int provinceId)`, `vehicleBrands()`, `scopes()` (Lĩnh vực › Nhóm ngành, cùng API form web).
  - `class CskhPortal { static Future<void> ensure({bool refresh}); static bool get isToyota; static Map<String,dynamic> get options; }` — gọi `formOptions()` 1 lần / lần vào phân hệ, giữ `options` (nguồn KH, mức ưu tiên, phương thức, màu xe, N theo lĩnh vực / Toyota).
  - Model đọc JSON an toàn (khuôn `WorkTask.fromJson`): `CskhDemand`, `CskhDemandGroup{key,name,subName,count,nearestDeadline,isMe}`, `CskhDemandDetail`, `CskhDemandHistory`, `CskhCareLock{locked,message}`, `CskhOverview{held, tiles}`, `CskhCareTodayItem`, `CskhCustomerPick`, `CskhPage<T>{items,total,hasMore}`.
  - `CskhShellPage` (`@RoutePage`): `ModuleShell(module: AppModule.cskh, tabs: [Tổng quan, Nhu cầu], fab: ModuleFab → showCskhCreateMenu)`; `initState` gọi `CskhPortal.ensure(refresh: true)`.

- [ ] **Step 1: Viết test đỏ** — `cskh_portal_test.dart`: `ensure()` với fake service trả `{variant:'toyota'}` ⇒ `isToyota == true`; trả `tpe` ⇒ false; service ném lỗi ⇒ `ensure` ném lại và `isToyota` KHÔNG mặc định false-im-lặng (đọc trước khi `ensure` xong ⇒ `StateError`). `cskh_models_test.dart`: `CskhDemand.fromJson` với JSON mẫu lấy từ API thật (lưu `test/ui/cskh/fixtures/demand_row.json` — chụp bằng curl `GET v1/assign/customer-demands?per_page=1` trên :8091) đọc đúng `next_care_date`, `care_priority{name,color}`, `host_name`, `due_days_left`, `ward_name`, `province_name`, `status_text/status_color`; `CskhPage` đọc `meta.total` / `meta.last_page`. `user_role_module_card_test.dart`: thẻ "CSKH TRƯỚC BÁN" đứng ngay sau "Công việc".
- [ ] **Step 2: Chạy** `cd app && fvm flutter test test/ui/cskh test/ui/user_role_menu` — Expected: FAIL (chưa có lớp).
- [ ] **Step 3: Cài đặt** các file trên; `make gen` (phiên chính); drawer 4a: Tổng quan · Nhu cầu khách hàng · Chuyển phân hệ.
- [ ] **Step 4: Chạy lại test** — Expected: PASS. `fvm dart analyze lib/ui/cskh lib/custom_view/module_switcher.dart lib/resource/styles/app_module.dart` — Expected: không lỗi / cảnh báo mới.
- [ ] **Step 5: Simulator** (cổng TPE rồi Toyota): thẻ đúng vị trí + màu; vào phân hệ ⇒ header gradient + vân Chấm công, chuông; drawer; nút giữa mở sheet 1 dòng; `form-options` chặn (tắt API) ⇒ lỗi + Thử lại.
- [ ] **Step 6: Commit** `feat(cskh): khung phân hệ CSKH trước bán + cổng theo máy chủ`.

### Task 2: Tổng quan (CS-01 / 01b)

**Files:** Create `app/lib/ui/cskh/overview/cskh_overview_page.dart`, `.../overview/cskh_overview_widgets.dart`; Test `app/test/ui/cskh/cskh_overview_test.dart`

**Interfaces:**
- Consumes: `CskhApiService.overview()`, `careToday()`; `CskhDemandListPage.open(context, filter: Map)` (Task 3 — nhận `tiles.*.filter` nguyên văn).
- Produces: tab 1 của `CskhShellPage`.

- [ ] **Step 1: Test đỏ** — widget test với fake service: khối "KH tôi đang đăng ký chăm sóc" hiện `held.customers` + chip theo `by_priority` (chip `id:null` = "Chưa đặt" đứng cuối); 8 ô đúng nhãn A22 + số; ô `care_today` ghi "· N trễ hẹn" khi `overdue>0`; chạm ô có `filter` ⇒ gọi `open` với đúng map `filter`; ô báo giá + hợp đồng không có `onTap` (ruling 4a); `careToday` rỗng + mọi số 0 ⇒ trạng thái rỗng CS-01b.
- [ ] **Step 2: Chạy** `fvm flutter test test/ui/cskh/cskh_overview_test.dart` — Expected: FAIL.
- [ ] **Step 3: Cài đặt** theo Pen CS-01 (bố cục, thứ tự); danh sách "CHĂM SÓC HÔM NAY" (trễ hẹn trước, đã xếp từ BE), nút theo `contact_method` (gọi `tel:` khi có `contact_phone`), chạm dòng ⇒ chi tiết nhu cầu; kéo tải lại.
- [ ] **Step 4: Test PASS + analyze sạch.**
- [ ] **Step 5: Simulator** 2 cổng: số trên ô = số dòng khi chạm mở danh sách (đối chiếu `meta.total`); rỗng; API lỗi ⇒ `AppErrorWidget` + kéo tải lại.
- [ ] **Step 6: Commit** `feat(cskh): Tổng quan việc cần làm`.

### Task 3: Danh sách nhu cầu 3 chế độ + bảng lọc (CS-10 / 10b / 10c / 10d / 11)

**Files:** Create `app/lib/ui/cskh/demand/cskh_demand_list_page.dart`, `.../demand/cskh_demand_card.dart`, `.../demand/cskh_demand_filter.dart`, `.../demand/cskh_demand_grouping.dart`; Test `app/test/ui/cskh/cskh_demand_grouping_test.dart`, `app/test/ui/cskh/cskh_demand_filter_test.dart`, `app/test/ui/cskh/cskh_demand_list_test.dart`

**Interfaces:**
- Consumes: `CskhApiService.demands/demandGroups`, `CskhPortal`, `FilterLayoutStore` (khoá `assign_customer_demands`, A11), `showFilterSheet`, `ListFilterBar`, `WorkTotalLine`-khuôn, `MeetingSegmented`, `WorkTaskGroupSection`.
- Produces: `CskhDemandListPage` (tab 2) + `static Future<void> open(BuildContext, {Map<String,dynamic>? filter})`; `Map<String,dynamic> cskhDemandQuery(CskhDemandFilter f, CskhViewMode m)`; `List<CskhDemandSection> mergeGroups(List<CskhDemandGroup> heads, List<CskhDemand> rows)`; `ValueNotifier<int> cskhDemandChanged`.

- [ ] **Step 1: Test đỏ**
  - `cskhDemandQuery`: chế độ Lịch chăm sóc ⇒ `sort=care_schedule`; Kinh doanh ⇒ `group_by=owner`; Thị trường ⇒ `group_by=ward`; mặc định `status=1` (Đang theo dõi); lọc nhanh ⇒ `only_mine=1`; Toyota thêm `vehicle_brand_ids`, `vehicle_colors`; TPE gửi Lĩnh vực / Nhóm ngành; `expired_recent=1` thì KHÔNG gửi `status`; filter từ Tổng quan ghép nguyên văn.
  - `mergeGroups`: 2 trang dòng của cùng 1 nhóm ⇒ 1 đầu nhóm; nhóm `key:null` cuối; `is_me` ⇒ "· Bạn"; nhóm có đầu mà trang hiện tại chưa có dòng thì chưa hiện.
  - Widget: lọc ra 0 dòng vẫn còn dòng Tổng + nút lọc nhanh bỏ được; Toyota không có lựa chọn trạng thái "Đã lập dự án TKT".
- [ ] **Step 2: Chạy** — Expected: FAIL.
- [ ] **Step 3: Cài đặt** theo Pen + A10/A11/A17/A20/A23: thanh chế độ [Lịch chăm sóc | Kinh doanh | Thị trường] (nhớ lựa chọn bằng `SharedPreferences`), ô tìm (debounce 300ms, `keyword`), thẻ v4 (A17; màu xe A23; tên KD dài cắt "…"), đầu nhóm thu / mở mặc định mở, tải thêm trong 120px cuối (khuôn `work_task_list_page.dart`), bảng lọc đủ trường A11/A17/A23 + "Hạn đăng ký chăm sóc" (Sắp hết hạn · Hết hạn 7 ngày qua), ⚙ cấu hình dùng chung web.
- [ ] **Step 4: Test PASS + analyze sạch.**
- [ ] **Step 5: Simulator** đủ ma trận `app-simulator-test` §4: 3 chế độ × lọc nhanh bật/tắt; tải nhiều trang ở chế độ nhóm (đặt `per_page` nhỏ khi kiểm nếu thiếu dữ liệu); lọc ra 0; đổi tab rồi quay lại giữ chế độ + vị trí; kéo tải lại; so tổng với web `/assign/customer-demands` cùng bộ lọc.
- [ ] **Step 6: Commit** `feat(cskh): danh sách nhu cầu 3 chế độ xem + bảng lọc`.

### Task 4: Chi tiết nhu cầu + Đóng + Lịch sử (CS-12 / 12b / 15 / 16)

**Files:** Create `app/lib/ui/cskh/demand/cskh_demand_detail_page.dart`, `.../demand/cskh_demand_close_sheet.dart`, `.../demand/cskh_demand_history_page.dart`; Test `app/test/ui/cskh/cskh_demand_detail_test.dart`

**Interfaces:**
- Consumes: `demand(id)`, `closeDemand`, `demandHistories`; cờ từ chi tiết (`can_edit`, `can_close` hoặc tên cờ BE thật — đọc `CustomerDemandDetailResource` khi code, ghi ruling nếu khác).
- Produces: `CskhDemandDetailPage(id)` route; bắn `cskhDemandChanged` sau Đóng / Sửa.

- [ ] **Step 1: Test đỏ** — cổng Toyota: có dòng Loại xe, Màu xe (đủ tên), khối Hàng hoá quan tâm, KHÔNG khối Dự án TKT; TPE: Lĩnh vực › Nhóm ngành; menu ⋮ chỉ có mục khi cờ BE cho (Sửa, Đóng nhu cầu); cờ false ⇒ không có ⋮; Đóng với ghi chú trống ⇒ không gọi API, lỗi dưới ô.
- [ ] **Step 2: Chạy** — Expected: FAIL.
- [ ] **Step 3: Cài đặt** theo Pen CS-12 / `app-detail-page`; Đóng = sheet ghi chú bắt buộc + `showAppConfirm` (mã + tên KH + hệ quả); TPE kèm câu nhắc TKT, Toyota không; Lịch sử CS-16 (Bàn giao · Đóng) từ `histories`.
- [ ] **Step 4: Test PASS + analyze sạch.**
- [ ] **Step 5: Simulator** 2 cổng: nhu cầu của tôi (đủ nút) · của KD khác trong phạm vi (không nút) · đã đóng (dải trạng thái, không nút); Đóng thật ⇒ toast "Cập nhật thành công", danh sách tự tải lại; kiểm DB trạng thái + `customer_demand_histories`.
- [ ] **Step 6: Commit** `feat(cskh): chi tiết nhu cầu, đóng nhu cầu, lịch sử`.

### Task 5: Chọn KH + tạo nhanh KH (CS-17 / 18 / 18b)

**Files:** Create `app/lib/ui/cskh/customer/cskh_customer_picker_page.dart`, `.../customer/cskh_quick_customer_page.dart`; Test `app/test/ui/cskh/cskh_save_error_test.dart`, `app/test/ui/cskh/cskh_quick_customer_test.dart`

**Interfaces:**
- Consumes: `searchCustomers` (`GET v1/assign/customers`; chữ ⇒ `keyword`, toàn số ⇒ `tax_code` — api.md §7), `quickCreateCustomer` (§8), `canCreateCustomer`, `provinces/wards`; dùng lại `CustomerPickerPage` / `MeetingSearchList` nếu khớp (đọc `meeting_customer_picker_page.dart` trước — tạo màn riêng chỉ khi không dùng lại được, ghi ruling).
- Produces: `Future<CskhCustomerPick?> pickCskhCustomer(BuildContext)` (trả `{id, code, fullname, customer_type, contact}`).

- [ ] **Step 1: Test đỏ** — `MeetingSaveError.from` với 422 `{errors:{'contact.phone':[...],'ward_id':[...]}, duplicate_customer:{id,fullname}}` ⇒ ô `contact.phone`, `ward_id` đỏ đúng câu; có `duplicate_customer` ⇒ hiện "Chọn KH này" và chạm trả về đúng id; KH Cá nhân ẩn khối Người liên hệ, hiện SĐT *; Tổ chức hiện MST * + Loại hình *; chưa chọn Tỉnh/TP ⇒ ô Phường/Xã khoá; không có quyền tạo ⇒ không có nút "Tạo khách hàng mới".
- [ ] **Step 2: Chạy** — Expected: FAIL.
- [ ] **Step 3: Cài đặt** theo Pen CS-17 / 18 / 18b + A18; tên KH hiển thị như BE trả (VIẾT HOA); SĐT KH cá nhân của người khác BE trả `null` ⇒ hiện "-".
- [ ] **Step 4: Test PASS + analyze sạch.**
- [ ] **Step 5: Simulator**: tìm theo tên / mã / SĐT / MST; tạo nhanh Cá nhân + Tổ chức thật (tiền tố `[TEST-4a]`); trùng SĐT ⇒ lỗi + Chọn KH này; bàn phím ảo không che nút Lưu; kiểm DB `customers` + `customer_contacts`.
- [ ] **Step 6: Commit** `feat(cskh): chọn khách hàng + tạo nhanh khách hàng`.

### Task 6: Form tạo / sửa nhu cầu (CS-13 / 13c / 14)

**Files:** Create `app/lib/ui/cskh/demand/cskh_demand_form_page.dart`, `.../demand/cskh_demand_form_fields.dart`, `.../demand/cskh_vehicle_color_sheet.dart`, `.../demand/cskh_product_sheet.dart`; Test `app/test/ui/cskh/cskh_demand_form_test.dart`

**Interfaces:**
- Consumes: `CskhPortal.options`, `careLock`, `createDemand/updateDemand`, `pickCskhCustomer` (Task 5), `vehicleBrands`, `scopes`; tìm hàng cho khối Hàng hoá quan tâm (Toyota) = `GET v1/master-data/products/product-picker/search` chỉ `keyword` + phân trang (bộ lọc cấu hình được là việc 4c — ruling).
- Produces: `CskhDemandFormPage({int? id, CskhCustomerPick? customer})`; mở từ sheet Tạo mới, menu ⋮ Sửa; bắn `cskhDemandChanged`.

- [ ] **Step 1: Test đỏ** — body gửi đi theo cổng: TPE có `scope_id`, không `vehicle_brand_id`; Toyota có `vehicle_brand_id`, `vehicle_colors[]`, `customer_contact_phone`, `customer_address`, `products[{product_id, unit_id, quantity}]`, không `scope_id`; KHÔNG bao giờ gửi `host_employee_id` (A13); số ngày hiển thị: TPE = `scope_due_days[scope_id]`, Toyota = `vehicle_due_days`; `care-lock.locked` ⇒ câu `message` dưới ô KH, đổi KH ⇒ mất; 422 tô đúng ô (gồm `products.0.quantity`, `vehicle_colors`), ô không có trên form ⇒ toast "<Tên trường>: <câu>"; sửa xong bấm ‹ ⇒ hỏi chưa lưu.
- [ ] **Step 2: Chạy** — Expected: FAIL.
- [ ] **Step 3: Cài đặt** theo Pen CS-13 (thứ tự ô 2 cổng, Nguồn KH * trước số ngày A15, Mức ưu tiên + Phương thức liên hệ với KH A16), CS-13c (ràng buộc), CS-14 (lỗi đồng thời mọi ô); `app-form` (Enter sang ô sau, bàn phím, `showUnsavedChangesDialog`); danh mục đã khoá đang dùng vẫn hiện đúng tên.
- [ ] **Step 4: Test PASS + analyze sạch.**
- [ ] **Step 5: Simulator** 2 cổng, bàn phím ảo BẬT: tạo đủ trường → mở lại chi tiết đủ giá trị; sửa; để trống bắt buộc ⇒ mọi ô đỏ cùng lúc; KH bị KD khác giữ (tài khoản thứ 2 tạo nhu cầu trước) ⇒ câu ràng buộc + 422; người có hàng quá hạn không áp (nhu cầu không qua dueConfig — xác nhận khi kiểm); kiểm DB `meeting_investment_demands`, `customer_demand_vehicle_colors`, `customer_demand_products`.
- [ ] **Step 6: Commit** `feat(cskh): form tạo / sửa nhu cầu 2 cổng`.

### Task 7: Rà toàn đợt + tài liệu

- [ ] `fvm flutter test test/ui/cskh test/ui/user_role_menu` toàn bộ PASS; `fvm dart analyze` cả `lib/` so mức chuẩn (ghi số).
- [ ] Simulator chạy lại luồng chính cả 2 cổng từ màn chọn phân hệ: Tổng quan → chạm ô → danh sách → chi tiết → Sửa → Đóng; Tạo mới → chọn KH → tạo nhanh KH → Lưu. Mọi `step.sh` sạch lỗi.
- [ ] Dọn dữ liệu `[TEST-4a]` (nhu cầu, KH, liên hệ, lịch sử) trên `db_gop_6_11`.
- [ ] Rà tổng (fable) theo `superpowers:executing-plans` Final Review; sửa Critical/Important kèm test đỏ→xanh.
- [ ] Cập nhật `../app-cskh-truoc-ban/plan.md` (Đợt 4a CODE XONG + commit), memory, ledger → `app-cskh/ledger-4a.md`; skill `app-components` thêm widget chung mới (nếu có).

---

## Lượt 2 — LÀM ĐÚNG BẢN VẼ (thêm 06/12/2026 sau khi user phát hiện các màn lệch Pen)

> User 06/12: "Tuân thủ 100% theo thiết kế, nếu có xung đột với skill hay rule thì hỏi lại tôi." Quyết định: `quyet-dinh-thiet-ke-4a.md`.
> Ảnh chuẩn từng màn: workspace `.superpowers/sdd/plan-4a/pen/` (INDEX.md); bảng so: `design-gap.md`.
> **Điều kiện xong mỗi task:** controller chụp simulator đặt cạnh ảnh Pen (cả TPE + Toyota) — khớp từng khối; lệch = chưa xong.

### Task 8: hrm-api — bổ sung trường danh sách nhu cầu (B1–B4)
**Repo:** hrm-api worktree `wt-tao-nhu-cau-doc-lap/hrm-api`, nhánh `gop_db-tao-nhu-cau-doc-lap`. Không migration.
- [ ] Test PHPUnit đỏ trước (`tests/Feature/CustomerCareApp/DemandListAppTest.php`): dòng danh sách có `customer_type`, `customer_contact_name`, `customer_contact_phone`, `tracking_start_date` (Y-m-d), `quotation_count`; `keyword` = mã KH tìm ra nhu cầu.
- [ ] Sửa `CustomerDemandListResource` + select/withCount ở `CustomerDemandService` (không N+1); `keyword` thêm `customers.code`.
- [ ] Chạy `tests/Feature/CustomerCareApp` + `tests/Feature/CustomerDemand` xanh; cập nhật `api-app-cskh/api.md` §1.
- [ ] Commit `feat(customer-demand): danh sách nhu cầu trả thêm liên hệ, loại KH, ngày bắt đầu, số báo giá; tìm theo mã KH`.

### Task 9: Khung phân hệ theo bản vẽ (CS-00a/00b/00c) — ảnh dmWaK/ZPI49, izsIc/p3FEx0, bu37a/k7qdj
### Task 10: Tổng quan theo bản vẽ (CS-01/01b) — ảnh AteNV/M5kggI, iVd88/rH8Rr
### Task 11: Danh sách + lọc nhanh + 2 chế độ nhóm + bảng lọc theo bản vẽ (CS-10/10b/10c/10d/11) — ảnh vXwFA/fQp3i, dCgMy/qhoCZ, ZYTo5/SCW8f, jiUTp/raizG, xPIyy/JHzyg (cần Task 8)
### Task 12: Chi tiết + menu ⋮ + Đóng + Lịch sử theo bản vẽ (CS-12/12b/15/16) — ảnh v5rxD/JvwBP, bAFsT/JgBnE, bQeOy/I90pi, g2Lc6h/LTQgO
### Task 13: Form + ràng buộc + lỗi theo bản vẽ (CS-13/13c/14) — ảnh di9bP/Ko6P6, bTjjB/TfE2D, ZAf2X/a1dpz
### Task 14: Chọn KH + tạo nhanh KH theo bản vẽ (CS-17/18/18b) — ảnh hxpre/Luwqw, kpKBC/ZRBiT, Iv6c4/Mbdu4
Mỗi task 9–14: brief = ảnh Pen + mục tương ứng trong design-gap.md + quyet-dinh-thiet-ke-4a.md; giữ nguyên logic/API đã review ở Task 1–6; test widget cập nhật theo bố cục mới; controller so ảnh simulator ↔ Pen.

### Checkpoint — 06/12/2026 (lượt 2 theo bản vẽ + rà tổng)
Vừa hoàn thành: Task 1–6 (lượt 1) + Task 8–14 (lượt 2 làm đúng bản vẽ, mỗi màn so ảnh simulator ↔ Pen) + rà tổng (fable) + 1 đợt sửa (C1 nhu cầu meeting, I1 tải theo nhóm, I3, I4, I5, T10…).
Commit (CHƯA PUSH):
- TPE_APP `feature/cskh-truoc-ban` (worktree wt-tao-nhu-cau-doc-lap/tpe-app, từ origin/develop f4ec2922): ~40 commit tới 8a2ab81e; test test/ui/cskh 229 pass.
- hrm-api `gop_db-tao-nhu-cau-doc-lap`: 20f89a0fd, 82e6f0b8d (trường thẻ), 947ba8046 (chi tiết nhu cầu meeting chỉ xem), d3a28f846 (lọc ward_id), 559958e06 (quyền nhóm CSKH + không quyền thấy mình tạo/phụ trách + remind_days/sort_order), + Câu 14/R11 đang làm. catalog-sync đã chạy DB local.
Quyết định: app-cskh/quyet-dinh-thiet-ke-4a.md (Câu 1–14). Ledger: app-cskh/ledger-4a.md.
Bước tiếp theo: dọn dữ liệu thử [TEST-4a]; hỏi push (TPE_APP nhánh mới + hrm-api); sau đó viết plan 4b.
Ngoài luồng: make gen hỏng sẵn trên develop (chat_room_page) — app_router.gr.dart chèn tay khối CskhShellRoute; màn chọn phân hệ xô lệch khi dòng TPE SMART AGENT hiện trễ; filter_sheet chung tràn 0.72px khi vuốt đóng; tên phường " Kênh Dương" có dấu cách đầu (DB).
