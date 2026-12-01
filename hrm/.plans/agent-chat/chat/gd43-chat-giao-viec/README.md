# Đợt "Chat + Giao việc" — GĐ43 · GĐ44 · GĐ45 (tổng)

> 28/11/2026. Nguồn: phiên tư vấn chức năng bổ sung cho CHAT + giao việc (tham khảo Teams, Base Wework, Slack, Lark).
> Trạng thái 29/11/2026: GĐ43 + GĐ44 + GĐ45 ĐÃ DEPLOY PROD TPE (api `11ede7f6d` · client `3df61cc05`); app `develop` `0009bb1`
> (user cho merge sớm, chưa build store). 30/11: GĐ46 My Documents ĐÃ DEPLOY PROD TPE (api `81e7ec142` · client `c31c8ce40`), app `develop` `686587c` chưa build store. Còn: build app, A07 app danh sách thành viên nhóm bị cắt tên + nhãn.

## 1. Mục đích

Khép vòng "trao đổi → giao việc → theo dõi" ngay trong chat: người dùng xử lý nhiệm vụ, nắm tiến độ nhóm và biết ai
đang vắng mà không phải rời khung chat.

## 2. Phạm vi đã chốt với user

| Mục tư vấn | Kết quả |
|---|---|
| 1. Thẻ nhiệm vụ có nút thao tác trong tin | **LÀM** → GĐ43 `gd43-the-nhiem-vu/design.md` |
| 2. Tin cần xác nhận + danh sách đã đọc | **BỎ** (user 28/11) |
| 3. Bản tin tiến độ vào nhóm | **LÀM** → GĐ44 `gd44-ban-tin-nhom/design.md` |
| 4. Phê duyệt trong chat | **BỎ** — HRM đã có trung tâm phê duyệt tập trung |
| 5. Trạng thái làm việc tự động | **LÀM** (dùng ở 3 nơi: hiển thị · cảnh báo giao việc · nhắc khi nhắn 1–1) → GĐ45 `gd45-trang-thai-lam-viec/design.md` |
| 6. My Documents (tên cũ My Files) — lưu tin / tệp cá nhân + nhận bản sao thông báo cá nhân | **LÀM** → GĐ46 `gd46-my-files/design.md` (chốt đủ 30/11) |

File gửi khách: `De xuat phat trien Chat + Giao viec.docx` (4 chức năng, 1 bảng).

## 3. Cách triển khai (Approaches)

| # | Cách | Đánh đổi |
|---|---|---|
| **1 ✔ (user chọn)** | 3 GĐ nối tiếp, mỗi GĐ nhánh riêng từ `origin/gop_db`, đủ BE + web + app, kiểm xong deploy rồi sang GĐ sau | Người dùng có sớm, deploy nhỏ dễ khoanh lỗi; app build store nhiều lần hoặc gom |
| 2 | 1 đợt lớn, 1 nhánh, deploy 1 lần | App build 1 lần; chờ lâu, 1 mục vướng kéo cả đợt, diff khó soát |
| 3 | 3 nhánh song song | Nhanh lịch; GĐ43/GĐ45 cùng đụng TaskPanel, GĐ43/GĐ44 cùng đụng tin chat ⇒ xung đột; tốn cổng local |

Thứ tự: **GĐ43 → GĐ44 → GĐ45**.
- App TPE: mỗi GĐ code xong vào `develop`; **build store gom 1 lần sau GĐ45** (trừ khi user muốn sớm).
- Mỗi GĐ: nhánh `gop_db-chat-<ten>` (hrm-api + hrm-client), `feature/chat-<ten>` (TPE_APP), không tự merge
  (memory "Feature mới: nhánh riêng, merge khi user báo").

## 4. Nguyên tắc chung (từ README agent-chat §0)

- Logic ở BE/API dùng chung web + app; quy mô 1–2 nghìn người, nhóm đông tới ~600.
- Mọi kiểm quyền ở BE. Super admin không mặc định có quyền.
- Sửa FE phải kiểm bằng Playwright (đo DOM) trước khi báo xong; e2e chạy lại toàn bộ bộ chat liên quan.
- Chỉ cổng TPE trước.

**App TPE (user chốt 28/11):** code các GĐ trên nhánh app riêng (`feature/chat-the-nhiem-vu` cho GĐ43; GĐ sau nối tiếp nhánh này hoặc nhánh con), chỉ merge `develop` + build store SAU KHI XONG TOÀN BỘ plan đợt (GĐ43–46).
