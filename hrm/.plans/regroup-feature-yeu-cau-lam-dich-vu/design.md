# Gom nhóm picker — chuỗi "Yêu cầu làm dịch vụ"

**Ngày:** 2026-11-30 · **Trạng thái:** đã làm xong code (CHƯA catalog-sync) · Không commit/push.

## Ý định (why)
User (chủ nghiệp vụ) phát hiện ở màn chọn quyền `/admin/roles`, các quyền của chức năng **"Yêu cầu làm dịch vụ"** bị **gắn nhãn nhóm (`feature`) chung chung theo phân hệ** nên nằm lẫn, không gom về đúng chức năng. Yêu cầu: gom **cả 5 mã** về `feature = 'Yêu cầu làm dịch vụ'`.

## Cơ chế (đã kiểm tới gốc)
- Màn `/admin/roles` của ERP **redirect sang FE HRM** (`routes/web.php:5147` → `config('app.hrm_url_FE').'/admin/roles'`). Picker thực tế = HRM client (Nuxt), ăn API HRM.
- API `RoleManagementService::permissionsData()` trả `catalog` gồm `subsystem_group/subsystem/feature` (dòng 324-332), FE dựng cây gom theo **`subsystem_group → subsystem → feature`**. Sort ở `getPermissions` cũng `orderBy('subsystem')->orderBy('feature')->orderBy('name')` (dòng 124).
- ⇒ `feature` **chính là** trường gom nhóm con trong picker. Đổi `feature` = đổi nhóm hiển thị, **KHÔNG đụng `code`** (an toàn với mã đã lên prod), không đổi hành vi runtime. Cột `feature` được `CatalogSync` cập nhật (COLUMNS có 'feature') khi chạy `permission:catalog-sync`.

## Nghiệp vụ: 1 màn "Yêu cầu làm dịch vụ", 5 quyền, 2 phân hệ (cố ý)
Màn `ServiceExportRequest` có nhiều tab; `canView()`/`searchByFilter()` (ERP `app/Model/Sale/ServiceExportRequest.php`) gác xem **theo tab**:
- Tab `forAccounting`: thấy nếu `view(CSKH) >= COMPANY` **HOẶC** `hasAnyPermission([approve, hạch toán])` → **Kế toán vẫn xem được chỉ nhờ quyền Duyệt/Hạch toán**, không cần quyền "Xem" của CSKH.
- Tab `forCustomerCare`: thấy nếu `view(CSKH) >= COMPANY` HOẶC có `confirm`.
- Quyền "Xem yêu cầu làm dịch vụ" (CSKH) = xem **theo phạm vi** cho tab "Tất cả", đúng là góc nhìn CSKH ⇒ ĐÚNG chỗ ở phân hệ CSKH.
- Vì cây gom `subsystem` trước, 2 phân hệ ra **2 nhánh "Yêu cầu làm dịch vụ"** (Kế toán / CSKH sau bán) — đúng ý: mỗi phía gom phần việc của mình.

## 5 mã đổi `feature → 'Yêu cầu làm dịch vụ'`
| Mã | Phân hệ | feature cũ |
|---|---|---|
| `accounting.yeu_cau_lam_dich_vu.approve` (Duyệt) | Kế toán | Kế toán |
| `accounting.hach_toan_yeu_cau_lam_dich_vu.create` (Hạch toán) | Kế toán | Kế toán |
| `customer_care.yeu_cau_lam_dich_vu.view` (Xem) | CSKH sau bán | Chăm sóc khách hàng |
| `customer_care.yeu_cau_lam_dich_vu.confirm` (Hoàn thành) | CSKH sau bán | Chăm sóc khách hàng |
| `customer_care.yeu_cau_hach_toan_lam_dich_vu.view` (Xem YC hạch toán) | CSKH sau bán | Chăm sóc khách hàng |

## An toàn test (đã kiểm)
Không test nào neo giá trị `feature` của 5 mã: hrm-api chỉ neo `code`/scope (`ServiceAccountingRequestDefinitionTest` dùng `CODE` const); ERP fixture MAP (`tests/Feature/Rbac/Concerns/CustomerCareCatalog.php`) neo `code`+tên legacy+scope, không neo `feature`; `finance_scope_golden.json` dùng group Dashboard `YEU_CAU_LAM_DICH_VU` (ở `HomeController`), **khác** `feature` Catalog. ⇒ đổi `feature` không làm đỏ test.

## Non-goals
- KHÔNG đổi `code`, không đụng `legacy`, không đổi `scopes`/`kind`/`platforms`.
- KHÔNG gộp 2 nhánh về 1 phân hệ (cây gom theo subsystem là đúng nghiệp vụ).
- KHÔNG commit/push; rollout `catalog-sync` do user chạy.
