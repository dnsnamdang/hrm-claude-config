# Design — Đồng bộ file đính kèm YCXH giữa ERP và HRM (gop_db)

## Bối cảnh / Triệu chứng
Màn Chi tiết YCXH trên HRM **không hiển thị file đính kèm** của phiếu tạo bên ERP
(vd PYCXH-49672, loại "Xuất khác"), trong khi ERP hiển thị bình thường.

## Nguyên nhân gốc (đã kiểm tới gốc + dữ liệu)
ERP và HRM lưu đính kèm YCXH ở **2 nơi khác nhau**, mỗi bên chỉ đọc kho của mình:

| | ERP (TanPhatDev) | HRM (hrm-api / hrm-client) |
|---|---|---|
| Lưu | Cột `product_export_requests.attachments` (chuỗi URL ngăn `", "`) | Bảng `files` chung (`table='product_export_requests'`, `table_id`) |
| Đọc | FE getter `documents = attachments.split(', ')` (`ProductExportRequest.blade.php:733`) | `detail.files` = `$req->files()->get()` (controller show:2686 / editData:2143) |

- Phiếu tạo ERP → file ở **cột**, bảng `files` rỗng → HRM đọc `files` rỗng → khối đính kèm bị `v-if="detailFileUrls.length"` ẩn (`ProductExportRequestForm.vue:1616/2038`). **← bug user báo.**
- Phiếu tạo HRM → file ở **bảng `files`**, cột rỗng → ERP không thấy (bug ngược).

**Bằng chứng DB local `erp_hrm_check`:** YCXH ERP (35634, 35580…) có URL ở cột, `files`=0 dòng; YCXH HRM (39254) có 2 dòng `files`, cột `attachments`=NULL.

## Quyết định đã chốt
**Hướng 2 — đồng bộ 2 chiều, sửa phía HRM (hrm-api), KHÔNG đụng ERP, KHÔNG migrate.**
Giữ nguyên tắc: **cột `attachments` = HỢP (union) mọi URL đính kèm của phiếu** (cả gốc ERP lẫn HRM);
bảng `files` giữ bản ghi gốc-HRM (kèm metadata + lịch sử).

- **Đọc (show + editData):** `detail.files` = hợp-dedup( bảng `files` ∪ cột `attachments` ), các URL chỉ-ở-cột
  được dựng object `{file_path,name,...}` để FE hiện link. → phiếu ERP hiện được file trên HRM.
- **Ghi (store/update qua `persistAttachmentUrls`, và `uploadAttachments`):** sau khi ghi bảng `files`,
  cập nhật cột = union(cột hiện tại, mọi URL bảng `files`) → ERP thấy file HRM. Chỉ THÊM, không xoá.
- **Xoá (deleteAttachment + deleteFile):** gỡ đúng URL khỏi CẢ bảng `files` lẫn cột `attachments`.

Chỉ sửa BE `hrm-api`. **Không cần sửa FE** — `AttachmentSection` đã render khi `detailFileUrls` có dữ liệu.

## Không làm (non-goals)
- Không sửa ERP (TanPhatDev) đọc bảng `files`.
- Không migrate/backfill dữ liệu cũ.
- Không đụng luồng tồn kho / hạch toán.

## Rủi ro
- `syncAttachmentColumn` chỉ union (không xoá) → không mất URL gốc ERP khi HRM sửa phiếu.
- Dùng `DB::table()->update()` cho cột để tránh mutator/guarded của Entity.
- Tách separator `", "` đúng chuẩn ERP (`join(', ')` / `explode(', ')`).
