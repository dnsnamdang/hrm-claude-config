# App CSKH trước bán — Đợt 4c: Báo giá nhanh (CS-20…28) — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:subagent-driven-development. Steps dùng checkbox.

**Goal:** Kinh doanh xem / lọc báo giá của mình, xem chi tiết (Tự nhập sửa được; Từ BOM / nâng cao chỉ xem), lập báo giá nhanh loại Tự nhập (hàng phẳng) từ nhu cầu / khách hàng / nút Tạo mới, chọn hàng theo bảng giá với bộ lọc cấu hình được, lưu nháp / gửi duyệt / xoá — cổng TPE và Toyota.

**Architecture:** Tiếp khung 4a/4b (`AppModule.cskh`, `CskhApiService`, `CskhPortal`). Dùng NGUYÊN API báo giá web (api-app-cskh/api.md §9, Đợt 3b đã khoá hợp đồng bằng test). Không sửa hrm-api trừ khi user cho (mục Tồn).

**Spec:** `../app-cskh-truoc-ban/design.md` (A6–A7, T10–T12) · `../api-app-cskh/api.md` §9 + `plan-3b.md` · quyết định 4a/4b · `quyet-dinh-thiet-ke-4c.md` (tạo khi chốt tồn).

**Ảnh Pen (`pen-4c/<id>.png`)**
| Màn | TPE | Toyota |
|---|---|---|
| CS-20 Danh sách báo giá (tab 3) | qma1R | xsnbb |
| CS-21 Bảng lọc | hsxbr | IscVc |
| CS-22 Chi tiết (Tự nhập, Đang tạo) | M4pqL | CHMBX |
| CS-22b Menu ⋮ (Lịch sử · Xoá) | yYOJ8 | k6esn1 |
| CS-23 Chỉ xem (Từ BOM / nâng cao) | vbFIx | SzqgJ |
| CS-24 / 24b Tạo báo giá nhanh | xxDCV · TCgdJ | zQ33V · TgcFM |
| CS-25 Chọn hàng hoá | CCPMR | QGWrp |
| CS-25b Bộ lọc chọn hàng | G06hw | b9MrKY |
| CS-25c Cài đặt bộ lọc | fmbQ2 | q5f62Q |
| CS-26 Sửa dòng hàng (sheet) | ZWQWt | a4NJs |
| CS-27 Xác nhận gửi duyệt | B49N70 | i2yPE |
| CS-28 Xác nhận xoá | XioYl | kfT25 |
| CS-12 chi tiết nhu cầu (khối BÁO GIÁ · N + nút Lập báo giá) | hnkbv | — |

**Điều kiện xong mỗi task UI:** controller chụp simulator đặt cạnh ảnh Pen (TPE + Toyota), khớp từng khối.

## Global Constraints
- TPE_APP `feature/cskh-truoc-ban` (worktree `wt-tao-nhu-cau-doc-lap/tpe-app`). Duyệt plan ≠ cho code. Không push khi user chưa cho.
- Báo giá app = loại **Tự nhập, hàng PHẲNG** (A6). Báo giá có nhóm / hàng cha–con / dịch vụ–chi phí / CTKM / Từ BOM ⇒ CHỈ XEM (CS-23); Đang tạo mà nâng cao ⇒ footer chỉ [Gửi duyệt].
- Không có: nhóm hàng, hàng con, dịch vụ, CTKM, Mỏ neo, làm tròn, tỷ giá — chỉ VNĐ.
- Cổng theo `CskhPortal` (T14): Toyota dùng **Loại xe** thay Nhóm ngành (T10, tự điền theo nhu cầu, đổi tay được); bộ lọc chọn hàng mặc định theo cổng (T11): TPE Còn tồn · Catalog · Loại SP · Thương hiệu · Hãng SX · Xuất xứ · Model; Toyota hãng xe · loại xe · model · đời xe. Cài đặt lưu `human/filter-customizations` khoá `quotation_product_picker`.
- Ô "Nhu cầu khách hàng" = `quotations/customer-demand-options` (luật người ĐANG phụ trách — R11 4a).
- Chữ + màu trạng thái / loại báo giá do BE trả. Số `#,##0` en_US. Giữ A4 (Chat + chuông mọi màn).
- Lỗi 422 tô đúng ô (gồm `products.N.*`); 423 hàng quá hạn (`dueConfig: Lập báo giá`) ⇒ toast câu BE; gửi duyệt thiếu điều kiện ⇒ câu BE.
- Nút "Lập báo giá" chỉ hiện khi có quyền `sale.bao_gia.create` (T15, fail-closed).
- Agent nền không make gen / build / simulator; không dart format file cũ.

## Tồn cần user chốt (hỏi lần lượt — ghi `quyet-dinh-thiet-ke-4c.md`)
| # | Câu hỏi | Đề xuất |
|---|---|---|
| Q1 | CS-26 Pen vẽ ô **Đơn giá sửa được**; web khoá đơn giá hàng ERP (chỉ hiện chữ) và máy chủ ép giá theo bảng giá | Khoá ô Đơn giá (🔒 như ô VAT) + dòng gợi ý "Đơn giá theo bảng giá", giống web; sửa Pen |
| Q2 | CS-26 ô **Giảm giá**: web cần quyền "Giảm giá báo giá" (`presale.giam_gia_bao_gia.create`) | Không quyền ⇒ ẩn ô Giảm giá (Thành tiền giãn hết hàng); sửa Pen thêm ca không quyền |
| Q3 | CS-27 Pen chỉ vẽ cấp 2 ("gửi Trưởng phòng duyệt"). Cấp 1 web = **tự duyệt** (`self-approve`), cấp 3 = TP rồi BGĐ | Câu hộp thoại theo cấp BE tính: cấp 1 "…sẽ được duyệt ngay (trong hạn mức của bạn)" + nút "Duyệt"; cấp 2 như Pen; cấp 3 "…gửi Trưởng phòng rồi Ban giám đốc duyệt"; vẽ thêm 2 biến thể vào Pen |

## Tasks
### Task 1: API service + model báo giá
Thêm vào `CskhApiService`: danh sách (`quotations?employee_id=<tôi>&status=&keyword=&…`), chi tiết, `histories`, `price-types`, `term-templates`, `customer-demand-options`, tìm hàng `product-picker/search` + `/items`, `filter-customizations` (get/save), `files/upload`, `store`, `update`, `destroy`, `calculate-level`, `submit`, `self-approve`, `create-and-submit`. Model đọc JSON an toàn + cờ chỉ xem (có nhóm / cha–con / dịch vụ / CTKM / type ≠ Tự nhập). Fixture từ API :8091 thật.

### Task 2: CS-20 danh sách + CS-21 bảng lọc + lối vào
Tab "Báo giá" thật (thay chỗ trống R7), mục "Báo giá" ở menu trái (badge = số đang tạo), ô Tổng quan "Báo giá đang tạo / chờ duyệt" chạm mở danh sách lọc trạng thái, dòng "Báo giá" ở sheet Tạo mới. Bảng lọc: Trạng thái (chọn nhiều) · Loại · Khách hàng · Ngày tạo + "Thêm tiêu chí" (Dự án TKT · Giải pháp · Version · Cấp duyệt · Người duyệt · Giai đoạn dự án) như Pen.

### Task 3: CS-22 / 22b / 23 chi tiết + Lịch sử + Xoá (CS-28) + Gửi duyệt (CS-27)
Đầu màn, khối TỔNG, HÀNG HOÁ (phẳng / theo nhóm ở CS-23), THÔNG TIN, ĐIỀU KHOẢN, TỆP; footer theo cờ BE `is_can_edit` / trạng thái; ⋮ Lịch sử (khuôn CS-16) + Xoá (`is_can_delete`); gửi duyệt theo Q3.

### Task 4: CS-24 / 24b form Tạo / Sửa báo giá nhanh + CS-26 sheet dòng
4 khối theo Pen; điền sẵn khi mở từ nhu cầu / KH; Toyota Loại xe; điều khoản điền mẫu công ty; đính kèm (Chụp ảnh · Thư viện · Tệp); Lưu nháp / Lưu và gửi duyệt; cảnh báo chưa lưu; CS-26 theo Q1–Q2.

### Task 5: CS-25 / 25b / 25c chọn hàng + bộ lọc cấu hình được
Chọn nhiều, giá theo bảng giá đang chọn, hàng đã có ghi chú xám; chip tiêu chí; bộ lọc theo cổng (T11); Cài đặt bộ lọc dùng khuôn `_FilterLayoutPage` có sẵn.

### Task 6: Nối lối vào từ màn 4a/4b
CS-12 khối "BÁO GIÁ · N" (Câu 5 4a) + nút "Lập báo giá" ở đáy; CS-31 nút "Lập báo giá" (Q4 4b) + dòng BÁO GIÁ CỦA TÔI chạm mở chi tiết.

### Task 7: Rà toàn đợt + simulator 2 cổng + tài liệu
Test + analyze; simulator TPE + Toyota (API :8091 `CUSTOMER_DEMAND_FORM=toyota`) với dữ liệu `[TEST-4c]`, kiểm DB `quotations` / `quotation_products`; dọn dữ liệu; final review; HANDOFF-4c.

### Checkpoint — 2026-12-07
Vừa hoàn thành: viết plan 4c + xuất ảnh Pen pen-4c/ (27 ảnh).
Đang làm dở: hỏi tồn — Q1 (ô Đơn giá CS-26: khoá như web, đề xuất pa 1) ĐÃ HỎI, user CHƯA trả lời; Q2, Q3 chưa hỏi.
Bước tiếp theo: hỏi lại Q1 → Q2 → Q3, ghi quyet-dinh-thiet-ke-4c.md, sửa Pen nếu chốt khác Pen; rồi xin phép code (repo TPE_APP feature/cskh-truoc-ban, dự kiến không sửa hrm-api).
Blocked:

### Checkpoint — 2026-12-07 (TẠM DỪNG theo yêu cầu user)
Vừa hoàn thành: chốt Q1 = pa 1 (khoá Đơn giá như web) — ghi quyet-dinh-thiet-ke-4c.md.
Đang làm dở: Q2 đã hỏi, chưa trả lời; Q3 chưa hỏi; Pen CS-26 (ZWQWt, a4NJs) chưa sửa theo Q1. Chưa code dòng nào của 4c.
Bước tiếp theo: khi user bảo làm tiếp báo giá: hỏi lại Q2 → Q3 → sửa Pen → user duyệt → xin phép code.
Blocked: user tạm dừng báo giá, ưu tiên phần nhu cầu.
