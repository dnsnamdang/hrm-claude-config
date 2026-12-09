# Fix: Popup "Chọn hàng hóa từ danh mục" ở Phiếu xử lý cung ứng bị đơ khi lọc / tick chọn

@khoipv — Bắt đầu 09/12/2026

## Bối cảnh
- Màn `/supply/supply_handlings/add?proposal_id=77` (dev): mở popup chọn hàng, lọc "Nhập khẩu" rồi tick → rất đơ.
- Pool `goods-pool?type=3` trên dev = 3.589 dòng × 23 field (1,85 MB).

## Nguyên nhân
- `supply_handlings/add.vue` gán `this.goodsPool = res.data` → Vue 2 observe sâu ~82k thuộc tính.
- Trong popup (`supply_proposals/components/GoodsPickerModal.vue`), `indexedItems` đọc mọi field → mọi computed
  phía sau (`filtered`, `displayed`, `selectable`, `selectableAll`, `allSelected`, `someSelected`, `activeContractId`)
  thừa kế ~82k dependency; mỗi lần tick / lọc render lại phải đăng ký lại toàn bộ.
- Đo bằng Vue 2 prod + pool thật (Node): tick 1 dòng ~105 ms, lọc ~180 ms (chưa tính vẽ DOM) → máy người dùng đơ hẳn.
  Đóng băng pool: tick ~0,5 ms, lọc ~6 ms.
- Màn lập phiếu đề xuất (`supply_proposals/add.vue`) đã `Object.freeze` pool từ trước nên không bị.

## Task
- [x] Trace + đo nguyên nhân (bench Vue 2 + pool dev phiếu 77)
- [x] `supply_handlings/add.vue` → `loadGoodsPool` đóng băng pool (giống `supply_proposals/add.vue`)
- [x] `purchase_orders/components/ProductsTab.vue` → `swapPool` đóng băng (cùng popup, chế độ đổi hàng, pool toàn danh mục)
- [x] `purchase_contracts/components/ProductsTab.vue` → `swapPool` đóng băng (như trên)
- [x] Commit + push `thanhan-dev` (Client `11070375`)
- [ ] Deploy client dev + user test tay trên trình duyệt (Phiếu xử lý: lọc + tick + Chọn tất cả + Đổi hàng; ĐMH/HĐ mua: Đổi hàng)
