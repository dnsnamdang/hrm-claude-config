# Dữ liệu PROD bị ảnh hưởng — tiền sau CK = 0 / bảo dưỡng thiếu CK (BG + CCTT dịch vụ) — @cuong61n

Lấy 09/12/2026 ~12:00 trên `hrm_erp_gop` (CHỈ ĐỌC), câu truy vấn: `prod-bg-ck0-list.sql` cùng thư mục.
Script sửa: `fix-prod-bg-ck0.php` (dry-run mặc định, backup TSV trước khi ghi) — CHƯA chạy trên prod.

## Tiêu chí

- **(a) Cột `total_cost` sai** — công thức ERP (`ProductInformation*.submit_data(_repair)`): `total_cost = thành tiền − discount_cost`
  (khối Sửa chữa: discount_cost = tiền CK; khối Bảo hành: = chi phí được BH). Kiểm trên dữ liệu ERP 01/10–07/12:
  1.291 dòng thiết bị BG lệch 3, 1.010 vật tư lệch 2, 380 dịch vụ lệch 3 (đều là 2 BG HRM 12812/13384) → công thức đúng.
  Cột này KHÔNG vào tổng tiền phiếu (tổng tính từ % CK) ⇒ (a) không đổi tổng, chỉ sai số dòng (HĐ / báo cáo đọc `total_cost`).
- **(b) Khối bảo dưỡng thiếu CK** — ERP `ProductInformationNewService(Item).after()` gán % CK dịch vụ của công ty cho gói
  (0 nếu thiết bị `ncck`/`new`), % CK vật tư cho vật tư trong gói. Chỉ xét phiếu lập từ 07/12 (trước đó lập trên ERP).
  % theo `companies.old_customer_discount_percent` / `_supplies_percent` của công ty trên phiếu (TPE, TPSG = 10%).
  (b) làm GIẢM tổng tiền phiếu.

Cột: a_dev / a_item / a_svc = số dòng thiết bị / vật tư / dịch vụ sai `total_cost`; b_svc / b_item = số gói / vật tư trong gói sai %
(kể cả gói SL 0 — không đổi tiền). Tổng = `total_after_vat`.

## Nguyên nhân

- Code: `WrInformationRequestForm.buildProductPayload` gửi nguyên `total_cost` cũ của dòng (dòng thêm tay = 0/null, dòng
  chép từ CCTT giữ số CCTT) — có từ commit **8a8e9fa2b** (Manh Cuong, 21/08/2026 13:39, "test"), có ở cả `origin/gop_db` và
  `origin/develop`; từ đó tới nay không commit nào sửa dòng này. Khối bảo dưỡng `sale_percent: 0` cùng file, cùng thời kỳ.
- Lộ ra từ **08/12**: ERP chặn lập mới BG dịch vụ, bắt sang HRM — commit ERP **b31e15df50** (Tri Lee, 07/12/2026 15:55,
  "chặn lập mới báo giá / hợp đồng bán / phụ lục trên ERP — chuyển sang HRM"). BG 07/12 vẫn lập trên ERP (0 dòng sai);
  08/12 15/16 dòng vật tư sai, 09/12 9/14. Trước đó chỉ 2 BG lập thử trên HRM (12812 ngày 23/10, 13384 ngày 10/11).

## 1. Nháp (status 1) — 14 phiếu, sửa được ngay

| id | Mã | Cty | Người lập | Lập | a_dev/item/svc | b gói/vt | Tổng hiện tại | Tổng đúng |
|---|---|---|---|---|---|---|---|---|
| 13384 | TPSG.BGDV.2026013384 | TPSG | Lê Thị Thanh Vy (461) | 10/11 | 1/2/0 | 0/0 | 41,305,680 | 41,305,680 |
| 14130 | TPE.BGDV.2026014130 | TPE | Hồ Thị Xuân (83) | 08/12 | 4/8/0 | 10/0 | 15,825,240 | 15,706,440 |
| 14133 | TPE.BGDV.2026014133 | TPE | Hồ Thị Xuân (83) | 08/12 | 1/1/0 | 0/0 | 3,625,560 | 3,625,560 |
| 14134 | TPSG.BGDV.2026014134 | TPSG | Lê Thị Thanh Vy (461) | 08/12 | 0/0/0 | 10/0 | 7,011,900 | 6,310,710 |
| 14135 | TPSG.BGDV.2026014135 | TPSG | Lê Thị Thanh Vy (461) | 08/12 | 2/0/0 | 0/0 | 5,140,800 | 5,140,800 |
| 14137 | TPSG.BGDV.2026014137 | TPSG | Lê Thị Thanh Vy (461) | 08/12 | 1/0/1 | 0/0 | 4,627,800 | 4,627,800 |
| 14144 | TPE.BGDV.2026014144 | TPE | Nguyễn Thị Thu Hiền (305) | 08/12 | 1/3/0 | 0/0 | 34,669,080 | 34,669,080 |
| 14147 | TPE.BGDV.2026014147 | TPE | Hồ Thị Xuân (83) | 08/12 | 1/1/0 | 0/0 | 3,263,004 | 3,263,004 |
| 14148 | TPE.BGDV.2026014148 | TPE | Lê Thị Tuyết (62) | 08/12 | 1/2/0 | 0/0 | 3,648,564 | 3,648,564 |
| 14155 | TPE.BGDV.2026014155 | TPE | Hồ Thị Xuân (83) | 09/12 | 4/7/0 | 0/0 | 14,198,436 | 14,198,436 |
| 14160 | TPSG.BGDV.2026014160 | TPSG | Tăng Thị Yến Nhi (1316) | 09/12 | 1/0/0 | 0/0 | 1,501,200 | 1,501,200 |
| 14165 | TPE.BGDV.2026014165 | TPE | Lê Thị Tuyết (62) | 09/12 | 0/0/0 | 14/0 | 12,171,600 | 10,997,640 |
| 14166 | TPSG.BGDV.2026014166 | TPSG | Lê Thị Thanh Vy (461) | 09/12 | 0/0/0 | 15/1 | 9,450,000 | 8,505,000 |
| 14170 | TPE.BGDV.2026014170 | TPE | Phạm Minh Hiếu (139) | 09/12 | 0/0/0 | 18/0 | 7,279,200 | 6,659,280 |

## 2. Đã duyệt / đã gửi, CHƯA có HĐ — 3 phiếu

| id | Mã | Loại | Cty | Người lập | Lập | Trạng thái | a_dev/item/svc | b gói/vt | Tổng hiện tại | Tổng đúng |
|---|---|---|---|---|---|---|---|---|---|---|
| 14154 | TPE.BGDV.2026014154 | BG | TPE | Hồ Thị Xuân (83) | 09/12 | 2 Đã duyệt | 2/2/1 | 0/0 | 2,362,680 | 2,362,680 |
| 14164 | TPE.BGDV.2026014164 | BG | TPE | Cao Xuân Khang (235) | 09/12 | 2 Đã duyệt | 0/0/0 | 16/0 | 7,106,400 | **6,428,160** (đã gửi khách giá cao hơn 678,240) |
| 14151 | TPSG.PCCTT.2026014151 | CCTT | TPSG | Trần Hồng Sáu (462) | 08/12 | 2 Chờ làm BG | 1/0/0 | 0/0 | 0 | 0 |

- 14151: thiết bị khối BẢO HÀNH, thành tiền 1,428,000, "chi phí được BH" 0, `total_cost` 0. Theo công thức ERP phải là 1,428,000
  (khách trả toàn bộ). Nhiều khả năng người lập muốn bảo hành toàn bộ (chi phí được BH = 1,428,000) → **cần hỏi người lập**,
  script sửa theo đúng số đang lưu (1,428,000).

## 3. Đã có HĐ / đã hết hiệu lực — 3 phiếu

| id | Mã | Cty | Người lập | Lập | Trạng thái | HĐ (id:trạng thái) | a_dev/item/svc | b | Tổng |
|---|---|---|---|---|---|---|---|---|---|
| 14118 | TPE.BGDV.2026014118 | TPE | Nguyễn Minh Hoàng (65) | 08/12 | 3 Đã tạo HĐ | 9425:3 | 1/0/1 | 0 | 1,202,580 (không đổi) |
| 14139 | TPE.BGDV.2026014139 | TPE | Hồ Thị Xuân (83) | 08/12 | 3 Đã tạo HĐ | 9437:3 | 1/0/2 | 0 | 4,403,160 (không đổi) |
| 12812 | TPSG.BGDV.2026012812 | TPSG | Lê Thị Thanh Vy (461) | 23/10 | 4 Hết hiệu lực | — | 2/0/3 | 0 | 1,860,408 (không đổi) |

- 2 BG có HĐ chỉ dính (a) → sửa dòng BG không đổi tổng, không lệch HĐ. Dòng HĐ 9425/9437 (`wr_service_contract_products.total_cost`)
  là việc riêng ở Phase 8B (đã sửa code, dữ liệu HĐ chưa sửa).

## Tổng hợp

- 20 phiếu (19 BG + 1 CCTT). (a): 15 phiếu; (b): 6 BG (5 nháp + 1 đã duyệt), tổng giảm 4,237,110 đồng sau VAT.
- BG có (b) mà đã duyệt: **14164** — khách đã nhận báo giá cao hơn; sửa xong cần báo người lập (Cao Xuân Khang).

## Script sửa — đã chạy thử local 09/12

- Dựng lỗi giả trên BG local 10741 (dòng thiết bị / vật tư / 2 dịch vụ `total_cost` = 0) + 10743 (9 gói bảo dưỡng 0%, thêm
  1 vật tư trong gói 0%, tổng tính lại theo 0% = 2,008,800). Dry-run: 34 ô, 2 phiếu, ghi TSV; chạy thật: 10741 đúng
  913,500 / 27,000 / 351,000 / 391,500, tổng giữ 8,324,910; 10743 gói 10% CK 180,000 → 1,620,000, vật tư 6,000 → 54,000,
  tổng 2,008,800 → **1,807,920**. Chạy lại dry-run: 0 ô (chạy lặp an toàn).
- Đối chiếu ERP :8001: mở `/edit` 10743 và 10741 bấm **Lưu** → ERP ghi lại 1,807,920 (CK gói 180,000, vật tư 6,000 / 54,000)
  và 913,500 / 27,000 / 351,000 / 324,000 / 391,500 / 33,750 / 67,500 — trùng từng số với script.
- Lệnh prod (khi được duyệt, sau deploy code): `cd hrm-api && FIX_APPLY=0 php artisan tinker < fix-prod-bg-ck0.php` → xem TSV
  ở `storage/app/fix-bg-ck0/` → `FIX_APPLY=1 …`. BG đã có HĐ chỉ sửa (a); muốn sửa cả (b) thêm `FIX_INCLUDE_CONTRACTED=1`.
