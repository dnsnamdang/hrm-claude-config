# Sửa Phân ca báo "tên đã tồn tại" dù không đổi tên — @cuong61n

## Phase 1 — Điều tra (07/12)
- [x] 07/12 Điều tra lỗi PROD: sửa Phân ca id 56 ("Ca hành chính văn phòng", cty 9 ETEK GREEN) báo tên trùng dù không đổi tên.
  - Nghiệp vụ: tên phân ca đang bị kiểm trùng trên TOÀN hệ thống, không theo công ty → công ty ETEKPOWER (id 10) có phân ca cùng tên (id 66) nên ETEK GREEN không lưu được.
  - Kỹ thuật: `CreateWorkShiftDetailRequest` rule `Rule::unique('shift_details','name')->ignore($id)` không lọc `company_id`. FE gửi đủ `id` (bỏ qua chính nó đúng), trùng là với bản ghi cty khác. Dữ liệu trùng sinh ra do gộp DB (mỗi cty trước có DB riêng, tạo 11/2024).
  - Đã kiểm: query DB `hrm_erp_gop` PROD — 3 cặp trùng tên khác cty: "Ca hành chính văn phòng" (56:9, 66:10), "Ca kinh doanh" (57:9, 67:10), "Tạp vụ/TẠP VỤ" (59:9, 71:11). 3 phân ca này hiện không sửa được.
  - Cùng kiểu: `CreateWorkShiftRequest` (Danh mục ca) unique `name`/`code` toàn hệ thống — PROD đang có 1 cặp "Ca trực lễ" (99:cty11, 59:cty1).
- [x] 07/12 Sửa: tên phân ca, tên + mã ca chỉ kiểm trùng TRONG CÙNG CÔNG TY (sửa → cty của bản ghi; tạo mới → cty đang thao tác). Trùng tên trong cùng cty vẫn bị chặn như cũ.
  - Kỹ thuật: `CreateWorkShiftDetailRequest` + `CreateWorkShiftRequest` thêm `->where('company_id', $companyId)` vào `Rule::unique` (`$companyId` = `company_id` của bản ghi đang sửa, không có thì `CurrentCompany::id()`).
  - Đã kiểm trên PROD (chạy Validator bằng script PHP, chỉ đọc): 6 phân ca 56/57/59/66/67/71 khi sửa không còn báo trùng; tạo mới cùng tên trong cùng cty vẫn báo trùng.
  - Trạng thái: đã push `gop_db` commit `974d8ec49` (nhánh `fix/phan-ca-trung-ten-theo-cong-ty`), đã deploy PROD 07/12 bằng `~/build_tpe.sh`.
