# Brief Đợt 5 (08/12/2026) — SRS + HDSD + Testcase cho 12 màn HRM "Đã test"

Làm bằng tiếng Việt. KHÔNG commit git, KHÔNG upload Drive, KHÔNG sửa code app (`hrm-api`, `hrm-client`), KHÔNG sửa lib / skill
dùng chung (`_lib_win.py`, `_capture_login.js`, `_lib_phieu.py`, `pw_dev.js`, `_catalog_docs_lib/`, skill), KHÔNG sửa file của màn
khác / thư mục `docs/` của agent khác. KHÔNG ghi vào `NGHI_LOI.md`, `plan.md`, `STATUS.md` (người điều phối tự ghi) — nghi lỗi code
chỉ đưa vào báo cáo cuối (mỗi dòng: mô tả · TC liên quan).
Tài liệu viết cho **HRM theo code hiện tại** — đọc code ở worktree `develop` (khớp `origin/develop`, đã deploy dev-hrm):
`D:/CompanyProject/hrm/hrm-client/.worktrees/develop`, `D:/CompanyProject/hrm/hrm-api/.worktrees/develop`.
KHÔNG đọc code ở repo chính `hrm-client/`, `hrm-api/` (đang ở nhánh khác). KHÔNG mô tả / đối chiếu ERP.

## 12 màn (thư mục tính từ `hrm-claude-config/hrm/.plans/gop-db/`; STT = cột A sheet Checklist)

| STT | Tên tài liệu (tên file) | Loại | Route FE | Feature đọc design/plan | Đầu ra | TC cũ |
|---|---|---|---|---|---|---|
| 154 | BC phân công phòng phụ trách thương hiệu - hãng SX | bao_cao | `/purchase/reports/assign-department-brands` (menu có `?type=all`) | `bc-phan-cong-phong-thuong-hieu/` | `bc-phan-cong-phong-thuong-hieu/docs/` | — |
| 223 | Bảng cân đối phát sinh công nợ khách hàng | bao_cao | `/finance/customer-debt-balances` | `cong-no-khach-hang/` | `cong-no-khach-hang/docs/bang-can-doi/` | — |
| 227 | Sổ chi tiết công nợ phải trả nhà cung cấp | bao_cao | `/finance/supplier-debt-details` | `so-chi-tiet-cong-no-ncc/` | `so-chi-tiet-cong-no-ncc/docs/` | `so-chi-tiet-cong-no-ncc/testcase/` (khuôn cũ) |
| 230 | Bảng cân đối phát sinh công nợ nhân viên | bao_cao | `/finance/employee-debt-balances` | `bang-can-doi-cong-no-nv/` | `bang-can-doi-cong-no-nv/docs/` | `bang-can-doi-cong-no-nv/testcase/` (khuôn cũ) |
| 311 | Báo cáo chi tiết cẩu hàng bốc xếp theo nhân viên | bao_cao | `/transport/arrange-reports/by-employee-detail` | `van-chuyen-bao-cao/` | `van-chuyen-bao-cao/docs/chi-tiet-cau-hang-nv/` | — |
| 316 | Báo cáo tổng hợp chi phí vận chuyển theo lái xe | bao_cao | `/transport/driver-cost-reports/summary` | `van-chuyen-bao-cao/` (mục "2 báo cáo chi phí vận chuyển theo lái xe") | `van-chuyen-bao-cao/docs/chi-phi-lai-xe-tong-hop/` | — |
| 317 | Báo cáo chi tiết chi phí vận chuyển theo lái xe | bao_cao | `/transport/driver-cost-reports/detail` | như trên | `van-chuyen-bao-cao/docs/chi-phi-lai-xe-chi-tiet/` | — |
| 318 | Báo cáo chi tiết hiệu quả gộp theo chuyến xe | bao_cao | `/transport/trip-gross-reports/detail` | `van-chuyen-bao-cao/` | `van-chuyen-bao-cao/docs/hieu-qua-gop-chuyen-xe/` | `van-chuyen-bao-cao/testcase/` (khuôn cũ, đúng màn này) |
| 322 | Danh mục cảng đến - Cảng đi | danh_muc | `/purchase/ports` | `danh-muc-cang-dkgh/` (plan + khao-sat) | `danh-muc-cang-dkgh/docs/cang/` | — |
| 323 | Danh mục điều kiện giao hàng | danh_muc | `/purchase/shipping-conditions` | `danh-muc-cang-dkgh/` | `danh-muc-cang-dkgh/docs/dieu-kien-giao-hang/` | — |
| 324 | Danh mục địa chỉ lấy hàng | danh_muc (cây 2 tầng NCC ▸ địa chỉ, popup nhiều dòng) | `/purchase/pick-up-addresses` | `danh-muc-cang-dkgh/` (checkpoint 02/12) | `danh-muc-cang-dkgh/docs/dia-chi-lay-hang/` | — |
| 325 | Danh sách loại hình XNK | danh_muc | `/purchase/import-export-types` | `danh-muc-cang-dkgh/` (mục 03/12 + #12407) | `danh-muc-cang-dkgh/docs/loai-hinh-xnk/` | — |

Đầu ra mỗi màn: `SRS - <Tên>.docx`, `HDSD_<Tên>.docx`, `testcase - <Tên>.xlsx` (Tên = cột "Tên tài liệu"; có `/` thì thay `-`),
`out/*.pdf`, các script `gen_srs.py`, `gen_hdsd.py`, `gen_testcase.py`, `capture.js`. Ảnh để trong `hdsd_shots/`, `uml/`, `icons/` (gitignore).
Menu: grep TẤT CẢ file `hrm-client/.worktrees/develop/components/subsystem-menu/*.js` theo route, ghi đủ mọi đường ("Hoặc Menu: …"),
nhãn NGUYÊN VĂN từ file menu. Màn 154 nằm ở `lookup.js` (Tra cứu) — grep thêm.

## Khuôn — đã được user duyệt, CHÉP Y HỆT
- **Báo cáo**: đọc `xuat-tai-lieu-chuyen-doi/BRIEF_DOT2.md` (SRS form quốc gia + quy tắc màn báo cáo của srs-documenter; HDSD gọn +
  PHẦN "ĐỌC BÁO CÁO"). Mẫu đã duyệt gần nhất (đợt 4, cùng nhóm — chép khuôn script từ đây):
  `cong-no-khach-hang/docs/so-chi-tiet/` (sổ chi tiết công nợ), `van-chuyen-bao-cao/docs/cau-hang-nv/`, `.../cau-hang-ncc/`,
  `.../hieu-qua-gop-xe/`, `.../chi-tiet-chuyen-xe/` (báo cáo vận chuyển), `sale-customer-debt-reports/docs/compare/`.
- **Danh mục**: đọc `danh-muc-kho/docs/BRIEF_AGENT.md` (form "Danh mục quốc gia", kể cả mục "Bổ sung sau màn mẫu"). Màn mẫu
  đã duyệt: `danh-muc-kho/docs/warehouses/` — chép khuôn 5 script + dùng `danh-muc-kho/docs/_lib_win.py`, `_capture_login.js`
  (KHÔNG sửa 2 file này). Menu = "Phân hệ Mua hàng => Danh mục => <màn>" theo `purchase.js`. Danh mục Mua hàng có thêm Import Excel,
  In, Lịch sử, Khóa/Mở khóa → đủ chức năng + use case tương ứng.
- Thư viện / quy tắc chung (font, Use Case, Word finalize, chụp an toàn, tự kiểm): `danh-muc-kho/docs/BRIEF_AGENT.md`.
- **SRS** tự đối chiếu tab "SRS" của `hrm-claude-config/hrm/.claude/skills/testcase-documenter/assets/CHECKLIST_TC_SRS.xlsx`
  — mục nào áp dụng mà thiếu thì bổ sung.

## TESTCASE — khuôn chuẩn (03/11/2026), KHÔNG theo phần TC trong BRIEF_DOT2/DOT3 hay gen_testcase cũ
- Đọc `hrm-claude-config/hrm/.claude/skills/testcase-documenter/SKILL.md`.
- Sinh bằng `assets/tc_chuan.py` → `build_chuan(..., loai='bao_cao'|'danh_muc')`; `assets/check_tc.py` phải **0 lỗi**.
- Tham chiếu: `assets/TC_MAU_QUOC_GIA.xlsx` (bắt chước câu chữ) + tab "Testcase" của `assets/CHECKLIST_TC_SRS.xlsx` (mỗi dòng áp dụng
  được có ≥ 1 case). Mẫu đúng khuôn: `cong-no-khach-hang/docs/so-chi-tiet/gen_testcase.py` (báo cáo),
  `danh-muc-kho/docs/warehouses/gen_testcase.py` (danh mục).
- Có TC cũ → chép generator cũ thành `docs/.../gen_testcase_v1.py` (KHÔNG chạy, KHÔNG sửa bản ở `testcase/`), gen mới giữ case nghiệp vụ,
  xếp lại đúng nhóm, rà theo code hiện tại. Báo số case giữ / sửa / thêm / bỏ. Cột KQ thực tế / DNS check để TRỐNG.

## Chụp ảnh — dev-hrm headless riêng; AN TOÀN tuyệt đối
- `pw_dev.js` (`phieu-theo-form-quoc-gia/`) hoặc `danh-muc-kho/docs/_capture_login.js`. ⚠️ Đã gặp 08/12: `openDev` báo
  "navigation interrupted by another navigation to /login" (trang `/` chuyển về `/login` sau networkidle). Gặp thì trong script của mình
  tự đăng nhập: `goto(DEV + '/login')` → chờ `input[type=password]` → điền email/mật khẩu (lấy trong `pw_dev.js`) → Enter → chờ URL rời
  `/login` → lưu storageState vào `.dev_state.json` thư mục đầu ra.
- Tài khoản dev đã kiểm 08/12: mở được cả 12 màn, danh mục có đủ Tạo mới / In / Xuất Excel / Import Excel.
- Không bấm xác nhận Lưu / Xoá / Khoá / Mở khoá / Import. Được Tìm kiếm, mở popup (chụp rồi Đóng/Huỷ), hộp xác nhận (chụp rồi Huỷ),
  Xuất Excel, xem trước In, chọn file Import tới bước kiểm tra (KHÔNG bấm Import). Thiếu dữ liệu / lịch sử → đổi tạm trên trình duyệt +
  ghi rõ ảnh giả lập. Chờ dữ liệu nạp ≥ 3 s sau khi lọc. XEM LẠI mọi ảnh bằng Read.
- Xong XOÁ file `.dev_state.json` trong thư mục đầu ra.
- Ảnh, file tạm chỉ để trong thư mục đầu ra của màn mình hoặc scratchpad — KHÔNG tạo thư mục ngoài `D:\CompanyProject\hrm` (đợt 4 có agent
  tạo nhầm `D:\c`).
- Word: mỗi agent mở Word riêng qua `word_finalize.ps1`, chỉ đóng đúng PID của mình; KHÔNG kill Word/node/python theo tên.

## Tự kiểm trước khi báo xong
Render PDF, XEM bằng Read: bìa, mục lục, 1 chức năng chính, Phần quy tắc nghiệp vụ (SRS); bìa, tổng quan, Phần 1, PHẦN đọc báo cáo / thêm mới
(HDSD). Mục lục đã cập nhật (không còn chữ của khuôn: assert trong generator), font chỉ Times New Roman, mọi run trong bảng 13pt.
`check_tc.py` 0 lỗi.

## Báo cáo cuối (NGẮN)
Mỗi màn: đường dẫn 3 file + số trang SRS/HDSD; số TC (+ giữ/sửa/thêm/bỏ nếu có TC cũ) + check_tc 0 lỗi?; nghi lỗi code (mô tả · TC);
chỗ chưa chắc; ảnh giả lập.
