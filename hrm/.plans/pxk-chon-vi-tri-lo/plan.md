# PXK HRM — chọn Vị trí / Lô như ERP (thay vì liệt kê hết)

Yêu cầu user 08/12/2026 (ảnh màn `/finance/warehouse-exports/create?warehouse_export_request_id=44068`):
"phiếu xuất kho lại hiển thị hết vị trí… nhiều vị trí thì kéo dài xuống quá, sửa về giao diện ERP tức là cho chọn".

Worktree: `HRM/.worktrees/hrm-client-pxkpos`, nhánh `fix/pxk-chon-vi-tri` (từ origin/develop 76627e834). Chỉ FE — BE đã trả `available_positions`.

## ERP tham chiếu
TanPhatDev `warehouse_exports/form.blade.php` + `WarehouseExportLot(Detail).blade.php`: mỗi hàng 1 dòng chi tiết,
chọn Vị trí (popup) → Lô (popup, vị trí 1 lô thì tự điền), chặn trùng lô ("Thông tin đã tồn tại"), "+ Thêm", nút x xoá dòng.

## Quyết định
- HRM dùng `V2BaseSelect` (dropdown) thay popup ERP — dữ liệu vị trí/lô của 1 hàng đã có sẵn, ít dòng.
- Nút xoá dòng + link "Thêm vị trí": copy pattern `pages/finance/warehouse-imports/components/LotEditor.vue:76-86` (PNK).
- Màn Lập: 1 dòng trống; hàng chỉ có đúng 1 vị trí+lô thì chọn sẵn + điền SL (≤ tồn). Hàng không còn tồn → "Không có vị trí còn tồn".
- Chọn lô mà SL đang trống → điền phần SL đề nghị còn lại (≤ tồn). Không sửa SL user đã gõ.
- Màn Sửa: hiện các dòng đã lưu (qty>0); dòng đã lưu nay hết tồn vẫn là 1 lựa chọn (available 0).
- Có SL mà thiếu vị trí/lô → "Bắt buộc phải nhập" dưới ô, chặn lưu (`rowsInvalid`).
- Màn Chi tiết (readonly) giữ nguyên.

## File sửa
- `utils/warehouse-export/pxkRows.js`: `sameSlot`, `lotKey`, `slotsFromPositions`, `emptyDetail`, `initialDetails`, `detailMissingSlot`; `rowsInvalid`/`buildLotsPayload` bỏ qua dòng chưa chọn lô.
- `components/warehouse-export/PxkProductTable.vue`: 2 ô chọn, cột xoá, dòng "Thêm vị trí".
- `pages/finance/warehouse-exports/create.vue`, `_id/edit.vue`: dựng `slots` + `details`.

## Chưa làm (hỏi user)
- `pages/finance/warehouse-exports/_id/re-export.vue` (xuất lại) và `pages/finance/warehouse-reimports/create.vue` (nhập lại) cũng liệt kê vị trí.

## STATUS
- [x] Code 4 file, compile template sạch (worktree không có eslint)
- [x] Chạy thử util bằng node (6 ca: dòng trống, SL thiếu vị trí, lô rỗng, vượt tồn, 1 slot tự chọn, hết tồn) — đúng
- [ ] Kiểm Playwright — 08/12 chạy Nuxt thứ 2 (cổng 3001) làm máy 16GB quá tải (load ~400, swap 14GB) → đã tắt.
  KHÔNG chạy Nuxt thứ 2 song song; kiểm khi được phép tạm dùng cổng 3000. ĐNXK local để kiểm: 30759 (4 vị trí), 30371 (5).
  `.env` worktree đã đổi DEV_SERVER_PORT=3001 (gitignore).
- [x] Commit + rebase (gộp import `leaveOnSourceLoadError` #12538) → ✓push develop hrm-client 5c675a962 (08/12, user yêu cầu). CHƯA gop_db, CHƯA kiểm trình duyệt.

### Checkpoint — 2026-12-08 17:30 (wrap up tự động)
Vừa hoàn thành: code 4 file FE trong worktree `HRM/.worktrees/hrm-client-pxkpos` (nhánh `fix/pxk-chon-vi-tri`); compile template sạch, chạy thử util `pxkRows` đúng 6/6 trường hợp. CHƯA commit, CHƯA push.
Đang làm dở: chưa kiểm được Playwright. Nuxt thứ 2 (cổng 3001) làm máy quá tải nên đã tắt.
Bước tiếp theo: khi dùng được cổng 3000, mở màn Lập PXK với PDNXK-30759 (4 vị trí) và 30371, kiểm cả màn Sửa → hỏi user commit/push và có sửa luôn màn xuất lại / nhập lại không.
Blocked:
