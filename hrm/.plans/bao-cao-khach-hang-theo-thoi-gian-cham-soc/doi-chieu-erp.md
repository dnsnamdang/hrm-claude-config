# Đối chiếu số ERP ↔ HRM — Báo cáo khách hàng theo thời gian chăm sóc

Ngày: 01/12/2026 · DB: local `erp_hrm_check` (HRM và "ERP" cùng 1 DB).

## Cách đối chiếu

ERP local trỏ DB production nên KHÔNG chạy 2 app trên cùng DB được. Thay vào đó: script chép **nguyên văn** SQL
(`getQuotationData`/`getContractData`: join rồi `GROUP BY customer_id, province_id, created_by`, cột `CASE WHEN MAX(created_at)
>= start AND <= 'Y-m-d'`) + bước `processIntervalTime` (mỗi khách giữ dòng `max_created_at` mới nhất, rơi khoảng nhỏ nhất) +
`filter` (phạm vi + bộ lọc) của `ERP/TanPhatDev/app/Services/Reports/CustomerCareIntervalReportService.php`, chạy trên DB
local; so từng tỉnh với `CustomerCareIntervalReportService::report($req, false)` của HRM (toàn bộ tỉnh, không phân trang).
So từng tỉnh: tổng khách · số chưa phát sinh · số khách mỗi cột khoảng. Script: scratchpad session (`cci-compare.php`, không lưu repo).

## Kết quả — 0 tỉnh lệch ở cả 4 bộ

| Bộ | Phạm vi người xem | Bộ lọc | Số tỉnh ERP/HRM | Tổng khách ERP/HRM | Chưa PS ERP/HRM | Tỉnh lệch |
|---|---|---|---|---|---|---|
| 1 | Tổng cty | Cty 1 · Báo giá | 39 / 39 | 6,955 / 6,955 | 0 / 0 | **0** |
| 2 | Tổng cty | Cty 1 · Hợp đồng | 38 / 38 | 3,178 / 3,178 | 0 / 0 | **0** |
| 3 | Phòng ban (NV #35, phòng 5, cty 1) | Báo giá | 34 / 34 | 1,332 / 1,332 | 0 / 0 | **0** |
| 4 | Phòng ban (NV #35, phòng 5, cty 1) | Hợp đồng | 31 / 31 | 721 / 721 | 0 / 0 | **0** |

Mốc cty 1: 2, 6, 9, 12, 24 tháng. Hai tỉnh đông khách nhất mỗi bộ (ERP = HRM, từng cột):

| Bộ | Tỉnh | Tổng | < 2 th | 2–6 | 6–9 | 9–12 | 12–24 (ERP ghi "> 24 tháng") |
|---|---|---|---|---|---|---|---|
| 1 | Hà Nội | 2,782 | 0 | 911 | 746 | 585 | 540 |
| 1 | Hải Phòng | 524 | 0 | 178 | 162 | 95 | 89 |
| 2 | Hà Nội | 1,348 | 0 | 425 | 380 | 255 | 288 |
| 2 | Hải Phòng | 201 | 0 | 79 | 51 | 26 | 45 |
| 3 | Hà Nội | 518 | 0 | 204 | 141 | 120 | 53 |
| 3 | Ninh Bình | 146 | 0 | 54 | 39 | 35 | 18 |
| 4 | Hà Nội | 269 | 0 | 93 | 62 | 64 | 50 |
| 4 | Ninh Bình | 89 | 0 | 28 | 24 | 22 | 15 |

## Giới hạn của lần đối chiếu

- DB local là bản chụp cũ: không có chứng từ trong 2 tháng gần nhất và không có khách "chưa phát sinh" ⇒ cột `< 2 tháng`,
  nhánh chưa phát sinh và lỗi ERP #2 (mất chứng từ lập hôm nay) KHÔNG được dữ liệu thật kiểm. Ba trường hợp này do feature
  test `tests/Feature/CustomerCareInterval` phủ (dữ liệu tự dựng, có chứng từ hôm nay / 5 năm trước).
- Lỗi ERP #3 (lệch cấu hình khi Tổng cty chọn công ty khác mốc) không xuất hiện ở bộ trên vì công ty xem = công ty lọc (cty 1);
  feature test phủ.
- Lệch được phép (design mục 6): nhãn cột cuối ("Từ 12 đến < 24 tháng" thay "> 24 tháng", cùng số); khách có chứng từ lập hôm nay.
