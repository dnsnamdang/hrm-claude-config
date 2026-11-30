# Plan — Phiếu phân chia thị trường theo phòng ban (#11694)

> @junfoke · design: `design.md`

## Phase 1 — BE (hrm-api, Modules/Finance)

- [x] Migration thêm cột: `division_market_departments.division_part_id`; `..._provinces.max_employee`, `is_unlimited_employee`; `..._wards.business_area_id` (đã chạy 14/10)
- [x] Entities: DivisionMarketDepartment (+ Province, Ward, ProvinceVehicle)
- [x] Service: danh sách + phạm vi quyền, options, chi tiết (gom khu vực + nhóm "Chưa thuộc khu vực"), lưu (bung phường/xã + hãng), xoá, duyệt / huỷ duyệt, loại trừ cấp, cảnh báo trùng, SL NV ≤ số NV đơn vị, lịch sử
- [x] Quyền 1699–1702 trong PermissionsTableSeeder
- [x] In phiếu (print-data), xuất Excel danh sách (export-rows)
- [x] Routes `/v1/finance/division-market-departments`
- [x] Khu vực KD đang nằm trong phiếu → không cho xoá (sửa màn #11623)

## Phase 2 — FE (hrm-client, pages/finance/division-market-departments)

- [x] Menu sale-hub › Phiếu phân chia thị trường › Theo phòng ban
- [x] Danh sách (copy pattern `pages/customer-care/wr-service-contracts/index.vue`)
- [x] Form Tạo/Sửa/Chi tiết + bảng cây Tỉnh/TP → Khu vực + popup Thêm Tỉnh/TP / Thêm khu vực + popup phường/xã
- [x] Kiểm Playwright

## Phase 3 — Bàn giao

- [x] Migrate + seed quyền (user cho phép 14/10) + test API & UI toàn luồng

### Checkpoint — 2026-10-14
Vừa hoàn thành: BE + FE + test. API: tạo/sửa/xoá, loại trừ cấp, SL NV ≤ số NV đơn vị, hãng xe không tồn tại, duyệt/huỷ duyệt, 423 khi đã duyệt, lịch sử, in, xuất Excel, chặn xoá khu vực KD + hãng xe đang dùng. UI (Playwright): danh sách, tạo mới qua popup Thêm Tỉnh/TP, validate đỏ đồng thời, sửa, chi tiết phiếu cũ (gom "Chưa thuộc khu vực"), cảnh báo trùng, popup in.
Đang làm dở: không.
Bước tiếp theo: user duyệt → commit 2 repo (chưa commit). Dữ liệu test local: phiếu TPE_PCTT_00019 (Đang tạo), TPE_PCTT_00020 (Đã duyệt), khu vực KD test id 5, 6 (Hà Nội); 4 quyền 1699–1702 đã gán cho role 18 (Super admin) công ty 1.
Blocked:

### Checkpoint — 2026-10-15
Vừa hoàn thành: verify UI toàn luồng bằng dữ liệu tự tạo (user cho phép) — khu vực KD test 7, 8 (Đà Nẵng), 9 (Hà Nội); phiếu 21 (Đã duyệt, phòng QTTT), 22 (bộ phận Lắp đặt, 2 tỉnh, hiện Đã duyệt); đã xoá phiếu test 19. Đạt: lọc Tỉnh → Khu vực → Hãng xe, chi tiết 2 tỉnh + cảnh báo trùng, popup phường/xã (tìm không dấu), thu/mở tỉnh, lịch sử, + Thêm khu vực, xoá tỉnh có xác nhận, cảnh báo chưa lưu, Lưu và duyệt, URL Sửa phiếu đã duyệt → về Chi tiết, Hủy duyệt / Duyệt / Xóa ở danh sách + chi tiết, xuất Excel, câu chặn loại trừ cấp.
Sửa trong lúc verify: bảng chi tiết thêm viền dọc (table-bordered, user báo); ô Bộ phận hiện ngay từ dữ liệu chi tiết; nút footer chi tiết chỉ hiện khi đã tải xong; cột đếm xuất Excel giữ kiểu số; câu chặn loại trừ cấp ra 1 dòng rộng.
Đang làm dở: không.
Bước tiếp theo: user duyệt → commit nhánh task_11694 (2 repo).
Blocked:

## Ngày 06/11/2026 (@junfoke)
- [x] 06/11/2026 — Fix phản hồi #12042 (Phiếu phân chia thị trường theo phòng ban): ô SL NV tối đa chỉ nhận chữ số; màn Tạo bỏ ô Số phiếu, thêm "Lưu và tiếp tục" (lưu xong ở lại form trắng), icon "Lưu và duyệt" như Phiếu giao việc WR; danh sách đổi "Người lập / Ngày lập" → "Người tạo / Ngày tạo" (cả bộ lọc + Excel danh sách); chỉ sort Số phiếu + các cột ngày; Thêm Tỉnh/TP xong hiện toast "Thêm thành công"; thêm Xuất Excel từng phiếu (menu ⋮ danh sách + màn Chi tiết, giống ERP — file mới `utils/export/divisionMarketPhieuExcel.js`); chặn Duyệt / Gửi duyệt khi khu vực KD đã khoá, báo rõ tên khu vực (áp cả phiếu nhân viên, Lưu vẫn giữ được); popup Tạo khu vực KD (Danh mục KVKD) tick luôn một kiểu, dòng đứng yên + dấu tick; ô "Tìm khu vực" khoá hẳn khi chưa chọn tỉnh. Commit api `fb890c98d`, client `8b6321dbc` (develop).
- [x] 06/11/2026 — Fix phản hồi #12056: Hủy duyệt xong quay về danh sách; trạng thái đưa lên tiêu đề cạnh mã phiếu (màn Sửa + Chi tiết), bỏ badge trong khối "Thông tin phiếu"; nút Xuất Excel màu xanh lá như màn khác. Lỗi 9 (ô "Tìm khu vực" khoá vẫn hiện con trỏ) đã có ở lần đẩy trước, ảnh QA chụp bản cũ. Bấm thật trên trình duyệt, client `4269cf7cc` (develop, đã lên origin).

## Ngày 11/11/2026 (@junfoke)
- [x] 11/11/2026 — Fix phản hồi #12056 (Phân chia thị trường theo phòng ban): ở màn chi tiết, Duyệt / Hủy duyệt / Xóa xong quay về danh sách giống màn theo nhân viên (trước Duyệt xong vẫn ở lại chi tiết). Chưa thử được trên giao diện vì DB local cả 13 phiếu đều có phiếu theo nhân viên phụ thuộc nên BE chặn hủy duyệt. Client `c29027267` (develop, đã push).

## Ngày 19/11/2026 (@junfoke)
- [x] 19/11/2026 — Xử lý lỗi phân quyền phiếu phân chia thị trường theo phòng ban + theo nhân viên (người dùng báo thấy phòng ban cả ETEK GREEN, Vinh): kiểm quyền theo công ty ĐANG THAO TÁC nhưng lọc danh sách / ô Phòng ban / duyệt lại theo công ty GỐC (Nguyễn Thị Thu Huyền gốc TPE, đang thao tác ETEK POWER; prod có 4 người lệch). Sửa: danh sách + chi tiết theo công ty đang thao tác (Tổng công ty vẫn thấy hết), ô Phòng ban chỉ phòng của công ty đó, gửi phòng công ty khác báo "Phòng ban không thuộc công ty đang thao tác", Sửa/Xoá/Duyệt/Huỷ duyệt phải cùng công ty.
- [x] 19/11/2026 — Sửa gốc hàm dùng chung (user duyệt): helper mới `app/Support/CurrentCompany.php` trả công ty đang thao tác; `ChecksEmployeePermission::currentCompanyId()` (~80 entity Finance), `CompanyConfig::currentCompanyId()`, hook `creating` của `BaseModel` đi qua helper; 21 class tự viết `currentCompanyId` riêng (giữ hàng, mượn hàng, chuyển hàng, xuất kho, CSKH…) đổi sang gọi helper; 2 entity phân chia thị trường bỏ bản vá riêng. Thêm quy tắc vào `hrm/CLAUDE.md` mục Convention Database. Kiểm giao diện thật ở cổng 3100/8100 (thao tác ở Sài Gòn: 5 phiếu SG, 17/17 phòng SG; TPE quyền Tổng công ty ô Phòng ban chỉ 25 phòng TPE); 7 test phân chia thị trường (file test chỉ local) từ hỏng 7/7 → qua 7/7, 33 file test liên quan không đổi kết quả. Api `ad5dc5743` (30 file, gop_db, đã push).

## Ngày 23/11/2026 (@junfoke)
- [x] 23/11/2026 — Lỗi #12256 #12257 #12259 #12260 #12261 #12263 #12264 #12268 #12269 #12270 (QA Phiếu phân chia thị trường theo phòng ban, chép khuôn màn theo NV #12258) — đã lên `develop` (api `af4bf7223`, client `b6bcd51f4`, chung commit với giao chỉ tiêu #12272–#12275):
  - Danh sách: mọi cột sort được, "Số tỉnh" → "Số tỉnh/TP", lọc Thời gian tạo; bấm số Tỉnh/khu vực/phường xã mở popup (popup chuyển ra component chung với màn NV); người xem Tổng công ty mặc định lọc công ty đang thao tác; ô Phòng ban kèm "— mã công ty" (#12269). Cột "Số khu vực" của phiếu ERP cũ trước ra 0, nay đếm đúng như màn chi tiết.
  - Form: "Lưu" → "Lưu nháp" chỉ bắt buộc Phòng ban (#12259); Lưu nháp thiếu SL NV rồi Duyệt bị chặn, báo "Thành phố …: SL NV tối đa — bắt buộc phải nhập"; popup chọn nhiều Tỉnh/TP 1 lần, khu vực nhóm theo tỉnh, bấm số phường/xã xem danh sách, cột Trạng thái phân bổ (theo phòng/bộ phận), nút phóng to; khu vực đã phân cho chính đơn vị ở phiếu đã duyệt khác thì ẩn trong popup + BE chặn khi lưu (#12261); xoá khu vực hỏi xác nhận; thêm số nhân sự đang hoạt động, ⓘ giải thích SL NV tối đa, chữ bảng 12px, x ở ô tìm. "Phân theo: Bộ phận" thì Lưu nháp vẫn bắt chọn Bộ phận (không thì phiếu thành cấp phòng).
  - #12268 / #12270 Hủy duyệt (cả 2 màn PB + NV): bắt buộc lý do (khuôn hộp Từ chối), icon dấu x như màn NV; lịch sử Duyệt/Hủy duyệt/Gửi duyệt/Thu hồi/Từ chối hiện "Thay đổi trạng thái" màu cam kèm "Lý do" (khai `action_labels`/`action_colors` theo bảng, áp cả log cũ); bỏ in "(—)" sau tên khu vực (= khu vực chưa chọn hãng xe), log cũ giữ nguyên.
  - #12264 In / Excel 1 phiếu: có tên người duyệt; Excel có ảnh tiêu đề công ty, dưới "Người lập" ghi tên người xuất (phiếu ERP cũ không lưu người duyệt ⇒ trống).
  - #12256: code lọc "theo Công ty" đúng; local tài khoản Thu Huyền có vai trò Super Admin ở TPE nên thấy cả tổng công ty ⇒ đề nghị QA kiểm vai trò tài khoản trên dev.
  - Nghiệm thu local bằng Playwright + xem ảnh (popup, Lưu nháp, chặn Duyệt, Hủy duyệt có lý do, lịch sử, in, Excel); phiếu thử id 51 đã xoá.

## Ngày 30/11/2026 (@junfoke)
- [x] 30/11/2026 — Hỗ trợ: "phiếu Đang tạo mà có nút Duyệt" — không phải lỗi: phiếu chỉ có 2 trạng thái Đang tạo / Đã duyệt (giống ERP `show_form.blade.php`), Đang tạo chính là chờ duyệt; người có quyền duyệt cùng công ty thấy nút. Đã đưa 3 hướng (thêm bước Gửi duyệt / đổi tên trạng thái / ẩn nút ở chi tiết), chờ user chọn.
