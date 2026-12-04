# ERP — Chương trình khuyến mại (`newComboCategory`) — tài liệu phía ERP (@junfoke)

Màn ERP gốc của feature HRM `hrm/.plans/gop-db/khai-bao-ctkm`. CTKM đã chạy trên HRM nhưng ERP vẫn mở song song để test.

## Ngày 04/12/2026 (@junfoke)
- [x] 04/12/2026 — Xuất TC màn Chương trình khuyến mại bên ERP, chỉ phần khai báo CTKM: `testcase - Chuong trinh khuyen mai (khai bao).xlsx` (67 ca / 9 nhóm, khuôn loại phiếu, công cụ kiểm khuôn 0 lỗi), sinh bằng `gen_testcase.py`. Viết theo code ERP nhánh `gop_db` + bản khảo sát, chưa chạy thử trên hệ thống. Ghi chú 2 điểm nghi lỗi ERP: nút Hủy ở màn Sửa trỏ về màn cũ; lỗi phạm vi BE trả theo khoá `companies` nhưng form chờ `company_id`.
- [x] 04/12/2026 — Mở lại menu ERP CTKM trên dev (user: "CTKM chuyển qua HRM rồi nhưng vẫn mở bên ERP để test"): hoàn tác commit `66427525b` (đổi 2 mục menu thành "Chương trình khuyến mại (HRM)" mở sang HRM) ⇒ 2 mục (Kinh doanh › Thông báo, nhóm cập nhật giá) quay lại tên "Chương trình khuyến mại" mở màn ERP `newComboCategory`. ERP `0eb3fe8a3b` (develop_02, đã push).
