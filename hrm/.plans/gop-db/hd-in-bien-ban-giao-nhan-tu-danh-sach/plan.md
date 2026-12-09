# Plan — HĐ in biên bản giao nhận từ danh sách
Spec: ./design.md

- [x] T1 BE `ContractPrintService`: `print_manufacture` cho bảng handover (+ controller truyền tham số). Kiểm tinker.
- [x] T2 FE `ContractPrintModal`: `open(item, opts)` với `only` / `exclude`; chế độ chỉ biên bản: tiêu đề, ẩn Chế độ in, 3 ô bắt buộc, checkbox In hãng sản xuất.
- [x] T3 FE `contracts/index.vue`: đổi mục menu + điều kiện hiện, mở popup only handover; nút In hợp đồng exclude handover, ẩn khi không còn chế độ.
- [x] T4 Playwright: mở /assign/contracts, bấm mục mới, bỏ trống → đỏ 3 ô, nhập đủ → xem trước có bảng + hãng SX.

## Kết quả kiểm (09/12/2026)
- Tinker HĐ 74: print_manufacture=1 → 2 dòng "Hãng sản xuất: Công ty Cổ phần Việt Đức"; =0 hoặc mode contract → không có.
- Playwright /assign/contracts: menu 3 HĐ có "In biên bản giao nhận - bàn giao" + "In hợp đồng". Bấm In để trống → 4 ô đỏ (Mẫu, Người nhận, Chức vụ, SĐT — thêm Mẫu vào validate để nút luôn bấm được). Nhập đủ + tick → bản xem trước có "Hãng sản xuất". Popup "In hợp đồng" ở danh sách không còn chế độ biên bản. Màn chi tiết /74 giữ 4 chế độ, không ô tick.

### Checkpoint — 2026-12-09 (wrap up, @nguyentrancu97)
Vừa hoàn thành: T1–T4. ✓Push gop_db: api `813b8a86c`, client `5600d63f7`. User chốt: HĐ nguyên tắc và màn chi tiết HĐ giữ nguyên; ô Mẫu cũng bắt buộc (báo đỏ); ẩn "In hợp đồng" với HĐ ẩn giá; danh sách người được ủy quyền = toàn bộ NV.
Đang làm dở: —
Bước tiếp theo: deploy prod.
Blocked: —
