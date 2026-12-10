# PXL — Tách Cần cung ứng thành phần Trong HĐ / Ngoài HĐ — Tóm tắt

> Người phụ trách: @khoipv · Bắt đầu: 10/12/2026
> Spec chi tiết: [docs/superpowers/specs/2026-12-10-pxl-tach-trong-ngoai-hd-design.md](../../docs/superpowers/specs/2026-12-10-pxl-tach-trong-ngoai-hd-design.md)

## Mục tiêu
Hàng trong HĐ có Cần cung ứng > SL còn lại HĐ (VD 11.000 / 10.000) → người lập phải tách rõ phần phục vụ HĐ (10.000)
và phần ngoài HĐ (1.000). Phần ngoài HĐ chỉ lấy từ Tồn kho / Chốt mua thêm. Tránh việc ĐNXK theo HĐ bán xuất lố
rồi `addContractExported` dồn phần dư vào dòng HĐ cuối (exported_qty > qty).

## Scope
- Phase 1 (xong): bảng hàng hóa màn PXL loại 1 "Cung ứng cho KH" + lưu ô mới ở BE.
- Phase 2 (chưa làm): luồng xuất kho / nhập kho cho phần ngoài HĐ, BE chặn vượt phần.

## Quyết định chính (user giao tự quyết 10/12/2026)
1. 2 nguồn mới chỉ loại 1: `oton` (Tồn kho – ngoài HĐ), `obuy` (Chốt mua thêm – ngoài HĐ), cùng 4 phương án như ton/buy
   (Xuất bán, Xuất khách gửi, Xuất trả gửi, Xuất cho KH vay). 8 cột `alloc_oton_*`, `alloc_obuy_*`.
2. Khối Ngoài HĐ chỉ hiện ở hàng trong HĐ, không đổi hàng, khi Cần cung ứng > SL còn lại HĐ (hoặc đã có số ngoài HĐ).
   Khối đổi hàng giữ cảnh báo vượt HĐ như cũ.
3. Trong HĐ = min(Cần cung ứng, SL còn lại HĐ); Ngoài HĐ = phần vượt. Cột "Phạm vi" gộp dòng theo phần, hiện "đã xử lý" khi lệch.
4. Luật chặn L4 (FE, như L1–L3: chặn khi Gửi, nháp vẫn lưu): Σ ô Trong HĐ ≤ SL còn lại HĐ; Σ ô Ngoài HĐ ≤ phần ngoài HĐ.
   Cảnh báo "vượt SL còn lại HĐ" cho hàng không đổi bỏ (đã tách), thay bằng note giải thích.
5. Tồn kho ngoài HĐ dùng chung SL xuất được với dòng tồn kho phần HĐ (trừ dần). Mua ngoài HĐ cộng vào `alloc_mua` (nhu cầu mua).
6. ĐNXK (đọc `alloc_ton_ban + alloc_buy_ban`) tự không lấy phần ngoài HĐ; tab tổng hợp "Đề nghị xuất kho" cũng chỉ tính phần HĐ.

## Còn hở (Phase 2)
- Chưa có luồng xuất phần ngoài HĐ.
- Hàng mua ngoài HĐ nhập kho vẫn mang mục đích "Giữ cho KH (HĐ)" vì nhu cầu mua chỉ đọc `alloc_mua`.
- BE chưa chặn L4 (chỉ FE).
