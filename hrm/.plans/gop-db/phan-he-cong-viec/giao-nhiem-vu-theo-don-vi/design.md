# Giao Nhiệm vụ theo đơn vị + cấu hình nhóm "giao cho người ngoài nhóm"

Phụ trách: @namdangit · Trạng thái: SPEC CHỜ DUYỆT (22/11/2026) · Spec: `docs/superpowers/specs/gop-db/2026-11-22-giao-nhiem-vu-theo-don-vi-design.md`
Nền: đợt Vấn đề `../giao-viec-theo-don-vi/` (nhánh `gop_db-giao-viec-theo-don-vi`, chưa push).

- Nhiệm vụ cụ thể giao về Phòng ban / Bộ phận ⇒ trạng thái mới **Chờ phân công**; không có duyệt triển khai; phân công ⇒ Chờ bắt đầu.
- Nhiệm vụ chung / việc con vẫn đích danh. Người làm từ chối (việc đơn vị) ⇒ về Chờ phân công.
- Đổi người / chuyển người khác / thu hồi theo luật Vấn đề; sửa lỗi đổi người không báo người cũ.
- Nhóm: công tắc "Cho phép giao Nhiệm vụ / Vấn đề cho người ngoài nhóm" (mặc định tắt, nhóm cũ tắt ⇒ Vấn đề trong nhóm bị siết; tắt khi còn việc người ngoài thì giữ việc cũ).
- Nhánh mới tách từ nhánh Vấn đề; BE + web + app cùng đợt.

## Báo người dùng trước deploy (Task 15 — số liệu prod TPE 22/11/2026, chỉ đọc)
- Vấn đề đang mở giao cho **người ngoài nhóm**: 1 nhóm · 1 vấn đề — giữ nguyên (T5/T6), từ nay đổi người phải là thành viên trừ khi bật công tắc.
- Vấn đề đang mở giao về **phòng ban / bộ phận** trong nhóm: 4 nhóm · 13 vấn đề — giữ luật đơn vị (B), không bị siết.
- Tổng vấn đề đang mở trong nhóm: 6 nhóm · 32 vấn đề.

## Trạng thái (22/11/2026)
ĐÃ DEPLOY prod TPE cùng đợt Vấn đề: api 7b9fb274c · client 2fcd5c5a5 · app develop a00b34f (chưa build store). Quyết định bổ sung D1 (nhãn "Đã giao"/"Chờ tôi phân công"), D2 (nhắc sắp đến hạn), D3 (bàn giao giữ ngoại lệ), D4 (số liệu prod) — xem spec §3.
