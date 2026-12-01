# Đối chiếu số liệu ERP ↔ HRM — Báo cáo thị trường theo hàng hóa

Ngày chạy: 2026-12-01 (Task 6). DB: local `erp_hrm_check` @127.0.0.1, ERP và HRM dùng chung một DB. Script chỉ đọc. Hai runner đều in tên DB và host trước khi chạy. `DB::listen` phát hiện câu không phải SELECT/WITH/SET/SHOW và dừng tiến trình (không phải chặn trước khi thực thi). Không lượt nào bị dừng.

## 1. Thiết lập

| Mục | Giá trị |
|---|---|
| Kỳ | `from_date=2026-07-01`, `to_date=2026-07-31`. Dữ liệu tháng 7 kết thúc ngày 28/07 09:48. Đây là tháng duy nhất có báo giá hãng status 2: 1.793 phiếu firm status 2, 103 phiếu WRS type 1 status 2, 273 phiếu WRS type 0 status 2. |
| ERP | Mức thật: gọi `ReportController::marketCommoditySearchData` với `per_page=100000`. Mức giả lập: gọi thẳng `getDataReport($request, $permissions)` của service theo `report_type_detail`. |
| HRM | Gọi `MarketCommodityReportService::index` (worktree `hrm-api-mc`) với `all=true` và `erp_parity=1`. Mảng ô lọc gửi dạng chuỗi `"7,8"`. |
| Người dùng mức 4 | NV 13 "DNS Admin", công ty 1. Có role 18 Super admin (scope 4, mã `sale.bao_cao_thi_truong_theo_hang_hoa.view`). ERP lấy scope 4 thật từ `permissionScope`, HRM lấy `scopeLevel()=4` thật. |
| Người dùng mức 2 | NV 95, quản lý phòng 47 ở công ty 1 (`employee_manage_departments`). DB không có role nào cấp mã này ở mức 2, nên phải giả lập: ERP truyền `is_department=true` (`is_company`/`is_all_company` false), HRM đặt `memo['level']=2` bằng reflection, công ty hiện tại = 1. |

### Ô bắt buộc theo `report_type`

| Kiểu | Ô lọc |
|---|---|
| 1 Thương hiệu | `brand_ids` = 340, 341, 265, 328, 207, 992, 1031, 235, 623, 307 (top 10 theo số dòng tháng 7, không trùng tên) |
| 2 Loại hàng hóa | `product_types` = tool, automotive_parts, tool_and_device, lubricant, weld_materials, cleaning_chemicals |
| 3 Nhà sản xuất | `manufacture_ids` = 430, 338, 394, 432, 1052, 434, 1045, 308, 433, 444 (không trùng tên) |
| 4 Phân loại hàng | `product_cates` = hang_tieu_chuan, hang_nhap_thuong_xuyen, hang_nhap_theo_yeu_cau |
| 5 Nhóm hàng | `group_ids` = 2246, 2251, 2247, 2077, 2283, 2160, 2359, 2301, 1919, 1891 (không trùng tên) |
| 6 Model | `model=ST-` (LIKE): 142 model khác tên, 23 mục có dữ liệu |

### Cách so khớp

- **Cấp 1:** khớp theo tên mục. Riêng kiểu 2 đổi nhãn ERP (`AppBaseProduct::PRODUCT_TYPES`) về key trước khi so, vì nhãn HRM khác chữ (ruling đã chốt).
- **Cấp dưới:** khớp theo id: company_id / department_id / created_by; province_id / customer_id / created_by; customer_group_id / customer_id. Riêng cấp nhân viên kiểu chi tiết 3 khớp theo `fullname`, vì ERP không trả id.
- **Ba số so cho mỗi nút:** SL khách, SL báo giá (SUM quantity), Giá trị (SUM price).
- **Ngoại lệ ở cấp nhân viên kiểu chi tiết 3:** ERP không tính SL khách (view `product_customer_group.blade.php` không hiển thị), nên chỉ so SL và Giá trị.
- **Giới hạn so cấp NV chi tiết 3 theo `fullname`:** hai NV trùng họ tên dưới cùng một khách sẽ gộp thành một khóa. Khi đó so khớp chỉ kiểm được tổng của hai NV, không tách được từng người. Phạm vi nhỏ, vì chỉ áp cho các nút có baseline ERP (10 nút).

## 2. Bảng kết quả 18 tổ hợp (mức 4, `erp_parity=1`)

| # | report_type / detail | Số nút ERP / HRM | Kết quả | Lý do |
|---|---|---|---|---|
| 1 | 1 Thương hiệu / 1 Công ty | 690 / 690 | **Khớp** 690/690 | — |
| 2 | 1 / 2 Thị trường | 3.164 / 3.164 | **Khớp** 3.164/3.164 | — |
| 3 | 1 / 3 Nhóm KH | 10 / 2.943 | **Lệch, quy được (baseline mỏng)** | Chênh đã biết: ERP JOIN `customer_groups` nên mất khách không nhóm, HRM LEFT JOIN thành "Chưa xác định". 8 nút khớp thẳng. 2 nút cấp 1 khớp sau khi trừ nút "Chưa xác định". 2.933 nút chỉ có ở HRM đều là "Chưa xác định" hoặc nằm dưới nó. |
| 4 | 2 Loại hàng / 1 | 428 / 428 | **Khớp** 428/428 | — |
| 5 | 2 / 2 | 2.433 / 2.433 | **Khớp** 2.433/2.433 | — |
| 6 | 2 / 3 | 0 / 2.299 | **ERP rỗng — không có baseline** | Mọi khách của bộ lọc đều không có nhóm. 2.299 nút HRM đều thuộc "Chưa xác định". Chỉ kiểm được bằng kiểm đóng (mục 3a). |
| 7 | 3 Nhà SX / 1 | 512 / 512 | **Khớp** 512/512 | — |
| 8 | 3 / 2 | 2.244 / 2.244 | **Khớp** 2.244/2.244 | — |
| 9 | 3 / 3 | 10 / 2.070 | **Lệch, quy được (baseline mỏng)** | Như #3: 8 nút khớp thẳng, 2 nút khớp sau khi trừ "Chưa xác định". |
| 10 | 4 Phân loại / 1 | 0 / 398 | **Không có baseline ERP** | ERP §4 điểm 6 (`whereIn` trên cột JSON) nên trả 0 mục. Kiểm tay bằng SQL: khớp (mục 4). |
| 11 | 4 / 2 | 0 / 3.551 | **Không có baseline ERP** | Như #10. |
| 12 | 4 / 3 | 0 / 3.463 | **Không có baseline ERP** | Như #10. |
| 13 | 5 Nhóm hàng / 1 | 261 / 261 | **Khớp** 261/261 | — |
| 14 | 5 / 2 | 1.172 / 1.172 | **Khớp** 1.172/1.172 | — |
| 15 | 5 / 3 | 0 / 1.059 | **ERP rỗng — không có baseline** | Như #6. |
| 16 | 6 Model / 1 | 336 / 336 | **Khớp** 336/336 | — |
| 17 | 6 / 2 | 701 / 701 | **Khớp** 701/701 | — |
| 18 | 6 / 3 | 0 / 562 | **ERP rỗng — không có baseline** | Như #6. |

**Tổng hợp:**

- 10 tổ hợp khớp hoàn toàn. Đây là kiểu 1/2/3/5/6 × chi tiết 1/2, có baseline đầy đủ.
- 2 tổ hợp lệch nhưng quy được: #3 và #9 (chi tiết 3). Baseline mỏng: toàn DB chỉ 57 khách có nhóm, tháng 7 chỉ vài phiếu.
- 6 tổ hợp không có baseline ERP:
  - kiểu 4 × 3 chi tiết: kiểm bằng SQL độc lập, khớp;
  - #6, #15, #18 (chi tiết 3): kiểm đóng, khớp.
- **0 chênh không quy được.**

**Tổng cộng** (= cộng các mục cấp 1, khách tính trùng) bằng nhau ở cả 10 tổ hợp chi tiết 1/2. Ở chi tiết 3, tổng HRM bằng tổng chi tiết 1 (đã khớp ERP). Tổng ERP nhỏ hơn, vì mất khách không nhóm.

### Mức 2 (giả lập, NV 95, phòng 47, công ty 1, `erp_parity=1`)

| Kiểu | Chi tiết 1 | Chi tiết 2 | Chi tiết 3 |
|---|---|---|---|
| 1 | khớp 118/118 | khớp 782/782 | ERP rỗng — không baseline (714 nút "Chưa xác định", kiểm đóng OK) |
| 2 | khớp 81/81 | khớp 675/675 | ERP rỗng — không baseline (621 nút, kiểm đóng OK) |
| 3 | khớp 111/111 | khớp 756/756 | ERP rỗng — không baseline (703 nút, kiểm đóng OK) |
| 5 | khớp 92/92 | khớp 646/646 | ERP rỗng — không baseline (606 nút, kiểm đóng OK) |
| 6 | khớp 41/41 | khớp 67/67 | ERP rỗng — không baseline (61 nút, kiểm đóng OK) |

- Kiểu 4: ERP rỗng như ở mức 4.
- Tổng mức 2, ví dụ kiểu 1: 342 khách / SL 13.324 / 13.513.822.070, bằng nhau ở cả hai bên.
- Chênh "HRM `manageDepartmentIdsOf` rộng hơn ERP" (đã ghi ở Task 2) không lộ ra với NV 95. Lượt NV 883 quản lý 25 phòng: xem mục 3c.

## 3. Ví dụ cho từng loại chênh

**a) Nhóm KH: ERP JOIN, HRM LEFT JOIN ra "Chưa xác định"** (chênh đã biết, `erp_parity` không giả lập)

- Nguyên nhân: tháng 7 có 1.113 khách báo giá hãng không có `customer_group_id`. Chỉ 3 phiếu firm + 5 phiếu WRS status 2 (8 phiếu) thuộc khách có nhóm. Toàn DB chỉ 57 khách có nhóm.
- Ví dụ tổ hợp 1/3, mục KOURITSU:

| Nút | SL khách | SL | Giá trị |
|---|---|---|---|
| ERP | 2 | 22 | 0 |
| HRM | 209 | 6.228 | 10.566.671.741 |
| HRM, con "Khách hàng đại lý" (id 10) | 2 | 22 | 0 (= ERP) |
| HRM, con "Chưa xác định" | 207 | 6.206 | 10.566.671.741 (= phần chênh) |

- Truy vấn kiểm:

```sql
SELECT COUNT(DISTINCT f.customer_id) FROM firm_quotations f JOIN customers c ON c.id=f.customer_id
WHERE f.status=2 AND f.created_at BETWEEN '2026-07-01' AND '2026-07-31' AND c.customer_group_id IS NULL;  -- 1113
```

- **Kiểm đóng cho mọi nút chi tiết 3 HRM** (`closure.py`). Cách kiểm:
  - Với mỗi nút có con: Σ con (kể cả "Chưa xác định") = cha, cho SL và Giá trị.
  - SL khách: kiểm thêm ở cấp mục → nhóm và nhóm → khách. Hai cấp này là phân hoạch rời, vì mỗi khách có 1 nhóm. Không kiểm ở cấp khách → NV, vì một khách có thể được nhiều NV báo giá nên con chồng nhau hợp lệ.
  - Khi ERP có nút: (cha − con "Chưa xác định") = ERP, cho cả 3 số.
  - Thêm: cấp 1 chi tiết 3 = cấp 1 chi tiết 1 của chính HRM (vốn đã khớp ERP), ở cả 6 kiểu × mức 4 và mức 2.

| Tổ hợp | Nút cha kiểm đóng | Lỗi đóng | Nút so ERP (cha − CXĐ) | Lệch |
|---|---|---|---|---|
| Mức 4, kiểu 1 / 2 / 3 / 4 / 5 / 6 × chi tiết 3 | 1.438 / 1.123 / 1.018 / 1.674 / 535 / 298 | 0 | 7 / 0 / 7 / 0 / 0 / 0 | 0 |
| Mức 2 (NV 95), kiểu 1 / 2 / 3 / 5 / 6 × chi tiết 3 | 362 / 314 / 358 / 312 / 38 | 0 | 0 | 0 |
| Mức 3 giả lập (NV 587), kiểu 1 × chi tiết 3 | 257 | 0 | 0 | 0 |
| Cấp 1 chi tiết 3 = cấp 1 chi tiết 1 (12 cặp) | — | 0 | — | — |

- Ghi chú: ERP `MarketCommodityGroupReportService` thật ra lấy nhóm theo **khách** (`c.customer_group_id` ⋈ `customer_groups`), không phải theo phiếu (`firm_quotations` không có cột `customer_group_id`). Vì vậy chênh "nhóm KH theo phiếu vs theo khách" không xảy ra: hai bên cùng lấy theo khách.

**b) Kiểu 4 Phân loại hàng: ERP không có baseline** (§4 điểm 6)

- ERP `whereIn('p.product_cate', [...])` trên cột mảng JSON nên trả 0 mục ở cả 3 chi tiết. Không lỗi, chỉ rỗng.
- HRM tách SP nhiều phân loại bằng JSON_TABLE, nên một SP thuộc 2 phân loại được tính ở cả 2 mục.
- Kiểm tay 6 nút bằng SQL độc lập: UNION 4 nguồn (firm + 3 bảng dòng WRS), điều kiện parity, `JSON_CONTAINS(p.product_cate, '"<loại>"')`. Script: `scratchpad/dc/t4.sql`. Kết quả:

| Nút | SQL tay (khách / SL / giá trị) | HRM | |
|---|---|---|---|
| Hàng tiêu chuẩn | 212 / 1.382 / 107.220.340.000 | 212 / 1.382 / 107.220.340.000 | khớp |
| Hàng tiêu chuẩn → Công ty 4 (chi tiết 1) | 38 / 114 / 8.032.520.000 | như SQL | khớp |
| Hàng tiêu chuẩn → Tỉnh 2 Hà Nội (chi tiết 2) | 67 / 405 / 28.082.490.000 | như SQL | khớp |
| Nhập thường xuyên → Nhóm KH 10 (chi tiết 3) | 1 / 2 / 752.500.000 | như SQL | khớp |
| Nhập theo yêu cầu → Cty 1 → PB 50 → NV 235 | 8 / 21 / 78.326.100 | như SQL | khớp |
| Nhập theo yêu cầu (cấp 1) | 701 / 26.787,5 / 225.878.240.420 | như SQL | khớp |

- Kiểm thêm toàn bộ cấp 1–2 của tổ hợp 4/1 bằng một câu `GROUP BY` qua `JSON_TABLE(p.product_cate)` (script `t4g.sql`). Kết quả: 18 nút (3 mục + 15 mục × công ty), khớp HRM 18/18.

**c) Ô lọc ngoài ô bắt buộc và các mức quyền khác** (Fix round 1, kiểu 1 với bộ brand ở trên, `erp_parity=1`)

| Ca | Tham số ERP / HRM | Chi tiết | Nút ERP / HRM | Kết quả |
|---|---|---|---|---|
| Lọc 1 tỉnh (§4 điểm 3) | ERP `province_id=2` (`where =`) / HRM `province_ids=2` (whereIn) | 2 | 1.038 / 1.038 | khớp 100% |
| Lọc 1 tỉnh | như trên | 1 | 370 / 370 | khớp 100% |
| Lọc NV (§4 điểm 7) | ERP `created_by=65&employee_id=65` / HRM `employee_id=65` (NV 65: 98 phiếu firm tháng 7) | 1 | 36 / 36 | khớp 100% |
| Lọc NV | như trên | 2 | 237 / 237 | khớp 100% |
| Lọc công ty | `company_id=4` hai bên | 1 | 156 / 156 | khớp 100% |
| Lọc phòng | `department_id=47` hai bên | 1 | 118 / 118 | khớp 100% |
| Mức 3 giả lập: NV 587, công ty 4 (ERP session `current_company`=4, HRM `CurrentCompany`=4) | — | 1 / 2 / 3 | 156/156; 584/584; ERP rỗng (HRM 510 nút CXĐ, kiểm đóng OK) | khớp 100% (chi tiết 1/2) |
| Mức 1 giả lập: NV 99 (bộ phận 26, phòng 47) | — | 1 / 2 | 60/60; 441/441 | khớp 100% |
| Mức 2 giả lập, quản lý nhiều phòng: NV 883 (25 phòng ở công ty 1) | — | 1 / 2; kiểu 5 / 1 | 491/491; 2.539/2.539; 205/205 | khớp 100% |

Ghi chú:

- **Mức 3 và mức 1:** DB không có role nào cấp mã `sale.bao_cao_thi_truong_theo_hang_hoa.view` ở mức 3 hoặc 1 (chỉ role 18 và 100002, cùng scope 4). Vì vậy hai mức này được giả lập giống mức 2: ERP truyền `$permissions`, HRM đặt `memo['level']`.
- **§4 điểm 3 (tỉnh):** với 1 giá trị, `where =` và `whereIn` tương đương, đúng như kỳ vọng. Chênh chỉ xuất hiện khi chọn nhiều tỉnh (ERP nhận mảng vào `where =`). Trường hợp nhiều tỉnh chưa chạy.
- **§4 điểm 7 (NV):**
  - ERP chỉ lọc khi request có `created_by` và lấy giá trị từ `employee_id`. Gửi cả hai cùng id thì ERP lọc đúng và khớp HRM.
  - View ERP chỉ gửi `employee_id` (`commodity_report.blade.php:704`), nên trên giao diện ERP ô Nhân viên không có tác dụng. Đây là chênh §4 điểm 7, HRM cố ý sửa.
- **`manageDepartmentIdsOf` rộng hơn ERP** (quyết định Task 2): hàm này chỉ rộng hơn khi có dòng `employee_manage_departments.all_department=1`, khi đó HRM lấy mọi phòng của công ty. DB hiện có 0 dòng `all_department=1`, nên chênh này không thể lộ ra trên dữ liệu hiện có. NV 883 (25 phòng) khớp 100%.
- **Popup SL khách (§4 điểm 4)** nằm ngoài phạm vi số liệu cây.
- **§4 điểm 5 (lọc cha theo tên):** không xảy ra, vì tên trong mọi bộ chọn đều không trùng.

## 4. Lượt `erp_parity=0` (logic HRM chuẩn: trạng thái 2+3, WRS type=1, đến 23:59:59)

Số phiếu theo DB, kỳ tháng 7:

| Thay đổi so với ERP | Số phiếu |
|---|---|
| Thêm báo giá hãng status 3 (Đã lập HĐ) | +1.112 |
| Thêm WRS type 1 status 3 | +183 |
| Loại WRS type 0 (phiếu thông tin) status 2 mà ERP đếm nhầm | −273 |
| Giữ WRS type 1 status 2 | 103 |
| Sửa ngày cuối (23:59:59) | 0 phiếu (ngày 31/07 không có dữ liệu) |

Ước lượng tác động nếu kỳ là 01–28/07: ERP mất 29 phiếu firm + 10 WRS status 2 của ngày 28.

Mức chênh trên báo cáo (HRM mức 4, chi tiết 1, `summary` = khách khác nhau / phiếu / SL / giá trị):

| Kiểu | parity=1 | parity=0 | Phiếu thêm |
|---|---|---|---|
| 1 Thương hiệu | 765 / 1.220 / 37.165 / 137.662.770.935 | 1.052 / 2.000 / 59.270 / 173.859.041.801 | +780 |
| 2 Loại hàng | 765 / 1.189 / 43.568,5 / 63.592.956.250 | 1.073 / 1.986 / 67.869 / 81.379.564.813 | +797 |
| 3 Nhà SX | 494 / 772 / 27.642 / 81.083.031.403 | 623 / 1.129 / 33.975 / 100.204.137.737 | +357 |
| 4 Phân loại | 1.051 / 1.676 / 54.390,5 / 362.424.835.924 | 1.401 / 2.708 / 88.756 / 442.544.744.199 | +1.032 |
| 5 Nhóm hàng | 295 / 411 / 19.701,5 / 13.544.128.966 | 384 / 574 / 23.157 / 21.176.184.543 | +163 |
| 6 Model | 102 / 170 / 785 / 1.471.635.505 | 120 / 229 / 1.078 / 1.885.846.005 | +59 |

Kết luận: phần lớn số tăng đến từ báo giá hãng "Đã lập HĐ" (status 3). Kỳ này ERP bỏ sót 26–40% số phiếu, tùy kiểu:

| Kiểu | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| Tỷ lệ bỏ sót | 39,0% | 40,1% | 31,6% | 38,1% | 28,4% | 25,8% |

## 5. Kết luận

- Với `erp_parity=1`, HRM tái hiện đúng số ERP ở mọi nút có trong ERP:
  - 10 tổ hợp chi tiết 1/2 có baseline đầy đủ: khớp 100% nút ở mức 4 và mức 2 giả lập.
  - Chi tiết 3 chỉ có 2 tổ hợp có baseline (#3, #9). Dữ liệu mỏng: 10 nút ERP, khớp sau khi trừ "Chưa xác định".
  - Các tổ hợp chi tiết 3 còn lại và kiểu 4 không có baseline ERP. Thay vào đó đã kiểm bằng kiểm đóng và SQL độc lập.
- **Không có lỗi port với các bộ lọc đã chạy:**
  - 6 ô bắt buộc (bộ chọn ở mục 1);
  - lọc 1 tỉnh;
  - lọc NV;
  - lọc công ty;
  - lọc phòng;
  - mức quyền 4 (thật), 3 / 2 (1 phòng và 25 phòng) / 1 (giả lập).

Chưa kiểm (hạn chế):

- lọc nhiều tỉnh (§4 điểm 3);
- lọc bộ phận `part_id`, lọc 1 sản phẩm `product_id`;
- tên mục trùng (§4 điểm 5);
- popup (§4 điểm 4);
- `all_department=1` (DB không có dòng nào);
- mức 1 / 2 / 3 qua role thật (DB không có).

## 6. Tái chạy

Thư mục script: `/private/tmp/claude-501/-Users-nguyentrancu-DEV-code-ERP-HRM/57b42d0e-812d-4928-92e5-44c4c76d4363/scratchpad/dc/`

| File | Vai trò |
|---|---|
| `erp_run.php` | Runner ERP, chỉ đọc |
| `hrm_run.php` | Runner HRM, chỉ đọc |
| `cmp.py` | So khớp cây |
| `closure.py` | Kiểm đóng chi tiết 3 |
| `t4g.sql` | Kiểm kiểu 4 cấp 1–2 bằng JSON_TABLE |
| `cases_X4.json`, `cases_L3.json`, `cases_L1.json`, `cases_L2m.json` | Ca bổ sung Fix round 1 (kết quả ở `ox/`) |
| `t4.sql` | Kiểm tay kiểu 4 |
| `cases_L4.json`, `cases_L2.json` | Bộ tổ hợp |

```bash
cd <scratchpad>/dc
DB_HOST=127.0.0.1 DB_DATABASE=erp_hrm_check php -d memory_limit=4G erp_run.php cases_L4.json out        # ERP mức thật
php -d memory_limit=4G hrm_run.php cases_L4.json outp1 1                                                # HRM parity=1
php -d memory_limit=4G hrm_run.php cases_L4.json outp0 0                                                # HRM parity=0
DB_HOST=127.0.0.1 DB_DATABASE=erp_hrm_check php -d memory_limit=4G erp_run.php cases_L2.json outL2e 2   # ERP mức 2 giả lập
php -d memory_limit=4G hrm_run.php cases_L2.json outL2h 1 2                                             # HRM mức 2 giả lập
python3 cmp.py out outp1 L4_t1d1 ...;  python3 cmp.py outL2e outL2h L2_t1d1 ...
```

## 7. Checklist "port đủ" (Task 9, 01/12/2026)

Nguồn ERP: `ERP/TanPhatDev/resources/views/reports/commodity/commodity_report.blade.php` (+ `commodity_imployee/product_employee|product_province|product_customer_group.blade.php`, modal `partials/modals/searchProductQuotation` — modal này chỉ là popup chọn hàng hóa).
FE HRM: `HRM/.worktrees/hrm-client-mc/pages/assign/report/market-commodity/` (viết tắt `index` = `index.vue`, `Table` = `components/CommodityTable.vue`, `Sum` = `components/CommoditySummary.vue`, `Cust` = `components/CustomerListModal.vue`, `Quot` = `components/QuotationListModal.vue`).
Ảnh (Playwright, API :8017 + nuxt :3017 từ worktree, user 13, kỳ 01/01–31/07/2026, 40 thương hiệu đầu): thư mục `/private/tmp/claude-501/-Users-nguyentrancu-DEV-code-ERP-HRM/57b42d0e-812d-4928-92e5-44c4c76d4363/scratchpad/t9/` (viết tắt `t9/`); ảnh cũ Task 7/8 ở `t7/`, `t8/` cùng thư mục cha.

Ký hiệu: ✓ = có và đúng ERP · khác = có nhưng hình thức khác (ghi lý do) · ✗ = thiếu, chưa có lý do trong spec.

### 7.1 Ô lọc (ERP 12 ô + khối tổ chức 4 ô = 16 ô)

| # | Phần tử ERP | Tương ứng HRM | Kết quả | Ảnh |
|---|---|---|---|---|
| 1 | Từ ngày (bắt buộc) | `index` filterFields `date-range` (dòng ~330) | ✓ (gộp 1 ô date-range; mặc định đầu tháng → hôm nay — spec §5.3) | `t9/01-bo-loc-trong.png` |
| 2 | Đến ngày (bắt buộc) | cùng ô date-range | ✓ như dòng 1 | nt |
| 3 | Báo cáo theo (6 loại, bắt buộc) | `index` ~dòng 338 | ✓ | nt |
| 4 | Chi tiết theo (3 kiểu, bắt buộc) | `index` ~dòng 345 | ✓ | nt |
| 5 | Thương hiệu (chọn nhiều; bắt buộc khi type=1) | `index` ~dòng 352, `REQUIRED_BY_TYPE` | ✓ | `t9/02-cay-kieu-1.png` |
| 6 | Hãng sản xuất (nhiều; type=3) | `index` ~dòng 360 | ✓ | nt |
| 7 | Model (gõ; type=6; Enter tìm) | `index` ~dòng 368 | ✓ (Enter / Tìm kiếm — Task 7 bước 7) | `t7/06-model-enter.png` |
| 8 | Nhóm hàng hóa (nhiều; type=5) | `index` ~dòng 377 | ✓ | `t9/01-bo-loc-trong.png` |
| 9 | Tính chất hàng hóa (nhiều; type=2) | `index` ~dòng 385 | ✓ | nt |
| 10 | Loại hàng hóa (nhiều; type=4) | `index` ~dòng 393 | ✓ | nt |
| 11 | Hàng hóa: nút kính lúp mở popup `searchProduct` (include_deleted) + ô hiển thị tên + nút ✕ | `index` slot `#field-product_id` (dòng 78–92) `V2BaseSelectRemote` → `pickerSearch scope=all include_uncataloged` | khác — select2 gõ ≥2 ký tự thay popup (quy chuẩn HRM, spec §5.3); ✕ = `allowClear` ✓. Đã chạy: gõ "3M" → 6+ lựa chọn, chọn `3M-035653` → đúng 1 request `product_id=16747` → 1 KH / 1 BG / 12,850,000; bấm ✕ → request không còn `product_id`, về 78 KH / 137 BG. Hạn chế: picker loại hàng tạm + hàng làm dịch vụ (Task 7 concern 1) | `t9/03-picker-hang-hoa-ket-qua.png`, `t9/04-loc-theo-hang-hoa.png`, `t9/05-xoa-hang-hoa.png` |
| 12 | Tỉnh/TP (chọn nhiều) | `index` ~dòng 402 | ✓ | `t9/01-bo-loc-trong.png` |
| 13 | Công ty | `index` slot `#field-org` (dòng 94–101) `V2BaseCompanyDepartmentFilter` | ✓ (thêm công tắc khóa theo `can_change_company`, spec §5.3) | `t9/01-bo-loc-trong.png` |
| 14 | Phòng ban | cùng khối | ✓ | nt |
| 15 | Bộ phận | cùng khối | ✓ | nt |
| 16 | Nhân viên | cùng khối | ✓ | nt |
| 17 | Dấu * + lỗi đỏ ô bắt buộc theo "Báo cáo theo" | `withRequiredErrors` + `req()` | ✓ (HRM thêm viền đỏ, không gọi API khi thiếu — Task 7 bước 3) | `t7/02-thieu-bat-buoc.png` |

### 7.2 Nút

| Phần tử ERP | Tương ứng HRM | Kết quả | Ảnh |
|---|---|---|---|
| Lọc (`filter(1)`) | Nút "Tìm kiếm" của `V2BaseSmartFilterPanel` (`@search="handleSearch"`, `index` dòng 33) | khác — đổi tên theo panel chuẩn HRM; thêm tự tìm khi đổi ô chọn (spec §5.3, #12313) | `t9/07-trang-chinh-tong-hop-header.png` |
| Làm mới (`clear()`, icon refresh) | Nút "Xóa lọc" (`reset-button-text`, `handleReset` ~dòng 592) | khác — spec §5.3 "thay nút Làm mới của ERP"; xóa lọc nhưng giữ báo cáo đang xem | nt |
| In (mở tab in, tắt khi chưa có dữ liệu) | `#header-actions` "In báo cáo" (`index` dòng 36–46) → `V2BaseReportPrintModal` → xem trước | khác — ẩn hẳn khi chưa có báo cáo (không disable), có bước chọn cột (spec §5.3) | `t9/10-in-bao-cao-chon-cot.png`, `t8/06-xem-truoc-in-bao-cao.png` |
| Xuất excel | `#header-actions` "Xuất Excel" (dòng 47–63), tải bằng link `?token=` | khác như dòng trên; file 62,086 B / 1751 dòng (Task 8) | `t9/07-trang-chinh-tong-hop-header.png` |
| Spinner khi đang tìm / "Đang tải dữ liệu" | `pct-body--loading` làm mờ + khóa chuyển trang | ✓ | `t9/04-loc-theo-hang-hoa.png` |
| Câu "Chưa có dữ liệu" | `mc-empty` (chưa chọn lọc) + "Không có báo giá nào khớp bộ lọc." | ✓ | `t7/06-model-enter.png` |

### 7.3 Ô "Xem chi tiết" và phân trang

| Phần tử ERP | Tương ứng HRM | Kết quả | Ảnh |
|---|---|---|---|
| Checkbox "Xem chi tiết" (`form.expand`; bỏ tích = ẩn cấp Nhân viên) | `Table` dòng 22 `V2BaseCheckbox`; chỉ ẩn/hiện cấp 4, không gọi API | ✓ (mặc định tắt như ERP) | `t7/05-xem-chi-tiet-nhan-vien.png`, `t9/02-cay-kieu-1.png` |
| Phân trang `uib-pagination` (theo mục cấp 1) | `Table` `V2BasePagination` [10,20,50,100] (dòng ~163) | ✓ (thêm chọn cỡ trang) | `t7/07-trang-2.png` |

### 7.4 Cột bảng 3 kiểu cây

Cột HRM chung (`Table` dòng 197–232): STT · Nội dung · SL khách hàng · SL báo giá · SL hàng · Giá trị. Ảnh 3 kiểu có đủ 4 cấp: `t9/02-cay-kieu-1.png`, `t9/02-cay-kieu-2.png`, `t9/02-cay-kieu-3.png`.

| Phần tử ERP | Tương ứng HRM | Kết quả |
|---|---|---|
| Kiểu 1 "Nhân viên" (`product_employee`): STT · Nhân viên · SL khách hàng · Báo giá (SL, Giá trị) · hàng Tổng cộng | `Table` `levelNames` dòng 182: mục / Công ty / Phòng ban / Nhân viên; chạy thật: `I 3M` › `1 CÔNG TY… ` › `1.1 PHÒNG DỰ ÁN…` › `1.1.1 Nguyễn Thị Thanh Nhàn` | ✓ |
| Kiểu 2 "Thị trường" (`product_province`): STT · Nhân viên · Báo giá (SL, Giá trị); tên dòng chứa "(N khách)"; cấp: mục › Tỉnh › Khách hàng › Nhân viên | `levelNames` dòng 183: mục / Tỉnh/TP / Khách hàng / Nhân viên; chạy thật: `1 Thành phố Cần Thơ` › `1.1 65TPHPCA - CÔNG TY…` › `1.1.1 Nguyễn Hồng Quân` | khác — SL khách thành cột riêng (ERP nhét "(N khách)" vào tên dòng); cùng số (đối chiếu §3) |
| Kiểu 3 "Nhóm khách hàng" (`product_customer_group`): như kiểu 2, cấp 2 = nhóm KH trên phiếu | `levelNames` dòng 184; chạy thật: `1 Chưa xác định` › `1.1 12TLAPDO-42 - CÔNG TY…` › `1.1.1 Nguyễn Văn Tiến` | khác như kiểu 2 |
| STT: cấp 1 số, cấp dưới `d.c`, `d.c.d`, `d.c.d.e` | HRM: cấp 1 La Mã (I, II…) rồi `1`, `1.1`, `1.1.1` | khác — La Mã ghi ở spec §5.3 ("cấp 1 La Mã như ERP" — phần trang in/Excel của ERP dùng La Mã/chữ cái; ERP web dùng số). Đã chốt: La Mã cấp 1 là quy chuẩn HRM (design §5.3); màn hình và bản in thống nhất |
| Hàng "Tổng cộng" (SL khách / SL / Giá trị) | Dòng TỔNG đầu bảng: `TỔNG CỘNG 10 thương hiệu 84 137 285 16,391,494,705` (SL khách cộng dồn có trùng như ERP, spec §3.5) | ✓ |
| Số SL khách, SL báo giá bấm được (ERP mở popup; riêng kiểu 2/3 nút ở cấp 1 chỉ có SL) | `Table` `DrillNum` (dòng 74/119/129); 0 không bấm; dòng TỔNG cột SL khách không bấm (Task 8) | khác — ERP SL khách ở dòng Tổng không bấm được tương tự; HRM thêm bấm SL khách ở mọi cấp (kể cả kiểu 2/3, nơi ERP chỉ bấm ở tên) |
| Cột "SL hàng" | ERP cột "SL" dưới "Báo giá" = SUM(quantity) (spec §3.1) | khác — HRM tách "SL báo giá" (số phiếu, bấm mở popup) và "SL hàng" (SUM quantity). Spec §3.1/§5.3 vẫn ghi "SL báo giá = SUM(quantity)" và 5 cột không có "SL hàng" → đã chốt trong design §3.1/§5.3 (không phải thiếu chức năng) |
| Tiêu đề cột dính (sticky) | `V2BaseTableScroll` + `rsum-tb` | ✓ |

### 7.5 Hai popup

| Phần tử ERP | Tương ứng HRM | Kết quả | Ảnh |
|---|---|---|---|
| Popup "Thông tin danh sách khách hàng": STT · Tên khách · Mã khách · Địa chỉ · Người liên hệ · SĐT liên hệ + phân trang | `Cust` cột dòng 67–71 (+ STT); phân trang BE | ✓ (nhãn đổi: "Tên khách hàng", "Mã khách hàng", "Điện thoại") | `t9/08-popup-sl-khach-hang.png`, `t8/02-popup-khach-cap1.png` |
| Popup "Thông tin danh sách báo giá": ô Số báo giá | `Quot` `V2BaseInput` (dòng ~40) gõ + Enter → `f_code` | ✓ (Enter thay nút Lọc) | `t8/12-loc-so-bao-gia-dich-vu.png` |
| — ô Khách hàng (select2 khách) | `Quot` `V2BaseSelectRemote` (dòng ~50) → `f_customer_id` | ✓ | `t8/14-loc-nguoi-lap-khach-hang.png` |
| — ô Người lập (ẩn khi bấm từ cấp NV; ERP điều kiện `status == 1`) | `Quot` `V2BaseSelectInModal` (dòng ~62) → `f_employee_id`, ẩn khi có `p_l4` | ✓ | `t8/03-popup-bao-gia-cap-nv.png` (2 ô), `t8/04-popup-bao-gia-cap1.png` (3 ô) |
| — nút Lọc | không có nút; Số báo giá = Enter, 2 ô select lọc ngay khi đổi (`@change="reload"`) | khác — chức năng tương đương, spec §3.6 không đòi nút | `t8/04-popup-bao-gia-cap1.png` |
| — nút Làm mới (`clearSearchQuotation`) | không có nút xóa tất cả; xóa từng ô bằng ✕ (`allowClear` Khách hàng / Người lập), ô Số báo giá xóa tay + Enter; mở popup lần sau tự reset | ✓ — đã thêm nút "Làm mới" (`ri-refresh-line`) ở vùng lọc popup, reset 3 ô + sort + trang 1 (đợt sửa final review) | — |
| Cột: STT · Số báo giá · Khách hàng · Điện thoại · Giá trị báo giá (sort) · Người lập | `Quot` cột dòng 126–139; "Tổng sau VAT" sort BE asc/desc | ✓ (Task 8: sort desc 5,076,832,165 đứng đầu) | `t9/09-popup-sl-bao-gia.png` |
| Số báo giá là link HTML (`trustAsHtml`) | `row.link` → `<a target="_blank">` (báo giá dịch vụ → `/customer-care/wr-quotations/{id}`); báo giá hãng → chữ vì HRM chưa có màn chi tiết | khác — spec §3.6/§6; đã mở thật tab mới | `t8/13-tab-moi-bao-gia-dich-vu.png` |
| Phân trang popup | BE `page`/`per_page`; trang 2 STT bắt đầu 21 | ✓ | `t8/10-popup-khach-toan-bao-cao-trang2.png` |

### 7.6 Phần thêm của HRM (ERP không có)

| Phần thêm | Vị trí FE | Ảnh | Ghi chú |
|---|---|---|---|
| Khối tổng hợp `.rsum` (SL khách không trùng · SL báo giá · SL hàng · Giá trị; mở/thu gọn; bấm 2 số mở popup toàn báo cáo) | `Sum` (dòng 67 `DrillNum`) | `t9/07-trang-chinh-tong-hop-header.png`, `t9/08-popup-sl-khach-hang.png` (78 khách), `t9/09-popup-sl-bao-gia.png` (137 phiếu) | spec §5.3 |
| Ô chọn cấp bung ("Chỉ mục / Đến Công ty / Đến Phòng ban / Tất cả cấp") ở tiêu đề cột Nội dung + mũi tên bung từng dòng | `Table` dòng 40–50 | `t9/02-cay-kieu-1.png` | spec §5.3 |
| 3 nút footer popup: In danh sách · Xuất Excel danh sách · Đóng (cả 2 popup) | `Cust`, `Quot` (vỏ `V2BaseReportModal`) | `t9/08-popup-sl-khach-hang.png`, `t9/09-popup-sl-bao-gia.png`; In/Excel: `t8/08`, `t8/11` | report-styles §4c |
| Chọn cột in (In báo cáo: SL khách hàng / SL hàng / Giá trị; In danh sách: cột popup) | `index` dòng ~301–311 + `V2BaseReportPrintModal` | `t9/10-in-bao-cao-chon-cot.png`, `t8/05`, `t8/07` | spec §5.3 |
| Tự tìm khi đổi ô chọn (ô Model chờ Enter) | `reportAutoSearchMixin` (`index` dòng 193, 262) | chứng cứ request: Task 7 bước 4, `t9/04-loc-theo-hang-hoa.png` (chọn hàng → 1 request, không bấm Tìm kiếm) | #12313 |
| InfoTip "MỤC ĐÍCH BÁO CÁO", tooltip cột | `index` slot `#title-suffix`; `Table` `COLS[].tip` | `t9/07-trang-chinh-tong-hop-header.png` | report-styles |
| Khóa phân trang khi đang tải, `reportSeq`/`drillSeq` chặn response trễ | `index`, `Cust`, `Quot` | Task 7 fix round 1 / Task 8 | spec §5.3 |
| Cờ khóa Công ty theo `can_change_company` | `index` `orgPermissions` | — | spec §5.3 |

### 7.7 Kết quả kiểm
- 17 dòng ô lọc + 6 nút/trạng thái + 2 dòng chi tiết/phân trang + 8 dòng cột cây + 9 dòng popup = 42 dòng: ✓ 29 · khác 12 · ✗ 1.
- Không còn ✗: nút "Làm mới" popup báo giá đã bổ sung.
- Đã chốt trong design: (a) cột "SL hàng" tách khỏi "SL báo giá"; (b) STT La Mã cấp 1 là quy chuẩn HRM.
- Hạn chế đã biết (không phải ✗): picker Hàng hóa loại hàng tạm / hàng làm dịch vụ (Task 7 concern 1); Số báo giá hãng chưa là link (HRM chưa có màn).

> Ghi chú sau final review: ô "Người lập" trong popup báo giá chỉ liệt kê NV đang làm (status active) — lọc phiếu của NV đã nghỉ phải chờ user quyết định có mở rộng hay không.
