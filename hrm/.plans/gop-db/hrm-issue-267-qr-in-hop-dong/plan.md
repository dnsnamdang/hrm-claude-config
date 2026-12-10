# In hợp đồng luôn có QR sau khi TP duyệt + QR không đè nội dung (issue HRM #267 · ISS-202612-0165) — @khoipv

Nguồn: issue 267 trên hrm.eteksofts.com (`/assign/issues?open_issue=267`), người giao: Đào Thị Thúy (tin nhắn 15:04 09/12), hạn 17:30 09/12, ưu tiên critical.
Yêu cầu: "Hợp đồng bán hàng: Sau khi trưởng phòng duyệt in hợp đồng luôn có mã QR" — 4 màn: `/assign/contracts`, `/customer-care/wr-service-contracts?type=all`, `/assign/principle-contracts`, `/assign/principle-orders`.
Bổ sung (anh NamDang, 14:58 09/12, ảnh chụp): QR đang chèn lên nội dung in → đẩy QR lên góc cao.

## Phase 1 — Sửa (09/12)
- [x] 09/12 Khảo sát: QR chỉ có ở HĐ bán (`ContractPrintService::render()` trả `qr`, FE `utils/print/pagedContract.js::buildContractHtml` vẽ). HĐNT (`type=4`) và ĐHNT (`type=6`) là vỏ của màn DS HĐ bán ⇒ in qua cùng service. HĐ SC-BH (`wr-service-contracts`) in qua `reportPrintPreviewMixin` + `WrServiceContractPrintService`, CHƯA có QR.
- [x] 09/12 BE `ContractPrintService`: bỏ `QR_STATUSES` (chỉ Có hiệu lực/Đang thực hiện/Quyết toán) → `NO_QR_STATUSES` = Đang tạo (3) · Chờ TP duyệt (2) · Không duyệt (13); mọi trạng thái khác có QR.
- [x] 09/12 FE `buildContractHtml`: QR `top: -10mm` (lên lề trên 12mm, chỉ lấn 2mm vào vùng chữ), giữ `right: 0` để Paged.js không coi là tràn cột.
- [x] 09/12 `php -l` + parse babel `pagedContract.js` OK. Chưa mở trình duyệt xem bản in.
- [x] 09/12 Chụp bản xem trước ở local (dữ liệu in dựng tạm, không ghi DB): QR 12mm `top:-10mm` vẫn chạm viền trên khung letterhead 2mm.
- [x] 09/12 User chốt "cho hẳn ra ngoài": QR thu còn 10mm, `top: -11mm` ⇒ cách mép giấy ~1,3mm, đáy QR cách đầu vùng chữ ~0,7mm, không chạm viền bảng (đã chụp lại xác nhận).
- [x] 09/12 Commit + push gop_db: api 7e56d0819, client 4b313ff83.

## Phase 2 — QR cho HĐ dịch vụ SC-BH + rà các loại HĐ khác (09/12)
- [x] 09/12 BE `WrServiceContract::NO_QR_STATUSES` = Hủy (0) · Đang tạo (1) · Chờ duyệt (2) · Không duyệt (11); `WrServiceContractController::printData` trả thêm `qr`. Chỉ loại HĐ (type 1) — endpoint in chỉ nhận type 1.
- [x] 09/12 FE tách `prependPrintQr(html, path)` khỏi `buildContractHtml` (utils/print/pagedContract.js, hành vi HĐ bán giữ nguyên); mixin riêng `pages/customer-care/wr-service-contracts/components/wrServiceContractPrintMixin.js` (`openWrContractPrint`) — KHÔNG sửa `reportPrintPreviewMixin` dùng chung. Gắn vào nút In ở danh sách + màn chi tiết/form HĐ dịch vụ.
- [x] 09/12 Rà HĐNT (type 4) / ĐHNT (type 6): in qua cùng `ContractPrintService` ⇒ đã có QR. Lỗi phát hiện: tab "Mẫu in" màn chi tiết (`contracts/_id/index.vue`) + màn Hỗ trợ hạch toán (`support-accounting.vue`) không truyền `qrPath` ⇒ QR của HĐNT/ĐHNT trỏ `/assign/contracts/{id}` (sai màn). Sửa: truyền `hrmContractPath(id, type)`.
- [x] 09/12 Kiểm: tinker HTTP kernel HĐDV 6431 (Đóng) ⇒ `qr=true`; Playwright local gài response (tài khoản local không có quyền xem HĐDV) ⇒ popup xem trước có QR 10mm góc trên phải, chia 3 trang OK. Parse vue-template-compiler + babel 6 file OK.
- [x] 09/12 Commit + push gop_db: api d24e4dab0, client 6dc66352f.

## Phase 3 — QR in ra giấy không quét được (10/12)
Báo lỗi (ảnh chụp bản in, 14:03 10/12): "mã QR nhìn trên PM rất rõ, in ra k thấy gì".
- [x] 10/12 Nguyên nhân: QR 10mm, mã v4 33 ô + viền 1 ⇒ mỗi ô ~0,29mm ⇒ máy in văn phòng in thành vệt xám. SVG đã có sẵn `shape-rendering="crispEdges"` ⇒ chỉ còn cách làm QR to lên.
- [x] 10/12 User chọn hướng 1 (ban đầu bấm nhầm, sau đó bảo "thử làm cách 1 rồi cho xem ảnh"): `prependPrintQr` thêm khối đệm cao 12mm ở đầu nội dung (chỉ trang 1, chỉ khi có QR). QR 18mm (~0,46mm/ô) treo trong khối đệm, `top:-7mm` ⇒ cách mép giấy 5mm, đáy cách chữ 1mm. Áp dụng cho HĐ bán / HĐNT / ĐHNT / PLG + HĐ dịch vụ SC-BH (cùng hàm).
- [x] 10/12 Chụp ảnh trước/sau bằng trang A4 dựng tay (lề 12×10mm, mẫu in id 111 ở local, Chromium headless). KHÔNG qua popup Paged.js vì FE local không chạy.
- [x] 10/12 User đổi ý (gửi ảnh bản in mẫu có QR nằm trong vùng chữ cạnh tiêu đề): "lùi xuống dưới, cho vào khung, cho to ra". Bỏ khối đệm 12mm; QR 20mm (~0,57mm/ô) `top:0; right:0; z-index:1` trong vùng chữ trang 1, nội dung không bị đẩy. Parse babel OK, chụp lại ảnh trang A4 dựng tay.
- [x] 10/12 Commit + push gop_db: client 7e907af73 (chỉ FE, BE không đổi).
- [x] 10/12 User gửi ảnh mẫu ĐƠN HÀNG (letterhead là bảng kéo hết bề ngang) — "không được để nó đè lên chữ". Đổi QR từ `position:absolute` sang `float:right` (20mm, margin 0 0 2mm 3mm): mẫu tiêu đề căn giữa ⇒ QR đứng cạnh; bảng width 100% ⇒ tự xuống dưới QR. Chụp kiểm 2 kiểu mẫu bằng trang A4 dựng tay. CHƯA commit.
- [x] 10/12 Tạo HĐ test local (sao từ HĐ 61 + 3 dòng hàng, query builder, quotation_id=null): 63 HĐ-TEST-QR-01 (mẫu ĐƠN HÀNG dựng tay, Có hiệu lực) · 64 HĐ-TEST-QR-02 (mẫu print_templates 103 CỘNG HÒA, Có hiệu lực) · 65 HĐ-TEST-QR-03 (ĐƠN HÀNG, Đóng) · 66 HĐ-TEST-QR-04 (ĐƠN HÀNG, Đang tạo ⇒ không QR). render() kiểm: qr đúng. Dọn: xoá hrm_contracts id 63-66 + hrm_contract_product_prices contract_id 63-66.
- [x] 10/12 User không vào được local ⇒ xuất PDF in thử `Downloads/test-qr-ban-in-hop-dong.pdf` (6 trang, Chromium print-to-pdf, lề 12×10mm, HTML lấy từ render() HĐ 63/64): tr.1 ĐƠN HÀNG QR 20mm · tr.2-3 CỘNG HÒA QR 20mm · tr.4-6 so sánh QR 10mm. Không qua Paged.js.
- [ ] Kiểm popup xem trước thật + in thử ra giấy, quét bằng điện thoại. Lưu ý: mẫu nào có chữ/khung kéo sát lề phải ở đầu trang 1 thì QR sẽ đè lên (nền QR trắng che chữ bên dưới).
