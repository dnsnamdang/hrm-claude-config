# Đợt Redmine 03/12/2026 chiều — vé Mới #12411–#12447 + Phản hồi

Nguồn vé: scratchpad phiên 8c29973e `rm/v/<id>.c.txt` + `img<id>/`. Brief agent: `rm/BRIEF.md`.
Quy tắc user: yêu cầu mâu thuẫn giữa các lần → hỏi user; luồng xuất hàng HĐ mới phải giống xuất bán hãng, QA đòi khác → hỏi user.

## Nhóm
| Nhóm | Màn | Vé |
|---|---|---|
| A | PXK warehouse-exports | 12411 12412 12413 12414 12420 12436 12438 12439 12441 12442 12443 · 12389 |
| B | PXH product-exports | 12415 12416 12417 12444 12445 12446 12447 · PH 12377 |
| C | YCXH product-export-requests | 12425 12429 12431 12434 · PH 12386 |
| D | ĐNXK warehouse-export-requests | 12435 · PH 12378 12381 12383 |
| E | YCXBHM / PXBHM | 12418 12419 12421 12424 12426 12427 |
| F | BC thị trường theo hàng hoá + BC KH theo thời gian CSKH | 12430 12432 12433 12437 12440 |

## Mâu thuẫn đã biết
- #12415 (Trang) "Bốc xếp để sang tab như ERP" ↔ #12374 (Hằng, 01/12) "cụm này tách ra k chia tab" (đã làm 3 khối) → HỎI USER.

## STATUS
- [x] A · [x] B · [x] C · [x] D · [x] E · [x] F (6 agent song song, 03/12 chiều) — code chưa commit, php -l sạch
- [x] Hỏi user các mâu thuẫn — user chốt 04/12 (xem "Quyết định đã chốt")
- [x] Làm theo chốt: bỏ icon "File đính kèm" toàn project · #12431 màu chữ · #12411 Lưu và tiếp tục · #12437 bỏ "Bạn đang xem" màn CSKH theo NV
- [x] Push develop 04/12: hrm-api 941788995 · hrm-client 9a201f104 (rebase gộp conflict nút footer với #12423 fe07d7507 — giữ `class="mb-2"`). CHƯA gop_db.
- Test: BorrowSellRequestDraftTest OK 7/7 · Phase39 skip 17 (DB local thiếu HĐ mẫu) · MarketCommodity BaseLinesTest OK 7/7 (chạy lại sau khi dọn role ZZTEST-MC-* sót local, ~24 phút)
- [x] Redmine 40 vé → "Code xong chờ test" 04/12 (ghi chú: scratchpad rm/notes0412)

## Quyết định đã chốt (user 04/12/2026)
- Bốc xếp/Vận chuyển (#12415/#12414/#12389): GIỮ tách khối, không chia tab (theo #12374).
- #12381: giữ như ERP (không ẩn khối KH). #12424: giữ như ERP (không thêm Loại/Cần lắp đặt/khối KH).
- #12429: giữ thứ tự hiện tại. #12430: không bắt buộc lọc hàng hoá. #12432: giữ thiết kế 01/12. #12438: không làm nút X.
- #12421/#12426: giữ màu trạng thái theo QA.
- #12431: ô KH tự điền nhánh HĐ mới chữ #1e2530 = `.ro-value` HĐ hãng (class `autofill-text`, ProductExportRequestForm.vue).
- #12411: thêm "Lưu và tiếp tục" màn Lập PXK (`saveAndContinueMixin`, ghi đè `afterSaveRedirect`: xoá ô nhập + tải lại ĐNXK, hết hàng thì về DS). ERP không có nút này.
- Icon trước "File đính kèm": BỎ ở mọi màn (V2BaseAttachmentSection, FileAttachmentTable, AttachmentSection BPR/AAR); gỡ override hiện lại icon ở YCXH.
- #12437: bỏ "Bạn đang xem" cả màn CSKH theo NV (CcbeItemModal).
- #12435: khung đỏ = ô "Địa chỉ giao" trống (KH 32188 có địa chỉ giao) → đã sửa `resolveDeliveryPlace` (YCXH → HĐ HRM delivery_address → báo giá; như HĐ hãng). HĐ trống địa chỉ giao thì vẫn trống.
- #12425: phiếu 3/12 là mới — nguyên nhân code duyệt không ghi approved_time (đã sửa mọi nhánh); không backfill, QA test phiếu duyệt mới.

### Checkpoint — 2026-12-03 17:16
Vừa hoàn thành: 6 nhóm A–F (agent song song) đã sửa code #12411–#12447 + phản hồi #12377 #12378 #12381 #12383 #12386 #12389 — CHƯA commit, chưa phpunit tuần tự, chưa kiểm trình duyệt. Code đang nằm uncommitted ở hrm-api / hrm-client nhánh develop.
Đang làm dở: chờ user trả lời ~14 câu hỏi (tab Bốc xếp vs khối riêng #12415↔#12374, #12381, nút X #12438, #12431, #12437, #12435, backfill approved_time 6 phiếu…).
Bước tiếp theo: chốt câu trả lời → rà chéo → test tuần tự (không chạy phpunit song song) → commit/push develop → cập nhật Redmine.
Blocked: chờ user trả lời câu hỏi.

### Checkpoint — 2026-12-04 17:15 (wrap up tự động)
Vừa hoàn thành: làm theo quyết định user chốt; #12435 sửa địa chỉ giao; push develop api `941788995`, client `9a201f104`; BaseLinesTest 7/7 sau khi dọn role ZZTEST-MC-* sót local; 40 vé Redmine → "Code xong chờ test" kèm ghi chú QA.
Đang làm dở: —
Bước tiếp theo: kiểm trình duyệt #12431/#12411/#12437; gộp gop_db khi user yêu cầu; theo dõi phản hồi QA.
Blocked: —
