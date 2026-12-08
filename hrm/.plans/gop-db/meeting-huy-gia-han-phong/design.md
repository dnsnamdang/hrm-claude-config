# Đăng ký phòng họp — Hủy + Gia hạn — @khoipv

Nhánh `gop_db` (hrm-api + hrm-client). Yêu cầu khách 07/12/2026. Spec đầy đủ:
`docs/superpowers/specs/gop-db/2026-12-07-meeting-huy-gia-han-phong-design.md`

## Mục tiêu
1. **Hủy phiếu**: thêm nút ở cột Hành động + popup Sửa (BE đã có, chỉ FE). Đè quyết định 19/09 "Hủy chỉ ở popup Xem".
2. **Gia hạn**: kéo dài `end_at` của chính phiếu khi đang diễn ra; luật như đăng ký mới.

## Quyết định (user chốt 07/12)
- Gia hạn có kiểm trùng phòng, kéo dài chính phiếu đó.
- Phòng trống → gia hạn luôn, **không cần duyệt** (kể cả phòng cần duyệt).
- Vướng phiếu Đã duyệt hoặc Chờ duyệt của người khác → chặn, báo lỗi (cách 3). Không gửi duyệt, không gạt ai.
- ⇒ Không migration, không Trung tâm phê duyệt, không sửa job.

## Cách đã cân nhắc (gia hạn)
- Lưu yêu cầu chờ duyệt trên phiếu (cột `extend_*`) — user từng chọn, bỏ khi chốt "phòng trống thì không cần duyệt".
- Bảng phiếu gia hạn riêng — nặng, bỏ.
- Vướng phiếu Chờ duyệt: (1) gia hạn luôn + tự từ chối phiếu chờ — gạt người khác; (2) gửi quản lý duyệt — nặng cho ca hiếm; **(3) chặn — chọn**.

## Quyết định của Claude (user có thể sửa)
- Gia hạn chỉ khi Đã duyệt, `source = 1`, đang trong giờ (start ≤ now < end), người đặt/chủ trì; không cần đã check-in.
- Qua nửa đêm xử lý như đăng ký mới (phiếu qua đêm bỏ kiểm giờ cửa, chặn 72 giờ).
- Tách hàm con từ `validateBookingRules()` (chờ user đồng ý — hàm dùng chung).
