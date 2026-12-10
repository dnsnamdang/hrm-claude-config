# Đợt Redmine 10/12/2026 — 32 vé Mới + 1 Phản hồi (#12496)

Nguồn vé: scratchpad phiên bd9f0ec7 / 135974860491 `rm/v/<id>.txt` + `img<id>/`. Brief agent: `rm/BRIEF.md`.
User chốt 10/12: sửa THẲNG repo chính nhánh gop_db (không worktree, không develop).

## Nhóm (7 agent song song)
| Nhóm | Màn | Vé |
|---|---|---|
| G1 | PXK DS + PXH tạo (toast) + PNH nhập ghép | PH 12496 · 12539 12629 12636 |
| G2 | YC hỏi giá + YC hỏi giá vận chuyển | 12541 12542 12543 12545 12546 |
| G3 | YC đặt hàng mua ngoài | 12547 12548 12549 12551 12552 12553 12554 12555 |
| G4 | YC đặt hàng | 12556 12557 12558 |
| G5 | Báo cáo (thu nhập BH, thưởng, CSKH, công nợ QH) | 12530 12531 12533 12593 12594 |
| G6 | YC hãng bảo hành + YC xuất bán hàng mượn | 12613 12617 12628 12624 12625 12627 |
| G7 | Cập nhật nhanh hàng hóa + HT dịch vụ HĐBH | 12550 12559 |

## STATUS
- [x] 7 nhóm code
- [x] Rà diff + câu hỏi user
- [x] Commit + push gop_db 10/12 (hrm-api 947ba3bae, hrm-client 284d72db3)
- [x] Redmine: 32 vé -> Code xong chờ test kèm ghi chú QA (10/12). #12555 giữ Mới, chờ trả lời câu hỏi logo. 10/12 user chốt: logo đổi theo bản in danh sách /finance/inventory-imports (ảnh tiêu đề companies.header phủ ngang) — ✓code InlandOrderRequestPrintService (adjustTemplate bước 0 + trait PrintsCompanyLetterhead), ✓push gop_db 3d19d054c + Redmine Code xong chờ test.

## Deploy prod
- Chạy migration 2026_12_10_000001 (nới NOT NULL nháp YC đặt hàng mua ngoài)
- permission:catalog-sync (mã thu_yeu_cau_hang_bao_hanh.view + phieu_yeu_cau_hang_bao_hanh.view thêm platform hrm)

## Để sau
- Port màn "Lập xác nhận bảo hành" (đang mở ERP)
- [x] Cảnh báo thu nợ đến hạn: Tổng giá trị < Còn phải thu — 10/12 ✓code+test, ✓push gop_db 3d19d054c + Redmine Code xong chờ test. Gốc: cột Tổng giá trị (HRM tự thêm, ERP không có) cộng giá trị CHÍNH HĐ có dòng sổ 131; HĐ dự án (type 4) ghi sổ ở HĐ gốc còn giá trị nằm ở PLBS type 5 không có bút toán (8148: gốc 0.38 tỷ, PLBS 471 tỷ). Sửa `CustomerDebtDueWarningReportService::contractValues()` = gốc + PLBS − PLG (bỏ PL trạng thái 1/2/4/5; WR bỏ 0/1/2/11). Prod 1133 HĐ: tổng cũ 175 tỷ → mới 969 tỷ, nợ 648 tỷ; còn 2 HĐ nợ > giá trị là dữ liệu thật (16305 xuất vượt, 22076 lệch 2.200đ). Còn phải thu không đổi (khớp ERP). Ngỏ: màn Công nợ quá hạn cột Tổng giá trị cũng chỉ lấy giá trị HĐ gốc — chưa sửa.
- Quyết định đã áp: giữ mã TPE.TYCHBH, giữ tên "Thư yêu cầu hãng bảo hành", bỏ min-height 1550px toàn cục

### Checkpoint — 2026-12-10 (wrap up tự động)
Vừa hoàn thành: tất cả nằm trên nhánh gop_db, đã push — api `947ba3bae` (loạt vé), `3d19d054c` (#12555 logo bản in), `c3ee79128` (cảnh báo công nợ Tổng giá trị); client `284d72db3`. 33/33 vé đã chuyển sang Redmine "Code xong chờ test". Quyết định user 12:06: YCXBHM giữ loại Hàng bán; #12547 không sửa (ERP không có `?type=all` thì chỉ hiện phiếu của mình); 17 màn báo cáo dùng chung layout `V2BaseReportTable`.
Đang làm dở: —
Bước tiếp theo: khi deploy prod phải chạy migration `2026_12_10_000001` + `permission:catalog-sync`; theo dõi kết quả QA trên Redmine; xem lại `CustomerDebtOverdueReportService` (Tổng giá trị).
Blocked: —
