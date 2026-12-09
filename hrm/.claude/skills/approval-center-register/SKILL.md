---
name: approval-center-register
description: BẮT BUỘC khi làm tính năng MỚI, port màn từ ERP, HOẶC SỬA luồng đã có mà liên quan tới bước Duyệt / Không duyệt / Từ chối / Xác nhận / Tiếp nhận do người KHÁC người lập bấm — phải đăng ký loại phiếu đó vào Trung tâm phê duyệt (/approval-center/inbox). Đọc cả khi thêm cấp duyệt mới cho phiếu đã có, đổi quyền / điều kiện duyệt của màn gốc, đổi route màn duyệt, hoặc khi phiếu "không hiện / hiện sai người / bấm vào mở nhầm màn" ở hộp chờ duyệt.
---

# Đăng ký luồng duyệt mới vào Trung tâm phê duyệt

## 00. Quy tắc cứng: đụng luồng duyệt là PHẢI rà lại màn Trung tâm phê duyệt

Làm luồng duyệt MỚI **hoặc SỬA luồng duyệt đã có** (trạng thái, cấp duyệt, quyền, điều kiện, route, cột dữ liệu, thông báo) thì trước khi báo xong **phải rà lại màn `/approval-center/inbox` và Tổng quan**, xem có cần sửa gì không, và **sửa cho đúng cùng đợt** — không để "màn gốc đúng, hộp chờ duyệt lệch". Ghi vào plan.md: loại phiếu `doc_type` đã rà + kết quả `approval-inbox:verify`.

Bảng "sửa gì ở màn gốc → rà gì ở Trung tâm phê duyệt":

| Sửa ở màn gốc | Phải rà / sửa ở `Modules/ApprovalCenter` |
|---|---|
| Thêm/bớt/đổi tên **trạng thái**, đổi màu | `pendingQuery`, `describe` (step, status_text/color), `outcome`; tăng `version()` |
| Thêm/bớt **cấp duyệt** | `describe` (step), `approvers` từng cấp, `QuickApproveRegistry` (bước mới có duyệt nhanh được không) |
| Đổi **quyền / điều kiện** người duyệt (mã quyền, quản lý phòng, người đích danh, công ty) | `approvers`, `truth()`, `permissionCodes`, `watchedTables`; chạy `approval-inbox:verify` |
| **Thêm / BỚT / đổi middleware `checkPermission`** của endpoint duyệt, hoặc **sửa / đổi tên hàm gate** (`canApprove`, `createGate`, `assert*`…) — kể cả endpoint "lập chứng từ tiếp theo" mà Definition coi là bước duyệt (Lập PXK từ ĐNXK, Lập phiếu chi từ ĐNTT…) | `approvers`, `truth()`, `permissionCodes`, docblock + `gate_note`; chạy test `tests/Feature/ApprovalCenter/**/<Tên>DefinitionTest.php` + `approval-inbox:verify`. **Cách dò Definition bị ảnh hưởng**: `grep -rn "<TênController>\|<mã quyền>\|<tên hàm gate>" Modules/ApprovalCenter/Definitions` — có kết quả là PHẢI sửa cùng commit |
| Đổi **route / tab / popup** màn duyệt | `handler_path` (+ tham số mở sẵn) ; tăng `version()` để dòng cũ cập nhật |
| Đổi **hạn duyệt**, điều kiện hết khả năng duyệt | `approvable_until`, `describe.approvable` |
| Đổi **tên màn / menu** | `label()`, `Config/menu_map.php` (sinh lại bằng generator) |
| Đổi chỗ **ghi trạng thái** (thêm `->update()` / `DB::table()` / job) | gọi `ApprovalInboxService::scheduleSync()` tường minh |
| Màn Duyệt **thêm ô bắt buộc** (lý do, ngày…) | `QuickApproveRegistry`: bỏ duyệt nhanh của loại đó |
| **Bỏ / gộp** màn duyệt | gỡ Definition hoặc đổi `docType` có kế hoạch (docType bất biến, đã lên prod thì hỏi) |

## 0. Khi nào PHẢI làm

Làm màn có nút **Duyệt / Không duyệt / Từ chối / Xác nhận / Tiếp nhận** mà người bấm ≠ người lập (kể cả luồng "nửa chừng" chỉ có nút Không duyệt) → phải có 1 `*Definition`. Thiếu thì **không có lỗi nào báo ra** — phiếu chỉ âm thầm vắng mặt ở hộp chờ duyệt, người duyệt không biết có việc.

Không cần: bước ERP ghi thẳng DB (chỉ tính code chạy trên HRM); loại không biểu diễn được "ai duyệt được" bằng logic đáng tin → báo lại, **không đăng ký xấp xỉ**.

Cũng phải **sửa Definition** khi: thêm/bớt cấp duyệt, đổi quyền hay điều kiện người duyệt, đổi route màn duyệt, đổi trạng thái (tên/màu) của phiếu. Sửa xong **tăng `version()`** để các dòng cũ tự đồng bộ lại.

## 1. Đọc trước (đủ 3 chỗ, đừng đoán)

1. `Modules/ApprovalCenter/Definitions/ApprovalDefinition.php` — hợp đồng (các hàm abstract).
2. Bản mẫu đã kiểm chứng: `Definitions/Timesheet/AttendanceDefinition.php`; loại một cấp đơn giản: `Definitions/Transport/DeliveryContractDefinition.php`; nhiều cấp + che giá: `Definitions/Assign/ContractDefinition.php`.
3. Brief chi tiết: `.plans/phieu-cho-duyet-tap-trung-erp-hrm/BRIEF-dinh-nghia-loai-phieu.md` (+ `BRIEF-bo-sung-phu-het-man-duyet.md`).

## 2. Năm bước

1. **Đọc code màn gốc tới tận nơi** (CLAUDE.md "Kiểm code tới tận gốc"): cấp duyệt (status → chữ + màu BE trả), ai duyệt được từng cấp (mã quyền, quản lý phòng, `approver_id` đích danh, thủ kho…), phạm vi công ty, hạn duyệt, hàm/cờ mà **nút Duyệt và endpoint duyệt** dùng (`can_approve`, `canApprove()`…).
2. **Viết `Definitions/<Nhóm>/<Tên>Definition.php`** (PHP 7.4, `extends ApprovalDefinition`, viết một lần rồi `php -l`). Tối thiểu: `docType` (snake_case, **bất biến**), `label` (= tên màn trên menu), `sourceSubsystem`, `sourceTable`, `modelClass`, `pendingQuery`, `describe`, `approvers`, `outcome`, `truth` (gọi ĐÚNG code kiểm quyền của màn gốc), `watchedTables`, `permissionCodes`, `version`.
3. **Gắn trait** `Modules\ApprovalCenter\Traits\SyncsApprovalInbox` vào model nguồn + `approvalInboxDocType()`. Chỗ ghi trạng thái bằng query builder (`->update()`, `DB::table()`) không phát sự kiện model → gọi `ApprovalInboxService::scheduleSync($docType, $id)` tường minh.
4. **Dữ liệu thử + test**: `seedTest()` (nhiều cấp, nhiều người/phòng/công ty, gắn chữ `TEST-APPROVAL-CENTER`) → `php artisan approval-center:seed-test <doc_type> --count=6`, xong `approval-center:clean-test`. Test `tests/Feature/ApprovalCenter/<Nhóm>/<Tên>DefinitionTest.php` (trait `VerifiesApprovalDefinition`, `DatabaseTransactions`). **Thử phá**: cố ý làm sai Definition 2–3 kiểu (bỏ điều kiện quản lý, đổi quyền, bỏ lọc công ty) — test phải FAIL; test xanh chưa thử phá thì chưa đáng tin.
5. **Đối soát**: `php artisan approval-inbox:verify <doc_type>` → **0 chênh lệch, số phiếu duyệt được > 0**. Rồi gọi API thật `GET /api/v1/approval-center/inbox?doc_type=<doc_type>` và bấm thử 1 dòng trên FE (`127.0.0.1:3000`).

## 3. Bẫy đã trả giá (đọc kỹ)

| Bẫy | Cách đúng |
|---|---|
| **Phiếu "Đang tạo" bị tính là chờ duyệt** (Phân chia thị trường theo phòng ban — user chốt 30/11) | Chờ duyệt = đã GỬI và đang chờ người khác. Đang tạo / nháp **không** vào `pendingQuery`. Màn gốc không có bước gửi thì loại đó không có luồng duyệt để đăng ký |
| **`handler_path` mở nhầm màn** (phiếu "Đã gửi" bấm vào ra màn manager; phụ lục giảm mở màn hợp đồng) | `handler_path` = route FE **thật** (kiểm file `hrm-client/pages/...` tồn tại) **và đúng màn người duyệt thao tác**; phiếu nằm trong tab/popup thì kèm tham số mở sẵn (`?open_booking=`, `?open_adjustment=`, `?open_tab=`, `?active_tab=`, `?tab=`) và màn gốc phải đọc tham số đó. Rà **mọi** loại phiếu, không chỉ loại đang làm |
| Chữ/màu trạng thái tự chế | Lấy từ chính accessor BE của phiếu. Mọi trạng thái "chờ …" hiển thị cùng một màu chờ duyệt (`#D97706`) — `Support/ApprovalStatusColor` chuẩn hoá khi hiển thị; chữ khác nhau mới màu khác nhau |
| Danh sách người duyệt lệch nút Duyệt thật | `truth()` phải gọi đúng hàm màn gốc; người có quyền mà **không mở được màn duyệt** (ví dụ chỉ có quyền Duyệt, thiếu quyền Xem → 404) thì **không đưa vào** |
| **Bỏ middleware quyền ở màn gốc mà quên Definition** (issue HRM #237, 09/12/2026: Phase 39 bỏ `checkPermission:accounting.ke_toan_kho_phieu_xuat_kho.manage` khỏi route Lập PXK + đổi `assertCanCreate` → `createGate`, Definition ĐNXK vẫn đòi mã ⇒ 29/33 thủ kho không thấy phiếu chờ suốt 13 ngày, không lỗi nào báo) | Sửa gate màn gốc (route, middleware, hàm `can*`/`*Gate`) thì grep `Modules/ApprovalCenter/Definitions` theo tên controller / mã quyền / tên hàm và sửa cùng commit. **Cấm `ReflectionMethod(Controller, '<tên hàm>')` trong `truth()`** — đổi tên hàm là vỡ âm thầm; gọi hàm public của Entity (`isWarehouseStocker()`, `canApprove()`…) |
| Quyền theo công ty | Tính theo công ty ĐANG LÀM (`CurrentCompany::id()`), không phải công ty gốc trên hồ sơ |
| Phiếu hết hạn duyệt vẫn hiện "chờ tôi" | Khai `approvable_until` đúng như màn gốc; phiếu quá hạn tự rời "của tôi" |
| Nhầm id | `requester_id`, `approvers.employee_id` = **employees.id** (không phải `employee_infos.id`) |
| Menu bị tắt ở Cài đặt phân hệ | Loại phiếu ẩn theo `Config/menu_map.php` (chuỗi khoá menu → loại phiếu). Thêm màn/menu mới hoặc đổi nhãn menu thì **sinh lại** file này (`Support/menu_map_generator/README.md`); loại không có trong file = luôn hiện |
| Duyệt nhanh ngoài danh sách | `Support/QuickApproveRegistry` chỉ đăng ký khi màn gốc Duyệt **không đòi nhập gì** (chỉ popup xác nhận); Từ chối luôn phải vào màn duyệt vì cần lý do. Không chắc thì **đừng đăng ký** |
| Sửa màn gốc / hàm dùng chung | Phải hỏi trước (CLAUDE.md). Phiếu đang mở rộng thì chỉ sửa Definition của phê duyệt, không chạm màn gốc |
| Lỗi code gốc phát hiện khi đối chiếu (BE không kiểm quyền, nhảy cấp…) | Ghi lại và báo, **không** tự sửa lặng lẽ |

## 4. Checklist bàn giao

- [ ] Definition + trait + `version()`; `php -l` sạch
- [ ] `seedTest` + test đối soát + đã thử phá (≥ 2 đột biến bị bắt)
- [ ] `approval-inbox:verify <doc_type>` = 0 chênh lệch, positives > 0
- [ ] Bấm thử từng cấp: `handler_path` vào đúng màn/tab, nút Duyệt hiện đúng người
- [ ] Nhóm menu: loại phiếu có trong `Config/menu_map.php` (hoặc xác nhận luôn hiện)
- [ ] plan.md ghi task + `doc_type` + kết quả verify

## 5. Lệnh hay dùng

```
php artisan approval-center:seed-test <doc_type> --count=6
php artisan approval-center:clean-test
php artisan approval-inbox:verify <doc_type>
php artisan approval-inbox:backfill [doc_type]     # vớt phiếu ghi bằng query builder / sau khi đổi version
```
