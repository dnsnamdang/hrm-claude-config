# Video HDSD — Xuất hàng từ Hợp đồng bán (HRM) — chốt 07/12/2026

**Người xem:** kinh doanh đã lập HĐ, cần xuất hàng. Lời dẫn luôn từ phía họ: tôi làm gì, gửi xong phiếu đi đâu, ai đang giữ, tôi xem ở đâu.
**Quay:** hrm-crm (dev), lưu thật, tài khoản namdangit (NV 13). Bộ quay + giọng đọc của `../video/`.
**Không làm:** quay lại phần lập HĐ (đã có video 27/11); hướng dẫn chi tiết nghiệp vụ kho / kế toán (chỉ quay lướt để KD hiểu phiếu đi đâu).

## Cách làm đã cân nhắc
1. Một video theo hành trình phiếu của KD, bước kho / kế toán quay lướt — **CHỌN** (user 07/12: đúng ngữ cảnh KD, cần biết phiếu đi đâu sau khi gửi).
2. Tách video theo vai trò (KD / kho / kế toán) — KD không thấy trọn đường đi.
3. Chỉ sơ đồ + ảnh — không thấy thao tác thật.

## Chương
1. Điều kiện xuất: HĐ Có hiệu lực / Đang thực hiện, đúng người lập, còn SL. Bảng tóm tắt lý do HĐ phải lên BGĐ (lúc duyệt HĐ, gồm công nợ).
2. Gửi xong phiếu đi đâu: sơ đồ đủ mốc → kế toán kho; thiếu ngày mốc → TP → BGĐ → kế toán kho. YCXH → ĐNXK → PXK → PXH.
3. Xuất sản xuất hàng con (loại 20) đợt 1: 3 con A + 2 con B.
4. Máy tự nhập + xuất bán 2 bộ cha, dư 1 A; bút toán 1541/1561 → 155/1541 → 632/155 + doanh thu. Đợt 2 xuất nốt ⇒ đủ 5 bộ.
5. Xuất bán hàng cha có sẵn (loại 21), giá vốn 632/1561.
6. Ca thiếu mốc: TP → BGĐ duyệt (HĐ 5), rồi nhập ngày mốc.
7. Quản lý hàng đã xuất ở tab Xuất hàng: thẻ trạng thái, cột SL, bấm số xem phiếu, trả lại, dòng thời gian.

## Dữ liệu ghi lên DB hrm_crm (user giao 07/12 "bạn tự làm")
- Kho lắp ráp HĐ: CHỈ công ty TPE. · HĐ 7: phiếu thật. · HĐ 5: mốc = 2, bỏ ngày kết thúc. · NV 13: tạm quyền BGĐ duyệt HĐ, thủ kho Liên Ninh nếu cần — quay xong gỡ.

## Bổ sung 07/12 (user)
8. Ghi chú: HĐ có phụ lục thì SL được xuất cộng / trừ thế nào (phụ lục bổ sung, phụ lục giảm) — theo code, không theo tài liệu.
   - **Phụ lục bổ sung (cộng):** KHÔNG cộng vào dòng HĐ gốc. Có hiệu lực (và HĐ gốc còn xuất được) ⇒ xuất trên chính phụ lục, SL theo dòng phụ lục; tab Xuất hàng HĐ gốc hiện thành nhóm "Phụ lục bổ sung". Mốc thực hiện xét theo HĐ gốc.
   - **Phụ lục giảm (trừ):** chỉ chọn hàng cha. Chỉ trừ khi Có hiệu lực: SL sau giảm = SL HĐ − SL giảm; Còn lại = SL sau giảm − đã yêu cầu − số bộ con đã chiếm. Hàng con co theo định mức. Không giảm được phần đã yêu cầu / đã xuất. Phụ lục giảm không xuất hàng.
   - Đang chờ duyệt: chưa cộng, chưa trừ (phụ lục giảm đang mở chỉ giữ chỗ với phụ lục giảm khác); lúc có hiệu lực kiểm lại giới hạn.
   - Trình bày bằng bảng ví dụ số (dev chưa có phụ lục nào, không tạo).
