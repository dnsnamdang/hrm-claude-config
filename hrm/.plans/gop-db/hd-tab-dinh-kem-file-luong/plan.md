# HĐ — tab Đính kèm báo "0 file" dù đã nộp biên bản bảo lãnh

Hiện tượng (09/12/2026, prod HĐ id 6 `HĐ_EG_EG_KD1_26_0001_PO_ETBT_1126.03`): lịch sử có "Xác nhận bảo lãnh được duyệt"
kèm `PO_ETBT_1126.03 ĐK.jpg`, nhưng tab Đính kèm + chip "0 file" rỗng.

Gốc: file nộp ở các bước luồng HĐ (khách ký / bảo lãnh / ngày mốc thực hiện) lưu ở cột
`hrm_contracts.{signed,guarantee,execution_base}_file_path` (file trên S3 còn nguyên), còn tab Đính kèm chỉ đọc bảng `files`.

- [x] hrm-client `pages/assign/contracts/_id/index.vue`: computed `flowFiles` + `allFileCount`; tab Đính kèm liệt kê thêm
      3 loại file luồng (chỉ xem, không nút xoá, ghi chú loại file); chip + badge tab đếm tổng
- [x] `components/contract-form.scss`: `.hd-flow-file-note` (xám #6b7280)
- [x] Kiểm Playwright local: HĐ 15 gắn tạm guarantee file → badge 1, chip "1 file", dòng "PO_TEST ĐK.jpg · Bảo lãnh được duyệt"; đã trả HĐ 15 về NULL
- [x] Commit + push gop_db — hrm-client 515f0fec3

### Checkpoint — 09/12/2026
Vừa hoàn thành: sửa FE + kiểm Playwright + push gop_db 515f0fec3
Đang làm dở: —
Bước tiếp theo: deploy prod rồi kiểm lại HĐ id 6
Blocked:
