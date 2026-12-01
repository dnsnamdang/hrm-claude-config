# Phase 37 — Giảm giá trên Hợp đồng bán theo logic Báo giá (đợt giảm giá, việc 2)

Ngày: 20/11/2026 · Nhánh: `gop_db-hd-giam-gia` (tách từ `gop_db-xuat-hang-cha-con`, cả hrm-api + hrm-client) · Trạng thái: **CHỜ DUYỆT, chưa code**

## 1. Mục đích
Trên HĐ (Tạo + Sửa), nhân viên sửa được giảm giá ở cả 2 phương thức với **cùng logic màn Báo giá**: GG mặt hàng nhập %/₫ từng dòng;
GG tổng sửa được các khoản GG tổng + phân bổ xuống từng dòng, có công cụ hỗ trợ phân bổ; không cho gửi duyệt khi phân bổ lệch tổng.

## 2. Hiện trạng (đã kiểm 20/11)
- Form HĐ (`pages/assign/contracts/_id/edit.vue:408-418`): dòng cha HH có 1 ô — method 1 sửa `discount_amount` (₫/đv), method 2 sửa
  `allocated_discount_amount` (từ `a7d800aa1` 13/08; thử HĐ 10503 lưu được). GG(%) chỉ hiển thị. Dòng DV/CP và vận chuyển: chỉ đọc.
  Không có "Còn", "Chênh lệch", nút phân bổ.
- Khoản GG tổng (`hrm_contract_discounts`) chỉ ghi lúc lập (`ContractService::createFromQuotation` 3.4); `update()` bỏ qua `discounts`.
- Tổng GG HĐ = Σ GG dòng (`recomputeTotals`), không so với Σ khoản GG khai báo ⇒ lệch không bị chặn
  (thử: phân bổ 10.270.215,43 vs khai 10.000.000, lưu được).
- **Lỗi có sẵn:** `hrm_contracts` không có `shipping_allocated_discount`; báo giá GG tổng phân bổ cho phí vận chuyển ⇒ HĐ mất phần đó.
  Dữ liệu hiện 0 ca.
- Báo giá: quyền "Cho phép thêm giảm giá trong báo giá" chỉ dùng ở màn Báo giá; báo giá cũng không chặn lệch khi gửi duyệt (ngoài phạm vi).

## 3. Quyết định đã chốt (user 20/11)
- Phương án 3: sửa được khoản GG tổng trên HĐ + chặn gửi duyệt khi lệch.
- **Quyền: HĐ KHÔNG kiểm quyền giảm giá** — ai sửa được HĐ (quyền Sửa HĐ + trạng thái Đang tạo / Không duyệt, `canEditLines` hiện có)
  là sửa được giảm giá ở cả 2 phương thức.
- **Logic giảm giá giống Báo giá.**
- Sửa luôn lỗi mất phân bổ GG vận chuyển (migration thêm cột, hỏi riêng trước khi chạy).

## 4. Thiết kế
### 4.1 Chung
- Không đổi phương thức GG trên HĐ (giữ theo báo giá nguồn). HĐ lập từ báo giá "Không GG" ⇒ không có ô giảm giá (như hiện nay).
- Chỉ dòng **cha** HH (dòng con là thành phần, như báo giá). Dòng DV/CP + dòng vận chuyển: sửa được như báo giá.
- Màn Xem (`index.vue`): hiển thị khối khoản GG tổng (chỉ đọc).

### 4.2 GG mặt hàng (method 1) — bám `quotations/_id/edit.vue:840-860`
- Mỗi dòng cha HH + dòng DV/CP: 2 ô **GG(%)** và **GG(₫/đv)**, sửa ô này tự quy ô kia theo đơn giá bán.
- Lỗi dưới ô: "GG không được lớn hơn đơn giá bán"; % ngoài 0–100 báo đỏ (không tự kéo về).
- Phí vận chuyển: ô GG vận chuyển (`shipping_discount`) như báo giá.

### 4.3 GG tổng (method 2) — bám `quotations/_id/edit.vue:580-590, 864-867, 1131, 1200-1270, 1348, 2459-2530, 3568-3660`
- Khối **"Giảm giá tổng đơn hàng"** dưới bảng hàng: bảng khoản GG (Loại GG · Kiểu %/₫ · Giá trị · Thành tiền GG · Xoá), "Thêm khoản GG",
  dòng Tổng GG. Danh mục loại: `assign/discount_types/getAll?quotation_id=`. % quy ra tiền: base = Σ thành tiền trước VAT
  (HH + DV + CP, giá bán × SL, không cộng vượt trội) + phí vận chuyển — y báo giá (`qdAmountValue`).
- Bảng hàng: cột **"GG phân bổ tự động"** (chỉ đọc) + cột **"Phân bổ GG"** (ô nhập, tiêu đề "Còn: X") ở dòng cha HH, dòng DV/CP và
  dòng vận chuyển (`shipping_allocated_discount`).
- Dòng "Đã phân bổ X / Y ✓" (xanh) / "— Chênh lệch: Z" (đỏ); nút **Phân bổ tự động** (xác nhận, ghi đè) + **Xóa phân bổ** (xác nhận, về 0).
- Phân bổ tự động = thuật toán báo giá `autoAllocationMap`: chia Y theo tỷ lệ giá bán × SL trên HH + DV/CP + vận chuyển, tính theo xu,
  dư chia Largest Remainder (khớp tuyệt đối). Khớp khi |X − Y| < 1 đ.
- Đổi giá trị khoản GG / vượt trội không đổi base (base không gồm vượt trội) ⇒ không cần cờ "phân bổ lại".

### 4.4 Lưu / gửi duyệt (BE)
- `create` / `update` nhận thêm: `discounts[]` (method 2, thay toàn bộ; validate như `QuotationStoreRequest`), GG dòng DV/CP
  (`service_adjustments[]`), `shipping_discount` (method 1) / `shipping_allocated_discount` (method 2). Mở rộng `setLineAdjustment`
  cho method 1 nhận `discount_percent` + `discount_amount` (đã có), DV/CP tương tự.
- Chặn: GG dòng ≤ đơn giá (đã có `assertLinesNonNegative`, mở rộng cho DV/CP + vận chuyển); không kiểm quyền giảm giá.
- **Gửi duyệt**: method 2 lệch ≥ 1 đ ⇒ chặn (cùng chỗ kiểm bắt buộc Phase 31): "Tổng phân bổ giảm giá (X) chưa khớp tổng giảm giá (Y).
  Vui lòng phân bổ lại trước khi gửi duyệt." FE báo dưới khối GG + mở tab Chi tiết. Lưu nháp: cho lệch.
- `recomputeTotals`: thêm `shipping_allocated_discount` vào dòng vận chuyển khi method 2.
- Migration: `hrm_contracts.shipping_allocated_discount` decimal(18,2) default 0; `createFromQuotation` chép từ báo giá.
- Lịch sử HĐ: ghi thay đổi khoản GG + GG dòng DV/CP + GG vận chuyển (cũ → mới) theo khuôn Lịch sử chuẩn 17/11.

### 4.5 Ảnh hưởng
- Điều kiện chuyển BGĐ (Phase 31), HTHT, báo cáo lãi lỗ, bản in đọc tổng / GG dòng ⇒ tự theo số mới, không đổi công thức.
  Riêng HTHT dòng vận chuyển (Phase 25 `value_discount = shipping_discount`) phải cộng thêm `shipping_allocated_discount` — kiểm khi code.
- Bản in HĐ (`ContractPrintService`) — kiểm có dùng GG vận chuyển không, cùng chỉnh nếu có.

## 5. Phạm vi file (dự kiến)
- hrm-client: `pages/assign/contracts/_id/edit.vue` (+ có thể tách `components/ContractOrderDiscountBlock.vue`), `_id/index.vue`,
  `components/contract-form.scss`.
- hrm-api: 1 migration; `ContractService` (create/update/submit/recompute/setLineAdjustment), `ContractStoreRequest`/`ContractUpdateRequest`,
  `Contract` entity ($fillable/cast), `DetailContractResource`, `SystemLogService`, `ContractSupportAccountingService` (dòng VC),
  `ContractPrintService` (nếu dùng GG VC); test PHPUnit mới.
- Worktree: `wt-hd-giam-gia/hrm-api` (mới, nhánh `gop_db-hd-giam-gia`); API :8060 chuyển sang worktree này khi kiểm.

## 6. Để builder tự quyết
Tách component hay viết trong edit.vue; tên biến; vị trí nút trong khối (theo khuôn báo giá); tái dùng hàm tính từ báo giá bằng util chung
nếu tách được mà không sửa hành vi màn báo giá (sửa hàm dùng chung ⇒ hỏi trước).

## 7. Kết quả triển khai & toàn bộ vấn đề (20–21/11/2026)

Nhánh `gop_db-hd-giam-gia` (worktree `wt-hd-giam-gia`, tách từ `gop_db-xuat-hang-cha-con` @ api ede855d09 · client 686b2e23a),
merge về `gop_db-xuat-hang-cha-con` 21/11 (commit xem §7.7). Ledger chi tiết: `plan.md` mục "Ledger Phase 37".

### 7.1 Đã làm
- Đóng/mở 2 card "Thông tin hợp đồng" + "Các bên ký kết" ở màn Xem / Sửa / Lập HĐ (lỗi nằm trong khối thu gọn ⇒ tự mở khối).
- HĐ sửa giảm giá ở cả 2 phương thức, logic copy Báo giá, KHÔNG kiểm quyền giảm giá:
  - GG mặt hàng: % ⇄ ₫/đv cho dòng cha HH, dòng DV/CP, dòng vận chuyển (mới hiện trên bảng: "C — Chi phí vận chuyển").
  - GG tổng: khối "Giảm giá tổng đơn hàng" (`ContractOrderDiscountBlock.vue`), cột phân bổ, "Còn: X", nút Phân bổ tự động / Xóa phân bổ
    (thuật toán Largest Remainder theo xu — `utils/discountAllocation.js`).
  - Lưu nháp cho lệch; Gửi duyệt chặn khi |phân bổ − khoản GG| ≥ 1 đ (FE + BE khoá `discount_allocation`). Gửi duyệt từ màn Xem bị lệch
    ⇒ toast + chuyển sang Sửa + lỗi dưới khối.
  - HĐ "Không GG" (báo giá nguồn không giảm giá) ⇒ không có ô giảm giá (FE + BE bỏ qua mọi khoá giảm giá).
- Sửa lỗi cũ mất GG phân bổ vận chuyển: migration `2026_11_20_000001_add_shipping_allocated_discount_to_hrm_contracts`
  (thêm cột `hrm_contracts.shipping_allocated_discount` decimal(18,2) default 0) — **đã chạy vào `hrm_erp_rbac_rehearsal`**,
  CHƯA chạy ở hrm_crm / prod (deploy phải chạy migrate). Accessor `Contract::shipping_discount_total` (GG tổng ⇒ phần phân bổ;
  GG mặt hàng / Không GG ⇒ `shipping_discount`) — dùng ở tính tổng, bản in, HTHT, hạch toán dịch vụ.
- Lịch sử HĐ ghi thay đổi khoản GG, GG dịch vụ, GG vận chuyển; ẩn giá thì không lộ số.

### 7.2 Review cuối (subagent opus) — đã sửa
- I-1: HĐ "Không GG" vẫn sửa được giảm giá ⇒ chặn FE (`canEditDiscount`) + BE (`applyDiscountEdits` return sớm).
- I-2: GG vận chuyển của HĐ GG tổng tính lệch Báo giá ⇒ accessor theo đúng `QuotationService::shippingDiscount`.
- Gửi duyệt từ màn Xem bị kẹt khi chỉ lệch phân bổ ⇒ thêm nhãn `discount_allocation` vào `contractSubmitErrors.js`.

### 7.3 Minor sau review — đã sửa 21/11 (user: "sửa lỗi")
1. `discount_type_id` không tồn tại vẫn lưu (API trả 200, id rác) ⇒ rule `exists:discount_types,id`, trả 422 đúng ô.
2. Lịch sử khoản GG khoá theo vị trí (xoá khoản giữa ghi "sửa + xoá") ⇒ Sửa đồng bộ khoản theo `id` (`syncOrderDiscounts`),
   FE giữ id, lịch sử khoá `d-<id>`. Lập vẫn tạo mới (id gửi lên là của báo giá).
3. Màn Lập đổi báo giá không nạp lại danh mục loại GG; bỏ chọn không reset khối GG ⇒ reset khi nạp báo giá / bỏ chọn.
   Ghi chú: hiện UI chỉ có nút "Đổi", chưa có thao tác bỏ chọn.
4. Khoản GG % gửi `amount_value` cũ ⇒ BE tính lại = round(base × % / 100, 2), base = Σ giá bán × SL HH cha + DV/CP + phí VC.
5. GG % dòng hàng làm tròn 2 số lẻ khi gửi ⇒ gửi đúng % đang có (cột DB decimal(10,4)).
6. Lưu nào cũng kiểm GG DV/VC ⇒ HĐ cũ có số sai sẵn bị chặn lưu dù sửa ô khác ⇒ chỉ kiểm dòng/ô thực sự đổi (`isDirty`),
   preload DV (hết N+1). `assertLinesNonNegative` về lại chỉ dòng hàng.
7. FE chặn GG ₫ > đơn giá bán, BE chặn theo đơn giá + vượt trội ⇒ BE chặn như FE + Báo giá (`lineDiscountOverError`), chỉ khi giá trị đổi.

### 7.4 Quyết định tự đưa ra (cần user xác nhận)
- Không commit từng task (memory: user tự báo commit).
- Test gọi `update()` luôn kèm `code_input` (form thật luôn gửi; thiếu ⇒ mã HĐ sinh lại — hành vi có sẵn).
- Khoá phân bổ dòng hàng dùng `_key` thay `id` (màn Lập dòng chưa có id).
- GG vận chuyển: GG tổng chỉ lấy phần phân bổ; GG mặt hàng / Không GG lấy `shipping_discount`. Nếu sai: HĐ GG tổng còn
  sót `shipping_discount` > 0 sẽ ra tổng khác (rehearsal 0 ca).
- Minor 7: căn BE theo FE/Báo giá (≤ đơn giá bán) chứ không nới FE theo "đơn giá + vượt trội". Nếu sai: dòng có vượt trội
  không giảm quá đơn giá gốc được.

### 7.5 Vấn đề ngoài luồng (ghi lại, chưa sửa)
- Sao chép báo giá làm mất "Người liên hệ" (phải chọn lại trước khi gửi duyệt).
- Giá trị phân bổ GG có thể lưu số lẻ (xu) do phân bổ theo xu.
- BG rác 547 / 549 (BG-2026-00547 / 00548) đang Trúng thầu trên rehearsal — chưa hủy chốt (chờ user).
- Migration index Phase 30 `2026_11_10_000001_add_contract_indexes_for_export_progress.php` còn untracked ở `wt-hop-dong-ban` (hỏi riêng).
- Cổng tester hrm_crm không có realtime (`SOCKET_URL=http://127.0.0.1:8890`, không có socket server, 8 bộ trên VPS dev chung Redis +
  tiền tố `hrm_database_` ⇒ bật lên sẽ lẫn thông báo giữa các bộ). **ĐÃ SỬA 21/11** (user "1, làm"): hrm-api `7c16a8bba` (nhánh
  gop_db-xuat-hang-cha-con, đã push) — tiền tố Redis đọc `REDIS_PREFIX` ở `config/database.php` + `server_node/server.js` (mặc định
  giữ `hrm_database_`); VPS hrm_crm: `.env` api thêm `REDIS_PREFIX=hrm_crm_database_` + `SOCKET_PORT=8890` (bản sao
  `.env.bak_truoc_socket_20261121`), `npm install --production` server_node, pm2 erp_tpe `hrm-crm-socket-8890` (Node 14, cwd hrm-api,
  đã `pm2 save`), client `SOCKET_URL=https://hrm-crm.eteksofts.com` + build lại (Node 14, 08:19). Kiểm: websocket wss nối được; tin
  phát kênh `hrm_crm_database_user_notification_13` tới trình duyệt, kênh cũ `hrm_database_` 0 người nghe.
  Còn treo: socket `demothanhan-socket-8892` (thanhan2) vẫn nghe chung tiền tố `hrm_database_` với các bộ khác.
- DB hrm_crm chỉ có 1 HĐ (id 1, "Không GG", status 13) ⇒ tester phải lập HĐ từ báo giá GG mặt hàng / GG tổng mới kiểm được Phase 37.
- Test fail có sẵn, không do Phase 37: `ContractHthtStepFlowTest` (6E + 1F), `ContractProfitAnalysisTest` (1F).
  Chập chờn khi chạy chuỗi: `ContractViewSupportAccountingFlagTest`, `ContractGuaranteeExecutionBaseTest` (chạy riêng OK).

### 7.6 Kiểm thử
- PHPUnit: `ContractDiscountEditTest` 19 ca, `ContractShippingDiscountTest` 4 ca, `ContractHistoryLogTest` 6 ca — xanh.
  22 file `Contract*Test`: 20 OK, 2 fail có sẵn như trên.
- Playwright (:3060 / :8060, DB rehearsal): HĐ 10502 (GG mặt hàng), 10503 (GG tổng), 3443 (Không GG), màn Lập BG 547/549.
- Dữ liệu test HĐ 10502 / 10503 khôi phục về gốc (174,090,600 / 170,175,600, Đang tạo).

### 7.7 Commit / merge (21/11)
- Nhánh `gop_db-hd-giam-gia`: api `6ba873519` · client `5946f76d2`.
- Merge `--no-ff` vào `gop_db-xuat-hang-cha-con` (worktree `wt-hop-dong-ban`): api `b57f68ac2` · client `ddd2ecf3e`.
  Không xung đột; chạy lại 3 bộ test giảm giá trên nhánh đã merge: xanh (19 + 4 + 6 ca).
- ĐÃ PUSH 21/11 lên origin/gop_db-xuat-hang-cha-con (api ede855d09..b57f68ac2 · client 686b2e23a..ddd2ecf3e). ĐÃ DEPLOY dev hrm_crm 21/11 (api `b57f68ac2` · client `ddd2ecf3e`, kéo kèm Phase 30 + 4 fix 17/11); migration `2026_11_20_000001_add_shipping_allocated_discount_to_hrm_contracts` đã chạy (--path, batch 457). https://hrm-crm.eteksofts.com 200. Playwright 21/11 trên cổng tester (chỉ xem, không lưu): màn Xem HĐ 1 + màn Lập — 2 card đóng/mở được (194→38→194 px, 236→38 px), HĐ "Không GG" không có ô giảm giá, không lỗi JS / API 5xx. Prod TPE: chưa (theo gop_db).
