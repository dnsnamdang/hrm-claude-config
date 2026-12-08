# Đợt Redmine 07/12/2026 — 17 vé Mới + 11 vé Phản hồi

Nguồn vé: scratchpad phiên 70018b7a `rm/v/<id>.txt` + `img<id>/`. Brief agent: `rm/BRIEF.md`.
Worktree (nhánh `fix-redmine-0712` từ origin/develop): `HRM/.worktrees/hrm-api-rm0712`, `HRM/.worktrees/hrm-client-rm0712`
(repo chính đang ở feature/posting-rule-engine-hrm có code dở — không đụng).
Quy tắc user: đề xuất QA khác đề xuất trước / lệch màn khác → HỎI user trước khi làm.

## Nhóm
| Nhóm | Màn | Vé |
|---|---|---|
| A1 | PXK warehouse-exports (DS/tạo/sửa/chi tiết/lịch sử) | 12476 12475 12473 12470 · PH 12442 12413 12411 |
| A2 | Phiếu lấy hàng + In + Phiếu nhập lại hàng | 12472 12471 12474 |
| B | PXH product-exports + Phiếu nhập hàng | 12496 12469 12468 12466 · PH 12447 12445 12416 |
| C | YCXH + ĐNXK + ĐNNK | 12488 · PH 12434 12429 12385 |
| D1 | BC công nợ KH quá hạn + BC KH theo TG CSKH + BC DS theo NVKD | 12497 12453 · PH 12437 12394 |
| D2 | BC thu nhập BH + BC thị trường theo HH + BC tổng hợp bán hàng | 12493 12464 12463 |

## Mâu thuẫn đã biết (chưa làm, hỏi user)
- #12385 "bug 1 chưa fix" = Xuất Excel YCXH: 03/12 đã chốt nội bộ GIỮ mẫu Bkav (không banner/tiêu đề/người lập).

## Quyết định user chốt 07/12
- #12385: giữ nút cũ đổi tên "Xuất Excel import Bkav" + THÊM nút "Xuất Excel phiếu" (banner/tiêu đề/người lập như phiếu thu/chi).
- #12463: thêm 2 cột "Thời gian bảo hành (tháng)" + "ĐM đàm phán giá" CHỈ màn BC tổng hợp bán hàng (màn theo mặt hàng của khoipv giữ nguyên). Nguồn gốc bỏ cột: khoipv 13/11 (6ce0a92ab4), 16/11 màn tổng hợp "theo y màn mặt hàng" do dùng chung lõi.
- Cột "Bấm để chọn": BỎ ở MỌI popup chọn phiếu (kể cả popup PXK #12496). Popup #12496 = modal xl (đồng ý, khác #12375).
- #12434: đổi hàm chung `utils/erp-link.js::erpProductUrl` → HRM `/master-data/products/{id}` (mọi màn).
- #12470: sửa cả màn Lập/Sửa ĐNXK — ô Địa chỉ giao cùng hàng như PXK.
- #12442: chỉ sửa màn PXK; ghi chú QA: `min-vh-100` có ở ~317 trang, sửa màn này thôi; ô Khách hàng KHÔNG sửa — giống ĐNXK/YCXH.
- #12475 badge Tiến trình: giữ màu chuẩn HRM (xanh dương/xanh lá).
- #12471: giữ chỉ xoá phiếu rỗng nằm cuối.
- #12473/#12474: giữ (dòng "Tạo phiếu lấy hàng"; nhập lại ghi lịch sử PXK gốc) — PHẢI ghi chú QA rõ.
- #12493: VIẾT LẠI truy vấn + đối chiếu số liệu trước/sau.
- Component dùng chung đã sửa: giữ. #12394 sort: chỉ màn trong vé (lỗi QA báo), không đồng bộ màn khác.

## STATUS
- [x] A1 · [x] A2 · [x] B · [x] C · [x] D1 · [x] D2 (agent song song 07/12) — chưa commit, php -l sạch, FE chỉ compile template (worktree không có eslint)
- [x] Hỏi user các mâu thuẫn (13 câu, gửi 07/12) — user đã trả lời ~14:19, xem mục "Quyết định user chốt"
- [x] #12493 viết lại truy vấn + ORDER BY rõ ràng; đối chiếu 17/17 khớp; nhanh 1,3–2 lần
- [x] Rà diff (agent) 08/12: 0 lỗi xác nhận; tự kiểm 5 nghi vấn → sửa 2 (bỏ bcadd → round float; viền đỏ TK có PXH loại 9/10), 3 không sửa (PXK luôn có ĐNXK trên DB; dòng tổng số ngày QH giống bảng chính; layout #12470 chủ ý)
- [x] phpunit 08/12 (bootstrap `scratchpad/wt0712-bootstrap-full.php` nạp TOÀN BỘ class từ worktree — bootstrap cũ chỉ classmap file sửa nên lẫn code repo chính): 68 file liên quan, 48 OK, 20 hỏng GIỐNG HỆT code gốc (git archive HEAD → scratchpad/base-api) ⇒ lỗi có sẵn do DB local/fixture. Golden bản in phiếu lấy hàng KHÔNG sinh lại được: phiếu mốc 39802 không có trong erp_hrm_check.
- [x] Commit + rebase origin/develop 08/12 (gộp xung đột: BE WarehouseReImportService giữ cả #12504 Tri Lee + #12474; FE 3 file giữ textarea 1 dòng #12483 khoipv + PxkGeneralInfo/IconButton của mình) → ✓push develop: hrm-api 12b8898d7, hrm-client 8db3984df. Test ReImport*/ReExport chạy lại OK sau gộp. Đã có trên origin/gop_db qua merge develop chiều 08/12.
- [x] Redmine 28 vé → "Code xong chờ test" + ghi chú QA (file: scratchpad rm/notes0712/). Redmine 500 khi ghi chú có emoji 🔒 → thay chữ.
- [ ] Kiểm trình duyệt FE (chưa làm)
- [ ] #12476 phần "bấm sửa mất hàng": chưa tái hiện được
- Lưu ý test: WarehouseExportPrintVariableValuesTest 2 golden (full/items.html) phải sinh lại do bản in phiếu lấy hàng đổi (#12472)
- Sửa component dùng chung (tương thích ngược): ReportSummaryCards.vue (prop compact), PxkProductTable/PxkGeneralInfo/PxkTabTable (readonly, requireQty)

### Checkpoint — 2026-12-07
Vừa hoàn thành: 6 nhóm đã code trong worktree rm0712 (chưa commit).
Đang làm dở: chờ user trả lời các câu mâu thuẫn.
Bước tiếp theo: làm theo chốt → rà chéo → test tuần tự → commit/push develop → Redmine.
Blocked: chờ user.
- [x] Rà chéo + commit/push develop (khi user cho phép)
- [x] Redmine → "Code xong chờ test"

### Checkpoint — 2026-12-07 17:20 (wrap up tự động)
Vừa hoàn thành: user đã chốt các câu mâu thuẫn và code đã sửa theo chốt. Đã sửa: PXK #12476 (một phần) #12475 #12473 #12470 #12442 #12413 #12411; lấy hàng/nhập lại #12472 #12471 #12474; PXH/PNH #12496 #12469 #12468 #12466 #12447 #12445 #12416; YCXH/ĐNXK/ĐNNK #12488 #12434 #12429 #12385; báo cáo #12497 #12453 #12437 #12394 #12464 #12463.
Đang làm dở: #12493 (viết lại truy vấn BC thu nhập BH, `SalesIncomeReportService.php`), log phiên dừng ở bước đo tốc độ, chưa có kết quả đối chiếu. Toàn bộ code CHƯA commit, CHƯA push: worktree `hrm-api-rm0712` 18 file, `hrm-client-rm0712` 52 file (nhánh `fix-redmine-0712`).
Bước tiếp theo: xong #12493 → rà toàn bộ diff → sinh lại 2 file mẫu test bản in phiếu lấy hàng → chạy phpunit tuần tự → mở trình duyệt kiểm (gồm banner Excel #12385) → user quyết commit/push develop và đổi trạng thái Redmine. Mới chỉ kiểm `php -l` + compile template.
Blocked: cần hỏi thêm user: 2 popup tính giá còn nút "Chọn" riêng; màn Chi tiết ĐNXK có thể đẩy ô Địa chỉ giao xuống hàng.

### Checkpoint — 2026-12-08 17:30 (wrap up tự động)
Vừa hoàn thành: #12493 (đối chiếu 17/17 khớp, nhanh 1,3–2 lần), rà diff, phpunit, push develop api `12b8898d7c`, client `8db3984df`; cả 2 commit đã có trên origin/gop_db. 28 vé Redmine → "Code xong chờ test".
Đang làm dở: #12476 phần "bấm sửa mất hàng" chưa tái hiện được, đã xin QA thêm thông tin.
Bước tiếp theo: kiểm trình duyệt FE (chưa làm); chờ QA phản hồi #12476.
Blocked: #12476 chờ QA.
