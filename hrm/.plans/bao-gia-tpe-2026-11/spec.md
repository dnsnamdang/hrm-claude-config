# Phân loại commit để lên báo giá cho khách hàng Tân Phát (TPE)

Input: file chunkN.txt, mỗi dòng = 1 commit message (đã gộp trùng giữa repo), cuối dòng có [repo ngày đầu tiên].
repo: api = hrm-api (BE HRM mới), web = hrm-client (web HRM mới), ERP = hệ thống ERP cũ (TanPhatDev), app = mobile app Flutter TPE_APP.
Khoảng thời gian: 19/09/2026 – 19/11/2026.

Mã đầu việc (do user note):
- 1a Tổng thể – Đồng bộ giao diện các phân hệ cũ sang chuẩn mới (update style màn cũ, style báo cáo, bảng MISA, V2 layout, menu/topbar chung…)
- 1b Tổng thể – Thiết kế lại Mobile app theo nhận diện mới đồng bộ web (UI dùng chung app, làm lại các phiếu cũ trên app)
- 1c Tổng thể – Nâng cấp nền tảng công nghệ cho app lên bản mới nhất (Flutter/SDK/thư viện, build, TestFlight…)
- 2a Nhiệm vụ – Làm lại UI/UX phần nhiệm vụ (TaskPanel, danh sách, chi tiết, gắn nhiệm vụ vào nhóm trao đổi…)
- 2b Nhiệm vụ – Chức năng nhỏ: Thu hồi / Huỷ / Đề nghị gia hạn / Duyệt gia hạn
- 2c Nhiệm vụ – Đưa chức năng Nhiệm vụ lên mobile app
- 3a/3b/3c Vấn đề (issue) – tương tự 2a/2b/2c
- 4a Phòng họp – chức năng quản lý phòng họp đã làm (web/app, kiosk, đặt phòng, bảng phòng…)
- 5  WorkSpace – Không gian trao đổi công việc (Chat, nhóm trao đổi, tin nhắn, thông báo chat). KHÔNG gồm AI Agent.
- 6a Chuyển đổi ERP→HRM – các nội dung theo hợp đồng (port màn ERP sang HRM: bán hàng, hợp đồng, báo giá, hàng hoá, giá bán, CSKH, tài chính/công nợ/báo cáo tài chính port từ ERP, master data, phân quyền dùng cho màn chuyển đổi…) — trừ kho/vận chuyển/mua hàng
- 6b Chuyển đổi – phân hệ Quản lý kho, Quản lý vận chuyển, bốc xếp (warehouse, PXK, PNK, YCXH, chuyến xe, kiểm kê, giữ hàng, prepick…)
- 6c Chuyển đổi – phân hệ Mua hàng (đặt hàng NCC, YC đặt hàng, mua hàng…)
- 7  Kế toán – màn hình/mockup demo phân hệ Kế toán MỚI (không phải port ERP)
- 8  Khác – mọi việc không thuộc trên. Ghi rõ nhóm con, vd: "TPE Smart Agent (AI)", "Phân quyền RBAC / Vai trò & quyền", "Bảo trì & sửa lỗi ERP cũ (ticket #...)", "Báo cáo", "Việc của tôi / Nhắc việc / Danh bạ / Lịch lãnh đạo", "Meeting / CRM", "Chấm công/Lương/Nhân sự", "Help center / tài liệu", "Hạ tầng/deploy/DB"…

Yêu cầu:
- Đọc TOÀN BỘ file, mọi dòng phải được xếp vào một mã. Bỏ qua commit thuần kỹ thuật vô nghĩa với khách (merge, chore test, docs nội bộ, e2e, revert) — nhưng đếm chúng vào "bo_qua".
- Gộp commit cùng tính năng thành 1 "việc chi tiết" viết bằng tiếng Việt ngôn ngữ nghiệp vụ, dễ hiểu với khách hàng (không ghi tên file/hàm/mã kỹ thuật; giữ số ticket #xxxx nếu có ích). Mỗi việc 1 dòng ngắn gọn (≤ 25 từ).
- Mỗi việc gắn: loai = "Mới" (tính năng mới) | "Nâng cấp" | "Sửa lỗi"; nen_tang = các giá trị trong {Web HRM, API, App, ERP}; so_commit; thang = "09"/"10"/"11" (tháng commit đầu).
- Ghi kết quả JSON ra file outN.json dạng:
  {"items":[{"ma":"6b","nhom":"Phiếu xuất kho","viec":"...","loai":"Mới","nen_tang":["Web HRM","API"],"so_commit":5,"thang":"10"}], "bo_qua": 12}
  "nhom" = tên chức năng/màn hình ngắn để gom các việc liên quan.
- Không đọc file nào khác ngoài chunkN.txt và spec.md. Không sửa gì khác. Trả lời cuối chỉ cần: số item, số bo_qua, và tổng so_commit.
