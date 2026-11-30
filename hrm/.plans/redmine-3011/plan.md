# Redmine 30/11/2026 — vé Mới + Phản hồi giao Trần Cư (13 vé) — plan

Nguồn: dự án fix-bug-dao-tao-danh-gia. Ảnh + mô tả + trao đổi: scratchpad phiên 38983c55 `rm/t3011/<vé>/` (info.txt, page.html, ảnh).

## Cụm A — BC thưởng theo hợp đồng `/sale/bonus-contract-report` (Phản hồi)
- [x] #12206 bug 3 phân trang như `/sale/bonus-business-employee`; thu nhỏ cột, bỏ 2 thanh cuộn ngang
- [x] #12207 bug 3 sort tăng → giảm → mặc định chưa đúng; bug 4 In lỗi
- [x] #12208 xuất Excel lỗi (ảnh 16611)

## Cụm B — BC tổng hợp bán hàng `/finance/sale-summary-report` (Phản hồi)
- [x] #12209 lọc năm nay → bấm số thống kê báo "không tải được phiếu"

## Cụm C — BC công nợ KH quá hạn + Cảnh báo công nợ đến hạn
- [x] #12327 (Phản hồi) thêm hàng như ảnh 16616 theo mẫu compare-contract-by-province-report; In/Excel có banner ảnh cty đầu báo cáo
- [x] #12343 Làm mới chưa xoá hết bộ lọc; Excel/In thêm banner ảnh header
- [x] #12340 `/sale/customer-debt-due-warning` UI theo mẫu chuẩn; gắn link vào các số thống kê

## Cụm D — QT thưởng năng suất quý `/finance/bill-productivity-settlement-quarters`
- [x] #12344 nút Lưu → Lưu nháp; Lưu nháp + Lưu và tiếp tục chỉ validate Năm + phòng ban; khoảng cách nút
- [x] #12345 chi tiết: tag TP nhỏ hơn; '-' → trống; tooltip cách tính các cột tính toán; màu bảng popup giống bảng ngoài; ẩn phần người duyệt

## Cụm E — Phiếu YC hãng bảo hành tạo mới (Phản hồi)
- [x] #12300 css lại (ảnh 16620); bấm Lưu nháp lỗi (ảnh 16622)

## Cụm F — YC hạch toán dịch vụ HDDV (Phản hồi)
- [x] #12089 thu nhỏ popup (ảnh 16627)

## Cụm G — Báo cáo khác
- [x] #12348 `/sale/sales-income-summary` (chỉ có ảnh 16633)
- [x] #12349 `/assign/report/customer-registers`: tìm nhanh bỏ số báo giá; sort cột KH đăng ký + số báo giá; lọc KH gõ 2 ký tự; màu công ty như tiêu đề

## Sau code
- [x] Kiểm local Playwright từng cụm
- [x] User duyệt → commit tách vé → push develop → Redmine "Code xong chờ test"

### Checkpoint — 2026-11-30
Vừa hoàn thành: commit tách vé + push develop.
- hrm-api: #12349 #12300 #12344 (kèm migration nới NULL 3 cột ngày — CHƯA chạy migrate) #12208 #12327 #12209 → origin/develop 7aebb40e3
- hrm-client: #12209 #12349 #12344+#12345 #12089 #12300 #12206+#12207 #12327+#12343+#12340 #12348 → origin/develop 20bc7c687
Redmine: cả 13 vé → Code xong chờ test (#12344 ghi chú migrate, #12208 ghi chú quyền cache).
Bước tiếp theo: dev chạy `php artisan migrate` cho #12344; #12208 cần quyền ghi cache trên server.
Còn tồn: #12206 ở 1200px vẫn tràn ngang; ERP có thể dính lỗi giống #12300 (chưa sửa).

### Checkpoint — 2026-11-30 (vòng 2)
- #12209 dev 502 (OOM 128M) → snapshot theo cột: hrm-api 35e721aad đã push develop. Còn tồn: Xuất Excel kỳ Năm vẫn OOM ở 128M (chờ user quyết hướng export-rows + FE dựng file).
- #12206 hết tràn ngang 1200px: hrm-client 6d55d6239 đã push develop.
- Chưa comment Redmine vòng 2.

### Checkpoint — 2026-11-30 (vòng 3 — wrap up cuối ngày)
Vừa hoàn thành:
- #12209 nút "Xuất Excel danh sách" popup mọi mặt hàng (kỳ Năm 36.200 dòng OOM 128M): BE trả dữ liệu theo trang qua `GET .../all-items/export-rows` (5.000 dòng/lượt), FE tự dựng file + hiện tiến độ trên nút; bỏ đường `/all-items/export` cũ ở cả 2 màn. Kiểm local 128M: ~27s, đủ 36.200 dòng, tổng khớp popup; lọc "ENEO" 6.431 dòng; lọc rỗng → "Không có dữ liệu". Push develop: hrm-api `5f9a4a7b7`, hrm-client `04a559cb7`.
- Migration #12344 (nới NULL 3 cột ngày `bill_productivity_settlement_quarters`) đã chạy ở DB LOCAL `erp_hrm_check` (user cho phép 11:35), 19 phiếu cũ nguyên. Dev/prod CHƯA chạy — bảng dùng chung ERP.
- User chốt: KHÔNG comment Redmine vòng 2/3 (#12206, #12209).
Đang làm dở: —
Bước tiếp theo: khi deploy #12344 ở đâu phải chạy migration ở đó; kiểm #12209/#12206 trên dev-hrm sau deploy; ERP có thể dính lỗi Lưu nháp giống #12300 (chưa sửa).
Blocked:
