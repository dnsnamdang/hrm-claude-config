# Design — Bộ action đầy đủ theo loại HĐ ngay trên màn Danh sách hợp đồng

- **Ngày**: 2026-12-09
- **Người đề xuất**: nguyentrancu97 (qua Claude)
- **Trạng thái**: CHỜ DUYỆT (HARD-GATE — chưa code)
- **Phạm vi code**: HRM (`hrm-client` + `hrm-api`). ERP chỉ là nguồn đối chiếu, KHÔNG sửa.

---

## 1. Ý định & lý do (intent / why)

Người dùng cuối muốn **phát sinh mọi chứng từ con của hợp đồng ngay từ màn Danh sách hợp đồng**, thay vì phải mở từng màn tạo chứng từ rời rồi tự đi tìm & chọn lại hợp đồng. Hiện mỗi dòng HĐ trên màn DS mới chỉ có một phần action; riêng HĐ bán gần như chỉ có **"Yêu cầu xuất hàng (bán hàng)"**. ERP đã làm đầy đủ bộ action này từ lâu — HRM cần bằng ERP.

Mục tiêu nghiệp vụ: đứng ở 1 dòng HĐ, mở menu action là thấy **đúng và đủ** các thao tác hợp lệ cho loại HĐ đó (sinh YCXH, xuất bán hàng mượn, xuất giữ, xuất KM, YC hạch toán, phiếu giao việc, đóng/hủy duyệt, quyết toán…), bấm vào là sang màn tạo với HĐ đã nạp sẵn.

## 2. Goals / Non-goals / Anti-goals

**Goals**
- Màn DS **HĐ bán HRM** (`pages/assign/contracts`, bảng `hrm_contracts`) có bộ action **ngang bằng DS HĐ hãng ERP** (`FirmContractDatatable::getFirmContractActions`).
- Màn DS **HĐ dịch vụ HRM** (`pages/customer-care/wr-service-contracts`, HĐ bảo dưỡng–sửa chữa) có bộ action **port nguyên** từ DS HĐ dịch vụ SC‑BH ERP (`Customercare\WarrantyRepairContractsController`).
- Action nào **đã có màn đích trong HRM** → ghép thẳng (bấm sang màn tạo, nạp sẵn HĐ).
- Action nào **chưa có màn đích** → **vẫn hiện nút** nhưng bấm vào báo toast **"Tính năng chưa phát triển"** (đúng yêu cầu người dùng: "không có thì báo chưa phát triển").
- Nút ở **màn chi tiết** của đúng bản ghi phải khớp màn DS (CLAUDE.md §7.2 — cùng danh sách + cùng điều kiện hiện/ẩn).

**Non-goals**
- KHÔNG dựng màn tạo mới cho các chứng từ chưa có ở HRM (Quản lý HĐ–thanh toán, Quản lý vận chuyển, Quyết toán HĐ, Báo cáo lãi/lỗ, In biên bản nghiệm thu, Lập phụ lục bổ sung/giảm của HĐ dịch vụ). Các action này chỉ hiện nút + báo "chưa phát triển".
- KHÔNG sửa ERP.
- KHÔNG đụng các loại HĐ khác trên màn `assign/contracts` ngoài phạm vi đã có (nguyên tắc/đơn hàng — xem §6).

**Anti-goals** (coi là thất bại dù "chạy được")
- Nút hiện ra mà **cờ quyền hard-code `true`** (fail‑open lộ dữ liệu) — vi phạm CLAUDE.md.
- Nút sinh chứng từ bấm sang màn tạo nhưng **không nạp sẵn HĐ** (user phải tự chọn lại) — mất đúng giá trị của tính năng.
- Màn chi tiết lệch màn DS về số nút / điều kiện.
- Action hiện ở loại HĐ **không hợp lệ** (vd xuất KM ở HĐ không có hàng KM).

## 3. Ràng buộc (constraints)

- **Cờ quyền fail‑closed**: mọi `is_can_*` mặc định `false`, chỉ bật từ BE/`$store.state.permissions`. Cấm literal `true`.
- **Ẩn hẳn nút không dùng được** là quy ước chung HRM; **ngoại lệ có chủ đích** cho nhóm "chưa phát triển": người dùng chốt **vẫn hiện nút** để biết lộ trình, bấm vào báo toast. Ghi rõ vào "Quyết định đã chốt".
- Action chỉ hiện khi **đúng điều kiện nghiệp vụ** (map từ `can*()` ERP), không chỉ theo quyền.
- Dùng component chuẩn: `V2BaseRowActions` (list), `V2Footer` (detail). Toast dùng `this.$toasted.global.info({ message: 'Tính năng chưa phát triển' })` — pattern sẵn có ở `delivery-cost-summaries`.
- Permission theo **mã** (`phan_he.doi_tuong.hanh_dong`) trong Catalog + `permission:catalog-sync`; không seeder/migration. Màn chuyển từ ERP → tái dùng mã ERP (thêm `hrm` vào `platforms`).
- Số/ngày theo chuẩn đã chốt; không ảnh hưởng nhiều ở đây.

## 4. Các hướng đã cân nhắc (approaches)

**H1 — Mở rộng `getRowActions` + cờ `is_can_*` (CHỌN).**
Mỗi action là object `{key,title,icon,to|visible,danger}` trong `getRowActions(item)`; hiện/ẩn theo cờ BE. Action có màn → `to` trỏ create‑screen kèm param HĐ; chưa có màn → `handleRowAction` bắn toast "chưa phát triển". Cơ chế nạp sẵn HĐ tái dùng **dispatcher prefill theo query** đã có sẵn ở form YCXH (xem §5). Bám đúng mọi pattern HRM hiện hành, rủi ro thấp, đúng yêu cầu người dùng.

**H2 — Dựng đủ màn tạo còn thiếu rồi mới gắn action (LOẠI).**
Trái với chốt của người dùng ("không có thì báo chưa phát triển"), phình phạm vi gấp nhiều lần (5+ màn tạo mới: quản lý thanh toán, vận chuyển, quyết toán, phụ lục dịch vụ…). Để đợt sau.

**H3 — Component menu action dùng chung, cấu hình bằng bảng (LOẠI ở đợt này).**
Gom định nghĩa action của mọi loại HĐ vào 1 config/registry dùng chung. Hấp dẫn về dài hạn nhưng là refactor lớn, chưa cần để đạt mục tiêu; 2 màn hiện đã có `getRowActions` riêng theo style module. Ghi nhận là việc có thể làm sau.

## 5. Phần "how" đã chốt

### 5.1 Cơ chế ghép action sinh chứng từ (nạp sẵn HĐ)

Đã kiểm tới gốc: form `ProductExportRequestForm.vue` có sẵn **dispatcher prefill theo query** (`created` async, ~dòng 3160): `product_transfer_request_id` → `prefillTransferRequest`; `hrm_contract_id` → `prefillHrmContract` (Phase 22, set `form.type=21`, gọi BE picker `assign/product-export-requests/hrm-contracts?type=21&id=` kiểm điều kiện, rồi `onContractSelected` + `loadContractLines`). Form cũng đã mô hình hoá **firm_contract** (loại 14) và **wr_service_contracts** (loại 16/17) làm nguồn qua `SourcePicker`.

⇒ **Ghép 1 action sinh chứng từ** = (a) thêm nút ở `getRowActions` trỏ create‑screen kèm query param định danh HĐ + loại; (b) bảo đảm create‑screen có **nhánh prefill** cho param đó (set `form.type`, gọi picker/`create-data` tương ứng). Nơi đã có nhánh thì chỉ thêm nút; nơi chưa có (borrow-sell, prepick, wr-accounting, wr-assign-task) thì thêm nhánh prefill — **plan liệt kê từng màn**.

### 5.2 HĐ bán HRM (`pages/assign/contracts`) ← ERP `FirmContractDatatable`

| # | Action ERP (điều kiện ERP) | Xử lý HRM |
|---|---|---|
| 1 | Xem HTHT (`canView`) | ✅ đã có (`view_support_accounting`) |
| 2 | Duyệt (`canTranferApprove`) | ✅ `approve` |
| 3 | Sửa (`canEdit`) | ✅ `edit` |
| 4 | Xóa (`canDelete`) | ✅ `delete` |
| 5 | YC xuất hàng (`canProductExport`) | ✅ `export_request` (type 21) |
| 6 | YC hạch toán DV/CP/VC | ✅ `sa_service`/`sa_cost`/`sa_shipping` |
| 7 | Lập PLBS / PLG (`canAdditionAnnex`) | ✅ `create_plbs`/`create_plg` |
| 8 | Biên bản thanh lý (`canLiquidationRecord`) | ✅ `liquidate` |
| 9 | In HĐ & phụ lục | ✅ `print` |
| 10 | **YC xuất giữ** (`canProductPrepick`) | 🔌 → `finance/product-prepick-requests/create` (param HĐ) |
| 11 | **YC xuất bán hàng mượn** (`canProductExport`) ★ | 🔌 → `finance/borrow-sell-requests/create` (param HĐ) |
| 12 | **YC xuất hàng khuyến mại** (`canProductExportPromotion`) | 🔌 → `finance/product-export-requests/create` **loại 22 `isHrmPromoType` (đã có sẵn)**; chỉ thêm nhánh prefill set `type=22` + chọn HĐ từ picker "chỉ HĐ còn quà KM" |
| 13 | **Đóng hợp đồng** (`canClose`) | ➕ action lifecycle (gọi API HRM) |
| 14 | **Hủy duyệt** (`canCancelApprove`) | ➕ action lifecycle |
| 15 | Quản lý HĐ–thanh toán (`paymentManage`) | 🚧 nút → "chưa phát triển" |
| 16 | Quản lý vận chuyển (`getTransport`) | 🚧 "chưa phát triển" |
| 17 | Quyết toán HĐ (`canSettlementContract`) | 🚧 "chưa phát triển" |
| 18 | Báo cáo phân tích lãi/lỗ | 🚧 "chưa phát triển" |
| 19 | In biên bản nghiệm thu | 🚧 "chưa phát triển" |

### 5.3 HĐ dịch vụ HRM (`pages/customer-care/wr-service-contracts`) ← ERP `WarrantyRepairContractsController`

| # | Action ERP (điều kiện ERP) | Xử lý HRM |
|---|---|---|
| 1 | Duyệt (`canTranferApprove`) | ✅ `approve` (giữ confirm tại chỗ `runApprove`) |
| 1b | Xem HTHT (`canView`) | 🚧 "chưa phát triển" — HRM WR chưa có màn support-accounting (khác HĐ bán đã có `/assign/contracts/{id}/support-accounting`) |
| 2 | Sửa / Xóa (`canEdit`) | ✅ `edit`/`delete` |
| 3 | Đổi phòng tiếp nhận (`canChoiceReceptionDepartment`) | ✅ `change_reception` |
| 4 | Từ chối tiếp nhận (`canRejectHandle`) | ✅ `reject_reception` |
| 5 | Đóng HĐ (`canFinishContract`) | ✅ `close` |
| 6 | Hủy duyệt (`canUnApproveContract`) | ✅ `un_approve` |
| 7 | In | ✅ `print` |
| 8 | **YC xuất giữ** (`canProductPrepick`) | 🔌 → `finance/product-prepick-requests/create?wr_service_contract=` |
| 9 | **YC xuất hàng = "bán SC‑BH"** (`canProductExport`) ★ | 🔌 → `finance/product-export-requests/create?wr_service_contract_repair=` (loại 16/17) |
| 10 | **YC xuất bán hàng mượn** (`canProductExport`) ★ | 🔌 → `finance/borrow-sell-requests/create?wr_service_contract=` |
| 11 | **YC hạch toán chi phí** (`canAccountingCost`) | 🔌 → `finance/wr-accounting-service-requests/create?wr_service_contract_id=` |
| 12 | **Tạo phiếu giao việc** (`canAssignTask`) | 🔌 → `customer-care/wr-assign-tasks/create?wr_service_contract_id=` |
| 13 | Quản lý HĐ (`canManagePayment`) | 🚧 "chưa phát triển" |
| 14 | Quản lý vận chuyển | 🚧 "chưa phát triển" |
| 15 | Quyết toán HĐ (`canSettlementContract`) | 🚧 "chưa phát triển" |
| 16 | Lập phụ lục bổ sung (`canAdditionAnnex`) | 🚧 "chưa phát triển" (ERP vừa mở lại, HRM chưa có màn) |
| 17 | Lập phụ lục giảm (`canAnnex`) | 🚧 "chưa phát triển" |

### 5.4 Backend

- Resource/Entity của **hrm_contract** và **wr_service_contract** bổ sung các cờ `is_can_*` còn thiếu (prepick, borrow_sell, promotion_export, close, cancel_approve / assign_task, accounting_cost, view_support_accounting…), **fail‑closed**, map từ điều kiện `can*()` ERP sang nghiệp vụ HRM. Đặt điều kiện trong **accessor/method của Entity** (vd `isCanProductExport()`), không rải `if` khắp controller.
- Action "chưa phát triển" **cũng cần cờ** để quyết định có hiện nút không (theo điều kiện ERP tương ứng) — hiện nút nhưng chưa nối màn.
- Endpoint thao tác mới (Đóng HĐ / Hủy duyệt nếu HRM chưa có) gắn `checkPermission` + ghi lịch sử + rà **Trung tâm phê duyệt** nếu đụng luồng duyệt (CLAUDE.md).
- BE picker / `create-data` của các màn tạo cần nhận thêm nguồn HĐ tương ứng cho nhánh prefill mới (plan xác định từng cái).

## 6. Để lại cho người làm (what's left to the builder) — plan sẽ chốt

1. **Điều kiện hiện từng action trong HRM**: map chính xác mỗi `can*()` ERP (`canProductPrepick`, `canProductExport`, `canProductExportPromotion`, `canClose`, `canCancelApprove`, `canAccountingCost`, `canAssignTask`, `canSettlementContract`…) sang trạng thái/nghiệp vụ HĐ HRM. Đọc tới gốc từng method ERP.
2. **Từng create‑screen đích**: xác nhận đã có nhánh prefill theo query chưa; chưa có thì thêm (param, `form.type`, picker/`create-data`). Danh sách cần kiểm: `product-prepick-requests`, `borrow-sell-requests`, `product-export-requests` (nhánh KM + nhánh wr_service_contract_repair), `wr-accounting-service-requests`, `wr-assign-tasks`.
3. **Loại HĐ trên `assign/contracts`**: `getRowActions` hiện rẽ theo `isPrincipleOrder` / `isPrinciple` / mặc định (HĐ bán type 1). Phạm vi đợt này = **nhánh HĐ bán (type 1)**; xác nhận có cần đụng nhánh nguyên tắc/đơn hàng không.
4. **Đóng HĐ / Hủy duyệt HĐ bán**: HRM đã có endpoint chưa? chưa thì bổ sung (có thể ngoài scope → chuyển "chưa phát triển"; plan chốt).
5. **Mã quyền** cho action mới (tái dùng mã ERP có sẵn trong Catalog; chỉ tạo mới khi chưa có) + `catalog-sync`.
6. **Kiểm Playwright** cả 2 màn trước khi báo xong (bắt buộc với task FE).

## 7. Quyết định đã chốt (ghi để khỏi hỏi lại)

- **(2026-12-09)** Action chưa có màn đích → **VẪN HIỆN NÚT**, bấm báo toast "Tính năng chưa phát triển". Đây là ngoại lệ có chủ đích của quy ước "ẩn hẳn nút không dùng được", theo yêu cầu trực tiếp người dùng.
- **(2026-12-09)** "bán SC‑BH" = **Yêu cầu xuất hàng** phát sinh từ HĐ dịch vụ (`productExportRequest` nguồn `wr_service_contracts`), KHÔNG phải một loại phiếu riêng.
- **(2026-12-09)** "HĐ dịch vụ" = **HĐ bảo dưỡng–sửa chữa `wr_service_contracts`** (Customercare). Các loại HĐ dịch vụ khác của ERP (`Sale\ServiceContractController`) **không dùng nữa** → không port.
- **(2026-12-09)** HĐ bán HRM lấy **full parity DS HĐ hãng ERP**; HĐ dịch vụ HRM **port nguyên** DS SC‑BH ERP.
- **(2026-12-09, sau builder-check)** **Xem HTHT của HĐ dịch vụ WR** → "chưa phát triển" (HRM chưa có màn support-accounting cho WR; áp đúng quy tắc "không có màn thì báo chưa phát triển"). Nút **Duyệt** của WR giữ nguyên confirm tại chỗ `runApprove`, KHÔNG đổi sang màn HTHT.
- **(2026-12-09, sau builder-check)** **YC xuất hàng khuyến mại (HĐ bán)** tái dùng **loại 22 `isHrmPromoType`** đã có trong form YCXH — KHÔNG tạo loại KM mới, chỉ thêm nhánh prefill.
- **(2026-12-09, sau builder-check)** Các nút **placeholder "chưa phát triển"** (Quản lý HĐ, Quản lý vận chuyển…) hiện theo **điều kiện gọn hợp lý** (HĐ đã hiệu lực / không ở trạng thái nháp–chờ duyệt–từ chối), **KHÔNG chép quirk ERP** (vd WR "Quản lý vận chuyển" ERP nằm trong khối `canUnApproveContract` là lỗi cục bộ, không port). Vì nút chỉ báo toast nên điều kiện này chốt lại khi màn thật được làm.
