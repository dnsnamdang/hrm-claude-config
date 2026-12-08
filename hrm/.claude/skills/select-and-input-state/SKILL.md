---
name: select-and-input-state
description: Use when làm việc với select / ô nhập liệu ở BẤT KỲ màn nào (form, modal, chi tiết, bộ lọc) — không riêng màn danh sách. Bắt buộc đọc khi gặp một trong các triệu chứng/ngữ cảnh: select danh mục MẤT giá trị đã chọn sau khi danh mục bị khoá / ngừng hoạt động; cần đánh dấu 🔒 cho option đã khoá; ô nhập bị disabled/readonly hiển thị sai màu hoặc vẫn bấm được; chip của select chọn nhiều sai khuôn; làm ô "bấm vào hiện popup để chọn" (khách hàng, phiếu đề nghị, hợp đồng…) — V2BasePickerInput, icon kính lúp, nút × bỏ chọn; viền xanh / quầng sáng khi focus ô nhập; làm ô Ghi chú / Diễn giải / Lý do / Mô tả (phải là V2BaseTextarea cao 1 dòng, không V2BaseInput, không tự ép min-height/rows); FE dùng trường hoặc endpoint mới mà BE chưa deploy kịp.
---

# Select & trạng thái ô nhập liệu — quy tắc dùng chung toàn hệ thống

> **Phạm vi**: MỌI màn có select hoặc ô nhập — màn danh sách, màn form Tạo/Sửa, màn chi tiết, modal/popup, bộ lọc. Trước đây 5 mục này nằm trong `list-page/SKILL.md` mục 9–13, khiến người làm màn form/modal không có đường nào tìm ra (đã gây lỗi thật: sửa màn `meeting/{id}/edit` mà bỏ sót quy tắc 🔒). Nay tách riêng, `list-page` chỉ còn con trỏ sang đây.
>
> Skill liên quan: `modal-popup` (select trong modal bắt buộc `V2BaseSelectInModal`), `form-validate`, `button-convention`.

---

## 1. Danh mục bị KHOÁ trong select — tự động, không phải khai gì

Nghiệp vụ (CLAUDE.md): dropdown chỉ liệt kê danh mục **còn hoạt động**, NHƯNG giá trị mà bản ghi đang chọn thì **vẫn phải hiện** dù danh mục đó đã khoá — không thì mở màn Sửa thấy ô trống, lưu lại là **mất dữ liệu**.

**3 điều chốt ngày 2026-08-20 (khác bản trước, đọc kỹ):**

1. 🔒 hiện ở **CẢ ô đang hiển thị giá trị đã chọn** (và chip của select chọn nhiều), không chỉ trong dropdown. Mở màn Sửa là thấy ngay mình đang giữ danh mục đã khoá.
2. Danh mục đã khoá **chỉ được hiện đúng ở bản ghi đang dùng nó**. Đổi sang giá trị khác → option khoá cũ **biến mất ngay**, không chờ F5. Kịch bản phải đúng: chọn A → khoá A → mở Sửa (A vẫn hiện, có 🔒) → đổi sang B, Lưu → mở Sửa lại → **A không còn trong danh sách chọn nữa**.
3. Vì (2), **store dùng chung KHÔNG được cache danh mục đã khoá**. `optionsSelect` chỉ cache bản ghi còn hoạt động; danh mục khoá thuộc về đúng màn đang mở nên do màn tự giữ — dùng mixin có sẵn **`utils/mixins/lockedCatalogOptionsMixin.js`** (đang dùng ở 23 file), đừng tự viết lại phần giữ option khoá cục bộ.

### BE — 2 việc

```php
// 1. Nhận `include_ids` = id đang được chọn, giữ lại dù đã khoá
$query->where(function ($q) use ($includeIds) {
    $q->where('status', 1);
    if (count($includeIds)) $q->orWhereIn('id', $includeIds);
});

// 2. Trả kèm cờ is_locked, GIỮ NGUYÊN tên (không nối "(đã khoá)" vào name)
return ['id' => $x->id, 'name' => $x->name, 'is_locked' => (int) $x->status !== 1];
```

Khuôn: `CustomerService::customerGroups()`, `MeetingTypeService::getAll($includeIds)`.

`include_ids` nhận cả chuỗi `1,2` lẫn mảng — controller tự chuẩn hoá:

```php
$includeIds = $request->input('include_ids', []);
if (!is_array($includeIds)) $includeIds = explode(',', (string) $includeIds);
$includeIds = array_values(array_filter(array_map('intval', $includeIds)));
```

### FE — chỉ 2 việc, KHÔNG phải khai gì để hiện 🔒

1. Gọi API danh mục kèm `include_ids` = các id đang chọn.
2. Nạp **lại** danh mục **sau khi có dữ liệu bản ghi** — lượt gọi ở `mounted` chưa biết bản ghi đang chọn id nào:

```js
if ((this.form.groups || []).length) this.loadCustomerGroups()   // trong loadDetail()
```

Màn mà dữ liệu detail đổ vào `form` qua prop (không có `loadDetail` để móc vào) thì dùng watcher — bắt đúng lượt load đầu tiên:

```js
'form.meeting_type_id'(newId, oldId) {
    if (!newId || oldId) return                                   // chỉ lượt load đầu
    if (!this.meeting_types.some((t) => t.id == newId)) this.getMeetingType()
}
```

Phần hiển thị đã nằm trong `utils/select2LockedOption.js`, được **`V2BaseSelect` và `V2BaseSelectInModal` gọi sẵn**, gồm 2 việc — màn nghiệp vụ KHÔNG phải khai gì:

- `withLockedOptionMarker` — gắn `🔒 ` trước tên ở **cả `templateResult` (danh sách chọn) lẫn `templateSelection` (giá trị đang hiển thị / chip)**.
- `filterUnusedLockedOptions` — **loại khỏi danh sách những option khoá mà giá trị hiện tại không dùng**. Đây là chốt chặn của quy tắc (2) ở trên: dù mảng options còn sót danh mục khoá (do đã tải trước đó), đổi giá trị là nó biến mất.

Không có option nào khoá thì không đổi gì.

### Giai đoạn dự án — dùng `projectPhaseOptionsMixin`

Màn nào có select/bộ lọc "Giai đoạn dự án" thì dùng `utils/mixins/projectPhaseOptionsMixin`, đừng đọc thẳng getter:

```js
mixins: [projectPhaseOptionsMixin],
…
await this.loadProjectPhaseOptions([this.form.project_phase_id])   // hoặc [this.filters.project_phase_id]
// bind :options="projectPhaseOptions"
```

`optionsSelect/fetchProjectPhases` **trả về** danh sách đầy đủ (còn hoạt động + các id khoá được yêu cầu) nhưng **chỉ commit vào store phần còn hoạt động**. Đọc `getters['optionsSelect/getProjectPhases']` sau khi truyền `includeIds` là **mất** giai đoạn khoá — phải dùng giá trị trả về (hoặc mixin).

⚠️ Đừng làm 3 thứ sau:

- **Nối `"(đã khoá)"` hay `"🔒 "` vào `name`** — chip cũng dính, và text lệch làm hỏng tìm kiếm/so sánh giá trị.
- **Dựng thẻ `<i class="ri-lock-line">`** — select2 escape HTML nên phải render DOM qua template, dài dòng mà không đẹp hơn emoji.
- **Viết `templateResult` riêng ở từng màn** — đã có sẵn trong component. Màn nào tự khai `templateResult` thì helper nhường, nên vẫn override được khi thật sự cần.
- **Merge danh mục khoá vào cache dùng chung (Vuex)** — đã dính đúng lỗi này ở `fetchProjectPhases`: giai đoạn khoá nạp cho bản ghi này nằm lại trong store cả phiên, mở bản ghi khác vẫn thấy nó trong dropdown.

⚠️ **Wrapper tự khai `templateResult` thì PHẢI tự gắn 🔒.** Helper cố ý nhường quyền, nên select nào đi qua một wrapper có `templateResult` riêng sẽ **im lặng mất dấu khoá**. Hiện có `DescriptionInfoSelect.vue` (ruột của `MeetingTypeSelect`, `ProjectPhaseSelect` — khai `templateResult` để render icon Info). Wrapper kiểu này dùng lại hằng chung, gắn ở **cả `templateResult` lẫn `templateSelection`**:

```js
import { LOCKED_OPTION_PREFIX } from '@/utils/select2LockedOption'
// trong templateResult:
const prefix = this.lockedIds.has(String(data.id)) ? LOCKED_OPTION_PREFIX : ''
```

Viết wrapper mới có `templateResult` → thêm luôn 2 dòng này, đừng để lần sau phát hiện bằng bug.

⚠️ **Kiểm tra helper có tồn tại trên nhánh đang làm chưa**: `utils/select2LockedOption.js` sinh ra ở nhánh `gop_db` (commit `7cae2dc02`) rồi mới port sang nhánh khác. Không thấy file → `git log --all --oneline -- utils/select2LockedOption.js` rồi port đúng bản của team, KHÔNG tự viết lại.

---

## 1b. Nút × xoá nhanh giá trị đã chọn — MẶC ĐỊNH BẬT (chốt 2026-09-16)

`V2BaseSelect` và `V2BaseSelectInModal` đã để `allowClear: true` **mặc định**. Select chọn 1 nào
cũng có dấu `×` để user xoá giá trị rồi chọn lại, **không phải khai gì**:

```vue
<!-- ĐÚNG: có × sẵn -->
<V2BaseSelectInModal v-model="data.scope_id" :options="options" placeholder="Chọn lĩnh vực" />
```

⚠️ **Đừng khai `:allowClear="false"` cho trường nghiệp vụ bình thường** — kể cả trường bắt buộc
(`*`). Bắt buộc là việc của validate (báo lỗi đỏ khi để trống), không phải lý do để chặn xoá:
user đang chọn sai mà không xoá được thì phải thoát popup mở lại. Lỗi thật đã gặp: ô "Lĩnh vực
Công ty kinh doanh" ở popup Sửa nhóm ngành (`assign/industry-groups`) tắt × nên không xoá được.

**`allowClear` cần `placeholder`** — select2 chỉ vẽ × khi select có placeholder. Đặt theo chuẩn
CLAUDE.md: ô chọn dùng `Chọn <tên trường>`. Component để sẵn placeholder mặc định `Chọn`.

### Ngoại lệ — 2 nhóm ô được phép `:allowClear="false"`

| Nhóm ô | Vì sao tắt × |
| --- | --- |
| **Trạng thái** của modal danh mục (`data.status`, Hoạt động/Khoá) | Ô chỉ có 2 giá trị cố định, luôn phải có giá trị. Để trống không mang nghĩa gì, mà code submit thường viết `status \|\| 1` → xoá rỗng lại **âm thầm lưu về "Hoạt động"**. |
| **Ô lọc bắt buộc của màn báo cáo** (Chế độ thời gian, Kỳ báo cáo, Tiêu chí theo dõi, Loại dự án, Công ty…) | Báo cáo không chạy được khi thiếu — xoá rỗng thì bảng trắng mà không có lỗi nào hiện ra. |

Tắt × ở chỗ khác thì **ghi lý do ngay cạnh dòng code**, nếu không lần review sau sẽ bị gỡ.

### Ô bị KHOÁ thì không hiện ×

select2 4.0.13 vẫn render `.select2-selection__clear` kể cả khi `disabled` → màn Xem chi tiết có
một nút × chết trên ô chỉ-đọc. Đã ẩn sẵn bằng rule chung trong `V2BaseSelect.vue`
(`div.v2-select .select2-container--disabled .select2-selection__clear { display: none }`),
đồng bộ với nút × trên chip của select chọn nhiều. Màn nghiệp vụ không phải khai gì.

### Xoá giá trị phải HỎI XÁC NHẬN → chặn dropdown tự mở

select2 mở dropdown ngay sau khi bấm ×. Nếu xoá giá trị đó cần popup xác nhận (vd đổi nhân viên khi
phiếu đã có hàng), dropdown đè lên popup, không bấm được nút. Chặn `select2:opening` ngay sau
`select2:unselecting` — khuôn `bindEmployeeClearNoOpen` ở
`pages/finance/accounting-prepick-cancels/components/AccountingPrepickCancelForm.vue` (803f62749). Muốn đưa vào
`V2BaseSelect` cho mọi màn thì hỏi trước (component dùng chung).

---

## 1c. Cache danh mục trong Vuex phải được LÀM MỚI

CLAUDE.md khuyến khích cache danh mục ít đổi vào store (`store/optionsSelect.js`). Cái giá: thêm/sửa/khoá
ở màn danh mục xong, dropdown ở màn khác vẫn là danh sách cũ tới khi F5 (#11377 BUG7: thêm Nhóm ngành
xong ô Lĩnh vực không có). Mỗi danh mục cache phải có action xoá cache (khuôn `clearInvestmentScopes`),
và màn danh mục đó gọi nó sau khi thêm / sửa / khoá / mở khoá / xoá thành công.

---

## 2. Chip của select chọn nhiều

Giá trị đã chọn ở select `multiple` (`V2BaseSelect` / `V2BaseSelectInModal`) hiển thị **một khuôn chip duy nhất** trong toàn dự án — trùng với chip tự dựng `.csp-chip` (ô "Loại hình hoạt động khách hàng" ở `CustomerForm`):

| Thuộc tính | Giá trị |
| --- | --- |
| Nền / viền / chữ | `#eff6ff` / `#bfdbfe` / `#1e40af` |
| Bo góc | `5px` (KHÔNG bo tròn dạng pill) |
| Chữ | `11px`, `font-weight: 500`, `line-height: 18px` |
| Padding | `1px 7px` — giữ nguyên ở mọi `size`, size `sm` KHÔNG được ghi đè |
| Hover chip | nền `#dbeafe`, viền `#93c5fd` |
| Nút `×` trên chip | đứng **SAU** chữ, `13px`, `opacity .6`, không khung/không nền; hover `opacity 1` + đỏ `#dc3545` |

Đã set sẵn trong `V2BaseSelect.vue` (style global theo `.v2-select`, `V2BaseSelectInModal` dùng chung class nên ăn theo). Khi thêm size mới hoặc biến thể select: **không khai lại `font-size`/`padding` cho `.select2-selection__choice`**.

---

## 2b. Select chọn NHIỀU mất sạch lựa chọn khi tích cái thứ hai (chốt 2026-08-27)

Triệu chứng: ô chọn-nhiều, tích lỗi/mục thứ nhất thì được, tích tiếp cái thứ hai là **trắng bảng** —
cả chip lẫn giá trị trong `v-model` đều về rỗng. Không có lỗi nào trong bảng điều khiển.

**Nguyên nhân:** `V2BaseSelect` / `V2BaseSelectInModal` mặc định lọc option đã khoá **dựa trên chính
giá trị đang chọn**:

```js
visibleOptions() {
    if (this.keepLockedOptions) return this.options || []
    return filterUnusedLockedOptions(this.options, this.currentValue)   // <-- phụ thuộc currentValue
}
```

Với ô chọn MỘT thì vô hại. Với ô chọn NHIỀU, mỗi lần tích thêm là `currentValue` đổi → `visibleOptions`
tính ra **mảng mới** → `select2Options` mới → select2 dựng lại và **mất lựa chọn đang có**.

**Cách xử lý:** truyền `keep-locked-options` khi danh mục **không thể chứa bản ghi đã khoá** — ví dụ
máy chủ đã lọc `status = 1` trước khi trả về (chỗ chọn mới thì không được phép chọn bản ghi khoá,
xem mục 1). Còn ô ở màn Sửa cần giữ giá trị khoá cũ thì **không** dùng cờ này; phải tìm cách khác.

```vue
<V2BaseSelectInModal
    :key="`err-${row.id}-${(row.options || []).length}`"
    v-model="row.ids"
    :options="row.options || []"
    :extraSettings="{ multiple: true }"
    keep-locked-options
/>
```

Hai điểm đi kèm, thiếu một là hỏng lại:

- **`extraSettings`, KHÔNG phải thuộc tính `multiple` trần.** Component đọc cấu hình từ đây;
  khai `multiple` như attribute thì ô vẫn ở chế độ chọn MỘT, im lặng không báo gì.
- **Options gắn THẲNG vào dòng** (`row.options`), đừng gọi hàm tra cứu trong template: hàm trả mảng
  mới mỗi lần render, y hệt hậu quả trên.

⚠️ **Bẫy khi TEST bằng script:** select2 chọn-nhiều vẫn liệt kê cả option ĐÃ CHỌN, và click lại
chính nó là **bỏ chọn**. Kịch bản click `nth=0` hai lần sẽ tự bỏ đúng thứ vừa chọn rồi báo "mất dữ
liệu" — chọn theo **tên** khác nhau, đừng chọn theo vị trí.

## 2c. Nhãn option NHÂN VIÊN — một khuôn duy nhất (chốt 2026-09-11)

**BẮT BUỘC.** Mọi select chọn nhân viên — form, modal, **bộ lọc**, mọi phân hệ, `V2BaseSelect` /
`V2BaseSelectInModal` lẫn `Select2` cũ — hiển thị đúng một khuôn:

```
Tên nhân viên - Mã phòng - Mã nhân viên
Nguyễn Thị Cần - HN_KD1 - 11010057
```

Thiếu phần nào thì **bỏ phần đó**, không để dấu `-` thừa (`Trần A - NV01`).

### Làm màn mới — 3 quy tắc, không có ngoại lệ

1. **KHÔNG tự ghép chuỗi.** Nhãn luôn sinh bằng `employeeOptionText(employee)` từ
   `utils/employeeOptionText.js`. Cấm mọi biến thể `code + ' - ' + fullname`,
   `fullname + '-' + code`, `code + '_' + fullname`, `text: val.name`, `label: e.fullname`.
2. **Ưu tiên lấy option từ store** — 6 key này đã áp helper sẵn, đọc thẳng là xong, không map lại:
   `allEmployeesOptions` · `employeeOptions` · `employeeInfoOptions` ·
   `activeCompanyEmployeeOptions` · `currentEmployeeCompany` · `allEmployeesData`.
   Luồng Giải pháp thì dùng `utils/assign/employee-options.js`.
3. **Viết API mới trả nhân viên thì PHẢI trả `department_code`** (kèm `fullname` + `code`), để FE
   ghép được. Endpoint nào BE tự dựng sẵn chuỗi label thì gọi helper PHP `employeeOptionLabel($info)`
   (`app/Helper/FormatHelper.php`) — đừng ghép tay trong service/resource.

### Bẫy đã trả giá thật

- **`state.employees[].name` là chuỗi BE ghép sẵn `"MÃ_PHÒNG - Tên"`** — bind thẳng `val.name` ra sai
  khuôn. Helper tự cắt tiền tố này, cứ truyền cả object vào là đúng. (Chính lỗi ở `/assign/meeting`:
  ô "Nhân viên" hiện `HN_KD1 - Nguyễn Thị Cần`, ô "Người cập nhật gần nhất" hiện `11010057 - Nguyễn Thị Cần`.)
- **Đổi `name` mà BE trả cho BẢNG là hỏng bảng** — bảng nhân sự có cột Mã/Phòng riêng. Chỉ đổi phần
  **option của select**; cần nhãn ghép thì thêm field mới (`department_code`, `employee_code`), đừng
  sửa `name`.
- **Ghép nhãn từ dữ liệu nghiệp vụ rời rạc** (PM/Leader/thành viên trong popup duyệt giải pháp) thì
  tra `state.employeeOptions` theo id để lấy nhãn chuẩn, tên BE trả chỉ dùng làm dự phòng.
- Người đã nghỉ việc / không còn trong danh sách: giữ fallback tên cũ do BE trả (`host_name`), đúng
  quy tắc mục 1 — hiện giá trị đang chọn còn hơn để select trống.

### Tự kiểm trước khi bàn giao (cả 2 lệnh phải RỖNG)

```bash
# hrm-client — không còn chỗ nào tự ghép nhãn nhân viên
grep -rnE "(text|label|name): *[a-zA-Z_]+\.(fullname|name)\b|\.code \+ '[-_ ]+' \+|\.fullname \+ '[-_ ]+' \+" \
  --include='*.vue' --include='*.js' pages components utils store | grep -v '{{'

# hrm-api — API trả nhân viên mà thiếu mã phòng
grep -rn "fullname" Modules --include='*.php' | grep -i "select\|=>" | grep -v department_code
```

Lệnh 1 còn dòng nào thì hoặc đổi sang `employeeOptionText`, hoặc xác nhận đó **không phải option
nhân viên** (phòng ban, ngân hàng, dòng bảng) rồi bỏ qua.

---

## 2d. Ô chọn MỘT giá trị qua POPUP — dùng `V2BasePickerInput` (chốt 2026-10-29)

Ô "bấm vào hiện popup để chọn" (khách hàng, phiếu đề nghị, hợp đồng, đối tượng, kế hoạch kiểm kê…)
**bắt buộc** dùng `components/V2BasePickerInput.vue`. KHÔNG tự dựng thêm kiểu nào nữa — trước đây có
3 kiểu song song, mỗi màn tự chép CSS (`V2BaseInput readonly` + `.picker-input` chép ở 22 file,
`<div class="source-select">` ở các màn kho, `<input class="form-control" readonly>` ở màn cũ).

```vue
<V2BasePickerInput
    :value="customerDisplay"                    <!-- chữ hiện trong ô: mã / "mã - tên" -->
    placeholder="Nhấn vào đây để chọn khách hàng"
    :disabled="readonly"                         <!-- màn xem / ô khoá: không mở popup, ẩn icon + × -->
    :invalid="!!fieldError('customer_id')"
    @open="openCustomerModal"                    <!-- tự bật popup ở màn cha -->
    @clear="clearCustomer"                       <!-- bấm × -->
/>
<V2BaseError :message="fieldError('customer_id')" />
```

| Thành phần | Quy ước |
| --- | --- |
| Icon | kính lúp `ri-search-line` **trong** ô, góc phải, 14px (nút × cùng cỡ), màu placeholder `#adb5bd` (user chốt 29/10) |
| Bấm | bấm bất kỳ chỗ nào trong ô (kể cả icon) → `open`. KHÔNG kèm nút icon riêng cạnh ô |
| Nút × | **bật cho mọi ô** (`clearable` mặc định `true`), chỉ hiện khi ô có giá trị; hover chỉ đổi đỏ, không tô nền |
| Khoá | `disabled` = thẻ input disabled thật → ăn màu khoá chung (mục 3); placeholder tự ẩn |
| Tooltip | mặc định là chính chữ trong ô (ô hẹp, chữ dài cắt "…") |

⚠️ **Handler `clear` là phần dễ sai nhất — component chỉ phát sự kiện, KHÔNG tự xoá gì.** Màn cha
phải dọn ĐỦ những gì hàm chọn đã điền: đọc hàm chọn (vd `onCustomerSelected`, `loadSource`) rồi đưa
từng field về giá trị lúc mới mở form, gồm:
- danh sách phụ đã nạp theo lựa chọn (liên hệ, địa chỉ, thiết bị…)
- **dòng chi tiết kéo xuống** từ phiếu nguồn (chọn phiếu đề nghị → kéo chi tiết; bỏ chọn → bảng về như chưa chọn)
- **ô phụ thuộc phía sau** (bỏ đối tượng → bỏ luôn hợp đồng / đề nghị xuất của dòng đó)
- lỗi BE đang treo của trường đó

Có hàm reset sẵn (`clearSource`, `resetEquipment`…) thì gọi lại, đừng viết bản thứ 2.
Trường hợp nghiệp vụ không cho bỏ chọn → `:disabled` hoặc `:clearable="false"` và **ghi lý do cạnh dòng code**.

- Ô chọn **NHIỀU** dạng chip → `V2BasePickerField` (component khác, giữ nguyên).
- Ô chọn địa điểm Google Map ở Giao việc / Chấm công (màn cũ) chưa chuyển — không lấy làm khuôn.
- Đừng thêm `readonly` + `@click` vào `V2BaseInput` để tự chế lại ô chọn; đừng dùng `disabled` cho ô
  còn được chọn (trình duyệt nuốt sự kiện bấm → popup không mở).

---

## 3. Ô nhập liệu bị KHOÁ (disabled / readonly) — một kiểu duy nhất

| Thuộc tính | Giá trị |
| --- | --- |
| Nền | `#f1f5f9` |
| Chữ | `#475569` (đọc rõ — màn chi tiết là nơi user ĐỌC dữ liệu) |
| Viền | `#e2e8f0` |
| Con trỏ | `not-allowed` |
| `opacity` | **1** — KHÔNG làm mờ |

**Ô nào disabled cũng phải ra nền khoá — ở MỌI màn, mọi đường vào (user chốt 31/10/2026).** Rule chung đặt **TOÀN CỤC** ở
`assets/scss/default.scss` (nạp mọi trang qua `app.scss`), selector có tiền tố `body`, phủ đủ: `.v2-input:disabled`,
`.v2-currency-input:disabled`, `.v2-textarea:disabled`, `input/textarea/select.form-control:disabled`, `.mx-input:disabled`
(datepicker), `.v2-code-input.is-disabled`, `.csp-control.is-disabled` (ô chip tự dựng),
`.select2-container--disabled .select2-selection`. Bản cũ trong `assets/scss/v2-styles.scss` vẫn giữ (cùng giá trị) — sửa màu thì
sửa **cả 2 chỗ**.

⚠️ **Vì sao phải toàn cục** (lỗi thật 31/10, màn Phiếu xuất hàng ĐCKK): rule trong `v2-styles.scss` nằm lồng dưới `.v2-styles` và
file đó chỉ nạp khi trang/component **có import nó**. Form dùng chung Thêm / Sửa / Chi tiết không import, chỉ `index.vue` import ⇒
đi từ danh sách bấm "Tạo mới" thì đúng (local), **mở thẳng link `/create`** thì ô Kho / Thủ kho ra **nền trắng** như ô nhập được
(cổng dev). Local gần như không bao giờ tái hiện vì dev hay đi từ danh sách vào — kiểm bằng cách mở link ở **tab mới, trình duyệt
sạch**. Những rule KHÁC của `v2-styles` (vd `.v2-linked-field` — ô link chứng từ trong form readonly) vẫn chỉ ăn khi có import ⇒
form dùng chung vẫn phải tự `@import '@/assets/scss/v2-styles.scss';` trong `<style scoped>` (checklist skill `erp-to-hrm-screen`
mục grep `v2-styles.scss`).

**Khi viết component mới có trạng thái khoá: KHÔNG tự đặt màu nền/chữ riêng** — chỉ khai `cursor`. Trước khi chuẩn hoá, mỗi component tự đặt một kiểu (input để trắng, textarea/datepicker `#f1f5f7`, select2 `#f1f5f9` + `opacity .6`, ô chip `#e9ecef`) → 5 kiểu khác nhau trên cùng một form.

⚠️ 2 bẫy đã trả giá:

- **`opacity` làm hỏng khả năng đọc** ở màn chi tiết, và chip trong ô bị chồng màu. Dùng màu chữ nhạt thay cho `opacity`.
- **Selector nặng ký đè rule chung**: `V2BaseSelect` có `div.v2-select .select2-container.select2-container--default .select2-selection--multiple { background: #fff !important }` — đặc hiệu hơn rule chung nên ô select nhiều lựa chọn khi khoá vẫn trắng. Phải thêm `:not(.select2-container--disabled)` vào selector đó. Khi thấy 1 ô "không chịu đổi màu", tìm rule đè bằng cách duyệt `document.styleSheets` và lọc `el.matches(r.selectorText)`.

**Chip bên trong ô bị khoá cũng chuyển XÁM**, dùng chung cho cả chip của select2 (`.select2-selection__choice`) lẫn chip tự dựng (`.csp-chip`):

| Thuộc tính | Giá trị |
| --- | --- |
| Nền | `#e2e8f0` — **đậm hơn nền ô** (`#f1f5f9`) để chip không chìm thành một khối xám |
| Chữ | `#475569` |
| Viền | `#cbd5e1` |
| Nút `×` | ẩn (`display: none`) |

⚠️ **Ô tự dựng bằng `<div>` (không phải thẻ input) phải TỰ CHẶN thao tác khi khoá.** CSS `cursor: not-allowed` chỉ đổi con trỏ; `<div>` không có thuộc tính `disabled` của trình duyệt nên handler vẫn chạy — bấm vào ô khoá vẫn mở dropdown chọn. Chặn ngay đầu handler:

```js
toggleDropdown() {
    if (this.readonly) return   // hoặc this.disabled
    …
}
```
Nhớ chặn ở **mọi** handler: mở dropdown, xoá chip, chọn item, xoá tất cả.

⚠️ Phải phủ cả **thẻ con bên trong chip** (`.csp-chip *`, `.select2-selection__choice *`): chip dạng "Loại hình : Lĩnh vực" có `.csp-chip-group` tô xanh `#2563eb` riêng — không phủ thì nền chip đã xám mà chữ vẫn xanh.

---

## 4. Trạng thái focus của ô nhập liệu

Ô nhập / select / textarea khi được click vào **KHÔNG đổi màu viền sang xanh** (xanh lá thương hiệu hay xanh dương mặc định Bootstrap) và **không có quầng sáng** — chỉ đậm viền xám lên `#94a3b8`.

Đã xử lý sẵn ở 2 tầng, màn mới không phải khai gì:

- 10 component base: `V2BaseInput`, `V2BaseTextarea`, `V2BaseCodeInput`, `V2BaseDatePicker`, `V2BaseSelect`, `V2BaseSelectInModal`, `V2BaseFilterPanel`, `V2BaseSmartFilterPanel`, `SearchPicker`, `MultiSearchPicker`
- `assets/scss/v2-styles.scss`: rule chung `.form-control:focus, input:focus, select:focus, textarea:focus` — bắt cả input dùng `.form-control` thuần

Khi viết component mới có ô nhập: **cấm** đặt `border-color: #16a34a` / `box-shadow: rgba(22, 163, 74, …)` trong khối `:focus`.

**Nút xóa (×) trong ô lọc/select:** hover **không tô nền** (`background: transparent`), chỉ đổi ký tự × sang đỏ `#dc2626`. Không dùng nền `#fee2e2` hay bất kỳ nền nào. Đã sửa sẵn trong `V2BaseSelect` + `V2BaseSelectInModal`.

---

## 4b. Ô nhập CHỈ CHO SỐ (số lượng / tiền) — CHẶN THẲNG bằng helper chung (user chốt 06/10/2026)

QA báo lặp lại ở nhiều màn (#11192, #11215, #11255, #11373, #11377): ô số lượng phải **chặn thẳng**
chữ, ký tự đặc biệt, số âm — không chỉ báo đỏ. Cách duy nhất được dùng là helper
**`utils/number-input.js` → `sanitizeNumberEvent`**:

```vue
<V2BaseInput :value="row.qty" @input.native="row.qty = sanitizeNumberEvent($event, { integerOnly: true })" />
<V2BaseInput :value="row.price" @input.native="row.price = sanitizeNumberEvent($event, { decimals: 2 })" />
```

- BẮT BUỘC `:value` + `@input.native`, **KHÔNG `v-model`** (lý do ở mục dưới: chuỗi lọc trùng state cũ
  thì Vue không patch DOM, rác vẫn nằm trong ô). Helper tự ghi đè `event.target.value`.
- **KHÔNG truyền `max` để cắt trần** cho ô có giới hạn nghiệp vụ: vượt trần thì **báo đỏ** để user tự
  sửa (rule `max_value`/`max_value_decimal` của vee-validate + chặn ở `save()`), không tự kéo về trần/sàn.
- Vẫn gắn `v-validate` với rule có sẵn (`positive_integer`, `integer`, `number_only`… trong
  `plugins/vee-validate.js`) + `V2BaseError` cho phần khoảng giá trị / bắt buộc; ô trong bảng và bẫy
  `validateAll()` bỏ qua ô đó: `form-validate` mục 3c.
- Rule ĐỊNH DẠNG phải chặn cả ở nút **Lưu nháp** và có **rule tương ứng ở BE** — `form-validate` mục 1.
- KHÔNG tự viết guard `@keypress` / `@paste` hay lọc chuỗi riêng — dùng helper trên.

### Vì sao đừng tự lọc ký tự trong `@input` (thay vì dùng helper)

Cách hay bị viết đầu tiên là lọc rồi ghi ngược lại:

```js
// KHÔNG dùng: dữ liệu sạch nhưng MÀN HÌNH vẫn hiện chữ
setDays(row, value) { this.$set(row, 'time_to_has', String(value).replace(/\D/g, '')) }
```

`V2BaseInput` render `:value="currentValue"`. Gõ `1` rồi `a` thì chuỗi lọc ra vẫn là `"1"` — **prop
không đổi → Vue không render lại → ký tự `a` vẫn nằm nguyên trên ô**. Người dùng nhìn vào chỉ thấy
"vẫn nhập được chữ, chưa validate gì cả" (Redmine #11240). `$forceUpdate()` ở cha cũng không cứu:
con chỉ render lại khi prop đổi.

Bẫy phụ khiến dễ báo nhầm "đã fix": **gán/dán cả chuỗi một lần thì lại đúng** (`abc123` → `123`, vì
giá trị đổi từ `""` sang `"123"` nên Vue có patch). Chỉ **gõ tuần tự từng ký tự** mới lộ:

```js
await page.locator('input[...]').pressSequentially('1abc2')   // Playwright, slowly: true
```

`sanitizeNumberEvent` xử lý đúng bẫy này (ghi đè trực tiếp `event.target.value`), nên chỉ cần dùng
helper — đừng tự viết lại, và vẫn phải kèm rule ở BE.

---

## 4c. Ô Ghi chú / Diễn giải — `V2BaseTextarea` cao 1 dòng (chốt #12483, 08/12/2026)

Áp **mọi phân hệ**, mọi màn mới / màn port ERP (form Thêm / Sửa / Chi tiết, popup nhập liệu).

**3 quy tắc:**
1. Ô **Ghi chú / Diễn giải** (cả Lý do, Mô tả ngắn… — trường text tự do) trong FORM **luôn là `V2BaseTextarea`**,
   KHÔNG dùng `V2BaseInput`. Màn Chi tiết cũng vậy, chỉ thêm `disabled`.
2. Cao **đúng 1 dòng**, bằng ô input bên cạnh — **gốc `V2BaseTextarea` đã tự lo** (xs/sm 32px, md 38px,
   lg 43px). Màn KHÔNG khai `:rows`, KHÔNG `style="min-height: …"`, KHÔNG tự viết CSS height kiểu khuôn
   `.pt-note` cũ. Người dùng tự kéo góc để giãn khi cần.
3. **Chiều rộng giữ theo bố cục của form** (col-md-3/4/8/12… như các ô khác) — task chỉ đổi chiều cao.

```html
<div class="col-md-4 mb-2">
    <V2BaseLabel>Ghi chú</V2BaseLabel>
    <V2BaseTextarea v-model="form.note" :disabled="isShow" :placeholder="isShow ? '' : 'Nhập ghi chú'" />
</div>
```

**Ngoại lệ:**
- Ô ghi chú **trong ô của bảng chi tiết** (dòng hàng hoá, dòng chi phí, dòng hạch toán…) → **giữ `V2BaseInput`**.
- Ô soạn CẢ văn bản (biên bản, nội dung tài liệu dài) cần cao sẵn → opt-out ở style scoped của màn, ghi lý do:
  `.v2-textarea.aip-plain { height: auto; min-height: 0; }` + `:rows="20"` (khuôn `AiPartViewer.vue`).
- Textarea thô `<textarea class="form-control">` ở màn cũ (training…) không đổi component thì đặt `rows="1"`.

**Bẫy đã trả giá:**
- `b-form-textarea` ép tối thiểu `rows="2"` → `:rows="1"` ở màn **vô tác dụng**; Bootstrap còn có
  `textarea.form-control { height: auto }` (0,1,1) → gốc phải dùng selector 2 class `.v2-textarea.v2-textarea--sm`.
  Đừng hạ về 1 class.
- Đổi `V2BaseInput` → `V2BaseTextarea`: `V2BaseTextarea` **không chuyển tiếp listener native** (`@blur`, `@keyup.enter`…)
  như V2BaseInput, và không có slot `#prefix/#suffix` → ô có mấy thứ đó phải xử lý riêng. File khai `components: {}`
  cục bộ thì nhớ import + đăng ký `V2BaseTextarea`.
- Trong `V2BaseFloatingField` vẫn dùng được: viền/nền theo `.ff`, chiều cao cùng 32px.

**Tự kiểm** (lệnh 1: chỉ được còn ô nằm trong bảng chi tiết — 24 chỗ lúc chốt 08/12; lệnh 2: phải RỖNG; tag viết nhiều dòng thì grep không bắt, dùng script `new-screens-sweep`):
```bash
# ô ghi chú/diễn giải trong form còn dùng V2BaseInput (lọc tay bỏ dòng nằm trong <td>/#cell-)
grep -rnE '<V2BaseInput[^>]*(v-model|:value)="[^"]*(note|description|explain|remark)' pages components
# màn tự ép chiều cao textarea
grep -rnE '<V2BaseTextarea[^>]*style="[^"]*min-height' pages components
```

---

## 5. FE mới + BE cũ — luôn có đường lùi

Trên môi trường thật, FE và BE **không phải lúc nào cũng deploy cùng lúc**. Code FE dùng trường/endpoint mới phải chạy được cả khi BE chưa cập nhật, nếu không màn sẽ "trống trơn" mà không có lỗi nào hiện ra.

2 chỗ hay dính nhất:

- **Trường mới trong dữ liệu**: đừng để logic chỉ dựa vào 1 trường mới. Dùng chuỗi lùi dần, vd khoá nhận diện người thực hiện: `actor_id` → `actor_code` → `actor_name`; hiển thị: `actor_dept_code` → `actor_code` → chỉ tên.
- **Endpoint mới**: `catch` rồi **fallback về cách tính cũ**, đừng để mảng rỗng. Và fallback đó **không được dùng trường mới** — nếu không thì fallback cũng chết theo.

```js
performerKey(log) {
    if (log.actor_id) return String(log.actor_id)      // BE mới
    return String(log.actor_code || log.actor_name || '')  // BE cũ vẫn lọc được
},
```

Với mục 1 ở trên: BE chưa có `include_ids` thì tham số thừa bị bỏ qua, FE không vỡ — nhưng option khoá vẫn mất. Đây là lý do BE phải đi trước hoặc deploy cùng lượt.

Verify bằng cách **giả lập BE cũ ngay trên trình duyệt**: xoá trường mới khỏi dữ liệu rồi kiểm tra màn còn chạy không.

```js
vm.items = vm.items.map(({ actor_id, actor_dept_code, ...rest }) => rest)
vm.options = { actions: [], performers: [] }   // giả lập endpoint mới chưa có
```

---

## Tự kiểm trước khi báo xong

- [ ] Select danh mục ở màn Sửa: khoá danh mục đang được chọn → mở lại màn, giá trị **vẫn hiện đúng tên gốc**, lưu lại không mất dữ liệu
- [ ] Mở dropdown: option đã khoá có `🔒 ` đứng trước tên; chip/giá trị đã chọn **không** dính emoji
- [ ] Đã gọi lại API danh mục **sau khi** có dữ liệu bản ghi (không chỉ ở `mounted`)
- [ ] Select đi qua wrapper tự khai `templateResult` → đã tự gắn `LOCKED_OPTION_PREFIX`
- [ ] Ô disabled: nền `#f1f5f9`, chữ `#475569`, không `opacity`, không bấm được (kể cả ô dựng bằng `<div>`)
- [ ] Kiểm ô disabled bằng cách **mở thẳng link màn Thêm / Sửa / Chi tiết ở tab mới** (không đi từ danh sách) — đi từ danh sách
      thì CSS của danh sách đã nạp sẵn, che lỗi thiếu import (mục 3)
- [ ] Focus ô nhập: không viền xanh, không quầng sáng
- [ ] Select chọn 1: có dấu `×` xoá nhanh (mục 1b) — chỉ ô Trạng thái / ô lọc bắt buộc của báo cáo mới được tắt, và phải ghi lý do cạnh dòng code
- [ ] **Select chọn nhân viên: nhãn đúng khuôn `Tên - Mã phòng - Mã NV`** (mục 2c) — không màn nào tự
      ghép chuỗi, API mới trả nhân viên có `department_code`
- [ ] Ô chọn qua popup: dùng `V2BasePickerInput` (mục 2d), có icon kính lúp + ×; bấm × → form về
      như lúc chưa chọn (dòng chi tiết kéo theo + ô phụ thuộc đã dọn); màn xem không mở được popup
- [ ] Ô Ghi chú / Diễn giải trong form: `V2BaseTextarea`, cao 1 dòng bằng ô bên cạnh, không khai `:rows`/min-height,
      độ rộng theo bố cục form; ô trong bảng chi tiết giữ `V2BaseInput` (mục 4c)
- [ ] Ô "chỉ cho số": gõ tuần tự `1abc-2` → ô chỉ còn `12` (chặn thẳng bằng `sanitizeNumberEvent`);
      vượt trần → lỗi đỏ, giá trị KHÔNG bị tự kéo về; gọi thẳng API với giá trị chữ thì BE trả 422
      (mục 4b + `form-validate` mục 1, 3c)

## Select chọn NHIỀU có tới 2 ô tìm — phải focus ô TRONG DROPDOWN

Select2 khi `multiple: true` vốn chỉ có ô gõ **inline** nằm lẫn trong khung tag. Dự án bật thêm ô
tìm trong dropdown cho giống select chọn 1 (`utils/select2DropdownSearch.js` + class
`v2-select--dropdown-search`), nên lúc mở dropdown trong DOM **tồn tại đồng thời 2 ô** cùng class
`select2-search__field`.

Ô inline đứng TRƯỚC trong DOM ⇒ `document.querySelector('.select2-container--open .select2-search__field')`
luôn vớ phải nó. Hậu quả (Redmine #11170 mục 4, phát hiện lại 2026-08-22 ở cột "Nguyên nhân" màn
Sửa phiếu xử lý yêu cầu): người dùng thấy con trỏ nhấp nháy ở ô tìm trong dropdown nhưng gõ thì chữ
chạy vào ô inline — nhìn như "chưa sửa".

`utils/select2-focus-search.js` đã xử lý: **tìm ô trong dropdown trước, không có mới lấy ô inline**.
Nơi gọi (`v-select2-focus`, `V2BaseSelect`, `V2BaseSelectInModal`, `V2BaseSelectRemote`) KHÔNG cần
truyền selector nữa.

Tự kiểm — mở dropdown rồi chạy trong Console, phải ra `true`:

```js
document.activeElement === document.querySelector('.select2-dropdown .select2-search__field')
```
