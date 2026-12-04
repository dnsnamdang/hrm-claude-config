# Task 11 — PLBS HĐNT: lập / sửa (BE)

Trạng thái: XONG, đã commit (không push).

## Đã làm
- `ContractService::createFromQuotation`: bỏ guard Đợt 1. Có `$parent` ⇒ loại phụ lục theo gốc (HĐNT ⇒ type 5, HĐ ⇒ type 2); `type` FE gửi bị bỏ qua khi có cha.
  Cờ `$usesAllocated` (HĐNT hoặc PLBS HĐNT) thay `$isHdnt` cho `allocated_price = quoted_price` + `setLineAdjustment`. Mã `nextAnnexCode($parent, 5)` ⇒ `{HĐNT}_PLBS{n}`;
  mẫu in mặc định `defaultTemplateId(5, …)`.
- `assertQuotationMatchesRoot` khi gốc HĐNT báo đồng thời (key `quotation_id`): BG NT · Trúng thầu · chưa lập HĐ · cùng khách · cùng người lập · cùng loại giá
  (không xét dự án). Hằng mới `MSG_PLBS_HDNT_PRINCIPLE`, `MSG_PLBS_PRICE_TYPE`, `MSG_QUOTATION_NOT_WON/USED` (chữ giữ nguyên câu cũ). Nhánh HĐ bán giữ thứ tự kiểm cũ.
- `ContractService::update`: `isSupplementAnnex()` (type 2|5) ⇒ kế thừa gốc + `PLBS_BLANK_COLUMNS` + mẫu mặc định theo đúng loại.
- `ContractAnnexService`: `assertParentState` nhánh type 5 (cha phải status 6 — 21 / 19 / 3 / 20 ⇒ 422 `MSG_PARENT_STATUS`; cha không phải HĐNT ⇒ `MSG_PLBS_PARENT`) — cũng áp lúc gửi duyệt + kích hoạt (`assertSubmittable`/`onActivated` đi qua hàm này);
  `PLBS_HDNT_INHERITED_COLUMNS` (price_type_id + 5 cột điều khoản) + `until_date = null` trong `inheritFromRoot` khi gốc là HĐNT; `defaultTemplateId(5)` tra tên "Phụ lục hợp đồng nguyên tắc%" (rehearsal id 68), không có ⇒ null.
- `ContractController`: `viewTypes()` `?type=4|5` ⇒ [4, 5]; thêm `isPrincipleRequest()` thay 2 chỗ so `=== [TYPE_HDNT]` (danh sách / xuất file HĐNT vẫn chỉ type 4 — test cũ đã bắt lỗi này);
  `selectableQuotations` nhận gốc type 1|4, gốc HĐNT ⇒ BG NT cùng khách + người lập + loại giá; gốc khác ⇒ rỗng.
- FormRequest: Store có `parent_contract_id` ⇒ bỏ rule `until_date` + 5 điều khoản (`PRINCIPLE_TERM_KEYS`); cha là HĐNT ⇒ `process_payments` nullable. Update type 5 ⇒ như PLBS + process_payments nullable + bỏ rule hạn/điều khoản.
- Thông báo (finding mang sang): `urlOf` dùng `Contract::detailUrl()` (HĐ bán/PLBS bán vẫn thêm `/support-accounting` khi chờ duyệt, PLG giữ nguyên); `typeOf` type 5 ⇒ `principle_contract_*`. Cập nhật docblock `detailUrl`.
- Test cũ `test_plbs_from_hdnt_is_refused_in_dot_1` đổi thành `test_plbs_from_hdnt_becomes_type_5_even_if_type_4_sent`.

## Test
- Mới `Modules/Assign/Tests/Feature/PrincipleAnnexCreateTest.php` 14 ca. RED: 10 Error + 3 Failure (1 ca `test_principle_quotation_cannot_make_sale_plbs` xanh sẵn — khoá hồi quy). GREEN 14/118.
- `--filter Principle Modules/Assign/Tests/Feature`: OK 121 (107 + 14).
- `--filter Annex Modules/Assign/Tests`: OK 115 (101 + 14 của file mới).
- `--filter Contract Modules/Assign/Tests`: 672, 6E + 2F = đúng baseline (ContractHthtStepFlowTest ×7: phap_che_duyet_cuoi_promote, phap_che_duyet_hd_cu_da_co_type3_khong_nhan_doi, tp_luot_gui_lai_tinh_lai_tu_quy_che, nguoi_khac_duyet_truoc_thi_khong_ghi_de_htht, duyet_khoa_dong_hop_dong_truoc_khi_doc_buoc, khong_dung_dong_cua_contractable_type_khac, tp_duyet_cuoi_luu_da_duyet; ContractProfitAnalysisTest::test_hd_734_doi_chieu_tay).

## Lưu ý
- `pendingApprovalBaseQuery` với `?type=4` giờ gồm type 5 (theo viewTypes) — đúng hướng Task 13, chưa có test riêng.
- `is_can_create_plbs` trên HĐNT vẫn tính theo type 2 (= false) — Task 13.
- `submit` chưa có nhánh riêng type 5 (Task 12).
