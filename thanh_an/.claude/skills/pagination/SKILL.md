---
name: pagination
description: Use when thêm/sửa PHÂN TRANG trên dns (hrm-thanhan-client + hrm-thanhan-api) — danh sách chính V2BaseDataTable, bảng trong form/chi tiết/popup (V2BaseFormTable + V2BasePagination), API trả meta paginate. Khuôn chuẩn là màn Phiếu xuất kho (pages/warehouse/exports). Đọc cả khi: STT trang 2 lại bắt đầu từ 1, lật trang bị lặp/mất dòng, đổi bộ lọc vẫn đứng ở trang 3 rỗng, xóa dòng cuối trang ra bảng trống, gõ nhanh bảng hiện kết quả cũ, Xuất Excel chỉ ra 10 dòng, per_page/limit không ăn, cần bỏ dòng "Hiển thị x dòng…" tự viết.
---

# Phân trang — dns, khuôn màn Phiếu xuất kho

Màn mẫu (đang chạy, đối chiếu khi làm):

| Tầng | File |
| --- | --- |
| FE danh sách | `hrm-thanhan-client/pages/warehouse/exports/index.vue` |
| BE controller | `hrm-thanhan-api/Modules/Warehouse/Http/Controllers/Api/V1/WarehouseExportController.php` (`index`, `export`) |
| BE service | `Modules/Warehouse/Services/WarehouseExportService.php` → `list()` |
| Resource gốc | `Modules/Human/Transformers/ApiResource.php` → `apiPaginate()` |
| Phân trang client-side (bảng chi tiết) | `pages/warehouse/customer_devices/_customerId.vue` |

Skill liên quan: `list-page` (A4 watcher bộ lọc, A11 dòng đếm, A13 `loadSeq`), `modal-popup` §5 (bảng
có phân trang trong popup), `form-validate` §1e (`V2BaseFormTable`).

## 0. Chọn kiểu nào?

| Bảng | Kiểu | Component |
| --- | --- | --- |
| Danh sách chính của màn | **Server-side** (mục 1–2) | `V2BaseDataTable :pagination` — phân trang dựng sẵn |
| Bảng trong form / chi tiết / popup, dữ liệu **có thể lớn** (chọn hàng hóa, lịch sử…) | **Server-side** (mục 1–2) | `V2BaseFormTable` + `V2BasePagination` (mục 3) |
| Bảng mà màn **đã phải tải toàn bộ** (KPI tổng, lọc tại chỗ, xuất Excel từ dữ liệu đang có) | **Client-side** (mục 4) | `V2BaseFormTable` + `V2BasePagination` |

Không chắc dữ liệu có lớn không → server-side. Client-side chỉ cắt cho DOM nhẹ, không giảm tải API.

---

## 1. BE — API danh sách có phân trang

### Controller

```php
public function index(Request $request)
{
    return $this->guard(function () use ($request) {
        // FE cũ gửi `limit`, FE V2 gửi `per_page` → gộp về per_page, mặc định 10
        $request->merge(['per_page' => $request->limit ?? $request->per_page ?? 10]);

        return $this->apiGetList(WarehouseExportResource::apiPaginate($this->service->list($request), $request));
    });
}

// Xuất Excel: dùng LẠI list() (cùng bộ lọc + sort), KHÔNG paginate, chặn trần
public function export(Request $request)
{
    return $this->guard(function () use ($request) {
        $rows = $this->service->list($request)->limit(5000)->get();

        return $this->responseJson('success', Response::HTTP_OK, WarehouseExportResource::collection($rows)->resolve());
    });
}
```

- Resource kế thừa `Modules\Human\Transformers\ApiResource` để có `apiPaginate($query, $request)`
  → trả `{ data, links, meta: { current_page, per_page, total, last_page, from, to } }`; nó tự
  `appends($request->query())` nên link trang giữ bộ lọc.
- Đã có sẵn Collection (không phải query builder) → `apiPaginateMessage(Collection $results, $request)`.
- **Không** tự viết `->skip()->take()` + `count()` riêng.

### Service `list()` — trả **query builder**, chưa `get()`

```php
const SORTABLE_COLUMNS = [            // whitelist — key FE → cột SQL
    'code'        => 'warehouse_exports.code',
    'export_date' => 'warehouse_exports.export_date',
    // …
];

public function list(Request $request)
{
    $t = 'warehouse_exports';
    $query = WarehouseExport::query()->select("$t.*")
        // tên người tạo, tổng SL… lấy bằng SUBQUERY (selectSub), KHÔNG leftJoin → COUNT phân trang nhanh, không nhân dòng
        ;
    // … bộ lọc: $request->filled('x') (ô số dùng filled để giá trị 0 vẫn lọc)

    $sortBy = (string) ($request->sort_by ?? '');
    if (isset(self::SORTABLE_COLUMNS[$sortBy])) {
        $dir = strtolower((string) $request->sort_type) === 'asc' ? 'asc' : 'desc';
        if ($request->has('sort_desc') && !$request->has('sort_type')) {
            $dir = filter_var($request->sort_desc, FILTER_VALIDATE_BOOLEAN) ? 'desc' : 'asc';
        }
        $query->orderBy(self::SORTABLE_COLUMNS[$sortBy], $dir);
    }

    return $query->orderByDesc("$t.id");   // LUÔN chốt bằng id — xem bẫy 1
}
```

---

## 2. FE — danh sách chính (`V2BaseDataTable`)

### Template

```vue
<V2BaseDataTable
    :data="tableData"
    :columns="tableColumns"
    :pagination="pagination"
    :loading="loading"
    rowKey="id"
    itemLabel="phiếu xuất kho"
    @sort="handleSort"
    @page-change="handlePageChange"
    @page-size-change="handlePageSizeChange"
>
    <template #cell-index="{ index }">
        {{ getNumericalOrder(pagination.currentPage, pagination.pageSize, index) }}
    </template>
</V2BaseDataTable>
```

- Thanh phân trang, ô chọn số dòng (5/10/20/50/100) và dòng `Hiển thị from–to / total` đã nằm trong
  `V2BaseDataTable`. Màn **không** tự vẽ dòng "Hiển thị x dòng…" phía trên bảng, **không** khai lại
  danh sách số dòng.

### Script

```js
import { buildQueryString } from '@/utils/url-action'
import { getNumericalOrder } from '@/utils/common.js'   // (page-1)*perPage + 1 + index

data() {
    return {
        tableData: [],
        loading: true,
        loadSeq: 0,
        pagination: { currentPage: 1, pageSize: 10, total: 0, totalPages: 1, from: 0, to: 0 },
    }
},
methods: {
    getNumericalOrder,

    async loadData() {
        const seq = ++this.loadSeq                       // chống phản hồi cũ về sau (bẫy 4)
        try {
            this.loading = true
            const { data, meta } = await this.$store.dispatch(
                'apiGetMethod',
                `warehouse/exports${buildQueryString(this.buildApiParams({
                    page: this.pagination.currentPage,
                    per_page: this.pagination.pageSize,
                }))}`
            )
            if (seq !== this.loadSeq) return
            const m = meta || {}
            // Trang hiện tại vượt trang cuối (vừa xóa dòng cuối của trang cuối) → lùi về trang cuối
            if (!(data || []).length && Number(m.current_page) > Number(m.last_page) && Number(m.last_page) >= 1) {
                this.pagination.currentPage = Number(m.last_page)
                return this.loadData()
            }
            this.tableData = data || []
            Object.assign(this.pagination, {
                currentPage: Number(m.current_page) || 1,
                pageSize: Number(m.per_page) || this.pagination.pageSize,
                total: Number(m.total) || 0,
                totalPages: Number(m.last_page) || 1,
                from: Number(m.from) || 0,
                to: Number(m.to) || 0,
            })
        } catch (error) {
            if (seq === this.loadSeq && error?.response?.status !== 403) {
                this.$toasted?.global?.error?.({ message: error?.response?.data?.message || 'Lỗi khi tải dữ liệu' })
            }
        } finally {
            if (seq === this.loadSeq) this.loading = false
        }
    },

    async handleSearch() {
        this.pagination.currentPage = 1
        this.oldFilters = JSON.parse(JSON.stringify(this.filters))
        await this.loadData()
    },
    async handleReset() {
        this.filters = { ...initialStateForm }
        this.pagination.currentPage = 1
        await this.loadData()
    },
    async handlePageChange(page) {
        this.pagination.currentPage = page
        await this.loadData()
    },
    async handlePageSizeChange(pageSize) {
        this.pagination.pageSize = pageSize
        this.pagination.currentPage = 1
        await this.loadData()
    },
},
watch: {
    // Bộ lọc đổi (select, ngày, sort) → về trang 1 rồi tải; ô gõ tay chờ Enter (list-page A4)
    filters: {
        handler(newVal) {
            if (!this.ignoredFields.some((f) => newVal[f] !== this.oldFilters[f])) {
                this.pagination.currentPage = 1
                this.loadData()
            }
            this.oldFilters = JSON.parse(JSON.stringify(this.filters))
        },
        deep: true,
    },
},
```

- Sau khi **xóa / khóa / duyệt** một dòng: gọi `loadData()` giữ nguyên trang (không về trang 1). Khối
  "lùi về trang cuối" ở trên lo trường hợp xóa hết dòng của trang cuối. (PXK hiện chưa có khối này —
  thêm khi sửa vào màn đó.)
- Không lưu `pagination` vào `filterStateMixin` — quay lại màn thì về trang 1 là đúng.
- Xuất Excel gọi endpoint `/export` với `buildApiParams()` **không kèm** `page`/`per_page`.

---

## 3. Bảng trong form / chi tiết / popup — `V2BasePagination`

```vue
<V2BaseFormTable :columns="columns" :items="rows" :loading="loading" dense />
<V2BasePagination
    :current-page="pagination.currentPage"
    :current-page-size="pagination.pageSize"
    :total-rows="pagination.total"
    @page-change="handlePageChange"
    @page-size-change="handlePageSizeChange"
/>
```

- Import `@/components/V2BasePagination.vue`. Props: `currentPage`, `currentPageSize`, `totalRows`,
  `pageSizeOptions` (bỏ trống = 5/10/20/50/100 như danh sách; chỉ popup chọn hàng mới truyền `[20, 50, 100]`).
  Từ 04/12/2026 giao diện **giống hệt** khối phân trang của `V2BaseDataTable` (dòng đếm chỉ in số
  `Hiển thị x–y / N`, ô Số dòng/trang, nút trang cỡ thường). Tự ẩn khi `totalRows = 0`. `itemLabel` còn
  nhận cho tương thích nhưng không in — đừng truyền ở chỗ mới.
- Không tự dựng thanh phân trang khác, không đè CSS nút trang ở màn; chỉ chỉnh `margin` lớp gốc nếu cần.
- Server-side: `loadData`, `loadSeq`, map `meta`, reset trang 1 y như mục 2.
- STT: cột `type: 'index'` của `V2BaseFormTable` đếm lại từ 1 mỗi trang → **không dùng**; khai cột
  thường với `formatter: (v, item, index) => getNumericalOrder(pagination.currentPage, pagination.pageSize, index)`.
- Trong popup: phân trang nằm ngay dưới bảng, không bị đẩy khuất (bẫy 2 lớp cuộn ở `modal-popup` §5).

---

## 4. Client-side (đã có toàn bộ mảng) — mẫu `_customerId.vue`

```js
const DEFAULT_PAGE_SIZE = 10   // như PXK; số dòng/trang để mặc định của component

data: () => ({ page: 1, pageSize: DEFAULT_PAGE_SIZE }),
computed: {
    // Mọi thứ làm đổi tập dòng → về trang 1
    pageResetKey() { return [this.mode, this.kwApplied, this.status].join('|') },
    pageTotal() { return this.filtered.length },
    safePage() {                                     // kẹp về trang cuối khi tập dòng co lại
        const last = Math.max(1, Math.ceil(this.pageTotal / this.pageSize))
        return Math.min(this.page, last)
    },
    pageStart() { return (this.safePage - 1) * this.pageSize },
    pagedRows() {
        return this.filtered
            .slice(this.pageStart, this.pageStart + this.pageSize)
            .map((r, i) => ({ ...r, _no: this.pageStart + i + 1 }))   // STT nối tiếp qua trang
    },
},
watch: { pageResetKey() { this.page = 1 } },
methods: { onPageSizeChange(size) { this.pageSize = size; this.page = 1 } },
```

```vue
<V2BasePagination
    :current-page="safePage"
    :current-page-size="pageSize"
    :total-rows="pageTotal"
    @page-change="page = $event"
    @page-size-change="onPageSizeChange"
/>
```

- KPI, dòng tổng, Xuất Excel tính trên **mảng đầy đủ** (`filtered`), không trên `pagedRows`.
- Bảng có **dòng tiêu đề nhóm**: cắt theo dòng dữ liệu rồi chèn lại tiêu đề nhóm cho các dòng còn lại
  trên trang (gắn `_gkey` vào dòng dữ liệu) — đừng cắt lẫn cả dòng tiêu đề, trang sau mất tên nhóm.

---

## 5. Bẫy hay gặp

| # | Triệu chứng | Nguyên nhân | Sửa |
| --- | --- | --- | --- |
| 1 | Lật trang thấy dòng lặp / thiếu dòng | `ORDER BY` không duy nhất (sort theo ngày, trạng thái trùng nhau) | Luôn chốt `->orderByDesc("$t.id")` cuối `list()` |
| 2 | STT trang 2 lại bắt đầu từ 1 | Dùng `index + 1` / cột `type: 'index'` | `getNumericalOrder(page, perPage, index)` hoặc `_no` |
| 3 | Đổi bộ lọc vẫn đứng trang 3, bảng rỗng | Quên `currentPage = 1` | Reset ở watcher bộ lọc, Tìm kiếm, Làm mới, sort, đổi số dòng |
| 4 | Gõ/đổi trang nhanh, bảng hiện kết quả cũ | Phản hồi chậm về sau ghi đè | `loadSeq` — bỏ qua phản hồi không phải lượt mới nhất |
| 5 | Xóa dòng cuối của trang cuối → bảng trống | `meta.current_page > last_page` | Lùi về `last_page` rồi tải lại (mục 2) |
| 6 | Xuất Excel chỉ ra 10 dòng | Gọi lại API danh sách đang phân trang | Endpoint `/export` dùng `list()` + `limit(5000)->get()` |
| 7 | Đổi số dòng không ăn / luôn 10 | Gửi `limit` mà controller không gộp, hoặc ngược lại | Controller `merge(['per_page' => limit ?? per_page ?? 10])` |
| 8 | Tổng (`total`) sai, trang thừa | `leftJoin` bảng con nhân dòng | Subquery (`selectSub` / `whereExists`) thay join |
| 9 | Phân trang client-side kẹt ở trang không còn tồn tại | Tập dòng co lại sau khi lọc | `safePage` kẹp + `pageResetKey` |
| 10 | Toast "Lỗi khi tải dữ liệu" khi không có quyền | Toast cả 403 (interceptor đã báo) | Bỏ qua `status === 403` |

## 6. Tự kiểm trước khi báo xong

- [ ] Trang 2 STT bắt đầu từ `pageSize + 1`
- [ ] Đổi 1 ô lọc / sort / số dòng → về trang 1, request mới có `page=1`
- [ ] Lật hết các trang: tổng số dòng thấy = `total`, không trùng mã nào
- [ ] Xóa dòng duy nhất của trang cuối → tự lùi về trang trước
- [ ] Xuất Excel ra đủ dòng theo bộ lọc, không chỉ trang đang xem
- [ ] Không có dòng "Hiển thị…" tự viết ngoài component phân trang; không tự khai số dòng/trang (trừ popup chọn hàng)
- [ ] Gọi thẳng API `?page=2&per_page=5` → `meta.from = 6`, `meta.to ≤ 10`
