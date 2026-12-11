# Chuyển mẫu in HĐ bán hàng HRM sang "Quản lý mẫu in (mới)"

**Người phụ trách:** @junfoke — 2026-12-11 · Nhánh `feat/mau-in-hd-ban-sang-mau-in-moi` (api + client, tách từ `gop_db`)
Plan + checkpoint: [plan.md](plan.md) (việc nhỏ, quyết định nằm hết trong file này nên không tách spec riêng)

## Mục tiêu
Quản lý MỌI mẫu in hợp đồng ở 1 chỗ: màn "Quản lý mẫu in (mới)" `/admin/print-templates` (bảng ERP `print_templates`).
Màn "Mẫu in (Quản trị HC-NS)" `/decision/category/print_templates` (`hrm_print_templates`) chỉ còn HĐLĐ / Quyết định /
Biên bản / HĐ đào tạo / Thông báo nội bộ / Meeting — bỏ loại 7 "Hợp đồng bán hàng".

## Quyết định (user chốt 11/12/2026)
| Loại con HRM (`hrm_print_templates.sub_type`) | → `print_templates.type` |
|---|---|
| `sale_contract` Hợp đồng | 1 Hợp đồng bán hàng (sẵn có) |
| `sale_contract_handover` Biên bản giao nhận | **17 Biên bản giao nhận HĐ bán (mới)** — tách khỏi loại 12 của YC xuất hàng (chốt lại 11/12 sau khi kiểm prod: BBBG-03A HRM đã sửa khác ERP, để chung sẽ hiện thêm ở popup In biên bản của YCXH ERP+HRM). 5 biên bản mang mã `BBBG-0xA_HRM` |
| `sale_contract_product_annex` Phụ lục hàng hoá | 14 Phụ lục hàng hoá HĐ bán (mới) |
| `sale_contract_plbs` Phụ lục bổ sung | 15 Phụ lục bổ sung HĐ bán (mới) |
| `sale_contract_plg` Phụ lục giảm | 16 Phụ lục giảm HĐ bán (mới) |

- Trùng mã với mẫu ERP: cùng loại đích + nội dung giống hệt ⇒ dùng luôn mẫu ERP; khác ⇒ chèn mới, mã thêm đuôi `_HRM`.
- ERP đã khoá lập HĐ bán (trỏ sang HRM) ⇒ mẫu HRM hiện thêm ở ô chọn mẫu ERP loại 1 là chấp nhận được. 2 mẫu ERP loại 1 HRM chưa từng có (HD-01A, HOP_DONG_DAI_LY_PHONG_DAU) cho hiện ở HĐ bán HRM (user chốt); không xoá được vì ERP in lại HĐ cũ theo id mẫu.
- KHÔNG thêm cột trạng thái cho `print_templates` (`hrm_print_templates.status = 0` là xoá mềm, prod không có mẫu HĐ bán nào status 0).
  Chỉ chuyển mẫu `status = 1`.
- `hrm_contracts.print_template_id` đổi sang id mới (1 câu UPDATE JOIN bảng ánh xạ). HĐ đã lập giữ bản sao lời văn ⇒ in không đổi.
- Sao lưu: bảng `bk_hrm_print_templates_hd_ban` (dòng gốc + `new_id` + `created`) — `down()` khôi phục từ đây.

## Phạm vi code
- Helper `Modules\Assign\Support\SaleContractTemplates` = 1 nguồn cho mọi chỗ HĐ bán đọc mẫu (danh sách, mặc định, kiểm hợp lệ, tên).
- Panel biến màn (mới): loại 1/14/15/16/17 dùng bộ biến HĐ bán của HRM; loại 12 giữ nguyên bộ ERP.
- `PrintTemplateVariable::TYPES` bỏ loại 7 (màn HC-NS, Xem trước HRM). Giá trị mẫu Xem trước loại 107 → dùng chung (0).
- FE: không đổi (API giữ nguyên dạng trả về, có `sub_type`).
