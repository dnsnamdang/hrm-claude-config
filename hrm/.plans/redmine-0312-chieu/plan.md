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
- [ ] Hỏi user các mâu thuẫn (đã gửi 03/12, chờ trả lời)
  - Vé bỏ ngỏ chờ chốt: 12381, 12414/12415/12389 (tab bốc xếp), 12411 (Lưu và tiếp tục), 12438 (X xoá ô nhập), 12424 (trường ngoài ERP), 12421/12426 (màu trạng thái ngoài 9 mã chuẩn)
- [ ] Rà chéo + test tuần tự + commit/push + Redmine

### Checkpoint — 2026-12-03 17:16
Vừa hoàn thành: 6 nhóm A–F (agent song song) đã sửa code #12411–#12447 + phản hồi #12377 #12378 #12381 #12383 #12386 #12389 — CHƯA commit, chưa phpunit tuần tự, chưa kiểm trình duyệt. Code đang nằm uncommitted ở hrm-api / hrm-client nhánh develop.
Đang làm dở: chờ user trả lời ~14 câu hỏi (tab Bốc xếp vs khối riêng #12415↔#12374, #12381, nút X #12438, #12431, #12437, #12435, backfill approved_time 6 phiếu…).
Bước tiếp theo: chốt câu trả lời → rà chéo → test tuần tự (không chạy phpunit song song) → commit/push develop → cập nhật Redmine.
Blocked: chờ user trả lời câu hỏi.
