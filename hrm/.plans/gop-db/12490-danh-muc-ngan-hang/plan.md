# #12490 — [ERP => HRM] Danh mục ngân hàng (popup Tạo/Sửa) — @khoipv
Redmine http://quanly.dnsmedia.vn/issues/12490 · màn `/human/banks`

Yêu cầu (nguyên văn): bấm lưu cho hiện hết thông báo lỗi; ô nhập có ký tự thì cho × vào; nút tải ảnh cho vào trong khung; popup tra cứu thêm phân trang.

## Phase 1 — Fix (08/12/2026)
- [x] Lỗi nhỏ giọt: `BankModel.vue` bỏ `required` FE ở ô Tên (FE chặn trước → Mã / Tên viết tắt chỉ hiện sau lần bấm 2); để BE `CreateBankRequest` trả 422 đủ 3 ô một lần (skill form-validate §1). Gắn `:invalid` viền đỏ cho mọi ô
- [x] Nút ×: thêm prop `clearable` (mặc định tắt) vào `components/V2BaseInput.vue` — user đồng ý sửa component chung 08/12; bật cho 6 ô nhập của popup (kể cả ô Gợi ý). Ô disabled / readonly không hiện ×
- [x] Logo: nút "Tải ảnh lên" vào giữa khung nét đứt; có ảnh thì nút Đổi ảnh / Xóa ảnh nhỏ ở góc trên phải khung; chữ "Chưa có logo" (chế độ Xem) đổi màu xám (text-muted đang ra đỏ)
- [x] Popup Tra cứu (`BankSearch.vue`): phân trang FE bằng `V2BasePagination` (10/20/50/100, mặc định 10), STT liên tục theo trang, đổi từ khoá về trang 1

### Checkpoint — 2026-12-08
Vừa hoàn thành: 4 điểm #12490. Compile template + babel 3 file OK; kiểm rule BE với form trống → trả đủ name/code/short_name một lần.
Đang làm dở: —
Bước tiếp theo: user mở trình duyệt kiểm (Ctrl+Shift+R) — chưa xem giao diện thật; commit khi user yêu cầu.
Blocked:
