# Báo giá / Hợp đồng nguyên tắc HRM — Tóm tắt

> Phụ trách: @dnsnamdang · Nhánh code: tách từ `origin/gop_db` (chưa tạo) · Module `Assign`
> Spec đầy đủ: `HRM/docs/superpowers/specs/gop-db/2026-12-03-hop-dong-nguyen-tac-design.md`
> Trạng thái 03/12/2026: Đợt 1 CODE XONG trên nhánh gop_db-hop-dong-nguyen-tac (chưa push) — xem checkpoint cuối plan.md.

## Mục tiêu
Thay ERP ở luồng nguyên tắc (778 HĐNT · 6.311 đơn hàng NT trên ERP). Làm trọn 5 chứng từ ở HRM:
Báo giá NT → HĐNT → PLBS HĐNT → Đơn hàng NT → PL giảm đơn, nối vào xuất hàng / KM / thu tiền đã có.

## Quyết định lớn (user chốt 03/12)
- Chuyển đổi: **chạy song song**. Go-live ⇒ ERP chặn lập HĐNT / PLBS mới; HĐNT cũ vẫn lập đơn ở ERP tới khi hết hạn/đóng.
  Không chép dữ liệu. HĐNT HRM có hiệu lực ⇒ HĐNT ERP cùng khách + loại giá hết hiệu lực.
- Báo giá NT: loại mới ở màn Báo giá HRM, đi luồng TP → BGĐ → Trúng thầu.
- HĐNT + PLBS HĐNT: luồng HĐ bán HRM (TP → Pháp chế → BGĐ → KH ký → Có hiệu lực) + giá điều chỉnh,
  hạn đến ngày, gia hạn có duyệt, 1 HĐNT hiệu lực / khách + loại giá.
- Đơn hàng NT: phòng cài tự duyệt ⇒ người lập tự duyệt; không thì TP duyệt; sửa mẫu in ⇒ thêm Pháp chế;
  **không bao giờ lên BGĐ**. Có tab Mẫu in.
- Dựng: **chung bảng `hrm_contracts`**, thêm type 4 HĐNT · 5 PLBS HĐNT · 6 ĐHNT · 7 PLG ĐHNT (tiền lệ Phase 40),
  kèm bảng kiểm ~149 nơi đọc `hrm_contracts`.

## Ngoài phạm vi
ZTEC / nha khoa · luồng HĐNT cũ bảng `contracts` type 3 · chép dữ liệu ERP · giới hạn SL đơn theo HĐNT.

## Chốt thêm sau lượt rà (03/12) — chi tiết ở spec mục 8
HĐNT có giá điều chỉnh ⇒ luôn BGĐ (như ERP) · cờ tự duyệt dùng chung cột ERP (0 = tự duyệt) · gia hạn 1 bước, từ chối
về trạng thái cũ · ĐHNT đã xuất dở vẫn sống khi HĐNT hết hiệu lực · HĐNT hiệu lực từ ngày KH ký, ĐHNT từ ngày duyệt.

## Chốt thêm khi code Đợt 1 (user 03/12)
- Luật 1 HĐNT hiệu lực / khách + loại giá **chỉ xét trong cùng công ty** (khác ERP — ERP xét mọi công ty).
- Mockup báo giá NT chốt (`mockup-bao-gia-nt.html`); ô Khách hàng 1 dòng (V2BasePickerInput + ⓘ) áp cho **mọi báo giá không dự án**, kể cả báo giá thường.
- (04/12) Quyền xem HĐNT dùng chung "Xem hợp đồng dự án TKT"; HĐNT **được Thanh lý**; HĐNT ERP status 11 (gia hạn chờ duyệt) **giữ nguyên** khi HĐNT HRM mới hiệu lực; BG NT nháp khi giá niêm yết đổi ⇒ **chặn, yêu cầu sửa**; HĐNT **đưa vào Trung tâm phê duyệt ngay Đợt 1**; commit được, merge/push chờ user yêu cầu.
- (04/12) Trung tâm phê duyệt: dòng HĐNT giữ nhãn chung "Hợp đồng bán hàng" (phân biệt bằng mã HĐNT_ + [HDNT]).
- (04/12) Đợt 2 PLBS HĐNT — user chốt "toàn bộ theo đề xuất": BG NT của PLBS cùng loại giá HĐNT (lệch ⇒ 422); HĐNT Gia hạn chờ duyệt ⇒ chặn lập/ký PLBS; duyệt gia hạn HĐNT đã Hết hiệu lực ⇒ PLBS bị kéo hết hiệu lực sống lại; mẫu in mặc định PLBS = mẫu "Phụ lục hợp đồng nguyên tắc…" tra theo tên; điều khoản TT chép từ HĐNT chỉ đọc; thanh lý HĐNT ⇒ PLBS Có hiệu lực giữ nguyên; sổ giá "PLBS sau cùng thắng" theo mốc Có hiệu lực (customer_signed_at); chờ duyệt + TT phê duyệt gồm PLBS HĐNT; tiếp nhánh gop_db-hop-dong-nguyen-tac, subagent-driven.
- (04/12) Mockup PLBS HĐNT chốt (mockup-plbs-hdnt.html); giữ cột Giá trị phụ lục.
- (04/12) "Dưới giá net" PLBS HĐNT dùng ĐMGG HIỆN HÀNH lúc duyệt (như ERP); sửa luôn lỗi tab Bản in màn Duyệt PLBS HĐ bán (422) trên nhánh này; sau đó dừng để user xem, chưa viết Đợt 3.
