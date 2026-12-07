# SDD ledger — plan: /Users/dnsnamdang/Documents/DNSMEDIA/websites/ERP-HRM/HRM/.plans/gop-db/tao-nhu-cau-khach-hang-doc-lap/app-cskh/plan-4a.md
Spec: ../app-cskh-truoc-ban/design.md (A1–A24) + Pen meeting-mobile.pen + ../api-app-cskh/api.md
User 06/12: duyệt plan-4a, chọn pa 2 (subagent mỗi task + review mỗi task). Phạm vi cho phép: repo TPE_APP, worktree websites/wt-tao-nhu-cau-doc-lap/tpe-app, nhánh feature/cskh-truoc-ban từ origin/develop (f4ec2922); kiểm bằng API worktree :8091, dữ liệu [TEST-4a] trên db_gop_6_11. Không push.
Lưu ý: nhánh đang track origin/develop ⇒ khi push phải ghi rõ tên nhánh đích.

## Pre-flight
| Cặp / task | Sinh ra ↔ dùng | Kết quả |
|---|---|---|
| T1 → T2..T6 | CskhApiService, CskhPortal, models, CskhShellPage | khớp; mọi task sau dùng |
| T2 ↔ T3 | T2 gọi CskhDemandListPage.open(filter) do T3 tạo | thứ tự ngược ⇒ Ruling R1 |
| T2 ↔ T4 | Chăm sóc hôm nay chạm ⇒ chi tiết (T4) | thứ tự ngược ⇒ R1 |
| T3 ↔ T4 | thẻ danh sách chạm ⇒ chi tiết | R1 |
| T4 ↔ T6 | menu ⋮ Sửa ⇒ form (T6) | thứ tự ngược ⇒ R1 |
| T1 ↔ T6 | sheet Tạo mới dòng "Nhu cầu khách hàng" ⇒ form (T6) | R1 |
| T5 → T6 | pickCskhCustomer | khớp (T5 trước T6) |
| T1 step 1 | fixture JSON chụp bằng curl API | implementer không bật server ⇒ R2 |
| Mọi task step 3/5 | make gen + simulator | agent nền không được ⇒ R3 |
| Từng task tự nhất quán | file tạo ↔ test | không thấy mâu thuẫn |

Ruling R1: Thứ tự chạy 1 → 5 → 6 → 3 → 4 → 2 → 7. Lối vào từ màn làm TRƯỚC sang màn làm SAU do task SAU nối (vd T6 thêm dòng sheet Tạo mới của T1; T4 nối chạm thẻ T3 + T2 nối vào T3/T4 có sẵn) — tránh nút chết giữa chừng — nếu sai: phải sửa lại thứ tự, không mất code.
Ruling R2: Controller bật API :8091 và chụp sẵn fixture JSON (demand row/detail/groups/overview/care-today/form-options 2 cổng/customers/quick 422) vào workspace fixtures/, implementer copy vào app/test/ui/cskh/fixtures — nếu sai: fixture lệch API thật, simulator bắt được.
Ruling R3: Implementer chỉ code + `fvm flutter test` + `fvm dart analyze`; KHÔNG make gen / build / simulator. Controller chạy make gen sau mỗi implementer, và kiểm simulator (step 5) sau review mỗi task — nếu sai: lỗi gen chỉ lộ ở controller, sửa qua fix loop.
Ruling R4: form nhu cầu GỬI `host_employee_id` = `form-options.default_host.id` (không hiện ô) — máy chủ bắt buộc trường này (fixtures/demand_store_422_*.json); plan Task 6 ghi "không bao giờ gửi" là sai, A13 chỉ nói không có ô — nếu sai: không có, BE kiểm quyền chọn host.
Ruling R5: Màn chi tiết = `GET customer-demands/{id}` (trường form, `can_edit`) + dòng danh sách `GET customer-demands?customer_id=<kh>&per_page=100` lọc đúng id (lấy `status_text/color`, `can_close`, `host_name`, `due_date`, `next_care_date`, `is_handed_over`) — API chi tiết thiếu các cờ này, đợt này không sửa BE — nếu sai: 2 lần gọi; minor: nên bổ sung BE sau.
Dữ liệu thử: customer_sources id 868 "[TEST-4a] Giới thiệu"; nhu cầu 6058 (KH 8, TPE). Dọn ở Task 7.
Fixtures (API thật, 06/12): .superpowers/sdd/plan-4a/fixtures/*.json — lưu ý 2 khuôn phản hồi: danh sách `{code,message,data:[...],meta:{current_page,last_page,total}}`; còn lại `{meta:{code,message},data:{...}}`; 422 `{message, errors{field:[...]}}`.
Task 1: dispatched (BASE f4ec2922, sonnet)
Task 1: implementer DONE_WITH_CONCERNS 964a0098 → controller amend (sửa PII + gen) = see below
Ruling R6: `make gen` trên origin/develop LỖI SẴN (auto_route: chat_room_page.dart `chatFilePickNotice is not a class element`) ⇒ bản sinh xoá ChatRoomRoute + đổi AgentRoute. Controller giữ app_router.gr.dart của HEAD và chèn tay khối CskhShellRoute (đúng khuôn sinh), giữ 3 dòng DI cskh_api_service. Mọi task sau: KHÔNG commit app_router.gr.dart sinh lại nguyên file — chỉ chèn khối route mới — nếu sai: route lệch nguồn, lỗi biên dịch sẽ lộ. Ngoài luồng: báo user lỗi gen có sẵn.
Security: fixture chụp từ DB local chứa tên/SĐT/địa chỉ KH thật ⇒ đã ẩn danh (scratchpad anon.py) cả workspace fixtures lẫn app/test, amend commit để không còn trong lịch sử (chưa push). Test đổi kỳ vọng sang giá trị giả.
Task 1 concerns: sửa thêm custom_view/module_drawer.dart (switch exhaustive thứ 4 — cần để biên dịch, chấp nhận); CskhPortal tự new CskhApiService (nhận api: cho test).
Task 1: complete (commits f4ec2922..c00cdc60, review clean — sonnet reviewer Approved). Step 5 simulator CHƯA làm: máy ảo duy nhất đang chạy flutter run của wt-hop-truc-tuyen (session khác) ⇒ hỏi user.
Task 1: minor (deferred): expected_amount đọc bằng int.tryParse (BE hiện trả số nguyên — đã đối chiếu fixture); ensure() gọi đồng thời có thể bắn 2 request; thứ tự import; cskhCreateOptions là list toàn cục — Task 6 thay bằng đăng ký dòng thật.
Task 5: dispatched (BASE c00cdc60, sonnet)
Task 5: complete (commits c00cdc60..a4522554, review clean — Approved). Ruling (implementer): không dùng lại meeting picker (gọi MeetingApiService, trả Map, 2 ô lọc riêng) — dựng trang CSKH riêng; mở bằng Navigator.push MaterialPageRoute, không route mới.
Task 5: minor (deferred): lỗi ô ẩn thì thiếu toast chung; _pickProvince không bắt lỗi mạng (bấm im lặng); initialName điền cả chuỗi số; "Chọn KH này" chỉ có id+fullname; provinces() không lọc nation (kiểm simulator).
Task 6: dispatched (BASE a4522554, opus)
Task 1: simulator FAIL — vào phân hệ ném assert ModuleShell `tabs.length == 4` (shell có 2 tab). Fix round 1 gửi implementer Task 1.
Ruling R7: Shell đủ 4 tab theo Pen: Tổng quan · Nhu cầu · [+] · Báo giá · Khách hàng; Báo giá + Khách hàng tạm là AppEmptyWidget "Chức năng đang được xây dựng." tới 4b/4c; KHÔNG sửa ModuleShell (widget chung) — nếu sai: nhánh không được gộp trước khi xong 4c (đã chốt T16: gộp khi user báo).
Ghi chú: Task 6 đang chạy song song với fix Task 1 (khác file) — fix chỉ stage file của mình.
Task 1: fix round 1 (R7) 527d7bdc — re-review Approved; simulator kiểm lại sau khi Task 6 xong (cây đang có code dở của Task 6).
Task 6: implementer DONE 00c8fc56; review dispatched (opus)
Task 6: review (opus) Approved, 0 Critical/Important. Simulator (Toyota, tạo mới): shell 4 tab OK, sheet Tạo mới OK, form tải ~6s (vehicle-brands/getAll lớn), Lưu trống ⇒ 422 đỏ mọi ô + toast OK, chọn KH tự điền SĐT/Địa chỉ + care-lock OK, Loại xe tìm OK, Màu xe chọn nhiều OK, Nguồn/Phương thức/Mức OK. FAIL: "Thêm hàng hoá" chạm không phản ứng (không push, không API) ⇒ fix round 1 gửi implementer T6; kèm chip màu xe thiếu chấm màu + × (A23).
Task 6: minor (deferred): picker người liên hệ dùng sheet meeting (chỉ liên hệ "của tôi", không tìm SĐT phía máy chủ như web) — hỏi user; test Toyota sửa chưa phủ; fallback address chết; hex màu trong màn; _confirmLeave khi đang lưu; form Toyota tải ~6s do vehicle-brands/getAll.
Task 5: simulator OK (mở picker, danh sách, nút Tạo khách hàng mới, chọn KH trả về form).
Task 6: fix round 1 446afd28 — simulator: nút Thêm hàng hoá (SecondaryButton cuối danh sách) mở picker OK; chip màu chấm+× OK; tạo Toyota thật nhu cầu 6059 (KH 8, Camry, red+white, hàng 43035 SL 2) DB đúng; toast "Thêm mới thành công" + về shell. FAIL mới: nút ‹ header của form không làm gì (Hủy thì hỏi chưa lưu đúng) ⇒ fix round 2.
Dữ liệu thử thêm: nhu cầu 6059 (Toyota).
Task 6: fix round 2 833bffad (UnsavedChangesGuard) — simulator: ‹ form sạch về ngay, form đã sửa hỏi chưa lưu, 'Quay lại, không lưu' về shell OK.
Task 6: re-review fix rounds Approved. Simulator TPE: form đúng ô TPE, số 150,000,000 (en_US), tạo nhu cầu 6060 (KH 9, scope 4, Warm, Nhắn tin) DB đúng.
Task 6: complete (commits 527d7bdc..833bffad, review clean after 2 fix rounds)
Task 6: minor (deferred): back khi đang lưu có thể hiện dialog (GlobalLoading chặn); _dirty chỉ setter.
Task 1: điểm "form-options lỗi ⇒ lỗi + Thử lại" chưa kiểm được vì tab còn placeholder ⇒ chuyển sang Task 2/3 (màn Tổng quan / danh sách phải hiện lỗi + Thử lại khi CskhPortal.ensure lỗi).
Dữ liệu thử thêm: nhu cầu 6060 (TPE, KH 9).
Task 3: dispatched (BASE 833bffad, opus)
Task 3: implementer DONE_WITH_CONCERNS 444bddf1; review dispatched (opus). Simulator TPE: 3 chế độ OK (Lịch chăm sóc 756; Kinh doanh 77 NV; Thị trường 293 phường), lọc nhanh "Nhu cầu tôi theo dõi" 3 dòng + "Đang lọc ×" OK, bảng lọc đủ trường TPE + đọc filter-customizations OK. LỖI: (1) thẻ nhu cầu không nhóm ngành + không giá trị hiện dòng "0"; (2) mặc định gửi status=1 nhưng chip Trạng thái không hiện chọn "Đang theo dõi" (và bỏ trống vẫn ngầm status=1). Dữ liệu: tên phường " Kênh Dương" có dấu cách đầu (DB) — ngoài luồng.
Task 3: review (opus) Needs fixes — Important #1 trạng thái. Fix round 1 gửi implementer (8 mục).
Ruling R8: Trạng thái mặc định = chip "Đang theo dõi" CHỌN SẴN; bỏ chọn ⇒ không gửi status (mọi trạng thái, như web; A10 "mặc định" nghĩa là đổi được) — nếu sai: user muốn khoá theo trạng thái thì sửa 1 dòng.
Task 3: minor (deferred / user quyết): ô Khách hàng trong bảng lọc tìm tại chỗ thay vì mở CustomerPicker (lệch chữ A17, cùng API); bảng lọc Toyota thiếu Lĩnh vực/Nhóm ngành so với web Toyota; ô Kinh doanh tìm toàn bộ NV (BE vẫn lọc quyền); chip tham số Tổng quan không nhãn (4c).
Task 3: fix round 1 29308e3e — re-review Approved. Simulator: chip Đang theo dõi chọn sẵn; bỏ chọn ⇒ không gửi status, 828 nhu cầu + chip "Trạng thái: Tất cả"; thẻ không còn "0"; chế độ xem nhớ sau restart.
Task 3: complete (commits 833bffad..29308e3e, review clean after 1 fix round)
Task 3: minor (deferred): ẩn ô Trạng thái bằng ⚙ ⇒ quay về Đang theo dõi (web ẩn = bỏ lọc); chip "Tất cả" tự dựng.
Ngoài luồng: widget chung filter_sheet.dart:788 tràn 0.72px khi vuốt đóng bảng lọc (lỗi có sẵn).
Task 4: dispatched (BASE 29308e3e, opus)
Task 4: implementer DONE 65c35ed4; review (opus) Needs fixes — Important: nhãn lệch web. Simulator TPE: chạm thẻ (lọc của tôi) ⇒ chi tiết 6060 hiện đủ, có ⋮; nhãn "Lĩnh vực" thiếu "› Nhóm ngành". Fix round 1 gửi (7 mục).
Ruling R9: nhãn app = nhãn web nguyên văn (kể cả "Thời gian đăng ký chăm sóc" — bỏ quyết định rút gọn "Đăng ký chăm sóc" trong design.md mục "Quyết định của Claude" vì T1 chốt nhãn đầy đủ) — nếu sai: đổi chữ.
Ngoài luồng: màn chọn phân hệ xô lệch khi dòng TPE SMART AGENT hiện trễ (chạm nhầm phân hệ) — có sẵn.
Task 4: fix round 1 6dcea621 — re-review Approved. Simulator TPE: chi tiết 6060 nhãn theo web; ⋮ Sửa + Đóng nhu cầu; Đóng trống ⇒ lỗi dưới ô không API; xác nhận nêu mã+tên+TKT; đóng thật ⇒ DB status 3 + history close; dải "Nhu cầu đã đóng", pill Đóng, ẩn ⋮; Lịch sử nhu cầu 2 mốc. Chi tiết Toyota kiểm ở Task 7.
Task 4: complete (commits 29308e3e..6dcea621, review clean after 1 fix round)
Task 4: minor (deferred): _kAutoCloseNote chép chuỗi BE.
Task 2: dispatched (BASE 6dcea621, sonnet)
Task 2: implementer DONE 71d3ed99 — TDD lệch: test viết SAU code (bù bằng kiểm đột biến); review dispatched.
Task 2: review (sonnet) Needs fixes — Important: chip mức ưu tiên đếm KH ≠ danh sách đếm nhu cầu; kéo tải lại nhấp nháy. Simulator TPE: Tổng quan tải OK; ô "Chưa có báo giá" 2 ⇒ danh sách 2 dòng + chip lọc OK; LỖI bố cục: các ô căn lệch nhau (ô 1 trái, còn lại giữa). Fix round 1 gửi.
Ruling R10: chip mức ưu tiên ở khối "KH tôi đang đăng ký chăm sóc" CHỈ HIỂN THỊ ở 4a (không đổi BE); đề xuất cho user: BE thêm filter `held=1` (đúng điều kiện heldDemands) để chip chạm mở được danh sách khớp số — nếu sai: thiếu 1 lối tắt, không sai số.
=== 06/12 USER: "Đây là sai xót lớn, ko làm theo thiết kế thì tôi lên thiết kế làm gì? Tuân thủ 100% theo thiết kế, nếu có sung đột với skill hay rule thì hỏi lại tôi" ===
Nguyên nhân: brief chỉ có mô tả chữ, agent không đọc được Pen, controller kiểm simulator chỉ chức năng. Dừng fix round Task 2 (bỏ thay đổi dở 3 file overview). Ghi memory lam-dung-100-theo-thiet-ke.
Kế hoạch: (1) xuất PNG mọi khung Pen 4a (TPE+Toyota) vào workspace/pen/; (2) lập bảng thiết kế ↔ dữ liệu API ↔ xung đột skill cho từng màn, hỏi user lần lượt; (3) mỗi màn 1 lượt "làm giống bản vẽ" với ảnh trong brief; controller so ảnh simulator cạnh ảnh Pen trước khi cho qua.
USER 06/12 Câu 1 (design-gap Q2+Q16) = pa 1: CHO PHÉP sửa hrm-api nhánh gop_db-tao-nhu-cau-doc-lap (worktree wt-tao-nhu-cau-doc-lap): thêm trường vào CustomerDemandListResource + query (loại KH, người liên hệ + SĐT, ngày bắt đầu chăm sóc, số báo giá) + keyword lọc mã KH; KHÔNG migration; có PHPUnit; chưa push.
USER 06/12 Câu 2 (nhóm A, 17 điểm bản vẽ ↔ skill) = pa 1 THEO BẢN VẼ, phần sửa widget chung (A1/A3/A12) dựng bản riêng trong CSKH. NGOẠI LỆ user ghi "riêng A1 … Phải có icon vào nhanh Chat và Chuông ở mọi màn hình" ⇒ hiểu là A4: MỌI màn CSKH giữ icon Chat + chuông (kể cả chi tiết/form/lịch sử). A1 (3 nút tô màu) theo bản vẽ. (đã báo user cách hiểu).
USER 06/12 Câu 3 (nhóm C, 9 điểm) = pa 1. Toàn bộ quyết định: app-cskh/quyet-dinh-thiet-ke-4a.md (copy trong workspace).
Task 8: dispatched (hrm-api BASE aca21d21a, sonnet)
Task 9: dispatched (BASE 71d3ed99, opus)
USER 06/12 Câu 4 = pa 2 (KH trùng chỉ hiện tên, không sửa BE).
Task 9: implementer DONE 589e4351. Simulator so Pen: CS-00a thẻ khớp (icon người-kính lúp, "Khách hàng tiềm năng", vị trí); CS-00b khớp (CTA Tạo mới, Tổng quan, Nhu cầu KH; Báo giá ẩn C5; badge 0 nên ẩn); CS-00c khớp (dòng Báo giá ẩn tới 4c theo C5).
Câu hỏi bản vẽ tự lệch (gom hỏi user): D1 ô "Phân hệ" trong drawer bản vẽ icon ✎ (mẫu Công việc) vs thẻ phân hệ icon người-kính lúp (A15); D2 hình chìm đầu drawer (widget chung module_drawer) bản vẽ vòng tròn lớn.
Task 9: review Needs fixes (badge không reset; thiếu test CTA). Fix round 1 gửi implementer.
Task 9: fix round 1 21d6e80c; re-review dispatched.
Task 10: dispatched (BASE 21d6e80c, opus)
Task 9: re-review Approved.
Task 9: complete (commits 71d3ed99..21d6e80c, visuals khớp Pen, review clean after 1 fix round)
Task 9: minor (deferred): test drawer gán BuildConfig static không khôi phục; bộ lọc overflow trong test.
Task 8: implementer DONE hrm-api 20f89a0fd; review dispatched
Task 8: review Needs fixes (thiếu test nhu cầu meeting; subquery chạy cả groups/count/export). Fix round 1 gửi.
Dữ liệu thử chỉnh: personal_todos 1570 start 05/12, 1571 start 06/12; nhu cầu 6058/6059 due_days_snapshot=30 (để kiểm Tổng quan) — dọn ở Task 7.
Task 10: implementer DONE 79cdd0f4. Simulator so Pen (có dữ liệu thử): lời chào+ngày, khối KH đang ĐK (icon, sub, số, ›, chip), 8 ô icon/số/dòng phụ, CHĂM SÓC HÔM NAY · 2 + Việc của tôi, dòng HOT + Gọi điện + Trễ 1 ngày đỏ + nút gọi — KHỚP. Lệch: 1 chip giãn kín hàng ⇒ fix gửi.
Task 10: fix chip 0e09adb5 — simulator chip 1/4 hàng KHỚP. Review dispatched.
Task 10: review Needs fixes (finally đặt AppModule.cskh vô điều kiện). sort_order có trong form-options thật (đã kiểm fixture). Fix gửi.
Task 10: fix ab9d97c1 (restore có điều kiện + test) — controller tự đọc diff (fix 6 dòng, có test 3 trường hợp) thay re-review.
Task 10: complete (commits 21d6e80c..ab9d97c1, visuals khớp Pen, review clean after 1 fix)
Task 10: minor (deferred): lời chào lấy chữ cuối fullname ('NamDang'); badge drawer về 0 khi lỗi êm trong khi ô Cần chăm sóc còn số cũ; khối KH đang ĐK có › nhưng chưa chạm (4b).
Task 8: fix 82e6f0b8d (test meeting, select chỉ ở list, keyword 1 phần) — live check OK.
Task 8: complete (hrm-api aca21d21a..82e6f0b8d, review clean after 1 fix)
Task 11: dispatched (BASE ab9d97c1, opus)
Task 14: dispatched song song Task 11 (khác thư mục; cấm sửa cskh_style/cskh_models) (opus)
Task 14: implementer DONE a2668080 (CskhChoiceButtons, CskhFieldError, CskhTextField… trong ui/cskh/widget). Fix nhỏ: màn chọn tỉnh/phường bật chuông+Chat (A4). Simulator chờ Task 11 xong.
Task 11: implementer DONE 0046f4a8. Simulator: CS-10 thẻ KHỚP (dải màu, HOT, Gọi điện, chuông+ngày, chip loại/nguồn, khung chăm sóc + Mỗi N ngày, khối SĐT + nút gọi, Bạn · Còn N ngày); CS-10d nhóm KHỚP kiểu; CS-11 lệch: nhãn xuống dòng + giá trị không thẳng mép ⇒ fix gửi. Quyết định controller: tỉnh bỏ tiền tố 'Thành phố/Tỉnh' theo bản vẽ.
Task 11: fix cc96e4c2 — simulator CS-11 KHỚP (nhãn 1 dòng, giá trị thẳng mép). Review dispatched.
Task 14: fixes 2bdadc7e, 536226e6 — simulator CS-17 KHỚP. Review dispatched. (CS-18/18b simulator kiểm ở Task 13 khi đi qua form.)
Task 12: dispatched (opus)
Task 11: 80d0a6e8 dùng cskhShortProvince chung (bỏ regex riêng).
Task 14: review Approved; fix nhỏ gửi (tỉnh gọn ở tạo nhanh, tải thêm lỗi có Thử lại, hằng màu). Mang sang Task 13: CskhTextField thiếu enabled/maxLines/maxLength/inputFormatters/suffixText/textInputAction/labelTrailing; CskhSelectField thiếu icon/maxLines.
Task 11: review Approved; fix minor gửi (999,999,999 ⇒ '1,000 triệu', bỏ nuốt overflow trong test, tel: chỉ số).
Task 14: fix a88b99f1 (tỉnh gọn tạo nhanh, Thử lại khi tải thêm lỗi, hằng màu, cùng độ đậm). 
Task 14: complete (commits ab9d97c1..a88b99f1 phần customer/widget; CS-17 KHỚP simulator; CS-18/18b simulator ở Task 13)
Task 11: fix 686c345d (làm tròn, không tràn 393pt, tel: chỉ số).
Task 11: complete (commits ab9d97c1..686c345d phần demand list; CS-10/10d/11 KHỚP simulator)
Task 12: implementer DONE 70fdb6a5. Simulator CS-12 TPE KHỚP. NEEDS_CONTEXT: khối BÁO GIÁ · N (chỉ có count) ⇒ hỏi user. Review dispatched.
Task 13: dispatched (opus)
Task 12: review Approved; fix minors gửi (bấm đúp Đóng, giữ row khi tải lại lỗi, lịch sử giữ nội dung, hằng màu). Chờ user Câu 5 (khối Báo giá).
Task 12: fix ae953c35 (busy Đóng, giữ row, lịch sử giữ nội dung, hằng màu).
Task 12: complete (commits 686c345d..ae953c35; CS-12 TPE KHỚP simulator; khối BÁO GIÁ chờ user Câu 5)
Task 13: implementer DONE 13657a6e; NEEDS_CONTEXT: link '+ Thêm hàng hoá' ở dòng nhãn (bản vẽ Toyota) vs nút cuối danh sách (skill 1c-2) — hỏi user.
Task 13: simulator TPE form + CS-18 Cá nhân/Tổ chức: bố cục KHỚP; lỗi: chữ nút mức ưu tiên bị cắt, placeholder Phường/Xã cắt ⇒ fix gửi.
USER 06/12 trả lời '1' ⇒ hiểu Câu 5 = pa1 (ẩn BÁO GIÁ tới 4c), Câu 6 = pa1 (link ở dòng nhãn, vùng chạm ≥44).
Task 13: fix ac7dc24a — simulator chữ nút đủ KHỚP; Câu 6 fix gửi.
Task 13: Câu 6 fc4ed76b. Review dispatched. Task 7 bắt đầu: kiểm Toyota.
Task 7 (Toyota): list thẻ KHỚP (lỗi cắt khoảng ngày ⇒ fix gửi Task 11 agent), chi tiết KHỚP, form sửa KHỚP, link Thêm hàng hoá dòng nhãn mở picker OK.
Task 13: review (opus) Approved; minors gửi (tháng cũ giữ ngày, vùng chạm Khách hàng mới 44, chặn mở đúp picker).
Task 13: fix ee88542b (tháng cũ giữ ngày, vùng chạm Khách hàng mới 44 lấn 5pt mép trên ô KH, cờ chặn mở đúp — test không đỏ trước vì Navigator tự chặn).
Task 13: complete (commits ae953c35..ee88542b; CS-13 TPE/Toyota + CS-18 KHỚP simulator)
Task 11: fix 38797700 khung chăm sóc đủ chữ — simulator KHỚP. Task 11 complete.
Final review dispatched (fable) — app f4ec2922..38797700 (32 commits) + hrm-api aca21d21a..82e6f0b8d.
Final review (fable): Needs fixes — C1 chạm thẻ nhu cầu meeting ⇒ 404 (show() chỉ trả độc lập; controller tự xác nhận: 858 trả 404 lúc chụp fixture). I1 nhóm của mình không hiện tới khi cuộn; I2 SĐT trên thẻ vs chính sách che SĐT; I3 mức ưu tiên không có trong form-options ⇒ "Chưa có tần suất" sai; I4 3 cách chuẩn hoá tel:; I5 _pickProvince không bắt lỗi; T10 badge về 0 khi lỗi êm.
USER Câu 7: trả '1' lúc chưa có câu chờ ⇒ tạm ghi pa 1 (giữ menu trái như app), đã báo user.
USER Câu 8 = pa 2: SỬA hrm-api — show() trả cả nhu cầu meeting ở chế độ chỉ xem (can_edit=false, không đóng/sửa); app mở chi tiết CSKH; kiểm web dùng chung endpoint.
USER Câu 9 (I1) = pa 1: hiện đủ đầu nhóm từ /groups, mở nhóm mới tải dòng theo nhân viên/phường; nhóm của mình mở + tải sẵn. Lọc phường ở BE chưa có thì hỏi user trước khi sửa.
C1 BE: hrm-api 947ba8046 — show() trả nhu cầu meeting (cùng phạm vi), can_edit/can_close/can_handover=false cho meeting, + meeting_id/code/name, liên hệ từ meeting. Web không ảnh hưởng (chỉ popup Sửa gọi, mở khi can_edit). LƯU Ý app: lấy can_close từ API chi tiết (dòng danh sách can_close=true cho meeting vì web cho Đóng).
USER Câu 10 = pa 1: cho thêm lọc ward_id (+ none = Chưa có phường/xã) vào API danh sách nhu cầu (hrm-api, không migration, có test, chưa push).
USER (quyền): "Tạo quyền 'Xem danh sách nhu cầu KH' phạm vi Tổng công ty / Công ty / Phòng ban / Bộ phận ⇒ áp cho web/app" — đã có sẵn assign.danh_sach_nhu_cau_khach_hang.view scopes 1-4.
USER Câu 12 = pa 1: giữ mã cũ; Catalog chuyển sang nhóm CSKH trước bán + đổi tên "Xem danh sách nhu cầu KH"; KHÔNG quyền ⇒ thấy nhu cầu DO MÌNH TẠO hoặc MÌNH ĐANG PHỤ TRÁCH; hrm-api + test + permission:catalog-sync DB local.
Câu 11 (SĐT trên thẻ) tạm hiểu: ai xem được nhu cầu thì thấy SĐT (không che) — đã báo user.
USER Câu 13 = pa 1: BE dòng danh sách trả care_priority.remind_days + sort_order; app ưu tiên giá trị dòng.
BE ward_id: d3a28f846 (count nhóm = total list; ListTest 16/16 chạy riêng).
Final fix wave: hrm-api (Câu 12 quyền + Câu 13 priority fields) dispatched; app fix wave (C1 app, I1 tải theo nhóm, I3, I4, I5, T10, minors) dispatched — FIX_BASE app 38797700.
App fix wave: 9dc3daf0..8a2ab81e (8 commits) 229 tests.
Simulator sau fix wave: C1 nhu cầu meeting 852 mở chi tiết chỉ xem (Tạo từ = mã meeting, không ✎/Đóng) OK; Kinh doanh hiện đủ đầu nhóm, nhóm Bạn mở + tải KHỚP ZYTo5. (404 lần đầu = nhu cầu tạm của PHPUnit agent BE xoá giữa chừng.)
Final: fixed C1 (app) — 80ff3734 + BE 947ba8046; simulator meeting 852 OK. fixed I1 — a46f8939 + BE d3a28f846; simulator Kinh doanh OK. fixed I3 e3bd58c4, I4 9dc3daf0, I5 3627ea45, T10 da9e899a, minors 4416f78f/8a2ab81e. Re-review (opus) Approved.
Final: minor (deferred): nhóm mặc định có thể là nhóm khoá null (quản lý không có nhóm is_me); đầu nhóm cũ còn hiện khi đổi lọc; kéo tải lại nhóm về trang 1; remind_days/sort_order từ dòng chờ BE Câu 13.
BE Câu 12+13: 559958e06 (quyền sang nhóm CSKH trước bán + tên mới; không quyền = phụ trách OR created_by; care_priority +remind_days/sort_order; catalog-sync DB local sửa 1 quyền). CustomerCareApp 75, CustomerDemand 151 passed.
Ruling R11: cảnh báo bảo mật (nới created_by): đã lần đường ghi — logManual assertOwner, canEditBy owner|assign+visible, close owner|cancel ⇒ an toàn. Riêng ô chọn nhu cầu khi lập báo giá (QuotationController::customerDemandOptions → applyVisibilityFilter) bị nới ⇒ quay về quy tắc cũ (owner / phạm vi quyền, không created_by). Sửa cùng lượt Câu 14 — nếu sai: người tạo không gắn được báo giá vào nhu cầu đã bàn giao (đúng ý: KD mới phụ trách).
USER Câu 14 = pa 1: mọi phạm vi (Công ty/Phòng ban/Bộ phận) cộng thêm 'nhu cầu do mình tạo' khi XEM.
BE Câu 14 + R11: 70e2f7d96 — mọi phạm vi xem thêm created_by; applyVisibilityFilter (ô chọn/lưu báo giá) giữ luật phụ trách; canEditBy dùng isInOwnerScopeOfCurrentUser (vá nới ngoài dự kiến). CustomerCareApp 78, CustomerDemand 151 passed.
Dọn dữ liệu thử: xoá nhu cầu 6058-6060 + products 1, colors 2, histories 4, personal_todos 2 (1570/1571), customer_sources 868.
