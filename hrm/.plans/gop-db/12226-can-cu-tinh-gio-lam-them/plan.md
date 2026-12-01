# Căn cứ tính giờ làm thêm + hạn mức tháng/năm (#12226 + #12073, task HRM 146) — @cuong61n

Nguồn: task HRM TPE.TASK.NB.26.0129 (id 146, Thu Huyền giao 18/11, hạn 20/11) → Redmine #12226 + file Excel logic (11/07/2026);
Redmine #12073 (hạn mức giờ làm thêm tối đa/năm) làm cùng — #12226 ghi "làm sau #12073", 2 task cùng sửa chỗ kiểm hạn mức.
Nhánh: gop_db (worktrees/gop_db-api + gop_db-client), test cổng 3002.

## Quyết định đã chốt (01/12/2026)
- Lựa chọn 2/3 (theo chấm ra): giờ bắt đầu LUÔN = giờ bắt đầu đơn, chỉ cần chấm ra hợp lệ (theo Excel) — bỏ điều kiện
  bắt buộc có lượt chấm vào trong khung (code cũ: NV chấm 1 lần lúc về ⇒ 0 giờ). User chọn "Theo Excel".
- Báo cáo làm thêm giờ + BC chi tiết: "giờ làm thêm tối đa còn lại" tính theo tháng / năm chứa "Đến ngày" của bộ lọc.
- Hạn mức năm: 1 ô số (1 chữ số thập phân), để trống = không giới hạn năm, tối đa = hạn mức tháng × 12 (nếu bật hạn mức tháng);
  nâng cấp: hạn mức tháng giữ nguyên, hạn mức năm để trống (khuôn ảnh #12073).

## Logic
Giờ thực tế 1 phiếu trong 1 ngày (bảng công → overtime_details → 2 báo cáo):
- 0 Theo đơn: có đơn đã duyệt ⇒ kết thúc đơn − bắt đầu đơn (không cần chấm công).
- 1 Theo chấm ra: có đơn + chấm ra ⇒ chấm ra − bắt đầu đơn (chấm ra muộn hơn đơn vẫn tính hết).
- 2 Cả đơn và chấm ra: có đơn + chấm ra ⇒ min(chấm ra, kết thúc đơn) − bắt đầu đơn.
- Quy tắc tối thiểu / nghỉ giữa giờ liên tục / khung hệ số giữ nguyên.
Kiểm hạn mức khi lưu / gửi duyệt / duyệt phiếu đăng ký + phân công (từng NV, theo căn cứ công ty của NV):
- Tách giờ phiếu theo từng ngày ⇒ cộng vào đúng tháng / năm; mỗi tháng / năm phiếu chạm tới đều kiểm.
- Đã dùng trong kỳ = Σ ngày: căn cứ 0 ⇒ ngày đã qua: phiếu đã duyệt; hôm nay / tương lai: phiếu chờ duyệt + đã duyệt.
  Căn cứ 1/2 ⇒ ngày đã qua có chấm công: giờ đã ghi nhận ở bảng công; chưa có chấm công / hôm nay / tương lai: phiếu chờ duyệt + đã duyệt.
- Vượt tháng ⇒ báo như cũ; tháng chưa vượt mà năm vượt ⇒ báo rõ lý do năm (toast phiếu đăng ký / popup phiếu phân công).

## Phase 1 — BE (xong 01/12/2026)
- [x] Migration `overtime_regulations.maximum_year_time` decimal(6,1) nullable (đã migrate local); model, resource, controller, lịch sử thay đổi (10 trường); validate decimal 1 số, ≤ tháng × 12 khi bật tháng (BE 422)
- [x] `OvertimeHourCalculator` (mới): window() khung ghi nhận theo căn cứ 0/1/2 + plannedHoursByDay() tách giờ phiếu theo ngày
- [x] `TimesheetSummaryService::calcTimesheetEmployee` 2 nhánh (ngày có ca / không ca) tính theo căn cứ; giờ bắt đầu = giờ bắt đầu đơn
  + sửa kèm 2 lỗi có sẵn: (1) xoá overtime_details trong vòng lặp ⇒ ngày 2 phiếu mất chi tiết phiếu đầu; (2) câu lấy phiếu join
  overtime_assignment_employees không distinct ⇒ phiếu vừa có employee_id vừa có dòng NV bị cộng 2 lần (NV 1603 29/09: 6h ⇒ 3h)
- [x] `checkOvertimeLimit` thay `checkMonthlyOvertimeLimit` (Request lưu + duyệt): tháng + năm, phiếu chờ duyệt / đã duyệt, căn cứ, tách kỳ, message năm, details có kỳ vượt; bỏ `approvedOvertimeHoursInMonth`
- [x] `getInfoOverTimeEmployee`: dùng cách tính mới + trả maximum_year_time / total_over_time_year / total_remain_ot_year
- [x] 2 báo cáo: overtime_remaining_month / overtime_remaining_year (kỳ chứa "Đến ngày"), null = không đặt hạn mức
- [x] Test PHPUnit `OvertimeLimitBasisTest` 8 test / 34 assert — cả thư mục Modules/Timesheet/Tests 14/14 OK
## Phase 2 — FE (xong 01/12/2026)
- [x] Màn Quy định làm thêm: ô "Thời gian làm thêm hưởng lương tối đa/năm" (V2BaseInput + vee-validate decimal:1 / max_value_decimal tháng×12, rời ô mới lưu, lỗi 422 dưới ô + toast "Chưa lưu thay đổi…" khi đổi ô khác bị chặn vì năm)
- [x] 2 báo cáo + xuất Excel chi tiết: 2 cột "Số giờ làm thêm tối đa còn lại trong tháng / năm"
- [x] Popup phân công vượt hạn mức (OvertimeLimitModal): cột "Kỳ vượt" (Tháng mm/yyyy / Năm yyyy + tối đa)
- [x] Form đăng ký (thêm / sửa / duyệt): khối Thông tin thêm 3 dòng năm, chỉ hiện khi công ty đặt hạn mức năm
- [x] Rà app TPE_APP: không hiện số còn lại, lỗi vượt hạn mức nhận nguyên câu BE (error_mobiles) ⇒ không cần sửa app
## Phase 3 — Test e2e (xong 01/12/2026, Playwright :3002 + DB local)
- [x] Cấu hình: 12.34 ⇒ "Vui lòng nhập số hợp lệ." · 600 (tháng 40) ⇒ "Tối đa 480" (không lưu) · 100 ⇒ lưu · BE thẳng 600 ⇒ 422 "Không được lớn hơn 480." · 10.25 ⇒ 422 · tắt tháng ⇒ 600 lưu được · hạ tháng 5 khi năm 100 ⇒ không lưu + toast rõ · lịch sử "(giờ/năm): 60 → 100" · TK Mởn gọi update ⇒ 403
- [x] Lập phiếu (API thật qua FormRequest): năm còn 1 ⇒ phiếu 2h chặn "…còn lại trong năm 2026 … vượt quá … trong năm." · phiếu 1h lưu · phiếu chờ duyệt được cộng ⇒ phiếu tiếp bị chặn · duyệt khi năm hạ 3 ⇒ chặn, bấm nút Duyệt trên UI hiện toast đúng
- [x] Phân công 3 NV: NV6 vượt năm, NV15 vượt tháng (39+2>40), NV13 hợp lệ ⇒ popup 2 dòng, cột Kỳ vượt đúng
- [x] Báo cáo tháng 7/2026: còn lại tháng = 40 − giờ tháng (NV1747 21.3, NV212 17); năm NV212 dùng 70 = tổng bảng công 2026 (SQL độc lập); công ty 10 không đặt năm ⇒ trống; Excel đủ 2 cột
- [x] Đổi căn cứ trên UI + job CalcTimeSheet: căn cứ 1 NV1433 20/07 18:00–20:15:59 = 2.3 trên báo cáo; căn cứ 0 NV1603 29/09 (không chấm trong khung) = 3.0, 1 dòng
- [x] So 150 ngày làm thêm (căn cứ 2 như prod) với số đã lưu: 128 giống, 22 khác — đều do giờ bắt đầu nay = giờ bắt đầu đơn (vd NV1335 25/07 đơn 09:30, chấm vào 16:51: 0.6 ⇒ 7.5)
- [x] Trả dữ liệu local: căn cứ 2, tắt tháng (40), năm trống, xoá phiếu [TEST-12226], tính lại 1433 / 1603

## Phase 4 — Đẩy code + build dev (01/12/2026)
- [x] 01/12 Tách nhánh `gop_db-12226-can-cu-gio-lam-them` từ merge-base develop/gop_db (để không kéo 21 commit gop_db khác vào develop) — api `0bc9fd8cf`, client `39b7bec03`, đã push
- [x] 01/12 Merge vào `develop` (api `63a637050`, client `e4a0f2b82`), diff merge chỉ đúng 13 + 8 file của task
- [x] 01/12 Build dev xong (exit 0): API ở 63a637050, migrate maximum_year_time OK (cột đã có), FE build + PM2 restart hrm-client-tpe
- [ ] Merge nhánh vào `gop_db` + build prod khi user cho phép

Trạng thái: đã push nhánh riêng + merge develop + build dev 01/12; chưa lên gop_db/prod. Code sửa trong worktrees gop_db-api/client vẫn để nguyên (chưa commit trên gop_db).
Lưu ý khi lên prod: bảng công chỉ đổi khi ngày đó được TÍNH LẠI (job tra soát công / lệnh calc:*) — số cũ đã lưu giữ nguyên tới lúc đó.
