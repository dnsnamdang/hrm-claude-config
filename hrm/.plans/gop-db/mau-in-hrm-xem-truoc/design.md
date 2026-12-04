# Mẫu in HRM giao diện V2 + Xem trước + Bản xem trước chia tờ A4 (04/12/2026, @junfoke)

Nhánh `feat/mau-in-hrm-giao-dien-moi` (api + client, tách từ `feat/mau-in-erp-xem-truoc`). Không có mã Redmine.

## Yêu cầu (user 04/12/2026)
1. Màn `/decision/category/print_templates` (bảng `hrm_print_templates`) chuyển giao diện V2 + có Xem trước mẫu in.
   Dữ liệu xem trước: **giả hoàn toàn** (không dùng hồ sơ nhân sự thật), tham khảo định dạng dữ liệu thật ở local.
2. Bản xem trước phải **ngắt trang như khi bấm In** (khuôn: hợp đồng HRM — Paged.js). Phạm vi user chọn: **mọi mẫu in chứng
   từ** (popup dùng chung `ReportPrintPreviewModal`), trừ in danh sách dài và trang in nhúng.

## Đã chốt / cách làm
- **Màn mẫu in HRM**: API mới `administration/hrm-print-templates` (index/export/form-options/variables/show/store/update/
  destroy), quyền `decision.mau_in.manage`. API cũ `human/print-templates` GIỮ NGUYÊN (form quyết định/HĐLĐ/HĐ bán gọi để chọn
  mẫu). Xoá = xoá mềm qua `PrintTemplateService::deletePrintTemplate` (mẫu hệ thống / đang dùng: ẩn nút). Lịch sử
  `catalog_histories` khoá `hrm_print_templates`; Excel `ExportColumnRegistry['hrm_print_templates']`.
- **Giá trị mẫu HRM**: dùng chung bảng `print_preview_variables`, `template_type = 100 + loại HRM`
  (`PrintPreviewVariable::HRM_TYPE_OFFSET`). Lệnh `print-preview:seed-hrm` (chỉ điền ô trống; `--force` ghi đè) nạp từ
  `HrmPrintPreviewSamples` — 1 nhân viên giả "Nguyễn Văn Minh Hoạ", định dạng đi qua đúng helper in thật
  (`fillDateVariants`, `formatCurrency`, `convertNumberToWords`); công ty lấy công ty id nhỏ nhất. Biến in thật KHÔNG điền
  (`KET_QUA_XU_LY`, 9 biến biên bản họp kiểu `Dia_Diem_Hop`) để trống ⇒ xem trước tô vàng. Thêm tên gốc biến ngày
  (`NGAY_HIEU_LUC`…) theo đúng định dạng legacy từng loại. HĐ bán hàng HRM dùng bộ chung đã chụp + 4 biến phụ lục.
- **Xem trước mẫu HRM** khớp `fillReport` HRM: nhận mọi `{{…}}` (chữ thường, Đ, %), KHÔNG gộp token bị CKEditor chèn thẻ
  (in thật ra trống ⇒ báo "tên biến bị chèn định dạng, in ra trống"). Riêng HĐ bán hàng (ContractPrintService có gộp) đi nhánh thường.
- Cột `print_preview_variables.name` đổi sang `utf8mb4_bin` (migration mới + ALTER trong file SQL prod): `NOI_DUNG_CUOC_HOP` ≠
  `Noi_Dung_Cuoc_Hop`.
- **Chia tờ**: `pagedContract.js` thêm HỒ SƠ KHỔ GIẤY (`createDocumentProfile({landscape, pageMargin, contentCss})`; mặc định
  `CONTRACT_PROFILE` = hành vi hợp đồng cũ). `ReportPrintPreviewModal` prop `paged` (null = tự động: khổ dọc chia, khổ ngang
  giữ tờ liền), quá 600 dòng bảng giữ tờ liền; nút In in đúng các tờ (`printSheets`); chia lỗi → bản liền + in cách cũ.
  Plugin `$printPreview`: in danh sách `paged: false`. Nút Xem trước mẫu in chọn CSS/lề theo loại (QĐ/HĐLĐ: CSS quyết định;
  HĐ bán HRM: hồ sơ hợp đồng).
- Hiệu năng / độ ổn định Paged.js (áp cả hợp đồng): chặn chờ font web 1,5s; thay `requestIdleCallback` lúc nạp thư viện bằng
  setTimeout(0) (phiếu 7 tờ 16,7s → 231ms); popup chia trong iframe riêng (`isolate`); gộp/huỷ lượt chia trùng.

## Không làm
- In danh sách (khổ ngang, tới 2.000 dòng) và trang in nhúng `src` — giữ như cũ.
- Sửa `fillReport` (vẫn chờ user quyết từ đợt trước).
