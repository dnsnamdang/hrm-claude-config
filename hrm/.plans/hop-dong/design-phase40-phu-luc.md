# Phase 40 — Phụ lục hợp đồng bán HRM (Đợt 4) — THIẾT KẾ

> 27/11/2026 · @dnsnamdang · nhánh mới tách từ `origin/gop_db` (hrm-api + hrm-client), worktree riêng.
> Nền khảo sát ERP: `khao-sat-phu-luc-erp/01..04` (đọc kèm, mọi `file:dòng` ERP ở đó).
> Trạng thái: ĐÃ DUYỆT 28/11. CODE XONG + COMMIT 28/11 (nhánh gop_db-phu-luc-hd: hrm-api 4f17bb49f, hrm-client 3238258ad; chưa push/merge). ERP 40.19: kiểm tay đạt, không sửa ERP. Plan: `plan.md` mục "Phase 40".

## 1. Mục đích và lý do

HĐ bán HRM (`hrm_contracts`, menu "Hợp đồng (dự án TKT)") chưa có phụ lục. Sau khi HĐ có hiệu lực, khách thường:
- **mua thêm** hàng, dịch vụ hoặc chi phí → cần **Phụ lục bổ sung (PLBS)**;
- **bớt** phần chưa giao: giảm số lượng, bỏ dịch vụ/chi phí chưa hạch toán, giảm phí vận chuyển, **bỏ quà KM khách không nhận** → cần **Phụ lục giảm (PLG)**.

Hiện chưa có đường nào làm hai việc này. HĐ còn quà KM chưa xuất thì bị chặn thanh lý vĩnh viễn (Phase 38 §10.2 đã để việc này lại cho Đợt 4).

User chốt (27/11):
- "Khảo sát thật kỹ ERP ⇒ làm đủ các loại phụ lục như ERP". HRM đã gộp 3 loại HĐ ERP thành 1, nên 6 loại phụ lục của ERP (2/3/5/6/9/10) quy về đúng 2 loại: **PLBS** và **PLG**.
- Không làm loại "PLBS HĐ nguyên tắc chỉnh giá" (ERP type 9).

## 2. Mục tiêu / Không làm / Thất bại nếu

**Mục tiêu**
- Lập, duyệt, in, xem và tìm được PLBS và PLG cho HĐ HRM.
- PLBS chạy như một HĐ con: được xuất hàng, hạch toán dịch vụ/chi phí, xuất quà KM, và lập PLG con của chính nó.
- PLG hiệu lực thì làm giảm phần còn phải thực hiện của chứng từ cha (SL hàng, quà KM, dịch vụ/chi phí, vận chuyển), để HĐ thanh lý được.
- Giá trị HĐ sau phụ lục luôn đúng, kể cả khi có nhiều phụ lục song song.

**Không làm**
- Loại PLBS chỉnh giá HĐ nguyên tắc (ERP type 9).
- Phụ lục điều khoản thuần văn bản (ERP `contract_term_annexes`, 0 dòng).
- Phụ lục cho HĐ hãng ERP (`firm_contracts`).
- Sửa ~40 báo cáo ERP.
- Chuyển dữ liệu phụ lục ERP sang.

**Thất bại nếu (dù code chạy)**
- Phụ lục lọt vào danh sách HĐ, cảnh báo hết hiệu lực, picker thu tiền, khai báo công nợ… như một HĐ độc lập.
- Công nợ hoặc thu tiền bị tách theo phụ lục thay vì dồn về HĐ gốc.
- Giá trị HĐ đổi khi phụ lục mới chỉ là nháp hoặc bị Không duyệt (lỗi `payed_cost` của ERP).
- PLG giảm được phần đã xuất hoặc đang chờ xuất, hoặc hai PLG chờ duyệt cùng giảm một phần SL.

## 3. Ràng buộc

- Không đụng bảng ERP `firm_contracts*`.
- Tái dùng HTHT `firm_support_accounting*` theo cách HĐ HRM đang dùng (polymorphic).
- Quy tắc nhánh, migration, quyền và e2e theo `HRM/CLAUDE.md` và CLAUDE.md gốc.
- Code chỉ được bắt đầu khi user nói rõ "làm" kèm phạm vi.
- Kiểm quyền và điều kiện ở BE, cả lúc mở form, lúc lưu và lúc duyệt (vá lỗi ERP chỉ ẩn nút).

## 4. Các phương án lưu trữ (đã chọn 1)

| # | Cách | Đổi lại |
|---|---|---|
| **1 ✅** | Chung bảng `hrm_contracts` + cột `type` (1 HĐ · 2 PLBS · 3 PLG) + `parent_contract_id` + `root_contract_id` | Dùng lại gần hết: dòng hàng, dịch vụ, tiến độ thanh toán, KM, HTHT, mẫu in, luồng duyệt, thông báo, lịch sử, YCXH 21/22, hạch toán DV. **Cái giá:** ~100 file ngoài test đọc `hrm_contracts` phải được rà từng chỗ, quyết "chỉ HĐ gốc" hay "tính cả phụ lục". Có bảng kiểm từng file + ca test chặn lọt. |
| 2 | Bảng `hrm_contract_annexes` riêng + bộ bảng con riêng | Không đụng HĐ đang chạy, nhưng viết lại form, luồng duyệt 4 bước, bản in, HTHT, nguồn YCXH. Khối lượng khoảng gấp đôi, sau này sửa HĐ phải sửa hai nơi. |
| 3 | PLBS chung bảng, PLG bảng riêng | PLG vẫn cần luồng duyệt, in, lịch sử, thông báo ⇒ phải viết thêm một bộ. Tiết kiệm rất ít so với cách 1. |

User chọn **1** (27/11).

## 5. Quyết định đã chốt với user

| # | Chốt | Ngày |
|---|---|---|
| Q1 | Chỉ 2 loại: **PLBS** và **PLG**. Không làm loại chỉnh giá nguyên tắc. | 27/11 |
| Q2 | Phụ lục đi **cùng luồng duyệt HĐ HRM**: TP → Pháp chế (nếu đã sửa mẫu in) → BGĐ (nếu dính điều kiện chuyển) → Chờ KH ký → người lập xác nhận KH đã ký (file + ngày) → **Có hiệu lực ngay**. Phụ lục không có điều kiện đặt cọc, bảo lãnh hay thời hạn thực hiện. | 27/11 |
| Q3 | Tab **"Phụ lục"** ở màn chi tiết HĐ, và **1 menu danh sách "Phụ lục hợp đồng"** chung 2 loại. Lọc theo loại, trạng thái, HĐ gốc. Quyền xem theo phạm vi 4 cấp như HĐ. | 27/11 |
| Q4 | Cách lưu: phương án 1 (mục 4). | 27/11 |
| Q6 | Báo giá lập PLBS **phải cùng dự án TKT với HĐ gốc**: báo giá khác dự án không hiện trong ô chọn, BE chặn khi lưu. | 28/11 |
| Q7 | **Thu tiền / công nợ gộp về HĐ gốc** (như ERP). Lịch thu của PLBS chỉ để in văn bản, không theo dõi thu. Lịch thu, cảnh báo thu tiền và hạn mức công nợ (`ContractPaymentScheduleService`, `DebtLimitService`) tính trên HĐ gốc theo **giá trị sau phụ lục** (vá lỗi ERP: lịch thu HĐ gốc ERP tính theo giá trị gốc). Picker phiếu thu / báo có / ĐC công nợ / ĐNTT chỉ chọn HĐ gốc. | 28/11 |
| — | PLG phải **giảm được SL quà KM**, nhưng không dưới đã xuất + đang xuất. Đây là lối duy nhất để thanh lý HĐ còn quà mà khách không nhận. | 25/11 (Phase 38) |
| Q8 | Phụ lục chờ duyệt **hiện chung màn "HĐ chờ duyệt"** (`/assign/contracts/pending-approval`), thêm cột Loại, bấm mã mở đúng màn (PLBS → màn HĐ, PLG → màn PLG). Không làm danh sách chờ duyệt riêng. | 28/11 |
| Q9 | Nhân viên **phòng hỗ trợ của HĐ gốc** được xem các phụ lục của HĐ đó (mở rộng quyền xem theo access grant về HĐ gốc). | 28/11 |
| Q10 | Cột **"SL sau giảm"** ở tab Xuất hàng HĐ gốc chỉ hiện khi HĐ có dòng bị PLG giảm; HĐ chưa có PLG giữ 12 cột như cũ. | 28/11 |

## 6. Mô hình dữ liệu

### 6.1 `hrm_contracts` thêm cột
| Cột | Kiểu | Ý nghĩa |
|---|---|---|
| `type` | tinyint NOT NULL default 1, index | 1 HĐ · 2 PLBS · 3 PLG. Dữ liệu cũ tự là 1. |
| `parent_contract_id` | bigint nullable, index | Chứng từ cha trực tiếp: HĐ gốc, hoặc PLBS nếu là PLG lập trên PLBS. |
| `root_contract_id` | bigint nullable, index | HĐ gốc (type 1). Với HĐ thì NULL. Dùng để gom công nợ, báo cáo, tab Phụ lục. |
| `annex_seq` | int nullable | Số thứ tự phụ lục trong họ (PLBS hoặc PLG) của cha, để sinh mã. |
| `value_before_adjustment` / `value_after_adjustment` | decimal nullable | Ảnh chụp giá trị HĐ gốc trước/sau phụ lục **lúc phụ lục Có hiệu lực** (dùng cho bản in). Không ghi lúc nháp. |

- `quotation_id` UNIQUE giữ nguyên: PLBS có báo giá riêng (6.3); PLG để NULL (UNIQUE cho phép nhiều NULL).
- **Không có cột `payed_cost` ghi đè.** "Giá trị HĐ sau phụ lục" tính động bằng accessor/service: `HĐ gốc + Σ PLBS Có hiệu lực − Σ PLG Có hiệu lực`. Vá lỗi ERP L2 và mục 9.3 báo cáo 04.

### 6.2 Dòng PLG
PLG không chép bảng con kiểu HĐ. Thêm 1 bảng `hrm_contract_annex_decreases` (khuôn bảng con HĐ, `extends BaseModel`):

| Cột | Ý nghĩa |
|---|---|
| `annex_id` | PLG |
| `target_type` | `product` (`hrm_contract_product_prices`) · `gift` (`hrm_contract_promotion_gifts`) · `service` (`hrm_contract_service_items`) · `shipping` |
| `target_id` | dòng của chứng từ **cha** (NULL với `shipping`) |
| `qty` | SL giảm (hàng, quà) |
| `amount` | tiền giảm (vận chuyển); dịch vụ/chi phí giảm cả khoản như ERP |
| `snapshot` | json: tên, mã, ĐVT, đơn giá, VAT… lúc lập, để in và hiển thị |

Dòng cha thêm cột **`decreased_qty`** (hàng, quà) hoặc cờ **`is_decreased`** (dịch vụ/chi phí). `hrm_contracts.shipping_decreased` cộng dồn phần vận chuyển đã giảm. Các cột này **chỉ ghi khi PLG chuyển Có hiệu lực**, trong cùng transaction, sau khi kiểm lại giới hạn.

SL hiệu lực của dòng = `qty − decreased_qty`. SL gốc giữ nguyên, khác ERP (ERP trừ thẳng `quantity`). Nhờ vậy bản in HĐ gốc, HTHT và lịch sử vẫn đúng số ký ban đầu.

### 6.3 PLBS
PLBS là một dòng `hrm_contracts` đầy đủ: nhóm, dòng hàng, quà KM, dịch vụ, chiết khấu, tiến độ thanh toán, đợt giao, mẫu in, file, HTHT riêng.
- Nguồn tạo: **một báo giá mới**, như ERP. Điều kiện báo giá:
  - Trúng thầu, VNĐ, chưa lập HĐ/PL.
  - Cùng người lập.
  - Cùng khách hàng với HĐ gốc.
  - Kiểm ở BE.
- Dòng hàng chép từ báo giá như khi lập HĐ (dùng lại `ContractService::store`, rẽ nhánh theo `type`).
- Thông tin Bên A/Bên B, người ký, tài khoản, chức danh **kế thừa HĐ gốc ở BE** (khuôn ERP `copyDataFromParentContract`). FE gửi gì cũng bị đè.

## 7. Nghiệp vụ

### 7.1 Ai lập, lập khi nào
- **Người lập** = người lập HĐ gốc. Đồng nhất với HĐ HRM: lập không cần quyền, và chỉ người lập được thanh lý (27/11).
- Chứng từ cha phải ở **Có hiệu lực** hoặc **Đang thực hiện** (`EXPORTABLE_STATUSES`).
- PLBS: cha phải là HĐ gốc. Không lập PLBS từ PLBS (ERP cũng vậy).
- PLG: cha là HĐ gốc hoặc một PLBS (ERP có 193 dòng như vậy).
- Một cha có nhiều phụ lục, không giới hạn. Phụ lục khác đang chờ duyệt không chặn việc lập mới.
- BE kiểm lại các điều kiện trên ở: mở form (API lấy dữ liệu lập), lưu nháp, gửi duyệt, và lúc chuyển Có hiệu lực. Vá lỗi ERP 01-§8.1 và 02-L10.

### 7.2 Mã phụ lục
- PLBS: `{mã HĐ gốc}_PLBS{n}`.
- PLG: `{mã cha}_PLG{n}` (cha là PLBS ⇒ `…_PLBS2_PLG1`).
- `n` = max cùng họ của cha + 1. Không tái dùng số đã xoá. Sinh ở BE trong transaction có khoá dòng cha.
- Sửa phụ lục không đổi mã.

### 7.3 Form
**PLBS:** form HĐ hiện có, chế độ "phụ lục":
- Khối "Các bên ký kết" chỉ đọc, lấy từ HĐ gốc. Ô "Hợp đồng gốc" chỉ đọc, ô "Báo giá" chọn qua picker đã lọc theo 6.3.
- Bỏ tab Thực hiện (không có điều kiện hiệu lực hay thời hạn).
- Giữ các tab: Chi tiết HĐ, Giao hàng, Điều khoản thanh toán, Mẫu in, Đính kèm. Dòng cha vẫn nhập được Doanh số vượt trội và giảm giá như HĐ.
- Ô **Diễn giải** cho mọi loại khách (ERP chỉ cho khách tổ chức, lỗi 01-§8.7).
- Mẫu in: loại 7 thêm 2 loại con **"Phụ lục bổ sung"** và **"Phụ lục giảm"**. Chép sẵn mẫu ERP 97/91/96 giữ tên biến. Mẫu mặc định chọn theo loại khách (cá nhân/tổ chức), vá lỗi ERP luôn dùng mẫu tổ chức.

**PLG:** form mới gọn:
- Khối thông tin chỉ đọc từ cha, kèm ô Diễn giải.
- Các tab:
  - **Hàng hoá**: chọn dòng của cha, nhập "SL giảm".
  - **Quà KM**: chọn dòng quà của cha, nhập "SL giảm".
  - **Dịch vụ & Chi phí**: tích khoản chưa hạch toán để bỏ cả khoản.
  - **Vận chuyển**: ô "Giá trị giảm", chỉ hiện khi phí vận chuyển chưa hạch toán và còn > 0.
  - **Mẫu in**.
  - **Đính kèm**.
- Không có tiến độ thanh toán, không có HTHT (như ERP).
- Đơn giá, chiết khấu và VAT chép từ dòng cha, không sửa được.
- Bảng tổng: "Theo phụ lục giảm" và "Giá trị HĐ sau điều chỉnh" (tính động theo 6.1).

### 7.4 Giới hạn giảm (PLG)
```
còn giảm được = qty − decreased_qty − exported_qty − đang chờ xuất (YCXH/ĐNXK mở)
               − SL đang giảm ở các PLG khác của cùng dòng chưa kết thúc (Đang tạo → KH đã ký)
```
- PLG đang chờ **giữ chỗ** SL (vá ERP L3).
- Hàng lấy "đang chờ xuất" từ `ProductExportRequestService::contractRemainingByLine` hiện có. Quà lấy theo nguồn YCXH 22.
- Kiểm 3 lần: lưu, gửi duyệt, và lúc chuyển Có hiệu lực (vá ERP L4: hàng có thể đã xuất giữa chừng).
- Nhập vượt thì báo đỏ dưới ô và giữ nguyên số user gõ (form-validate). Không tự kéo về max như ERP.
- SL lẻ được phép nếu ĐVT cho phép. ERP chặn `min:1` (L15); HRM dùng `> 0`.
- Phải có ít nhất 1 dòng giảm, ở cả lưu và sửa (vá ERP L11).

### 7.5 Trạng thái và duyệt
- Dùng enum HĐ HRM: Đang tạo 3 · Không duyệt 13 · Chờ TP 2 · Chờ Pháp chế 14 · Chờ BGĐ 15 · Chờ KH ký 16 · KH đã ký 17 · Có hiệu lực 6 · Đóng 18.
- Phụ lục **không** đi vào các trạng thái Đang thực hiện, Hết hiệu lực, Gia hạn, Quyết toán hay Thanh lý.
- **KH đã ký ⇒ Có hiệu lực ngay**, chạy trong cùng request xác nhận (không chờ lệnh lịch). Lệnh `ActivateSignedContractsCommand` phải bỏ qua phụ lục.
- Người duyệt, quyền (3 mã Duyệt TP / Pháp chế / BGĐ), cờ Pháp chế khi sửa mẫu in, và điều kiện chuyển BGĐ (design-phase31) dùng **chung code HĐ**. Giá trị so hạn mức là **giá trị của chính phụ lục**.
  - PLG có miễn hạn mức giá trị không (ERP miễn)? Đây là việc cho builder (mục 10).
- Mỗi bước Duyệt / Không duyệt / Chuyển đều **ghi lịch sử kèm lý do** (vá lỗi ERP 01-§8.3, mất lý do Không duyệt).
- Thông báo theo `notification-convention`, prefix `[HDB]`, tên đối tượng là mã phụ lục, deep-link về màn chi tiết phụ lục.
- **Hủy duyệt / Đóng** phụ lục: như HĐ, chỉ từ Chờ KH ký, lý do bắt buộc.
- **Đóng HĐ gốc** ⇒ mọi phụ lục chưa Có hiệu lực chuyển Đóng.

### 7.6 Khi phụ lục Có hiệu lực
**PLBS:**
- Được lập YCXH 21, YCXH 22 (quà) và hạch toán dịch vụ/chi phí trên **chính PLBS**.
- SL còn xuất tính theo dòng của PLBS.
- **Bút toán và công nợ ghi về HĐ gốc** (`root_contract_id`), khuôn ERP `ProductExportsController.php:899`.
- HTHT riêng, kế thừa phòng thực hiện, quy chế đã duyệt và TNDN của HTHT HĐ gốc (ERP `FirmSupportAccountingService.php:88-93, 586-597`).

**PLG:**
- Ghi `decreased_qty`, `is_decreased`, `shipping_decreased` vào cha (6.2).
- Không sinh bút toán hay chứng từ hạ nguồn.

**Cả hai:** chụp `value_before_adjustment` / `value_after_adjustment`, rồi ghi lịch sử lên **HĐ gốc** ("Phụ lục … có hiệu lực").

### 7.7 Ảnh hưởng HĐ gốc
| Việc trên HĐ gốc | Quy tắc |
|---|---|
| Thanh lý (`ContractService::liquidate`) | Chặn khi còn phụ lục chưa kết thúc (Đang tạo, chờ duyệt, Không duyệt, Chờ/Đã KH ký). Câu báo nêu mã phụ lục. Kiểm quà KM (`ContractPromotionService`) tính cả quà của PLBS, và dùng SL sau giảm. Đây là lối thoát cho HĐ còn quà khách không nhận. |
| Hủy duyệt / Đóng HĐ gốc | Chặn khi đã có phụ lục Có hiệu lực. |
| Xoá HĐ gốc | Không xảy ra (HĐ có phụ lục đã qua Có hiệu lực). |
| Tab "Xuất hàng" HĐ gốc | Hiện cả dòng của PLBS (nhóm theo phụ lục) và cột SL sau giảm (chỉ hiện khi HĐ có dòng bị PLG giảm — Q10). |
| Giá trị HĐ (chi tiết, danh sách, in, thanh lý) | Thêm "Giá trị sau phụ lục" (6.1). Cột cũ giữ nguyên. |

### 7.8 Danh sách / chi tiết / sửa / xoá / in
- **Menu "Phụ lục hợp đồng"** (sale hub, cạnh "Hợp đồng (dự án TKT)"). Khuôn list-page.
  - Cột: Số phụ lục · Loại · HĐ gốc · Khách hàng · Giá trị phụ lục · Người lập · Ngày lập · Người duyệt · Trạng thái.
  - Lọc: loại, trạng thái, HĐ gốc, khách hàng, người lập, khoảng ngày.
  - Phạm vi xem 4 cấp **dùng lại đúng mã quyền xem HĐ** ("Xem tất cả / theo công ty / phòng ban / bộ phận Hợp đồng bán hàng") + phụ lục mình lập. Ẩn Đang tạo của người khác. "Xem hợp đồng ẩn giá" áp như HĐ.
- **Danh sách HĐ hiện có** lọc `type = 1`.
- **Tab "Phụ lục"** ở chi tiết HĐ (và chi tiết PLBS, để thấy PLG con):
  - Bảng các phụ lục: mã, loại, giá trị, trạng thái.
  - Nút "Lập phụ lục bổ sung" / "Lập phụ lục giảm" khi đủ điều kiện 7.1 (ẩn khi không đủ).
  - Mục "Lập phụ lục giảm" cũng có ở ⋮ danh sách HĐ.
- **Chi tiết phụ lục**: tiêu đề `Chi tiết phụ lục: {mã}`. Hành động khớp danh sách (CLAUDE.md).
- **Sửa / Xoá**: người lập, trạng thái Đang tạo hoặc Không duyệt (như HĐ). Xoá PLBS trả báo giá về Trúng thầu.
- **In**: dùng `ContractPrintModal` / `contractPrintMixin`.
  - Biến riêng: `SO_PHU_LUC`, `SO_HOP_DONG_GOC`, `NGAY_KY_HOP_DONG_GOC`, giá trị trước/sau điều chỉnh. PLG in cả hàng, quà, DV/chi phí, vận chuyển (ERP chỉ in hàng, L9).
  - In có gate phạm vi xem (vá route in công khai của ERP).
- **Excel danh sách**: theo `export-excel`.

## 8. Rà các nơi đọc `hrm_contracts` (phần đắt nhất)

Mọi chỗ đọc `hrm_contracts` hoặc entity `Contract` ngoài test (~100 file, khảo sát 04 §8.2) được xếp vào 1 trong 3 nhóm, ghi vào bảng kiểm trong plan:

1. **Chỉ HĐ gốc (`type = 1`)**: danh sách HĐ, picker HĐ ở thu tiền / ĐNTT / điều chỉnh công nợ / khai báo công nợ đầu kỳ, cảnh báo hết hiệu lực, lệnh kích hoạt / hết hạn, meeting, thanh lý, quyết toán, thưởng, mọi chỗ coi bản ghi là "một HĐ".
2. **Gom về HĐ gốc qua `root_contract_id`**: công nợ, bút toán, sổ chi tiết, ngày bàn giao, "Theo dõi thực hiện HĐ" (`MonitorContractImplement/Sources/HrmContractSource`), "Doanh số tiêu chuẩn" (`RevenueStandardContract/HrmContractSource`), BGNT, SL đã giao, lắp đặt.
3. **Phụ lục là chứng từ riêng**: YCXH 21/22 (picker có PLBS Có hiệu lực, không có PLG), hạch toán dịch vụ, HTHT, xuất giữ, bán hàng mượn.

Mỗi chỗ nhóm 1 thêm ca test "phụ lục không lọt". Mặc định **an toàn**: thêm global scope/scope rõ ràng `onlyContracts()` dùng ở nhóm 1. Không dùng global scope ẩn trên model (dễ làm vỡ nhóm 2/3 im lặng). Builder quyết cách cụ thể (mục 10).

Doanh số / thưởng: PLBS cộng (qua HTHT riêng), PLG trừ theo SL đã giảm. ERP không bao giờ trừ PLG ở báo cáo doanh số (lỗi 04-§9.1); HRM làm đúng ở các báo cáo HRM đã port.

## 9. Lỗi ERP vá trong HRM (không chép theo)
- `payed_cost` bị ghi đè khi lưu nháp ⇒ tính động (6.1).
- Không kiểm điều kiện ở `create`/`store`/duyệt ⇒ kiểm BE 3 lần (7.1, 7.4).
- Duyệt / Không duyệt không ghi lịch sử và mất lý do ⇒ ghi đủ (7.5).
- PLG chờ duyệt không giữ SL; duyệt không kiểm lại phần đã xuất ⇒ 7.4.
- PLG bỏ sót PLG trước khi tính "giá trị trước điều chỉnh" (L1) ⇒ một hàm tính chung.
- `dd($e)`, route in công khai, xoá lỗi redirect route không tồn tại, nút chết, mẫu in luôn tổ chức, Diễn giải chỉ khách tổ chức, ghi chú dòng không lưu, `min:1` chặn SL lẻ.
- Quà KM của PLBS bị bỏ qua khi kiểm thanh lý (04-§4.3) ⇒ tính cả.

## 9b. Điểm controller tự chốt sau builder check (27/11, user xem lại được)
- **Hàng lắp ráp cha–con (Phase 29) — user chốt 28/11: "phụ lục chỉ liên quan tới hàng cấp cha, cấp con chỉ để phục vụ sản xuất nội bộ".**
  - Form, danh sách dòng, bản in, giá trị của PLBS và PLG **chỉ có dòng cha**. Dòng con không hiện, không nhập, không in, không tính tiền ở phụ lục.
  - PLG chỉ chọn được dòng cha. `decreased_qty` chỉ ghi ở dòng cha; không ghi gì vào dòng con.
  - Phần con còn phải xuất/lắp (nội bộ) tự suy theo SL hiệu lực của cha (`qty − decreased_qty`) × định mức, trong `contractRemainingByLine` / `sharedParentRemaining`.
  - Giới hạn giảm của dòng cha dùng đúng 2 hàm đó (đã trừ phần cha đã xuất/lắp).
  - PLBS: dòng con vẫn chép từ báo giá như HĐ để phục vụ xuất/lắp nội bộ, nhưng ẩn khỏi form/in phụ lục.
- **ERP**: rà cả các file ERP TanPhatDev đọc `hrm_contracts` (`git grep` trong `app/` ra 6 file: xuất kho, YC xuất kho, chuyển kho, hạch toán DV…), xếp nhóm như mục 8.
  - Thêm repo ERP vào phạm vi plan.
  - Phải hỏi phép riêng lúc code.
- **Kỳ trừ doanh số/thưởng của PLG**: trừ vào **kỳ PLG có hiệu lực** (ngày Có hiệu lực). Không sửa số các kỳ đã chốt.
  - Thưởng đã chi không thu hồi tự động. Kỳ sau bù trừ âm theo cách báo cáo đang làm với hàng trả lại.

## 10. Để builder quyết (ghi rõ trong plan khi chọn)
- PLG có miễn hạn mức giá trị TP như ERP (`max_value_contract`) không. Đề xuất: **miễn** (giảm thì không tăng rủi ro).
- Cách cài "chỉ HĐ gốc" (scope tường minh vs điều kiện tại chỗ) và thứ tự rà file.
- Cấu trúc form PLBS: dùng lại trang `create/edit` HĐ với cờ `mode=annex`, hay trang riêng bọc component.
- Đặt tên route/API (`/assign/contracts/{id}/annexes`, `/assign/contract-annexes`).
- Số phase con và thứ tự, ví dụ:
  1. DB + model + giá trị sau phụ lục + chặn lọt.
  2. PLG.
  3. PLBS.
  4. Hạ nguồn + báo cáo.
  5. In + danh sách.

## 11. Việc ngoài luồng (phát hiện khi làm Phase 40, KHÔNG sửa trong đợt — rà trước khi merge prod)
Ghi 29/11/2026 từ kiểm tay ERP 40.19 (`.superpowers/sdd/plan-hop-dong/task-40.19-erp-check.md`). Cả 2 lỗi có sẵn, không do phụ lục.

| # | Ở đâu | Lỗi | Đã kiểm bằng | Hướng sửa (chưa chốt) |
|---|---|---|---|---|
| N1 | ERP `resources/views/warehouse/product_export_requests/show.blade.php` | Chi tiết YCXH loại **20 – Xuất sản xuất theo hợp đồng** (hàng con) và **21 – Xuất bán hợp đồng** (hàng cha) của HĐ HRM **không hiện dòng hàng** — khối "Chi tiết" trống. View chỉ có `card-block` cho phiếu trả (is_return) / loại 99 – Xuất khác, 7 – Xuất điều chuyển kho chi nhánh, 12 – Xuất hàng gửi, 18 – Xuất sản xuất, 19 – Xuất thực hiện hợp đồng / phiếu mượn (is_borrow) / 8 – Xuất khuyến mại hợp đồng nguyên tắc / 11 – Xuất bán (HĐDV) / phiếu bán (is_sale); origin/gop_db chỉ thêm loại 22 – Xuất khuyến mại hợp đồng vào ô Hợp đồng (tên loại theo `ExportModel::TYPES`). | Mở YCXH của PLBS trên rehearsal và YCXH 44689 của HĐ thường 734: cả hai trống | **29/11 user chốt hướng: KHÔNG sửa màn ERP** — luồng xuất HĐ HRM làm trọn ở HRM, ERP loại phiếu 20/21/22 ra (nối tiếp Phase 39 ERP Task 5 "ERP chỉ xem", nhánh `gop_db-p39-luong-xuat-tron-hrm` chưa push). Phương án cũ: thêm khối chi tiết cho 20 – Xuất sản xuất theo HĐ / 21 – Xuất bán HĐ / 22 – Xuất khuyến mại HĐ (theo khuôn khối is_sale). Hoặc bỏ màn này nếu YCXH HĐ HRM chỉ xem ở HRM (chủ trương đưa sang HRM). |
| N2 | HRM `POST /product-export-requests/{id}/warehouse-export-requests` (lập ĐNXK) | Không gửi `bear_the_shipping` ⇒ 422 trả nguyên câu SQL `Column 'bear_the_shipping' cannot be null` (lộ cấu trúc DB). | Gọi API thẳng trên rehearsal. FE có luôn gửi khoá này không: **chưa kiểm** | Validate `bear_the_shipping` boolean (mặc định false) ở request; không trả `$e->getMessage()` của QueryException ra client. |
