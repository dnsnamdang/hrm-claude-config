# Huỷ hàng giữ theo đúng công ty đang giữ hàng

- **Thời gian cập nhật:** 08/12/2026 19:42 (HRM và ERP)
- **Ai bị ảnh hưởng:** người lập yêu cầu huỷ hàng giữ, kế toán duyệt huỷ hàng giữ, người kiêm nhiệm nhiều công ty
- **Phải làm trước khi báo người dùng:** Không. Quyền "Quản lý giữ hàng" đã được gỡ khỏi vai trò Nhân viên kinh doanh của TPE lúc 19:40 ngày 08/12

## 1. Có gì mới
**HRM**
- **Yêu cầu hủy hàng giữ:** chọn được hàng đang giữ ở công ty đang thao tác. Hàng giữ ở công ty nào thì công ty đó huỷ. Người kiêm nhiệm chuyển sang đúng công ty rồi lập phiếu.
- **Duyệt yêu cầu hủy:** người có quyền "Quản lý giữ hàng" và đang thao tác ở đúng công ty của phiếu thì duyệt được. Không còn đòi phải là quản lý phòng của người lập. Trung tâm phê duyệt áp dụng cùng luật.
- **Phiếu huỷ hàng giữ kế toán:** kế toán huỷ được hàng giữ ở công ty đang thao tác, kể cả của nhân viên thuộc công ty khác.
- **Số có thể huỷ** đã trừ hàng đang chờ điều chuyển chi nhánh, giống ERP.
- Quyền "Quản lý giữ hàng" chỉ mở được chi tiết phiếu huỷ của công ty đang thao tác.
- **Phiếu xuất kho** không còn hiện dòng có số lượng thực xuất bằng 0.

**ERP**
- Khi duyệt yêu cầu huỷ hàng giữ, dòng đã **bỏ tích** không còn bị huỷ theo.
- Người duyệt phải đang thao tác ở đúng công ty của phiếu.

## 2. Việc IT cần làm
### Cấp quyền
Không cấp thêm. Đã **gỡ**:

| Tên quyền | Gỡ khỏi | Vì sao | Đang có mấy vai trò |
|---|---|---|---|
| Quản lý giữ hàng | Nhân viên kinh doanh (TPE) | Quyền này dùng để duyệt và huỷ hàng giữ; vai trò có 133 tài khoản đang hoạt động | Còn 35 vai trò ở các công ty |

- [x] Gỡ ở Quản trị → Vai trò → Nhân viên kinh doanh (TPE) → Phân quyền. Đã làm 08/12/2026 19:40.
- [ ] Chờ lãnh đạo quyết định có gỡ tiếp không: Nhân viên kinh doanh (EG), Marketing và truyền thông (TPE, ETEK), Trưởng phòng (TPE).

### Cấu hình
Không có.

## 3. Kiểm lại trước khi thông báo
1. Đăng nhập tài khoản kinh doanh TPE, mở một yêu cầu hủy hàng giữ đang chờ duyệt của mình → không duyệt được.
2. Đăng nhập kế toán bán hàng, đứng ở công ty của phiếu → duyệt được. Không cần lưu.
3. Vẫn kế toán đó, chuyển sang công ty khác → không duyệt được phiếu này.

## 4. Nội dung gửi người dùng

> HRM và ERP vừa cập nhật phần huỷ hàng giữ: hàng giữ ở công ty nào thì lập yêu cầu và duyệt huỷ ở công ty đó. Anh/chị kiêm nhiệm nhiều công ty vui lòng chuyển sang đúng công ty đang giữ hàng trước khi lập hoặc duyệt phiếu. Trên ERP, dòng đã bỏ tích khi duyệt sẽ không bị huỷ nữa. Trang đang mở từ trước, anh/chị tải lại để dùng bản mới.

## 5. Hỏi đáp thường gặp và lưu ý
- **Không thấy hàng mình đang giữ khi lập yêu cầu hủy?** Hàng đó giữ ở công ty khác, chuyển sang công ty đó rồi lập phiếu.
- **Hàng giữ ở công ty mình không kiêm nhiệm?** Kế toán của công ty đang giữ hàng huỷ giúp ở màn Phiếu huỷ hàng giữ kế toán.
- **Kế toán mở phiếu huỷ của công ty khác bị báo không có quyền?** Chuyển sang công ty của phiếu.
- **Nhân viên kinh doanh sau khi bị gỡ quyền** vẫn lập được yêu cầu hủy, nhưng không vào được màn Danh sách hàng giữ và Hàng sắp hết hạn giữ trên HRM.

## 6. Thông tin kỹ thuật (cho đội phát triển)
- hrm-api `ba5fc3c95` → `d4d972e84` · hrm-client giữ nguyên `e23a6184e` · ERP `7e3bb75211` → `f2b97fd622`.
- Commit: huỷ giữ api `d4d972e84`, ERP `f2b97fd622`; ẩn dòng thực xuất bằng 0 api `cdad1d54a` (nguyentrancu97).
- Không có migration, mã quyền hay cấu hình mới. Mã quyền đã gỡ khỏi TPE_Nhân viên kinh doanh: `finance.giu_hang.manage`.
- Kiểm sau deploy: commit hai cổng đúng, không còn migration chờ, trang chủ HRM và ERP 200, worker TPE đang chạy.
- Huỷ giữ: test tự động 8/8 và 4/4 trên DB local; **chưa** bấm thử giao diện, **chưa** tạo phiếu thử trên bản chính thức. Phần phiếu xuất kho: chưa chạy thử trong đợt này.
- Tài liệu: `.plans/gop-db/finance-prepick-cancel-request/plan.md`, ERP `.plans/duyet-huy-hang-giu-bo-tich/`.
