# PROD — Hồ sơ trình duyệt GP dự án HN-DATD.UD.0074.2026.DA016 không đính kèm BOM list — @cuong61n

User báo: tạo hồ sơ trình duyệt giải pháp của dự án `HN-DATD.UD.0074.2026.DA016` (GP50, "[283] VF_RFQ_NMHT_1200439628_Hệ cẩu trục 2 tấn") thì hệ thống không đính kèm BOM list (popup hiện cảnh báo vàng "Chưa có BOM tổng hợp ở trạng thái Hoàn thành cho version giải pháp này").

## Ngày 11/12/2026 (@cuong61n)
- [x] 11/12/2026 — Điều tra trên DB prod `hrm_erp_gop` (chỉ đọc) + code nhánh `gop_db`. Kết luận: **không phải lỗi code, do BOM gắn với version cũ**.
  - Dòng thời gian GP50 (dự án 681, kiểu Tự triển khai): 09:42 tạo GP version 1 (id 51) → 09:49 gửi + tự duyệt hồ sơ `HS.TD...GP50.1` (id 27, lúc này chưa có BOM nên hồ sơ cũng không gắn BOM) → 09:57 lập `BOM-2026-00045` loại Tổng hợp, Hoàn thành, gắn **version 1** → 10:11 tạo version 2 (id 52, "Hệ cẩu trục 2 tấn final version") ⇒ hồ sơ 27 chuyển Hết hiệu lực.
  - Hồ sơ mới thuộc version 2; BE `SolutionService` (đoạn auto-pick BOM khi lưu hồ sơ) và FE `SolutionApprovalModal.vue::loadPreviewBom` chỉ lấy BOM Tổng hợp Hoàn thành **đúng `solution_version_id` hiện tại** ⇒ version 52 không có BOM nào ⇒ không gắn. `createNewVersion()` không chuyển/sao BOM sang version mới.
  - Đã kiểm: `bom_lists` của dự án/GP chỉ có 1 dòng id 45 (`solution_version_id=51`); `review_profile_bom_lists` không có dòng nào cho BOM 45 / hồ sơ 27.
  - Trạng thái: đã báo user, chờ chốt hướng xử lý (lập BOM mới cho version 2 / sửa dữ liệu chuyển BOM 45 sang version 52 / đổi nghiệp vụ tạo version mới mang theo BOM).
