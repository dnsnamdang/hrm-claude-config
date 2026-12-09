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
