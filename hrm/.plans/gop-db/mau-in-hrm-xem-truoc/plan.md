# Plan — Mẫu in HRM V2 + Xem trước + chia tờ A4 (@junfoke)

Design: `design.md` cùng thư mục.

## Phase 1 — Màn mẫu in HRM giao diện V2 (BE + FE)
- [x] BE: `HrmPrintTemplate` (kế thừa Human `PrintTemplate`), `HrmPrintTemplateResource`, `HrmPrintTemplateHistory`
- [x] BE: `HrmPrintTemplateController` + route `administration/hrm-print-templates` (quyền `decision.mau_in.manage`), xoá qua `PrintTemplateService` (mẫu hệ thống / đang dùng: 422)
- [x] BE: khai `CatalogHistoryService::TABLES['hrm_print_templates']`, `ExportColumnRegistry['hrm_print_templates']`
- [x] FE: `pages/decision/category/print_templates/{index,add,_id/edit}.vue` + `components/HrmPrintTemplateForm.vue` (khuôn `pages/admin/print-templates`)
- [x] FE: `confirmDelete` nhận `apiBase`; panel biến thêm nhãn `nhan_su` / `cong_ty`
- [x] Test `HrmPrintTemplateApiTest` (9)

## Phase 2 — Giá trị mẫu giả + xem trước mẫu HRM
- [x] `PrintPreviewVariable::HRM_TYPE_OFFSET`, `typeOptions()`, endpoint `print-preview-variables/type-options` + FE lọc "Áp dụng cho"
- [x] `HrmPrintPreviewSamples` + lệnh `print-preview:seed-hrm` (tên gốc biến ngày, biến EXTRA, HĐ bán chỉ biến phụ lục)
- [x] `PrintPreviewService`: chế độ HRM (token thô như fillReport HRM, báo token dính thẻ)
- [x] Migration `name` → `utf8mb4_bin` + ALTER trong SQL xuất prod; xuất lại `print_preview_variables_prod.sql` (1.130 INSERT)
- [x] Rà độ phủ 60 mẫu: còn thiếu đều là lỗi trong mẫu hoặc biến in thật không điền
- [x] Test `SeedHrmPrintPreviewVariablesTest` (2)

## Phase 3 — Bản xem trước chia tờ A4 cho mọi mẫu in chứng từ
- [x] `pagedContract.js`: hồ sơ khổ giấy (`createDocumentProfile`, `CONTRACT_SHEET_PROFILE`), ngắt tay `.page-break.active` / `page-break-before`, content-box cho chứng từ
- [x] `pagedContract.js`: chặn chờ font 1,5s; `requestIdleCallback` nhanh lúc nạp (16,7s → 231ms)
- [x] `ReportPrintPreviewModal`: prop `paged` (auto theo khổ), `sheetProfileOverride`, chia trong iframe, gộp/huỷ lượt, In = in đúng tờ
- [x] Plugin `$printPreview`: in danh sách không chia; nút Xem trước mẫu in chọn CSS/lề theo loại
- [x] Playwright: mẫu QĐ (1 tờ), HĐLĐ mẫu (5 tờ), HĐLĐ thật (3 tờ, khớp bản in cũ), biên bản họp, PXK 107 dòng (7 tờ, lặp tiêu đề bảng), phụ lục HĐ bán (hồ sơ hợp đồng, "Trang 1/2"), khổ ngang giữ tờ liền

### Checkpoint — 2026-12-04
Vừa hoàn thành: Phase 1–3, test BE 73/73 + WarehouseExportPrint 3/3, kiểm trình duyệt.
Đang làm dở: —
Bước tiếp theo: đã lên develop (api d1fc52c81, client f63761cc5); deploy dev: migrate + chạy SQL; chờ user quyết PR skill print-page.
Blocked: —

## Ngày 04/12/2026 (@junfoke)
- [x] 04/12/2026 — Tính năng mới (user yêu cầu): màn Quản lý mẫu in HRM `/decision/category/print_templates` chuyển giao diện V2 (danh sách / Thêm / Sửa theo khuôn mẫu in ERP, lọc, Xuất Excel, Lịch sử, ẩn Xoá với mẫu hệ thống / đang dùng) + Xem trước bằng dữ liệu giả (nhân viên mẫu "Nguyễn Văn Minh Hoạ", user chốt). Độ phủ 60 mẫu: QĐ 32/35, HĐLĐ 13/16, HĐ bán 3/3.
- [x] 04/12/2026 — Popup xem trước in dùng chung chia tờ A4 như khi bấm In (khổ dọc), sửa 2 lỗi có sẵn của bộ chia hợp đồng (chờ Google Fonts treo 20s → tối đa 1,5s; mỗi tờ 1–2s → phiếu 7 tờ 16,7s xuống ~0,2s). Test BE 73/73.
- [x] 04/12/2026 — Push nhánh `feat/mau-in-hrm-giao-dien-moi`: api `21c9d6679` + test `99ba760e8`, client `90d0f9ff1`; cherry-pick develop: api `d1fc52c81`, client `f63761cc5`. Deploy dev: `migrate` (collation tên biến) + chạy lại SQL giá trị mẫu (1.130 dòng). Nhờ test thêm In các loại phiếu khác trên dev.
- [x] 04/12/2026 — Bổ sung skill `print-page` mục 0c "Bản xem trước chia tờ A4" (khi nào chia / không, prop `paged` / `sheet-profile-override`, 3 bẫy Paged.js, cách kiểm xem trước = in thật) + từ khoá mô tả (`hrm/.claude/skills/print-page/SKILL.md`).
