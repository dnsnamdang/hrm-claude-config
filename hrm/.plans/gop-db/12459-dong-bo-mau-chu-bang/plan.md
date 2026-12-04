# #12459 [ERP => HRM] Đồng bộ màu text

Người phụ trách: @khoipv · Redmine: http://quanly.dnsmedia.vn/issues/12459 · Nhánh: develop (con của gop_db), repo hrm-client

## Yêu cầu
Lấy màn Dự án TKT (`/assign/prospective-projects`) làm mẫu, đồng bộ màu + font weight + font size: placeholder, chữ tiêu đề
bảng, chữ trong bảng, chữ dạng link trong bảng → đưa vào skill chung vì các màn mới mỗi màn 1 màu.

## Đo thật trên dev-hrm (04/12/2026, getComputedStyle, 14 màn / 8 phân hệ)
| Hạng mục | Màn TKT | Màn khác |
|---|---|---|
| Tiêu đề bảng | `#10141b` 12px 700 | giống hết (V2BaseDataTable lo) |
| Link trong ô | `#28539d` 12px 400 | giống hết |
| Placeholder ô tìm nhanh | `#adb5bd` 12.8px 400 | giống hết |
| Chữ trong ô | `#323a46` (`text-dark`) | LỆCH: `#475569` (`field-line` trần, 124 file), `#000` (ô không slot — kể cả STT màn TKT), đỏ `#dc3545` (`text-muted`), ô in đậm |

## Chốt (user 04/12/2026)
- Sửa ở GỐC: `.field-line` `#475569` → `#323a46` (v2-styles.scss) + `V2BaseDataTable` td mặc định `#323a46`.
- Sửa cả 2 phạm vi phụ theo từng file: ô `text-muted` (đỏ) → `v2-hint`; bỏ in đậm trong ô.

## Tasks
- [x] Gốc: `assets/scss/v2-styles.scss` `.field-line` color → `#323a46`
- [x] Gốc: `components/V2BaseDataTable.vue` `.data-table tbody td { color: #323a46 }`
- [x] Gốc: `.v2-hint { color: #6b7280 }` đưa ra file toàn cục (default.scss) để ô phụ không phải tự khai
- [x] Từng file: `text-muted` trong `#cell-*` → `v2-hint` (phạm vi: scan bên dưới)
- [x] Từng file: bỏ `font-weight-bold` / `<b>` / `<strong>` trong `#cell-*` và `titleClass` (giữ badge)
- [x] Từng file: style riêng đè cỡ chữ ô của V2BaseDataTable (agent/stats td 13px). ReviewProfilesTab th 600 + device-errors thead là bảng tự viết → không sửa (xem dưới)
- [x] Skill `list-page`: mục "Chuẩn chữ trong bảng" (placeholder / tiêu đề / ô / link / ô phụ) + sửa chỗ ghi link 600
- [x] Verify: vue-template-compiler 45 file 0 lỗi; node-sass default.scss + v2-styles.scss + style V2BaseDataTable OK; quét lại `#cell-*` còn 0 chỗ đậm/text-muted (trừ badge, b-popover)
- [ ] Đo lại trên dev sau deploy (chưa mở trình duyệt)

## Phạm vi (lệnh)
```
python .claude/skills/new-screens-sweep/inventory.py --kind list --format paths   # 311 file
# rồi quét `<template #cell-*>` tìm font-weight-bold|<b>|<strong>|text-muted|text-primary
```

## Đã sửa
- Gốc (3 file): `components/V2BaseDataTable.vue` (td `#323a46`), `assets/scss/v2-styles.scss` (`.field-line` `#475569`→`#323a46`),
  `assets/scss/default.scss` (`.v2-hint` toàn cục).
- 42 file qua script (chỉ trong `<template #cell-*>`): `V2BaseTitleSubInfo` +`:titleBold="false"` (63 chỗ), `isBold: true→false`,
  `font-weight-bold→font-weight-normal` (giữ badge; `text-danger` chỉ bỏ đậm), `<b>/<strong>` bỏ thẻ, `text-muted→v2-hint`.
  Script: scratchpad `fix_cells.py` (dry-run → duyệt diff → --apply), giữ nguyên CRLF/LF.
- Tay: `product-price-logs` `<b :class>`→`<span>`, `vehicles` `field-line text-muted small`→`project-sub v2-hint`,
  `SolutionAdjustmentTab` mã `span.text-primary`→`button.v2-cell-link`, `agent/stats` bỏ td 13px, 2 file `<b class="text-dark">`→span.
- Skill `list-page`: thêm mục 3b-2a (bảng chuẩn), sửa link 600→400, cập nhật 3b-2b.

## Không sửa (ghi lại)
- Bảng tự viết (vùng xám): `ProspectiveProjectReviewProfilesTab` `.sub-table th` 600, `device-errors` popup hàng hoá `thead th #374151`.
- `V2BaseTitleSubInfo`: dòng phụ cứng 11px + phần mã `isLightColor` `#6c757d` — component chung, chưa được duyệt sửa.
- `ChooseErpCustomerModal` `.cell-code` xám `#6b7280` (cột mã trong popup chọn KH).

### Checkpoint — 2026-12-04
Vừa hoàn thành: sửa gốc 3 file + 47 file màn + skill list-page; compile sạch
Đang làm dở: —
Bước tiếp theo: user Ctrl+Shift+R kiểm /assign/prospective-projects, /assign/my-job (tab Giải pháp/Nhiệm vụ), /finance/product-price-logs; deploy dev đo lại
Blocked:
