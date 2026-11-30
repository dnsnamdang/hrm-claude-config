# Lọc nhanh theo vai trò ở tab Nhiệm vụ của Nhóm trao đổi (HRM issue #28 — ISS-202611-0028) — @cuong61n

Yêu cầu (Nguyễn Thị Lệ, 20/11): Không gian trao đổi công việc → Nhiệm vụ: hiển thị thêm "Nhiệm vụ tôi giao", "Nhiệm vụ tôi làm", "Nhiệm vụ tôi theo dõi", "Nhiệm vụ tôi duyệt kết quả".

## Quyết định thiết kế (user giao tự thiết kế, 30/11)
- Không thêm thanh mới — mở rộng ô **Lọc nhanh** có sẵn (chấm màu + số đếm, chọn 1): Tất cả · **Tôi làm** (đổi tên từ "Của tôi") · **Tôi giao** · **Tôi theo dõi** · **Tôi duyệt kết quả** · Quá hạn · Chờ tôi duyệt
- Tôi giao = tôi tạo việc HOẶC tôi phân công (`created_by = tôi OR assigned_by = tôi` — việc giao về đơn vị có người phân công riêng). Màn /assign/tasks hiện chỉ xét `created_by`
- Tôi duyệt kết quả = tôi là người duyệt, MỌI trạng thái (khác "Chờ tôi duyệt" chỉ việc đang chờ duyệt)
- Màu trong 9 mã chuẩn: Tôi giao `#7C3AED`, Tôi theo dõi `#0EA5E9`, Tôi duyệt KQ `#16A34A`
- Làm cả web và app TPE_APP (app dùng cùng API, cùng danh sách lọc nhanh)

## Task
- [x] (30/11) BE `WorkspaceTaskListService`: thêm 3 khoá `assigned_by_me` / `watching` / `approver` vào `QUICK` + `quickConditions`; đếm `quick_counts` sinh theo `QUICK` trong cùng 1 câu GROUP BY (không thêm truy vấn). `watching` = EXISTS `task_watchers` (index `employee_id`). Request validate `in:QUICK` tự nhận khoá mới
- [x] (30/11) BE test `WorkspaceTaskListTest`: sửa 3 assert `quick_counts` + thêm `test_quick_role_filters` (tạo/phân công · theo dõi · duyệt việc đã xong · người khác xem ra số của họ). Kết quả trên DB local `local_hrm_erp`: 17 pass, 1 fail `test_start_approval_matches_detail_when_assignee_company_inactive` — fail SẴN trên gop_db gốc (đã chạy đối chứng ở worktree `gop_db-api`), không liên quan
- [x] (30/11) FE web `components/assign/task/group-list/TaskGroupToolbar.vue`: `QUICK` thêm 3 mục + đổi nhãn "Của tôi" → "Tôi làm"
- [x] (30/11) App TPE_APP `ui/chat/work/group_task_models.dart` (`groupTaskQuick`) + chú thích `quick_sheet.dart` + test `group_meetings_view_test.dart` đổi nhãn. `flutter test` group_meetings_view + group_tasks_bloc: 29/29 pass, analyze sạch
- [x] (30/11) User bảo làm thẳng trên `gop_db`: fast-forward `worktrees/gop_db-api` + `gop_db-client` lên origin/gop_db rồi áp bản sửa (chưa commit); đã gỡ 2 worktree tạm `i28-api`/`i28-client`. App vẫn ở `TPE_APP (develop)` nhánh `develop` (repo TPE_APP không có gop_db)
- [x] (30/11) Dữ liệu thử DB local `local_hrm_erp`: nhóm 71 `[TEST-ISSUECHAT]`, 7 việc `[TEST-I28]` mã `I28T.01–07` (id 4810–4816) + 1 dòng `task_watchers`; việc I28T.07 để quá hạn; đặt mật khẩu local của Mởn (id 50, monnv.kd2@tanphat.com) = `Test@123`
- [x] (30/11) Playwright web (client :3002 → API :8003, TK namdangit): 7 lựa chọn + số đúng (Tất cả 9 · Tôi làm 2 · Tôi giao 4 · Theo dõi 1 · Duyệt KQ 2 · Quá hạn 0 · Chờ tôi duyệt 1); bấm từng lựa chọn ra đúng việc; Duyệt KQ gồm cả việc Hoàn thành (nhóm thu gọn); Tôi giao + tìm "phân công" + chế độ Bảng = 1 việc; TK Mởn qua API: Tôi làm 6, Tôi giao 6, Theo dõi 0, Duyệt 0, không thấy Nháp người khác; `quick=abc` ⇒ 422
- [x] (30/11) Sửa lỗi web phát hiện khi test: dropdown Lọc nhanh chỉ hiện ~5 dòng (select2 cao tối đa 200px) và chữ "Tôi duyệt kết quả" dính số ⇒ CSS `.select2-results__options:has(> li > .tgq)` max-height 320px + `.tgq__t` padding-right 16px (chỉ ô Lọc nhanh nhiệm vụ). Chụp lại: đủ 7 dòng
- [x] (30/11) Test iPhone 15 simulator (`flutter run` tpeLocal từ `TPE_APP develop` → API :8000 code gop_db đã sửa, TK DNS Admin), 20 bước step.sh: sheet Lọc nhanh đủ 7 dòng + số khớp web; Tôi giao / Theo dõi / Duyệt KQ / Quá hạn / Tôi làm ra đúng việc; chip "1 quá hạn" cạnh chip dài vẫn vừa 393pt; tìm ra 0 dòng ⇒ "Xoá điều kiện" về Tất cả; sang tab Vấn đề rồi quay lại giữ "Tôi giao"
- [x] (30/11) Sửa 2 lỗi app phát hiện khi test: (1) chip "Tôi duyệt kết quả" bị thu nhỏ chữ vì `Flexible` chia đôi chỗ với `Spacer` ⇒ đổi `Expanded`, bỏ Spacer; (2) LỖI CÓ SẴN: tìm ra 0 dòng khi bàn phím mở ⇒ "RenderFlex overflowed by 18 pixels", nút "Xoá điều kiện" bị che ⇒ `_empty` bọc `SingleChildScrollView`. Sau sửa step.sh sạch lỗi
- [x] (30/11) `flutter test test/ui/chat/`: 1041 pass, 4 fail (`chat_list_tabs_test` 1, `workspace_info_test` 3) — fail SẴN trên `tpe` gốc (đã chạy đối chứng ở worktree `tpe_app`), không liên quan. Analyze `lib/ui/chat/work/` sạch
- [ ] CHƯA test: Android emulator; web bằng TK Mởn qua giao diện (mới kiểm qua API); realtime socket (local không chạy socket)
- [ ] Commit + push gop_db (api + client) và nhánh app — chờ user cho phép. ⚠️ Sửa đang nằm chưa commit trong worktree DÙNG CHUNG `gop_db-api`/`gop_db-client`
