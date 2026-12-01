# Plan — Sơ đồ luồng cho người dùng cuối

## Phase 1 — Công cụ + luồng đầu tiên (24/11/2026)
- [x] Chọn công cụ: Pen + skill → đổi sang HTML mặc định (script), Pen tuỳ chọn
- [x] Viết `ve_so_do.py` (bố cục làn, mũi tên gấp khúc, kiểm hình học) + `xuat.cjs` (đo DOM, xuất PDF/PNG)
- [x] Khảo sát luồng duyệt báo giá HRM tới tận gốc (BE + FE + quyền + phạm vi + thông báo)
- [x] User chốt dàn ý (kèm 2 chỗ sửa về quyền)
- [x] Xuất `xuat/duyet-bao-gia.html|pdf|png` — đo sạch, đã xem PNG; user "tạm ổn"
- [x] Ghi bài học vào SKILL.md mục "Bẫy đã gặp"; ghi lệch thông báo/duyệt TP vào `van-de-ngoai-luong.md`

## Tồn
- [ ] (tuỳ chọn) Đếm trên DB local số NV thuộc phòng có quyền TP mà không được cài quản lý phòng (`van-de-ngoai-luong.md` mục 1)
- [ ] Vẽ luồng tiếp theo khi user chọn (xuất hàng, giữ hàng, Chuyển đổi hàng hoá…)
- [ ] Góp ý chỉnh sơ đồ duyệt báo giá nếu user có

### Checkpoint — 24/11/2026 15:50
Vừa hoàn thành: xuất sơ đồ "Luồng duyệt báo giá" (HTML/PDF/PNG) + cập nhật skill sau lần vẽ thật đầu tiên
Đang làm dở: không
Bước tiếp theo: chờ user chọn luồng tiếp theo / góp ý sơ đồ / có kiểm chỗ lệch TP trên DB không
Blocked:
