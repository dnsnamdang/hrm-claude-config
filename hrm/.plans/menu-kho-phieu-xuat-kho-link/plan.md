# Plan — Gắn link cho mục "Phiếu xuất kho" ở menu phân hệ Kho

Spec: `./design.md` · Không commit/push.

## Bối cảnh
Menu phân hệ Kho (`components/subsystem-menu/warehouse.js`), nhóm "Xuất kho", mục
`{ label: 'Phiếu xuất kho' }` chỉ có label → render xám, bấm báo "đang phát triển".
Trong khi màn **đã port** (`pages/finance/warehouse-exports/index.vue`, route `/finance/warehouse-exports`),
đang truy cập được qua **phân hệ Tài chính** (`finance.js:180-184`, nhóm "Xuất hàng"), còn commit rất gần đây
(#12109, #12097, #11736). → Đây là sót gắn link ở menu Kho, không phải màn chưa làm.

## Task 1 — Gắn link mục "Phiếu xuất kho" (menu Kho)  [hrm-client]
- [x] `components/subsystem-menu/warehouse.js` dòng ~58: thêm `link: '/finance/warehouse-exports'`
      (đúng route màn PXK, trùng link menu Tài chính đang dùng), kèm comment giải thích 1 màn ở nhiều phân hệ.

## Task 2 — Verify
- [x] Playwright MCP (127.0.0.1:3000), phân hệ Kho (vào qua `/warehouse/stock-card` vì TK test không có
      dashboard `/warehouse`). Menu "cats" của Kho: click nhóm **Xuất kho** → flyout render 4 mục, **tất cả là
      link thật**, mục **"Phiếu xuất kho" → `/finance/warehouse-exports`** (không còn xám). Click vào → điều
      hướng đúng, màn danh sách PXK render đầy đủ (title "Phiếu xuất kho", bảng 30.216 phiếu, phân trang).

## Checkpoint — 2026-11-30 (HOÀN TẤT)
Task 1 + Task 2 xong. Fix: `warehouse.js` dòng 59 gắn `link: '/finance/warehouse-exports'`.
Đã verify Playwright: menu Kho → nhóm Xuất kho → "Phiếu xuất kho" là link, bấm ra đúng màn.
Chưa commit/push (theo quy tắc — chờ user yêu cầu).
Blocked: (không)

## Ngoài scope
- KHÔNG đổi route/màn. KHÔNG gate quyền ở menu (ERP không gate; BE tự giới hạn phạm vi xem). KHÔNG commit/push.

## Checkpoint — 2026-11-30 (wrap up cuối ngày)
Vừa hoàn thành: commit + push hrm-client develop `9c50f152e` (1 file `components/subsystem-menu/warehouse.js`; rebase sạch lên remote).
Đang làm dở: —
Bước tiếp theo: — (chưa gop_db).
Blocked:
