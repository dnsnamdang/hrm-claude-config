---
name: list-page
description: Quy tắc xây dựng màn danh sách với permission theo cấp
---

# Quy tắc xây dựng permission cho các màn danh sách tổng hợp
- Áp dụng cho các bảng có các field: company_id, department_id, part_id (field này có thể có hoặc không) =>> quyền Xem là **MỘT mã `<phan_he>.<doi_tuong>.view` có `scopes`** (1 Bộ phận · 2 Phòng ban · 3 Công ty · 4 Tổng công ty) khai trong Catalog, mức nào do admin chọn khi cấp cho Vai trò. **KHÔNG tạo 4 quyền "Xem … theo công ty / theo phòng ban / theo bộ phận / Xem tất cả"** (kiểu seeder cũ, bỏ từ 06/11/2026). Cách khai mã: skill `permission-seeder`
- BE lọc bằng `HrmScopeContext::applyCurrent($query, '<mã>.view', [...cột..., 'mode' => 'record_unit'])` — đủ bảng nhánh lọc ở skill `permission-seeder` mục "Lọc dữ liệu danh sách theo phạm vi". KHÔNG tự viết `if` theo từng mức, KHÔNG truyền mã vào `checkPermissionList`
- Phạm vi Tổng công ty (4) =>> Lấy tất cả bản ghi trừ trạng thái Đang tạo / Nháp
- Bộ lọc luông bắt đầu bằng: Lọc theo công ty >> Lọc theo phòng ban >> lọc theo bộ phận
- **PANEL DUY NHẤT LÀ `V2BaseSmartFilterPanel`, VÀ LUÔN BẬT `floating`** (user chốt 2026-09-21). `V2BaseFilterPanel` **ĐÃ BỊ XOÁ** khỏi repo ngày 2026-09-21 — 56 màn cuối cùng đã chuyển hết sang panel mới; đừng tạo lại, đừng copy pattern slot `#advanced-filters` từ git history.
  - Khuôn tham chiếu chuẩn: **`pages/master-data/product-natures/index.vue`** (`http://127.0.0.1:3002/master-data/product-natures`).
  - Khai tối thiểu: `table` (khoá lưu cấu hình theo user) · `floating` · `:filter-fields` · `:filters` · `:collapsed` · `:quickSearchValue` + `quickSearchPlaceholder` · 5 sự kiện `@toggle-panel @quick-search-change @filter-change @search @reset`.
  - **Ô TÌM NHANH LÀ BẮT BUỘC ở MỌI màn danh sách — CẤM `:show-quick-search="false"`** (user chốt 24/09/2026). Tắt cờ này KHÔNG chỉ mất ô tìm nhanh: panel tự chuyển sang **kiểu màn BÁO CÁO** (`actionsAtBottom`, `V2BaseSmartFilterPanel.vue` ~dòng 401) — nút **Tìm kiếm / Làm mới biến khỏi hàng trên cùng**, dồn xuống đáy khối nâng cao, user phải bấm "Tìm kiếm nâng cao" mới thấy. Nhìn vào là lệch chuẩn hoàn toàn so với mọi màn khác.
    - Cờ này chỉ dành cho **màn BÁO CÁO thống kê** kiểu `pages/assign/report/*` (chọn kỳ rồi mới chạy). Màn tra cứu danh sách phiếu — kể cả màn "báo cáo" chỉ đọc như Danh sách hàng mượn — vẫn là **màn danh sách**, phải có ô tìm nhanh.
    - **"ERP không có ô tìm nhanh" KHÔNG phải lý do để tắt**: ERP là nguồn NGHIỆP VỤ, HRM là nguồn GIAO DIỆN (skill `erp-to-hrm-screen`, nguyên tắc gốc). Đã dính thật ở `borrow-stocks` + `borrow-expiring` (sửa 24/09/2026).
    - **BE chưa có param `keyword` thì THÊM vào BE**, đừng tắt ô cho khỏi phải làm. Chọn đúng những cột ĐANG HIỆN trên bảng thuộc **nội dung của chính phiếu** (mã phiếu, tên/mã hàng, khách hàng…) — **KHÔNG** đưa Người tạo / Người duyệt vào ô tìm nhanh: các trường người dùng hệ thống luôn là **select ở bộ lọc nâng cao** (user chốt 06/10/2026, #11373), gom cụm OR trong **MỘT closure** (để phẳng là lộ dữ liệu ngoài phạm vi quyền), cho vào `ignoredFields` phía FE (chờ Enter), và placeholder liệt kê đúng các trường đó.
  - Ô lọc khai bằng **schema `filterFields`** (computed), KHÔNG dựng markup tay. Chỉ ô cần logic riêng (tìm từ xa, chip, cascade, khoá theo ô khác) mới dùng slot `#field-<key>`.
  - **Bộ lọc nằm trong MODAL → thêm prop `in-modal`**: panel truyền xuống `V2BaseFilterFieldControl` để ô chọn render `V2BaseSelectInModal` (dropdown neo vào `.modal-content`). Thiếu là danh sách select2 xổ ra NGOÀI modal và bị lớp phủ che. Xem skill `modal-popup`.
  - **Ô chọn NHIỀU**: khai `multiple: true` trên field — control tự truyền `extraSettings: { multiple: true }`, panel tự dùng vỏ `variant: 'tags'`. KHÔNG viết slot riêng chỉ để bật multiple.
  - **Ô lọc BẮT BUỘC chọn** (kỳ báo cáo, năm, tháng…): khai `required: true` trên field → nhãn floating kèm dấu `*`.
- **KHOẢNG CÁCH TRÊN / DƯỚI KHỐI LỌC = `pb-2` (0.5 × `$spacer 1.5rem` = 12px)** — chốt 2026-09-21, **đo thật trên trình duyệt** ở màn mẫu `/master-data/product-natures`:
  - Vỏ trang: `<div class="v2-styles min-vh-100 d-flex justify-content-center pt-2"><div class="container-fluid">`. ⚠️ `pt-2` ở đây **ra 0px**, không phải 12px — `assets/scss/v2-styles.scss` có rule `&.min-vh-100.pt-2 { padding-top: 0 !important }` để khớp khoảng cách của `/assign/dashboard`. Khối lọc nằm **sát** mép trên vùng nội dung; đừng "sửa" cho nó thành 12px.
  - Xuống bảng: **12px**, do chính component `V2BaseSmartFilterPanel` mang `mb-2` (`$spacer * .5` = 0.75rem = 12px, đúng bằng `pb-2`).
  - Đệm trong card: `.smart-filter-card { padding: 10px 16px }` — của component.
  - **Màn KHÔNG tự khai padding/margin riêng cho khối lọc** (không `p-3`, không `mt-*`, không `mb-*` chèn thêm) — mỗi màn một khoảng cách là lỗi, không phải tuỳ biến. Cần đổi thì sửa trong component để cả 107 màn đổi cùng lúc.
- **Tiêu đề panel bộ lọc để mặc định `Bộ lọc danh sách`** — KHÔNG truyền prop `title`/`subtitle` để ghi riêng cho từng màn (`Bộ lọc danh sách khách hàng`, `Bộ lọc Issue`, `Bộ lọc hàng hoá`…). Tiêu đề bảng bên dưới đã nói rõ đang xem gì; `V2BaseFilterPanel` đã đặt sẵn default nên chỉ cần bỏ prop đi
- **Khoảng "từ ngày – đến ngày" LUÔN gộp về MỘT ô lọc** (user chốt 2026-09-09). Khai đúng một field `type: 'date-range'` + `resetKeys: ['<key từ>', '<key đến>']`; `V2BaseFilterFieldControl` tự render 2 datepicker ngăn bởi dấu `→`, panel tự chọn vỏ `variant="range"`. **Hai key gửi lên máy chủ giữ nguyên** nên `loadData()` và BE không phải sửa gì. Áp cho MỌI cặp khoảng, không riêng ngày (số tiền từ–đến, số lượng từ–đến… cũng một ô).
  - Vì sao: tách hai trường thì hàng lọc dài thêm một ô cho cùng một điều kiện, và trong "Cài đặt bộ lọc" user phải bật/tắt **hai lần** mới ẩn nổi một điều kiện — ẩn nhầm một nửa là lọc ngầm bằng ô không nhìn thấy.
  - `resetKeys` là bắt buộc: nó vừa để xoá đủ 2 key khi user ẩn trường, vừa để nhãn floating biết "có giá trị" (một trong hai ô có ngày là nhãn phải bay lên). Thêm `inputCount: 1` vì đây là **một** ô nhập, không khai thì panel đếm 2 và mất ngưỡng bộ lọc gọn.
  - **Đổi 2 field cũ thành 1 field mới KHÔNG làm hỏng cấu hình user đã lưu**: `mergedFields()` bỏ qua key không còn trong schema và tự thêm key mới với `isVisible: true`. Nhưng nhớ kiểm popup "Cài đặt bộ lọc" một lần sau khi đổi — phải thấy đúng MỘT dòng ("Ngày tạo"), không còn 2 dòng cũ.
  - **Ô này phải chạy ở CẢ HAI chế độ.** Trong khối nâng cao có floating thì viền do vỏ `.ff--range .ff__control` vẽ, nên cụm để `display: contents`; còn ở **bộ lọc gọn** (dàn ngang, không có vỏ nào) thì cụm phải TỰ vẽ viền — panel truyền `range-boxed`, thiếu là hai datepicker rời ra với dấu `→` trần ở giữa, nhìn như hai trường khác nhau. Màn chưa bật `floating` thì chế độ gọn không có nhãn, nên placeholder tự ghép tên trường: "Ngày tạo từ" / "Ngày tạo đến" thay vì "Từ ngày" / "Đến ngày". Sửa xong nhớ thử cả hai: mở "Cài đặt bộ lọc" tắt bớt trường cho còn ≤ 3 ô để panel nhảy sang chế độ gọn.
- **Nhãn floating là chuẩn của khối "Tìm kiếm nâng cao"** (user chốt 2026-09-07, mẫu: `pages/assign/prospective-projects/index.vue`). Bật bằng prop `floating` trên `V2BaseSmartFilterPanel`: nhãn nằm giữa ô khi rỗng, bay lên đè viền trên khi ô có dữ liệu hoặc đang focus; ô cao **32px** (hạ từ 36px ngày 22/09/2026 — xem mục bên dưới). Panel tự bọc `V2BaseFloatingField`, tự tính `hasValue` (field gom nhiều ô thì dựa vào `resetKeys` — **phải khai**), tự truyền chiều cao xuống `V2BaseSelect`. Prop mặc định `false` **chỉ vì lý do kỹ thuật** — **mọi màn đều phải khai `floating`**, không có ngoại lệ (2026-09-21: 51 màn còn thiếu đã được bật hết). **Nút phụ đi kèm nhãn** (công tắc ổ khoá "xem cả danh mục đã khoá" của ô Công ty – Phòng ban – Bộ phận) gắn qua slot **`label-suffix`** của `V2BaseFloatingField`, KHÔNG nhét vào trong ô (tranh chỗ với mũi tên select và nút ×) — `V2BaseCompanyDepartmentFilter` đã làm sẵn cho cả 3 ô, màn không phải khai gì. ⚠️ Nhãn float lên viền thì icon co còn ~14px, nên nút bắt buộc mang class `ff-label-action` (component nới vùng bấm bằng `::after { inset: -9px }` → vùng bắt chuột ~32px). Tự dựng nút phụ mới cũng phải theo đúng khuôn đó, nếu không user phải rê chuột cực khéo mới trúng. Chi tiết + biến thể `range`/`tags` + bẫy specificity: xem skill `erp-to-hrm-screen`, file `references/khuon-man-mau.md`.
- **Placeholder của ô lọc phải NÓI ĐÚNG trường đó lọc gì** (user chốt 2026-08-15), theo công thức:
  - Ô tìm nhanh: **`Tìm theo <các trường BE thực sự lọc>`** — phải liệt kê đúng, đừng ghi "Tìm kiếm..." chung chung.
  - **Khối nâng cao có `floating`** → **BỎ placeholder trùng nhãn**. Nhãn floating đã nói tên trường rồi; lúc nghỉ nhãn nằm đúng chỗ placeholder (component tự giấu placeholder), lúc float thì placeholder hiện ra lặp lại y hệt nhãn. Chỉ giữ placeholder khi nó nói THÊM: `Gõ để tìm khách hàng...`, `dd/mm/yyyy`.
  - **Màn CHƯA bật `floating`** — từ 2026-09-21 KHÔNG còn màn nào như vậy; phần dưới chỉ để đọc hiểu code cũ. Không có nhãn floating thì placeholder là thứ DUY NHẤT cho user biết ô đó là gì, nên giữ công thức cũ: ô chọn = **`Chọn <tên trường>`** (`Chọn trạng thái`, `Chọn quốc gia`), ô gõ tay = **`Nhập <tên trường>`** (`Nhập số tiền`). Không phải khai tay: ở chế độ gọn panel truyền `labelless` xuống `V2BaseFilterFieldControl`, control **tự sinh** placeholder từ `label` theo đúng công thức trên.
  - **CẤM** `Tất cả`, `-- Tất cả --`, `Chọn...`, `--Chọn--`, để trống.
  - Quy tắc này áp cho CẢ placeholder viết trong slot `#field-*`, không riêng `filterFields`.
- **Ô lọc phân hệ Quản lý công việc (assign) dùng FLOATING LABEL** (chốt 2026-09-01): bọc `components/V2BaseFloatingField.vue` thay cho cặp `V2BaseLabel` + control. Khuôn mẫu: `pages/assign/prospective-projects/index.vue`, e2e đối chiếu: `e2e/tests/assign/prospective-projects-filter.spec.ts`.
  - `<V2BaseFloatingField label="Nguồn vốn" :has-value="!!filters.funding_source_id">` — `has-value` do page truyền **tường minh**; `:placeholder-shown` vô dụng với Select2. Ô autocomplete bám biến hiển thị (`customerQuery`), KHÔNG bám `id` — chọn xong mới có id thì nhãn bay lên trễ.
  - **Mọi `V2BaseSelect` / `V2BaseSelectInModal` trong ô floating phải truyền `height="32px"`** — `updateHeight()` ghi inline `!important` nên CSS ngoài không đè nổi. Prop mặc định `null` nên màn khác không đổi.
  - Cặp ngày "từ … đến" gộp thành MỘT ô `variant="range"` (bớt hẳn 1 ô). Ô chip/multi-select dùng `variant="tags"` (ô cao tự động theo số chip) — nhưng nhãn vẫn theo **đúng quy tắc chung**: nghỉ ở giữa ô, bay lên khi có chip. KHÔNG cho float sẵn, vì như vậy nó hiển thị lệch hẳn với các select còn lại trong cùng panel. Component chip phải tự truyền `has-value` (đếm chip đang chọn) và **giấu placeholder riêng của nó** khi chưa float (`.ff--tags:not(.is-float) .csp-placeholder { color: transparent }`), không thì chữ chồng lên nhãn.
  - Đệm phải của `.ff--tags` chỉ `--ff-pad-x`, KHÔNG dùng `--ff-pad-r` 30px như ô thường: component chip đã tự vẽ mũi tên và chừa chỗ, chừa thêm nữa là mất một khoảng trống to bên phải.
  - **Nhãn nằm TRONG ô (chưa float) để `font-weight: 400`**, bay lên viền mới in đậm 600 — lúc nằm trong nó đóng vai placeholder, đậm nhìn như đã nhập sẵn dữ liệu. Phải khai tay `.ff:not(.is-float) .ff__label { font-weight: 400 }` vì `.ff__label` là thẻ `<label>`, ăn rule toàn cục `label { font-weight: 600 }` của `custom-theme.scss`.
  - **Hiệu ứng focus lấy theo ô TÌM NHANH đang hiển thị**: viền `#1976d2`, KHÔNG quầng sáng. ⚠️ Đừng chép theo rule trong `V2BaseFilterPanel` (`#16a34a` + quầng) — rule đó bị `assets/scss/custom-theme.scss` (`.form-control:focus,:hover { border-color:#1976d2 !important }`) đè mất; đo trên trình duyệt mới ra giá trị thật.
  - **`.ff` phải là stacking context riêng (`z-index: 0`) và nhãn `z-index: 10000`**: Select2 gán `z-index: 9999` cho `.select2-container--open`, không nâng nhãn lên là khung select vẽ đè, viền cắt ngang chữ nhãn khi mở dropdown.
  - Component tự render nhãn (`V2BaseCompanyDepartmentFilter`, `CheckboxMultiSelect`, `CascadePairSelect`) nhận prop `floating` **opt-in, mặc định `false`**; bên trong chúng phải bỏ viền `.cps-control`/`.csp-control` vì viền đã do `.ff--tags .ff__control` vẽ, để cả hai là **viền đôi**.
  - Panel cha BẮT BUỘC khai `--panel-bg` khớp nền thật, quên là nhãn hiện vệt trắng lệch màu trên viền.
  - Khoảng cách hàng **18px**, không dưới 16px: nhãn float nhô lên ~5.5px, gap hẹp hơn là nhãn dính vào ô hàng trên. `V2BaseSmartFilterPanel` **tự lo** phần này (2026-09-19): panel bật `floating` sẽ khai thêm class `.smart-advanced-filters--floating` → `.form-row { row-gap: 18px }` + `margin-bottom: 0` cho mọi `col-*`. Page **KHÔNG** tự thêm `mb-*` vào ô lọc. Trước đó panel ép cứng `margin-bottom: 0.5rem !important` cho mọi màn, đo thật trên `/meeting/bookings` ra **8px** — nhãn float chỉ còn hở 3px so với đáy ô hàng trên; sau khi sửa: gap **18px**, hở **13px**. Dùng `row-gap` chứ không tăng `margin-bottom` vì margin cộng luôn một khoảng thừa dưới hàng cuối. ⚠️ Nhánh KHÔNG floating giữ nguyên 8px (đã đo lại `/assign/tasks`: 8px) — đổi cả hai là 88 màn khác tự dưng giãn ra. **18px tính cả chỗ nối**: hở giữa hàng TÌM NHANH (hoặc hàng tiêu đề) và hàng ô lọc ĐẦU TIÊN cũng phải 18px — màn chỉ có một hàng ô lọc (`/meeting/rooms`) thì đây là chỗ chật DUY NHẤT, `row-gap` không với tới. Panel lo bằng `padding-top: 10px` trên chính khối lọc (8px `margin-bottom` của hàng tìm nhanh + 10px = 18px), KHÔNG nới `margin-bottom` hàng tìm nhanh: lúc panel đóng `v-show` cho khối lọc `display: none` nên padding tự mất, hàng tìm nhanh giữ nguyên nhịp 8px sát bảng (đo: panel đóng → 19px tới mép card, y như trước).
  - ⚠️ Chỉ áp cho **panel bộ lọc**. Form Tạo/Sửa, modal, màn chi tiết vẫn giữ nhãn-trên-ô-dưới.
- ⚠️ **CSS cho phần tử do COMPONENT DÙNG CHUNG render thì phải nằm TRONG component đó, KHÔNG để ở `v2-styles.scss`** (chốt 2026-09-21, sau bug thật trên bản deploy).
  - 226 file import `@/assets/scss/v2-styles.scss` bên trong `<style lang="scss" scoped>`. `scoped` khiến Vue gắn `data-v-<hash CỦA TRANG>` vào **mọi** selector của file đó. Phần tử do component con render mang `data-v` của COMPONENT nên **không selector nào khớp** → rule im lặng không áp dụng.
  - Trên dev server nó chỉ chạy khi TÌNH CỜ có component nào đó trên trang import `v2-styles.scss` **không** scoped → cùng một bản build, màn này đúng màn kia vỡ, rất khó lần.
  - Ca đã trả giá: `.d-contents { display: contents }`. Cột gộp nhóm (Công ty–Phòng ban, Nhóm ngành–Ứng dụng) do `V2BaseSmartFilterPanel` render; thiếu rule thì 2 `col-md-3` bên trong bị gói vào một cột block hẹp → **ô lọc co sập còn 7px** (`hrm-crm.eteksofts.com/finance/warehouse-export-requests`), trong khi `/assign/customers` cùng bản build lại đúng 323px. Đã chuyển 4 rule `.d-contents` vào khối `<style>` **không scoped** của chính panel.
  - Quy tắc: viết CSS cho phần tử của component X → đặt trong `<style>` của X. Cần dùng chung nhiều component → đặt ở CSS toàn cục nạp qua `nuxt.config`, **đừng** dựa vào `v2-styles.scss` được ai đó import không scoped.
  - **Đo trên trình duyệt phải đo CẢ CHIỀU RỘNG**, không chỉ chiều cao — lỗi này cao vẫn đúng chuẩn nên audit chỉ đo cao sẽ báo "đạt".
- **SLOT `#field-*` KHÔNG ĐƯỢC TỰ VẼ `V2BaseLabel`** (chốt 2026-09-21). Field khai `hideLabel: true` là panel KHÔNG bọc vỏ floating -> slot phải tự lo nhãn, và kết quả là **ô đó lạc loài: nhãn tĩnh nằm trên ô, cao hơn các ô bên cạnh nguyên một dòng**. Đã dính **24 slot ở 13 file** trước khi bị phát hiện.
  - Chỉ dùng `hideLabel: true` cho component **tự vẽ nhãn cho NHIỀU ô** (`V2BaseCompanyDepartmentFilter`, `V2BaseFieldCategoryApplicationFilter`) — và component đó phải nhận `:floating="true"`.
  - Ô đơn trong slot: **bỏ `hideLabel`**, slot chỉ render control, để panel bọc floating.
  - Cặp "từ – đến" mà panel chưa có `type` sẵn (tiền, số lượng): khai `variant: 'range'` + `resetKeys` + `inputCount: 1`, slot render 2 control + `<span class="ff__sep">→</span>`. **Control bên trong phải bỏ viền riêng**, nếu không thành viền lồng nhau (vỏ `.ff--range` đã vẽ viền) — `V2BaseFloatingField` đã xử sẵn cho `.mx-input`, `.v2-input`, `.v2-currency-input`.
  - Tự kiểm: `grep -n "#field-" -A 6 <file> | grep V2BaseLabel` phải RỖNG.
- **MỌI Ô LỌC TRONG PANEL PHẢI CAO BẰNG NHAU, CHUẨN HIỆN HÀNH LÀ `32px`** (biến `--ff-h` trong `V2BaseFloatingField`).

  > ⚠️ **Chuẩn đã hạ 36px → 32px ngày 22/09/2026** (commit `2a6e59432` "fix bug", `hrm-client`), sửa
  > luôn cả docblock trong component: chỗ trước đây coi ô datepicker 32px là *"lệch 4px"* nay ghi
  > *"CÙNG giá trị với chuẩn hiện hành"*. Tài liệu này viết lúc 10:31 cùng ngày, code đổi lúc 14:28
  > nên từng lệch nhau 4 tiếng — **số đúng là 32px**. Muốn đổi lại thì sửa `--ff-h`, đừng sửa từng màn.

  Verify 21/09/2026 (khi chuẩn còn là 36px) phát hiện 4 lỗi cùng một gốc: CSS của `.ff` **thua specificity** CSS riêng của từng control. Đã vá trong `V2BaseFloatingField`, nhưng nhớ nguyên tắc khi thêm control mới:
  - Control nào cũng tự khai chiều cao bằng selector nặng + `!important` (`div.v2-select.v2-select--sm …` 7 class, `div.v2-datepicker__wrapper div.v2-datepicker--sm … input.mx-input` 5 class + 3 thẻ). Muốn đè phải viết selector **nặng hơn**, `!important` thôi KHÔNG đủ.
  - `V2BaseSelectRemote` / `V2BaseSelect` đặt trong slot `#field-*` **bắt buộc truyền `height` đúng bằng `--ff-h` (nay là `32px`)** — cùng giá trị với mặc định `--sm` của control nên hiện tại không lệch, nhưng vẫn khai để ô không trôi theo nếu một trong hai bên đổi số (đã dính lệch hàng ở 9 slot của 7 màn hồi chuẩn còn 36px).
  - ⚠️ Ô **chip / chọn nhiều** (`.ff--tags`) phải kiểm ở CẢ 3 trạng thái: rỗng, có 1 chip (nhãn đã float), chip tràn dòng. Chỉ đo lúc rỗng là bỏ sót — bản 22/09/2026 từng ra 32px lúc rỗng nhưng 38px khi có chip, vì `padding-top: 7px` lúc float cộng với chip select2 cao 22px. Đã vá bằng 3 rule trong `V2BaseFloatingField` (chip 18px, ô tìm inline 20px, `.select2-container` `display: block` để bỏ 0.56px baseline).
  - Ô **chọn nhiều** (`multiple: true`) có 3 bẫy: select2 tự vẽ **viền riêng** → viền đôi với vỏ `.ff--tags`; khung trong cao 32px → ô ra 42px; khối chip có `line-height: 34px` thừa. Cả 3 đã xử lý sẵn trong `V2BaseFloatingField`.
  - Ô chip lúc nhãn đã float cần `padding-top: 9px` — nội dung ô chip neo mép trên nên nhãn float (thò xuống ~7px dưới viền) sẽ **đè lên chip hàng đầu**.
  - **Tự kiểm bằng trình duyệt** (dán vào console, phải trả về mảng rỗng):
    ```js
    (() => { const r = {}; document.querySelectorAll('.smart-filter-card .ff .ff__control')
      .forEach(c => { const b = c.getBoundingClientRect(); (r[Math.round(b.top)] ??= []).push(Math.round(b.height)) })
      return Object.entries(r).filter(([, h]) => new Set(h).size > 1) })()
    ```
- **Bộ lọc ≤ 3 ô (TÍNH CẢ ô tìm nhanh) → bày hết ra 1 hàng, KHÔNG có nút "Tìm kiếm nâng cao"**: ô tìm nhanh thu ngắn lại, các ô lọc còn lại nằm ngang hàng và rộng bằng nhau, hiện sẵn ngay khi vào màn. Giấu 1-2 ô lọc sau 1 cú bấm là bắt user thao tác thừa, mà panel mở ra cũng chỉ lấp được 1/4 chiều ngang. `V2BaseSmartFilterPanel` **tự xử lý** bằng computed `isInlineMode` (đếm `visibleInputCount` + ô tìm nhanh) — page KHÔNG phải khai gì thêm; ⚠️ đếm theo **số Ô NHẬP thực tế**, KHÔNG phải số phần tử trong `visibleFields`: field gom nhóm render ra nhiều ô nên tính theo `resetKeys.length` (vd `org` = Công ty + Phòng ban + Bộ phận + Nhân viên = **4 ô**, `customer_scope_pairs` = 2 ô), cần khác thì khai `inputCount` trên field để đè. Đếm mỗi field là 1 thì bật đúng field gom nhóm thôi đã kín cả hàng mà panel vẫn tưởng "gọn" rồi bỏ mất nút "Tìm kiếm nâng cao"; user ẩn bớt trường ở popup "Cài đặt bộ lọc" thì panel tự chuyển sang hàng ngang, và ngược lại. Ở chế độ này ô lọc **vẫn dùng nhãn floating y như khối nâng cao** (user chốt 2026-09-09) — nhãn lúc nghỉ nằm giữa ô nên không chiếm thêm dòng, hàng lọc vẫn thẳng trục với ô tìm nhanh; ô tìm nhanh và ô lọc cùng cao **32px**. Trước đây chế độ này bỏ nhãn và chỉ dùng placeholder, kết quả là **cùng một màn mà bộ lọc gọn nhìn xấu hơn hẳn khối nâng cao**, và placeholder biến mất ngay khi chọn giá trị nên không còn gì cho biết ô đó lọc gì. Màn CHƯA bật `floating` thì vẫn chạy theo lối cũ (không nhãn, placeholder tự sinh từ `label`). Nút **"Cài đặt bộ lọc" cũng ẩn luôn** ở chế độ này (đã bày hết ra rồi thì không còn gì để bật/tắt) — **ngoại lệ**: panel gọn vì chính user tắt bớt trường (schema 6 trường, user để lại 2) thì vẫn giữ nút, không thì khoá mất lối duy nhất để bật lại. Màn còn dùng `V2BaseFilterPanel` cũ không có cơ chế này (panel cũ nhận ô lọc qua slot nên không đếm được) — chuyển sang panel mới thì được luôn.
- Style bắt buộc: luôn import `@import '@/assets/scss/v2-styles.scss';` trong thẻ `<style lang="scss">` của trang danh sách
- Các khối bộ lọc theo logic Cascading filter: Công ty =>> Phòng ban =>> Bộ phận; Dự án TKT =>> Giải pháp =>> Hạng mục

## Filter auto-search (chọn filter → search luôn)

> **LUẬT CHUNG CHO MỌI Ô LỌC** (user chốt 2026-09-21) — chia theo **cách người dùng nhập**:
>
> | Kiểu ô | Hành vi bắt buộc |
> | --- | --- |
> | **Ô CHỌN bằng chuột** (select, select2, chọn nhiều, datepicker, chip, ô Công ty–Phòng ban…) | **Chọn xong là TÌM LUÔN**, không bắt bấm nút |
> | **Ô GÕ TAY** (text, number, tiền, ô tìm nhanh) | **Nhấn Enter là TÌM**; không tự bắn API theo từng ký tự |
>
> - Ô chọn: do deep watcher trên `filters` lo (pattern bên dưới) — khoá của ô gõ tay phải nằm trong `ignoredFields` để không bắn API khi đang gõ; dùng `textFilterKeys(this.filterFields)` sinh tự động.
> - Ô gõ tay do **panel** render (`type: 'text' | 'number'`): `V2BaseFilterFieldControl` đã bắn `@enter`, panel nối vào `handleSearch` — **màn không phải khai gì**.
> - Ô gõ tay do **màn tự render trong slot `#field-*`** (ô tiền, ô autocomplete khách hàng…): panel KHÔNG với tới được, **màn phải tự gắn `@keyup.enter.native="<hàm search của màn>"`** — thiếu là Enter không ăn (đã dính 19 slot ở 13 màn, sửa 21/09/2026).
> - **Ngoại lệ duy nhất — màn BÁO CÁO** (`pages/assign/report/**`): truy vấn nặng, giữ nếp chờ bấm "Tìm kiếm". Riêng ô đổi hẳn cấu trúc bảng (Kỳ báo cáo, Tiêu chí theo dõi, Xem theo thời gian) thì vẫn tải lại ngay vì nó đổi luôn bộ ô lọc hiển thị.
> - Tự kiểm: chọn 1 giá trị ở mỗi select → phải thấy request mới; gõ vào từng ô chữ rồi Enter → phải thấy request mới.

Tất cả màn danh sách PHẢI dùng deep watcher trên `filters` để khi chọn bất kỳ filter nào (trừ keyword) thì tự động gọi `loadData()`, không cần nhấn nút tìm kiếm. Tham chiếu: `pages/assign/solutions/components/manager/TasksTab.vue`.

### Pattern bắt buộc:

**data():**
```js
filters: { ...initialStateForm },
ignoredFields: ['keyword'],
oldFilters: {},
```

**created():**
```js
this.oldFilters = JSON.parse(JSON.stringify(this.filters))
```

**watch:**
```js
filters: {
    handler(newVal) {
        // Cascade logic nếu có (reset filter con khi filter cha thay đổi)
        const shouldCallApi = !this.ignoredFields.some((field) => newVal[field] !== this.oldFilters[field])
        if (shouldCallApi) {
            this.pagination.currentPage = 1
            this.loadData()
        }
        this.oldFilters = JSON.parse(JSON.stringify(this.filters))
    },
    deep: true,
},
```

### Lưu ý:
- `handleReset` và `handleSort` chỉ thay đổi `filters`, KHÔNG gọi `loadData()` (deep watcher tự xử lý)
- `handleSearch` vẫn giữ `loadData()` vì `keyword` nằm trong `ignoredFields` (cần nhấn nút search)
- `handlePageChange` và `handlePageSizeChange` vẫn gọi `loadData()` trực tiếp (vì thay đổi `pagination`, không phải `filters`)

## Giữ filter khi navigate sang show/edit rồi quay lại

Tất cả màn danh sách PHẢI dùng `filterStateMixin` để khi người dùng vào xem/sửa một bản ghi rồi bấm quay lại, bộ lọc vẫn được giữ nguyên.

### Cách tích hợp:

**Import và khai báo mixin:**
```js
import filterStateMixin from '@/utils/mixins/filterStateMixin.js'

export default {
    mixins: [PageTitleMixin, filterStateMixin],
    ...
}
```

**Thêm vào data() — 4 field bắt buộc:**
```js
filterFieldName: 'filters',                    // tên field chứa bộ lọc
localStorageKey: 'assign_ten_man_hien_tai',    // key riêng, không trùng màn khác
pathsToKeep: ['/assign/ten-man-hien-tai'],     // prefix path của show/edit
expirationTime: 10 * 60 * 1000,               // 10 phút
```

**Restore trong mounted() — thêm TRƯỚC khi gọi loadData():**
```js
async mounted() {
    // ... các khởi tạo khác ...

    const savedState = this.loadFilterState()
    if (savedState) {
        this.filters = { ...initialStateForm, ...savedState.filter }
        if (savedState.filterCollapsed !== undefined) {
            this.filterCollapsed = savedState.filterCollapsed
        }
    }
    this.oldFilters = JSON.parse(JSON.stringify(this.filters))

    this.loadData()
},
```

### Cơ chế hoạt động:
- Khi rời trang (hook `beforeRouteLeave`): nếu navigate sang path trong `pathsToKeep` (VD: `/assign/ten-man/123/show`, `/assign/ten-man/123/edit`) → lưu filter vào localStorage. Ngược lại → xóa.
- Khi vào lại trang: `mounted()` đọc localStorage và restore filter + trạng thái collapsed của panel.

### Quy tắc đặt localStorageKey:
- Format: `assign_<tên_module_snake_case>` (VD: `assign_meeting`, `assign_request_solution`, `assign_solutions`)
- Phải unique trên toàn project, không được trùng với màn khác

---

# Cột Hành động — chuẩn bắt buộc cho MỌI màn danh sách

**Màn mẫu: `pages/assign/customers/index.vue`.** Màn mới copy theo màn này; màn cũ sửa dần khi có dịp đụng vào.

## 1. Vị trí và số lượng nút

### ⚠️ Thanh công cụ: "Tuỳ chỉnh cột" và "Xuất Excel" là BẮT BUỘC (chốt 2026-09-19)

**MỌI màn danh sách phải có đủ 2 nút này**, kể cả danh mục nhỏ nhất (quốc gia, phường/xã, cấp dịch
vụ, nguồn vốn…). Không có = thiếu chức năng, không phải "màn đơn giản nên bỏ bớt".

| Nút | Khai báo | Kéo theo |
| --- | --- | --- |
| **Tuỳ chỉnh cột** | `V2BaseButton secondary size="sm" title="Cấu hình cột hiển thị"` chỉ có icon `ri-layout-column-line`, đặt CUỐI nhóm nút | mixin `columnCustomizationMixin` + `ColumnCustomizationModal` + computed `allColumns` (xem mục 5) |
| **Xuất Excel** | `V2BaseButton secondary status="success" size="sm"` + icon `ri-file-excel-2-line` | mixin `exportFieldsMixin` + `ExportFieldsModal` + khai cột ở `ExportColumnRegistry` BE (xem mục 14b) |

- Vì sao bắt buộc: bảng mặc định chỉ hiện 7 cột (mục 6) — **không có "Tuỳ chỉnh cột" thì user không
  có cách nào xem các cột còn lại**. Và mọi màn danh sách đều có nhu cầu mang dữ liệu ra ngoài để
  đối chiếu; thiếu nút Xuất là user phải copy tay từng dòng.
- Thứ tự nhóm nút: **Tạo mới → In → Xuất Excel → Import Excel → Tuỳ chỉnh cột** — theo màn
  Danh mục quốc gia đã được khách nghiệm thu (user chốt 2026-10-28, `pages/human/nations/index.vue`).
  Nút **In danh sách** (nếu màn có) đứng NGAY SAU Tạo mới, TRƯỚC Xuất Excel; màn không có Tạo mới
  thì In đứng đầu. Màu theo `button-convention` mục 2b: Tạo mới `primary`, Xuất xanh lá, Import cam.
- **Màn CHỨNG TỪ (phiếu thu/chi, đề nghị, UNC, báo có…) cũng BẮT BUỘC có Xuất Excel CẢ DANH SÁCH**
  (user chốt 2026-10-28). Các comment/spec cũ kiểu "không xuất cả danh sách" (vd "spec §11.1",
  "RULING U-UNC-5") đã HẾT HIỆU LỰC. Mục ⋮ "Xuất Excel" từng phiếu (nếu có) giữ nguyên, nhưng
  không thay được nút xuất danh sách.
- Nút **Tạo mới / Import** gate theo quyền quản lý; **Xuất Excel và Tuỳ chỉnh cột KHÔNG gate** —
  ai vào được màn thì dùng được (giống mục ⋮ "Lịch sử").
#### Thêm nút Xuất Excel cho màn đang thiếu — 4 mắt xích, thiếu 1 là file ra SAI

| Lớp | Phải làm gì | Bẫy đã trả giá |
| --- | --- | --- |
| **FE — logic** | Khai **`runExport(type, fields)`** trong màn | ⚠️ `exportFieldsMixin` **đã có sẵn** `handleExportFields(fields)`; nó đóng popup rồi gọi `this.runExport(...)`. Khai đè `handleExportFields` ở màn là **cắt mất mắt xích**, và tham số nó truyền là **MẢNG key** — destructure `{ fields }` sẽ ra `undefined`, query thiếu `fields` nên BE xuất sai cột |
| **FE — URL** | Gọi `downloadExcel(this.$axios, 'human/<màn>/export' + buildQueryString(params), '<tên file>.xlsx')` | Quên `/export` là axios gọi trúng endpoint **danh sách**; file `.xlsx` tải về thật ra là **JSON** — mở bằng Excel báo hỏng, `openpyxl` báo "not a zip file" |
| **BE — route** | `Route::get('/export', [XController::class, 'export']);` khai **TRƯỚC** `Route::get('/{id}')` | Khai sau thì `/export` bị `/{id}` nuốt, controller chạy `show('export')` |
| **BE — cột + dữ liệu** | Khai `ExportColumnRegistry::COLUMNS['<bảng>']`, controller dùng `DynamicExport` + `ExportColumnRegistry::resolve()`, service thêm `exportRows($request)` **dùng lại đúng query của màn danh sách** | `id` trong `exportFields` của FE phải khớp **key** ở registry, lệch là cột ra rỗng. Resource phải trả `status_text` (chữ trạng thái), không đẩy số ra file |

Kiểm sau khi làm: mở file tải về bằng Excel, **dòng 1 phải là tiêu đề cột tiếng Việt** — thấy `{"data":[…` là gọi nhầm endpoint danh sách.

- Tự kiểm (chạy ở thư mục client), cả 2 lệnh phải RỖNG:

```bash
# màn danh sách nào thiếu popup cấu hình cột
grep -rLn "ColumnCustomizationModal" --include=index.vue pages/<phân hệ> | xargs grep -l "V2BaseDataTable"
# màn danh sách nào thiếu nút Xuất Excel
grep -rLn "Xuất Excel" --include=index.vue pages/<phân hệ> | xargs grep -l "V2BaseDataTable"
```

- Cột **"Hành động" luôn nằm CUỐI bảng**. KHÔNG nhét nút thao tác vào ô đầu (dưới tên bản ghi) như kiểu cũ.
- **Tối đa 3 nút / dòng.** Nhiều hơn 3 → giữ **2 hành động chính** + **1 nút `⋮`** mở menu dọc chứa phần còn lại.
  - 2 hành động chính mặc định là **Sửa** và **Xóa**.
  - Màn không có Xóa (chỉ khóa/ngừng hoạt động) → slot thứ 2 dành cho **Khóa / Mở khóa**.
- **BỎ hẳn hành động "Xem".** Tên (hoặc mã - tên) bản ghi ở cột đầu là **link vào màn chi tiết**.
- **BỎ hẳn "Hủy phiếu" và "Không duyệt" khỏi danh sách** (chốt 2026-08-24) — 2 hành động phủ quyết
  này **chỉ đặt ở màn CHI TIẾT**. Lý do: chúng luôn cần modal nhập lý do + người duyệt phải đọc nội
  dung chứng từ trước khi từ chối, nên ở danh sách chúng chỉ là `nuxt-link` điều hướng sang chi tiết
  — thêm 1 dòng menu mà không làm được gì tại chỗ.
  - Vẫn **giữ "Duyệt"** ở danh sách (dạng điều hướng `to` sang chi tiết) — đây là lối tắt cho việc
    duyệt hàng loạt, người duyệt vào chi tiết là thấy đủ cả Duyệt lẫn Hủy/Không duyệt.
  - Áp cho mọi màn chứng từ có vòng đời duyệt (phiếu thu/chi, đề nghị, ủy nhiệm chi, yêu cầu…).
  - "Từ chối" cũng là "Không duyệt" — cùng luật. Rà 28/10/2026 còn sót: `finance/prepick-extend-requests`,
    `finance/borrow-extend-requests` ("Từ chối"), `customer-care/warranty-repair-requests` ("Từ chối"),
    `customer-care/warranty-repair-handle-requests` ("Không duyệt"). (bill-payments, bill-payment-requests,
    prepick-cancel-requests đã gỡ.)
- Nút **Khóa / Mở khóa KHÔNG để trong ô Trạng thái** — đưa về cột Hành động.
- Cột Hành động: **mặc định đứng cuối**, khai trong `allColumns` với `locked: true`. Trong popup "Cấu hình cột hiển thị" user **KÉO ĐỔI VỊ TRÍ được nhưng KHÔNG ẨN được** (chốt 2026-10-02) — `columnCustomizationMixin` tự đổi `locked` của cột `actions` thành `required`, màn không phải khai gì thêm.
- **MỌI màn danh sách BẮT BUỘC có hành động "Lịch sử"** (chốt 2026-08-15) — `{ key: 'history',
  title: 'Lịch sử', icon: 'ri-history-line' }`, nằm trong menu `⋮`, **KHÔNG gắn permission riêng**
  (ai vào được màn thì xem được). Áp cho cả màn danh mục nhỏ nhất (tiền tệ, quốc gia, phường/xã…).
  - Chưa có audit log cho entity đó → phải làm log trước (skill `entity-history`), không được bỏ nút.
  - **Màn danh mục dùng bộ DÙNG CHUNG**: popup `components/modal/CatalogHistoryModal.vue` +
    trait BE `LogsCatalogHistory` + bảng chung `catalog_histories`. Không viết popup / bảng log
    riêng cho từng danh mục — xem `entity-history` §5.1.
  - Đi kèm ở màn chi tiết / popup Xem là **khối "Lịch sử"** trong thân trang, KHÔNG phải nút ở
    `V2Footer` — xem `entity-history` §5.1.

## 2. Component dùng chung

`components/V2BaseRowActions.vue` — tự cắt 2 nút chính + menu `⋮`, không màn nào tự dựng lại.

```vue
<template #cell-actions="{ item }">
    <V2BaseRowActions :actions="getRowActions(item)" @action="handleRowAction({ action: $event, item })" />
</template>
```

```js
getRowActions(item) {
    const isActive = Number(item.status) === 1
    // THỨ TỰ QUAN TRỌNG: 2 phần tử đầu là hành động chính, phần còn lại vào menu ⋮
    return [
        { key: 'edit', title: 'Sửa', icon: 'ri-edit-line', to: `/.../${item.id}/edit`, visible: this.canEdit },
        // Không xóa được -> ẨN (đưa điều kiện vào `visible`), KHÔNG hiện rồi disable
        { key: 'delete', title: 'Xóa', icon: 'ri-delete-bin-line', danger: true,
          visible: this.canDelete && !!item.is_can_delete },
        { key: isActive ? 'lock' : 'unlock', title: isActive ? 'Khóa' : 'Mở khóa',
          icon: isActive ? 'ri-lock-line' : 'ri-lock-unlock-line', visible: this.canLock },
        { key: 'history', title: 'Lịch sử', icon: 'ri-history-line' },
    ]
}
```

Thuộc tính mỗi action: `key`, `title`, `icon`, `to?`, `danger?`, `interactable?`, `disabledTitle?`, `visible?`.

**Bắt buộc:** hành động **chuyển trang phải khai `to`** → component render `<nuxt-link>` để chuột phải mở tab mới được (áp dụng cả item trong menu `⋮`). Hành động mở modal / gọi API thì KHÔNG khai `to`, nghe qua sự kiện `@action`.

**Cờ quyền** đi qua `visible` và phải fail-closed (mặc định `false`, xem CLAUDE.md) — không hard-code `true`.

**Gotcha đã xử lý sẵn trong component:** bảng có `overflow` nên menu để trong ô sẽ bị cắt → component tự `appendChild` menu ra `document.body` và định vị `position: fixed` theo toạ độ nút `⋮`. Đừng bọc menu vào thẻ có `transform`.

## 2b. Màn danh sách V2 trong layout MENU NGANG — xử lý RIÊNG, không sửa base (chốt 2026-09-26)

hrm-client có **2 kiểu khung** màn, cách lo khoảng cách đầu trang khác nhau:

| Khung | Nhận biết | Tiêu đề trang do ai vẽ |
|---|---|---|
| **Sidebar** (phân hệ mới: assign, finance, customer-care…) | `layout: 'assign'`/`'subsystem'`… — menu dọc bên trái | Layout tự vẽ từ `PageTitleMixin` (`pageTitle` trong store) |
| **Menu ngang** (chấm công, ca làm việc, quản lý đơn… — `layouts/default.vue`, `Topbar` phía trên) | Không khai `layout`, route `/timesheet/...` | **Màn tự vẽ** bằng `<PageHeader :title>` (`components/Page-header.vue`) — layout KHÔNG vẽ, `PageTitleMixin` ở layout này không hiện gì |

Màn V2 (`V2BaseSmartFilterPanel` / `V2BaseFilterPanel` + `V2BaseDataTable`) viết theo khuôn sidebar mà đặt vào layout menu ngang thì **thiếu dòng tiêu đề → khối "Bộ lọc danh sách" dính sát thanh menu**, lệch hẳn các màn chấm công bên cạnh (vd `/timesheet/attendance`, `/timesheet/timeworking/working-shift`).

**Cách làm (chỉ trong màn đó):**
```vue
<template>
    <div class="topmenu-v2-list">
        <PageHeader title="Lịch sử phân ca" />   <!-- tiêu đề + khoảng cách đầu trang y như màn menu ngang khác -->
        <div class="v2-styles">
            <V2BaseSmartFilterPanel ... />
            <V2BaseDataTable ... />
        </div>
    </div>
</template>
```
- KHÔNG bọc thêm `container-fluid` (layout đã có) và bỏ `min-vh-100 d-flex justify-content-center pt-2` của khuôn sidebar — thừa padding làm lệch mép trái so với tiêu đề.
- **CẤM sửa `V2BaseFilterPanel` / `V2BaseSmartFilterPanel` / `v2-styles.scss` để thêm margin-top** — base đang dùng cho ~70 màn sidebar, thêm khoảng ở base là đẩy lệch toàn bộ màn sidebar. Khoảng cách của layout menu ngang do `PageHeader` lo.
- Vẫn giữ `PageTitleMixin` nếu màn còn được mở ở layout sidebar (không hại gì); tiêu đề `head()` giữ nguyên.
- Tự kiểm: chụp màn mới cạnh 1 màn chấm công cùng menu — tiêu đề cùng toạ độ, mép trái card thẳng mép trái tiêu đề.
- Màn mẫu: `pages/timesheet/timeworking/shift-history/index.vue`.

## 3. Cột Mã + Tên: tách 2 cột, MÃ là link

**Mã và Tên là 2 cột riêng**, KHÔNG gộp thành 1 cột "Mã - Tên".

| Cột | Nội dung |
| --- | --- |
| `<đt>Code` — "Mã KH" / "Mã phiếu"… | **Link** vào màn chi tiết, `width` cố định (~150px) |
| `<đt>Name` — "Tên khách hàng"… | **Chữ thường** (`font-weight-normal`), không phải link, `cellClass: 'text-wrap'` + `minWidth` |

**Chỉ cột Mã khoá** (`locked: true` + `sticky: true`) — đây là cột định danh, chứa link vào chi tiết.
Cột **Tên KHÔNG khoá**: user được ẩn / đổi vị trí tuỳ ý, nên cũng **không** khai `sticky` (cột ghim trái bắt buộc nằm liền nhau ở đầu bảng; cột kéo đi đâu cũng được mà ghim thì offset `left` tính sai).

```vue
<!-- Mã: link vào chi tiết — nuxt-link để chuột phải mở tab mới được -->
<template #cell-customerCode="{ item }">
    <nuxt-link :to="`/assign/customers/${item.id}`" class="v2-cell-link field-line">
        {{ item.code || '' }}
    </nuxt-link>
</template>

<!-- Tên: chữ thường, không link -->
<template #cell-customerName="{ item }">
    <div class="field-line text-dark font-weight-normal">{{ item.fullname || '' }}</div>
</template>
```

**Chữ trong ô bảng để THƯỜNG — KHÔNG in đậm, kể cả cột Mã** (user chốt 2026-08-15). Bỏ hết
`font-weight-bold` / `font-weight: 600` / `titleBold` trong `#cell-*`: bảng mà ô nào cũng đậm thì
không còn ô nào nổi bật, mắt không biết bám vào đâu. Cột định danh vẫn nhận ra được nhờ **màu navy
+ gạch chân đứt** của `.v2-cell-link` (class này đã để `font-weight: 400`). Muốn nhấn mạnh một giá
trị thì dùng badge / màu, không dùng chữ đậm.

**Kiểu link** — dùng class chung `.v2-cell-link` (đã khai trong `assets/scss/v2-styles.scss`), khuôn "mã phiếu":

| Thuộc tính | Giá trị |
| --- | --- |
| Màu chữ | navy `#28539d`, `font-weight: 400` (KHÔNG đậm — đo thật màn TKT 04/12/2026) |
| Gạch chân | `1px dashed #b7c4cf` |
| Hover | chữ `#088f84`, viền `#0aa699` |
| Hậu tố | **KHÔNG** gắn mũi tên `↗` hay icon nào khác |

TUYỆT ĐỐI không dùng `<a href="javascript:void(0)" @click="$router.push(...)">` — chuột phải không mở tab mới được.

⚠️ Class khai bằng selector `a.v2-cell-link` (element + class) là CÓ CHỦ Ý: ô bảng thường mang kèm `.field-line`, mà class đó khai `color: #475569` nằm sau trong `v2-styles.scss` — để `.v2-cell-link` trần thì mã bản ghi ra **xám** thay vì navy.

Nhớ khai map sắp xếp ở BE cho cả 2 khoá mới (`SORTABLE_COLUMNS`: `customerCode => code`, `customerName => fullname`).

## 3a. Màn DANH MỤC dùng modal (không có màn chi tiết)

Phần lớn danh mục (cấp dịch vụ, quốc gia, tỉnh/huyện/xã, loại tài khoản, tiền tệ, ngân hàng…)
Thêm/Sửa/Xem đều nằm trong **modal**, không có route `/{id}`. Quy tắc cột định danh vẫn giữ nguyên
tinh thần "bỏ hành động Xem", chỉ đổi cách mở (user chốt 2026-08-15):

- Cột định danh (Mã, hoặc Tên nếu bảng không có mã) là **`<button class="v2-cell-link field-line">`**
  → bấm vào **mở modal Xem**. `button.v2-cell-link` đã khai sẵn trong `assets/scss/v2-styles.scss`
  (reset nền/viền/padding rồi dùng chung đúng kiểu link của màn lớn).
- **BỎ nút "Xem"** khỏi cột Hành động — y như màn có route chi tiết.
- Dùng `<button>`, KHÔNG dùng `<a href="javascript:void(0)">`: mở modal không phải điều hướng nên
  không có gì để mở tab mới; `<a>` không href còn mất luôn khả năng bấm bằng bàn phím.
- Có route chi tiết thật thì vẫn phải là `nuxt-link` như mục 3 — đừng đổi màn lớn sang kiểu này.

**Chọn cột định danh (user chốt 2026-08-15)** — mặc định là **Mã**, đứng ngay sau STT (TRƯỚC cột
Tên), `sticky` + `locked`, là link. Chỉ đổi sang Tên trong 2 trường hợp:

- Bảng **KHÔNG có cột mã** (levels, note_maintenances, device_errors, areas, wards, hamlets…).
- Bảng có cột mã nhưng **có bản ghi bỏ trống mã** (nations 5/33, provinces 11/45…) → cột định danh là
  **TÊN**; Mã vẫn giữ nhưng lùi xuống sau Tên, dạng text thường. Lý do: link nằm ở ô `—` thì user
  không bấm được gì.

Kiểm bằng dữ liệu thật trước khi quyết, đừng đoán theo schema:

```sql
SELECT COUNT(*) tong, SUM(code IS NULL OR code = '') thieu FROM <bang>;
```

Cột Mã trắng trơn trên UI → **kiểm BE trước khi kết luận**: có thể BE quên select hoặc quên alias
(vd `nations.country_code` phải alias thành `code`). Thiếu ở BE thì lấy cho đủ; chỉ khi bảng thực sự
không có mã mới bỏ cột đi — đừng để 1 cột chỉ toàn `—`.

Kiểm nhanh mức độ trống trước khi bàn giao:

```sql
SELECT COUNT(*) tong, SUM(code IS NULL OR code = '') thieu FROM <bang>;
```

**Cột Người tạo / Ngày tạo ở nhóm danh mục — LUÔN PHẢI CÓ** (user chốt 2026-08-15). Bảng thiếu
`created_by` / `created_at` thì **thêm cột bằng migration**:

- Cột `unsignedBigInteger nullable` (`created_by`, `updated_by`) + `timestamp nullable`
  (`created_at`, `updated_at`) — đúng convention DB ở CLAUDE.md.
- **Backfill dữ liệu cũ**: `created_by` = nhân viên của `namdangit@gmail.com`, `created_at` = thời
  điểm chạy migration. Tra id theo email trong migration, KHÔNG viết cứng số.
- ⚠️ Bảng ERP đang chạy song song 2 cổng: chỉ THÊM cột nullable, không đổi/xoá cột sẵn có.
- ⚠️ KHÔNG bọc `addColumn` trong `DB::transaction` (MySQL implicit-commit → lỗi "no active transaction").

---

## 3b. Sắp xếp theo ĐỘ KHỚP khi tìm bằng ô text

Ô tìm kiếm dùng `LIKE '%kw%'` nên bản ghi khớp khít và bản ghi chỉ chứa chuỗi ở giữa đứng lẫn lộn. Màn danh sách phải xếp **gần đúng nhất lên trước**. Khuôn: `CustomerService::applyRelevanceOrder()`.

### Công thức điểm (càng NHỎ càng lên trên)

```
điểm = chất_lượng * 10 + thứ_tự_trường
chất lượng: 0 trùng khít · 1 bắt đầu bằng · 2 khớp đầu từ · 3 chỉ chứa
trường:     0 Mã · 1 Tên · 2 MST/SĐT
```

Dòng khớp nhiều trường lấy điểm TỐT NHẤT (`LEAST(...)`), rồi tie-break theo thứ tự:

1. **Khớp ĐÚNG DẤU** trước khớp bỏ dấu — `LIKE ? COLLATE utf8mb4_0900_as_ci` (as = accent sensitive, ci = vẫn không phân biệt HOA/thường). Cột để collation bỏ dấu nên gõ `HỮU` khớp luôn `HƯU`; tiện khi user gõ thiếu dấu, nhưng bản ghi trùng dấu phải lên trên.
2. **Vị trí khớp** — `IF(LOCATE(kw, tên) = 0, 9999, LOCATE(kw, tên))`.
3. `CHAR_LENGTH(tên)` → 4. **`id DESC`**.

⚠️ **2 bẫy đã trả giá, đừng lặp lại:**

- **`LOCATE` KHÔNG bỏ dấu, khác hẳn `LIKE`.** Dòng khớp được nhờ bỏ dấu sẽ trả `LOCATE = 0`, mà `0 < mọi vị trí thật` → chúng bị đẩy lên **đầu** danh sách. Phải quy `0` về `9999`. (Đã thử ép mọi collation `_ai_ci`/`_520_ci`/`general_ci` và cả `REGEXP_INSTR` — không cái nào định vị được khi khác dấu.)
- **Thiếu bậc "đúng dấu"** thì gõ `HỮU` sẽ thấy `TRẦN XUÂN HƯU` chen lên trên `HỒ HỮU HOÀNG`.

Giới hạn còn lại (chấp nhận được): trong **nhóm khớp khác dấu**, không định vị được nên chỉ xếp theo độ dài tên. Nhóm này vốn là kết quả phụ, đã nằm sau toàn bộ nhóm đúng dấu.

**Chất lượng đứng TRƯỚC trường** là có chủ ý: tên trùng khít phải trên mã chỉ-chứa-ở-giữa. Xếp theo trường trước là sai.

### Tín hiệu theo LOẠI trường

| Loại trường | Dùng | Bỏ — vì sao |
| --- | --- | --- |
| Mã bản ghi | trùng khít → bắt đầu bằng → sau dấu `-` → chứa | Bỏ `CHAR_LENGTH`: mã dài/ngắn không nói lên độ khớp |
| Tên người / tổ chức | đủ 5 tín hiệu, ranh giới từ = dấu cách (`'% kw%'`) | — |
| SĐT / MST / CCCD | chỉ trùng khít + bắt đầu bằng | Bỏ ranh giới từ & vị trí: chuỗi số không có "từ", khớp giữa là nhiễu |
| Trường ở BẢNG KHÁC (người tạo…) | **không chấm điểm** | Phải chạy subquery mỗi dòng. Không cần: `WHERE` đã đảm bảo dòng trả về khớp ít nhất 1 trường, dòng chỉ khớp trường này tự rơi `ELSE 99` xuống cuối |

### 4 chốt bắt buộc

1. **Bỏ qua khi user đã bấm sort cột** (`sort_by` khác rỗng/`id`) — không thì bấm sort mà không thấy đổi.
2. **Chỉ bật khi từ khoá ≥ 2 ký tự** — 1 ký tự thì dòng nào cũng khớp, chấm điểm vô nghĩa mà vẫn tốn filesort trên tập lớn.
3. **Luôn có `id DESC` cuối cùng** — thiếu là MySQL trả thứ tự không xác định giữa các dòng cùng điểm, lật trang sẽ thấy bản ghi lặp/mất.
4. **Từ khoá toàn số ≥ 6 chữ số → đảo ưu tiên**: nhóm SĐT/MST lên trước Mã (user đang tra số điện thoại).

### Ô nào được chấm điểm

Chỉ **ô chữ**, theo thứ tự ưu tiên lấy 1 ô làm từ khoá chấm điểm: `keyword` (tìm nhanh) → Tên → Mã → các ô tên khác. **Ô thuần số** (MST/SĐT, CCCD) không chấm — người ta gõ đủ, chấm chỉ tốn thêm bước sắp xếp.

### Không dùng

- **FULLTEXT (`MATCH…AGAINST`)** — không khớp chuỗi con, mà user hay gõ mảnh giữa mã (`TPHP`).
- **`SOUNDEX`** — thuật toán cho tiếng Anh, tiếng Việt ra rác.
- **Levenshtein** — MySQL không có sẵn (phải cài UDF) và chạy trên từng dòng của bảng chục nghìn dòng.
- **Tự bỏ dấu tiếng Việt** — cột đang `utf8mb4_unicode_ci` nên gõ `hoang` đã khớp `hoàng` sẵn (đã đo: cùng ra 1.571 dòng).

⚠️ Hàm dùng cho popup chọn (select2) thường gọi `index()` rồi `->reorder()` — kiểm tra lại để popup vẫn giữ thứ tự A-Z của nó.

## 3b-1. Bảng tràn ngang phải có thanh cuộn ở CẢ TRÊN VÀ DƯỚI

Bảng rộng hơn khung mà chỉ có thanh cuộn ngang **ở đáy** thì user phải kéo xuống hết bảng (có khi
vài chục dòng) mới với tới thanh cuộn để xem các cột bên phải. Mọi bảng cuộn ngang đều phải có
**thanh cuộn ngang phía trên**, đồng bộ 2 chiều với vùng cuộn thật.

- **Màn danh sách**: `V2BaseDataTable` đã làm sẵn (`enableScrollSync`) — không phải khai gì.
- **Bảng viết tay trong form / modal**: bọc bằng **`components/V2BaseTableScroll.vue`**:

```vue
<V2BaseTableScroll>
    <table class="table table-bordered table-sm mb-0">…</table>
</V2BaseTableScroll>
```

Component tự: đo `table.scrollWidth` → đặt độ rộng thanh trên · đồng bộ `scrollLeft` 2 chiều ·
`ResizeObserver` theo dõi bảng đổi số dòng/độ rộng · **ẩn thanh trên khi bảng không tràn** (không
chiếm chỗ vô ích). Prop `max-height` nếu muốn giới hạn chiều cao vùng cuộn dọc.

TUYỆT ĐỐI không tự chép lại cặp `topScroll` / `tableWrapper` cho từng màn — trước khi tách component
này pattern đã bị copy-paste ở 4 nơi (`V2BaseDataTable`, `ChooseErpCustomerModal`,
`SolutionVersionsTable`, `QuotationProductSearchModal`), mỗi nơi một tên class khác nhau.

⚠️ **Bẫy: bảng GIẬT khi cuộn — KHÔNG đồng bộ 2 chiều bằng cờ `syncing` bật/tắt quanh lệnh gán**
(đã trả giá 2026-09-24 và 2026-10-13: dính ở 11 màn). Đoạn hay bị chép:

```js
onTopScroll() {                       // ❌ SAI — đừng viết kiểu này
    if (this.syncing) return
    this.syncing = true
    body.scrollLeft = top.scrollLeft
    this.syncing = false              // tắt NGAY, trong khi scroll event của `body` tới ở KHUNG HÌNH SAU
}
```

Scroll event của thanh bị gán tới muộn 1 khung hình, lúc cờ đã tắt → nó gán ngược về thanh user
đang cuộn → **huỷ hiệu ứng cuộn mượt** (lăn chuột, phím mũi tên). Đo thật: cuộn mượt 600px thì code
này dừng ở **1–3px**. Cuộn kiểu nhảy từng nấc thì KHÔNG lộ lỗi → test tay dễ tưởng là đúng.

Chỗ nào không bọc được `V2BaseTableScroll` (markup/CSS riêng: cột ghim, `no-print`, layout flex
trong popup — bọc lại thì CSS scoped của màn không ăn vào vùng cuộn bên trong component) thì giữ
markup, chỉ thay phần đồng bộ bằng helper **`utils/scrollSync.js`**:

```js
import { bindScrollSync, createScrollSyncHandlers } from '@/utils/scrollSync'

// a) Phần tử có sẵn lúc mounted (bảng báo cáo) — gắn listener 1 lần
mounted() { this.unbindScrollSync = bindScrollSync(this.$refs.topScroll, this.$refs.body) },
beforeDestroy() { if (this.unbindScrollSync) this.unbindScrollSync() },

// b) Gắn @scroll thẳng trên template / popup dựng lại mỗi lần mở
created() {
    this.scrollSync = createScrollSyncHandlers(() => this.$refs.topScroll, () => this.$refs.body)
},
// <div ref="topScroll" @scroll="scrollSync.onTopScroll"> … <div ref="body" @scroll="scrollSync.onBodyScroll">
```

Đang dùng: 7 bảng `pages/assign/report/*/components/*Table.vue` (kiểu a), `QuotationProductSearchModal`,
`ChooseErpCustomerModal`, `finance/addition-accounting-requests/.../CustomerSearchModal` (kiểu b).
Tự kiểm (hrm-client) — chỉ được ra đúng `components/modals/AddCustomer.vue` (đồng bộ 1 chiều dưới →
trên, không có vòng gán ngược nên không giật):
`grep -rlE 'scrollLeft\s*=' pages components | xargs grep -lE '[Ss]yncing\w*\s*=\s*true'`

⚠️ **Bẫy: thanh cuộn TRÊN bị bóp còn ~3px, rê chuột không trúng** (đã trả giá 2026-08-24). Khối
thanh trên không có nội dung thật (ruột chỉ cao 1px để tạo bề ngang) nên **tự co**; nếu thẻ bọc
lại được dựng thành cột flex (popup cho bảng co theo chiều cao) thì nó **còn bị co thêm** — đo được
2.8px trong khi thanh dưới 6px. Component đã chốt sẵn `height: 8px` + `flex: 0 0 auto`; **đừng gỡ
2 dòng đó**, và khi tự dựng thanh cuộn tương tự ở chỗ khác thì phải khai đủ cả 2.

💡 Bọc `V2BaseTableScroll` cũng **bỏ luôn class `.table-responsive`** → thoát rule global
`.table-responsive { min-height: 50vh }` của `assets/scss/default.scss` vốn kéo bảng vài dòng trong
form lên hơn 400px.

---

## 3b-2. `.text-muted` trong hrm-client là màu ĐỎ — đừng dùng

Bốn file SCSS toàn cục (`custom.scss`, `custom-theme.scss`, `custom-assign.scss`,
`custom-timesheet.scss`) đều khai `.text-muted { color: #dc3545 !important }`. Class "chữ mờ" quen
thuộc của Bootstrap vì thế ra **màu đỏ** trên toàn hệ thống.

Hậu quả hay gặp: dòng *"Không có dữ liệu phù hợp"*, *"Chưa chọn thiết bị nào…"*, ghi chú phụ… đều
đỏ lòm, user tưởng đang có lỗi — trong khi quy tắc là **đỏ CHỈ dành cho lỗi validate** (CLAUDE.md).

Dùng màu xám chuẩn thay vì `.text-muted`:

```scss
.v2-empty-row { color: #6b7280; }   /* nhãn/ghi chú phụ: #6b7280 · giá trị: #374151 */
```

Tự kiểm: `getComputedStyle(el).color` phải KHÁC `rgb(220, 53, 69)`.

---

## 3b-2a. CHUẨN CHỮ TRONG BẢNG — màn mẫu Dự án TKT (Redmine #12459, chốt 2026-12-04)

Màn mẫu: **`/assign/prospective-projects`**. Số dưới đây ĐO THẬT trên dev-hrm (`getComputedStyle`), không chép từ code.
"Mỗi màn 1 màu" trước đây là do từng màn tự chọn class — từ #12459 các giá trị nằm ở GỐC, màn mới chỉ cần
**không tự đè**.

| Thành phần | Màu | Cỡ | Đậm | Ai lo (đừng tự khai lại) |
| --- | --- | --- | --- | --- |
| Placeholder ô tìm nhanh / ô nhập | `#adb5bd` | 12.8px | 400 | Bootstrap + `V2BaseSmartFilterPanel` |
| Chữ tiêu đề bảng (`th`) | `#10141b` | 12px | **700** | `V2BaseDataTable` (`$misa-head-fg`) |
| Chữ nội dung ô | `#323a46` | 12px | 400 | `V2BaseDataTable` td + `.field-line` (`v2-styles.scss`) |
| Link trong ô (mã → chi tiết) | `#28539d` + gạch chân đứt `#b7c4cf` | 12px | 400 | `.v2-cell-link` (`v2-styles.scss`) |
| Chữ phụ trong ô (người liên hệ, đơn vị tiền, ghi chú) | `#6b7280` | 12px | 400 | `.v2-hint` (`default.scss`, toàn cục) |

CẤM trong `#cell-*` / bảng của `V2BaseDataTable`:
- `font-weight-bold`, `<b>`, `<strong>`, `isBold: true`, **`V2BaseTitleSubInfo` để mặc định** (component này mặc định
  `titleBold = true` → tiêu đề đậm 13px): luôn truyền `:titleBold="false"`. Chỉ badge được đậm.
- `text-muted` (ra ĐỎ, mục 3b-2) → dùng `v2-hint`. `text-primary` cho chữ bấm được → dùng `<button class="v2-cell-link">`.
- Style riêng đè `th` / `td` (`color`, `font-size`, `font-weight`) trên bảng `V2BaseDataTable`. Ngoại lệ có chủ ý duy
  nhất: dòng bị khoá trong popup chọn (`pick-row--off`, `tr-chosen`) làm mờ `#9ca3af`.
- Bảng TỰ VIẾT (`<table>` con trong dòng mở rộng, `b-table` trong popup) chưa theo chuẩn này — vùng xám, chưa sửa ở #12459.

Tự kiểm (phải ra 0 dòng, trừ `badge`):
```bash
python .claude/skills/new-screens-sweep/inventory.py --kind list --has "font-weight-bold|<b>|<strong|text-muted|isBold:\s*true" --format paths
# rồi mở từng file xem có nằm trong <template #cell-*> không
```

## 3b-2b. Màu chữ trong ô bảng — 3 mức, khai bằng ĐÚNG bộ class (chốt 2026-09-07)

Ô bảng chỉ có **3 mức chữ**, mỗi mức một bộ class cố định. Màn mẫu: `pages/assign/customers/index.vue`.

| Mức | Class | Màu | Dùng cho |
| --- | --- | --- | --- |
| Cột định danh (link) | `v2-cell-link field-line` | navy `#28539d` + gạch chân đứt | Mã bản ghi — link vào chi tiết |
| **Nội dung chính** | **`field-line text-dark font-weight-normal`** | `#323a46` | MỌI ô dữ liệu còn lại |
| Dòng phụ / ghi chú | `project-sub v2-hint` | `#6b7280` | "Người liên hệ: …", "SĐT: …", ngày phụ trong ô |

```vue
<!-- ĐÚNG -->
<div class="field-line text-dark font-weight-normal" :title="item.name">{{ item.name }}</div>
<div class="project-sub v2-hint">Người liên hệ: {{ item.contact_name }}</div>

<!-- SAI — chữ ra XÁM NHẠT hơn mọi màn khác -->
<div class="field-line">{{ item.name }}</div>
```

✅ Từ #12459 (04/12/2026) `.field-line` trần đã ra **cùng màu** `#323a46` (sửa ở gốc) — đoạn dưới giữ để hiểu lịch sử,
màn mới vẫn viết đủ bộ class cho rõ ý.

⚠️ (Trước #12459) **`.field-line` TRẦN là bẫy**: nó khai sẵn `color: #475569` trong `assets/scss/v2-styles.scss`,
tức là một màu xám nhạt hơn hẳn `text-dark`. Nhìn một mình thì không thấy gì, nhưng đặt cạnh màn
khác (hoặc cạnh cột dùng đúng class trong cùng bảng) là lộ ngay chữ bị "mờ". Đã dính thật ở 2 màn
port đợt 2026-09-07 (`prospective-projects`, `product-project`) — 23 ô.

✅ Từ #12459 `.v2-hint` đã khai TOÀN CỤC ở `assets/scss/default.scss` — màn mới KHÔNG cần chép vào style riêng.
⚠️ Đừng ghép `v2-hint` với `field-line` trên cùng 1 thẻ: `.v2-styles .field-line` nặng ký hơn, chữ ra màu chính chứ
không xám — dùng `project-sub v2-hint`.

(Trước #12459) **`v2-hint` khai trong `<style scoped>` của từng màn** (`.v2-hint { color: #6b7280 }`), chưa nằm
ở file chung. Copy 3 dòng đó sang màn mới, ĐỪNG đè màu thẳng vào `.project-sub`: class đó ở
`v2-styles.scss` chỉ khai cỡ chữ + line-height và còn được dùng cho cả ô nội dung chính ở vài màn cũ,
đè màu là làm nhạt luôn những ô đó.

Nhắc lại 2 luật đi kèm đã có ở trên: **không `font-weight` đậm** trong ô (mục 3) và **không
`.text-muted`** vì class đó ra màu đỏ (mục 3b-2).

**Tự kiểm** — số ô dùng đúng bộ class phải bằng số ô dữ liệu của bảng, và `field-line` trần phải
bằng 0 (trừ trường hợp có chủ ý: cột định danh của user KHÔNG có quyền xem chi tiết thì để chữ
thường thay cho link):

```bash
grep -o 'class="field-line[^"]*"' pages/<màn>/index.vue | sort | uniq -c
```

---

## 3b-3. Ô KHÔNG có dữ liệu thì để TRỐNG — cấm chèn dấu gạch ngang (chốt 2026-08-24)

Ô rỗng để **trống hẳn**. KHÔNG chèn `—`, `-`, `N/A`, `(không có)`… — dấu gạch ngang trông như một
giá trị thật, và mỗi màn chèn một kiểu thì bảng nhìn rất bẩn.

```vue
<!-- SAI -->  <div class="field-line">{{ item.reason || '—' }}</div>
<!-- ĐÚNG --> <div class="field-line">{{ item.reason }}</div>
```

Rà **đủ 5 nơi**, không chỉ màn danh sách — đây là chỗ đã sót 2 lần (Redmine #11171):

1. Màn danh sách
2. **Màn chi tiết / form** (kể cả component dùng chung của màn đó — vd tab Trang thiết bị, tab Tài liệu)
3. **Popup** (chọn hợp đồng, chi tiết dòng, đính kèm…)
4. **Bản in / file xuất**
5. **BE Resource** — có nơi máy chủ trả sẵn `'—'` (`'currency_text' => $item->currency_code ?: '—'`), FE có sạch cũng vô ích

Hàm trả giá trị hiển thị thì trả **chuỗi rỗng**, đừng bỏ luôn toán tử:
`return detail[column.key] || ''` (bỏ hẳn `|| …` có thể in ra `undefined`).

**Tự kiểm** — phải RỖNG:

```bash
grep -rn "'—'\|\"—\"\|>—<" pages/<màn>/ components/<component-của-màn>/
grep -rn "'—'" Modules/<Module>/Transformers/
```

Ngoại lệ đúng nghĩa: chữ **"(trống)"** trong popup Lịch sử thay đổi — ở đó nó mang nghĩa "trường
này trước/sau khi sửa không có giá trị", không phải ô trống của bảng.

---

## 3c. Badge TRẠNG THÁI — dùng `V2BaseBadge`, không tự dựng pill

Ô Trạng thái (và mọi badge phân loại: loại phiếu, mức độ, kết quả duyệt…) render bằng component
chung **`components/V2BaseBadge.vue`**. KHÔNG tự khai `<span class="status-pill tpl-status-*">`
hay class badge riêng của màn — mỗi màn tự dựng thì bo góc / cỡ chữ / màu lệch nhau, sửa 1 chỗ
không lan sang chỗ khác.

```vue
<template #cell-status="{ item }">
    <V2BaseBadge :variant="Number(item.status) === 1 ? 'brand' : 'required'">
        {{ item.status_text }}
    </V2BaseBadge>
</template>
```

`variant` khả dụng: `brand` (xanh lá — đang hoạt động / hợp lệ) · `required` (đỏ — khoá / ngừng /
từ chối) · `muted` (xám — nháp, chưa xác định) · `status-draft` · `status-ok` · `null`.

Khuôn mẫu: `pages/customer-care/device-errors/index.vue`. Cột Trạng thái vẫn khai `align: 'center'`
+ `width: '130px'` (mục 15).

⚠️ Text trạng thái ưu tiên lấy từ **`status_text` BE trả về**, không tự map `1 → 'Hoạt động'` ở FE:
map ở FE thì thêm trạng thái mới phải sửa cả 2 nơi và dễ lệch chữ giữa danh sách / chi tiết / export.

### 3c-1. CHỌN `variant` hay `:color` — hai kiểu, dùng đúng chỗ

| Đối tượng | Cách khai | Vì sao |
|---|---|---|
| **Danh mục dùng chung** (2–3 trạng thái cố định vĩnh viễn: Hoạt động / Khoá / Nháp) | `variant="brand" \| "required" \| "muted"` | Cố định mãi mãi, không đáng phải cấu hình ở BE |
| **Phiếu, dự án, công việc, hợp đồng… — MỌI đối tượng nghiệp vụ nhiều trạng thái** | **`:color="item.status_color"` — mã màu hex do BE trả về** | Thêm/đổi trạng thái chỉ sửa 1 nơi; danh sách, chi tiết, bản in, file xuất luôn giống nhau |

```vue
<!-- Đối tượng nghiệp vụ: BE trả CẢ chữ LẪN màu, FE chỉ hiển thị -->
<template #cell-status="{ item }">
    <V2BaseBadge :color="item.status_color" :title="item.status_text">
        {{ item.status_text }}
    </V2BaseBadge>
</template>
```

Khuôn mẫu: `pages/assign/pricing-requests/index.vue`.

**BE bắt buộc trả `status_color`** (mã hex) cạnh `status_text` trong Resource. Nguồn màu là hằng
`STATUSES` trên Entity, KHÔNG rải mã màu trong controller/resource:

```php
const STATUSES = [
    ['id' => self::STATUS_CREATING, 'name' => 'Đang tạo',  'color' => '#64748B'],
    ['id' => self::STATUS_WAITING,  'name' => 'Chờ xử lý', 'color' => '#D97706'],
];
```

### 3c-2. Bảng 9 MÃ MÀU CHUẨN — chỉ được dùng đúng 9 mã này

Nguồn gốc: `.plans/status-color-convention/huong-dan-mau-trang-thai.xlsx` (bản chốt 15/08/2026).
Cùng ý nghĩa thì **mọi phân hệ phải ra cùng một màu**. Trạng thái mới → gán vào 1 nhóm có sẵn,
**KHÔNG nghĩ ra mã màu mới cho riêng màn của mình**.

| Nhóm | Mã màu | Trạng thái thuộc nhóm |
|---|---|---|
| Hoàn thành – Đã duyệt | `#16A34A` | Hoàn thành, Hoàn tất, Đã duyệt, Đã duyệt giải pháp, Đã xử lý xong, Tiếp nhận, Đã duyệt giá |
| Đang thực hiện | `#2563EB` | Đang thực hiện, Đang triển khai, Đang xử lý, Đã gửi, Đã tiếp nhận |
| Chờ xử lý – Chờ duyệt | `#D97706` | Chờ duyệt, Chờ TP/PM/BGĐ/Leader duyệt, Chờ tiếp nhận, Chờ làm giá |
| Cảnh báo – Sắp đến hạn | `#F59E0B` | Sắp tới hạn, Tạm dừng, Cần bổ sung thông tin |
| Từ chối – Quá hạn – Khoá | `#DC2626` | Từ chối, Không duyệt, Dừng, Quá hạn, Khoá, Ngừng hoạt động |
| Theo dõi – Mới tiếp nhận | `#0EA5E9` | Đã phân công, Chờ phê duyệt triển khai, Đã tạo hợp đồng, Đang khảo sát |
| Chốt – Thương thảo | `#7C3AED` | Đã chốt, Chốt giải pháp, Thương thảo giá, Dự toán, Trúng thầu |
| Nháp – Mới tạo | `#64748B` | Nháp, Đang tạo, Mới ghi nhận, Chờ bắt đầu |
| Đã đóng – Không áp dụng | `#6B7280` | Đóng, Đã đóng, Hết hiệu lực, Đã huỷ, Chưa duyệt, Không áp dụng |

Quy tắc kèm theo:

- **Nền nhạt – chữ đậm**, không nền đậm chữ trắng (nền đậm là ngôn ngữ của NÚT BẤM).
  `V2BaseBadge` tự làm nhạt nền còn 10% và viền 20% từ 1 mã màu — đừng tự tính.
- **Luôn có chữ**, không bao giờ chỉ có chấm màu (người mù màu / in đen trắng vẫn phải đọc được).
- **Đỏ chỉ dành cho trạng thái xấu** (từ chối, dừng, quá hạn, khoá) — không dùng đỏ để trang trí.
- **Badge không bấm được** — đổi trạng thái phải qua nút thao tác có xác nhận (còn ghi lịch sử).
- **Cùng 1 bản ghi phải ra cùng chữ + cùng màu** ở danh sách, chi tiết, bản in và file Excel.
- **Variant đã đúng mã chuẩn (#12480, 05/12/2026)**: `brand`/`status-ok` = #16A34A, `required` = #DC2626,
  `muted`/`status-draft` = #64748B; class `tpl-status-draft/active/lock` cũng vậy. Variant CHỈ cho danh mục 2–3 trạng thái;
  phiếu nhiều trạng thái mà map variant (vd "Chờ duyệt" → status-draft) là SAI — dùng `:color` BE.
- **BE còn trả `status_type` (danger/success…) là di sản** — FE KHÔNG tô màu theo `status_type`, chỉ theo `status_color`.
- **Tự kiểm**: script `be_audit.py` (chạy trong hrm-api: so tên trạng thái với 9 nhóm) + `fe_audit.py` (chạy trong hrm-client:
  màn tự tô màu trạng thái) lưu ở `.plans/gop-db/12480-mau-trang-thai/` (cần `classify.py` cùng thư mục).
- **Mức độ ưu tiên là thang RIÊNG**, không trộn vào 9 nhóm này:
  Thấp `#94A3B8` → Trung bình `#F59E0B` → Cao `#F97316` → Khẩn cấp `#DC2626`.

## 3d. MỘT màn vào được từ NHIỀU LINK — mỗi link một phạm vi dữ liệu (chốt 2026-08-26)

Rất nhiều màn của ERP có **cùng một đường dẫn nhưng nhiều mục menu trỏ vào**, khác nhau ở query
string, và mỗi mục xem một phạm vi dữ liệu khác hẳn:

```
/customer-care/warranty_repair_requests                     -> chỉ phiếu của mình
/customer-care/warranty_repair_requests?type=all            -> gate 3 cấp quyền
/customer-care/warranty_repair_requests?type=waiting_handle -> phiếu chờ CHÍNH PHÒNG mình xử lý
/customer-care/service_quotations?permission=all            -> ⚠️ màn báo giá đặt tên tham số là `permission`
```

Port sang HRM phải giữ nguyên khả năng này, nếu không mọi lối vào đều ra cùng một danh sách và
người dùng mất hẳn màn "việc của tôi".

**Khuôn bắt buộc** (4 màn luồng dịch vụ + màn báo giá đang chạy theo đúng khuôn này):

```js
mounted() {
    const savedState = this.loadFilterState()
    if (savedState) { this.filters = mergeKnownFilters(initialStateForm, savedState.filter) }
    // ⚠️ Áp query SAU khi nạp bộ lọc đã lưu -> đường link THẮNG bộ lọc lần trước
    this.applyQueryType()
    this.oldFilters = JSON.parse(JSON.stringify(this.filters))
    this.loadData()
},
methods: {
    /** Whitelist đúng những giá trị máy chủ hiểu; giá trị lạ thì bỏ qua và giữ mặc định. */
    applyQueryType() {
        const type = this.$route.query.type || this.$route.query.permission
        if (['index', 'all', 'waiting_handle'].includes(type)) this.filters.type = type
    },
},
async handleReset() {
    // "Làm mới" là xoá điều kiện lọc, KHÔNG đổi phạm vi đang xem
    const currentType = this.filters.type
    this.filters = { ...initialStateForm, type: currentType }
    ...
},
```

4 điểm dễ sai:

1. **Thứ tự**: nạp bộ lọc đã lưu TRƯỚC, áp query SAU. Ngược lại thì mở link `?type=all` vẫn ra
   phạm vi của lần trước — lỗi rất khó thấy vì chỉ xảy ra với người đã từng đổi bộ lọc.
2. **Whitelist, không truyền thẳng**: tham số này quyết định phạm vi dữ liệu, đừng đẩy nguyên thứ
   người dùng gõ trên thanh địa chỉ xuống máy chủ. Giá trị lạ → giữ mặc định (đã thử `?type=xoa-het-du-lieu`
   → vẫn gửi `all`).
3. **"Làm mới" giữ phạm vi**: nút đó xoá điều kiện lọc, không phải đưa người dùng về màn khác.
4. **Tên tham số theo ĐÚNG màn ERP tương ứng**: phần lớn màn dùng `type`, riêng màn Báo giá dịch vụ
   dùng `permission`. Nhận cả hai làm bí danh cho người quen copy link ERP cũ.

Máy chủ vẫn phải tự gate quyền theo phạm vi (`applyScope()`); query chỉ là *chọn cách xem*, không
phải *cấp quyền* — người không có quyền xem theo cấp mà mở `?type=all` thì vẫn chỉ thấy phiếu của
chính mình.

### 3d-2. ⚠️ MẶC ĐỊNH khi vào route TRẦN thường là "chỉ bản ghi của mình", không phải "tất cả"

Đây là chỗ dễ port sai nhất của mục 3d, và **sai thì không lộ ra ngay**: hai lối vào vẫn mở đúng
màn, chỉ là cho ra cùng một danh sách trong khi ERP cho hai kết quả khác hẳn.

Controller ERP thường gán mặc định ngay đầu hàm:

```php
$type = $request->type ?? 'index';        // WarrantyRepairRequestsController
$permission = $request->permission ?? 'index';   // WarrantyRepairInformationRequestsController
```

và nhánh `index` trong `searchByFilter()` gần như luôn là `where('created_by', auth()->id())` —
**chỉ bản ghi do chính mình lập**. Nhánh `all` mới là nhánh gate theo 3 cấp quyền.

**Cách tra cho đúng, đừng đoán:**

```bash
# 1. ĐẾM ĐỦ mục menu trỏ vào màn — thường KHÔNG chỉ một
grep -n "route('<tenRoute>.index')" resources/views/layouts/topmenubar.blade.php
# 2. Mục nào có `?type=` / `?permission=`, mục nào vào ROUTE TRẦN
# 3. Đọc mặc định ở controller (`?? 'index'`) và nhánh tương ứng trong searchByFilter()
```

Đã dính thật 2026-08-27: bản port đầu đọc thấy 2 mục có `?type=all` rồi kết luận "menu luôn trỏ
`all`", bỏ sót 2 mục vào route trần ở nhóm menu khác. Hậu quả: cả 4 màn của luồng dịch vụ để mặc
định `all`, vào từ Bán hàng vẫn thấy toàn bộ phiếu của công ty thay vì chỉ phiếu của mình.

**Sửa phải làm ĐỦ BA nơi**, thiếu một là không đổi gì:
1. **Máy chủ**: `$request->get('type', self::SCOPE_MINE)` — mặc định là `index`.
2. **Giao diện — bộ lọc khởi tạo**: `const initialStateForm = { type: 'index', … }`. Để `'all'` ở
   đây thì màn **luôn gửi `type=all`** lên, sửa máy chủ xong vẫn y nguyên.
3. **Menu**: mục nào ERP có tham số thì HRM phải có đúng tham số đó.

**Tên tham số không thống nhất giữa các màn** (`type` ở phiếu yêu cầu / phiếu xử lý / phiếu bảo
hành, `permission` ở phiếu cung cấp thông tin và báo giá) → `applyQueryType()` nhận **cả hai**:

```js
const type = this.$route.query.type || this.$route.query.permission
```

**Tự kiểm bằng SỐ, không nhìn bằng mắt** — hai lối vào phải ra hai con số khác nhau, và số của
nhánh mặc định phải bằng đúng `COUNT(*) WHERE created_by = <mình>`:

```bash
curl -s -H "Authorization: Bearer $TK" "<api>?limit=1"           # -> 6
curl -s -H "Authorization: Bearer $TK" "<api>?limit=1&type=all"  # -> 5.371
```

### 3d-1. Màn nằm ở HAI phân hệ khác nhau — thanh bên phải giữ nguyên nơi người dùng đang đứng

Không chỉ nhiều link, một màn còn có thể nằm trong menu của **hai phân hệ**: "Yêu cầu kiểm tra sửa
chữa - bảo hành" và "Phiếu cung cấp thông tin" vừa thuộc CSKH, vừa thuộc nhóm Bán dịch vụ của Bán
hàng (đúng như ERP).

⚠️ **Bẫy:** `findSubsystemByLink()` chọn phân hệ có link khớp **dài nhất**. Hai phân hệ cùng khai
một link thì độ dài **bằng nhau**, code cũ dùng `length > winnerLength` nên giữ phân hệ **đứng
trước trong mảng `SUBSYSTEMS`** — thứ tự khai báo, hoàn toàn tình cờ. Hậu quả người dùng thấy: đang
ở CSKH, bấm mục trong menu CSKH thì **thanh bên nhảy sang Bán hàng**, mất ngữ cảnh đang làm.

Quy tắc đã chốt (2026-08-26) — **giữ menu người dùng đang dùng**. Khi hoà, ưu tiên theo thứ tự:

1. **phân hệ đang làm việc**, nhớ trong `sessionStorage` (`active_subsystem_key`) — vào từ CSKH thì
   ở lại CSKH, vào từ Bán hàng thì ở lại Bán hàng;
2. **phân hệ có slug khớp đoạn đầu đường dẫn** — mở bằng link dán tay / tab mới thì về đúng nhà;
3. thứ tự khai báo (giữ hành vi cũ).

2 điều kiện bắt buộc của cách nhớ này:

- **Chỉ ghi nhớ khi đường dẫn thuộc DUY NHẤT một phân hệ.** Để màn dùng chung tự ghi nhớ là mở nó
  một lần rồi mọi màn dùng chung sau đó bị kéo theo phân hệ vừa đoán.
- **`sessionStorage` chứ không phải `localStorage`**: nhớ qua F5 nhưng không lây sang tab khác — tab
  mới mở bằng link dán tay phải suy lại từ chính đường dẫn đó.

Thêm mục menu cho một màn đã có ở phân hệ khác thì **kiểm cả hai lối vào** trước khi báo xong:
vào từ phân hệ A → thanh bên phải là A; vào từ B → là B; xoá `sessionStorage` rồi mở thẳng đường
dẫn → về phân hệ theo slug.

## 3f. Ô lọc GOM NHÓM (Công ty – Phòng ban…) — phải khai `inputCount` đúng số ô THẬT

**Triệu chứng:** popup "Cài đặt bộ lọc" có mục *Công ty – Phòng ban*, tick rồi mà ngoài bộ lọc
không thấy đâu; tắt hết trường khác cũng không ra. Nó chỉ hiện khi bấm "Tìm kiếm nâng cao".
Đã lặp ở **cả 5 màn** luồng dịch vụ trước khi phát hiện (Redmine #11270).

**Nguyên nhân:** `V2BaseSmartFilterPanel` chuyển sang bộ lọc gọn (bày hết ra một hàng, bỏ nút
"Tìm kiếm nâng cao") khi **tổng số Ô NHẬP ≤ 3**, đếm bằng:

```js
field.inputCount || (field.resetKeys && field.resetKeys.length) || 1
```

Field `org` khai `resetKeys: ['company_id','department_id','part_id','employee_id']` → **đếm 4**.
Nhưng màn truyền `:disable_part="true" :disable_employee="true"` nên thực tế chỉ render **2 ô**.
Một mình nó đã 4 > 3 ⇒ panel **không bao giờ** vào được chế độ gọn, dù user tắt sạch trường khác.

**Cách đúng — ẩn ô con nào thì khai lại `inputCount`:**

```js
{
    key: 'org',
    label: 'Công ty – Phòng ban',
    resetKeys: ['company_id', 'department_id', 'part_id', 'employee_id'], // GIỮ đủ để reset đúng
    inputCount: 2,   // nhưng chỉ render 2 ô vì disable_part + disable_employee
}
```

`resetKeys` và `inputCount` phục vụ 2 việc khác nhau — đừng gộp:

| | Dùng để | Khai theo |
| --- | --- | --- |
| `resetKeys` | reset các ô con khi đổi công ty/phòng ban | **mọi** khoá mà field đụng tới |
| `inputCount` | đếm ô để quyết định bộ lọc gọn | số ô **thực sự render ra màn** |

**Tự kiểm** (chạy trong console ở màn danh sách):

```js
// panel = component V2BaseSmartFilterPanel
panel.visibleInputCount   // phải bằng số ô ĐANG ĐẾM ĐƯỢC bằng mắt trên màn
panel.isInlineMode        // tắt bớt trường tới khi còn ≤ 3 ô -> phải thành true
```

Hoặc thử tay: mở "Cài đặt bộ lọc", tắt hết trường trừ ô gom nhóm → nó **phải** nhảy ra hàng ngang
và nút "Tìm kiếm nâng cao" biến mất. Không ra là `inputCount` đang sai.

### Ra được rồi thì NHÌN LẠI: các ô con có nằm ngang hàng không?

Sửa xong `inputCount` mà dừng ở đó là dính lỗi thứ hai ngay sau đó: `V2BaseCompanyDepartmentFilter`
dựng các ô con bằng **lưới Bootstrap** (`col-md-3`), vốn để nằm trong `.form-row` của khối "Tìm
kiếm nâng cao". Thả nguyên vào hàng lọc gọn thì mỗi ô con **rơi xuống một dòng**, hàng lọc cao
vống lên trông như vỡ giao diện.

`V2BaseSmartFilterPanel` đã xử lý sẵn (`.inline-field` là flex + gỡ bề rộng lưới của `col-*`), nên
màn không phải khai gì. Nhưng **tự dựng ô lọc gom nhóm mới** thì phải nhớ: component con nằm trong
hàng ngang, đừng dựng bằng `col-md-*` rồi tin là xong.

### Và lỗi thứ ba: ô gom nhóm tự dựng NHÃN, làm cả hàng lệch trục

Ô lọc gom nhóm tự dựng nhãn RIÊNG thành một dòng phía trên ô ("Công ty", "Phòng ban"), nên ở hàng
ngang nó cao hơn các ô bên cạnh đúng một dòng chữ và cả hàng lệch nhau. `V2BaseSmartFilterPanel`
ẩn loại nhãn đó trong `.inline-field` bằng `label:not(.ff__label)` — **chỉ ẩn nhãn tự dựng, KHÔNG
ẩn nhãn floating**: nhãn floating nằm trong ô nên không làm lệch trục, và từ 09/09/2026 bộ lọc gọn
cũng dùng nhãn floating.

⚠️ **Icon ổ khoá của ô Công ty – Phòng ban**: nó đi theo nhãn, nên màn CHƯA bật `floating` mà rơi
vào chế độ gọn thì mất nút đó (nhãn tự dựng bị ẩn) — cần dùng thì bật thêm trường lọc cho panel
quay về "Tìm kiếm nâng cao". Màn đã bật `floating` thì không mất: nút gắn ở slot `label-suffix`
của nhãn floating, có ở cả hai chế độ.

Ở **chế độ nâng cao có `floating`** thì KHÔNG mất: nút ổ khoá gắn vào slot `label-suffix` của
`V2BaseFloatingField` (mục 12). Bản đầu tiên của nhánh floating quên mất phần này nên bật
`floating` là nút biến mất không dấu vết — không có lỗi nào báo ra, chỉ là từ đó không còn cách
nào lọc theo phòng ban đã khoá. Port màn mới nhớ mở bộ lọc kiểm bằng mắt một lần.

**Tự kiểm bằng SỐ, đừng nhìn bằng mắt** — mọi ô trên hàng phải cùng một mốc trên:

```js
[...document.querySelectorAll('.quick-search-row input.form-control, .quick-search-row .select2-selection')]
    .map(e => Math.round(e.getBoundingClientRect().top))
// -> phải ra cùng MỘT con số, vd [139, 139, 139]
```

**Bẫy khi sửa**: `V2BaseSmartFilterPanel.vue` là file **CRLF**. Sửa bằng script Python phải mở
`newline=''` cho cả đọc lẫn ghi, xong chạy `git diff --stat` — thấy vài trăm dòng đổi là đã phá
line ending, trả lại ngay (CLAUDE.md).

---

## 3e. Màn danh sách chậm — đo trước, và ngó INDEX trước tiên (chốt 2026-08-26)

Màn danh sách treo 10-15 giây gần như luôn là **thiếu index**, không phải "dữ liệu nhiều".

**Cách truy nguyên (đừng đoán):**

```bash
# 1. Đo API, so các lối vào với nhau — lệch nhau chục lần là biết ngay chỗ hỏng
curl -s -o /dev/null -w "%{time_total}s\n" -H "Authorization: Bearer $TK" "<api>?type=all"
curl -s -o /dev/null -w "%{time_total}s\n" -H "Authorization: Bearer $TK" "<api>?type=waiting_xxx"
```

```php
// 2. Tách tầng: chậm ở truy vấn hay ở Resource?
$t = microtime(true); $p = $svc->list($req);            printf("list  %.2fs\n", microtime(true)-$t);
$t = microtime(true); XxxResource::collection($p)->response(); printf("res   %.2fs\n", microtime(true)-$t);

// 3. Chậm ở truy vấn -> soi index của MỌI cột dùng trong where / whereColumn
DB::select("SHOW INDEX FROM `$bang` WHERE Column_name = ? AND Seq_in_index = 1", [$cot]);
```

Đã bắt được theo đúng cách này: màn Phiếu cung cấp thông tin, lối vào "chờ làm báo giá" **14,7s →
0,24s** sau khi thêm index cho cột nối của 2 bảng con dùng trong `EXISTS`.

**Ba điều cần nhớ khi thêm index:**

- Cột nối của **mọi bảng con** dùng trong `whereExists` / `whereHas` phải có index. Thiếu là mỗi
  dòng cha quét trọn bảng con — càng nhiều dòng cha càng chậm theo cấp số nhân.
- Cột lọc chỉ có vài giá trị (`type`, `status`) đánh index đơn gần như vô dụng → đánh **index ghép**
  theo đúng thứ tự truy vấn lọc (`(type, status)`).
- **Tên index phải tự đặt, rút gọn.** Tên mặc định `<bảng>_<cột>_index` vượt trần 64 ký tự của MySQL
  với bảng tên dài (`wr_service_quotation_extend_products_wr_service_quotation_id_index` = 66 ký
  tự) → "Identifier name is too long". Và migration DDL **không bọc `DB::transaction`**.

## 3g. Ô GỘP nhiều giá trị — tiêu đề phải nói đủ, và SORT phải theo đúng cái nhìn thấy

Hai lỗi anh em, cùng một gốc: **ô hiển thị một đằng, hệ thống hiểu một nẻo** (Redmine #11270).

### Tiêu đề cột phải mô tả ĐỦ nội dung ô

Ô gộp `tên - số điện thoại` mà tiêu đề chỉ ghi "Người liên hệ" thì người đọc tưởng cột chỉ có tên.
Gộp gì thì ghi nấy: **"Người liên hệ - SĐT"**. Tương tự: `mã - tên` → tiêu đề nêu cả hai, hoặc
tách hẳn 2 cột (mục 3).

### Sort phải chạy theo chuỗi ĐANG HIỂN THỊ

Cột "Khách hàng" hiện `<mã> - <tên>` nhưng máy chủ sắp theo mỗi `customer_name` → nhìn vào bảng
thấy thứ tự lộn xộn, người dùng báo *"sort sai"* mà code thì "vẫn chạy đúng như khai".

Hai lối ra, chọn một:

| Cách | Khi nào | Làm gì |
| --- | --- | --- |
| Sắp theo đúng thứ hiển thị | Cột người dùng hay tra cứu | Nối bảng lấy khoá hiển thị rồi `orderBy` theo đúng thứ tự ghép: mã trước, tên sau |
| Bỏ `sortable` | Ô ghép phức tạp, không sắp cho khớp được | Đừng bày mũi tên sắp xếp ra rồi cho kết quả khó hiểu |

⚠️ **Nối bảng để sắp xếp thì PHẢI chốt cột lấy về ngay tại đó:**

```php
$query->leftJoin('customers', 'customers.id', '=', 'wr_service_contracts.customer_id')
    ->select('wr_service_contracts.*')   // BẮT BUỘC
    ->orderBy('customers.code', $direction)
    ->orderBy('wr_service_contracts.customer_name', $direction);
```

Màn danh sách thường tự giới hạn cột lúc phân trang nên nhìn vẫn đúng, **nhưng luồng XUẤT FILE và
IN DANH SÁCH dùng chung câu truy vấn đó mà không giới hạn** — thiếu `select()` là bảng vừa nối đè
cột trùng tên (`id`, `code`) của bảng chính, file xuất ra sai mà **không có lỗi nào báo**. Dùng
`leftJoin` (không phải `join`) để bản ghi có khoá ngoại rỗng/đã xoá không biến mất khỏi danh sách.

**Tự kiểm**: sắp theo cột đó rồi gọi luôn `…/export-rows?sort_field=<cột>` — số phiếu và tổng số
dòng phải y như khi không sắp.

---

## 4. Thứ tự cột + cột ghim trái

`[cột khoá: STT → Mã] → [Trạng thái] → [Tên] → [các cột dữ liệu theo cấu hình user] → [Người tạo] → [Ngày tạo] → [Hành động]`

- **Cột Mã và cột Tên tách riêng** (xem mục 3), cả 2 đều `sortable: true`.
- **2 cột đầu (STT + Mã) khai `sticky: true`** để ghim trái khi cuộn ngang — khuôn `pages/assign/prospective-projects/index.vue`. Cột STT phải có `width` + `minWidth` (`60px`) vì `getStickyColumnStyle` cộng dồn `width`/`minWidth` của các cột sticky đứng trước để tính `left`; thiếu thì cột thứ 2 đè lên cột thứ nhất.
- Cột đứng NGAY SAU nhóm sticky thì **không** được khai `sticky` (phá offset `left` của nhóm).

Cột **Trạng thái mặc định đứng NGAY SAU cột Mã** (màn không có cột Mã → ngay sau cột Tên) — chốt 10/12/2026 theo Redmine #12564, áp cho MỌI màn danh sách mọi phân hệ; **thay cho** quy ước cũ "Trạng thái đứng ngay trước Hành động". Khai cột `status` liền sau cột `code` trong `allColumns`, **KHÔNG đổi `key`**: user nào đã lưu cấu hình cột thì giữ thứ tự họ đã lưu (user tự kéo lại nếu muốn), chỉ user chưa lưu mới thấy thứ tự mới.

## 5. Popup "Cấu hình cột hiển thị"

**BẮT BUỘC có ở mọi màn danh sách** (mục 1) — bảng mặc định chỉ hiện 7 cột, thiếu popup này là user
không mở được các cột còn lại.

Dùng mixin chung `utils/mixins/columnCustomizationMixin.js` (khai `columnScreenKey` + đổi computed cột của màn thành `allColumns`), KHÔNG tự viết lại logic merge/lưu.

- **Cột bắt buộc khai `locked: true`** — chỉ STT, cột Mã (định danh) và Hành động. Riêng Hành động được mixin hạ thành `required`: tick sẵn, không bỏ tích, nhưng **kéo đổi vị trí được** (chốt 2026-10-02). Cột Tên và mọi cột nghiệp vụ khác để user tự ẩn/hiện + kéo thả. Cột `locked` **vẫn liệt kê trong popup** để user thấy đủ bộ cột của bảng, nhưng bị **xám + tick sẵn**, không bỏ tích và không kéo thả được (modal tự xử lý qua `column-row--locked` + `draggable=".column-row--free"`).
- **Thứ tự trong popup phải khớp thứ tự trên bảng**: STT / Mã ở đầu, **Hành động mặc định ở CUỐI** (user kéo đi đâu thì bảng theo đó; cấu hình cũ chưa có cột này thì mixin đặt nó ở cuối). Mixin lo việc này bằng computed `pinnedColumns` — ghim cột `locked` về đúng vị trí gốc trong `allColumns` rồi mới đổ ra cả popup lẫn bảng.
  ⚠️ Không đổ thẳng `mergedColumns` ra popup: nó giữ **thứ tự đã lưu của user**, nên cột mới thêm (vd `actions` lần đầu vào popup) bị chèn cạnh hàng xóm gần nhất và hiện ở **giữa** danh sách.

## 6. Bộ cột hiện MẶC ĐỊNH

Màn danh sách mặc định **chỉ hiện 7 cột**:

`STT` → `Mã` → `Trạng thái` → `Tên` → `Người tạo` → `Ngày tạo` → `Hành động`

- Mọi cột nghiệp vụ khác (MST, SĐT, Email, Địa chỉ, Nhóm, Tỉnh/TP…) **vẫn khai đủ** trong `allColumns` để user bật ở modal "Cấu hình cột hiển thị", nhưng để `isVisible: false`.
- **Ngoại lệ**: màn nào có trường **Khách hàng** hoặc **Loại phiếu** thì 2 cột đó cũng hiện mặc định (9 cột) — vì thiếu chúng thì dòng dữ liệu không đọc được là phiếu gì / của ai.
- Bảng mặc định gọn giúp màn không phải cuộn ngang; ai cần thêm thì tự bật, cấu hình lưu theo user ở bảng key-value `user_column_settings` (theo `columnScreenKey` — màn mới không cần migration).
- ⚠️ **Task ghi "bổ sung / hiển thị thêm trường X ở màn danh sách" = thêm cột vào popup Tuỳ chỉnh cột, KHÔNG phải bật hiện mặc định** (chốt 2026-10-05, Redmine #11573). Cách làm: khai cột mới trong `allColumns` với `isVisible: false`; cột đã có sẵn đang `isVisible: false` thì **giữ nguyên**, đừng gỡ cờ. Bộ lọc vẫn thêm ô lọc như thường, file xuất Excel thêm cột vào `exportFields` + `ExportColumnRegistry`. Chỉ bật hiện mặc định khi spec/user nói rõ "hiện mặc định". Sai đã gặp: #11573 bật luôn cột Khu vực/Quốc gia ra bảng của 3 màn địa lý → user bắt sửa lại.

Cột `Người tạo` + `Ngày tạo` là **bắt buộc** ở mọi màn, đứng cuối nhóm cột dữ liệu (ngay trước Hành động).

### ⚠️ CHỮ trên nhãn: luôn là "Người tạo" / "Ngày tạo" — CẤM "Người lập" / "Ngày lập"

Đây là lỗi **lặp đi lặp lại** khi port màn từ ERP: ERP ghi *"Người lập"*, *"Ngày lập"*, *"Người lập
phiếu"*, *"Ngày lập phiếu"* nên chép sang HRM là dính. HRM dùng **một** cặp chữ cho toàn hệ thống,
bất kể chứng từ hay danh mục — người dùng đi qua nhiều màn phải thấy cùng một chữ.

| ERP viết | HRM phải viết |
| --- | --- |
| Người lập · Người lập phiếu · Người tạo phiếu | **Người tạo** |
| Ngày lập · Ngày lập phiếu · Ngày tạo phiếu | **Ngày tạo** |
| Ngày lập từ / đến (bộ lọc) | **Ngày tạo từ / đến** |

Áp cho **mọi nơi người dùng nhìn thấy**, không riêng cột bảng — sửa một chỗ rồi bỏ sót chỗ khác là
chuyện đã xảy ra (đổi dòng phụ đề màn chi tiết ở #11240 nhưng quên cột danh sách, tới #11271 mới bị
bắt):

- tiêu đề cột bảng (`allColumns` → `title`)
- danh sách trường xuất file ở FE (`exportFields` → `name`) **và** nhãn ở BE
  (`ExcelExport\ExportColumnRegistry`)
- nhãn ô lọc (`filterFields` → `label`)
- nhãn trường ở màn chi tiết / form (`V2BaseLabel`)
- tiêu đề cột trong popup tìm kiếm/chọn bản ghi
- tiêu đề cột của BẢN IN (service in ở máy chủ)

**Tự kiểm — phải RỖNG ở cả 2 repo:**

```bash
grep -rn "Người lập\|Ngày lập" hrm-client/pages/<phân hệ>/ | grep -v "^\s*//\|/\*\*\|\* "
grep -rn "'Người lập'\|'Ngày lập'" hrm-api/Modules/<Module>/ hrm-api/app/ExcelExport/
```

(Chữ "người lập" trong *câu văn* của comment/thông báo nghiệp vụ thì để nguyên — quy tắc này chỉ
nói về NHÃN trường và tiêu đề cột.)

- **Người tạo / Người cập nhật**: **"Tên NV - Mã phòng"** (vd `Nguyễn Thị Cần - HN_KD1`), KHÔNG kèm
  mã nhân viên (Redmine #11566, user chốt lại 2026-10-28). BE dựng bằng helper chung
  `employeeAuditLabel($employeeInfo)` (`app/Helper/FormatHelper.php`) — thiếu phần nào tự bỏ phần đó,
  không để `-` thừa. KHÔNG tự ghép chuỗi ở FE hay ở từng Resource.
- ⚠️ **Cột Người cập nhật hay ra rỗng vì BE KHÔNG GHI `updated_by`, không phải vì thiếu cột FE.** Trước khi khai cột, kiểm 3 thứ: (1) Entity có `extends BaseModel` không — `extends Model` thuần thì không có hook audit, `updated_by` sẽ NULL vĩnh viễn (xem CLAUDE.md mục *Model MỚI BẮT BUỘC extends BaseModel*); (2) service có gán `updated_by` ở **cả đường khoá/mở khoá** không; (3) query danh sách có eager load / join quan hệ người cập nhật chưa. Cách kiểm nhanh: sửa 1 bản ghi rồi `select updated_by from <bang> where id = <id>` — ra NULL hoặc ra id không có trong `employees` là hỏng.
- **Ngày tạo / Ngày cập nhật**: **NGÀY + GIỜ PHÚT** — `18/10/2026 16:15`. BE: `Helper::formatDateTime($x, 'd/m/Y H:i')` — truyền format để **bỏ giây** (mặc định của helper là `d/m/Y H:i:s`). Cột này khai `width: '140px'` (110px chỉ vừa phần ngày, thêm giờ là xuống dòng).

```js
{ key: 'createdByName', isVisible: 'createdByName', label: 'Người tạo', title: 'Người tạo', align: 'left', width: '170px' },
{ key: 'createdAt',     isVisible: 'createdAt',     label: 'Ngày tạo',  title: 'Ngày tạo',  align: 'left', width: '110px' },
```

### Định dạng thời gian cho các trường KHÁC

Hiển thị phải khớp với **cách người dùng nhập trên UI**, không tự quyết:

| Ô nhập trên UI | Hiển thị (danh sách · chi tiết · in · export) | BE |
| --- | --- | --- |
| Chỉ chọn NGÀY (datepicker `type="date"`) | `18/10/2026` | `Helper::formatDate($x)` |
| Chọn NGÀY + GIỜ (`type="datetime"`) | `18/10/2026 16:15` | `Helper::formatDateTime($x, 'd/m/Y H:i')` |
| Chỉ chọn GIỜ (`type="time"`) | `16:15` | `Helper::formatDateTime($x, 'H:i')` |
| Mốc hệ thống tự ghi (created_at, updated_at, thời điểm duyệt, thời điểm gửi…) | `18/10/2026 16:15` | `Helper::formatDateTime($x, 'd/m/Y H:i')` |

2 điều luôn đúng:

- **Không hiện GIÂY** ở giao diện nghiệp vụ — chỉ giữ giây trong log kỹ thuật nếu thật sự cần.
- Ô nhập chỉ có ngày mà hiển thị kèm `00:00` là **sai** (người dùng không nhập giờ đó, hiện ra gây hiểu nhầm là "lúc nửa đêm").

**BE — lấy tên người tạo bằng SUBQUERY, không leftJoin.** Cột này luôn trả về nên leftJoin sẽ làm chậm câu COUNT của phân trang (đo trên 42.077 KH: 0,12s → 0,43s khi thêm join). Khuôn `CustomerService::creatorNameSql()`:

```php
"(select ei.fullname
  from {$mainDb}.employees e
  join {$mainDb}.employee_infos ei on ei.id = e.employee_info_id
  where e.id = customers.created_by) as creator_name"
```

Nếu màn có modal "Cấu hình cột hiển thị" và cột Người tạo trước đây đang **mặc định ẩn** → đổi `key` (vd `creatorName` → `createdByName`) để cấu hình đã lưu của user coi đây là cột MỚI và hiện lại đúng vị trí (xem mục 4).

## 7. Màn chi tiết đi kèm màn danh sách

1. **Tiêu đề có mã bản ghi**: `Chi tiết <đối tượng>: <mã>` (vd `Chi tiết khách hàng: KH-00042`). Mã chỉ có sau khi form nạp xong dữ liệu → form `$emit('loaded', data)`, page bắt sự kiện rồi set `pageTitle` (dùng `PageTitleMixin`) và `head().title`. Chưa có dữ liệu thì hiện tiêu đề trần, không hiện `: undefined`.

   ⚠️ **Bảng KHÔNG có cột mã → để tiêu đề TRẦN, không lấy tên thay thế.** Tên bản ghi thường dài
   (`Chi tiết công việc / lỗi thiết bị: Hiệu chỉnh cảm biến cân trọng lượng bệ kiểm tra phanh xe tải`)
   → tiêu đề trang và tên tab lê thê mà chẳng giúp định danh nhanh hơn. Chỉ ghép `: <mã>` khi **có mã**.

1b. **Trạng thái ĐANG TẢI + không có quyền xem** (chốt 2026-08-24):

   - **Chỉ báo đang tải**: gọi `this.$safeLoadingStart()` / `this.$safeLoadingFinish()`
     (`plugins/safe-loading.js`), **KHÔNG gọi thẳng `this.$nuxt.$loading`**. Hai lý do đều đã trả giá:
     - `$nuxt.$loading` **chỉ chạy khi CHUYỂN ROUTE**. Vào thẳng đường dẫn chi tiết (F5, dán link,
       mở tab mới) thì **không hiện gì**, user nhìn form rỗng tưởng phiếu không có dữ liệu.
     - `loadDetail()` thường chạy từ `created` (watcher `id` có `immediate: true`), lúc đó
       `$nuxt.$loading` chưa sẵn sàng → `start()` ném lỗi, **nhảy thẳng vào `catch`, API chi tiết
       không bao giờ được gọi**, màn trắng mà không có lỗi nào trên giao diện.

     Helper ghi vào Vuex `store/loading` trước rồi mới thử `$nuxt.$loading`, nên overlay
     `components/LoadingBar.vue` mount sau vẫn đọc được. Đặt `finish` trong `finally`.

     Cũng KHÔNG phủ thêm lớp chữ "Đang tải…" lên form — đã có chỉ báo dùng chung rồi thì thôi.

   - **Không có quyền xem / bản ghi không tồn tại** (403 / 404): chuyển sang trang 404 dùng chung
     `this.$router.replace({ path: '/pages/extras/404' })`, **KHÔNG** toast rồi đẩy ngược về màn
     danh sách (thông báo thoáng qua rồi mất, user không hiểu vừa xảy ra chuyện gì). Dùng `replace`
     chứ không `push`: với `push`, bấm Quay lại là về đúng bản ghi bị từ chối → lại bật sang 404,
     thành vòng lặp không thoát được.

2. **Footer phải có ĐỦ hành động như dòng ở màn danh sách**, TRỪ:
   - **"Xem"** — đang ở màn xem rồi;
   - **"Lịch sử"** — nếu màn chi tiết đã có mục Lịch sử ngay trong form (`SystemInfoSection`). Đừng để 2 lối vào cùng 1 nội dung.

   ⚠️ **Giống cả ĐIỀU KIỆN HIỆN, không chỉ giống danh sách hành động.** Với CÙNG một bản ghi, số nút
   ở màn chi tiết phải đúng bằng số nút ở dòng tương ứng ngoài danh sách. Nút nào ẩn ngoài danh sách
   thì phải ẩn trong chi tiết, và ngược lại.
   - Sai hay gặp nhất: danh sách gate `perm.edit && isActive` (bản ghi khoá thì ẩn Sửa) nhưng chi tiết
     chỉ gate `perm.edit` → mở chi tiết vẫn thấy nút Sửa. **Sửa 1 bên mà quên bên kia là lệch.**
   - Điều kiện nên đọc từ **cùng một nguồn** (cờ BE trả về như `is_can_edit` / `is_can_delete`, hoặc
     computed dùng chung) thay vì mỗi màn tự viết lại biểu thức.
   - Khi sửa điều kiện hiện của bất kỳ hành động nào → **kiểm tra ngay cả 2 nơi** rồi mới báo xong.

   **Cách tự kiểm**: mở 1 bản ghi ở trạng thái bình thường và 1 bản ghi ở trạng thái đặc biệt
   (đã khoá / đã duyệt / đã hủy), đối chiếu danh sách nút của 2 màn — phải trùng khớp từng nút.

**BẮT BUỘC dùng `V2Footer`, KHÔNG tự dựng khối nút** (`<div class="d-flex justify-content-end">` + loạt
`V2BaseButton`). Tự dựng thì mỗi màn ra một khoảng cách / thứ tự / vị trí "Quay lại" khác nhau, và
không ăn theo khi `V2Footer` đổi.

```vue
<V2Footer :menu="{ edit: perm.edit, history: true }" url-back="/assign/customers" @edit="goToEdit" @showHistory="historyModalShow = true">
    <template #custom-actions>
        <!-- hành động không có sẵn trong V2Footer.menu -->
    </template>
</V2Footer>
```

Key có sẵn trong `menu`: `submit_and_draft` · `submit_form` · `edit` · `print` · `delete` · `cancel` ·
`history` · `approve` · `complete` · `schedule` · `confirm` · `create_other_task`…
Hành động không có trong danh sách đó, **hoặc cần điều kiện hiện/ẩn riêng** (`v-if` theo cờ BE mà
`menu.delete` không hỗ trợ), thì đưa vào slot `#custom-actions` — nút không dùng được thì ẨN, không
disable + tooltip (xem gạch đầu dòng bên dưới). `V2Footer` tự render "Quay lại" ở cuối — đừng tự thêm.

- Dùng `menu` có sẵn của `V2Footer` cho Sửa / Xóa / Lịch sử; hành động riêng của màn đưa vào slot `#custom-actions`.
- Thứ tự: Sửa (primary) → Lịch sử + hành động phụ (secondary) → Xóa / Khóa (danger) → **Quay lại luôn cuối** (V2Footer tự render).
- Gate bằng đúng cờ quyền của màn danh sách, fail-closed (`perm.edit`, `perm.delete`), KHÔNG hard-code `true`.
- **Nút KHÔNG DÙNG ĐƯỢC thì ẨN HẲN — không hiện rồi disable.** Áp cho MỌI lý do:
  không có quyền, **và cả** chưa đủ điều kiện nghiệp vụ (đã phát sinh chứng từ, sai trạng thái…).

  ```js
  // ĐÚNG — điều kiện nằm trong `visible`
  { key: 'delete', title: 'Xóa', danger: true, visible: this.canDelete && !!item.is_can_delete }

  // SAI — hiện nút xám không bấm được
  { key: 'delete', title: 'Xóa', interactable: !!item.is_can_delete, disabledTitle: '...' }
  ```

  Áp cho cả cột Hành động ở danh sách lẫn footer màn chi tiết — nút nào ẩn ở danh sách thì phải ẩn
  ở chi tiết (mục 7.2). Muốn cho user biết vì sao không thao tác được thì đặt ghi chú/`title` ở
  **chỗ khác** (cột Trạng thái, ghi chú trong form), không giữ nút xám trên giao diện.

  📌 Quy ước này **đảo lại** cách làm cũ (hiện + disable + tooltip lý do) — chốt 2026-08-15.
- Hành động đổi trạng thái (Khóa/Mở khóa) cập nhật state tại chỗ sau khi API thành công để nút đổi ngay, không nạp lại cả màn.

## 7.3. THAO TÁC XONG → QUAY VỀ MÀN DANH SÁCH

Mọi thao tác **ghi dữ liệu rồi kết thúc** đều điều hướng về **màn danh sách**, KHÔNG ở lại / KHÔNG
đẩy sang màn chi tiết:

| Thao tác | Sau khi API thành công |
|---|---|
| Lưu nháp · Lưu · Lưu và gửi duyệt | `$router.push('<đường dẫn danh sách>')` |
| Duyệt · Không duyệt / Từ chối · Hủy phiếu | như trên |
| Xóa (từ màn chi tiết) | như trên |
| Khóa / Mở khóa **ngay trên dòng danh sách** | ở lại danh sách, cập nhật state tại chỗ (mục 7.2) |

```js
this.markFormSaved()                       // TRƯỚC push, nếu không sẽ bị hỏi "chưa lưu"
this.toast('success', response?.message || 'Lưu phiếu thành công')
this.$router.push('/finance/prepick-cancel-requests')
```

**Vì sao**: ở lại màn chi tiết thì user phải tự bấm "Quay lại" mới thấy kết quả (trạng thái mới,
phiếu mới) trong danh sách — thừa 1 thao tác ở MỌI lần lưu. Chốt 2026-08-20, QA báo lại ở Redmine
#11192 ("TẠI TẤT CẢ CÁC MÀN DUYỆT/HỦY DUYỆT ĐỀU RA MÀN DETAIL → PHẢI TRẢ VỀ MÀN LIST").

**Ngoại lệ duy nhất**: thao tác **chưa kết thúc luồng** — nút "Duyệt" chỉ là lối sang màn lập chứng
từ tiếp theo (vd Duyệt yêu cầu hủy hàng giữ → màn Lập phiếu hủy), hoặc lưu xong còn phải làm tiếp
trên chính bản ghi đó. Khi đó vẫn điều hướng theo luồng, không ép về danh sách.

⚠️ **Nút "Quay lại" (`url-back` của `V2Footer`) phải trỏ về nơi user ĐI VÀO**, không mặc định
danh sách của chính màn đó. Màn mở từ màn khác qua query (`?request_id=…`) thì `url-back` là
**computed động** trả về màn nguồn — bắn user sang một danh sách chưa hề chứa bản ghi họ đang xem
là user tưởng "mất dữ liệu" (Redmine #11193).

---

## 7b. Trường LINK sang chứng từ khác ở màn chi tiết — phải nằm trong KHUNG Ô

Màn chi tiết hay có trường trỏ sang chứng từ khác: *Phiếu xử lý yêu cầu*, *Phiếu cung cấp thông
tin*, *Phiếu yêu cầu*… Nội dung là link bấm được, nhưng **vẫn phải là một ô** như mọi trường bên
cạnh. Để link trần (`<div class="pt-1"><nuxt-link …>`) thì hàng đó trông thủng một lỗ và chữ không
thẳng trục với các ô khác — lỗi này đã lặp ở **4 màn** luồng dịch vụ.

```vue
<!-- ĐÚNG -->
<div v-if="readonly && form.xxx_id" class="v2-linked-field">
    <nuxt-link :to="`/…/${form.xxx_id}`" class="v2-cell-link">{{ form.xxx_code }}</nuxt-link>
</div>
<V2BaseInput v-else :value="form.xxx_code" disabled />

<!-- SAI: link trần, hàng bị hụt một ô -->
<div v-if="readonly" class="pt-1"><nuxt-link …>…</nuxt-link></div>
```

`.v2-linked-field` khai sẵn ở `assets/scss/v2-styles.scss` (nền + viền copy đúng ô bị khoá,
`min-height: 32px` bằng `V2BaseInput` cỡ md) — **đừng chép CSS đó vào từng màn**.

⚠️ Class này cố ý khai **NGOÀI** khối `.v2-styles`: không phải form nào cũng bọc trong lớp đó
(`WrQuotationForm` chẳng hạn), để bên trong thì đúng những màn ấy ô co lại còn 19px.

**Tự kiểm** — ô link và ô thường cùng chiều cao:

```js
document.querySelector('.v2-linked-field').offsetHeight === document.querySelector('.v2-input').offsetHeight
```

---

## 8. Thứ tự request khi vào màn (tốc độ hiển thị)

Request danh sách phải là request **đầu tiên**, không chờ bất kỳ request nào khác. Server dev chạy `php artisan serve` (1 worker) nên request xếp hàng — gọi trước là chiếm chỗ trước.

```js
data() {
    // Bảng hiện spinner NGAY khi vào màn, không chờ request nào xong
    return { loading: true, ... }
},
created() {
    this.loadData()            // 1. danh sách — bắn ngay, không await gì

    this.getFields().then(() => {   // 2. cấu hình cột — chạy song song
        // Chỉ nạp lại khi cấu hình đã lưu bật cột cần BE join thêm mà lượt đầu chưa xin cờ
        if (this.needsExtraColumns && !this.lastLoadHadExtraColumns) this.loadData()
    })

    this.loadPermissions()     // 3. quyền — không chặn bảng
    // 4. options bộ lọc nâng cao: KHÔNG gọi ở đây, xem dưới
},
```

Bắt buộc kèm theo:

- **Hoãn options của bộ lọc nâng cao** đến khi user bấm mở panel (panel mặc định thu gọn). Gom vào `loadFilterOptions()` có cờ `filterOptionsLoaded` để chỉ chạy 1 lần.
  ⚠️ Panel được **khôi phục ở trạng thái MỞ** từ localStorage không đi qua `toggleFilterPanel` → ở `mounted()` phải tự gọi `if (!this.filterCollapsed) this.loadFilterOptions()`. Thiếu là dropdown rỗng và mất nhãn giá trị đang lọc (`CustomerDemandList.vue`, f49742696).
- **Danh sách nhúng trong TAB** (component con render bằng `v-if`): `filterStateMixin` bám `beforeRouteLeave` — hook này chỉ chạy ở component TRANG, không chạy ở component con → đổi tab là mất bộ lọc. Tự lưu/khôi phục localStorage bằng khoá riêng của tab (#11390, `pages/assign/my-job/components/CustomerDemandsTab.vue`).
- ⚠️ **KHÔNG hoãn request cấu hình bộ lọc (`filter-customizations`) của `V2BaseSmartFilterPanel`**, và **không gate nội dung panel bằng `v-if="configLoaded"`**. Panel mở bằng transition tự đo chiều cao: mở lúc nội dung còn rỗng thì đo ra 0 → nhìn như bấm không ăn, phải bấm mấy lần mới thấy. Cấu hình nạp ngay ở `mounted()` cũng không làm chậm danh sách vì `created()` của page đã gọi `loadData()` trước.
- **KHÔNG gọi thẳng `this.$nuxt.$loading.start()/finish()`** trong hàm chạy ngay đầu `mounted()`/`created()`: lúc đó Nuxt chưa gắn xong thanh loading nên `$loading.finish` chưa phải hàm → ném `TypeError` giữa `finally`, màn **trắng trơn**. Dùng helper toàn cục `this.$safeLoadingStart()` / `this.$safeLoadingFinish()` (`plugins/safe-loading.js`).
- **Chống response về trễ**: `loadData()` tăng biến đếm `loadSeq` ở đầu hàm, khi có kết quả thì bỏ qua nếu `seq !== this.loadSeq` (vì có thể 2 lượt gọi cùng lúc: lượt đầu + lượt nạp lại theo cấu hình cột).

Kết quả mong muốn: vào màn chỉ **2 request** (danh sách + cấu hình cột) thay vì 8.

**Màn chi tiết / sửa cũng áp cùng nguyên tắc:** request lấy dữ liệu bản ghi phải nằm **cùng lô `Promise.all`** với các request danh mục (quốc gia, tỉnh, nhóm, ngân hàng…), KHÔNG để `await` batch danh mục xong rồi mới gọi:

```js
async mounted() {
    const requests = [this.loadNations(), this.loadProvinces(), /* …danh mục… */]
    if (this.isEdit) requests.push(this.loadCustomer(), this.loadAgentEmployees())
    await Promise.all(requests)
    this.ensureSelectedAgentOption()   // xem cảnh báo dưới
}
```

⚠️ Khi chuyển sang chạy song song, coi lại mọi chỗ **hàm nạp options GHI ĐÈ cả mảng** (`this.listX = [...]`) trong khi hàm nạp dữ liệu bản ghi lại `push` giá trị đang chọn vào mảng đó (option ngoài top-100). Song song thì thứ tự về không đảm bảo → giá trị đang chọn bị xoá, select hiện trống. Cách xử lý: nhớ giá trị đang chọn vào một biến (`selectedXOption`) và chèn lại sau khi cả 2 request cùng xong.

## 9-13. Select, ô nhập liệu, danh mục bị khoá → skill `select-and-input-state`

5 mục cũ ở đây (chip select nhiều, ô disabled/readonly, **danh mục bị khoá + 🔒**, focus ô nhập,
FE mới + BE cũ) đã chuyển sang **`.claude/skills/select-and-input-state/SKILL.md`**.

Lý do tách: chúng áp cho **mọi màn có select/ô nhập** — form Tạo/Sửa, modal, màn chi tiết, bộ lọc —
chứ không riêng màn danh sách. Để ở đây thì người sửa màn form không có đường nào tìm ra
(đã gây lỗi thật: sửa `meeting/{id}/edit`, danh mục bị khoá làm mất giá trị đã chọn mà bỏ sót
quy tắc 🔒). Làm màn danh sách vẫn phải đọc skill đó cho phần select trong bộ lọc.

## 14. Dòng đếm bản ghi (dưới bảng)

Chỉ hiển thị **số**, KHÔNG kèm tên đối tượng phía sau:

- Đúng: `Hiển thị 1–10 / 17542`
- Sai: `Hiển thị 1–10 / 17542 khách hàng`

Tiêu đề bảng đã nói rõ đang xem gì nên lặp lại tên đối tượng chỉ làm dòng này dài thêm. `V2BaseDataTable` đã bỏ sẵn phần đuôi này — prop `itemLabel` giờ chỉ còn dùng cho câu rỗng `Không có <itemLabel> nào.`, vẫn phải truyền.

## 14b. Xuất file — BẮT BUỘC hỏi user chọn trường trước (chốt 2026-08-15)

**Nút "Xuất Excel" BẮT BUỘC có ở mọi màn danh sách** (mục 1). Mục này nói về CÁCH xuất, không phải
"có xuất hay không".

**Mọi nút Xuất (Excel / CSV / PDF) phải mở popup "Chọn trường xuất file" trước, KHÔNG tải file
ngay khi bấm.** Khuôn: màn Khách hàng `/assign/customers`. Xuất thẳng cả bảng là sai — file ra
hàng chục cột thừa, user phải tự xoá cột trong Excel.

| Lớp | Dùng cái gì |
| --- | --- |
| **FE popup** | `components/modal/export-fields-modal.vue` (đã có, KHÔNG viết popup mới) — danh sách checkbox + kéo thả `vuedraggable` như popup "Tuỳ chỉnh cột", **thứ tự dòng = thứ tự cột trong file** (đổi 2026-09-22, trước đó là select2 multiple phải bỏ tick rồi tick lại mới đổi được thứ tự) |
| **FE logic** | mixin `utils/mixins/exportFieldsMixin.js` — lo mở popup, nhớ loại file, nhận cột user tick |
| **BE cột** | `App\ExcelExport\ExportColumnRegistry::COLUMNS['<màn>']` = `[key => nhãn]` — nguồn DUY NHẤT cho cả popup lẫn header file |
| **BE xuất** | `App\ExcelExport\DynamicExport` + view chung `resources/views/exports/dynamic.blade.php` — cột động, KHÔNG viết `XxxExport` + blade cứng cột cho từng màn |

Màn dùng chỉ cần:

```js
mixins: [/* … */, exportFieldsMixin],
data: () => ({ exportFieldsModalId: 'levels-export-fields-modal' }),
computed: {
    // `id` PHẢI khớp key ở ExportColumnRegistry, lệch là cột ra rỗng
    exportFields() { return [{ id: 'name', name: 'Tên cấp' }, /* … */] },
},
methods: {
    // mixin gọi lại sau khi user chọn; `fields` theo ĐÚNG thứ tự dòng user sắp trong popup
    async runExport(type, fields) { /* thêm `params.fields = fields.join(',')` rồi gọi API */ },
},
```

```vue
<V2BaseButton secondary status="success" size="sm" @click="openExportModal('excel')">Xuất Excel</V2BaseButton>
<ExportFieldsModal
    :modal-id="exportFieldsModalId"
    :columns="exportFields"
    :default-selected="visibleExportFields"
    :exporting="exporting"
    @export="handleExportFields"
/>
```

### Mở popup là tick sẵn ĐÚNG CÁC CỘT ĐANG HIỆN TRÊN MÀN (chốt 2026-08-25)

**KHÔNG tick tất cả.** Người dùng đã cấu hình cột ở "Cấu hình cột hiển thị" thì file xuất ra phải
giống thứ họ đang nhìn — tick sẵn cả 13 cột trong khi trên màn chỉ hiện 5 là bắt họ bỏ tick 8 lần,
mỗi lần xuất.

Vẫn **thêm / bớt tự do** như trước: tick thêm cột đang ẩn, bỏ bớt cột không cần, "Chọn tất cả",
"Bỏ chọn hết" — không đổi gì.

- `visibleExportFields` do `exportFieldsMixin` tính sẵn, màn **không phải viết gì**: nó lấy
  `tableColumns` (cột đang hiện, đúng thứ tự trên màn) giao với `exportFields`.
- Khoá cột bảng và khoá cột xuất phần lớn trùng nhau. Chỗ lệch thì mixin tự thử hậu tố `_text`
  (bảng để `status` vì vẽ badge, file xuất cần chữ nên registry khai `status_text`).
- Lệch nhiều hơn thế thì màn khai `exportFieldKeyMap: { <khoá cột bảng>: '<khoá cột xuất>' }`.
- Cột `index` / `actions` luôn bị loại — không phải dữ liệu.
- Màn **chưa dùng** `columnCustomizationMixin` thì `visibleExportFields` rỗng → popup tự quay về
  tick tất cả, không vỡ gì.

**Tự kiểm sau khi nối (đừng soi bằng mắt):** quét khoá cột bảng (`allColumns`) đối chiếu khoá cột
xuất (`exportFields`) theo đúng 3 quy tắc trên, in ra cột nào không bắt được. Cột lệch mà file xuất
**vốn không có** (Người/Ngày cập nhật ở màn danh mục…) thì bỏ qua; cột lệch mà file **có** thì phải
khai vào `exportFieldKeyMap`. Đã bắt được 4 chỗ theo cách này: `warranty_status` ↔
`status_warranty_text` (đảo thứ tự từ), `costStatus` / `serviceStatus` ↔ `status_text`,
`serviceCode` ↔ `code` — mắt thường rất dễ bỏ sót vì trên màn nhìn vẫn "có cột đó".

⚠️ Truyền `:default-selected` vào **đúng thẻ `<ExportFieldsModal>`**. Trên màn danh sách còn
`<V2BaseDataTable :columns="tableColumns">` cũng có thuộc tính `:columns` và đứng TRƯỚC trong file —
sửa hàng loạt bằng script rất dễ chèn nhầm vào đó (đã dính khi làm, phải sửa lại).

Chốt kèm theo:

- **Thứ tự cột trong file = thứ tự user tick** (popup tự nhớ thứ tự; BE lặp theo `fields`).
  Với cột tick sẵn, thứ tự ban đầu = thứ tự cột trên màn.
- Không truyền `fields` → xuất đủ cột theo thứ tự khai trong registry (giữ hành vi cũ, không vỡ).
- `fields` đến từ query string → BE **phải lọc qua whitelist** của màn, bỏ key lạ.
- Xuất theo **đúng bộ lọc đang áp dụng** nhưng lấy TẤT CẢ dòng, không theo trang.
- Màn tự dựng file bằng ExcelJS ở FE (dữ liệu quá lớn, vd `serials`) vẫn phải có popup — chỉ khác
  chỗ lọc cột làm ở FE thay vì BE.

## 14c. Xuất file DANH SÁCH LỚN — chia nhỏ API, dựng file ở FE (chốt 2026-08-19)

Mục 14b lo phần *chọn cột*. Mục này lo phần *dựng file*.

> 🖨️ **Nút IN danh sách thì ngược lại: phải CHẶN TRẦN số dòng, không chia nhỏ.** Xuất file càng
> nhiều dòng càng tốt (người dùng lọc tiếp trên Excel), còn bản in là để cầm tay đọc/ký — in
> không giới hạn là nguyên nhân *"nhiều máy in không được"* (đo thật: 4.980 dòng → HTML 3,84 MB →
> ~170 trang, trình duyệt treo). Trần hiện tại **2.000 dòng**, khuôn + 2 cái bẫy đã dính: xem
> `print-page` mục 4d.

**Mặc định của hệ thống là BE dựng file** (`DynamicExport` + `exports.dynamic`) — đúng và gọn cho
danh mục vài trăm dòng. Nhưng `DynamicExport` chạy `FromView`: dựng cả HTML rồi mới convert, nên
chi phí tăng theo **số ô**, không theo số dòng.

**Ngưỡng phải đổi hướng: một lần xuất > 2s** (quy tắc hiệu năng CLAUDE.md). Số đo thật:

| Màn | Khối lượng | BE dựng (`FromView`) | FE dựng, chia trang |
| --- | --- | --- | --- |
| Yêu cầu KT SC-BH | 5.365 dòng × 13 cột | **10,8s** (chuẩn bị dữ liệu chỉ 1,8s) | ~4s, 3 lượt × ~1,2s |
| — cùng màn, có lọc | 106 dòng | 0,7s | — |

Vượt ngưỡng thì chuyển sang **FE dựng file, dữ liệu tải theo từng trang**:

| Lớp | Dùng cái gì |
| --- | --- |
| **BE** | thêm `GET <màn>/export-rows` trả `{ headings, widths, rows, total, page, limit }`; `rows` là **mảng ô ĐÃ MAP SẴN** theo đúng thứ tự cột (FE không phải biết nghiệp vụ). Cột lấy từ `ExportColumnRegistry::resolve()` — dùng chung whitelist với 14b. Trần `limit` 5.000. |
| **FE** | `utils/export/listExportFile.js` → `exportListFile({ store, endpoint, filters, fields, docTitle, sheetName, fileName, onStage })`. Màn chỉ khai tham số, KHÔNG tự viết vòng lặp tải. |
| **Khuôn đầy đủ** | `/assign/customers` (`utils/export/customerExportFile.js` — có thêm CSV/PDF + letterhead) · `/sale/warranty-repair-requests` (chỉ Excel) |

```js
const total = await exportListFile({
    store: this.$store,
    endpoint: 'sale/warranty-repair-requests/export-rows',
    filters: this.filters,          // dùng CHUNG bộ lọc với bảng -> file khớp thứ đang hiện
    fields,                         // thứ tự user tick ở popup 14b
    docTitle: 'DANH SÁCH …', sheetName: '…', fileName: '….xlsx',
    onStage: (stage, done, count) => { this.exportProgress = this.buildExportProgressText(stage, done, count) },
})
if (!total) this.$toasted?.global?.error?.({ message: 'Không có dữ liệu để xuất' })
```

**Bắt buộc kèm theo:**

- **Dòng tiến độ cạnh nhóm nút** (`.export-progress`, chữ xám 13px) + khoá nút khi đang xuất
  (`:disabled="exporting"`). Dựng file có thể mất vài chục giây, không báo thì user tưởng treo.
  `onStage` gọi ở **cả 2 giai đoạn**: `fetch` → *"Đã tải 4.000/17.542 dòng…"*, `build` → *"Đang
  dựng file …"*.
- **Gọi TUẦN TỰ từng trang**, không bắn song song: các trang dùng chung một câu SQL, chạy song
  song chỉ làm MySQL tranh tài nguyên mà còn dễ đụng giới hạn kết nối.
- **Có trần số vòng lặp** (`Math.ceil(total / limit) + 1`) và **thoát khi trang rỗng**: bản ghi bị
  thêm/xoá giữa chừng làm điều kiện dừng theo `total` không bao giờ đúng → vòng lặp chạy mãi.
- **Xoá `page` / `limit` của bảng** khỏi params trước khi tải, nếu không chỉ xuất đúng 1 trang.
- **`0 dòng` thì KHÔNG tạo file** — báo "Không có dữ liệu để xuất".
- **Cột tiền/số phải trả kiểu `float` ở BE**, đừng để dòng gom chung `(string) $value` của
  `exportRows()` ép hết sang chuỗi — Excel sẽ cảnh báo *"formatted as text"* và SUM ra 0. Khai
  tường minh danh sách khoá số (`EXPORT_NUMERIC_COLUMNS`), KHÔNG dò bằng `is_numeric` (mã phiếu,
  SĐT, MST toàn chữ số sẽ bị đổi thành số). FE tự gắn `#,##0` + canh phải cho ô kiểu number —
  màn không phải khai gì. Chi tiết: `export-excel` mục 4c.
- **HAI đường dựng file phải ra CÙNG MỘT hình thức** (chốt 22/09/2026). Hệ thống có 2 đường:
  BE `DynamicExport` (đa số màn) và FE `listExportFile.js` (màn > vài nghìn dòng). File ra phải
  giống nhau: hàng 1 letterhead · hàng 2 **tiêu đề đậm cỡ 25**, merge hết bề ngang · hàng 3 tiêu đề
  cột đậm + viền, **KHÔNG tô nền** · dữ liệu viền mảnh, wrap, **cột STT căn giữa** · cuối file có
  khối ký tên `Ngày ..., tháng ..., năm ...` / `Người lập` / `(Ký, họ tên)`. Sửa 1 bên thì phải
  đối chiếu bên kia, đừng để mỗi đường một kiểu.
- **Màn nào cũng phải có popup "Chọn trường xuất file"** (mục 14b) — kể cả màn dựng file ở FE.
  Từng có màn (Phường/xã) bấm Xuất là tải luôn file cột cứng, lệch hẳn các màn khác.
- **KHÔNG đóng băng hàng tiêu đề** trong file xuất (chốt 2026-08-25) — file là để lọc/kéo vùng,
  freeze gây vướng. `listExportFile.js` đã bỏ, đừng thêm lại cho riêng màn nào.
- **Letterhead: neo 2 ô, căn giữa bảng, KHÔNG dùng `ext`.** Dùng `ext` (kích thước tuyệt đối) thì
  ảnh đè tiêu đề trên một số máy còn máy khác không sao — kiểu lỗi tốn cả buổi mới lần ra
  (Redmine #11230). `listExportFile.js` đã làm đúng, màn không phải khai gì; đụng vào phần chèn ảnh
  thì đọc `export-excel` mục 4b trước (3 cái bẫy + cách kiểm chứng bằng `unzip`).
- Giữ nguyên endpoint BE dựng file cũ, đừng xoá — còn để đối chiếu và quay lại được.

⚠️ **Điểm yếu cố hữu, phải biết trước khi chọn hướng này**: toàn bộ dữ liệu nằm trong RAM tab
trình duyệt; chi phí lớn nhất KHÔNG phải lúc tải mà là lúc kẻ viền + bọc chữ trong ExcelJS (làm
trên TỪNG Ô — 17.5k dòng × 20 cột = 350k ô). Dữ liệu tăng vài lần nữa hoặc máy yếu sẽ chậm rõ rệt.
Tới mức đó thì phải chuyển sang queue + gửi link tải, không cố nữa.

---

## 15. Căn lề cột (header + dữ liệu)

**Nguyên tắc gốc: header căn CÙNG lề với ô dữ liệu.** `V2BaseDataTable` đã tự lấy `column.align` cho cả `<th>` lẫn `<td>` → chỉ khai `align` MỘT chỗ trong `tableColumns`; không tự viết `text-center` / `text-right` riêng cho header.

| Loại dữ liệu | `align` | Ví dụ cột |
| --- | --- | --- |
| STT | `center` | STT |
| Chữ / định danh | `left` | Tên, Mã KH, MST, SĐT, Email, Địa chỉ, Nhóm, Tỉnh/TP, Người tạo |
| Số đếm / số lượng / tiền / % / định mức | `right` | Đơn giá bán, Công kỹ thuật, Số lượng, Thành tiền |
| Ngày, giờ | `left` | Ngày tạo, Ngày sửa |
| Badge trạng thái, icon, checkbox, cờ Có/Không | `center` | Trạng thái, Đã duyệt |
| Cột Hành động | `center` | Hành động |

Kèm theo:

- Cột số/tiền: format qua helper (`toLocaleString`); ô trống hiển thị `—` và **vẫn căn phải**.
- Cột chữ dài (địa chỉ, ghi chú, tên dự án): `cellClass: 'text-wrap clamp-2'` + `width`/`minWidth` — xem **mục 15b**, `text-wrap` + `minWidth` một mình KHÔNG đủ.
- Cột `center` phải khai `width` cố định — STT `60px`, Trạng thái `130px`, Hành động `140px`. Căn giữa trong ô co giãn trông lệch.
- **KHÔNG** căn phải mã định danh (MST, SĐT, CCCD, số tài khoản, mã bản ghi): là chuỗi, không so sánh độ lớn.

Bảng tra nhanh dạng Excel: `.plans/gop-db/list-page-action-column/quy-tac-can-le-cot.xlsx`
---

## 15b. Bề rộng cột — màn nhiều cột, có cả chữ dài lẫn chữ ngắn (chốt 2026-09-05)

Triệu chứng user báo: *"cột chứa nội dung rất dài và nội dung ngắn đang phân bổ độ rộng chưa hợp lý"*
— cột Dự án / Yêu cầu làm GP / Khách hàng cuối bị bóp còn 4-6 dòng, trong khi cột chỉ vài chữ
(Giai đoạn dự án, Nhóm ngành…) lại chiếm cả khoảng rộng.

### Vì sao — 4 nguyên nhân cộng lại, sửa thiếu 1 cái là vẫn lệch

| Cơ chế mặc định của `V2BaseDataTable` | Hệ quả |
| --- | --- |
| `.data-table { width: 100% }` + `table-layout: auto` | Bảng luôn cố **ép vừa khung**, chỉ tràn khi tổng bề rộng tối thiểu vượt khung |
| `thead th` **cũng** `white-space: nowrap` | Cột dữ liệu ngắn nhưng **nhãn dài** ("Loại hình hoạt động khách hàng", "Phòng KD phụ trách dự án") tự ghim cột rộng ~220px |
| Chỉ vài cột khai `cellClass: 'text-wrap'` | Chúng là **cột duy nhất co được** → toàn bộ phần thiếu chỗ dồn hết vào đây, bóp sát `minWidth` |
| Cột không khai `width` lẫn `minWidth` | Bề rộng do trình duyệt tự tính theo **nội dung của trang hiện tại** → mỗi lần phân trang bảng lại nhảy khác nhau |

### Quy tắc bắt buộc cho màn từ ~10 cột trở lên

1. **Bật `fixed-layout`** trên `V2BaseDataTable` (prop opt-in, mặc định `false`):

```vue
<V2BaseDataTable :data="tableData" :columns="tableColumns" fixed-layout ... >
```

Prop này bật `table-layout: fixed` + đặt `min-width` cho bảng **= tổng `width` khai báo của các cột
đang hiện**, đồng thời cho **tiêu đề cột xuống dòng**. `table-layout: fixed` một mình là CHƯA ĐỦ:
thiếu `min-width` thì bảng chật vẫn co cột lại như cũ.

2. **Khai `width` + `minWidth` cho ĐỦ MỌI CỘT** — không bỏ sót cột nào — theo 4 bậc:

| Bậc | Bề rộng | Dùng cho |
| --- | --- | --- |
| S | 130-150px | Badge/mức độ, giai đoạn, nhóm ngành, ứng dụng, ngày (140px) |
| M | 170-190px | Tên phòng ban, tên nhân sự, người tạo, mã phiếu, ngày + giờ hoàn thành |
| L | 220-260px | Ô ghép "mã - tên" (khách hàng, yêu cầu, đơn vị thụ hưởng), tên dự án |
| XL | 300px | Tên đối tượng chính của màn (tên giải pháp, tên hợp đồng…) |

3. **Cột chữ dài: `cellClass: 'text-wrap clamp-2'`** — cho xuống dòng nhưng **kẹp tối đa 2 dòng** rồi
`…`, để mọi hàng cao bằng nhau. Kèm `:title` trên thẻ trong slot để hover xem đủ phần bị cắt:

```vue
<template #cell-prospectiveProjectInfo="{ item }">
    <div class="field-line text-dark font-weight-normal" :title="item.prospective_project_name">
        {{ item.prospective_project_name }}
    </div>
</template>
```

4. **Ô có CẢ MÃ VÀ TÊN của một đối tượng tham chiếu → ghép CÙNG 1 DÒNG** `MÃ - Tên` (user chốt
2026-09-05), đừng xuống dòng thành 2 `div`: ô cao gấp đôi trong khi cột vẫn còn chỗ ngang, và
`clamp-2` trở nên vô nghĩa vì bản thân nội dung đã ăn đủ 2 dòng.

```js
// Lọc rỗng TRƯỚC khi nối, nếu không bản ghi thiếu mã sẽ ra chuỗi treo dấu " - "
joinCodeName(code, name) {
    return [code, name].filter((part) => part !== null && part !== undefined && part !== '').join(' - ')
},
```

⚠️ KHÔNG nhầm với **mục 3**: cột định danh của CHÍNH entity màn đang xem vẫn tách 2 cột riêng
(`<đt>Code` là link + `<đt>Name`). Quy tắc ghép ở đây chỉ áp cho ô mô tả **đối tượng tham chiếu**
(khách hàng, yêu cầu làm GP, khách hàng cuối, hợp đồng…).

5. Nhãn cột dài **giữ nguyên chữ**, không viết tắt — ở chế độ `fixed-layout` tiêu đề đã tự xuống
dòng nên không còn ghim cột rộng nữa.

Khuôn mẫu đầy đủ: `pages/assign/solutions/index.vue` (24 cột) + `components/V2BaseDataTable.vue`
(prop `fixedLayout`, class `clamp-2`).

### 3 cái bẫy đã trả giá

- **`overflow: hidden` chỉ được nhắm `.field-line` / `.project-sub`, KHÔNG nhắm mọi `<div>` trong ô.**
  Nhắm hết là ô Hành động, popover, tooltip bị cắt mất phần tràn ra ngoài ô.
- **Cột `sticky` và bề rộng thật.** `getStickyColumnStyle` tính `left` bằng cách **cộng dồn `width`
  khai báo** của các cột sticky đứng trước. Ở chế độ fixed, khi bảng rộng hơn tổng width thì trình
  duyệt kéo giãn các cột theo tỉ lệ → bề rộng thật ≠ width khai báo. Không vỡ layout vì 2 tình huống
  loại trừ nhau (giãn thì bảng không tràn → không có gì để cuộn ngang → sticky chưa kích hoạt),
  nhưng **đừng dựa vào `width` khai báo để tính toạ độ gì khác**.
- **Kẹp 2 dòng là CẮT NỘI DUNG.** Luôn đi kèm `:title` (hover) và cột phải mở được màn chi tiết.
  Màn nào user cần đọc trọn nội dung ngay trên danh sách thì bỏ `clamp-2`, chấp nhận hàng cao lệch.

### Nhân rộng

Prop `fixedLayout` để **opt-in** vì `V2BaseDataTable` đang dùng ở hơn 130 màn: màn nào chưa khai đủ
`width` cho mọi cột mà bật lên sẽ bị **chia đều** bề rộng. Muốn chuyển một màn sang chế độ này thì
làm đủ bước 1 → 4 ở trên trong cùng một lần, không bật prop rồi để đó.

---

## 15c. Màn danh mục ít cột — cột Mô tả bị bóp khi thu nhỏ cửa sổ (chốt 2026-09-18)

Triệu chứng user báo: *"cột Mô tả để dài tí, lúc co màn hình đang bị bé quá"* — màn danh mục
(6-9 cột: STT · Tên · Mô tả · Người tạo · Ngày tạo · Cập nhật · Trạng thái · Hành động) xem ở
màn hình rộng thì bình thường, thu nhỏ cửa sổ (hoặc mở sidebar) là cột **Mô tả** co lại còn
2-3 ký tự một dòng, cao lêu nghêu, trong khi Ngày tạo / Trạng thái vẫn giữ nguyên bề rộng.

**Vì sao**: `.data-table` là `width: 100%` + `table-layout: auto`, mọi ô đều `white-space: nowrap`
trừ cột khai `cellClass: 'text-wrap'`. Bảng thiếu chỗ thì **chỉ 2 cột `text-wrap` là co được** →
gánh toàn bộ phần thiếu. `maxWidth: '500px'` KHÔNG cứu được: nó chỉ chặn trần, không đặt sàn.

**Cách sửa (không cần `fixed-layout`, không đụng component dùng chung)** — khai `width` + `minWidth`
cho **đủ mọi cột**, lấy bậc ở mục 15b:

| Cột | `width` / `minWidth` |
| --- | --- |
| STT | `60px` / `60px` |
| Tên đối tượng chính (`text-wrap`) | `220px` / `180px` |
| **Mô tả** (`text-wrap`) | `300px` / `240px` — rộng nhất bảng, **bỏ `maxWidth`** |
| Người tạo | `150px` / `140px` |
| Ngày tạo · Cập nhật · Trạng thái · Hành động | `120px` / `110px` |

Tổng `width` ~1090px, tổng `minWidth` ~910px — **vừa khung ở màn hình thường, không sinh cuộn ngang
vô cớ**; chỉ khi cửa sổ hẹp hơn 910px mới tràn và cuộn ngang (thanh cuộn trên + dưới có sẵn trong
`V2BaseDataTable`) thay vì bóp cột.

⚠️ **Đừng khai rộng tay** (user bác 18/09: bậc 300/420/170/140px cho màn 8 cột là "dài quá không cần
thiết"). Bậc L/XL ở mục 15b dành cho màn ~20 cột vốn đã phải cuộn ngang; màn danh mục 6-9 cột thì
mục tiêu ngược lại — **vừa đúng khung, không phát sinh cuộn ngang**. Chọn số nhỏ nhất mà nội dung
thật vẫn đọc được, đừng lấy trần cho chắc.

⚠️ **Sửa cột nào thì khai cho CẢ 8 cột**, đừng chỉ thêm `minWidth` cho mỗi cột Mô tả: cột không khai
gì sẽ được trình duyệt tự tính theo nội dung **của trang hiện tại**, lật trang là bảng nhảy bề rộng.

⚠️ Prop `fixed-layout` (mục 15b) **chưa có trên mọi nhánh** — nó được thêm ở nhánh `gop_db`. Nhánh
khác chưa có thì dùng cách trên, KHÔNG tự port `V2BaseDataTable` sang (component dùng chung > 130 màn,
phải hỏi trước).

Khuôn mẫu: `pages/assign/meeting_cancel_reason/index.vue`. Các màn danh mục cùng khuôn còn đang
thiếu `width`/`minWidth` (sửa dần khi đụng tới, không sửa hàng loạt): `reason_project_failure`,
`meeting_type`, `project_phase`, `attachment-type`, `solution-groups`, `customer-scopes`,
`customer-scope-groups`, `industry-groups`, `project_items`.

---

## Cột nào được vào popup "Tuỳ chỉnh cột"

**STT và Mã - Tên KHÔNG đưa vào popup Tuỳ chỉnh cột.** Hai cột này là cột sticky, **luôn nằm ở vị trí đầu tiên**, không cho ẩn cũng không cho kéo đổi chỗ:

- **Mã - Tên** là cột nhận diện bản ghi — ẩn đi thì bảng vô nghĩa.
- Cả hai đều `sticky`, `V2BaseDataTable` cộng dồn `width` của chúng để tính `left` cho cột sticky kế tiếp; đổi thứ tự là vỡ layout.

Cách làm: đánh dấu `locked: true` trong `allColumns`, rồi popup chỉ nhận phần đã lọc:

```js
// Cột đưa vào modal cấu hình — BỎ cột khoá
customizableColumns() {
    return this.defaultTableColumns.filter((col) => !col.locked)
},

// Cột đổ vào bảng: cột khoá đứng đầu, phần giữa theo cấu hình user, Hành động chốt cuối
tableColumns() {
    const locked = this.defaultTableColumns.filter((col) => col.locked)
    const rest = this.customizableColumns.filter((col) => col.isVisible !== false)

    return [...locked, ...rest, this.actionsColumn]
},
```

Lọc ở page chứ KHÔNG thêm khái niệm "cột khoá" vào `column-customization-modal.vue` — component đó đang phục vụ 20+ màn.

> ⚠️ Đoạn code trên là cách CŨ — màn mới dùng `columnCustomizationMixin` (mục 5): cột Hành động có trong popup, kéo đổi vị trí được nhưng không ẩn được.

## Cột nào được sort

Chỉ bật `sortable: true` cho 3 nhóm:

1. Cột **Mã - Tên** (cột nhận diện chính) — BE sắp theo mã.
2. Cột định dạng **tiền**.
3. Cột định dạng **ngày**.

Các cột còn lại (text mô tả, badge trạng thái, STT, Hành động…) KHÔNG cho sort.

**Điều kiện kỹ thuật:** key cột phải nằm trong whitelist `SORTABLE_COLUMNS` của service BE. Thiếu thì BE âm thầm quay về `id` — user bấm sort mà bảng không đổi, rất khó lần ra.

## Ô tìm kiếm nhanh tìm theo gì

Mặc định chỉ tìm theo **Mã**, **Tên** và **Người tạo**. Các tiêu chí khác để trong Tìm kiếm nâng cao.

Màn cần thêm tiêu chí thì ghi rõ là ngoại lệ — vd **màn khách hàng** (`/assign/customers`) có thêm **MST** và **SĐT** vì đây là 2 thứ user hay tra nhất.

Placeholder ô tìm nhanh phải liệt kê đúng những gì thực sự tìm được, nếu không user không biết gõ gì.

Tìm theo người tạo nên dùng `EXISTS` thay vì `join` — join làm phình câu COUNT của phân trang trên bảng lớn.

## Gom nhóm trường trong popup "Cài đặt bộ lọc"

Một mục trong popup = một đơn vị bật/tắt và kéo thả. Nhiều ô nhập phải gom thành **một** field khi:

1. **Cùng một component render ra** — vd `V2BaseCompanyDepartmentFilter` đẻ ra Công ty + Phòng ban + Bộ phận + Nhân viên; `CascadePairSelect` đẻ ra Loại hình hoạt động + Lĩnh vực kinh doanh.
2. **Dữ liệu phụ thuộc lẫn nhau** (cascade cha → con).

Tách ra thì user ẩn được ô cha mà vẫn giữ ô con (con mất nguồn options), hoặc kéo con lên trước cha. Field nhóm **bắt buộc** khai `resetKeys` để ẩn nhóm là xoá hết giá trị các ô con, tránh lọc ngầm. `resetKeys` còn là căn cứ **đếm số ô** của chế độ gọn (mục "Bộ lọc ≤ 3 ô" ở trên) — khai thiếu thì nhóm bị tính là 1 ô, panel nhận nhầm là bộ lọc gọn và bỏ mất nút "Tìm kiếm nâng cao". Số ô khác số `resetKeys` (vd 2 key nhưng chỉ 1 ô) thì khai thêm `inputCount`.

Hai ô chỉ giống nhau về nghiệp vụ nhưng độc lập dữ liệu thì để riêng — vd Quốc gia và Tỉnh/TP ở màn khách hàng (API `provinces` không nhận `nation_id`).

## Số dòng/trang

Mặc định luôn là **5 / 10 / 20 / 50 / 100**. Đã đặt sẵn ở prop `pageSizeOptions` của `V2BaseDataTable` và `V2BasePagination` — màn danh sách **không cần truyền prop này**.

Chỉ truyền `:page-size-options` khi thực sự cần khác, và phải có lý do rõ ràng — vd **popup chọn** (hàng hoá, KH, phiếu nguồn…) dùng **`[10, 20, 50, 100]`, mặc định 10** — lấy từ hằng `utils/pickerPagination.js` (user chốt 06/10/2026 theo QA #11524 — thay cho `[20, 50, 100]` cũ), bỏ 5 vì popup cao cố định, 5 dòng thì thừa chỗ trống. Chi tiết: skill `modal-popup` §4b.

### 3b-3. Ô KHÔNG CÓ DỮ LIỆU thì để TRỐNG — không điền dấu gạch

Ô rỗng trong bảng danh sách để **trống hẳn**. KHÔNG tự điền `—` / `–` / `-` / `N/A` / `(trống)`.

```vue
<span class="field-line">{{ item.name }}</span>              <!-- ĐÚNG -->
<span class="field-line">{{ item.name || '—' }}</span>       <!-- SAI -->
```

Chốt 2026-08-22 (Redmine #11171) sau khi tester rà toàn hệ thống: dấu gạch làm bảng nhiễu và dễ bị
đọc nhầm là một giá trị thật. Áp cho **mọi** cột, mọi màn — kể cả hàm định dạng (`formatPercent`,
`formatMoney`, `formatNumberCell`…) đang trả `'—'` khi giá trị rỗng: sửa thành `''`.

Đã rà và bỏ ở 22 màn danh sách (143 chỗ). Khi thêm màn mới, tự kiểm bằng:
`grep -rn "|| '—'" pages/<màn>/` phải RỖNG.

### 3b-4. Ô lọc GÕ TAY: chờ Enter / nút Tìm kiếm, KHÔNG tự tìm khi đang gõ

Deep watcher trên `filters` (khuôn `TasksTab.vue`) làm màn tự tìm mỗi khi giá trị lọc đổi. Đúng
với ô **CHỌN**, nhưng SAI với ô **GÕ TAY**: gõ "cầu nâng" là 8 lần đổi giá trị → 8 request, và
danh sách nhảy loạn ngay từ ký tự đầu.

Chốt 2026-08-22:

| Loại ô | Hành vi |
| --- | --- |
| `select`, `date`, ô chọn do màn tự render (khách hàng, Công ty/Phòng ban…) | đổi là **tìm luôn** |
| `text`, `number`, ô tìm nhanh | chờ **Enter** hoặc nút **Tìm kiếm** |

Khai bằng helper dùng chung, KHÔNG liệt kê tay từng key (thêm ô lọc mới là quên ngay):

```js
import { textFilterKeys } from '@/utils/filterAutoSearch'

computed: {
    ignoredFields() {
        return ['keyword', ...textFilterKeys(this.filterFields)]
    },
}
```

`ignoredFields` phải là **computed**, không phải `data` — schema ô lọc thường phụ thuộc quyền/danh
mục nạp sau nên để `data` sẽ chốt sai danh sách ngay lúc khởi tạo.

`V2BaseFilterFieldControl` đã bắn sẵn sự kiện `enter`, panel nối vào `handleSearch` — không phải
làm gì thêm ở màn.

Tự kiểm: mở tab Network, gõ vài ký tự vào ô lọc chữ → **0 request**; bấm Enter → **1 request**.

### 3b-5. KHÔNG ẩn Xuất Excel / In danh sách theo quyền xem

Hai nút này hiện với **mọi** người vào được màn. Phạm vi dữ liệu đã do máy chủ quyết (`applyScope()`
— xem mục phân quyền theo cấp): ai xem được gì thì in / xuất đúng phần đó, người không có quyền xem
theo cấp vẫn in / xuất được **các phiếu do chính mình tạo**.

Ẩn nút theo cờ quyền xem (`is_all_company || is_company || is_department`) là **cắt mất chức năng
chính đáng**: người dùng thường có phiếu của mình trên lưới nhưng không xuất được ra Excel.
Chốt 2026-08-22 (Redmine #11165) sau khi đã làm sai một lần theo hướng ẩn nút.

Vẫn giữ nguyên quy tắc chung "nút không dùng được thì ẩn" cho các nút **thao tác** (Sửa, Xóa,
Duyệt…) — chỗ đó điều kiện là quyền/nghiệp vụ của từng bản ghi, khác với 2 nút đọc dữ liệu này.

### 3b-6. Phân trang: MỘT kiểu duy nhất cho MỌI bảng — màn danh sách, báo cáo, popup, bảng trong form

**Mẫu chuẩn = màn Phiếu thu `/finance/bill-incomes`** = khối phân trang của `V2BaseDataTable` (user chốt 05/12/2026,
Redmine #12462 — "sau này dùng phân trang chỉ sử dụng phân trang đó", áp cả báo cáo lẫn popup). Đo thật trên dev:

| Thành phần | Chuẩn |
|---|---|
| Dòng trái | `Hiển thị {từ}–{đến} / {tổng}` — dấu **en dash `–`**; **12px `#6b7280`** (class `tp-small-text`, đã toàn cục) |
| Nhãn | `Số dòng/trang:` 12px `#6b7280`, đứng trước ô chọn |
| Ô chọn số dòng | `<select class="form-control form-control-sm tp-page-size mr-3" style="width: auto">` → cao **30px**, chữ **12px**, bo **8px**, viền `#d1d5db`, cách dãy số 1rem |
| Dãy số trang | `<b-pagination class="mb-0">` **cỡ mặc định** → nút **vuông liền khối** 33×34, chữ 12.8px, trang hiện tại nền `#1abc9c` |
| Bố cục | `d-flex justify-content-between align-items-center mt-2`, nền trắng (KHÔNG dải xám) |

**Dùng gì (theo thứ tự ưu tiên):**
1. Màn danh sách / tab danh sách → phân trang sẵn trong `V2BaseDataTable`.
2. Bảng tự dựng (popup, form, bảng cây báo cáo) → `components/V2BasePagination.vue` (đã render y hệt khối của DataTable),
   hoặc `components/report/ReportListPagination.vue` cho báo cáo tự gọi API theo trang / slot `#pagination` của `V2BaseReportModal`.
3. Chỉ khi 2 cái trên không dùng được mới chép khối "Pagination" của `V2BaseDataTable` — **bắt buộc gắn `tp-page-size`** vào
   ô chọn. Style của V2BaseDataTable là `scoped`, chép markup mà thiếu class này thì ô ra chữ 10.24px (gốc lỗi QA "số 10 nhỏ
   quá" #12175/#12186/#12462).

🚫 **CẤM** (đều đã gặp, đều bị QA bắt):
- `size="sm"` trên `<b-pagination>` (nút bé 22px) · class `pagination-rounded` (nút tròn — CSS đã vô hiệu, đừng gắn lại)
- khối `.row.paging` + `b-form-select` kiểu cũ ("Tổng số bản ghi: N", dải nền xám) cho màn MỚI
- tự dựng nút `Trang trước` / `Trang sau` / `Trang x/y` (đã thay ở `ExportRequestSearchModal`)
- style riêng của màn đè `.page-link` / `.custom-select` / `.pagination-page-size-select` / `.tp-page-size` (cỡ chữ, padding)
  — kể cả popup ép "toàn bộ chữ 13px" thì phải loại trừ phân trang (khuôn `ProductPickerPanel` `.ppp`)

**Tự kiểm trước khi báo xong** (chạy trong `hrm-client`, phải ra rỗng với file vừa sửa):
```bash
grep -rlzP '<b-pagination[^>]*size="sm"' pages components --include=*.vue          # nút cỡ nhỏ
grep -rln 'Trang trước\|Trang sau' pages components --include=*.vue | grep -v components/print/   # phân trang tự dựng (thanh lật trang bản in hợp đồng không tính)
for f in $(grep -rl '<b-pagination' pages components --include=*.vue); do               # ô chọn thiếu tp-page-size
  grep -q 'form-control-sm' $f && ! grep -q 'tp-page-size' $f && echo $f; done | grep -v V2BaseDataTable
```

CSS gốc (sửa ở đây, đừng sửa từng màn): `assets/scss/default.scss` (`.paging`, `.tp-small-text`, `.tp-page-size`) +
`assets/scss/custom-timesheet.scss` (`.paging` — layout import lồng cả 2 file, sửa thì sửa cả 2) +
`assets/scss/custom/components/_pagination.scss` (`.pagination-rounded` để rỗng).

### 3b-7. Popup có bảng: rộng theo SỐ CỘT, đừng để mặc định 720px

Popup chọn dữ liệu (hàng hoá, dịch vụ, khách hàng…) mà bảng có ≥ 5 cột thì đặt
`style="width: 1100px; max-width: 96vw"` trở lên — khổ 720px làm cột tên bị bóp còn vài chữ. Popup
bảng rất nhiều cột (hàng hoá: 11 cột) thì dùng `width: 98vw` như `ProductSearchModal`.
Chi tiết cách dồn diện tích cho bảng: skill `modal-popup` mục 4.

### 3b-8. Thanh cuộn TRÊN phải đồng bộ bề rộng — không chỉ "có mặt là xong"

Quy tắc "cuộn cả trên và dưới" chưa đủ: thanh trên là một `div` rỗng có bề rộng đặt bằng
`table.scrollWidth`, nên **bề rộng đó phải cập nhật lại mỗi khi bảng đổi kích thước**. Chỉ đồng bộ
lúc `mounted` + `watch: data` + `resize` cửa sổ là thiếu — bảng còn giãn ra sau đó (ẩn/hiện cột,
chữ dài, font tải xong), và khi ấy thanh trên **kéo hụt**: người dùng kéo hết cỡ mà bảng mới đi
được 2/3, tưởng như không có thanh trên (đo thật 2026-08-22: bảng 1320px, thanh trên 1140px).

Bắt buộc theo dõi bằng `ResizeObserver` trên **cả bảng lẫn khung cuộn**, cộng hook `updated()`:

```js
if (typeof ResizeObserver !== 'undefined') {
    this.topScrollObserver = new ResizeObserver(() => this.syncTopScrollWidth())
    this.topScrollObserver.observe(this.$refs.dataTable)
    this.topScrollObserver.observe(this.$refs.tableWrapper)
}
```

`V2BaseDataTable` và `V2BaseTableScroll` đã làm sẵn — dùng 2 component này là đủ, đừng tự dựng lại.
Không bọc được component thì phần đồng bộ `scrollLeft` dùng `utils/scrollSync.js` (mục 3b-1), đừng tự viết.

Tự kiểm (Console, ở màn có bảng tràn ngang), cả 3 dòng phải đúng:

```js
const top = document.querySelector('.table-top-scroll-inner'), t = document.querySelector('.data-table')
parseInt(top.style.width) === t.scrollWidth          // bề rộng khớp
// kéo thanh trên -> .table-wrapper.scrollLeft đổi theo, và ngược lại
```


---

## Bộ tự kiểm màn danh sách trước khi báo xong (chốt 2026-08-28)

Danh sách này sinh ra từ những lỗi đã **lặp lại ở nhiều màn** rồi mới bị tester bắt. Chạy hết trước
khi giao, đừng chờ người khác phát hiện hộ.

**Chạy bằng lệnh — mở màn thật ra rồi soi Console:**

```js
// 1. Ô lọc gom nhóm có ra ngoài được không (mục 3f)
//    panel = component V2BaseSmartFilterPanel của màn
panel.visibleInputCount   // phải bằng số ô ĐẾM ĐƯỢC BẰNG MẮT trên panel
panel.visibleFields.map(f => [f.key, f.inputCount || (f.resetKeys||[]).length || 1])
```

```bash
# 2. Field gom nhóm nào bị ẩn bớt ô con mà QUÊN khai inputCount -> luôn kẹt trong "nâng cao"
grep -l 'disable_part="true"\|disable_employee="true"' pages/<phân hệ>/*/index.vue \
  | xargs grep -L 'inputCount'
# -> in ra file nào là file đó đang dính lỗi
```

**Kiểm bằng tay, mỗi thứ 10 giây:**

- [ ] Mở "Cài đặt bộ lọc", **tắt hết trường trừ ô gom nhóm** → nó phải nhảy ra hàng ngang và nút
      "Tìm kiếm nâng cao" biến mất (mục 3f)
- [ ] Bấm sắp xếp **từng cột có mũi tên** → thứ tự phải khớp đúng chuỗi đang hiển thị trong ô;
      cột ghép `mã - tên` mà sắp theo mỗi tên là SAI (mục 3g)
- [ ] Cột nào là **ô gộp** → tiêu đề có nói đủ các phần được gộp không (mục 3g)
- [ ] Sắp theo cột có nối bảng → gọi `…/export-rows?sort_field=<cột>`, số phiếu và tổng số dòng
      phải y như khi không sắp (mục 3g)
- [ ] Số tiền trên màn: `toLocaleString('en-US')` — grep `'vi-VN'` trong màn phải rỗng
      (quy tắc số: dấu phẩy ngăn nghìn, xem `export-excel` mục 1b)
- [ ] Nhãn dùng **"Người tạo" / "Ngày tạo"**, KHÔNG phải "Người lập" / "Ngày lập" (mục 6)
- [ ] Có đủ cột **Người cập nhật / Ngày cập nhật** (ẩn mặc định) — và máy chủ có eager load
      `updater.info` + Resource có trả 2 khoá đó, nếu không cột bật lên vẫn rỗng

**Cách rà NHANH cả một luồng bằng bảng so sánh** — đừng kiểm từng màn rời rạc, hãy đặt các màn cạnh
nhau: màn nào lệch số với phần còn lại gần như chắc chắn là màn bị sót.

```bash
for f in <màn-1> <màn-2> <màn-3>; do
    p=pages/<phân hệ>/$f/index.vue
    printf "%-34s Ng.lập=%s muted=%s vi-VN=%s inputCount=%s cập-nhật=%s\n" "$f" \
        "$(grep -c "title: 'Người lập'\|title: 'Ngày lập'" $p)" \
        "$(grep -c 'text-muted' $p)" \
        "$(grep -c 'vi-VN' $p)" \
        "$(grep -c 'inputCount' $p)" \
        "$(grep -c "key: 'updater_name'" $p)"
done
# 3 số đầu phải 0, 2 số cuối phải ≥1 — dòng nào lệch là màn đó sót
```

**Và quan trọng nhất — lỗi vừa sửa ở màn này, 4 màn kia có dính không?** Luồng nghiệp vụ thường
được dựng bằng cách copy màn đầu tiên, nên một lỗi khai báo gần như chắc chắn nằm ở **tất cả** các
màn cùng luồng. Sửa xong một màn thì grep ngay sang những màn còn lại thay vì đợi tester báo lần
lượt từng cái.
