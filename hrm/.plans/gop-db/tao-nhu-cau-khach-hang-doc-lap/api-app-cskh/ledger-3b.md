# SDD ledger — plan: /Users/dnsnamdang/Documents/DNSMEDIA/websites/ERP-HRM/HRM/.plans/gop-db/tao-nhu-cau-khach-hang-doc-lap/api-app-cskh/plan-3b.md
BASE api: 048935765
Pre-flight: T0→T1 (cột) · T1→T2 (vehicle_brand_id) · T1→T4 (form_variant, vehicle_brand_* ở chi tiết) — không xung đột.
Task 0: complete (migration 2026_12_08_000001 chạy lẻ db_gop_6_11)
Task 1–2: complete (commit gộp vì cùng QuotationService; tests: QuotationVehicleBrandTest 7/7; QuotationActionFlags 11, TempProductGate 11, PriceTypeName 1, QuotationDemandScope 5, ProjectQuotationLink 8 passed)
Task 1: Ruling: lỗi chọn loại xe đã khoá trả 422 dạng 1 câu (khuôn lỗi Nhóm ngành của controller báo giá), không theo từng ô.
Task 1: Ruling: bỏ ca test preview-submit (cùng assertSubmittable) — chỉ test thẳng assertSubmittable 2 cổng.
Task 2: pre-existing: QuotationIndustryScopeTest cần DB rehearsal (báo giá 551); QuotationDefinitionTest thiếu bảng approval_inbox_items trên db_gop_6_11 — không do đợt này.
Task 3: complete (QuickQuotationContractTest 4/4 — test hợp đồng hành vi có sẵn, không sửa code; submit thật không test vì thiếu bảng approval_inbox_items local)
Task 4: complete (client commit; e2e quotation-vehicle-brand 4/4 trên cổng Toyota thật; spec báo giá cũ: dong-nhat, unit-select, unit-select-nocost, customer-demand-quotation hỏng y hệt khi chạy trên code TRƯỚC thay đổi ⇒ có sẵn)
Task 4: Ruling: màu lỗi Loại xe = class .text-small-error sẵn có của form (rgb 255,0,0, giống lỗi Nhóm ngành), không dùng #dc3545.
Task 4: Ruling: server PHP dựng sẵn phải chạy PHP_CLI_SERVER_WORKERS=4, 1 worker làm danh mục tải chậm (môi trường test, không phải lỗi code).
Final review: subagent (fable) — 1 Critical, 3 Important.
Final: fixed I2 copy() bỏ Loại xe — test_copy_keeps_vehicle_brand RED→GREEN (BE 9/9)
Final: fixed minor-1 tự lấy loại xe đã khoá từ nhu cầu — test_store_does_not_fill_locked_brand_from_demand RED→GREEN
Final: C1 / I1 / I3 (web) ĐÃ SỬA, CHƯA KIỂM: e2e V5/V6/V7 viết xong, chưa chạy (máy quá tải 06/12, user chọn tắt server). Chưa commit.
Final: fixed minor-2 dấu * Loại xe chỉ khi không dự án (chưa kiểm e2e)
Final: minor (deferred): lịch sử báo giá chưa ghi thay đổi Loại xe (QuotationHistoryService chỉ snapshot Nhóm ngành)
Final: minor (deferred): update trả lỗi loại xe khoá 1 câu (khuôn controller) nên formError.vehicle_brand_id không có khi Sửa
Final: minor (deferred): FE coi "khoá" theo việc vắng trong getAll; getAll lỗi ⇒ mọi loại xe hiện khoá
Final: fixed C1 — e2e V5 RED (code cũ: Loại xe = 0) → GREEN; I1 — V6 RED (giữ 1300, cần 1304) → GREEN; I3 — V7 (thêm làm chậm form-options 5s để lộ thế đua) RED (0) → GREEN; suite e2e 7/7, PHPUnit QuotationVehicleBrandTest 9/9 (06/12)
Final: fixed I2 copy() giữ Loại xe + minor-1 không tự lấy loại khoá — test_copy_keeps_vehicle_brand, test_store_does_not_fill_locked_brand_from_demand
Final: commits api aca21d21a · client 36fab25cf
