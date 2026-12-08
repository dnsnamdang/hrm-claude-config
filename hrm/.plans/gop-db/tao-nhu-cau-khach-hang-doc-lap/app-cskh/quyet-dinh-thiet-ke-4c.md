# Quyết định thiết kế — Đợt 4c Báo giá nhanh

- **Q1 (user chốt 07/12/2026, pa 1):** CS-26 KHOÁ ô Đơn giá (🔒 như ô VAT) + dòng gợi ý "Đơn giá theo bảng giá", giống web. Muốn bán thấp hơn thì nhập Giảm giá. Không sửa hrm-api. Căn cứ: `QuotationService::saveDirectProduct` + `enforceErpProductPrice` lấy giá hàng ERP theo bảng giá, bỏ qua giá client gửi. **Việc còn: sửa Pen CS-26 TPE ZWQWt + Toyota a4NJs.**
- **Q2 (ĐÃ HỎI 07/12, user CHƯA trả lời — tạm dừng):** không có quyền `presale.giam_gia_bao_gia.create` ⇒ pa 1 (đề xuất) ẩn ô Giảm giá, chỉ hiện dạng 🔒 khi dòng đã có giảm giá; pa 2 luôn hiện dạng 🔒. BE `assertCanChangeDiscount` trả 403 khi tổng giảm giá đổi (gồm cả thêm/xoá dòng đang có giảm giá).
- **Q3: chưa hỏi.**
