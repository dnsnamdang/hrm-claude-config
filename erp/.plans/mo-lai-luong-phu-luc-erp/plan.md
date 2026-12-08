# Plan — Mở lại luồng lập phụ lục ERP (gop_db)

## Task
- [x] T1. Gỡ `productMovedToHrm:contract-annexes` khỏi 20 route phụ lục (routes/web.php)
- [x] T2. Gỡ `productMovedToHrm:wr-contracts` khỏi 4 route phụ lục bảo hành (giữ route tạo HĐ bảo hành)
- [x] T3. Khôi phục nút "Lập phụ lục bổ sung / giảm / điều khoản" ở 8 nơi:
      - ContractDatatable (giảm, sale_order, rule, bổ sung, điều khoản)
      - FirmContractDatatable (2 chỗ) · ZTFirmContractDatatable (2 chỗ)
      - FirmContractAdditionAnnexDatatable · ZTFirmContractAdditionAnnexDatatable (nút giảm)
      - ServiceContractController (2 chỗ) · WarrantyRepairContractsController · WarrantyRepairContractAdditionAnnexController
- [x] T4. Xoá hằng số `contract-annexes` khỏi TARGETS + SALE_DOC_TARGETS (ProductMovedToHrm.php)
- [x] T5. Verify: `php -l` 10 file sạch; không còn ref `contract-annexes`; 34 route BG/HĐ/WR-contract vẫn chặn
- [x] T6. Commit + push gop_db (commit `01bde8feb0`, rebase lên sau `c7e13c41d4`)
- [ ] T7. Deploy prod (user tự chạy `~/build_tpe.sh` trên VPS)

## STATUS: code XONG ✓push gop_db 08/12; CHƯA deploy prod
- Nhánh làm việc: `reopen-phuluc-gopdb`; đã push `01bde8feb0` lên `origin/gop_db`
- Báo giá / lập HĐ mới / tạo HĐ bảo hành: GIỮ chặn như cũ.

## Ghi chú
- Code nút khôi phục lấy nguyên văn từ `-` lines của commit đóng `b31e15df50` (giữ cả quirk gốc:
  ZTFirmContractDatatable thiếu `{}` sau `if type != DON_HANG_NGUYEN_TAC`; annex datatable ZT dùng
  `firmContractAnnexes.create` chứ không `zt.` — đều là hiện trạng trước block, không sửa thêm).
- Quyết toán HĐ đã được mở từ trước bởi `2a9721c7d4`, không đụng lại.

### Checkpoint — 2026-12-08 17:30 (wrap up tự động)
Vừa hoàn thành: T1–T6, commit `01bde8feb0` đã push gop_db.
Đang làm dở: không.
Bước tiếp theo: user deploy prod bằng `~/build_tpe.sh` (T7), nhớ xoá cache route.
Blocked:
