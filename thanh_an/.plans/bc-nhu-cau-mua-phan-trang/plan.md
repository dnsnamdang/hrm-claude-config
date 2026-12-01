# Plan — Báo cáo tổng hợp nhu cầu mua: thêm phân trang

**Người phụ trách:** @khoipv · **Bắt đầu:** 01/12/2026
**Màn:** `/supply/reports/purchase-demand` (`pages/supply/reports/purchase-demand/index.vue`)
**Feature gốc:** [.plans/bc-nhu-cau-mua-theo-demo/plan.md](../bc-nhu-cau-mua-theo-demo/plan.md)

## Yêu cầu
User: "bổ sung phân trang, không sau sẽ có nhiều data quá".

## Quyết định
- Phân trang theo **mã hàng** (1 khối gộp nhiều dòng PXL = 1 bản ghi), không cắt giữa khối.
- BE vẫn phải tính hết (lọc "còn cần mua", NCC, HĐ mua đều tính ở PHP sau khi gộp) → cắt trang SAU khi sắp xếp + tính KPI. KPI = toàn bộ tập lọc, không theo trang.
- KHÔNG sửa `SupplyReportService::purchaseDemand()` (hàm dùng chung với 2 popup chọn hàng HĐ mua / đơn mua) → thêm hàm bọc `purchaseDemandPaged()`.
- API chỉ phân trang khi có `per_page`; không truyền → trả đủ như cũ (Xuất Excel dùng cách này).
- FE: `V2BasePagination` dưới bảng, mặc định 20 mã/trang, chọn 10/20/50/100. STT nối tiếp theo trang.
- Tick chọn mã GIỮ khi chuyển trang (lưu cả dòng), đổi bộ lọc / tìm kiếm → xóa tick + về trang 1. Ô tick đầu bảng = chọn/bỏ cả trang hiện tại.
- Xuất Excel: gọi lại API không phân trang → xuất toàn bộ theo bộ lọc.

## Phase 1 — BE
- [x] 1.1 `SupplyReportService::purchaseDemandPaged($filters, $page, $perPage)` — cắt `rows`, trả thêm `meta` {current_page, per_page, total, last_page}
- [x] 1.2 `SupplyReportController::purchaseDemand` — có `per_page` thì gọi bản phân trang (giới hạn per_page ≤ 200)

## Phase 2 — FE
- [x] 2.1 state `pagination`, gửi `page` / `per_page`, đọc `meta`
- [x] 2.2 `V2BasePagination` dưới bảng; đổi trang / số dòng → tải lại
- [x] 2.3 STT nối tiếp; tick chọn giữ qua trang (`pickedRows`), nút Lập HĐ mua / Lập đơn mua lấy từ `pickedRows`
- [x] 2.4 Đổi bộ lọc / tìm / xóa lọc → về trang 1 + xóa tick
- [x] 2.5 Xuất Excel gọi API không phân trang

## Phase 3 — Kiểm tra
- [x] 3.1 `php -l` + gọi thử service (tổng các trang = bản không phân trang)
- [x] 3.2 Compile FE (vue-template-compiler + babel parse) — chưa build client, chưa test trình duyệt

Ghi chú kiểm tra (01/12/2026):
- DB local: mặc định 44 mã, `per_page=7` → 7 trang; ghép các trang = đúng thứ tự bản không phân trang; KPI y hệt. Lọc "Đã mua đủ": 17 mã / 3 trang, khớp.
- `page=999` → BE kẹp về trang cuối (7, còn 2 mã).
- 2 popup chọn hàng HĐ mua / đơn mua gọi thẳng `purchaseDemand()` ở controller của chúng → không đổi hành vi.

### Checkpoint — 01/12/2026
Vừa hoàn thành: BE `purchaseDemandPaged()` + controller nhận `page`/`per_page`; FE phân trang (V2BasePagination, 20 mã/trang), STT nối tiếp, tick giữ qua trang, Excel xuất toàn bộ theo bộ lọc
Đang làm dở: —
Bước tiếp theo: user test tay trên trình duyệt (đổi trang, đổi số dòng/trang, tick ở 2 trang rồi Lập HĐ mua / Lập đơn mua, Xuất Excel); deploy API + client cùng lúc (không migration)
Blocked:
