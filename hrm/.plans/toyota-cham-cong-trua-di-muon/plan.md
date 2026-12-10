# Toyota — Chấm công ra/vào buổi trưa + tính đi muộn (#9776) — @cuong61n

Yêu cầu (anh Nam 04/12): "Sửa để chấm công ra vào buổi trưa, tính đi muộn nữa" — Toyota đòi lâu nên chưa dùng được;
làm rõ luôn logic tính công hiện tại thành tài liệu vì team không ai nắm. Site: /var/www/toyota (nhánh `tpe`, commit 27432a2 ngày 28/08/2026), DB `hrm_toyota`.

## Phase 0 — Điều tra luồng chấm/tính công hiện tại
- [x] 04/12 Đọc code đầu-cuối: lấy lượt chấm (attendance:fetch 5 phút/lần, máy Hikvision/ZK, app TimekeeperService) → sinh dòng công từ phân ca (create:timesheet_detail 23:00) → tính công ngày `TimesheetSummaryService::calcTimesheetEmployee` (calc:timesheet mỗi giờ phút 45 cho hôm nay, calc:many_timesheet 21:00 tính lại cả tháng) → bảng công màn hình `getDataTimesheet` → bảng công tổng hợp `CreateTimesheetSummary::calc_employee_new` → lương `CreateEmployeePayroll` (CONG_TINH_LUONG, SO_PHUT_DI_MUON_VE_SOM, CONG_CONG_GIAM_TRU).
- [x] 04/12 Kết luận: code chỉ lấy 1 lượt VÀO (sớm nhất trong khung "chấm vào từ–đến") + 1 lượt RA (muộn nhất trong khung "chấm ra"); đi muộn chỉ so lượt vào sáng. Ô "Nghỉ giữa ca → Chấm ra / Chấm vào (từ–đến)" trên form Ca CÓ lưu (`has_recess_check_in/out`, `attendance_recess_*`) nhưng KHÔNG chỗ nào trong phép tính đọc. Lượt chấm giữa ngày chỉ dùng làm `checkin_out_center` để quyết nửa công khi thiếu 1 đầu.
- [x] 04/12 Kiểm DB prod Toyota (chỉ đọc): ca HC 07:30–17:00, nghỉ 11:45–13:30, đã cấu hình chấm ra trưa 11:45–12:40, chấm vào trưa 12:46–13:30, cho muộn 5'; luật phạt 3–10' = 0,03 công, 11–30' = 0,1 công. Tháng 11: 2.161/3.425 người-ngày có đúng 4 lượt chấm; **0 ngày nào có phút đi muộn ở mọi ca** (vào 08:37 → coi như không chấm vào → nửa công; vào trưa 13:47 → minutes_late = 0). Nguyên nhân: khung "chấm vào đến" = giờ vào + phút cho muộn (07:35) nên lượt muộn rơi ra ngoài khung.
- [x] 04/12 Đọc task #9776 (Huyền tạo 27/12/2025, giao Trần Cư, trạng thái Mới) + file "Logic chấm công 27122025.xlsx" (sheet "tất cả TH" 39 trường hợp, dòng xanh = phần mới; ảnh ca HC Toyota). Đối chiếu code: ca 2 lần chấm khớp phần lớn (đi muộn chỉ bắt trong khung Từ–Đến là ĐÚNG spec — Toyota ra 0 phút muộn vì cấu hình khung 07:35); lệch: thiếu 1 đầu mà ca không cài trừ công → code cho đủ công (spec: không công), lượt 'giữa ca' tự cho 0,5 công; ca khoán không chấm → code 0 công (spec: đủ); toàn bộ phần giữa giờ (TH15–39), tra soát 5 TH, đơn nghỉ nửa ngày theo khung trưa, dòng Nghỉ giữa giờ ở bảng công chi tiết, cảnh báo cấu hình ca: CHƯA làm. Spec tự mâu thuẫn ở vài chỗ (ảnh vs bảng) → hỏi Huyền.
- [x] 07/12 Giải thích luồng chấm/tính công hiện tại + việc cần làm cho task, kèm ví dụ bằng ca HC Toyota và lượt chấm thật tháng 11 (trong chat)
- [x] 07/12 So logic chấm công origin/tpe (21/11) vs origin/gop_db (05/12): file tính công ngày khác 4 chỗ — gop_db có thêm #11525 (vào chiều ca không bắt buộc chấm ra), bỏ "tha hoàn toàn" đơn đi muộn có trừ lương (5388c418e 21/11), PCT kỹ thuật cần ≥2 lượt (2aab77e6c 19/10), cắt khung giờ PCT trước khi so (PCT-14321); ngoài ra gop_db có biến lương CONG_TINH_LUONG (#11457), chặn/gỡ dòng công ngày tương lai, nhận lượt quẹt mã cũ, vài fix phép. Giống nhau: cron, bảng tổng hợp tháng, đơn nghỉ sumDate, lễ/cuối tuần, bảng phạt. tpe đang chạy ở etek, etekpower, etekgreen, toyota; Toyota (28/08) lên tpe mới nhất phải chạy 31 migration (có is_attendance_only).
- [x] 07/12 Phân loại các chỗ lệch gop_db→tpe theo commit + plan cũ: fix lỗi thật = #11525, giờ PCT dương, gỡ dòng công ngày bỏ phân ca/chặn tạo tương lai, so chuỗi ngày đơn 1 ngày, thai sản cộng phép; ĐỔI LUẬT = bỏ 'tha hoàn toàn' đơn trừ lương (06/06 user chốt tha → 21/11 theo Huyền đổi lại), PCT ≥2 lượt (tester chốt 19/10); TÍNH NĂNG = #11457 Công tính lương, #80 phép âm; chỉ cho gộp DB = công ty di trú; mã chấm công cũ cần bảng employee_code_mappings — toyota có, etek/power/green KHÔNG có (đưa nguyên sẽ làm attendance:fetch dừng giữa chừng).
- [x] 07/12 User chốt: bỏ qua nhánh tpe, làm task cho gop_db. Khảo sát DB prod hrm_erp_gop (chỉ đọc): 11 công ty chung 1 site; ca phổ biến (VP HÀ NỘI ETEK id 96, 1.1.VP_PTT…) cài khung vào rộng (đến 12:00), không cho phép muộn, không bảng phạt, thiếu vào/ra trừ 1 công → đi muộn CÓ được ghi (ca 96 T11: 423/4.274 ngày); chỉ 1 ca tích chấm trưa: ETEK GREEN 'TV' (id 62, NV 92311092 chưa từng chấm trưa) → làm logic trưa sẽ đổi công ca này ngay. Giải thích luồng gop_db + việc cần làm kèm ví dụ thật (chat).
- [x] 07/12 User chốt: (1) lúc deploy viết migration bỏ tích chấm trưa cho ca đang tích (prod gop_db chỉ ca TV ETEK GREEN id 62), down trả lại; (3) thiếu lượt trưa trừ theo mức cài trong ca (làm theo bảng); (4) muộn sáng + muộn trưa = 2 lần, phút cộng dồn; (5) phút cho phép trừ đi như hiện tại; (8) giữ mẫu 480 phút. Kiểm: cron 21:00 (CalcManyTimesheet) đang tính lại từ 01/11 vì hôm nay < ngày 10 (master_settings update_working_sub_month_before_date=10, bật) → deploy trước 10/12 thì tháng 11 tự tính lại; bảng tổng hợp T11 đã tạo 8 bảng (2 bảng đã gửi mail). Đối chiếu dòng file Excel cho 3 chỗ lệch (STT 2/5/7/14). Còn chờ: câu 2 (ca tích chấm trưa mà bỏ trống mức trừ), xác nhận cách hiểu 'cộng dồn' của câu 4.
- [x] 07/12 User chốt tiếp: ca tích chấm trưa mà bỏ trống mức trừ → thiếu lượt trưa mất công buổi đó = trừ 0,5 (không bắt buộc nhập); câu 4 hiểu đúng (2 lần, phút cộng dồn, phạt tra từng loại rồi cộng); 3 chỗ lệch file (STT 2/4–7/14) GIỮ logic code hiện tại. Giải thích tác dụng 'Cho phép đi muộn/về sớm' (dời mốc vào/ra thêm N phút trong calcTimesheetEmployee ~dòng 248) bằng ví dụ.
- [x] 07/12 User chốt: thiếu cả 2 lượt trưa (dù có quẹt sáng + chiều) → 0 công.
- [ ] Hỏi chị Huyền chốt nghiệp vụ (danh sách câu hỏi trong chat 04/12) → viết design.md
- [ ] Viết tài liệu logic tính công cho team (anh Nam yêu cầu)

## Phase 1 — Code chấm trưa trên gop_db (nhánh feat/cham-cong-trua-9776 từ origin/gop_db, worktree HRM/worktrees/cham-trua-api + cham-trua-client)
Luật đã chốt: chỉ chạy với ca tích "Nghỉ – Chấm ra/Chấm vào"; RA TRƯA = lượt muộn nhất trong khung chấm ra trưa, VÀO TRƯA = sớm nhất trong khung chấm vào trưa; thiếu lượt → trừ mức cài (bỏ trống = nửa công); đơn nghỉ phủ mốc nghỉ/hết nghỉ thì miễn lượt đó; muộn trưa/sớm trưa cộng dồn vào phút đi muộn/về sớm, đếm thêm 1 lần; bảng phạt có loại riêng 3 = Vào giữa giờ muộn, 4 = Ra giữa giờ sớm; logic ca không tích giữ nguyên.
### BE
- [x] 07/12 Migration cột mới (2026_12_07_000001 + 000002, đã chạy local): working_shifts (allow_recess_early/late, has_notime_recess_checkout/checkin + penalty giờ/ngày), timesheet_details (recess_checkout/checkin + accept, minutes_recess_early/late), timesheet_summaries (minutes_recess_early/late)
- [x] 07/12 Migration dữ liệu 2026_12_07_000003: bỏ tích chấm trưa các ca đang tích, lưu id ra storage/app/migrations/2026_12_07_untick_recess_check.json để down() tích lại — đã thử up/down trên local (ca 76) đúng
- [x] 07/12 WorkShift fillable/snapshot/adapter lịch sử + ATTENDANCE_ONLY_RESET_FIELDS; PunishmentRule hằng TYPE_* (3 Vào giữa giờ muộn, 4 Ra giữa giờ sớm)
- [x] 07/12 TimesheetSummaryService: hàm mới calcRecessCheck (2 lượt trưa, miễn khi đơn nghỉ phủ mốc, trừ công thiếu lượt, phút muộn/sớm trưa, giờ trên đơn tra soát tính là lượt) + gắn vào calcTimesheetEmployee (bỏ qua ca đêm, ngày có phiếu giao việc/công tác, ngày chỉ làm chiều #11525), phạt loại 3/4, cộng dồn phút
- [x] 07/12 Đếm lần trưa: getDataTimesheet, CreateTimesheetSummary, TimesheetMonthSummaryService, ReportService (SQL báo cáo tổng hợp)
- [x] 07/12 Test tinker 13 case trên DB local (transaction + rollback, NV 1812 ngày 11/11, ca 76 dựng cấu hình kiểu Toyota): đủ 4 lượt=1; thiếu vào trưa=0,5; thiếu cả 2=0; vào trưa 13:47 → muộn 19 (trưa 17), bảng công 1(M) 2 lần; ra trưa 11:41 → sớm 4 (VS); cài trừ 0,25 → 0,75; cho phép 5' vào 13:33 → 0; cho phép 5' + phạt loại 3 → muộn 12 phạt 0,1; đơn phép chiều/sáng → 0,5 công + 0,5 phép; ca không tích → như cũ; muộn sáng 10 + trưa 20 → 30 phút 2 lần. Tất cả khớp kỳ vọng. Chưa test FE trên trình duyệt.
### FE
- [x] 07/12 Form Ca: ô cho phép ra giữa giờ sớm/vào giữa giờ muộn (trong nhóm Đi muộn về sớm), 2 ô 'Nếu không chấm ra/vào giữa giờ thì bị trừ công' (bỏ tích = mất nửa công, có dòng ghi chú xám); popup bảng phạt + cột Loại thêm 2 loại — template compile OK
- [x] 07/12 Popup chi tiết ngày: dòng 'Giữa giờ hợp lệ', 'Nghỉ giữa giờ' + ghi chú phần trưa trong Đi muộn/Về sớm (chỉ ca tích chấm trưa)
- [x] 07/12 Tra soát (spec "Bổ sung luồng khác" mục 1): BE đã lấy giờ trên đơn tra soát làm lượt trưa; test 5 TH + cả ca bằng tinker → TH1/2/3/5 đúng, TH4 (07:30–13:30) = 0,5 đúng chữ spec (chỉ ghi nhận vào ca + vào trưa); **sửa lỗi** tra soát cả ca (07:30–17:00, không chấm) ra 0 công → nay đơn phủ từ khung chấm vào đến khung chấm ra ca thì coi như đủ 2 lượt trưa (calcRecessCheck). Form tra soát chọn giờ bước 30' + gõ tay được → FE không cần sửa.
- [x] 07/12 Đơn nghỉ (spec mục 2): hàm dùng chung leaveDayOfShift đã chia theo buổi (phủ ≥ 1h của buổi = 0,5) → phép/không lương đúng 4 khung TH1–TH4 = 0,5 (test tinker NP1–4, full, KL). **Lệch spec TH5**: đơn lệch khung (09:00–11:45) code vẫn ghi 0,5 phép, spec ghi "không ghi nhận" — hàm dùng chung mọi ca mọi công ty → chờ user quyết.
- [x] 07/12 Modules/Agent (AI chat): ChamCongTongHop đếm lần muộn/sớm tách phần trưa giống bảng công (+1 test ThongKeChamCongDiMuonTest, 7/7 qua). TimesheetToolsTest + UuTien1ToolsTest mỗi file hỏng 2 test kiểm quyền "denied" — chạy trên code gop_db gốc cũng hỏng y hệt (có sẵn, không do #9776).
- [x] 07/12 API app `timesheet_summaries/self_detail` trả thêm has_recess_check, recess_checkout/checkin (+accept), minutes_recess_late/early (chỉ thêm trường, app cũ không ảnh hưởng) — kiểm tinker đúng.
- [x] 07/12 User chốt: đơn nghỉ lệch khung (spec TH5) TẠM GIỮ như code hiện tại (vẫn ghi 0,5 nếu phủ ≥1h buổi).
- [x] 07/12 App TPE_APP (nhánh tpe, chưa commit) màn Bảng công: thẻ ngày của ca có tích chấm trưa thêm 3 dòng "Giờ trưa hợp lệ" (11:45 - 13:30) · "Chấm trưa" (giờ ra - giờ vào, thiếu lượt ghi "Không chấm") · "Muộn / Sớm giữa giờ"; ca không tích giữ nguyên thẻ cũ. Sửa entity BangCong + RemoteBangCongData + mapper (cắt phần ngày) + bang_cong_page.dart; make gen (lỗi sinh router ở chat_room_page có sẵn → trả lại app_router.gr.dart); analyze 0 lỗi. Test simulator iPhone 15 (API :8020, đăng nhập TK NV 24 duytn.kd2 bằng mật khẩu tạm, xong đã trả hash cũ), 20 bước step.sh, 0 lỗi Flutter, mọi API 2xx: 05/10 đủ 2 lượt (11:50 - 13:25) 1 công · 06/10 "11:50:00 - Không chấm" 0,5 công · 07/10 + 05/12 "Không chấm - Không chấm" 0 công · 08/10 muộn giữa giờ 17' (tổng muộn 19') · 09/10 ra sớm 4' · 12/10 nghỉ chiều "11:50 - Không chấm" 1 công · ngày không có ca/không tích chấm trưa không hiện 3 dòng · bỏ tích ca → kéo tải lại → 3 dòng biến mất, tích lại → hiện lại. Chưa thử: Android (user chốt chỉ iOS), BE cũ chưa deploy (trường thiếu → mặc định ẩn, an toàn). Dữ liệu ca E2E9776 vẫn để trên DB local cho user xem.
- [x] 07/12 E2E bổ sung (spec 10/10 qua, NV test đổi sang 24 Trần Ngọc Duy – TPE vì TK admin chỉ thao tác được TPE/TP Sài Gòn; fixture cất/trả lịch ca gốc):
  - 5b Bảng công tổng hợp T10 tạo qua giao diện → NV được tính ngay (lô đồng bộ): đi muộn 2 lần/14', về sớm 1 lần/2', tổng công hưởng lương 4,87; tạo Bảng lương qua giao diện (mẫu TPE, dữ liệu chấm công vừa tạo, thêm NV) → TONG_CONG_HUONG_LUONG = 4,87, TNTT tính theo số này.
  - 5c NV đăng nhập tự tạo đơn tra soát cả ca ngày 05/12 (luật ≤72h nên không dùng ngày tháng 10) → admin duyệt (trạng thái 2) → 05/12 từ 0,25 lên 1 công, lượt trưa 11:45/13:30.
  - Lỗi có sẵn phát hiện (không sửa, báo user): bảng công tổng hợp cột num_of_in_out (biến lương SO_LAN_DI_MUON_VE_SOM) luôn 0 — prod chỉ công thức DMVS công ty 1 dùng SO_PHUT nên không lệch tiền; popup Thêm bảng lương bỏ trống "Loại" → BE lỗi 500 mà FE vẫn báo "Thêm bảng lương thành công"; SO_PHUT_DI_MUON_VE_SOM chỉ cộng phút muộn (không có phút sớm) — như cũ.
- [x] 07/12 — Test e2e Playwright (`e2e/tests/cham-trua-9776/cham-trua.spec.ts`, config `playwright.cham-trua.config.ts`, FE :3020 + API :8020 từ worktree, DB local): **8/8 qua**. Dữ liệu: ca E2E9776 + NV 1812, 6 ngày tháng 10 dựng lượt chấm sẵn, xong tự dọn.
  - Form Ca: ô mới chỉ hiện khi tích Chấm ra/Chấm vào giữa giờ; nhập số âm báo "Bắt buộc lớn hơn 0" và không gửi lưu; bảng phạt có 2 loại mới, lưu được "Vào giữa giờ muộn 11–30'"; mở lại giữ đúng giá trị; lịch sử ghi đủ trường mới.
  - Tính công: đủ 4 lượt = 1 · thiếu vào trưa = 0,5 · thiếu cả 2 lượt trưa = 0 · vào trưa 13:47 → muộn 14' (trưa 12'), phạt 0,1 → "0.9(M)" · ra trưa 11:41 (cho phép 2') → sớm 2' "1(VS)" · đơn phép chiều → 1 công gồm 0,5 phép.
  - Bảng chấm công chi tiết + popup ngày: hiện "Nghỉ giữa giờ", "Giữa giờ hợp lệ", "(gồm vào giữa giờ muộn 12 phút)", ngày thiếu ghi "Chưa chấm vào".
  - Tích "không chấm vào giữa giờ bị trừ công": để trống báo "Bắt buộc nhập" 2 ô; nhập 0,25 → ngày thiếu vào trưa còn 0,75.
  - Bỏ tích chấm trưa → tính lại như cũ (1 công, chỉ còn muộn sáng 2'), popup không còn dòng giữa giờ.
  - Không có lỗi JS / API 500 ở các file đã sửa. Cảnh báo Vue có sẵn từ trước ở file không sửa (working-shift/index.vue `currentPage`, timesheet_details `colspan`/`permissions`) + lịch sử ca trả 403 với TK test (API gop_db gốc cũng 403) — không thuộc #9776.
  - Sửa thêm nhờ e2e: popup chi tiết ngày hiện giờ gọn (11:50:00 thay vì ngày + giờ) cho khớp dòng "Chốt điểm danh"; ghi chú xám "Không tích: …" chuyển xuống dưới nhãn (trước bị bóp nhãn thành 2 dòng).
- [ ] Chờ user: commit + push gop_db + deploy prod (migrate + build FE)

## Đẩy code + build dev (07/12) — @cuong61n

- [x] 07/12 User yêu cầu đẩy web + app lên nhánh riêng, web merge vào develop rồi build develop; app để đó.
  - hrm-api: nhánh `gop_db-cham-cong-trua-9776` commit c02d96770 (đã push GitHub).
  - hrm-client: nhánh `gop_db-cham-cong-trua-9776` commit 526f0801c (đã push GitHub).
  - TPE_APP: nhánh `tpe-cham-cong-trua-9776` commit 032bb79 (đã push GitHub, chưa merge, chưa build app).
  - Merge thẳng nhánh vào develop: conflict ~60 file, toàn code người khác trên gop_db mà develop chưa nhận (Trung tâm phê duyệt, Meeting AI, kho…) → huỷ merge, chỉ cherry-pick commit #9776 vào develop: api 7c7313bc1, client 5c22d5bc1 (không conflict, file trên develop giống hệt bản đã test, php -l sạch). Đã push develop.
- [x] 07/12 Đã deploy dev (dev-hrm.eteksofts.com) bằng ~/build_tpe.sh: pull develop api 7c7313bc1 / client 5c22d5bc1, chạy 3 migration (000001–000003) OK, route:cache + catalog-sync OK, FE build xong (chỉ còn cảnh báo favicon.ico có sẵn), bản đang chạy có code mới. DB dev: 0 ca đang tích chấm trưa (migration đã bỏ tích hết) → muốn test Toyota trên dev phải vào Cấu hình ca tích chấm trưa.

## Phản hồi chấm công 4 dấu — vấn đề ISS-202612-0204 (prod issue 306) (10/12) — @cuong61n

- [x] 10/12 Đọc vấn đề 306 trên prod (chỉ đọc DB, chưa có bình luận/đính kèm), hạn 10/12 17:30, ưu tiên critical. Đối chiếu với code `TimesheetSummaryService` (l.686–718 tính công, l.531–557 lấy lượt vào/ra/giữa):
  - a) Cấu hình theo công ty "công chẵn" (công ngày giữ chẵn, phần trừ đẩy sang cột "Công giảm trừ", popup từng ngày) / "công lẻ" (trừ thẳng vào công ngày): code hiện chỉ có kiểu công lẻ → việc MỚI.
  - b) Ca tích yêu cầu chấm vào/ra mà để trống mức trừ: thiếu 1 đầu → 0 công. Code hiện: để trống mức trừ thì thiếu 1 đầu vẫn ĐỦ 1 công → phải sửa. TH1 (vào 11h ngoài khung, ra 17:30 hợp lệ → 0,5), TH2 (4h + 12h → 0), TH3 (11h + 14:30 → 0) code hiện đã ra đúng (TH1 nhờ lượt giữa ngày).
  - c) "Ca không tích đi muộn về sớm" chấm ≥ 1 dấu = 1 công, không dấu = 0: chưa rõ là cờ nào (không yêu cầu chấm vào/ra hay không tính muộn/sớm) → cần hỏi.
- [ ] Chờ user chốt câu hỏi rồi mới làm.
- [x] 10/12 Đọc lại issue 306 theo đúng ngữ cảnh: đây là câu chị Huyền trả lời 3 câu hỏi a/b/c em gửi trước đó (lệch code ↔ file Toyota).
  - a) Phần đi muộn/về sớm: thêm cấu hình theo công ty. "Công chẵn" giữ như code hiện tại (ngày giữ 1, trừ ở cột Công cộng giảm trừ) và thêm popup chi tiết từng ngày. "Công lẻ" trừ thẳng vào ô ngày (1 − 0,77 = 0,23).
  - b) Ca tích chấm vào/ra mà không cài mức trừ: thiếu 1 đầu, không có lượt giữa → 0 công (dòng 11/13 hiện code cho 1). TH1/TH2/TH3 code hiện đã khớp. Dòng 10 (VP HN, mức trừ 1, có lượt giữa) Huyền chưa nói rõ → hỏi.
  - c) Ca khoán (không tích vào/ra): không quẹt → 0 công. Code đã khớp, 67 ngày ETEK giữ 0. Chưa khớp: ca 5.LINHHOAT/8.KD-LINHHOAT (prod etek + tpe) có nghỉ trưa, nên 1 dấu duy nhất rơi vào giờ nghỉ trưa bị ra 0,5 thay vì 1. Mới đọc code, chưa chạy thử.
- [x] 10/12 Dòng 10 (ca VP HÀ NỘI): đọc cấu hình trên prod, chỉ đọc. Ca có ở tpe id 96 và etek id 13: khung chấm vào 04:00–12:00, khung chấm ra 13:00–23:59, nghỉ trưa 12:00–13:00, thiếu vào/ra đều trừ 1.
  - Lượt 11:56 nằm trong khung chấm vào nên là lượt VÀO hợp lệ (muộn 206'), không phải "chỉ có lượt giữa". Lượt 12:27 là lượt giữa. Không có lượt ra.
  - Chạy thử local với đúng cấu hình đó: công 0.50, vào 11:56, giữa 12:27, muộn 206'. Đã trả lại dữ liệu.
  - User hiểu "chỉ có lượt giữa thì 0 công": code đã làm vậy (test ngày 07/12, ra 0.00). Dòng 10 là trường hợp khác (có vào + có giữa + thiếu ra) → hỏi Huyền: 0,5 theo kiểu TH1 hay 0 theo mức trừ 1.
- [x] 10/12 User đã hỏi lại chị Huyền, các câu sau đã chốt:
  - a1: Công chẵn chỉ xét đi muộn / về sớm. Thiếu chấm vào/ra vẫn trừ thẳng vào công ngày như hiện tại (mức 0,5 vẫn là công chẵn).
  - a2: Công lẻ thì đi muộn / về sớm trừ thẳng vào ô ngày, thiếu chấm vẫn như cũ.
  - a3: Công ty đang chạy mặc định công chẵn, đúng cách tính hiện tại.
  - b4: Ca tích yêu cầu chấm, không cài mức trừ, thiếu 1 đầu, không có lượt giữa → 0 công. Code đang ra 1 → PHẢI SỬA.
  - c6: Ca khoán có 1 lượt duy nhất rơi vào giờ nghỉ trưa → đủ 1 công. Code đang ra 0,5 → PHẢI SỬA.
  - b5 (ca có cài mức trừ, có 1 đầu + lượt giữa): user chưa thấy liên quan gì tới TH1 → đã giải thích, chờ chốt.
- [x] 10/12 Huyền chốt về TH1 cho ca có tích yêu cầu chấm nhưng không cài mức trừ:
  - Thiếu 1 đầu và không có lượt nào trong giờ ca (ngoài khung hợp lệ) → 0 công.
  - Thiếu 1 đầu nhưng có thêm 1 lượt trong giờ ca → 0,5 công (TH1, code hiện đã đúng).
  - Còn chờ chốt: ca CÓ cài mức trừ mà có lượt trong giờ ca (dòng 10, VP HN) → 0,5 hay trừ theo mức; và có tính phút đi muộn vào Công cộng giảm trừ khi ngày đó ra 0 công không.
- [x] 10/12 Huyền chốt: ca CÓ cài mức trừ thiếu chấm vào/ra thì luôn trừ theo mức cài, kể cả khi có lượt trong giờ ca → dòng 10 (VP HN) = 1 − 1 = 0 công.
  Luật b đầy đủ (ca tích yêu cầu chấm vào/ra, thiếu 1 đầu):
  - Đầu bị thiếu có cài mức trừ → trừ theo mức cài.
  - Không cài mức trừ, có lượt trong giờ ca → 0,5.
  - Không cài mức trừ, không có lượt trong giờ ca → 0.
  Còn chờ: phút đi muộn ngày 0 / 0,5 công; công thức công lẻ; phút được phép / bảng phạt; nội dung popup Công cộng giảm trừ.
- [x] 10/12 Huyền chốt câu 2 (công lẻ = 1 − phút muộn/sớm ÷ 480 trừ thẳng ô ngày) và câu 4 (popup: ngày · vào–ra · phút muộn · phút sớm · công trừ · tổng). Câu 3 user để em đề xuất → đề xuất:
  - Công chẵn và công lẻ dùng chung đúng 1 số phút muộn/sớm như hiện tại. Số phút này đã trừ phút cho phép của ca và đơn không trừ lương, đã gồm cả phút trưa #9776.
  - Chỉ khác chỗ ghi: chẵn ghi vào Công cộng giảm trừ cuối tháng, lẻ trừ vào ô ngày (không âm) và cột Công cộng giảm trừ tháng = 0.
  - Bảng phạt giữ nguyên cột riêng như hiện tại, không đổi theo chẵn/lẻ.
  - Chờ user duyệt đề xuất + câu 1 (phút muộn ngày 0 công).
- [x] 10/12 Chốt xong mọi câu của issue 306:
  - Câu 3: user duyệt đề xuất. Chẵn/lẻ dùng chung số phút hiện tại, chỉ đổi chỗ ghi; bảng phạt giữ cột riêng.
  - Câu 1: ngày đã 0 công thì không tính phút đi muộn / về sớm nữa (không cộng vào Công cộng giảm trừ, không phạt).

## Issue 306 — luật mới chấm công (10/12) — @cuong61n

### BE (TimesheetSummaryService / TimesheetMonthSummaryService)
- [x] 10/12 b: ca tích yêu cầu chấm, thiếu 1 đầu → đầu bị thiếu có cài mức trừ thì trừ theo mức (bỏ ưu tiên lượt giữa); không cài mức trừ thì có lượt trong giờ ca → 0,5, không có → 0
- [x] 10/12 c: ca không tích chấm vào/ra, có ≥ 1 lượt → đủ công (kể cả lượt rơi vào giờ nghỉ trưa); không lượt → 0
- [x] 10/12 (đã có sẵn từ 2023 — chỉ thêm bỏ cờ is_late/is_early) Ngày công = 0 → bỏ phút muộn/sớm của ngày (không vào Công cộng giảm trừ, không phạt)
- [x] 10/12 a: cấu hình theo công ty "Công chẵn / Công lẻ" (mặc định chẵn). Lẻ: ô ngày = công − phút muộn+sớm ÷ 480 (≥ 0), Công cộng giảm trừ tháng = 0. Bảng phạt giữ nguyên
- [x] 10/12 API popup Công cộng giảm trừ theo NV × tháng: ngày · vào–ra · phút muộn · phút sớm · công trừ · tổng
### FE
- [x] 10/12 Ô cấu hình Công chẵn / Công lẻ ở Quy định chung (components/setting/general/General.vue)
- [x] 10/12 Popup khi bấm số ở cột Công cộng giảm trừ (components/timesheet/DeductDaysModal.vue, khuôn V2BaseModal)
### Test
- [ ] Chạy thử dòng 10, 11, 13, TH1–TH3, ca khoán 0/1 lượt, ví dụ 370 phút chẵn/lẻ, ngày 0 công có đi muộn; e2e popup
- [x] 10/12 Merge origin/gop_db vào nhánh gop_db-cham-cong-trua-9776 ở cả 2 repo, không conflict. #9776 đã nằm trên gop_db qua develop (7c7313bc1).
- [x] 10/12 Đã chạy thử local 16 trường hợp b/c (scratchpad t9776/issue306.php): 16/16 đúng — dòng 10 ra 0, dòng 11/13 ra 0, TH1 0,5 (cài trừ 1 thì 0), TH2/TH3 0, ca khoán 1 lượt (kể cả giờ trưa) ra 1, không lượt ra 0. Đã trả lại dữ liệu.
- [x] 10/12 Đã chạy thử công lẻ: 08:50–16:40 (muộn 80 + sớm 20) chẵn = 1 công, lẻ = 0,79 (trừ 0,208). Bảng tháng: chẵn Công cộng giảm trừ 0,05, lẻ 0. API deduct-days: cùng công ty trả từng ngày, khác công ty 403.
- [x] 10/12 Đã sửa lại câu đã báo user: ngày 0 công thì code ĐÃ bỏ phút muộn từ 2023, không bị trừ thêm 0,43 như đã nói.
- api: bbda691af (b/c), 79dba9d30 (a + popup API). Migration 2026_12_10_000001 (Timesheet module).
- [x] 10/12 Bỏ phần sửa cờ is_late/is_early ngày 0 công (user: code cũ đúng rồi, không sửa). Prod: phút muộn ngày 0 công đều = 0 (TPE 2.946 / ETEK 1.134 / Toyota 351 ngày), cờ thì vẫn còn (TPE 91, ETEK 30) và chỉ Dashboard dùng → giữ nguyên. api a58bccdd5.
- [x] 10/12 FE: client e5b6cb03e (merge gop_db) + commit ô Công chẵn/lẻ + popup DeductDaysModal.
- [x] 10/12 E2E Playwright `e2e/tests/cham-trua-9776/issue306.spec.ts` (config `playwright.i306.config.ts`, FE :3031 / API :8031): 6/6 qua.
  - Gồm: 16 trường hợp b/c; Quy định chung chọn lẻ/chẵn, lưu, tải lại giữ giá trị; công chẵn (ngày 1 công, tháng 0,21, popup 07/10 80/20/0,21, tổng khớp cột, đóng/mở lại); công lẻ (ngày 0,79, tháng 0, không có link); phân quyền (422 giá trị sai, 403 khác công ty / id lạ, 403 NV thường đổi cài đặt, 401 chưa đăng nhập).
  - Cảnh báo Vue `permissions` trùng ở màn bảng công tháng có sẵn trên gop_db, không thuộc task. Dữ liệu test đã dọn.
- [ ] Chờ user: push nhánh + merge gop_db + deploy prod trước 21:00 (migrate 2026_12_10_000001)
- [x] 10/12 Sửa thiếu 1 đầu ngày có phiếu công tác: yêu cầu chấm vào/ra lấy theo PHIẾU (đã ghi đè từ ca), không theo ca — api 7c7cebf6f. Kiểm thật (trip306.php, 5 ca + 2 ca đối chứng): phiếu chỉ bắt vào 1 lượt = 1 công (như cũ); phiếu bắt vào+ra chỉ 1 lượt = 0 (cũ 1 — theo luật ý b, đã báo user); phiếu đi chiều 13:30 + ca có chấm trưa, không chấm trưa vẫn 1 công (cả ngày có phiếu bỏ chấm trưa).
- [x] 10/12 E2E: chạy chung 2 bộ (cham-trua.spec #9776 + issue306.spec) trên :3031/:8031 → 15/15 qua. Sửa bộ #9776 cho chạy được: cổng API qua biến API_PORT, file đăng nhập qua AUTH_FILE, ô lọc chọn bảng công (#12465 đổi sang V2BasePickerFilter), ngày tra soát = hôm qua (luật BE ≤ 72 giờ sau ca).
- [x] 10/12 Bảng chấm công chi tiết (tính LIVE ở FE từ phút) chưa biết công lẻ → trừ 2 lần (công ngày đã trừ + cột 11). Sửa: BE trả thêm di_muon/ve_som/di_muon_ve_som `_tinh_cong` (bỏ ngày có late_early_deduct_day > 0), FE dùng cho cột (9)(10)(11)(13)(14), cột phút vẫn hiện đủ. Kiểm thật (detail306.php): công lẻ ngày 0,79 → cột (11)=0; công chẵn ngày 1 → (11)=0,21. api + client commit 10/12.
- [x] 10/12 Popup "Chi tiết công cộng giảm trừ" cho Bảng chấm công chi tiết (user yêu cầu): API GET timesheet/timesheet_summaries/deduct-days?employee_info_id&start_date&end_date (quyền bang_cham_cong_chi_tiet.view theo phạm vi, ai cũng xem của mình; 422 thiếu/sai ngày; 403 ngoài phạm vi). Tách deductDayRows dùng chung với popup bảng tháng, bỏ ngày công tác kỹ thuật + ngày đã trừ thẳng (công lẻ). FE: ô cột (11) > 0 thành link, vị trí cột lấy lúc dựng dòng (số cột VĐM thay đổi theo cấu hình). api 99e99ca7f, client d64e26a4d. E2E issue306 thêm bài 3b + kiểm quyền API mới → 7/7 qua.
- [x] 10/12 User báo bấm cột (11) ra popup "Công truy thu/truy lĩnh": lỗi CÓ SẴN — openDetail đếm cứng vị trí cột (4 + số ngày + 22), số cột VĐM nay là 7 nên lệch 1 (bấm (11) ra truy thu, bấm cột truy thu thật không ra gì). Sửa: vị trí cột Công đi đường / Bù trừ công (12) lấy lúc dựng dòng. E2E 3b thêm: cột (12) mở popup truy thu, (11)=0 không mở popup nào → issue306 7/7 qua.
