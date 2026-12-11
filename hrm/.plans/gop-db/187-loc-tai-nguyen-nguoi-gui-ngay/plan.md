# Lọc Ảnh / Tệp / Link theo người gửi + ngày gửi từ – đến (#187 · ISS-202612-0085) — @cuong61n

Issue HRM: https://hrm.eteksofts.com/assign/issues?open_issue=187 (Nguyễn Thị Thu Huyền tạo 07/12, giao cuong61n)
Yêu cầu: "nhóm trao đổi thiếu chức năng lọc ảnh / file / link theo người gửi và theo thời gian gửi từ - đến".
Nhánh: hrm-api + hrm-client `gop_db` (worktrees/gop_db-api, gop_db-client), app `worktrees/app-119` (từ develop).

## Phase 1 — BE (hrm-api)
- [x] 11/12 `GET chat/conversations/{id}/resources` thêm `sender_id`, `from`, `to` (Y-m-d, `to` tính hết 23:59:59, `to >= from`), `with_senders=1` ⇒ trả kèm `senders` [{id, fullname, label "Tên - Mã phòng - Mã NV"}] = người đã gửi đúng loại đó trong phần người xem được thấy (`scopeVisible`); mỗi mục trả thêm `sender_id` (FE lọc tin mới qua socket)
- [x] 11/12 `ChatResourceService`: `applyFilters()` dùng chung Link + Ảnh/Tệp, `senders()`, tách `fileKindCondition()`
- [x] 11/12 Test `ChatSidePanelTest` thêm `test_loc_tai_nguyen_theo_nguoi_gui_va_ngay_gui` — cả file 21/21 QUA (lọc người gửi Ảnh/Link/Tệp, khoảng ngày, danh sách người gửi, 422 sai định dạng / đến < từ)

## Phase 2 — Web (hrm-client)
- [x] 11/12 `ChatSidePanel.vue` màn "Xem thêm" Ảnh/Tệp/Link: thanh lọc `V2BaseSelect` Người gửi + 2 `V2BaseDatePicker` Từ ngày / Đến ngày (chặn chọn ngược) + nút Làm mới (tertiary, chỉ hiện khi đang lọc); đổi điều kiện ⇒ tải lại từ đầu, bỏ kết quả cũ đang chờ (`moreSeq`); tin mới qua socket chỉ chèn khi khớp lọc; rỗng ⇒ "Không có … phù hợp."; đổi hội thoại ⇒ xoá lọc. GIỮ nguyên phần #116 đang sửa dở trong file
- [x] 11/12 Lối vào: trước chỉ có "Xem thêm" khi > 5 mục ⇒ nhóm ít tài nguyên không vào được bộ lọc; nay loại nào có dữ liệu cũng có link (đủ hết trong 5 mục thì ghi "Lọc")
- [x] 11/12 E2E `e2e/tests/chat/resource-filter-187.spec.ts` trên 3002/8003 QUA: nhóm [TEST-187] 2 link → lọc Nguyễn Thị Cần còn 1 · Làm mới về 2 · từ 01/01/2027 ⇒ "Không có link phù hợp." · nhóm 71 ảnh 25/11–30/11 khớp API (15 → 9)
- [ ] Chỉ sửa ở `worktrees/gop_db-client`, CHƯA chép sang `HRM/hrm-client` (gop_db-main)

## Phase 3 — App (TPE_APP)
- [x] 11/12 `ChatApiService.resources` thêm senderId/from/to/withSenders, `ChatResourcePage.senders`; màn Ảnh · Tệp · Link thêm `ListFilterBar` + `showFilterSheet` (Người gửi chọn 1, Ngày gửi khoảng ngày) áp chung 3 loại, chip tiêu chí có ✕, rỗng ⇒ "Không có … phù hợp với bộ lọc"
- [x] 11/12 Test `chat_room_task9_test` thêm 1 test #187 — 21/21 QUA; analyze sạch
- [x] 11/12 Bấm thật simulator iPhone 15 (nhóm thử 11325): mở bảng lọc → Người gửi (2 người, nhãn chuẩn) → chọn Cần → Xem kết quả ⇒ 3 API `sender_id=25`, Ảnh 1 / Link 1, chip "Nguyễn Thị Cần" · thêm Hôm nay ⇒ rỗng + câu "phù hợp với bộ lọc" · ✕ chip Cần ⇒ còn lọc ngày, ra ảnh/link admin · ✕ chip ngày ⇒ về đủ. Sửa trong lúc test: bỏ vòng chữ tắt (component chung lấy chữ từ cuối nhãn ra "-D", "-1"), chip chỉ hiện tên (`shortLabel`)
- Ghi nhận (không sửa, component chung): vuốt đóng bảng lọc `filter_sheet.dart:788` báo tràn 13px lúc đang trượt

## Còn lại
- [ ] Chờ user cho commit/push (BE + web `gop_db`, app `develop`)
- [ ] Deploy PROD bằng `~/build_tpe.sh`
