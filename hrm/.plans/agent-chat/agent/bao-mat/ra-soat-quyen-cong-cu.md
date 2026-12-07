# Rà soát bảo mật TPE SMART AGENT — 06/12/2026

Phạm vi: `Modules/Agent` (hrm-api) + component Agent (hrm-client), bản **origin/gop_db**. Chỉ đọc code, không sửa.
Cách làm: phiên chính rà khung (controller, socket, runner, FE); 4 agent đọc song song 53 công cụ theo 4 nhóm; mọi điểm LỖI / NGHI VẤN được phiên chính tự kiểm lại trong code (và DB local khi cần).

## 1. Câu hỏi gốc: gửi mã độc cho Agent có bị chạy trên server không?

**Không.** Đã kiểm:
- Không có `eval / exec / shell_exec / system / proc_open / Artisan::call / Process` trong module.
- Câu hỏi là chuỗi ≤ 1.000 ký tự (`AskRequest`), chỉ lưu DB + gửi cho Claude.
- Claude chỉ được khai các công cụ trong `AgentToolRegistry` (không bật code execution / web / computer use); tên công cụ lạ ⇒ từ chối (`AgentRunner.php:371`).
- 53 công cụ đều CHỈ ĐỌC (không có create/save/update/delete trong `Tools/`). Thao tác ghi duy nhất là đăng ký cơm nhanh — API riêng `in:rice_quick`, không qua AI.
- SQL: giá trị từ input luôn đi qua binding; các chỗ ghép chuỗi chỉ ghép hằng / tên cột từ danh sách cố định.
- FE: câu trả lời escape `< > & "` trước khi gắn `<b>`/`<mark>` (`utils/agentAnswerFormat.js`); câu hỏi in bằng `{{ }}`.

## 2. Khung

| Mục | Kết luận |
|---|---|
| Hội thoại của người khác | `own()` so `employee_id = auth()->id()` ở cả AgentController và AgentActionController ⇒ 403 |
| Socket trả lời realtime | `server_node` subscribe `user_notification_{sub}` với `sub` lấy từ JWT đã verify ⇒ không nghe lén được |
| Giới hạn | quyền `assign.tpe_agent.use`, throttle 20 câu/phút, hạn mức ngày, tối đa 5 vòng công cụ/lượt |
| `pick_employee_id` | ép int rồi nối vào câu hỏi dạng chữ — công cụ vẫn kiểm quyền như thường |

## 3. Công cụ (53) — mỗi `run()` đều tự gọi lại kiểm quyền hoặc dùng service web đã lọc quyền

| Nhóm | Số công cụ | Kết quả |
|---|---|---|
| Việc / nhiệm vụ / phiếu | 14 | OK, 1 điểm rộng hơn web (L3) |
| Chấm công / nghỉ / đơn / lương / tra cứu | 17 | OK, 1 lỗi lộ tên (L1). Lương "của tôi" không input nào đổi được người |
| Meeting / phòng họp / KH / thị trường | 12 | OK, 1 lỗi lộ tên (L2) |
| Dự án TKT / giải pháp / báo giá | 10 | OK, 1 lộ rất nhỏ (L4). Không công cụ nào trả giá vốn / lãi |

## 4. Phát hiện (đã tự kiểm lại trong code)

### L1 — `don_cua_phong` lộ "Tên - mã phòng - mã NV" của NV bất kỳ (kể cả công ty khác) — THẤP
- `DonCuaPhongTool::deptId()` trả null khi chỉ có `nhan_vien_id` ⇒ `permissionNeed` không kiểm người đó thuộc công ty/phạm vi nào. Dữ liệu đơn vẫn 0 dòng (applyViewScope), nhưng dòng 149-150 gọi `TimesheetRequests::employeeLabels([$person])` (DB thô, không lọc công ty) để ghi vào `block.source`.
- Thẻ 0 dòng VẪN hiện: `AgentRunner::blocks()` (dòng 480) — không công cụ nào có dòng ⇒ lấy `last_block`; FE `AgentResultBlock.vue:14` hiện thẻ rỗng + dòng 407 hiện "Nguồn: …".
- Điều kiện: người hỏi có quyền xem đơn phạm vi ≥ Phòng. Dò lần lượt id ⇒ liệt kê họ tên + mã phòng + mã NV mọi công ty.
- Hướng sửa: kiểm người cùng công ty + trong phạm vi như `ThongKeNghiTool` (144-155), hoặc chỉ lấy nhãn trong công ty đang làm.

### L2 — `meeting_theo_thi_truong` lộ họ tên NV bất kỳ — THẤP
- `MeetingTheoThiTruongTool.php:124` tra `fullname` theo `nhan_vien_id` không lọc công ty, ghi vào `source`. Agent rà nhóm C cho là không lộ vì "thẻ 0 dòng không hiện" — SAI: nhánh `last_block` ở trên vẫn hiện thẻ rỗng kèm nguồn.
- Điều kiện: có quyền báo cáo kết quả meeting theo thị trường.
- Hướng sửa: tra tên kèm `i.company_id = công ty đang làm` (khác công ty ⇒ "nhân viên #id"/chặn chung).

### L3 — `thong_ke_cong_tac` rộng hơn màn danh sách phiếu công tác — THẤP, cần user chốt
- Lọc công ty theo NGƯỜI ĐI (`i.company_id`), không theo phiếu (`ar.company_id`). DB local db_gop_6_11: **2 phiếu / 8.074** có công ty phiếu ≠ công ty người đi (3 dòng người đi) ⇒ thực tế rất ít.
- "Theo phòng" = phòng người đi (docblock ghi user chốt 12/11) ⇒ quản lý phòng thấy tên KH + tên người đi của phiếu phòng khác lập mà NV mình đi. Web chỉ cho thấy phiếu phòng mình lập / mình tạo / mình đi.
- Hướng sửa (nếu muốn): thêm `ar.company_id = công ty đang làm`; phần "theo phòng người đi" giữ nếu user vẫn chốt như cũ.

### L4 — `tong_hop_giai_phap` lộ ngày tạo GP đầu tiên của công ty — RẤT THẤP
- `TongHopGiaiPhapTool.php:117-125`: `ky` lạ ⇒ thông báo lỗi kèm ngày GP đầu tiên của công ty; với `pham_vi=toi` không cần quyền báo cáo. Chỉ lộ 1 ngày.
- Hướng sửa: chỉ kèm ngày khi người hỏi có quyền báo cáo, hoặc bỏ ngày khỏi thông báo.

## 5. Rủi ro còn lại (không phải lỗi code)
- **Prompt injection**: người dùng dụ AI gọi công cụ với tham số khác — đã xét: tầng chặn là kiểm quyền từng công cụ (đạt, trừ L1–L4 chỉ lộ tên/ngày).
- **Injection gián tiếp**: nội dung dữ liệu (tên việc, ghi chú…) do người khác nhập có thể chứa câu lệnh cho AI. Hậu quả bị giới hạn vì công cụ chỉ đọc và chạy bằng quyền của chính người hỏi; AI có thể trả lời sai/lệch nội dung, không làm lộ dữ liệu ngoài quyền.

## 5b. Sửa L1 + L2 + L4 (06/12/2026, user cho phép "làm")

Worktree `websites/wt-agent-bao-mat/hrm-api`, nhánh `gop_db-agent-bao-mat` (từ origin/gop_db 51eab0e1c). CHƯA commit.
Worktree tạm `wt-agent-bao-mat/hrm-api-base` (detached origin/gop_db) chỉ để chạy test mốc — xoá khi xong.

- [x] L1 `DonCuaPhongTool::permissionNeed`: có `nhan_vien_id` (khác người hỏi) ⇒ kiểm cùng công ty đang làm + phạm vi (phòng/bộ phận quản lý khi scope < 3), khuôn `ThongKeNghiTool`. Khác công ty / không tồn tại ⇒ chặn chung, không đọc bảng đơn, không thẻ. Hành vi đổi: trước ra 0 đơn, nay ra câu chặn.
- [x] L2 `MeetingTheoThiTruongTool`: tra tên người chủ trì chỉ trong công ty đang làm, khác công ty ⇒ "nhân viên #id".
- [x] L4 `TongHopGiaiPhapTool`: ngày GP đầu tiên chỉ kèm khi `GpSummaryScope::scope() >= 3`.
- [x] Test: sửa `test_don_cua_phong_loc_mot_nguoi` (UuTien1ToolsTest), thêm khối L2 vào `test_thi_truong_liet_ke_khop_so_thong_ke_va_loc_nguoi_chu_tri` (MeetingListToolsTest), thêm `test_ky_la_khong_lo_ngay_gp_dau_tien_khi_duoi_pham_vi_cong_ty` (TongHopGiaiPhapTest, NV 179 vì 1345 không có vai trò công ty 1 trên DB local). Cả 3 ca ĐỎ trên code gốc (tái hiện lỗi), XANH trên nhánh.
- [x] Chạy toàn bộ `Modules/Agent/Tests` ở nhánh và gốc: gốc 467 ca (74 lỗi + 36 fail, có sẵn do dữ liệu DB local), nhánh 468 ca — tập ca đỏ TRÙNG KHỚP, chỉ lệch 2 ca không liên quan (AgentActionApiTest register, AgentStatsApiTest settings) do 2 bộ chạy song song cùng DB; chạy riêng thì xanh ở cả 2 bên. Worktree tạm hrm-api-base đã xoá.

### Checkpoint — 06/12/2026
Vừa hoàn thành: sửa L1 + L2 + L4 + test, so bộ test Agent với code gốc.
Đang làm dở: —
Bước tiếp theo: user xem diff; commit/push khi user báo; L3 chờ user chốt.
Blocked: —
- L3 chưa làm (user chọn phương án 1).

## 6. Chưa làm
- Chưa chạy thử thật (gửi câu dụ / id công ty khác) trên local — L1, L2 kết luận bằng đọc code + lần tới FE.
- Chưa đếm L3 trên prod.
