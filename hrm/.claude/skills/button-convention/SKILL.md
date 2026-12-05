# Skill: Button Convention

Chuẩn hoá quy tắc sử dụng V2BaseButton và V2BaseIconButton trong toàn bộ project.
Áp dụng ở mọi ngữ cảnh: toolbar danh sách, form page, table action, modal footer, v.v.

---

## 1. Nguyên tắc chung

- **Mọi V2BaseButton đều PHẢI có icon** qua slot `#prefix` (trừ trường hợp nút chỉ có icon không có text — dùng `V2BaseIconButton`)
- **Luôn khai báo `size`** — mặc định dùng `size="sm"`
- **KHÔNG dùng `type="primary"`** — dùng prop `primary` trực tiếp (tương tự `secondary`, `tertiary`)
- Icon dùng **Remix Icon** (`ri-*`) là chính, `Font Awesome` (`fas fa-*`) chỉ dùng khi Remix Icon không có icon phù hợp

---

## 2. Bảng variant theo nhóm hành động

| Nhóm hành động | Variant | Mô tả |
|----------------|---------|--------|
| **Action chính** | `primary` | Hành động chính của màn hình — Thêm mới, Lưu, Xác nhận, Duyệt, Chọn, In |
| **Action phụ** | `secondary` | Hành động bổ trợ — Lưu và tiếp tục, Xuất file, Import, Cấu hình cột, Gửi thử. Màu phân biệt theo `status`, xem mục 2b |
| **Thoát / Huỷ** | `tertiary` | Đóng, Huỷ, Quay lại, Đóng modal |
| **Reset / Phụ trợ** | `tertiary` | Nhập lại, Làm mới, Xoá trắng, Xem thêm |
| **Nguy hiểm** | `primary` + `status="danger"` | Xoá, Từ chối, Huỷ duyệt |
| **Hành động nhẹ (trang)** | `light` | CHỈ dùng cho nút phụ ngoài page (Quay lại trang trước, Xem log) — **KHÔNG dùng trong modal footer** |

**Quy tắc xác định variant cho hành động mới:**
1. Hành động đó là mục đích chính của màn hình? → `primary`
2. Hành động bổ trợ, không bắt buộc? → `secondary`
3. Hành động đóng/thoát/huỷ? → `tertiary`
4. Hành động nguy hiểm, không thể hoàn tác? → `primary` + `status="danger"`
5. Nút phụ nhẹ ngoài page (không phải trong modal)? → `light`

---

## 2b. Màu (`status`) — phân biệt các nút cùng variant

`variant` quyết định **độ nổi**, `status` quyết định **màu**. Cả nhóm nút phụ mà để chung một màu trắng thì user phải đọc chữ mới phân biệt được — nhất là nhóm Import/Xuất file đứng cạnh nhau.

`status` khả dụng: `info` (mặc định) · `success` (xanh lá) · `warning` (cam) · `danger` (đỏ).

### Nhóm Import / Xuất file

| Nút | Khai báo | Màu |
| --- | --- | --- |
| **Import Excel** | `secondary status="warning"` | **cam** |
| **Xuất CSV / Xuất Excel / Xuất PDF** | `secondary status="success"` | **xanh lá** — cả nhóm CÙNG một màu |

Nguyên tắc: phân biệt theo **bản chất thao tác**, không theo định dạng file.

- **Import** ghi dữ liệu vào hệ thống → tách hẳn tông (cam).
- **Nhóm Xuất** chỉ đọc dữ liệu ra, cùng bản chất → **cùng màu**, phân biệt bằng chữ + icon riêng của từng định dạng (`ri-file-text-line` / `ri-file-excel-2-line` / `ri-file-pdf-line`).

📄 Bảng tra nhanh dạng Excel (màu · icon · text · thứ tự): `.plans/gop-db/list-page-action-column/quy-tac-mau-button.xlsx`

⚠️ Đừng tô mỗi nút xuất một màu theo thương hiệu file (Excel xanh, PDF đỏ): 3 nút cùng làm một việc mà 3 màu thì đọc như 3 mức độ nguy hiểm khác nhau, và đỏ ở đây đá vào quy ước "đỏ = phá huỷ dữ liệu".

### Các nhóm còn lại

| Hành động | Khai báo |
| --- | --- |
| Tạo mới · Lưu | `primary` (teal `#1abc9c`) |
| **Lưu nháp** | `secondary` (nền trắng viền) + icon `ri-save-3-line` — khớp nút `submit_and_draft` của `V2Footer` và mục 5 bên dưới. (Bảng này từng ghi "Lưu nháp = primary" — SAI, đã sửa 06/10/2026; đếm code: 40 chỗ secondary / 2 chỗ primary.) |
| **Duyệt · Gửi duyệt · Hoàn thành · Kích hoạt** | `primary` (teal `#1abc9c`) — **KHÔNG thêm `status`** |
| **Khóa** · Cảnh báo | `primary status="warning"` |
| **Mở khóa** · Khôi phục · Kích hoạt lại | `primary status="success"` |
| Xóa · Từ chối · Hủy duyệt · Mở khóa dữ liệu đã chốt | `primary status="danger"` |
| In · Cấu hình cột · Làm mới · Xem thêm | `secondary` / `tertiary` (info) |
| Đóng · Hủy · Quay lại | `tertiary` (info) |

📌 **Nhóm Duyệt dùng teal `#1abc9c`, không dùng xanh lá `#16a34a`** (user chốt 2026-08-20).
`primary` không kèm `status` cho ra đúng `#1abc9c` (`components/V2BaseButton.vue` — `.v2-btn--primary`),
còn `status="success"` là `#16a34a`. Chọn teal vì đây đã là màu nút **Duyệt / Lưu và duyệt / Trưởng
phòng duyệt / BGĐ duyệt** mặc định của `components/V2Footer.vue` — component dùng chung mà hầu hết
màn chi tiết đang dùng — nên để nhóm Duyệt cùng teal thì cả hệ thống mới nhất quán.
**Gửi duyệt** trước đây xếp nhóm `warning` (cam), nay chuyển về cùng nhóm này: gửi duyệt là bước
tiến của luồng nghiệp vụ, không phải cảnh báo. Cam giờ chỉ còn dành cho **Khóa · Cảnh báo**.

⚠️ **Không dùng `danger` cho thao tác vô hại** (xóa điều kiện lọc, đóng popup) — đỏ chỉ dành cho việc phá huỷ/không hoàn tác được, dùng tràn lan là mất tác dụng cảnh báo.

⚠️ **Nút đổi trạng thái phải ĐỔI MÀU theo trạng thái**, không để cứng một màu:

```vue
<!-- Khóa: cam (hạn chế) · Mở khóa: xanh lá (cho hoạt động lại) -->
<V2BaseButton primary :status="isActive ? 'warning' : 'success'" @click="toggleLock">
```

Để cứng `status="danger"` cho cả 2 chiều là sai — "Mở khóa" là hành động **khôi phục**, tô đỏ khiến user tưởng sắp phá huỷ dữ liệu. Trong cột hành động của bảng (`V2BaseIconButton` chỉ có `danger` boolean) thì **không set `danger`** cho Khóa/Mở khóa — để trung tính, giữ đỏ riêng cho Xóa.

---

## 3. Bảng icon theo hành động

| Hành động | Icon | Ghi chú |
|-----------|------|---------|
| Tạo mới | `ri-add-line` | |
| Lưu | `ri-save-3-line` | |
| Lưu và tiếp tục | `ri-save-3-line` | Cùng icon với Lưu |
| Sửa | `ri-edit-line` | |
| Xóa | `ri-delete-bin-line` | |
| Đóng / Hủy / Quay lại | `fas fa-arrow-left` | |
| Xác nhận / Duyệt | `ri-check-line` | Cả "Lưu và duyệt" |
| Từ chối | `ri-close-circle-line` | |
| Hủy duyệt | `ri-arrow-go-back-line` | Màu đỏ nhóm nguy hiểm (mục 2). User chốt 15/10/2026 (#11694), khớp màn Hợp đồng dịch vụ |
| Xuất file (chung, chỉ 1 nút) | `ri-download-line` | |
| Xuất Excel | `ri-file-excel-2-line` | Khi màn có NHIỀU nút xuất, mỗi định dạng 1 icon riêng để phân biệt |
| Xuất CSV | `ri-file-text-line` | |
| Xuất PDF | `ri-file-pdf-line` | |
| Import Excel | `ri-upload-line` | Text phải nói rõ import cái gì, không để trống nghĩa là "Import" |
| In / Print | `ri-printer-line` | |
| Tìm kiếm | `ri-search-line` | |
| Làm mới | `ri-refresh-line` | |
| Xóa trắng / Reset | `ri-eraser-line` | |
| Gửi / Submit | `ri-send-plane-line` | |
| Cấu hình / Cài đặt | `ri-settings-3-line` | Chỉ dùng cho cấu hình/thiết lập thật, không dùng cho "Quản lý" |
| Quản lý (hồ sơ con của bản ghi) | `ri-folder-user-line` | VD: quản lý người liên hệ / TK ngân hàng của KH |
| Xem chi tiết | `ri-eye-line` | |
| Lịch sử | `ri-history-line` | |
| Khóa | `ri-lock-line` | |
| Mở khóa | `ri-lock-unlock-line` | |
| Hành động khác (menu ⋮) | `ri-more-2-fill` | 3 chấm DỌC, không dùng `ri-more-fill` |
| Cấu hình cột hiển thị | `ri-layout-column-line` | Khác `ri-settings-3-line` (cấu hình/cài đặt chung) |
| Nhân bản | `ri-file-copy-line` | |
| Gộp / Merge | `ri-merge-cells-horizontal` | |
| Chọn | `ri-checkbox-circle-line` | |
| Thêm nhân sự | `ri-user-add-line` | |

**Nếu hành động không có trong bảng:** chọn icon Remix Icon phù hợp nhất với ngữ nghĩa hành động. Tra cứu tại https://remixicon.com.

---

## 4. Chuẩn text trên nút

Hai hành động giống nhau ở 2 màn khác nhau PHẢI dùng **cùng một chữ**. Dưới đây là chữ chuẩn; cột "Không dùng" là các biến thể đang tồn tại trong code và phải sửa dần khi đụng vào màn.

### 4.1. Quy tắc chữ

- **Bỏ dấu kiểu mới**: `Xóa`, `Hủy`, `Khóa` — KHÔNG viết `Xoá`, `Huỷ`, `Khoá`.
- Viết hoa **chữ đầu**, phần còn lại viết thường: `Lưu và tiếp tục` (không phải `Lưu Và Tiếp Tục`).
- Không dùng ký hiệu thay từ: viết `và`, không viết `&`.
- Không dấu chấm cuối, không viết tắt tiếng Anh nếu đã có từ tiếng Việt phổ biến.
- **Tối đa 3 từ.** Dài hơn thì rút gọn, phần giải thích đưa vào `title` (tooltip).
- Nút chỉ có icon (`V2BaseIconButton`): `title` phải đúng bằng chữ chuẩn trong bảng dưới.
- **Nêu rõ đối tượng khi chữ trần gây mơ hồ**: `Import Excel` chứ không phải `Import`; `Tải file mẫu` chứ không phải `Tải xuống`. Ngược lại, khi ngữ cảnh đã rõ (đang ở màn danh sách khách hàng) thì dùng `Tạo mới`, không viết `Tạo khách hàng mới` — trừ khi 1 màn có nhiều loại "tạo".

### 4.2. Bảng text chuẩn

| Hành động | Text chuẩn | KHÔNG dùng |
|-----------|-----------|------------|
| Tạo bản ghi mới | **Tạo mới** | Thêm mới, Thêm, Tạo, Add |
| Thêm 1 dòng vào bảng trong form | **Thêm dòng** | Thêm mới dòng, Thêm hàng, Thêm bản ghi |
| Lưu | **Lưu** | Lưu lại, Cập nhật, Ghi lại, Save |
| Lưu nháp | **Lưu nháp** | Lưu tạm, Lưu bản nháp |
| Lưu rồi ở lại tạo tiếp | **Lưu và tiếp tục** | Lưu & Tiếp tục, Lưu và thêm mới |
| Sửa bản ghi | **Sửa** | Chỉnh sửa, Cập nhật, Edit |
| Xóa bản ghi | **Xóa** | Xoá, Xóa bỏ, Delete |
| Khóa / Mở khóa | **Khóa** / **Mở khóa** | Khoá, Mở khoá, Ngừng hoạt động, Kích hoạt |
| Mở màn chi tiết | *(không có nút)* | Xem, Xem chi tiết, Chi tiết — tên bản ghi ở cột đầu là link (xem skill `list-page`) |
| Lịch sử thay đổi | **Lịch sử** | Xem lịch sử, Nhật ký, Log |
| Nhân bản bản ghi | **Nhân bản** | Sao chép, Tạo bản sao, Copy |
| Duyệt / Từ chối | **Duyệt** / **Từ chối** | Phê duyệt, Chấp nhận, Không duyệt |
| Gửi đi để duyệt | **Gửi duyệt** | Trình duyệt, Trình ký, Gửi phê duyệt |
| Xác nhận trong modal | **Xác nhận** | Đồng ý, OK, Chấp nhận |
| Hủy trong modal | **Hủy** | Huỷ, Hủy bỏ, Cancel |
| Đóng modal | **Đóng** | Thoát, Close, Bỏ qua |
| Quay lại trang trước | **Quay lại** | Trở về, Quay về, Thoát |
| Tìm kiếm | **Tìm kiếm** | Tìm, Lọc, Search |
| Xóa điều kiện lọc, tải lại danh sách | **Làm mới** | Nhập lại, Đặt lại, Reset, Xóa lọc, Bỏ lọc |
| Import từ Excel | **Import Excel** | Import, Nhập Excel, Nhập file, Tải lên |
| Tải file mẫu import | **Tải file mẫu** | Tải mẫu, File mẫu, Download template |
| Xuất file | **Xuất Excel** / **Xuất CSV** / **Xuất PDF** | Export, Xuất file, Xuất dữ liệu, Tải xuống |
| In cả danh sách | **In danh sách** | In, In báo cáo, Print |
| In 1 bản ghi | **In** | In phiếu, In chi tiết |
| Cấu hình cột hiển thị (icon-only) | `title="Cấu hình cột hiển thị"` | Cấu hình, Cài đặt cột, Tùy chỉnh cột |
| Menu hành động còn lại (icon-only) | `title="Hành động khác"` | Thêm, Khác, More |

**Hành động không có trong bảng:** đặt chữ theo công thức `<động từ> + <đối tượng nếu cần>`, tra lại bảng này xem đã có hành động tương đương chưa rồi mới đặt tên mới — tuyệt đối không sinh biến thể mới cho hành động đã có chữ chuẩn.

---

## 5. Thứ tự hiển thị button

> **#12477 (05/12/2026) — 1 thứ tự chuẩn cho MỌI nhóm nút**: footer form, thanh nút màn chi tiết,
> footer popup, toolbar danh sách. Trong cùng 1 hạng giữ thứ tự nghiệp vụ.

| Hạng | Nhóm | Ví dụ |
|------|------|-------|
| 0 | Lưu nháp (secondary) — nếu có, **luôn đứng đầu**. Nút "Lưu" secondary đi kèm "Lưu và gửi/duyệt" chính là lưu nháp | Lưu nháp |
| 1 | Action chính (primary) | Lưu, Lưu và gửi duyệt, Xác nhận, Duyệt, Gửi duyệt, Sửa, Tạo mới |
| 2 | Action phụ (secondary / light) | Lưu & Tiếp tục, In, Xuất file, Import, Lịch sử |
| 3 | Nguy hiểm (`status="danger"`) | Xoá, Từ chối, Không duyệt, Hủy phiếu, Hủy duyệt |
| 4 | Reset / Phụ trợ (tertiary) | Làm mới, Nhập lại |
| 5 | Thoát (tertiary) | Đóng, Hủy (đóng popup), Quay lại — **luôn cuối cùng** |

- Popup kiểu cũ "Hủy | Lưu" là SAI → "Lưu | Hủy".
- Toolbar danh sách: Tạo mới (1) → Import / Xuất Excel / Cấu hình cột (2) → Quay lại / Xem log (5).
  Nút bật bộ lọc / Tìm kiếm thuộc hàng lọc, không tính vào thứ tự này.

### Màn dùng `V2Footer` — đặt nút riêng vào ĐÚNG slot

V2Footer xếp: Lưu nháp → nút chính có sẵn → **`#custom-actions`** → Lưu và tiếp tục / Lịch sử có sẵn →
**`#danger-actions`** → Không duyệt / Xóa / Hủy có sẵn → **`#reset-actions`** → Quay lại.

```vue
<V2Footer :menu="menu" ...>
    <template #custom-actions><!-- CHỈ nút hạng 0/1/2: Duyệt, Gửi duyệt, In, Xuất Excel --></template>
    <template #danger-actions><!-- Từ chối, Xóa, Hủy phiếu --></template>
    <template #reset-actions><!-- Làm mới (hiếm) --></template>
</V2Footer>
```
**CẤM** để nút `status="danger"` trong `#custom-actions` (sẽ đứng trước Lịch sử / Lưu và tiếp tục).

### Tự kiểm

Script kiểm kê (xếp hạng từng nút, báo nhóm nút anh em lệch thứ tự + slot custom-actions chứa nút nguy hiểm):
`python -X utf8 btn_order.py --list` chạy trong hrm-client — bản lưu trong `.plans/gop-db/12477-dong-bo-thu-tu-nut/btn_order.py`.
Có báo động giả (nút trong `v-for`, nút bật bộ lọc, 2 cụm trái/phải có chủ đích) — đọc rồi bỏ qua.

### Trong table (action column)

- Dùng `V2BaseIconButton` (chỉ icon, không text) — chi tiết đầy đủ ở skill `list-page` mục "Cột Hành động"
- **KHÔNG còn nút Xem**: tên bản ghi ở cột đầu là link vào màn chi tiết
- **KHÔNG có "Hủy phiếu" / "Không duyệt"** ở danh sách — 2 hành động phủ quyết chỉ đặt ở màn chi
  tiết (cần modal nhập lý do); riêng "Duyệt" vẫn giữ dạng điều hướng. Xem `list-page` mục 1
- Thứ tự: **Sửa → Xoá (hoặc Khoá/Mở khoá nếu màn không có Xoá) → nút `⋮`** gom các hành động còn lại
- Tối đa 3 nút/dòng; dựng bằng component dùng chung `V2BaseRowActions`, không tự xếp icon

---

## 6. Cú pháp chuẩn

### V2BaseButton (có text)

```vue
<!-- Action chính -->
<V2BaseButton primary size="sm" @click="save">
    <template #prefix>
        <i class="ri-save-3-line" style="font-size: 15px"></i>
    </template>
    Lưu
</V2BaseButton>

<!-- Action phụ -->
<V2BaseButton secondary size="sm" @click="exportExcel">
    <template #prefix>
        <i class="ri-download-line" style="font-size: 15px"></i>
    </template>
    Xuất Excel
</V2BaseButton>

<!-- Thoát -->
<V2BaseButton tertiary size="sm" @click="closeModal">
    <template #prefix>
        <i class="fas fa-arrow-left" style="margin-right: 3px"></i>
    </template>
    Đóng
</V2BaseButton>

<!-- Nguy hiểm -->
<V2BaseButton primary status="danger" size="sm" @click="confirmDelete">
    <template #prefix>
        <i class="ri-delete-bin-line" style="font-size: 15px"></i>
    </template>
    Xoá
</V2BaseButton>
```

### V2BaseIconButton (chỉ icon, trong table action)

```vue
<V2BaseIconButton @click="viewDetail(item)">
    <i class="ri-eye-line"></i>
</V2BaseIconButton>

<V2BaseIconButton @click="editItem(item)">
    <i class="ri-edit-line"></i>
</V2BaseIconButton>

<V2BaseIconButton danger @click="deleteItem(item)">
    <i class="ri-delete-bin-line"></i>
</V2BaseIconButton>
```

---

## 6b. Nút gọi API ghi dữ liệu — BẮT BUỘC có lớp tải

Mọi nút gọi lệnh **ghi dữ liệu** (POST / PUT / DELETE — Lưu, Xóa, Duyệt, Khóa, Gửi duyệt, Thêm số
lượng, Import…) phải bật lớp tải. Không có nó, người dùng bấm Lưu mà màn hình đứng im vài giây thì
tưởng nút hỏng và bấm lại lần nữa (rất dễ tạo bản ghi trùng).

Dùng **`$safeLoadingStart()` / `$safeLoadingFinish()`** (mixin toàn cục ở `plugins/safe-loading.js`),
KHÔNG gọi thẳng `this.$nuxt.$loading.start()`: lúc tải lại trang `$nuxt.$loading` có thể chưa tồn
tại → ném lỗi và nuốt luôn lệnh lưu. Helper này cập nhật store `loading` trước rồi mới đụng tới
`$nuxt.$loading` nếu có.

```js
async submit() {
    try {
        this.submitting = true
        this.$safeLoadingStart()             // NGAY TRƯỚC lệnh gọi
        await this.$store.dispatch('apiPostMethod', { url: '...', payload: {...} })
        this.$toasted.global.success({ message: 'Lưu thành công' })
        this.$emit('submitted')
    } catch (error) {
        // ...map lỗi 422 vào formError / toast
    } finally {
        this.submitting = false
        this.$safeLoadingFinish()            // LUÔN ở finally
    }
}
```

Bắt buộc:
- `$safeLoadingFinish()` đặt trong **`finally`**, không đặt cuối `try` — gọi API lỗi mà lớp tải còn
  che thì màn hình như treo.
- Nút khoá bằng **`:interactable="!submitting"`**, KHÔNG phải `:disabled` — `V2BaseButton` chỉ nhận
  prop `interactable`, `disabled` rơi vào `$attrs` rồi bị component ghi đè nên **nút vẫn bấm được**
  (lỗi im lặng, đã dính thật). Lớp tải là tín hiệu cho mắt, `interactable` mới là chốt chặn.
- Chỉ áp cho lệnh **ghi**. Lệnh đọc (GET danh sách, tải danh mục cho select) dùng skeleton/`loading`
  của bảng, KHÔNG bật lớp tải toàn trang — nó nhấp nháy liên tục khi lọc.
- Store `apiPostMethod` / `apiPutMethod` / `apiDeleteMethod` **KHÔNG** tự bật lớp tải (chốt
  2026-08-22, giữ nguyên hành vi hàm dùng chung) → từng màn phải tự gọi.

## 6c. Nút ĐỔI TRẠNG THÁI PHIẾU — BẮT BUỘC hỏi xác nhận

**Mọi bước duyệt đều phải có popup xác nhận** (user chốt 2026-08-27). Duyệt / chuyển duyệt là thao
tác GHI, đẩy phiếu sang cấp khác và **không có nút hoàn tác** — bấm nhầm thì phải nhờ cấp trên trả
phiếu về, có phiếu còn ghi thẳng sổ cái ngay lúc duyệt.

Áp cho toàn bộ nhóm nút đổi trạng thái, không riêng chữ "Duyệt":

| Nhóm | Ví dụ nhãn nút | Bắt buộc hỏi |
| --- | --- | --- |
| Duyệt theo cấp | Duyệt · Trưởng phòng duyệt · KT trưởng duyệt · BGĐ duyệt | ✅ |
| Chuyển lên cấp trên | Chuyển duyệt BGĐ · Chuyển ban giám đốc duyệt | ✅ |
| Gửi đi để duyệt | Gửi duyệt · Lưu và gửi duyệt · Lưu và duyệt | ✅ |
| Phủ quyết / dừng phiếu | Không duyệt · Từ chối · Hủy phiếu | ✅ — popup **nhập lý do** (bắt buộc) đã tính là hỏi rồi, không hỏi thêm lần 2 |
| Chốt / hoàn thành | Hoàn thành · Chốt sổ · Khóa | ✅ |
| Xóa | Xóa | ✅ (`danger: true`) |
| **Chỉ điều hướng** | Tạo phiếu chi · Duyệt (ở cột hành động danh sách, chỉ mở màn chi tiết) | ❌ KHÔNG hỏi — chưa ghi gì cả, hỏi là làm phiền |
| Lệnh đọc | In · Xuất Excel · Làm mới | ❌ |

### Cách làm

Dùng **`$confirm()`** (`plugins/confirm-dialog.js`, render chính `base-confirm-modal`) hoặc thẻ
`<BaseConfirmModal>` có sẵn trong template — **KHÔNG tự khai `b-modal`** và không dùng
`$bvModal.msgBoxConfirm()` (popup mặc định bootstrap-vue, khác kiểu cả hệ thống).

```js
async approve(button) {
    if (this.submitting) return

    // 1. HỎI TRƯỚC — trước cả lớp tải.
    const ok = await this.$confirm({
        title: 'Xác nhận duyệt',
        message: `Duyệt phiếu đề nghị thanh toán "${this.code}"? Phiếu sẽ được gửi đến ${receiver}.`,
        textAccept: 'Duyệt',
    })
    if (!ok) return

    try {
        this.submitting = true
        this.$safeLoadingStart()          // 2. rồi mới bật lớp tải (mục 6b)
        await this.$store.dispatch('apiPostMethod', { url: '...', payload: {...} })
        ...
    } finally {
        this.submitting = false
        this.$safeLoadingFinish()
    }
}
```

Bắt buộc:
- **Hỏi TRƯỚC khi bật lớp tải.** Bật lớp tải rồi mới hỏi thì người dùng bấm Hủy xong màn vẫn bị che,
  nhìn như treo.
- **Câu hỏi phải gọi tên phiếu + nói hệ quả**: `Duyệt phiếu đề nghị thanh toán "TPE.DNTT..."? Phiếu
  sẽ được gửi đến kế toán trưởng.` Chỉ hỏi trống "Bạn có chắc không?" thì người duyệt 20 phiếu liên
  tiếp không biết mình đang đứng ở phiếu nào.
- Tên cấp nhận phiếu lấy **đúng bộ chữ BE dùng cho thông báo chuông** (vd
  `BillPaymentRequestNotifyService::levelName()`), để popup và thông báo không gọi tên cấp khác nhau.
- `textAccept` = **đúng chữ trên nút gốc** (Duyệt / Chuyển duyệt / Gửi duyệt / Xóa), không để mặc
  định "Xác nhận" cho mọi nút — người dùng đọc lại nút để biết mình đang xác nhận việc gì.
- **KHÔNG `danger: true`** cho nhóm duyệt/gửi duyệt (đó là bước tiến của luồng, xem mục 2b). `danger`
  chỉ dành cho Từ chối · Hủy phiếu · Xóa.
- Vẫn giữ đủ cờ chống double-submit + lớp tải của mục 6b: popup không thay thế được 2 thứ đó.

### ⚠️ `V2Footer` đã hỏi sẵn — đừng hỏi 2 lần

`components/V2Footer.vue` TỰ mở `base-confirm-modal` cho các cờ: `approve` ·
`forward_director_approve` · `boardDirectorApprove` · `save_and_submit_approve` · `save_and_approve` ·
`send_and_submit_form`. Màn dùng đúng các cờ này thì **không tự hỏi thêm** — sự kiện emit ra đã là
"người dùng đã đồng ý".

Ngược lại, các cờ `complete` · `delete` · `cancel` · `print` của `V2Footer` **emit thẳng, KHÔNG hỏi**
→ màn phải tự hỏi.

Nút tự dựng ở slot `#custom-actions` cũng **không** được `V2Footer` hỏi hộ — tự hỏi bằng `$confirm()`.

⚠️ Câu hỏi của `V2Footer` dựng theo **cờ `menu`**, không theo nút vừa bấm: bật nhiều cờ duyệt cùng
lúc thì mọi nút dùng chung một câu hỏi chung chung ("Bạn xác nhận duyệt phiếu?"). Cần câu hỏi nêu
đúng tên phiếu / đúng cấp nhận → tự dựng nút ở `#custom-actions` + `$confirm()` như khuôn trên
(khuôn tham chiếu: `pages/finance/bill-payment-requests/components/ApproveActions.vue`).

## 6d. Nút "Thêm nhanh" — 1 khuôn duy nhất `V2BaseQuickAddButton` (chốt 15/10/2026)

Lối tắt tạo nhanh / thêm dòng ĐẶT CẠNH một ô hoặc đầu một nhóm (không phải nút hành động chính của màn).
Trước đây có 4 kiểu lệch nhau (`.quick-add-btn` link chữ, `V2BaseButton secondary sm`, `quaternary size="xs"`,
`secondary class="border"`) — nay dùng DUY NHẤT `components/V2BaseQuickAddButton.vue`
(nguồn: `.plans/gop-db/meeting-form-redesign/design.md` D7).

| Thuộc tính | Giá trị |
| --- | --- |
| Hình | chip cao 22px, bo 11px, viền ĐỨT `#86efac`, nền `#f0fdf4`, chữ `#15803d` 12px 500; hover viền liền `#16a34a` nền `#dcfce7` |
| Icon | `ri-add-line` (mặc định) · thêm người → `ri-user-add-line` |
| Chữ | `Thêm nhanh <đối tượng>` — "Thêm nhanh khách hàng", "Thêm nhanh liên hệ", "Thêm nhanh tiện nghi", "Thêm nhanh lỗi thiết bị". Thêm DÒNG (không tạo danh mục) thì dùng động từ đúng việc: "Thêm vật tư", "Thêm nhân sự" |
| Vị trí | bên phải nhãn trong cùng 1 hàng `d-flex justify-content-between`; trong ô bảng → `block` (xuống dòng dưới ô chọn) |

```vue
<div class="d-flex align-items-center justify-content-between">
    <V2BaseLabel>Khách hàng</V2BaseLabel>
    <V2BaseQuickAddButton v-if="!isShow && canCreateCustomer" @click="openQuickAdd">Thêm nhanh khách hàng</V2BaseQuickAddButton>
</div>
<!-- trong ô bảng -->
<div><V2BaseQuickAddButton block @click="openQuickDeviceError(index)">Thêm nhanh lỗi thiết bị</V2BaseQuickAddButton></div>
```

- KHÔNG tự viết `<button class="quick-add-btn">`, KHÔNG dùng `V2BaseButton` cho vai trò này.
- Không có quyền / chế độ Xem → ẩn bằng `v-if` (không disable) — như mọi nút khác.

## 6e. Nút TRẠNG THÁI có menu chuyển / chip chọn nhanh / nút icon đầu panel (chốt 08/11/2026)

Khuôn panel Nhiệm vụ v2 (`components/assign/task/panel/`) — KHÔNG tự dựng `<button>` cho các loại sau:

| Thứ cần dựng | Dùng |
| --- | --- |
| Viên trạng thái (màu BE) bấm ra menu các bước chuyển | `V2BaseStatusMenu` (`:text` `:color` `:items=[{key,label,icon,danger}]`, `@select`) — menu gắn `<body>`, Esc đóng menu trước |
| Chip chọn nhanh (Hôm nay · Ngày mai…, ngày trong tuần) | `V2BaseChip` (`:active`) |
| "+ Checklist / + Tệp / + Ngày bắt đầu" (mở thêm 1 khối) | `V2BaseQuickAddButton` (`icon=`) |
| Nút icon ở đầu panel (theo dõi, sao chép liên kết, đóng) | `V2BaseIconButton size="md"` — trạng thái đang bật tự thêm class ở màn (vd `is-on`) |
| Menu ⋮ ở đầu panel | `V2BaseRowActions :max-inline="1"` (`actions=[{key,title,icon,danger}]`, `@action`) |
| Tab trong panel | `V2BaseTabNavigation` (mỗi tab bắt buộc có `icon`) |
| Chọn 1 trong 2–4 mức có màu (Mức độ ưu tiên) | `V2BaseSegmented` (option `color`) — skill `segmented-control` |

## 7. Checklist khi tạo/review button

- [ ] Nút "Thêm nhanh" dùng `V2BaseQuickAddButton` (mục 6d), không tự dựng
- [ ] Mọi V2BaseButton đều có icon qua `#prefix`
- [ ] Đã khai báo `size` (mặc định `sm`)
- [ ] Variant đúng theo nhóm hành động
- [ ] Không dùng `type="primary"` — dùng prop `primary`
- [ ] Không dùng `light` trong modal footer
- [ ] Thứ tự button: Lưu nháp → action chính → phụ → danger → reset → thoát (cuối cùng) — mục 5; màn V2Footer: nút danger vào `#danger-actions`, không để trong `#custom-actions`
- [ ] Icon phản ánh đúng ngữ nghĩa hành động
- [ ] Nút cùng variant đứng cạnh nhau đã phân biệt màu bằng `status` (mục 2b); nhóm nút CÙNG bản chất (3 nút Xuất) phải CÙNG màu
- [ ] Chữ trên nút đúng bảng text chuẩn mục 4 (dấu kiểu mới: Xóa/Hủy/Khóa; nêu rõ đối tượng: Import Excel)
- [ ] Table action dùng V2BaseIconButton qua `V2BaseRowActions`, thứ tự: Sửa → Xoá/Khoá → `⋮` (không còn nút Xem)
- [ ] Cột hành động ở danh sách KHÔNG có "Hủy phiếu" / "Không duyệt" (chỉ có ở màn chi tiết)
- [ ] Nút gọi API ghi dữ liệu (POST/PUT/DELETE) có `$safeLoadingStart()` trước lệnh gọi và `$safeLoadingFinish()` trong `finally` (mục 6b)
- [ ] Nút đổi trạng thái phiếu (Duyệt · Chuyển duyệt · Gửi duyệt · Hoàn thành · Từ chối · Hủy · Xóa) có popup xác nhận, hỏi TRƯỚC lớp tải, câu hỏi nêu tên phiếu + hệ quả, `textAccept` đúng chữ trên nút (mục 6c)
- [ ] Không hỏi xác nhận 2 lần: nút đi qua cờ `approve` / `save_and_submit_approve` / `save_and_approve` / `send_and_submit_form` của `V2Footer` thì component đã hỏi sẵn (mục 6c)
- [ ] Khoá nút bằng `:interactable`, KHÔNG dùng `:disabled` trên V2BaseButton (không có tác dụng)
