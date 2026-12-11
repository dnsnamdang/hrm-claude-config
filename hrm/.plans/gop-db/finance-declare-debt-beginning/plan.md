# Plan — Khai báo đầu kỳ công nợ (KH + NCC)

> Phụ trách: @junfoke · Tạo 2026-10-01
> Design: `.plans/gop-db/finance-declare-debt-beginning/design.md`

## Phase 0 — Khảo sát + chốt

- [x] Khảo sát ERP 2 màn (controller, model, view, import, export, quyền, nơi đọc dữ liệu)
- [x] Soi dữ liệu gop_db: 1.746 / 1.141 dòng, TK 1311 / 3311, `configs.debt_calculation_date`
- [x] User chốt 8 điểm (xem design.md)

## Phase 1 — BE (gộp cả KH + NCC vì 2 màn dùng chung lõi)

- [x] `Services/DeclareDebt/DeclareDebtContractRegistry` — bảng tra 11 class HĐ ERP → bảng
- [x] `Services/DeclareDebt/DeclareDebtPostingService` — ghi / sửa / xoá `account_details`, cờ phát sinh
- [x] `Entities/Contract/Concerns/DeclareDebtCommon` — phạm vi xem 4 cấp + quyền (trait)
- [x] Entity `DeclareDebtBeginning` (bỏ chỉ-đọc, BaseModel) + `DeclareDebtSupplierBeginning` (mới)
- [x] `AbstractDeclareDebtService` + 2 service con (lọc, lưu, sửa, xoá, lịch sử, import, xuất, in)
- [x] `DeclareDebtRequest` / `DeclareDebtSupplierRequest`, `DeclareDebtResource`
- [x] `AbstractDeclareDebtController` + 2 controller, 24 route (`foreach` 2 prefix)
- [x] `CatalogHistoryService::TABLES` + `ExportColumnRegistry` thêm 2 màn
- [x] Seeder quyền id 1615-1622 (guard api trùng tên ERP) + insert DB local
- [x] Kiểm bằng API thật: list/lọc/sort, form-options, objects, contracts, show, store (lỗi + trùng),
      update, lịch sử, delete (sổ xoá theo), import validate, export-rows, print — cả 2 màn
- [x] Đối chiếu dòng `account_details` sinh ra với dòng ERP cũ: khớp từng cột

## Phase 2+3 — FE (gộp 2 màn: component DÙNG CHUNG + cấu hình)

- [x] `utils/finance/declareDebtConfigs.js` — cấu hình KH / NCC (cột import, trường xuất, endpoint…)
- [x] `components/finance/declare-debt/` DeclareDebtList · DeclareDebtForm · DeclareDebtContractPicker ·
      ContractCodeLink (dùng `utils/contract-link.js`)
- [x] 8 trang mỏng `pages/finance/declare-debt-{,supplier-}beginnings/` index · add · _id/edit · _id/index
- [x] Menu `finance.js`: 2 mục nhóm "Khai báo đầu kỳ" + mục "Công nợ đầu kỳ theo KH - HĐ" (nhóm Kế toán
      công nợ — ERP đặt màn KH ở 2 chỗ)
- [x] Import (buildImportTemplate, payload `rows`) · Xuất (ExportFieldsModal + listExportFile) · In
      (mẫu ERP, chặn 2.000 dòng) · Lịch sử 2 nơi (CatalogHistoryModal + SystemInfoSection)

## Phase 4 — Kiểm tra

- [x] Playwright: danh sách KH/NCC, bộ lọc nâng cao (bấm Loại dư → 1.175 dòng khớp DB), Thêm mới
      (lỗi chưa chọn KH, popup chọn HĐ, dòng "Đã khai báo" không thêm được, lỗi 422 theo dòng, lưu
      thành công), Chi tiết + Lịch sử, Sửa + cảnh báo chưa lưu, In danh sách, popup Xuất, NCC ngoại tệ
- [x] Đối chiếu `account_details` sinh từ giao diện (KH + NCC USD) — khớp ERP
- [x] Grep tự kiểm skill (HTML thô, vi-VN, Người lập, action.key, Tất cả) — sạch
- [x] Dọn dữ liệu test + quyền cấp tạm trên DB local
- [ ] Chưa bấm thật: tải file Excel (trình duyệt MCP đóng giữa chừng — đã kiểm `export-rows` qua API),
      luồng Import trên giao diện (đã kiểm validate qua API)

## Phase 5 — Tài liệu cho tester

- [x] 2026-10-02 testcase bám luồng ERP, mỗi TC có dòng "Đối chiếu ERP" khi HRM khác ERP —
      `gen_testcase.py` sinh `testcase HRM - Khai bao dau ky cong no.xlsx` (74 TC, P0 54%) và
      `testcase HRM - Khai bao dau ky cong no nha cung cap.xlsx` (79 TC, P0 53%)
- [x] 2026-10-02 testcase THUẦN ERP (thao tác, nhãn, thông báo của ERP) — `gen_testcase_erp.py` sinh
      `testcase ERP - Khai bao dau ky cong no.xlsx` (52 TC) và `testcase ERP - Khai bao dau ky cong no nha cung cap.xlsx` (53 TC)

### Checkpoint — 2026-10-01 11:30
Vừa hoàn thành: BE + FE 2 màn, kiểm API + Playwright
Đang làm dở: —
Bước tiếp theo: user nghiệm thu; chạy SQL quyền 1615-1622 trên server; bấm thử Import + tải Excel
Blocked:


## Ngày 04/11/2026 (@junfoke)
- [x] 04/11/2026 — Xuất testcase mới màn "Công nợ đầu kỳ theo khách hàng - hợp đồng" (cùng màn Khai báo đầu kỳ công nợ, ERP đặt ở 2 nhóm menu): `testcase/testcase - Cong no dau ky theo khach hang - hop dong.xlsx` — 130 TC (P0 54%), khuôn chuẩn mới 03/11, bộ kiểm 0 lỗi. Lấy lại TC cũ 02/10 còn đúng, sửa chỗ lệch code hiện tại; thêm TC 2 lối vào, đối chiếu hệ thống cũ ⇄ mới, ảnh hưởng báo cáo công nợ KH. Chỉ phần khách hàng; file cũ giữ nguyên. Script: `testcase/gen_testcase_cong-no-dau-ky-kh-hd.py`.

## Ngày 05/11/2026 (@junfoke)
- [x] 05/11/2026 — Lỗi #12016: bỏ ô "Mã phiếu" ở màn Chi tiết khai báo đầu kỳ (mã vẫn hiện ở tiêu đề trang); áp cả màn NCC dùng chung form.
- [x] 05/11/2026 — Lỗi #12014 (Công nợ đầu kỳ theo khách hàng - hợp đồng):
  - Popup chọn hợp đồng: số HĐ là link mở tab mới, bấm tiêu đề Số HĐ / Ngày tạo để sắp xếp, bấm dòng thì thêm HĐ và tự đóng popup (cả màn NCC).
  - Số HĐ lệch ERP (23 so với 484): từ 03/09 popup ERP lấy HĐ từ **10 nguồn**, HRM vẫn theo bản 8 nguồn chốt 01/10 (thiếu Đơn hàng nguyên tắc + phụ lục) → sửa theo 10 nguồn ERP, ô lọc "Loại hợp đồng" đổi theo; đếm local khớp điều kiện ERP (0 → 626, 237 → 282). Nguồn HĐ màn NCC không đổi.
  - "Tick quá hạn không hoạt động": đúng như ERP (chỉ dòng Dư nợ mới được quá hạn) → thêm ⓘ ở tiêu đề cột Quá hạn giải thích.
  - Toast "Service Unavailable" khi Lưu (503 lúc server dev deploy, mỗi lần bấm thêm 1 toast) → mọi lỗi máy chủ chỉ hiện 1 toast "Đã xảy ra lỗi hệ thống. Vui lòng thử lại."
  - Đổi tiêu đề thành "Công nợ đầu kỳ theo khách hàng - hợp đồng" ở 4 màn Danh sách / Thêm / Sửa / Chi tiết (nhãn menu giữ nguyên).
- [x] 05/11/2026 — Commit api `280c343e6`, client `fcde078c1` ("fix lỗi", develop, đã lên origin develop + gop_db).
- [ ] Chờ user xác nhận giữ thay đổi nguồn HĐ 10 nguồn (khác bản 8 nguồn chốt 01/10).

## Ngày 10/12/2026 (@junfoke)
- [x] 10/12/2026 — Lỗi #12657, #12658, #12661, #12663 (Khai báo đầu kỳ công nợ KH) — **làm xong, CHƯA commit** (nhánh `task_12657` repo chính hrm-api + hrm-client, user tự commit): DS sắp xếp Số HĐ / Dư nợ / Dư có / Ngày BGNT (ô trống xuống cuối); xác nhận xoá kèm mã phiếu; ô Khách hàng dùng popup chọn KH chung (`scope-all`); cột Loại dư / Tài khoản rộng, cỡ chữ 12px; xoá dòng đã nhập hỏi lại; popup chọn HĐ lọc như ERP (bỏ phụ lục + loại không tính công nợ — hết lệch 498/492), bỏ cột Tình trạng, thêm cột Khách hàng, Tổng TT trống = 0, link cả XN BH hãng + phiếu xử lý chênh lệch kiểm kê (ERP); import: Loại HĐ không bắt buộc (tự nhận theo mã, báo lỗi sai loại / trùng nhiều loại / không tồn tại / ngày BGNT sai hoặc tương lai), file mẫu có lại dòng 2 chú thích (ngược #11563), dòng ví dụ thứ 2 khác dòng 1 (cả màn NCC); bản in bảng vừa khổ, mã phiếu không bị cắt giữa số. Kiểm Playwright + import thật 2 phiếu rồi xoá. Giữ như ERP: ô Công nợ nhận thập phân; in 1.755 dòng vẫn chậm do Chrome dựng trang.

## Ngày 11/12/2026 (@junfoke)
- [x] 11/12/2026 — Đưa #12657, #12658, #12661, #12663 lên `gop_db` (mục 10/12): dọn code mẫu in của session khác lẫn vào nhánh `task_12657` (đã có y hệt trên `origin/gop_db`), rebase rồi push api `03f1efff0`, client `b44981c8b`. Cần đối chiếu số HĐ 498/492 trên dev với ERP.
