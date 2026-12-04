# Plan — Mã hoá dữ liệu chat + Bắt buộc cập nhật app

> Design tóm tắt: `design.md` · Spec đầy đủ: `docs/superpowers/specs/agent-chat/2026-12-02-ma-hoa-chat-bat-cap-nhat-app-design.md`
> Code chưa được phép. Mỗi phase phải hỏi riêng: repo · nhánh · file · migration · DB đích.

## Phase 0 — Thiết kế
- [x] Brainstorm + chốt phương án mã hoá, phạm vi, tìm kiếm, tệp (01–02/12)
- [x] Chốt chặn app cũ: toàn bộ API, HTTP 426 (02/12)
- [x] Chốt 6 câu mục F: meta, host, lệnh artisan, ACL CmcS3Helper, 302 presigned, mã hoá ngay đợt 1 (02/12)
- [x] Rà code: chỗ đọc/ghi body/url bằng SQL, tệp dùng chung, payload socket (02/12)
- [ ] Viết task chi tiết cho Phase 1–3 (file · test · cách kiểm · cách lùi)

## Phase 1 — Server đợt 1 (hrm-api + hrm-client) — chưa chia task
## Phase 2 — App bản N (TPE_APP) — chưa chia task
## Phase 3 — Ngày chuyển (bật chặn, mã hoá tin cũ, tệp cũ riêng tư) — chưa chia task

### Checkpoint — 2026-12-02
Vừa hoàn thành: chốt toàn bộ thiết kế + rà xong 3 chỗ chưa kiểm (B3 có 4 chỗ phải sửa; C4 không có luồng chép tệp, local 0 trùng; A2 socket không phải sửa).
Đang làm dở: chưa có — plan task Phase 1–3 chưa viết.
Bước tiếp theo: viết task chi tiết Phase 1–3 vào file này, rồi hỏi user cho phép code Phase 1 (nêu repo · nhánh · file · migration).
Blocked:
