---
name: print-page
description: Use when làm NÚT IN ở màn danh sách / màn chi tiết (popup xem trước gọi bằng this.$printPreview — chuẩn hiện hành, xem mục 0/0a; KHÔNG mở tab /print), khi tạo mới hoặc sửa trang in riêng (file **/print.vue trong hrm-client) hoặc SERVICE dựng bản in ở máy chủ, hoặc khi gặp lỗi in — ô "Thời gian" trên bản in danh sách bỏ trống, cột ngày thiếu giờ, mất viền (phải/dưới/trên khi sang trang), nội dung cột bị cắt/tràn lề phải, mất logo/letterhead, letterhead ra sai công ty (khác công ty ghi trên chứng từ), style khác preview, không tự bật hộp thoại in (phải Ctrl+P), bảng ô gộp (rowspan) vỡ khi in nhiều trang, ô gộp trống ở đầu trang sau, viền ngang đậm khác màu, tên người ký dính sát chức danh (cần tăng khoảng cách chỗ ký), IN DANH SÁCH lớn thì trình duyệt đơ / không bật được hộp thoại in, bản xem trước KHÔNG NGẮT TRANG / ngắt khác lúc in (mục 0c), popup xem trước "Đang chia trang" lâu hoặc hiện "Không chia được bản in theo tờ A4".
---

# Skill: Print Page (màn IN trong hrm-client)

Chuẩn hoá cách làm chức năng IN trong `hrm-client` (Nuxt/Vue2) để tránh lặp lại loạt lỗi in kinh điển. **Mọi mục dưới đây đã được kiểm chứng thực tế** (kể cả đo đạc bằng iframe).

---

## 0. LUẬT GỐC: nút In mở POPUP XEM TRƯỚC, KHÔNG mở trang riêng (chốt 2026-08-22)

**Đọc mục này trước, và đọc hết, rồi mới viết dòng code đầu tiên.** Bấm In ở một dòng trên màn
danh sách (hoặc ở màn chi tiết) phải bung **popup xem trước ngay tại chỗ**. KHÔNG
`window.open('/…/print')`, KHÔNG `$router.push`/`$router.resolve` sang trang `/print`: mở tab mới
làm mất ngữ cảnh, quay lại phải tải lại cả màn danh sách kèm bộ lọc.

Cách gọi popup — **một dòng `this.$printPreview({...})`, xem mục 0a**. Bộ dùng chung bên dưới
(`ReportPrintPreviewModal` + CSS + letterhead) xem mục 8.

**Từ 08/10/2026 KHÔNG còn ngoại lệ "được mở tab `/print`"** — đã chuyển hết 110 nút In cũ (Quyết định,
Đào tạo, Nhân sự, Chấm công, Giao việc, Tài chính…) sang popup. Mở tab mới còn làm trang in lòi nguyên
thanh menu phân hệ (Topbar đổi 16-17/09) — lỗi user báo trên cổng chính.

### Cây quyết định — chọn ĐÚNG 1 kiểu nội dung cho popup

| Bản in là gì | Gọi | Nội dung lấy từ đâu |
| --- | --- | --- |
| Chứng từ / danh sách có endpoint BE trả HTML mẫu ERP (`print-data`, `print-list-data`) | `$printPreview({ url })` hoặc mixin mục 8 | BE `{ data: { template } }`, CSS mẫu ERP 13px/10px |
| **Quyết định HRM** (HĐLĐ, phụ lục, bổ nhiệm, kỷ luật…) — mẫu soạn ở Danh mục mẫu in | `$printPreview({ decision: '<khoá màn>', id })` | BE `…/{id}/print`, CSS `utils/print/decisionPrintStyle.js` (Times 16px) |
| **Danh sách** bảng phẳng lấy từ API danh sách sẵn có | `$printPreview({ listRoute: computedPrintUrl })` | FE dựng bảng, khai cột ở `utils/print/list-targets/` |
| **Báo cáo / phiếu tự dựng bằng Vue** (bảng cây, ô gộp, phiếu công tác…) | `$printPreview({ page: '/…/print?…' })` | Trang `/print` riêng (mục 0b) NHÚNG vào popup bằng iframe |

1. **BE đã có `print-data` / `print-list-data` chưa?** → có thì dùng dòng 1. Chưa có mà là mẫu ERP thì
   **bổ sung endpoint BE** (trait `PrintsCompanyLetterhead` cho `{{HEADER}}`) — thiếu BE KHÔNG phải lý do
   dựng trang `/print`.
2. Trang `/print` riêng (mục 0b) **chỉ còn là NỘI DUNG để popup nhúng** (dòng 4) — không bao giờ là đích
   của `window.open` / `$router.push` / `:to` nữa.

> Màn nào còn `window.open('/…/print')`, `:to="…/print"`, `$router.push({ path: '…/print' })` là **lỗi**,
> đổi sang `$printPreview`. Tự kiểm (phải RỖNG, trừ đoạn đã comment ở `training/report/training-status-by-personnel`):
>
> ```bash
> grep -rnE "(window\.open|:to=|router\.(push|resolve)|path:).*/(print|printFull|printSummary|printStudent|survey-print|print-agreement|waiting-approve-print)\b[^_]" pages components | grep -v printPreview
> ```

## 0a. `this.$printPreview({...})` — cách gọi popup in (chốt 08/10/2026)

Plugin `plugins/print-preview.js` (đăng ký client trong `nuxt.config.js`), cùng khuôn `this.$confirm`: tự mount
`ReportPrintPreviewModal`, tự gọi API, tự dọn khi đóng — màn gọi KHÔNG đặt thẻ modal, KHÔNG khai mixin.

```js
// 1. Chi tiết Quyết định — khoá = đoạn route dưới /decision/ (bảng ở utils/print/decisionPrintTargets.js)
this.$printPreview({ decision: 'labor-contract', id: item.id })
this.$printPreview({ decision: item.type_url, id: item.id_decision })   // màn QĐ chờ duyệt
// 2. Danh sách — truyền NGUYÊN computedPrintUrl cũ của màn (bộ lọc nằm trong query)
this.$printPreview({ listRoute: this.computedPrintUrl })
// 3. Báo cáo/phiếu tự dựng — nhúng trang in vào popup
this.$printPreview({ page: `/assign/report/solution-versions/print${query}`, title: 'Xem trước báo cáo …' })
// 4. HTML mẫu từ BE bất kỳ
this.$printPreview({ url: `assign/meeting/${id}/print`, title: 'Xem biên bản cuộc họp' })
```

Thêm màn mới:
- **Quyết định**: thêm 1 khoá vào `utils/print/decisionPrintTargets.js` (`endpoint`, `title` = tên menu,
  `styleOptions` / `pageMargin` nếu mẫu khác chuẩn). Lề mặc định `20mm 20mm 20mm 30mm` + giãn dòng 1.6 = đúng
  giấy in cũ; HĐLĐ riêng `20mm 15mm 20mm 25mm` + 1.4 (khớp file Word).
- **Danh sách**: khai 1 mục trong `utils/print/list-targets/<phân hệ>.js` — `api`, `title`, `columns`
  (`value` = chữ, tự escape; `html` = HTML có sẵn), `helpers` cho hàm trạng thái. Trần `LIST_PRINT_LIMIT`
  = 2.000 dòng: vượt là chặn in + nhắc thu hẹp lọc (mục 4d). Letterhead = công ty người đang in.
- **Trang nhúng**: trang `/print` khai `layout: 'print'`; nút In của trang để chữ đúng **"In"** hoặc gắn
  `data-print-trigger` — layout ở chế độ `?embed=1` ẩn thanh nút và để nút In của popup bấm hộ nút đó
  (`window.__hrmPrintPage()`), nên trang giữ nguyên cách in riêng của nó (`$printContent`, `doPrint`,
  `window.print()`…). Thanh nút phải mang 1 trong các class `.mb-1.no-print`, `.mb-2.no-print`,
  `.print-toolbar`, `.assignment-body-header`, `.button-print` để được ẩn.

⚠️ 2 màn mẫu cũ (`warranty-repair-requests/_id/print.vue` · `warranty-repair-handle-requests/print.vue`)
**đã bị xóa** ngày 2026-08-22 (commit `ed1c24e53`): 3 màn luồng bảo hành chuyển hẳn sang popup, bỏ
trang `/print` để không có 2 nguồn CSS in. Đó là hướng đi chuẩn cho mọi màn ERP→HRM còn lại.

---

## 0c. BẢN XEM TRƯỚC CHIA TỜ A4 — ngắt trang ĐÚNG như khi bấm In (chốt 04/12/2026)

Popup `ReportPrintPreviewModal` không còn hiện 1 tờ dài liền: HTML chứng từ được **chia thành từng tờ A4** bằng
Paged.js (cùng bộ chia của hợp đồng — `utils/print/pagedContract.js`), theo **đúng khổ + lề `pageMargin` + CSS nội
dung** mà nút In dùng. Nút **In in đúng các tờ đang hiện** (`printSheets`), nên chỗ ngắt trên màn hình = trên giấy.
Màn gọi popup **không phải làm gì** — mặc định đã bật.

| Trường hợp | Chia tờ? | Vì sao |
| --- | --- | --- |
| Chứng từ khổ DỌC (`openPrintDetail`, `$printPreview({ url / decision / html })`) | **Có** (mặc định) | Mục đích chính |
| Khổ NGANG (`openPrintList` — danh sách theo bộ lọc, tới 2.000 dòng) | Không, tờ liền | Chia nghìn dòng chậm, không ai soát từng tờ |
| `$printPreview({ listRoute })` | Không (plugin tự truyền `paged: false`) | Như trên |
| HTML có > 600 dòng bảng (`PAGED_ROW_LIMIT`) | Không | Giữ popup mở nhanh |
| Trang nhúng `src` / slot `#paper` (hợp đồng tự vẽ tờ) | Không đụng | Trang đó tự lo |
| Chia lỗi / Paged.js nạp lỗi / ảnh treo > 8s / quá 20s | Về tờ liền + dòng nhắc "Không chia được…", nút In in **cách cũ** | Không bao giờ chặn người dùng in |

**Ép bật / tắt**: prop `paged` (`null` = tự động như bảng trên, `true` / `false` để ép) — vd nút Xem trước mẫu in
khổ ngang vẫn muốn chia thì truyền `:paged="true"`; qua plugin thì `$printPreview({ ..., paged: false })`.
**Hồ sơ khổ giấy dựng sẵn**: prop `sheet-profile-override` (vd `CONTRACT_SHEET_PROFILE` để xem như bản in hợp đồng —
lề 12mm 10mm, "Trang x/y", khối ký nằm trọn 1 tờ).

### Cách bộ chia hoạt động — biết để không phá

- `createDocumentProfile({ landscape, pageMargin, contentCss })` dựng "hồ sơ khổ giấy": `@page`, bề rộng vùng chữ, ngưỡng
  dòng quá cao (tỉ lệ theo vùng chữ). **`pageMargin` phải viết bằng `mm`** — đơn vị khác thì trả `null` và popup giữ tờ
  liền. Không truyền hồ sơ = hồ sơ HỢP ĐỒNG như cũ (`paginateContract(html)` của màn hợp đồng không đổi gì).
- Chứng từ: CSS nội dung chạy bản `forPrint: true` (vd `.page-break.active` của QĐ nhiều người ⇒ sang tờ mới, không phải
  vạch đứt), `box-sizing: content-box` (= iframe in trắng xưa nay; `border-box` của bootstrap làm ô bảng hẹp, tiêu đề
  "CỘNG HOÀ…" của HĐLĐ xuống dòng khác bản in). Ngắt tay `page-break-before: always` / `page-break-after: always` được tôn trọng.
- Giữ sẵn từ hợp đồng: không cắt đôi dòng bảng (`tr { break-inside: avoid }`), **lặp tiêu đề bảng** ở tờ sau, tách dòng
  bảng quá cao, tiêu đề "Điều N" cuối tờ đẩy sang tờ sau, khối ký (bảng `.no-border` cuối) nằm trọn 1 tờ, kiểm không mất chữ.
- Popup chia trong **iframe riêng** (`isolate: true`) và gộp / huỷ lượt chia trùng (đổi khổ liên tục).

### 3 cái bẫy Paged.js đã trả giá (đo 04/12/2026)

1. **`requestIdleCallback`** — Paged.js chụp hàm này LÚC NẠP để dựng từng tờ. Trang nhiều việc nền (socket, HMR, poll)
   hoặc iframe ngoài màn hình thì mỗi lượt "rảnh" bị dồn 1–2s ⇒ **phiếu 7 tờ mất 16,7s**. `pagedContract` thay tạm bằng
   `setTimeout(0)` đúng lúc nạp script (`fastIdleWhileLoading`) ⇒ 231ms. Nghi chậm: thử bảng tổng hợp 250 dòng đơn giản —
   cũng chậm thì là lỗi môi trường / bộ chia, không phải do mẫu.
2. **Font web** — `Chunker.loadFonts` gọi `load()` MỌI FontFace của trang (cả Roboto Hy Lạp / Cyrillic của giao diện) và
   chờ hết; mạng chặn `fonts.gstatic.com` là treo 20s rồi về tờ liền. Đã chặn chờ tối đa 1,5s (`capFontWait`) — bản in dùng
   font hệ thống.
3. **`requestAnimationFrame` trong iframe ẩn ngoài màn hình KHÔNG BAO GIỜ chạy** — đừng `await` rAF trong iframe chia tờ
   (treo vĩnh viễn, đã làm treo Playwright MCP 30 phút).

### Kiểm "xem trước = in thật" khi sửa CSS in / bộ chia

Dựng iframe với `sheets.profile.legacyPrintCss` (đúng cách in CŨ: để trình duyệt tự ngắt) + `body { width: <bodyWidth> }`,
đổ cùng HTML, so **số dòng của 1 đoạn đặc trưng** (tiêu đề "CỘNG HOÀ…") và **chiều cao nội dung ÷ chiều cao vùng chữ**
với số tờ đã chia. Lệch ⇒ CSS hồ sơ khác CSS in thật (thường là box-sizing / normalize), sửa hồ sơ chứ không sửa mẫu.

---

## 0b. KHUÔN TRANG `/print` RIÊNG (chốt 2026-08-21) — chỉ làm NỘI DUNG NHÚNG cho popup (mục 0a, kiểu `page`)

> ⛔ Trước khi đọc tiếp: đã chạy cây quyết định ở mục 0 chưa? Mẫu ERP / Quyết định / danh sách phẳng thì
> KHÔNG dựng trang này. Chỉ báo cáo / phiếu tự dựng bằng Vue mới cần, và trang đó được mở bằng
> `$printPreview({ page })` — không bao giờ mở tab riêng.

Màn mẫu: `pages/customer-care/device-errors/_id/print.vue` (khổ DỌC) và
`pages/customer-care/device-errors/print.vue` (khổ NGANG).

Trang `/print` phải giống 3 điểm sau, không có ngoại lệ:

1. **KHÔNG có menu / topbar** — khai `layout: 'print'` (`layouts/print.vue`). Dùng
   `default-sidebar` thì mặt giấy bị đẩy xuống ~130px và hở dải xanh của topbar ở đầu trang.
   Nền xám `#eee` quanh tờ giấy do layout lo — màn in **KHÔNG khai `background` riêng**.
2. **Nút In nằm TRÊN tờ giấy, canh MÉP PHẢI của giấy** — thanh công cụ riêng `.print-toolbar`:
   ```html
   <div class="mb-1 no-print print-toolbar d-flex align-items-center justify-content-end" style="gap: 12px">
       <V2BaseButton primary size="sm" class="no-print" :interactable="!loading && !!template" @click="printRequest">
           <template #prefix><i class="ri-printer-line" style="font-size: 15px"></i></template>
           In
       </V2BaseButton>
       <span v-if="loading" class="mr-auto" style="color: #6b7280">Đang tải dữ liệu in...</span>
       <span v-if="loadError" class="mr-auto" style="color: #dc2626">{{ loadError }}</span>
   </div>
   ```
   - Dùng `V2BaseButton` + icon Remix `ri-printer-line`. **CẤM** `<button class="btn btn-primary">`
     và **CẤM** icon `fa fa-print` — hrm-client không nạp FontAwesome, ra ô vuông tofu.
   - `V2BaseButton` không có prop `disabled` → dùng `:interactable`.
   - Dòng trạng thái (Đang tải / lỗi) đặt `class="mr-auto"` để nằm bên TRÁI, nút vẫn sát mép phải.
3. **Bản xem trước phải ra hình TỜ GIẤY** — `#content` nền trắng, rộng đúng khổ, viền xám + bo góc
   + đổ bóng, canh giữa; `.print-toolbar` rộng bằng đúng tờ giấy để nút thẳng mép phải giấy:
   ```scss
   .print-preview { min-height: 100vh; display: flow-root; }   /* flow-root: chặn margin collapsing của .container.mt-3 */
   .print-preview ::v-deep .container { max-width: 100%; }      /* .container-fluid nếu màn dùng fluid */
   .print-preview ::v-deep .print-toolbar { width: 210mm; max-width: 100%; margin-left: auto; margin-right: auto; }
   .print-preview #content {
       width: 210mm; max-width: 100%; margin-left: auto; margin-right: auto;
       padding: 15mm 22mm 22mm 20mm;   /* khổ NGANG: width 297mm, padding 15mm */
       border: 1px solid #d3d3d3; border-radius: 5px; background: #fff;
       box-shadow: 0 0 5px rgba(0, 0, 0, 0.1); box-sizing: border-box;
   }
   @media print { .print-preview #content { width: 100%; padding: 0; border: 0; border-radius: 0; box-shadow: none; } }
   ```
   ⚠️ Bám class `.print-toolbar`, **KHÔNG** đặt `width` theo `.no-print` — class đó nằm trên cả cái
   nút, nút sẽ bị kéo rộng bằng cả tờ giấy.
   ⚠️ Màn nào đã có sẵn khối `#content` trong `::v-deep { ... }` thì rule `@media print` reset khung
   phải đặt **SAU** khối đó (cùng độ ưu tiên id, rule đứng sau mới thắng).
4. `head()` khai `link: [{ rel: 'stylesheet', href: '/css/print-app.css' }]` — **KHÔNG** khai
   `/css/pdf.css` (hrm-client không có file này, khai vào là 404).

> Đã áp cho 13 màn ERP→HRM ngày 2026-08-21 (lỗi thiết bị, DM dịch vụ SC, DM tài khoản, YC nhập
> hàng, chuyển hàng nhập thẳng, nhóm hàng giữ) — **đó là hiện trạng cũ, không phải đích đến**:
> 13 màn này nằm trong danh sách nợ kỹ thuật phải chuyển sang popup (mục 0). Sửa lỗi hiển thị trên
> các trang `/print` đó thì theo khuôn ở đây; còn **dựng màn in MỚI cho phân hệ ERP→HRM thì dùng
> popup (mục 8)**, không đẻ thêm trang `/print`.

---

## 1. Cơ chế in — HIỂU cái này trước, mọi lỗi bắt nguồn từ đây

Nút In gọi `this.$printContent(options)` — plugin `hrm-client/plugins/print-content.js`:

1. Mở **cửa sổ mới** (`window.open('')`, base = `about:blank`).
2. Ghi `targetElement.outerHTML` (mặc định selector `#content`; nếu không có `#content` thì rơi xuống fallback `['.print-wrapper', '.container', '#__nuxt', '#app']`).
3. Chỉ nạp **stylesheet ngoài**: `/css/pdf.css`, `/ckeditor/css/editor.css`, `/css/print-app.css` + chuỗi CSS truyền qua `options.styles`.
4. `printWindow.onload = () => printWindow.print()` — chờ tải xong mới bật hộp thoại in.

**Hệ quả cốt lõi (nguồn gốc mọi lỗi):**
- **Scoped `<style>` của component KHÔNG sang cửa sổ in.** Grid/flex/`col-md-*`/font-size... viết trong `<style scoped>` chỉ đúng ở preview màn hình, **mất khi in thật**.
- Chỉ có 3 thứ sống sót sang cửa sổ in: **inline style trên element**, **class có sẵn trong `/css/print-app.css`**, và **CSS truyền qua `options.styles`**.
- `/css/print-app.css` chỉ có: `.table`, `.table-bordered`, `.row`, `.container` + vài utility (`text-center`, `mb-*`, `align-middle`...). **KHÔNG có `.col-md-*`, không grid.**

---

## 2. Quy tắc vàng khi làm trang `/print` riêng (chỉ 3 ngoại lệ ở mục 0 — màn ERP→HRM dùng popup)

- [ ] **`layout: 'print'`** — BẮT BUỘC, xem mục 2b. Đây là lỗi hay gặp nhất khi copy màn in có sẵn.
- [ ] Đặt `id="content"` trên div gốc nội dung in (để selector plugin khớp đúng, không rơi vào fallback `.container`).
- [ ] Hiển thị dữ liệu bằng text `{{ }}`, **KHÔNG dùng `<input class="form-control" readonly>`** (in ra thành ô nhập liệu xấu).
- [ ] Layout trường thông tin: dùng **inline style** (vd `style="display:grid; grid-template-columns:repeat(3,1fr)"`), KHÔNG dựa scoped CSS.
- [ ] Ảnh letterhead: dùng **URL tuyệt đối** (xem mục 4), KHÔNG để `src="@/assets/..."` trực tiếp.
- [ ] Toàn bộ CSS viền/độ rộng bảng: truyền qua `options.styles` (xem mục 3), scope bằng selector đủ mạnh (`table.table-bordered ...`).
- [ ] Nút In gọi method riêng (vd `printPackage()`) để truyền `styles` + `pageMargin`, KHÔNG gọi trơn `$printContent()`.
- [ ] **Field rich-text (Thông số kỹ thuật / ghi chú / điều khoản) — bản IN GIỮ HTML**: render
      `v-html="$specHtml(value)"` (mixin `utils/mixins/SpecHtml.js` → `utils/specHtml.js`; đã sanitize
      và tự đổi `\n` → `<br>` cho dữ liệu text thuần). KHÔNG `strip_tags`/`htmlToText` ở bản in (mất
      đậm/nghiêng/xuống dòng), cũng KHÔNG in thẳng `{{ }}` (ra nguyên thẻ `<div>`, `<br />`).
      Ngược lại, bản **EXCEL** phải hạ về text — xem `.claude/skills/export-excel/SKILL.md` mục 1b.

---

## 2b. Layout của trang in — BẮT BUỘC `layout: 'print'` (chốt 2026-08-19)

Trang in là **bản xem trước tờ giấy**: không topbar, không sidebar, **nền quanh giấy XÁM `#eee`**
(xem mục 2c) — tờ giấy `#content` mới là màu trắng.

```js
export default {
    layout: 'print',   // layouts/print.vue
    // ...
}
```

**Dùng `default` hay `default-sidebar` là SAI** — phía trên mặt giấy sẽ hở một dải xanh + khoảng
trắng vô nghĩa, do lớp vỏ ứng dụng chứ không phải nội dung in:

| Nguồn | Chiều cao thừa |
| --- | --- |
| `.navbar-custom` (topbar, chỉ hiện tên user trên nền gradient xanh) | 60px |
| `.content-page { padding-top }` (chừa chỗ cho topbar cố định) | 60–70px |
| `.container.mt-3` của chính trang | 16px |
| **Tổng** | **~136px** đẩy tờ giấy xuống |

Đừng bù trừ bằng `margin-top: -70px` ở từng màn — vỏ ứng dụng vẫn render, vẫn chiếm DOM và vẫn
lộ ra khi cuộn. Bỏ hẳn layout mới đúng.

### Bỏ topbar rồi VẪN còn một dải khác màu ở đầu trang?

Đó là **margin collapsing**, không phải padding sót. Trang in mở đầu bằng `.container.mt-3`:
`margin-top: 16px` của con **tràn ra ngoài** và đẩy cả layout xuống, để lộ nền `#f5f6f8`
của `body`.

`layouts/print.vue` chốt sẵn 2 lớp, màn dùng KHÔNG phải khai gì thêm:

```scss
.print-layout {
    min-height: 100vh;
    background: #eee;     /* nền quanh giấy, chuẩn chung mọi màn in - xem mục 2c */
    display: flow-root;   /* tạo BFC -> margin của con nằm GỌN bên trong vùng xám */
}

/* Cuộn quá đáy (hiệu ứng nảy macOS) hoặc trang ngắn hơn màn hình thì nền body vẫn lộ */
body:has(.print-layout) { background: #eee; }
```

⚠️ **KHÔNG dùng `overflow: auto`** để tạo BFC: trang in rất dài, nó đẻ ra thanh cuộn lồng nhau.
⚠️ **KHÔNG đặt `background` lên `body` trần** trong style không scoped của layout — sẽ ăn sang
mọi màn khác của ứng dụng.

Tự kiểm: điểm `(giữa màn, y = 0)` phải là `.print-layout` (hoặc `.print-preview` của chính màn)
và nền `rgb(238, 238, 238)` — ra `rgb(255, 255, 255)` là đang hở dải nền của lớp dưới.

```js
const el = document.elementFromPoint(innerWidth / 2, 0)
el.className, getComputedStyle(el).backgroundColor   // 'print-layout', 'rgb(238, 238, 238)'
```

⚠️ **Cùng bẫy margin collapsing lặp lại ở CHÍNH màn in**: nếu `print.vue` bọc thêm một lớp
(`.print-preview`) quanh `.container.mt-3` thì lớp đó cũng phải `display: flow-root`, không thì
nó bị đẩy xuống 16px và hở một dải khác màu ngay đầu trang (đã dính thật ở 2 màn Kiểm tra bảo
hành sửa chữa). Cũng KHÔNG dùng `overflow: auto` ở đây, vì lý do y hệt.

⚠️ **Rà khi đụng vào màn in cũ**: phần lớn trang `print.vue` trong repo đang khai
`default-sidebar` hoặc không khai layout (rơi về `default`) — **đều bị hở**. Sửa dần khi có dịp
đụng vào màn đó, KHÔNG sửa đại trà (quy tắc chung của team).

Cách tự kiểm nhanh trên trình duyệt:

```js
// đứng ở trang in, chạy trong console — cả 2 phải là false / 16
!!document.querySelector('.navbar-custom')                              // false
Math.round(document.querySelector('.print-preview').getBoundingClientRect().top)  // 16
```

---

## 2c. KHUNG TỜ GIẤY ở màn xem trước — bắt buộc, ERP có sẵn (chốt 2026-08-19)

Màn `print.vue` là bản **xem trước tờ giấy**, nên `#content` phải được vẽ thành một tờ A4 thật:
đúng bề ngang khổ giấy, padding bằng lề `@page`, viền xám + bo góc + đổ bóng, căn giữa màn hình.
Thiếu khung này thì nội dung trải hết bề ngang trình duyệt, người xem không biết chữ sẽ rơi vào
đâu trên giấy — và trông lệch hẳn so với ERP.

Thông số copy từ ERP (`resources/views/print.blade.php` và `print_landscape.blade.php`). Riêng
**màu nền quanh giấy** thì ERP vênh nhau (bản dọc trắng, bản ngang `#eee`) — bên HRM thống nhất
**nền XÁM `#eee` cho MỌI màn in, dọc lẫn ngang** (chốt 2026-08-20), lấy theo bản ngang của ERP:
nền xám thì tờ giấy nổi hẳn lên, nền trắng thì giấy chỉ còn cái viền mờ, nhìn như trang web thường.

**Màu nền đã nằm sẵn trong `layouts/print.vue` — màn in KHÔNG khai `background` riêng nữa.** Lớp
bọc của màn (`.print-preview`) chỉ cần `min-height: 100vh` + `display: flow-root`.

| | Khổ DỌC (1 phiếu) | Khổ NGANG (danh sách) |
| --- | --- | --- |
| `width` | `210mm` | `297mm` |
| `padding` | `15mm 22mm 22mm 20mm` (bằng lề `@page`) | `15mm` |
| Nền quanh giấy | `#eee` | `#eee` | ← do `layouts/print.vue` lo, **dùng CHUNG cho mọi màn in**
| Viền / bo / bóng | `1px solid #d3d3d3` · `5px` · `0 0 5px rgba(0,0,0,.1)` | như bên cạnh |

```scss
/* Lớp bọc của màn: KHÔNG khai `background` (layout lo rồi), nhưng PHẢI có flow-root */
.print-preview {
    min-height: 100vh;
    display: flow-root;
}
.print-preview #content {
    width: 210mm;             /* 297mm nếu mẫu khổ ngang */
    max-width: 100%;
    margin-left: auto;
    margin-right: auto;       /* căn giữa — KHÔNG dùng flex, xem bẫy dưới */
    padding: 15mm 22mm 22mm 20mm;
    border: 1px solid #d3d3d3;
    border-radius: 5px;
    background: #fff;
    box-shadow: 0 0 5px rgba(0, 0, 0, 0.1);
    box-sizing: border-box;
}
/* Thanh công cụ rộng bằng tờ giấy để nút In thẳng MÉP PHẢI của giấy */
.print-preview ::v-deep .print-toolbar {
    width: 210mm;
    max-width: 100%;
    margin-left: auto;
    margin-right: auto;
}
/* User tự Ctrl+P trên trang preview -> bỏ khung, giấy thật đã có lề của @page */
@media print {
    .print-preview #content {
        width: 100%; padding: 0; border: 0; border-radius: 0; box-shadow: none;
    }
}
```

**Nút "In": `V2BaseButton primary size="sm"` như mọi nút chính khác, CĂN PHẢI thẳng mép phải tờ
giấy.** Icon `ri-printer-line` 15px, hàng nút `d-flex align-items-center justify-content-end`;
dòng trạng thái ("Đang tải…", lỗi) đặt `mr-auto` để bị đẩy sang trái, nút vẫn nằm sát mép phải.
Đừng tự chế cỡ nút riêng cho màn in.

```vue
<div class="mb-1 no-print print-toolbar d-flex align-items-center justify-content-end" style="gap: 12px">
    <span v-if="loading" class="mr-auto" style="color: #6b7280">Đang tải dữ liệu in...</span>
    <V2BaseButton primary size="sm" class="no-print" :interactable="!loading && !!template" @click="printRequest">
        <template #prefix><i class="ri-printer-line" style="font-size: 15px"></i></template>
        In
    </V2BaseButton>
</div>
```

⚠️ **Đặt `width` cho thanh công cụ thì bám class RIÊNG (`.print-toolbar`), đừng bám `.no-print`** —
class `no-print` nằm trên cả chính cái nút, nên `.no-print { width: 210mm }` kéo NÚT rộng bằng cả
tờ giấy (đã dính thật: nút 794px).

⚠️ **Đừng căn giữa bằng `display:flex; align-items:center` trên `.container`** — nó căn giữa
**mọi** con, kể cả hàng nút "In", nút trôi ra giữa màn hình. Dùng `margin: 0 auto` cho từng khối.

⚠️ Khung này **chỉ ở PREVIEW**. Cửa sổ in thật nhận style riêng qua `options.styles` của
`$printContent` (scoped CSS không sang cửa sổ in) — đừng chép viền/bóng vào đó.

---

## 2d. ĐỊNH DẠNG SỐ TRÊN BẢN IN — CHUẨN QUỐC TẾ `1,234,567.89` (chốt 2026-08-26)

Bản in là HTML hiển thị thẳng nên **phải tự format số** (khác bản Excel — xem
`.claude/skills/export-excel/SKILL.md` mục 1). Định dạng bắt buộc: **`,` ngăn cách hàng nghìn,
`.` phần thập phân**. Thay cho lần chốt kiểu Việt Nam ngày 2026-08-22.

```js
// ĐÚNG
formatMoney(value)   { return Number(value || 0).toLocaleString('en-US') },
formatNumber(value)  { return Number(value || 0).toLocaleString('en-US', { maximumFractionDigits: 1 }) },

// SAI — ra 1.234.567 kiểu VN
Number(value || 0).toLocaleString('vi-VN')
```

- Áp cho **cả 3 nhánh** cùng lúc: `print.vue` ở FE · service dựng HTML in ở BE
  (`number_format($x)` chứ KHÔNG `number_format($x, 0, ',', '.')`) · chuỗi `*_text` mà Resource trả
  sẵn cho màn in dùng lại.
- **Ngày tháng không dính rule này** — vẫn `dd/mm/yyyy`, `toLocaleDateString('vi-VN')` giữ nguyên.
- Ô nhập tiền `V2BaseCurrencyInput` **cũng đã đồng bộ** chuẩn quốc tế (2026-08-26) → số trên bản
  in và số trong form giờ khớp nhau, không còn lệch dấu như trước.
- Tự kiểm: `grep -rnE "(toLocaleString|Intl\.NumberFormat)\(\s*'vi-VN'" pages/**/print*.vue` phải RỖNG.

---

## 3. Snippet CSS chèn sẵn cho BẢNG có viền (copy dùng ngay)

Truyền qua `this.$printContent({ styles, pageMargin: '12mm 10mm' })`. Selector `table.table-bordered ...` có specificity cao hơn `.table`/`.table-bordered` trong print-app.css nên ghi đè được (nhớ `!important`). Cửa sổ in chỉ chứa fragment trang này nên target thẳng `table.table-bordered` là an toàn.

```js
const styles = `
    /* [GỐC RỄ lỗi mất viền phải + cắt cột cuối] print-app.css có
       '.container { width:100%; padding:15px }' với box-sizing content-box mặc định
       => container rộng hơn trang 30px => bảng bị đẩy tràn mép phải, 15px bên phải bị cắt.
       Ép container border-box + bỏ padding ngang: */
    #content, .container {
        box-sizing: border-box !important;
        width: 100% !important; max-width: 100% !important;
        padding-left: 0 !important; padding-right: 0 !important;
        margin-left: 0 !important; margin-right: 0 !important;
    }
    table.table-bordered {
        width: 100% !important; max-width: 100% !important;
        table-layout: fixed !important;      /* tôn trọng <colgroup>, cột không tự phình */
        border-collapse: collapse !important;
    }
    /* Viền ĐỦ 4 CẠNH mỗi ô => KHÔNG mất viền trên khi bảng sang trang mới
       (border-collapse: separate CHỈ vẽ border-top của table 1 lần ở đỉnh => trang sau mất viền trên). */
    table.table-bordered th, table.table-bordered td {
        border: 1px solid #333 !important;
        padding: 3px 5px !important;
        word-break: break-word !important;
        overflow-wrap: break-word !important;
    }
    /* print-app.css có '.table tbody + tbody { border-top: 2px }'. Nếu mỗi nhóm là 1 <tbody>
       thì rule này tạo đường ngang 2px ĐẬM khác màu giữa các nhóm => bỏ viền cấp tbody: */
    table.table-bordered tbody, table.table-bordered tbody + tbody {
        border: 0 !important; border-top: 0 !important;
    }
`
this.$printContent({ styles, pageMargin: '12mm 10mm' })
```

Kèm `<colgroup>` khai báo % độ rộng cột (tổng = 100%) ngay sau thẻ mở bảng, để cột có `table-layout: fixed` phân bổ đúng:
```html
<b-table-simple bordered small>
    <colgroup>
        <col style="width: 4%" /><col style="width: 11%" /><!-- ... tổng 100% -->
    </colgroup>
    ...
</b-table-simple>
```

---

## 3b. Khối KÝ TÊN — luôn ép rộng bằng thân phiếu

Triệu chứng: `NGƯỜI YÊU CẦU · TRƯỞNG PHÒNG · PHÒNG NHẬN · BAN GIÁM ĐỐC` **dồn về bên trái**, ô
cuối hụt hẳn so với mép phải của bảng dữ liệu phía trên.

Nguyên nhân — 2 thứ cộng lại, đều nằm trong **mẫu in của ERP** (`report_templates`), không phải ở
code màn:

```html
<table class="block no-border" style="width:827px">        <!-- (1) rộng CỨNG 827px -->
  <tr><td style="width:20%">…</td> ×4                       <!-- (2) 4 × 20% = 80%, thiếu 20% -->
```

1. **`width:827px`** là khổ giấy của ERP. Thân phiếu để `width:100%` nên rộng theo khung
   (đo thật: 1110px ở preview / 683px ở khổ in) → bảng ký ngắn hơn 283px, co về trái.
2. Snippet ở mục 3 chỉ ép `table:not(.no-border) { width: 100% }`. Bảng ký **CÓ** `.no-border`
   (để giấu viền) nên bị loại trừ — đây là chỗ dễ bỏ sót nhất.

Fix, khai ở **CẢ 2 nơi** (`options.styles` cho cửa sổ in **và** `<style scoped>` cho bản xem trước
— scoped CSS không sang cửa sổ in, xem mục 1):

```css
#content table.block { width: 100% !important; table-layout: fixed !important; }
#content table.block > tbody > tr > td { width: auto !important; }
```

Dùng `width: auto` chứ **không** viết cứng `25%`: `table-layout: fixed` + `auto` cho các ô chia
đều, đúng cả khi mẫu có 3 hay 5 cột ký.

Tự kiểm bằng iframe khổ in (mục 7) — 3 con số phải khớp:

```js
sig.getBoundingClientRect().width === body.width        // bảng ký rộng bằng khung in
data.every(w => w === body.width)                        // và bằng các bảng thân phiếu
new Set(cells.map(c => Math.round(c.width))).size === 1  // các ô ký rộng bằng nhau
```

---

## 4. Ảnh/logo mất + không tự bật hộp thoại in

`src="@/assets/..."` (hoặc `require('@/assets/...')`) qua webpack ra đường dẫn **root-relative** `/_nuxt/...`. Cửa sổ in `about:blank` không có base URL → ảnh không tải → **mất logo**, VÀ `onload` không kích hoạt → **`print()` không tự chạy (phải Ctrl+P)**.

Fix — ghép `window.location.origin` thành URL tuyệt đối (set trong `mounted`, KHÔNG dùng computed để tránh SSR mismatch), bind `:src`:
```js
data() { return { logoSrc: '' } },
mounted() { this.setLogoSrc() },
methods: {
    setLogoSrc() {
        const src = require('@/assets/images/info-tpe.jpg')
        this.logoSrc = (typeof window !== 'undefined' && typeof src === 'string' && src.charAt(0) === '/')
            ? window.location.origin + src : src
    },
},
```
```html
<img v-if="logoSrc" :src="logoSrc" width="100%" />
```

---

## 4a. In từ popup xem trước: dùng IFRAME ẨN, **KHÔNG** `window.open` (chốt 2026-08-25)

Popup xem trước bản in (`components/print/ReportPrintPreviewModal.vue`) trước đây in bằng:

```js
const win = window.open('', '_blank')   // ❌ SAI
win.document.write(html)
win.print()
win.close()
```

**Lỗi này CHỈ HIỆN TRÊN WINDOWS — máy Mac không tái hiện được**, nên rất dễ nghiệm thu nhầm là đã
xong (user báo 2026-08-25, đã dựng lại đúng luồng trên Chromium/Mac: hoàn toàn bình thường).

Triệu chứng người dùng gặp: in một bản ghi hoặc in danh sách → bấm In → tắt cửa sổ in → quay lại
màn danh sách thì **các ô lọc select2 (Công ty, Trạng thái…) bấm vào không mở ra nữa**, con trỏ
cũng không vào được ô tìm trong dropdown. Nhìn như màn bị treo.

Nguyên nhân: cửa sổ in con đóng lại nhưng cửa sổ HRM chưa lấy lại focus của hệ điều hành. Select2
mở dropdown dựa vào focus và **tự đóng ngay khi mất focus**, nên mọi cú bấm đều "không ăn".

**Cách đúng — in bằng iframe ẩn** (khuôn có sẵn ở `pages/finance/bill-incomes/_id/print.vue`):

```js
const frame = document.createElement('iframe')
// KHÔNG display:none — một số trình duyệt bỏ qua print() của iframe bị ẩn hẳn
frame.style.cssText = 'position:fixed;right:0;bottom:0;width:0;height:0;border:0;visibility:hidden'
frame.setAttribute('aria-hidden', 'true')
document.body.appendChild(frame)

const doc = frame.contentDocument || frame.contentWindow.document
doc.open(); doc.write(`<!DOCTYPE html><html><head>…<style>${css}</style></head><body>${html}</body></html>`); doc.close()

// chờ ảnh letterhead tải xong rồi mới bật hộp thoại in
frame.contentWindow.focus()
frame.contentWindow.print()
```

Không tạo cửa sổ nào nên trang chính không bao giờ mất focus, và **hết luôn cảnh báo "trình duyệt
chặn pop-up"** (không cần dặn người dùng cho phép pop-up nữa).

Ba điều bắt buộc kèm theo:
- **Đừng gỡ iframe ngay sau `print()`** — hộp thoại in đọc nội dung từ chính nó, gỡ sớm là ra trang
  trắng. Gỡ ở lần in kế tiếp, khi đóng popup, và ở `beforeDestroy`.
- Trong hàm bật hộp thoại in phải kiểm `frame.parentNode && frame.contentWindow` — bấm In lần nữa
  hoặc đóng popup lúc ảnh chưa tải xong sẽ làm hẹn giờ cũ chạy trên iframe đã gỡ (`contentWindow`
  là `null`).
- Vẫn giữ nguyên phần chờ ảnh: `img.complete` → đếm `load`/`error` → hẹn giờ chặn 3s.

⚠️ Còn `components/assign/quotation/QuotationPrintPreview.vue` (màn Báo giá phân hệ Giao việc) đang
dùng `window.open` y hệt — **cùng lỗi**, cần chuyển sang iframe khi có dịp đụng tới màn đó.

## 4a-bis. Số tiền trên bản in — dấu PHẨY ngăn nghìn

Quy tắc số của dự án (chốt 2026-08-27): **dấu phẩy ngăn nghìn, dấu chấm thập phân** — `1,234,567.89`.
Bên máy chủ cứ `number_format($x)` **mặc định** là ra đúng; đừng truyền tham số dấu ngăn cách
(`number_format($x, 0, ',', '.')` cho ra kiểu Việt `1.234.567` — SAI quy tắc). Bản in, file xuất và
số trên màn phải cùng một kiểu, nếu không người dùng đối chiếu 3 chỗ ra 3 dạng.

Tự kiểm: `grep -rn "number_format([^)]*,[^)]*,[^)]*)"` trong module phải RỖNG.

---

## 4b. LETTERHEAD CÔNG TY (logo đầu chứng từ) — BẮT BUỘC theo đúng khuôn này

Áp dụng cho **mọi màn in chứng từ** (phiếu thu, phiếu chi, đề nghị, báo giá, hợp đồng…) — bản in HTML
lẫn file Excel. Mục 4 ở trên nói về ảnh tĩnh trong `assets/`; mục này nói về **letterhead theo công ty**.

### Nguồn dữ liệu — chỉ một chỗ duy nhất

Cột `companies.header` (letterhead ngang đầu trang) và `companies.logo`. **Không có nguồn nào khác** —
không `master_settings`, không ảnh tĩnh trong `assets/`, không hardcode theo công ty.

⚠️ **File ảnh KHÔNG nằm trong DB** — nó là file trên đĩa server ERP (`erp/public/uploads/*.png`).
Gộp DB dùng chung `gop_db` **không** kéo file sang. Vì vậy giá trị lưu trong cột phải là **URL tuyệt
đối** thì mới mở được từ domain HRM.

| Domain | `/uploads/1751696586ts-hn.png` |
| --- | --- |
| `https://erp.eteksofts.com` | **200** image/png |
| `https://dev-hrm.eteksofts.com` | **404** `{"code":404,"message":"Route Not Found!"}` |

Dữ liệu `companies.header/logo` trên `gop_db` đã được chuẩn hoá về tuyệt đối ngày 2026-08-21
(`UPDATE companies SET header = CONCAT('https://erp.eteksofts.com', header) WHERE header LIKE '/uploads/%'`,
làm tương tự cho `logo`). **Mỗi môi trường phải tự chạy 2 câu này.** Rollback:
`.plans/gop-db/finance-bill-income/rollback-companies-header-logo.sql`.

### Khuôn code BẮT BUỘC copy (BE)

Nguyên bản: `Modules/Finance/Services/BillIncomePrintService.php::headerUrl()` (bản Phiếu chi
`BillPaymentPrintService.php` y hệt). Cùng cách màn **Báo giá** đang dùng ở FE
(`pages/assign/quotations/_id/index.vue::companyHeaderUrl`): **dùng NGUYÊN giá trị, không bịa host**.

```php
private function headerUrl(<Entity> $bill): string
{
    // 1. Công ty GHI TRÊN CHỨNG TỪ trước, người tạo chỉ là fallback (xem "3 cái bẫy" bên dưới)
    $companyId = $bill->company_id ?: optional(optional($bill->employeeCreate)->info)->company_id;
    if (!$companyId) {
        return '';
    }

    $header = trim((string) (DB::table('companies')->where('id', $companyId)->value('header') ?? ''));
    if ($header === '') {
        return '';
    }

    // 2. Đã tuyệt đối / data URI -> dùng nguyên (nhánh này ăn dữ liệu đã chuẩn hoá)
    if (preg_match('#^(https?:)?//#i', $header) || strpos($header, 'data:') === 0) {
        return $header;
    }

    // 3. Còn tương đối -> ghép ERP_URL; KHÔNG có ERP_URL thì trả nguyên path, TUYỆT ĐỐI không trả ''
    $erpUrl = rtrim((string) env('ERP_URL'), '/');

    return $erpUrl === '' ? $header : $erpUrl . '/' . ltrim($header, '/');
}
```

Mẫu in trong `report_templates` nhúng `<img src="{{HEADER}}" style="width:100%">` → chỉ cần đổ giá
trị trên vào placeholder `HEADER`. File Excel dùng lại đúng hàm này qua trait
`EmbedsCompanyLetterhead` (xem skill `export-excel` mục 4).

### 3 cái bẫy đã trả giá thật (2026-08-21, màn Phiếu thu + Phiếu chi)

1. **Lấy công ty theo NGƯỜI TẠO (như ERP) là sai với chứng từ.** ERP đọc
   `employee_create->info->company->header`. Đo trên dữ liệu thật: **133/2.347 phiếu thu mất hẳn logo**
   (nhân viên lập phiếu không có `employee_infos.company_id`) và **497 phiếu thu + 162 phiếu chi** in ra
   logo của công ty KHÁC công ty ghi trên phiếu. Chứng từ có cột `company_id` riêng → ưu tiên cột đó.
   Helper `erpCompanyHeader()` / `AccountService::companyHeader()` / `ServiceService::companyHeader()`
   lấy công ty **NGƯỜI ĐANG ĐĂNG NHẬP** — chỉ hợp cho báo cáo/danh mục, **không dùng cho chứng từ**
   (thủ quỹ công ty A in phiếu công ty B là ra sai letterhead).
2. **Trả `''` khi thiếu `ERP_URL` = mất hẳn logo, im lặng.** Trả nguyên path tương đối thì trình duyệt
   còn phân giải theo host đang mở, và sau này HRM tự phục vụ `/uploads` là chạy luôn, không phải sửa code.
3. **Ảnh hỏng bị `display:none`, không có icon ảnh vỡ.** `print.vue` (`settleImages()`) cố ý ẩn ảnh lỗi
   để bản in không dính icon vỡ → nhìn màn hình tưởng "code không đổ logo", thật ra là URL 404.
   **Debug phải xem `src` thật**, đừng nhìn màn hình mà đoán.

### Cách verify KHÔNG cần mở trình duyệt

```php
// tinker: đọc thẳng src trong HTML đã fill
$svc = app(BillIncomePrintService::class);
preg_match('/<img[^>]*src="([^"]*)"/i', $svc->render($bill), $m); echo $m[1];
```
```bash
curl -sk -o /dev/null -w "%{http_code}
" "<url vừa in ra>"    # phải 200, không phải 404
```
Đếm trước/sau bằng SQL để biết sửa có tác dụng thật không:
```sql
SELECT SUM(c.header IS NULL OR c.header='') AS mat_logo FROM <bang_chung_tu> t
LEFT JOIN companies c ON c.id = COALESCE(NULLIF(t.company_id,0), (SELECT company_id FROM employee_infos WHERE id = t.created_by));
```

⚠️ Máy local **không có** `erp/public/uploads` (repo ERP không commit thư mục này) → mọi letterhead
404 ở local. Verify tới bước "URL đúng + `curl` ra 200 trên server thật" là đủ, và **nói rõ với user**
phần hiển thị chưa kiểm chứng bằng mắt.

### Lưu ý vận hành

Màn Sửa công ty bên ERP (`CompaniesController.php:275,601`) lưu thẳng `$request->header` từ file
picker → ai sửa lại ảnh công ty sẽ ghi đè về path tương đối `/uploads/...`. Vì vậy **vẫn giữ
`ERP_URL=https://erp.eteksofts.com` trong `.env`** làm lưới an toàn, dù dữ liệu đã chuẩn hoá.

---

## 4c. Bản in dùng MẪU ERP: tên biến phải ĐỐI CHIẾU với mẫu thật, không suy từ tên trường

Bản in của phân hệ port từ ERP điền dữ liệu vào mẫu HTML lưu trong bảng `report_templates`
(`ErpReportTemplate`), khớp nhau bằng **tên biến `{{TÊN}}`**. Sai một chữ thì ô đó in ra **rỗng
mà không có lỗi nào** — dễ bị báo là "mất dữ liệu".

**Trước khi khai mảng biến, in ra danh sách biến có THẬT trong mẫu:**

```bash
mysql -h127.0.0.1 -uroot <db> -N --raw -e "SELECT template FROM report_templates WHERE id=<ID>;" \
  | grep -o '{{[A-Z_]*}}' | sort | uniq -c
```

⚠️ **Mẫu ERP có chỗ đặt SAI TÊN BIẾN — đừng tin nhãn in ra** (đã trả giá 2026-08-24, Redmine
#11170). Mẫu 277 "Phiếu yêu cầu kiểm tra sửa chữa bảo hành" in nhãn `Ghi chú:` nhưng chỗ điền lại
là `{{DIA_CHI}}`; mẫu **không hề có** biến `GHI_CHU`. Service khai `'GHI_CHU' => $model->note` nên
dòng Ghi chú luôn trắng.

Cách xử lý khi gặp: **KHÔNG sửa mẫu** (mẫu dùng chung với ERP, sửa là ảnh hưởng cả 2 cổng) mà
**điền cả 2 tên biến** — tên sai để bản in chạy đúng ngay, tên đúng để mẫu sửa lại sau vẫn chạy:

```php
'DIA_CHI'  => $model->note,   // mẫu ERP 277 đặt nhầm biến ở dòng "Ghi chú:"
'GHI_CHU'  => $model->note,   // tên đúng, giữ sẵn cho khi mẫu được sửa
```

Nếu mẫu **không có chỗ nào** cho trường cần in (không nhãn, không biến) thì phải **hỏi lại**, vì
thêm là phải sửa mẫu bên ERP — không tự quyết.

---

## 4e. IN DANH SÁCH: ô "Thời gian" và cột ngày — 2 lỗi đã lặp qua 3 màn

Hai lỗi này bị bắt ở Phiếu cung cấp thông tin (Redmine #11207), rồi **lặp nguyên xi** ở Phiếu bảo
hành (#11271) và còn nằm sẵn ở Báo giá dịch vụ — vì mỗi service in tự viết lấy một bản.

### 1. Không lọc ngày thì ô "Thời gian" ghi **"Tất cả"**, KHÔNG để trống

```php
// SAI — không lọc ngày thì ra chuỗi rỗng, người nhận bản in không biết lấy khoảng nào
$time = ($startDate ? … : '') . ' - ' . ($endDate ? … : '');
'THOI_GIAN' => trim($time) === '-' ? '' : $time,

// ĐÚNG
'THOI_GIAN' => $this->periodText($startDate, $endDate),
```

Ô trống đọc như **thiếu dữ liệu**, không đọc thành "không lọc". Cùng cách hiển thị với ô "Phòng
ban" ngay cạnh — ô đó đã ghi "Tất cả" từ đầu, để hai ô cạnh nhau mà một ô trống là lộ ngay.

### 2. Cột ngày trong BẢNG danh sách phải kèm GIỜ

```php
'…' . $this->td($this->listDateTime($row->created_at), 'left')   // 28/07/2026 09:15
```

Bản in danh sách phải khớp cột cùng tên **trên màn hình**, mà màn hình hiện `d/m/Y H:i`. In mỗi
ngày thì hai phiếu lập cùng ngày trông y hệt nhau, không biết cái nào trước.

⚠️ **Chỉ áp cho bản in DANH SÁCH.** Bản in MỘT phiếu (`NGAY_LAP` trên chứng từ) vẫn chỉ ghi ngày —
chứng từ giấy không ghi giờ lập.

### Dùng trait, đừng chép công thức

Cả hai quy tắc nằm ở `Modules/CustomerCare/Services/Concerns/PrintsListPeriod.php`
(`periodText()` + `listDateTime()`). Service in danh sách `use` trait đó là xong. Chép công thức ra
ngoài chính là lý do lỗi lặp qua 3 màn.

**Tự kiểm** — mở bản in danh sách khi KHÔNG lọc ngày:

- dòng đầu phải là `Thời gian: Tất cả` (không phải `Thời gian:` trống, cũng không phải ` - `)
- cột ngày trong bảng phải có giờ: `28/07/2026 09:15`

```bash
# quét cả module xem còn service nào tự viết:
grep -rn "THOI_GIAN' => trim" Modules/<Module>/Services/                              # phải RỖNG
grep -rn "created_at)->format('d/m/Y')" Modules/<Module>/Services/*PrintService.php
```

Lệnh thứ hai **không nhất thiết phải rỗng**: nó bắt cả `NGAY_LAP` của bản in MỘT phiếu — chỗ đó chỉ
ghi ngày là ĐÚNG. Soi từng kết quả, chỉ sửa những dòng nằm trong hàm dựng BẢNG danh sách
(`listTable` / `getTableList…`).

---

## 4d. IN DANH SÁCH: BẮT BUỘC chốt TRẦN số dòng (chốt 2026-08-24)

Triệu chứng người dùng báo: *"nhiều máy tôi in không được"* — bấm In thì đơ, hoặc hộp thoại in
không hiện. Đừng đi tìm lỗi CSS: gần như luôn là **bản in danh sách không giới hạn số dòng**.

Số đo thật (Phiếu cung cấp thông tin, không lọc gì, tài khoản có quyền xem 4.980/10.150 phiếu):

| | Không chặn | Chặn 2.000 dòng |
| --- | --- | --- |
| Số dòng | 4.980 | 2.000 |
| HTML trả về | **3,84 MB** | 1,55 MB |
| Thời gian BE | 0,95s | 0,43s |
| Bộ nhớ đỉnh PHP | 116 MB | 90 MB |
| Số trang A4 ngang | ~170 | ~70 |

**Máy chủ KHÔNG phải thủ phạm** (0,95s là bình thường). Trình duyệt mới là: chuỗi 3,84 MB đó vừa
đổ vào DOM popup xem trước, vừa bị `document.write` chép sang cửa sổ in (**nhân đôi**), rồi trình
duyệt phải dàn ~170 trang. Máy yếu treo hoặc chết tab.

### BE — dùng trait dùng chung, đừng chép `->limit()` từng chỗ

`Modules/CustomerCare/Services/Concerns/LimitsPrintListRows` (trần hiện tại **2.000 dòng**):

```php
class FooController extends ApiController
{
    use \Modules\CustomerCare\Services\Concerns\LimitsPrintListRows;

    public function printListData(Request $request, FooPrintService $printService)
    {
        [$rows, $total] = $this->limitedPrintRows(
            $this->service->filteredQuery($request)->with([...])
        );
        // ...fill mẫu...
        return $this->responseJson('success', Response::HTTP_OK, $this->printListPayload($html, $total));
    }
}
```

`printListPayload()` trả kèm `total` / `limit` / `truncated` cho giao diện.

Từ 2026-08-26, `limitedPrintRows()` **trả sớm bộ rỗng khi vượt trần** và `printListPayload()` ép
`template` về chuỗi rỗng — vì giao diện chặn in hẳn (xem phần FE), dựng HTML ra chỉ để vứt đi.

⚠️ **2 cái bẫy đã dính khi làm:**

- **Đếm tổng PHẢI trên bản `clone` của query, TRƯỚC khi gắn `limit`.** Dùng chính query rồi mới
  `get()` thì Eloquent đã gắn `limit`, `count()` ra tối đa đúng bằng trần → `truncated` luôn `false`.
- **PHP 7.4 KHÔNG cho khai `const` trong trait** (tính năng của PHP 8.2). Khai vào là fatal
  *"Traits cannot have constants"* — để trần dưới dạng method `printListMaxRows()`.

### FE — vượt trần thì CHẶN HẲN, không in phần đầu (chốt 2026-08-26)

`reportPrintPreviewMixin` đọc `truncated` rồi dựng câu nhắc; `ReportPrintPreviewModal` nhận qua
prop `notice`. Khi có `notice`:

- **ẩn bản xem trước** (`v-if="!loading && !error && !notice"`)
- **ẩn hẳn nút In** (`v-if="!notice"` — không để nút xám, CLAUDE.md)
- máy chủ cũng **không dựng HTML** (xem `limitedPrintRows` trả sớm) — khỏi ghép ~1,6 MB rồi vứt

> Danh sách có **4.980** dòng, vượt mức in tối đa **2.000** dòng nên chưa in được. Vui lòng thu hẹp
> bộ lọc (khoảng thời gian, trạng thái…) rồi in lại, hoặc dùng Xuất Excel cho danh sách dài.

⚠️ **Quy ước cũ "in 2.000 dòng đầu kèm lời nhắc" đã BỎ.** Lý do user chốt: thà không in còn hơn in
ra bản thiếu dòng mà người cầm không để ý — bản in danh sách hay được ký / lưu hồ sơ.

5 quy tắc cho câu nhắc + luồng này:

1. **Đủ 3 ý: vì sao không in được · tổng bao nhiêu · làm gì tiếp.** Chỉ báo "vượt giới hạn" thì
   người dùng không biết xử lý thế nào.
2. **Câu chữ phải khớp thứ người dùng NHÌN THẤY.** Bản cũ ghi "bản in chỉ lấy 2.000 dòng đầu"
   trong khi giao diện ẩn luôn bản xem trước — đọc lên mâu thuẫn.
3. **KHÔNG dùng toast** — toast tắt sau vài giây, người dùng in ra mới phát hiện thiếu dòng.
4. Đặt **ngoài** `.report-print-content` để không lọt vào giấy; nền vàng nhạt + chữ xám, **không
   tô đỏ** (đỏ chỉ dành cho lỗi validate — CLAUDE.md).
5. ⚠️ **Xét `truncated` TRƯỚC nhánh "không có dữ liệu để in".** Vượt trần cũng cho nội dung rỗng,
   kiểm ngược thứ tự là màn báo *"Không có dữ liệu để in"* trong khi thực tế có mấy nghìn dòng —
   người dùng tưởng mất dữ liệu. Đã dính thật 2026-08-26.

**Cách test bắt được lỗi nhóm này:** luôn thử in ở trạng thái **KHÔNG lọc gì** trên dữ liệu thật
(danh sách lớn nhất), rồi thử lại với bộ lọc cho vài dòng. Chỉ test một nhánh là lọt — nhánh vượt
trần và nhánh bình thường đi qua hai đường khác hẳn nhau.

### Tự kiểm

```bash
# Không được còn ->get() trần trụi trong endpoint in danh sách
grep -n "function printListData" -A15 Modules/<Module>/Http/Controllers/V1/*.php | grep -n "get();"
```

Và hỏi lại nghiệp vụ trước khi nới trần: bản in là để **cầm tay đọc / ký / lưu**, không phải để
tra cứu. Cần cả nghìn dòng thì đúng công cụ là **Xuất Excel** (đã chia trang sẵn — `list-page`
mục 14c), không phải bản in.

---

## 5. Bảng có Ô GỘP (rowspan) in qua NHIỀU TRANG — đánh đổi, KHÔNG có cách vẹn cả đôi đường

Trình duyệt (`window.print`) **không thể lặp lại nội dung ô gộp ở đầu mỗi trang** — giới hạn cố hữu. Có 3 hướng, HỎI USER chọn:

| Hướng | Ô gộp | Khoảng trắng cuối trang | Ô trống/mất viền |
|-------|-------|-------------------------|------------------|
| Bỏ ô gộp, làm phẳng (lặp lại thông tin mỗi dòng) | Không | Không | Không |
| **Giữ ô gộp + `page-break-inside: avoid`** (khuyến nghị nếu muốn giữ merge) | Có (đẹp như preview) | Có | Không |
| Giữ ô gộp + chảy liền mạch | Có | Không | CÓ (ô gộp trống đầu trang sau) |

Cách giữ ô gộp mà KHÔNG có ô trống: **mỗi nhóm là 1 `<b-tbody class="xxx">`** + rule:
```css
table.table-bordered tbody.xxx { page-break-inside: avoid !important; break-inside: avoid !important; }
```
Với bảng KHÔNG có rowspan nhưng dòng cao (dễ bị cắt ngang trang làm rớt viền dưới): áp avoid ở **cấp dòng** — `tbody.yyy tr { page-break-inside: avoid !important }`.

> Lưu ý Vue 2: `<template v-for>` phải đặt `:key` trên phần tử con thật (`<b-tr :key>`), KHÔNG trên `<template>`. IDE báo lỗi code 33 "key should be on template" là quy tắc Vue 3 — bỏ qua.

---

## 6. Màn mẫu IN TỐT NHẤT project (tham khảo khi cần)

> Cả 3 màn dưới đây đều là **trang `/print` riêng** — thuộc nhóm ngoại lệ ở mục 0 (báo cáo tự dựng
> bằng Vue, màn HRM gốc). Làm chức năng In cho màn ERP→HRM thì mẫu để copy là **popup ở mục 8**
> (`pages/customer-care/wr-quotations/index.vue`), KHÔNG phải mấy màn này.

- `pages/assign/report/task-manager-by-employees/print.vue` — báo cáo bảng dài nhiều trang **không lỗi**: làm phẳng dữ liệu phân cấp (indent + class, KHÔNG rowspan ở tbody), truyền toàn bộ CSS qua `styles`, `table-layout: fixed` + cột cố định + viền 1px mọi ô.
- `pages/assign/assign_business/_id/print.vue` — `<colgroup>` + `generatePrintStyles()` tự nhân bản CSS vào cửa sổ in + ngắt trang mỗi phiếu bằng `page-break-after`.
- Màn tham chiếu đã sửa đầy đủ theo skill này: `pages/decision/category/insurance-packages/_id/print.vue`.

> KHÔNG có màn nào render PDF từ backend. Route `/print` ở `hrm-api` chỉ trả HTML template CKEditor, không phải PDF. Đừng đi tìm "đường tắt PDF".

---

## 7. Cách VERIFY lỗi layout in mà không cần đăng nhập

Lỗi tràn/cắt/viền thường thuần CSS. Dựng iframe rộng đúng khổ giấy, nạp print-app.css + styles, đo `getBoundingClientRect` — không cần login:
```js
const iframe = document.createElement('iframe')
iframe.style.cssText = 'width:190mm;height:400px;position:fixed;left:-9999px'  // A4 - lề 10mm x2
document.body.appendChild(iframe)
const doc = iframe.contentDocument
doc.open()
doc.write('<link rel="stylesheet" href="/css/print-app.css"/><style>'+injectedStyles+'</style>'
    + '<body class="document-editor">'+contentHTML+'</body>')
doc.close()
// so sánh table.getBoundingClientRect().right với body.getBoundingClientRect().right
// => overflowRightPx > 0 nghĩa là đang tràn mép phải
```

---

## Checklist debug nhanh khi user báo "in bị lỗi"

| Triệu chứng | Nguyên nhân | Fix |
|-------------|-------------|-----|
| Trường như ô input | Dùng `<input readonly>` | Đổi sang text `{{ }}` |
| Layout vỡ / dồn 1 cột khi in (preview OK) | Scoped CSS không sang cửa sổ in | Chuyển sang inline style / `options.styles` |
| Cột cuối bị cắt, mất viền phải (chỉnh lề/độ rộng vô ích) | `.container` content-box + padding 15px → tràn 30px | `#content,.container { box-sizing:border-box; padding:0 }` |
| Mất viền trên ở trang 2+ | `border-collapse: separate` chỉ vẽ border-top 1 lần | `collapse` + `border:1px` đủ 4 cạnh mỗi ô |
| Viền ngang đậm khác màu giữa nhóm | `print-app.css .table tbody + tbody { border-top:2px }` | Bỏ viền cấp tbody |
| Ô gộp trống có viền ở đầu trang sau | rowspan bị cắt ngang trang | `page-break-inside: avoid` mỗi nhóm (1 tbody) |
| Mất logo + phải Ctrl+P | Ảnh root-relative không tải ở about:blank | URL tuyệt đối `origin + require(...)` |
| Mất logo letterhead (ảnh tĩnh vẫn OK) | `companies.header` là path tương đối / `ERP_URL` rỗng → `src` 404, bị `display:none` | Mục 4b — chuẩn hoá `companies.header` về URL tuyệt đối, không trả `''` |
| Logo ra ĐÚNG ảnh nhưng SAI công ty | Lấy công ty người tạo / người đăng nhập thay vì `company_id` trên chứng từ | Mục 4b — `$bill->company_id` trước, người tạo chỉ là fallback |
| Cột Ghi chú tự phình rộng | auto-layout ăn theo text dài | `table-layout: fixed` + `<colgroup>` % |
| **In danh sách: bấm In thì đơ / hộp thoại in không hiện, nhiều máy bị** | Endpoint in danh sách `->get()` không giới hạn dòng (đo thật 4.980 dòng → HTML 3,84 MB → ~170 trang, DOM lại bị nhân đôi khi chép sang cửa sổ in) | Mục 4d — chặn trần 2.000 dòng bằng trait `LimitsPrintListRows` + báo rõ trên bản xem trước |
| **Bản in DANH SÁCH mất dòng mà không ai biết** | Chặn trần nhưng không nói gì / chỉ báo bằng toast | Mục 4d — dòng nhắc đặt trên bản xem trước, đủ 3 ý: in được bao nhiêu · tổng bao nhiêu · làm gì tiếp |
| **Tên người ký dính sát chức danh / "tăng khoảng cách người đề nghị và tên"** | Mẫu ký chỉ 2 dòng, `markSignatureSpace` không bắt; `padding` inline bị `.no-border td { padding … !important }` đè | Mục 8b — BE chèn `<div class="signature-space">` + inline `height:15px !important` (#11918) |
| **Khối KÝ TÊN dồn về trái, hụt so với mép phải** | Mẫu ERP khai cứng `width:827px` cho bảng ký `class="block no-border"`; rule `table:not(.no-border)` KHÔNG với tới nó | `#content table.block { width:100% !important; table-layout:fixed !important }` + `td { width:auto !important }` (mục 3b) |

## 8. Bản in mở bằng POPUP, KHÔNG mở trang riêng (chốt 2026-08-22) — CÁCH LÀM CHI TIẾT

*(Luật nằm ở mục 0; mục này là khuôn code để thi hành.)*

> Từ 08/10/2026 màn MỚI gọi popup bằng **`this.$printPreview({ url | decision | listRoute | page })`** (mục 0a)
> — một dòng, không đặt thẻ modal, không khai mixin. Khuôn mixin + thẻ `<ReportPrintPreviewModal>` dưới đây vẫn
> chạy (86 màn đang dùng), dùng khi cần điều khiển popup từ state của màn (vd chọn cột rồi mới in).
> `ReportPrintPreviewModal` có thêm 3 prop: `contentCss(root, { forPrint })` thay CSS mẫu ERP, `pageMargin`
> (lề `@page` = padding tờ giấy), `src` (nhúng trang in bằng iframe) — mặc định giữ hành vi cũ.

Nút **In** ở màn danh sách / chi tiết mở **popup xem trước** ngay tại chỗ. KHÔNG `window.open()`
sang trang `/print` nữa: mở tab mới làm mất ngữ cảnh đang xem, quay lại phải tải lại cả màn danh
sách kèm bộ lọc. Khuôn gốc: popup xem trước của màn Báo giá (`/assign/quotations/{id}`).

Bộ dùng chung — **chỉ cần khai báo, không viết lại**:

| Lớp | Dùng cái gì |
| --- | --- |
| Popup + nút In + CSS khi in | `components/print/ReportPrintPreviewModal.vue` |
| Nạp HTML từ BE, quản trạng thái | `utils/mixins/reportPrintPreviewMixin.js` |
| Biến `{{HEADER}}` (letterhead) ở BE | trait `Modules/CustomerCare/Services/Concerns/PrintsCompanyLetterhead` |

```js
mixins: [reportPrintPreviewMixin],
components: { ReportPrintPreviewModal },
// khổ dọc (1 chứng từ):
this.openPrintDetail('customer-care/wr-information-requests', item.id, 'Xem trước phiếu …')
// khổ ngang (danh sách theo bộ lọc):
this.openPrintList('customer-care/wr-information-requests', this.filters, 'Xem trước danh sách …')
```

```vue
<ReportPrintPreviewModal
    :show="printPreview.show" :html="printPreview.html" :loading="printPreview.loading"
    :error="printPreview.error" :title="printPreview.title" :landscape="printPreview.landscape"
    @close="printPreview.show = false" />
```

⚠️ Thẻ popup phải nằm **trong thẻ gốc của template**. Đặt sau `</div>` cuối là Vue báo
"template should contain exactly one root element"; đặt nhầm xuống dưới `<style>` thì webpack ném
`SassError: Invalid CSS after "}"` — cả 2 lỗi đều đã dính khi làm 3 màn CSKH.

### 8a. MỘT nguồn CSS cho cả xem trước và bản in

Xem trước và trang in **phải giống hệt nhau**. Muốn vậy chỉ được có MỘT nguồn CSS:
`utils/print/reportPrintStyle.js` → `buildReportPrintCss(root)`, gọi với `.report-print-content`
cho popup và `body` cho trang in. Component KHÔNG được có rule nội dung trong `<style>` của nó
(chỉ style khung popup) — thêm vào đó là sinh nguồn thứ hai, sửa một bên quên bên kia là lệch
(user đã bắt được: xem trước chữ thường mà in ra đậm).

3 chỗ nhất định phải khai, nếu không 2 bên KHÔNG BAO GIỜ khớp:

| Thuộc tính | Vì sao lệch |
| --- | --- |
| `text-align` | UA đặt `table { text-align: start }`, trang HRM đặt `left` → phải khai lại cho `table/tr/th/td` |
| `line-height` | UA để `normal` cho bảng, trang HRM có sẵn giá trị khác → khai `line-height: inherit` |
| mọi thuộc tính hình thức | trong popup còn cả bootstrap + CSS toàn cục → phải `!important` |

⚠️ Khối CSS nằm trong **template literal** — TUYỆT ĐỐI không dùng dấu \` trong chú thích, một dấu
là đứt chuỗi và hỏng cả file.

**Cách tự kiểm (đã dùng để chốt)** — dựng iframe bằng đúng `printCss()` rồi so từng phần tử:

```js
const root = vm.$refs.printContent
const f = document.createElement('iframe')
f.style.cssText = `position:fixed;left:-9999px;width:${root.clientWidth}px;height:900px`
document.body.appendChild(f)
f.contentDocument.write('<html><head><style>'+vm.printCss()+'</style></head><body>'+root.innerHTML+'</body></html>')
// so getComputedStyle từng phần tử của root vs iframe -> phải LỆCH 0
```

Bề rộng iframe phải bằng bề rộng vùng xem trước, nếu không `height` chênh và báo động giả.

### 8b. Hình thức bản in — bám bản in báo giá

- **Letterhead đầu trang**: mẫu in ERP nào cũng mở đầu bằng `<img src="{{HEADER}}">`. Service quên
  truyền biến `HEADER` thì bản in **trống phần đầu, không có lỗi nào báo ra** — cả 3 màn CSKH đã
  dính. Lấy ảnh theo `company_id` GHI TRÊN CHỨNG TỪ (bản in danh sách thì lấy công ty người đang
  đăng nhập, xem mục 4b). Ảnh kéo ngang hết bề rộng giấy, giống dải đầu file Excel.
- **Cỡ chữ**: văn bản `13px`, bảng `10px`, tiêu đề `h3 18px`, font `Times New Roman`.
- **Nội dung soạn bằng CKEditor** (điều khoản báo giá) mang theo `font-size` inline, thường 18px,
  in ra to gấp rưỡi phần còn lại → ép về 13px:
  `div[style*="font-size"], span[style*="font-size"], p[style*="font-size"] { font-size: 13px !important }`
- **In**: mở cửa sổ riêng rồi `print()`, KHÔNG `window.print()` trên trang HRM (dính sidebar/topbar).
  Chờ ảnh letterhead `load` xong mới in, kèm lưới an toàn 3 giây.
- `@page`: `A4 portrait` cho chứng từ, `A4 landscape` cho danh sách; lề `12mm 10mm`.
- **Tiêu đề phiếu**: mẫu ERP không dùng `<h1>/<h3>` — tiêu đề là `<strong>` trong ô căn giữa của
  bảng bố cục (`table.no-border`). Không khai riêng thì nó bị rule "ép cỡ chữ" kéo xuống 10px, đọc
  rất bé. Cho `17px`.
- **Bảng bố cục vs bảng dữ liệu**: `table.no-border` là bố cục (thông tin đầu phiếu, chữ ký) → chữ
  13px, không viền; bảng còn lại là dữ liệu → 10px, có viền.
- **Khoảng trắng**: mẫu ERP giãn dòng bằng `<p>` rỗng và `<br><br>` → ẩn `p:empty`, `div:empty`,
  `br + br`; `p { margin: 0 0 2px }`; `line-height: 1.25`.
- **Chỗ ký**: vùng ký của mẫu là 3 dòng *chức danh → dòng chỉ có `&nbsp;` → tên người*. Dòng giữa
  chính là chỗ đặt bút nhưng chỉ cao 1 dòng chữ (~15px), in ra không đủ ký. CSS không chọn được
  phần tử "chỉ chứa khoảng trắng" nên `markSignatureSpace(html)` gắn class `.signature-space` ngay
  khi NHẬN HTML (không đợi Vue render — lúc html vừa về thì `loading` vẫn true, `$refs` chưa có),
  rồi CSS nới lên `56px`. Popup và bản in dùng chung đúng chuỗi HTML đó.
- **Mẫu ký chỉ có 2 dòng** (*chức danh* rồi ngay *tên người*, KHÔNG có dòng `&nbsp;` ở giữa — vd mẫu
  199-202 Phiếu đề nghị thu tiền): `markSignatureSpace` cần ≥3 dòng nên bỏ qua, tên dính sát chức
  danh. QA hay báo "tăng khoảng cách giữa người đề nghị và tên người lập" (#11918). Cách làm:
  - Chèn ở **BE lúc render**, KHÔNG sửa `report_templates` (mẫu dùng chung với cổng ERP): regex tìm ô
    chứa `<strong>{{TEN_PLACEHOLDER}}</strong>` rồi chèn `<div class="signature-space">&nbsp;</div>`
    lên đầu ô. Mẫu đổi khuôn thì regex trượt, bản in giữ nguyên như cũ. Khuôn copy:
    `BillIncomeRequestPrintService::widenSignatureSpace()`.
  - ⚠️ **ĐỪNG dùng `padding-top` inline** cho ô ký: CSS chung ép
    `.no-border td { padding: 1px 2px !important }` → padding bị nuốt, HTML trả về trông đúng nhưng
    popup KHÔNG đổi gì (#11918 lần 1 báo xong mà user vẫn thấy dính). Kiểm chuỗi HTML là chưa đủ —
    phải nhìn popup.
  - Cỡ: `56px` chuẩn là **quá xa** với vùng ký 2 dòng (user chê cả 56 lẫn 30), user chốt **15px**.
    Đè riêng bằng inline `style="height: 15px !important; line-height: 15px !important"` trên chính
    div đó (inline `!important` thắng `!important` của stylesheet) — KHÔNG sửa class
    `.signature-space` chung vì các mẫu 3 dòng đang dùng 56px.
- **Rác của tiện ích trình duyệt**: ẩn `img[src^="chrome-extension"]`, `img[src^="moz-extension"]`,
  `.ddict_btn` — chúng chèn vào DOM và lọt cả vào giấy.

Tự kiểm: mở popup → thấy letterhead trải hết bề ngang, và chạy trong Console
`new Set([...document.querySelectorAll('.report-print-content div,span,p,td,th')].map(e => getComputedStyle(e).fontSize))`
chỉ ra **2 giá trị**: 13px và 10px.
