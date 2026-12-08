# Tạo nhu cầu khách hàng trực tiếp, chăm sóc và nhắc chăm sóc

- **Thời gian cập nhật:** 07/12/2026 22:26
- **Ai bị ảnh hưởng:** kinh doanh, quản lý kinh doanh; người lập báo giá
- **Phải làm trước khi báo người dùng:** **Có.** Danh mục Nguồn khách hàng đang trống mà ô này bắt buộc, nên chưa ai lưu được nhu cầu mới.

## 1. Có gì mới

**Làm được thêm**
- Tạo nhu cầu khách hàng ngay ở màn **Nhu cầu khách hàng**, không cần qua cuộc họp.
- Mỗi nhu cầu có **Nguồn khách hàng**, **Mức ưu tiên chăm sóc** (Hot / Warm / Cold) và **Phương thức liên hệ** (Gọi điện / Nhắn tin / Trực tiếp).
- Hệ thống tự tạo nhắc chăm sóc trong **Lịch làm việc của tôi** theo mức ưu tiên, và thêm số điện thoại khách vào danh bạ cá nhân.
- **Ghi chăm sóc** sau mỗi lần liên hệ và xem lại ở **Lịch sử chăm sóc**.
- **Lập báo giá** ngay từ dòng nhu cầu; khách hàng và nhu cầu được điền sẵn.

**Đổi trên màn cũ**
- Ở danh mục Lĩnh vực Công ty kinh doanh, ô "Thời gian hiệu lực nhu cầu (ngày)" đổi tên thành **"Thời gian đăng ký chăm sóc (ngày)"**. Trong thời gian này khách được giữ cho kinh doanh đã đăng ký.
- Đánh dấu xong một nhắc chăm sóc trong Lịch làm việc của tôi sẽ mở ô nhập kết quả chăm sóc. Nhắc việc thường vẫn như cũ.
- Ô chọn nhu cầu trong Báo giá chỉ hiện nhu cầu trong phạm vi người lập được xem.
- Quyền "Xem danh sách nhu cầu khách hàng" chuyển sang nhóm **CSKH trước bán** và đổi tên thành "Xem danh sách nhu cầu KH". Vai trò đã có quyền này không phải cấp lại.

## 2. Việc IT cần làm

### Cấp quyền
Đường bấm: **Quản trị hệ thống › Người dùng & phân quyền › Vai trò** → mở vai trò → nhóm **CSKH trước bán** → đánh dấu quyền → Lưu.

| Tên quyền | Cấp cho ai (đề xuất) | Không có quyền thì sao | Đang có mấy vai trò (lúc cập nhật) |
|---|---|---|---|
| Quản lý danh mục nguồn khách hàng | Người phụ trách danh mục kinh doanh, IT | Không thêm / sửa được nguồn khách hàng | 0 — **phải cấp** |
| Xem danh mục nguồn khách hàng | Quản lý kinh doanh cần tra danh mục | Không thấy mục này trên menu. Vẫn chọn được nguồn khi tạo nhu cầu | 0 |
| Cấu hình phân hệ CSKH trước bán | Quản lý kinh doanh hoặc IT của từng công ty | Không đổi được mức ưu tiên và số ngày nhắc | 0 — **phải cấp** |

Kinh doanh **không cần thêm quyền** để tạo nhu cầu và chăm sóc. Không có quyền xem danh sách thì vẫn thấy nhu cầu do mình tạo hoặc đang phụ trách.

- [ ] Cấp quyền Quản lý danh mục nguồn khách hàng — người làm: … ngày: …
- [ ] Cấp quyền Cấu hình phân hệ CSKH trước bán — người làm: … ngày: …

### Cấu hình
- [ ] **Nhập Nguồn khách hàng (bắt buộc).** CSKH trước bán › Danh mục › Nguồn khách hàng › Tạo mới. Dùng chung cho mọi công ty. Danh sách nguồn do bộ phận kinh doanh chốt. Ví dụ: Zalo, Facebook, Website, Khách cũ giới thiệu, Hội chợ. — người làm: … ngày: …
- [ ] **Xem lại mức ưu tiên.** CSKH trước bán › Thiết lập › Mức độ ưu tiên chăm sóc. Có sẵn Hot nhắc sau 1 ngày, Warm 3 ngày, Cold 7 ngày. Mỗi công ty cấu hình riêng. Không đổi thì dùng số có sẵn. — người làm: … ngày: …
- [ ] **Quyết định Thời gian đăng ký chăm sóc.** CSKH trước bán › Thiết lập › Thời gian đăng ký chăm sóc (mở danh mục Lĩnh vực Công ty kinh doanh, sửa từng lĩnh vực). **Hỏi lãnh đạo kinh doanh trước khi đổi.** — người quyết: … ngày: …
  - Hiện cả 8 lĩnh vực đang là **0**: không giữ khách, nhu cầu không tự đóng.
  - Đặt lớn hơn 0, ví dụ 30: trong 30 ngày kinh doanh khác cùng công ty không tạo được nhu cầu mới cho khách đó. Hết 30 ngày mà chưa lập dự án tiền khả thi thì nhu cầu **tự đóng**.
  - Số mới chỉ áp cho nhu cầu tạo sau khi đổi. Nhu cầu đang có giữ nguyên.

## 3. Kiểm lại trước khi thông báo
1. Đăng nhập tài khoản một kinh doanh → CSKH trước bán › Nhu cầu khách hàng → bấm **Tạo mới**.
2. Chọn khách hàng, lĩnh vực, nhóm ngành, nguồn, mức ưu tiên, phương thức liên hệ → **Lưu**. Phải thấy dòng mới, cột Meeting ghi "Tạo trực tiếp".
3. Mở **Lịch làm việc của tôi** → phải có nhắc chăm sóc, đúng số ngày của mức ưu tiên.
4. Ở dòng nhu cầu bấm **Ghi chăm sóc**, nhập kết quả, Lưu → mở **Lịch sử chăm sóc** phải thấy lần vừa ghi.
5. Nhu cầu không xoá được. Thử xong thì bấm **Đóng nhu cầu** và ghi chú là dữ liệu thử.

## 4. Nội dung gửi người dùng

> **Tiêu đề: HRM — Tạo nhu cầu khách hàng và nhắc chăm sóc**
>
> Chào anh/chị,
>
> Từ hôm nay, anh/chị kinh doanh có thể ghi nhận nhu cầu của khách ngay trên HRM mà không cần tạo cuộc họp:
>
> 1. Vào **CSKH trước bán › Nhu cầu khách hàng**, bấm **Tạo mới**.
> 2. Chọn khách hàng, lĩnh vực, nhóm ngành, nguồn khách hàng, mức ưu tiên (Hot / Warm / Cold) và cách liên hệ, rồi bấm **Lưu**.
> 3. Đến ngày, hệ thống nhắc anh/chị trong **Lịch làm việc của tôi**. Liên hệ xong, đánh dấu hoàn thành và ghi kết quả. Hệ thống tự hẹn lần nhắc tiếp theo.
> 4. Muốn ghi một lần liên hệ ngoài lịch, bấm **Ghi chăm sóc** ở dòng nhu cầu. Xem lại các lần trước ở **Lịch sử chăm sóc**.
> 5. Khách cần báo giá thì bấm **Lập báo giá** ngay từ dòng nhu cầu.
>
> Tính năng này hiện có trên web. Cần hỗ trợ, anh/chị liên hệ bộ phận IT.

## 5. Hỏi đáp thường gặp và lưu ý
- **Không chọn được Nguồn khách hàng?** Danh mục chưa có dữ liệu, xem mục Cấu hình.
- **Báo khách đang được kinh doanh khác đăng ký chăm sóc?** Khách đang trong thời gian giữ của người đó. Chờ hết hạn hoặc nhờ người đó / quản lý bàn giao nhu cầu. Chỉ xảy ra khi Thời gian đăng ký chăm sóc lớn hơn 0.
- **Không thấy nút Ghi chăm sóc?** Chỉ kinh doanh đang phụ trách nhu cầu mới ghi được.
- **Không thấy nút Lập báo giá, Bàn giao?** Các nút này có thể nằm trong menu ⋮ ở cuối dòng.
- **Không chọn được nhu cầu của người khác khi lập báo giá hộ?** Người lập phải được xem nhu cầu đó.
- **Ai thấy số điện thoại khách?** Mọi người được xem nhu cầu đều thấy số điện thoại trong nhu cầu đó.
- **Ứng dụng điện thoại:** chưa có tính năng này. Khi có bản cài mới sẽ có phiếu riêng, **đừng thông báo về app trong đợt này**.

## 6. Thông tin kỹ thuật (cho đội phát triển)
- hrm-api `a53c21853` → `a778facad` · hrm-client `67125d9d5` → `e4af03631` (nhánh `gop_db`).
- 7 migration đã chạy: `2026_12_03_000001_allow_independent_customer_demands` · `2026_12_03_000002_create_customer_demand_products_table` · `2026_12_03_000003_add_vehicle_demand_due_days_to_general_regulations` · `2026_12_06_000001_create_customer_sources_table` · `2026_12_06_000002_create_customer_care_priorities_table` · `2026_12_07_000001_add_care_fields_to_customer_demands` · `2026_12_08_000001_add_vehicle_brand_to_quotations`.
- Mã quyền mới: `presale.danh_muc_nguon_khach_hang.manage` · `presale.danh_muc_nguon_khach_hang.view` · `presale.thiet_lap_cskh_truoc_ban.configure`.
- Kiểm sau deploy: trang 200, không còn migration chờ, truy vấn danh sách nhu cầu chạy đúng, log không có lỗi mới liên quan. **Chưa** đăng nhập bấm thử trên bản chính thức.
- App: code ở TPE_APP `develop` `1991006f`, chưa build bản phát hành.
- Hồ sơ: `.plans/gop-db/tao-nhu-cau-khach-hang-doc-lap/`.
