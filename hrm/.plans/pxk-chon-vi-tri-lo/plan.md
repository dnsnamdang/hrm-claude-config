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

## Đợt 2 (user "có" 08/12): màn Xuất lại
- Tách bộ hàm chọn vị trí/lô ra `utils/mixins/pxkSlotPickerMixin.js` (PxkProductTable + re-export.vue dùng chung; đổi tên `canAdd`/`addDetail` → `canAddSlot`/`addSlotDetail`).
- `re-export.vue`: `slots` + `initialDetails`, 2 ô chọn + nút xoá + "Thêm vị trí", thiếu vị trí/lô → "Bắt buộc phải nhập" + chặn gửi; payload bỏ dòng chưa chọn lô.
  BE `reExportData` không trả `lot_number` → nhãn lô "Lô nhập #id" (`lotLabel`), giống cách màn này hiện cũ.
- Màn Nhập lại (`warehouse-reimports/create.vue`) KHÔNG sửa: chỉ hiện vị trí/lô của PXK gốc (không phải mọi vị trí còn tồn), payload chỉ `warehouse_export_id` + note, BE tự trả về đúng vị trí đã xuất → không có gì để chọn.
- [x] compile template 2 file sạch; chạy thử mixin bằng node đúng. [x] ✓push develop hrm-client 43c3dd97d (08/12). [ ] Playwright. CHƯA gop_db.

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
- [x] ✓push gop_db hrm-client e23a6184e (cherry-pick 5c675a962 + 43c3dd97d, 08/12).

## Đợt 3 (10/12/2026) — gõ SL < đề nghị không thêm dòng, không có "Thêm vị trí"
User báo (PXK xuất mượn, hàng chỉ 1 vị trí/lô): gõ SL xuất 5 < đề nghị 10 không tự thêm dòng, không có nút thêm vị trí.
Gốc: `pxkSlotPickerMixin` — `fillRemainder` chỉ thêm dòng khi còn vị trí/lô chưa dòng nào chọn; `canAddSlot` chỉ khi số dòng < số vị trí-lô.
ERP: create.blade `d.qty` ng-blur `checkQty()` LUÔN đẩy dòng phần còn thiếu; form.blade (Sửa/Xuất lại) "+ Thêm" luôn hiện.
Sửa: `fillRemainder(row, d, fromQty)` — gõ SL (màn Lập, autoSplit) luôn thêm dòng; gọi từ chooseLot giữ điều kiện còn ô trống.
`canAddSlot` = không readonly + hàng có vị trí/lô. Áp chung mọi loại xuất (Lập/Sửa/Xuất lại cùng PxkProductTable).
- [x] Playwright local PDNXK-31039 (loại 3): gõ 1/2 → thêm dòng SL 1; gõ lại 2 → dòng thừa mất; "Thêm vị trí" hiện với hàng 1 vị trí.

## Đợt 4 (10/12/2026) — Phiếu đi lấy hàng: nút xoá từng phiếu
- ERP `pick.blade.php` KHÔNG có nút xoá phiếu (phiếu rỗng chỉ mất khi tải lại vì groups dựng từ dòng hàng theo `index`).
- HRM trước: chỉ xoá được phiếu CUỐI & RỖNG. Nay: mọi phiếu khi còn ≥ 2 phiếu; phiếu có dòng → popup xác nhận, dòng chuyển về Phiếu 1 (chưa ghi BE, In mới ghi — như kéo thả).
- `index` ghi BE (pick-print) đổi từ vị trí `gi` sang mã cố định `group.index` (phiếu tải lên = index BE, thêm mới = max+1) ⇒ xoá phiếu giữa không làm lùi index/trùng phiếu đã In.
- Playwright PXK-30278 (tạm created_by=13, đã trả 724): thêm 2 phiếu → index [0,1,2]; xoá phiếu giữa rỗng → [0,2]; xoá phiếu có 1 dòng → popup → dòng về Phiếu 1 (7 dòng), còn 1 phiếu ẩn nút xoá.

### Checkpoint — 2026-12-10 (wrap up tự động)
Vừa hoàn thành: đợt 3 và đợt 4 đã push gop_db — hrm-client `72242f0dc` (gõ SL nhỏ hơn đề nghị thì tự thêm dòng; "Thêm vị trí" luôn hiện) và `5e0d54e4a` (màn phiếu đi lấy hàng xoá được từng phiếu, index cố định).
Đang làm dở: —
Bước tiếp theo: kiểm trên trình duyệt màn Sửa và màn Xuất lại (mới kiểm màn Lập); chưa port sang develop; chờ deploy.
Blocked: —
