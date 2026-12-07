# Gỡ tự-bật quyền Xem khi tick Thao tác/Duyệt (bỏ depends_on → view)

## Bối cảnh / triệu chứng
User (KT) báo: ở màn Phân quyền `/admin/roles/{id}` → tab Phân quyền, nhóm **Hợp đồng (dự án TKT)**:
tick **Sửa hợp đồng** (chưa cấp quyền Xem) thì quyền **Xem danh sách hợp đồng dự án TKT** *tự nhảy* lên
cấp **Tổng công ty**. User không muốn hệ thống tự cấp Xem.

## Nguyên nhân (đã trace tới gốc)
1. **Tự bật Xem**: Catalog `hrm-api/app/Support/Permissions/Catalog/sale.php`,
   `sale.hop_dong_du_an_tkt.update` khai `'depends_on' => ['sale.hop_dong_du_an_tkt.view']`.
   FE `permissions.vue:538-539` khi tick → `setOn(code)` + `withDependencies(...).forEach(setOn)`
   → tự bật mã Xem phụ thuộc.
2. **Nhảy đúng Tổng công ty**: `setOn` (`permissions.vue:518`) gọi `defaultScope()`
   (`utils/permissionTree.js:104`) = `Math.max(...allowed_scopes)` = cấp cao nhất = Tổng công ty (4).

`depends_on` ở BE KHÔNG chặn quyền lúc chạy. Chỉ dùng cho:
- FE tự tick (`withDependencies`) + hỏi khi bỏ quyền bị phụ thuộc (`dependents`).
- Báo cáo chẩn đoán "Phương án C" `SnapshotDiff::missingDependencies()` (liệt kê vai trò có thao
  tác/duyệt mà thiếu Xem) — chỉ là report thời kỳ convert ERP→HRM, không enforce.
- Cột `permissions.depends_on` (nạp bởi `permission:catalog-sync`), FE đọc qua `RoleManagementService`.

## Quyết định đã chốt (user)
- **Bỏ hẳn tự bật Xem** (không chọn hạ phạm vi mặc định).
- **Phạm vi: TOÀN BỘ hệ thống** — gỡ mọi `depends_on` trỏ tới quyền `kind=view` ở MỌI nhóm.
- Giữ nguyên 4 `depends_on` trỏ tới mã **không phải view** (`.manage`): ngoài phạm vi yêu cầu.

## Phạm vi sửa: 69 mã, 5 file (depends_on → view)
- customer_care.php: 4 · master_data.php: 18 · payroll.php: 20 · purchase.php: 16 · sale.php: 11
- Mỗi mã chỉ có đúng 1 dep (view) → đặt `'depends_on' => []`.

## GIỮ NGUYÊN (4 mã, dep KHÔNG phải view)
- `accounting.cau_hinh_hach_toan.toggle` → `.manage`
- `finance.huy_hang_giu_ke_toan_tat_ca_cong_ty.view` → `finance.giu_hang.manage`
- `warehouse.kho_tat_ca_cong_ty.view` → `warehouse.kho.manage`
- `warehouse.ton_kho_dau_ky_tat_ca_cong_ty.view` → `.manage`

## KHÔNG đụng
- Cơ chế FE (`withDependencies`/`dependents`/`defaultScope`) giữ nguyên — chỉ ngừng dùng ở catalog.
- Test fixture `zz_test.*` (PermissionCatalogTest, SnapshotDiffTest…) giữ nguyên để test cơ chế.

## Hệ quả cần biết
- Báo cáo "Phương án C" (`missingDependencies`) sẽ không còn cảnh báo cặp thao tác-thiếu-Xem.
- Bỏ tick quyền Xem sẽ KHÔNG còn hỏi "bỏ luôn quyền Sửa/Duyệt phụ thuộc".
- Admin tự cấp quyền Xem + phạm vi riêng khi cần (least surprise, kiểm soát tay).

## Sau sửa
- `php artisan permission:catalog-sync` (ghi lại cột `permissions.depends_on`).
- Prod: chạy qua `~/build_tpe.sh` (tự chạy catalog-sync) khi deploy.
