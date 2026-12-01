# #12305 — [ERP => HRM] Đồng bộ lại tên nút "Lưu và Gửi duyệt" (@khoipv)

Redmine: http://quanly.dnsmedia.vn/issues/12305 · Phân hệ: Bán hàng · Nhánh: hrm-client `develop` (con của gop_db)

Yêu cầu: các nút lưu + gửi duyệt đang lệch tên ("Lưu và gửi", "Gửi duyệt"…) → thống nhất **"Lưu và Gửi duyệt"**.

## Tasks
- [x] Đọc task, kiểm kê nút lưu + gửi duyệt ở phân hệ Bán hàng (pages/sale, components/sale)
- [x] Yêu cầu đặt hàng (`OrderRequestForm.vue`): "Lưu và gửi" (status 2 Chờ TP duyệt) → "Lưu và Gửi duyệt"
- [x] Yêu cầu đặt hàng mua ngoài (`InlandOrderRequestForm.vue`): nút + textAccept popup "Lưu và gửi" → "Lưu và Gửi duyệt"
- [x] Yêu cầu hỏi giá (`PriceAskingRequestForm.vue`): nút + textAccept → "Lưu và Gửi duyệt" (viết hoa G)
- [x] Yêu cầu tính giá (`PriceCalculateRequestForm.vue`): nhãn nút → "Lưu và Gửi duyệt"; giữ "Gửi lại" khi phiếu bị Không duyệt (N186)
- [x] Verify: vue-template-compiler 4 file
- [x] User chốt 01/12: sửa cả các phân hệ khác (gồm 3 footer dùng chung)
- [x] Footer dùng chung `V2Footer.vue`, `Footer.vue`, `TrainingFooter.vue`: nút `save_and_submit_approve` → "Lưu và Gửi duyệt".
      GIỮ "Lưu và gửi" (`send_and_submit_form`) — dùng cho phiếu gửi phòng tiếp nhận, không phải gửi duyệt
- [x] Đổi chữ hoa/thường + biến thể ("LƯU và GỬI DUYỆT", "LƯU & GỬI DUYỆT", "Lưu và Gửi Duyệt", "Lưu và gửi duyệt") ở nút + textAccept:
      Giao việc (extend-end-soon, payment_business_request, payment_profile, settlement_contract, 4 form assign-components),
      CSKH (WrImportResultForm), Tài chính (BonusEndYear, BorrowSell, BuyServiceAccounting, DivisionMarketEmployee,
      InventoryAuditReport, WrAccountingService, PriceCalculateForm), Meeting (BookingFormModal), Lương (bonus-distribution),
      Chấm công (business_trip_assigns, jobassignment, late-in-early-out, overtime-assignment, overtime-requirement,
      request-update-working — 10 file), Đào tạo (CourseForm, CourseFormShow, CourseRequestForm, TrainingRequestForm)
- [x] "Lưu và gửi" thực chất là gửi duyệt → "Lưu và Gửi duyệt": Giải pháp add/edit (→ Chờ PM duyệt), Giao chỉ tiêu KD
      PB + NV, Kế hoạch nhân viên (BE trả "Đã gửi duyệt"), Phiếu báo thừa thiếu (ExcShortageForm, gửi người duyệt)
- [x] GIỮ nguyên (không phải gửi duyệt): Yêu cầu XD giá (pricing-requests edit + PricingRequestFormModal — gửi bộ phận XD giá),
      Phiếu giao việc khác CSKH (gửi phòng tiếp nhận), Kế hoạch kiểm kê / Kết quả kiểm kê / Tự kiểm kê (gửi sang bước kiểm),
      đăng ký cơm, "Lưu và gửi thông báo"; "Gửi lại" của Yêu cầu tính giá bị Không duyệt (N186)
- [x] Không đổi: câu trong popup / toast / comment / nút đã comment-out ở pages/human
- [x] Verify: 49 file, mỗi file thay đúng dòng (58+/58-), vue-template-compiler 0 lỗi
- [ ] User kiểm trên trình duyệt

- [x] Commit + push develop 01/12/2026: #12305 hrm-client cca554458
