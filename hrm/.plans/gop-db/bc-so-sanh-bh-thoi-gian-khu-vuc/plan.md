# Plan — Báo cáo so sánh số liệu bán hàng theo thời gian chi tiết theo khu vực

## Phase 1 — BE (hrm-api, Modules/Sale)
- [x] Service `CompareContractByProvinceReportService` (tham số + 422, tập 1311, hợp đồng ứng viên, doanh thu hàng hóa / dịch vụ / phụ lục, gom tháng, filter-options)
- [x] Print service + blade in + Excel export + blade Excel (tiêu đề 2 tầng, chọn nhóm cột)
- [x] Controller + route `v1/sale/reports/compare-contract-by-province` + `checkPermission` mã mới
- [x] Catalog `sale.php`: mã mới (scopes 1-4, platforms hrm)
- [x] Đối chiếu ERP chạy thật trên DB local (3 chỉ tiêu) + SQL độc lập giải thích từng khoản lệch; phạm vi; 422; 403; tối ưu (~15,8s → ~2,6s)

## Phase 2 — FE (hrm-client)
- [x] `pages/sale/compare-contract-by-province-report/index.vue` + CcpSummary + CcpTable
- [x] Menu `sale-hub.js` → link + quyền
- [x] Verify trình duyệt 1366px: mở màn chưa chọn tỉnh, chọn 2 nhóm tỉnh, Đến tháng < Từ tháng (không gọi API), In bỏ 1 nhóm cột (3 chỉ tiêu kiểm qua API)

## Phase 3 — Bàn giao
- [x] Commit nhánh feat, cập nhật STATUS

### Checkpoint — 2026-11-18 (xong, chưa push)
Vừa hoàn thành: BE + FE + verify. ERP chạy thật trên DB local: SL khách / SL HĐ khớp từng tháng; giá trị lệch đúng bằng các lỗi đã
sửa (SQL độc lập HN 8/2025: hàng hóa 162,493,873,773.60 = HRM, × dòng quyết toán = ERP; dịch vụ UNION = ERP, UNION ALL + phụ lục = HRM).
403 với TK không quyền. Quyền local chỉ chèn tạm rồi đã gỡ — DB local CHƯA catalog-sync. Commit api `f83969b1d`, client `2965ae963`.
Bước tiếp theo: user check → push + merge `develop` (conflict 1 dòng `sale-hub.js`, giữ cả 2 link). Deploy `permission:catalog-sync` + cấp mã.
Blocked:

### Checkpoint — 2026-11-18 (đã lên develop)
Vừa hoàn thành: push nhánh feat + merge `develop` (api `370229d99`, client `56c226264`) — merge trong worktree tạm từ `origin/develop`
(worktree `develop` local có commit chưa push + file sửa dở của người khác, không đụng). Conflict `sale-hub.js` giữ cả 2 link.
Bước tiếp theo: user check trên dev; deploy `permission:catalog-sync` + cấp mã ở `/admin/roles`.
Blocked:

## Ngày 20/11/2026 (@junfoke)
- [ ] 20/11/2026 — Đang xử lý lỗi QA #12245 – #12249 (chung với plan `bc-so-sanh-bh-khu-vuc-theo-thoi-gian`). Riêng màn này: SL KH và SL HĐ đã khớp ERP, chỉ cột Giá trị lệch vì ERP join dòng quyết toán làm nhân doanh thu nhiều lần, UNION làm rơi dòng trùng và đảo biến phụ lục ⇒ user chốt giữ cách tính HRM, phản hồi QA kèm số đối chiếu. Phần giao diện / bộ lọc đang sửa, chưa commit.

## Ngày 21/11/2026 (@junfoke)
- [x] 21/11/2026 — Lỗi #12245 – #12249 xong, lên `develop` (client `3b79eb4f0`, api `375bc2142`) — phần chung 2 màn ghi ở plan `bc-so-sanh-bh-khu-vuc-theo-thoi-gian`. Riêng màn này (#12248, #12249): thêm phân trang; số 0 hiện "0", tỷ lệ hiện "0%" như ERP, đồng bộ cả bản in + Excel; popup bấm số ở khối tóm tắt chạy ~5s ở local (bằng thời gian chạy chính báo cáo).

## Phase 4 — Phản hồi QA 23/11 (popup chi tiết + giá trị gồm phụ lục) — nhánh `fix/bc-so-sanh-popup-chi-tiet`
- [x] BE: phụ lục gộp vào HĐ gốc (+ bổ sung / − giảm, mọi loại, từ Có hiệu lực) — trait `ComparesContractAnnexes`
- [x] BE: item-list nhận ô (tỉnh / tháng) + trả NVKD, Phòng ban
- [x] FE: ô số 2 nhóm bấm mở popup danh sách hợp đồng; popup thêm cột NVKD + Phòng ban; cập nhật chú thích ⓘ
- [x] Đối chiếu SQL độc lập (spec mục 7)
- [x] Verify trình duyệt 1366px (ô Hà Nội BC1 = 3.105 HĐ; ô Tháng 8 BC2 = 594 HĐ; popup vừa khung) + commit api `3208dfc10`, client `73eb621ce`
- [x] Verify giao diện bằng ảnh 1366px (sửa popup dòng TỔNG tràn ngang, client `fc7402553`)
- [x] Lên develop 23/11 (api `f466a38c8`, client `d9e13c2b2`)

## Ngày 30/11/2026 (@junfoke)
- [x] 30/11/2026 — Lỗi #12320 #12324 (số liệu lệch ERP): đối chiếu code 2 bên — phần lớn do ERP sai, HRM không làm theo: BC theo thời gian chi tiết theo khu vực ERP nối thêm bảng quyết toán hoa hồng nên giá trị HĐ bị cộng lặp 2–6 lần (số đếm vẫn đúng); BC theo khu vực chi tiết theo thời gian ERP lọc nhầm trạng thái 2 (HĐ Chờ duyệt + phiếu bảo hành giá 0). Lỗi thật của HRM đã sửa: phụ lục tạo SAU kỳ bị cộng ngược vào tháng HĐ gốc ⇒ chỉ cộng phụ lục tạo đến hết ngày cuối kỳ (local tháng 11/2025: 824 tỷ → 153 tỷ). Đã soạn ghi chú gửi QA (cách test: dùng tháng gần đây).
- [x] 30/11/2026 — Lỗi #12323: tỷ lệ chênh lệch tính như ERP (so sánh ÷ cố định × 100, vd 819/2.495 = 32.83%), sửa cả chú thích ⓘ; số khối tổng hợp 20px → 16px (cả 2 BC); bảng theo khu vực co 1.750px → 1.520px, khung 1.600px hết thanh cuộn ngang.
- [x] 30/11/2026 — Lỗi #12321 #12322 (popup chi tiết dùng chung `CompareContractItemListModal`): bỏ "Bạn đang xem:", thêm nút × ô tìm; bỏ sắp xếp mặc định giảm dần theo giá trị (BE trả thứ tự tự nhiên: KH theo tên, HĐ theo ngày); Số HĐ thành link (HĐ dịch vụ mở HRM, HĐ bán hàng mở ERP, BE trả thêm `contract_id`); "Doanh thu hợp đồng" → "Giá trị hợp đồng"; ô chọn số dòng to lên — sửa ở vỏ chung nên mọi popup báo cáo đổi theo; giữ 20 dòng theo #12310, không về 10 như QA ghi.
  - Api `3cc3b9d75`, client `f78038f0a` (develop, đã push). Kiểm trình duyệt cả 2 BC + popup. Rủi ro chưa xử lý: chưa loại phiếu bảo hành ở nhánh HĐ dịch vụ (dữ liệu hiện chưa ảnh hưởng).
- [x] 30/11/2026 — Lỗi #12342: [ERP => HRM] - Báo cáo so sánh số liệu bán hàng theo thời gian chi tiết theo khu vực — popup danh sách khách hàng mỗi lần gõ tìm BE tính lại cả năm hợp đồng (~1,3s) ⇒ tối ưu còn ~2–14ms; FE giữ thanh phân trang khi đang tải lại. Sửa local worktree develop (api `CompareContractByProvinceReportService.php`, client `CompareContractItemListModal.vue`), **CHƯA commit**.

## Ngày 01/12/2026 (@junfoke)
- [x] 01/12/2026 — Lỗi #12342: chốt cách tối ưu — `report()` lưu danh sách HĐ của lần mở báo cáo vào cache 10 phút (khoá theo người dùng + điều kiện lọc), popup `itemList()` dùng lại thay vì tính lại cả kỳ ⇒ mỗi lần gõ tìm ~2–14ms; FE truyền `:loading="loading && !rows.length"` để thanh phân trang không biến mất khi tìm (đo 40/40 mẫu). Commit + push `develop`: api `0c855a522`, client `736462010`. Ghi chú gửi QA: giữ 20 dòng/trang theo #12310 (không về 10); ô tìm khớp đúng chữ gõ (gõ không dấu chỉ ra tên viết không dấu).
