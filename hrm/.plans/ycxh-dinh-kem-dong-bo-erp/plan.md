# Plan — Đồng bộ file đính kèm YCXH ERP↔HRM

Chỉ sửa `hrm-api`. Repo hrm-api đang ở nhánh `feature/posting-rule-engine-hrm` (lưu ý: khác việc; user tự quản git HRM).

## Service `Modules/Assign/Services/ProductExportRequestService.php`
- [x] T1. `mergeAttachmentFiles(ProductExportRequest $req): array` — trả hợp-dedup bảng `files` ∪ cột `attachments` (URL chỉ-ở-cột dựng object {id:null,name,file_name,file_path,file_type,file_size:null})
- [x] T2. `syncAttachmentColumn(int $requestId): void` — cột = union(cột hiện tại, mọi file_path bảng `files`), ghi bằng `DB::table()->update(['attachments'=>...])` (join ', '), rỗng → null
- [x] T3. `removeAttachmentUrlFromColumn(int $requestId, string $url): void` — gỡ url khỏi cột
- [x] T4. `persistAttachmentUrls()` — sau khi tạo file mới gọi `syncAttachmentColumn()`

## Controller `.../Api/V1/ProductExportRequestController.php`
- [x] T5. `show()` (2685): signature `show($id, ProductExportRequestService $service)`; `$resource['files']` = `$service->mergeAttachmentFiles($req)`
- [x] T6. `editData()` (2142): `'files'` = `app(ProductExportRequestService::class)->mergeAttachmentFiles($req)`
- [x] T7. `uploadAttachments()`: sau `createForTable` gọi `$service->syncAttachmentColumn($req->id)`; trả `mergeAttachmentFiles`
- [x] T8. `deleteAttachment()`: sau `deleteByIds` gọi `removeAttachmentUrlFromColumn($req->id, $file->file_path)`
- [x] T9. `deleteFile()`: sau xoá S3 → `removeAttachmentUrlFromColumn($req->id, $fileUrl)`

## Kiểm thử
- [x] T10. `php -l` cả 2 file — No syntax errors
- [x] T11. Kiểm dữ liệu (tinker, DB local `erp_hrm_check`): phiếu ERP 35634 (cột có, files=0) → `mergeAttachmentFiles` trả 1 file; phiếu HRM 39254 (files=2, cột null) → sau `syncAttachmentColumn` cột có 2 URL, merged=2 (không nhân đôi)
- [x] T12. Playwright: Chi tiết PYCXH-35634 (loại "Xuất khác", đính kèm chỉ-ở-cột) trên HRM → hiện khối "File đính kèm" với `loc-san-pa50jpg-...jpg`. Live API `:8000` show trả `files=1` (code mới đã nạp)

## STATUS: XONG — ✓push gop_db 08/12 (commit `dfb17efd05`)

### Checkpoint — 2026-12-08
Vừa hoàn thành: T1–T12 code+kiểm; tách riêng diff đính-kèm (feature branch có code posting-engine chồng lên 2 file này nên KHÔNG copy nguyên file) → áp patch lên worktree gop_db → commit `dfb17efd05` (chỉ 2 file) → push `faf6e8c5ee..dfb17efd05 gop_db`
Đang làm dở: không
Bước tiếp theo: user deploy prod qua `~/build_tpe.sh` nếu muốn; backfill cột cho dữ liệu cũ là non-goal (tự union khi phiếu được sửa/upload)
Blocked: không
Blocked: không

### Checkpoint — 2026-12-08 17:30 (wrap up tự động)
Vừa hoàn thành: đưa thêm lên develop, api `43534c223a` (đã push).
Đang làm dở: không.
Bước tiếp theo: deploy prod.
Blocked:
