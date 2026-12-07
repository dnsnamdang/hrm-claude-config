# Nhiệm vụ: rà quyền BE cho user KHÔNG có vai trò (chỉ ĐỌC code, KHÔNG sửa file nào trong repo, KHÔNG git)

Dự án: D:/laragon/www/hrm — FE Nuxt 2 `hrm-client/`, BE Laravel 8 `hrm-api/` (module ở `hrm-api/Modules/*`, route ở `Modules/*/Routes/api.php` và `hrm-api/routes/api.php`). Cả 2 repo ở nhánh gop_db. Không đọc vendor/ node_modules/.

## Đối tượng giả định
Nhân viên đăng nhập được nhưng KHÔNG được gán vai trò nào ⇒ KHÔNG có mã quyền / tên quyền nào:
- `isCurrentEmployeeHasPermission(x)` / `$this->isCurrentEmployeeHasPermission` / `CurrentPermission::has` / `hasAPermission` FE ⇒ luôn false
- middleware route `checkPermission:...` ⇒ chặn (403/404)
- `HrmScopeContext::applyCurrent(...)` / `DataScope::apply` không có mã ⇒ `1=0` (danh sách trống); `allowsRecord` ⇒ false
- `checkPermissionList($q, [p0..p6])` (app/Helper/PermissionHelper.php:260): p0-p3 là tên quyền ⇒ false; nếu truyền `$queryBuilder` thì trả về $queryBuilder (KHÔNG lọc!); p4 truthy ⇒ chỉ bản ghi created_by = mình; p5 ⇒ theo vị trí công việc; p6 ⇒ hợp đồng của mình; còn lại ⇒ whereNull id (trống)
- `HumanService::viewScopeFlags(...)` ⇒ mọi cờ false
- Không phải quản lý phòng ban/bộ phận (listManageDepartmentIds rỗng), không phải giảng viên/người chấm, không phải người duyệt được cấu hình.
- Middleware khác như `checkDueConfigsManager:...`: đọc để biết ý nghĩa.
Chú ý: route KHÔNG gắn checkPermission và controller/service KHÔNG kiểm quyền/không lọc theo người ⇒ user này làm được (đây là điều cần phát hiện).

## Việc cần làm với MỖI link trong file lô
1. Tìm page FE: link `/a/b` → `hrm-client/pages/a/b.vue` hoặc `pages/a/b/index.vue` (link có `?query` thì page theo path, đọc query để biết chế độ). Đọc page + component chính để biết: API danh sách gọi gì, có những nút Thêm / Sửa / Xoá / Duyệt (+ hành động đặc biệt như Xuất Excel, Import, Khoá…) và các endpoint tương ứng. Ghi nhận nếu FE tự ẩn nút theo quyền.
2. Tìm route BE của từng endpoint: có middleware `checkPermission` không (ghi mã). Đọc controller → service (đủ sâu để chắc) xem có kiểm quyền / lọc phạm vi / lọc theo chính mình không.
3. Kết luận theo user không vai trò, dùng đúng các giá trị:
   - `view`: "Toàn bộ dữ liệu" | "Theo công ty đang làm (không kiểm quyền)" | "Chỉ dữ liệu của mình" | "Trống (lọc theo quyền)" | "Bị chặn" | "Không có dữ liệu (màn tĩnh/form)" | "Không xác định"
   - `create`, `update`, `delete`, `approve`: "Được" | "Được (chỉ của mình)" | "Bị chặn" | "Không có chức năng" | "Không xác định"
   - `other`: chuỗi ngắn các hành động khác + kết quả, vd "Xuất Excel: Được; Import: Bị chặn"
   - `risk`: true nếu user không vai trò XEM được dữ liệu của người khác/toàn công ty hoặc THÊM/SỬA/XOÁ/DUYỆT được thứ lẽ ra cần quyền (dữ liệu dùng chung, danh mục, chứng từ của người khác, lương, giá vốn…). Việc cá nhân hợp lý (tạo đơn của mình, việc của tôi, lịch của tôi, đọc danh mục tra cứu như tỉnh/thành) thì risk=false nhưng ghi rõ.
   - `risk_note`: 1 câu tiếng Việt nghiệp vụ (không thuật ngữ code) nếu risk.
   - `note`: 1-2 câu tiếng Việt cho người nghiệp vụ đọc: user không vai trò ở màn này làm được gì.
   - `evidence`: vài `file:line` chứng cứ (route + chỗ kiểm/không kiểm).
   - `page_file`: đường dẫn page FE ("" nếu không tìm thấy — khi đó ghi note).
Màn trỏ trang tĩnh/redirect thì ghi đúng như vậy. Màn nhiều tab dùng API khác nhau thì gộp, ghi chi tiết trong note.
Hiệu quả: các link cùng module thường chung controller — tận dụng. Không cần đọc hết cả file lớn, grep đúng chỗ.

## Đầu ra
Ghi DUY NHẤT 1 file JSON (UTF-8) là mảng object theo thứ tự link trong lô:
{"link","page_file","view","create","update","delete","approve","other","risk","risk_note","note","evidence":[...]}
Đường dẫn file đầu ra do lời nhắn giao việc chỉ định. Ghi bằng tool Write. Kiểm JSON parse được (python -c "import json;json.load(open(r'<file>',encoding='utf-8'))").
Trả lời cuối: số link đã xử lý, số risk=true, liệt kê ngắn các risk nghiêm trọng nhất.
