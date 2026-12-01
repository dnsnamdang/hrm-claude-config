# Sơ đồ luồng cho người dùng cuối — tóm tắt

Phụ trách: @dnsnamdang (làm cùng Claude) · Bắt đầu 24/11/2026 · KHÔNG phải feature code (không đụng hrm-api / hrm-client).

## Mục tiêu
Nghiên cứu luồng nghiệp vụ trong code ERP/HRM rồi xuất sơ đồ chia làn theo vai trò, gửi người dùng cuối
(NV kinh doanh, kế toán, BGĐ). Đúng như code đang chạy trên origin, gọi bằng đúng chữ trên giao diện.

## Công cụ (đã chốt 24/11)
- Skill cá nhân `~/.claude/skills/so-do-luong-nguoi-dung/` (SKILL.md + `ve_so_do.py` + `xuat.cjs` + `mau-luong.json`).
- **Mặc định HTML**: dàn ý `.json` → `ve_so_do.py` dựng HTML/SVG tự chứa (tự xếp ô, tự tính mũi tên) →
  `xuat.cjs` (Playwright node v20) đo DOM rồi xuất PDF + PNG. Pen chỉ dùng khi user muốn kéo thả chỉnh tay.
- Đã thử và loại: archify, graphify (đo 24/11: không đỡ token, chậm hơn grep).

## Quy trình
1. Khảo sát code tới tận gốc **cho từng nút**: route + middleware → guard service → `v-if` FE → ai nhận thông báo → hàng chờ.
2. Gửi bảng dàn ý, chờ user chốt.
3. Ghi `<ten-luong>.json`, dựng + đo + xuất; `Read` PNG xem bằng mắt.
4. Giao `xuat/<ten>.html|pdf|png`; lệch phát hiện được ghi `van-de-ngoai-luong.md`.

## Luồng đã vẽ
| Luồng | Nguồn | Xuất | Trạng thái |
|---|---|---|---|
| Duyệt báo giá (HRM) | `duyet-bao-gia.json` (code origin/gop_db api 9faa8b289 · client fcec73e8e) | `xuat/duyet-bao-gia.*` | User: "tạm ổn" 24/11 |
