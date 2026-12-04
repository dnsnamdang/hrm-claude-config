# Task 12 — PLBS HĐNT: gửi duyệt, duyệt TP / Pháp chế / BGĐ, KH ký, hiệu lực (BE)

Trạng thái: XONG, đã commit (không push).

## Đã làm
- `ContractService::submit`: nhánh `isHdnt() || isPlbsHdnt()` — type 5 lỗi = mẫu in + phân bổ GG + KM (không hạn đến ngày, không kế hoạch giao hàng / tiến độ thanh toán / thời hạn thực hiện). `assertSubmittable` (trong transaction) kiểm lại HĐNT Có hiệu lực như cũ.
- `assertNoEffectiveAnnex` / `closeOpenAnnexes`: `onlyAnnexes()` ⇒ `whereIn('type', Contract::annexTypesOfRoot($root))` (HĐ bán vẫn {2,3}; HĐNT ⇒ {5}).
- `ContractSupportAccountingService::rootSupportAccounting`: `isPlbs()` ⇒ `isSupplementAnnex()` ⇒ PLBS HĐNT kế thừa TNDN, 14.2, phòng chính/hỗ trợ + quy chế đã duyệt từ HTHT HĐNT (`inheritedDepartments` đi qua hàm này).
- `ContractAnnexValueService::snapshotOnActivate`: bỏ qua type 5 (`isPlbsHdnt`, không dùng `isPrinciple` để không đụng type 7 Đợt 4). `onActivated` không đổi code (đã kiểm lại cha qua `assertParentState` + ghi `annex_activated` lên gốc) — chỉ thêm docblock.
- `ContractNotificationService::urlOf`: PLBS HĐNT như HĐ bán — sự kiện chờ duyệt ⇒ `/assign/principle-contracts/{id}/support-accounting` (FE có `pages/assign/principle-contracts/_id/support-accounting.vue` từ Task 8, API `?type=4` ⇒ [4,5]); sự kiện khác ⇒ chi tiết. HĐNT giữ nguyên (luôn chi tiết).
- Carried-over: `ContractStoreRequest` chỉ nới `need_install`/`process_payments` khi `type == 4` VÀ không có `parent_contract_id` (gộp 2 khối if thành 1).
- Test Task 11 `test_notification_url_and_type_for_plbs_hdnt` đổi kỳ vọng wait_tp ⇒ `/support-accounting` (thêm assert `contract_approved` ⇒ chi tiết).

## Test
- Mới `Modules/Assign/Tests/Feature/PrincipleAnnexApproveTest.php` 13 ca, PLBS lập THẬT bằng `createFromQuotation` (dòng hàng bỏ erp_product_id để không xét giá vốn; niêm yết 1.000.000, định mức giảm 10%).
  RED: 6 Error (5 ca gửi duyệt dính 422 kế hoạch giao hàng/tiến độ TT + test_submit_rechecks_hdnt_state) + 6 Failure (value_before 169352 ≠ null, TNDN 0 ≠ 17, Hủy duyệt không chặn, Đóng không đóng PLBS, url thiếu /support-accounting, process_payments nullable khi PLBS bán gửi type=4).
  `test_sign_blocked_when_hdnt_no_longer_active` xanh sẵn (khoá hồi quy Task 11). GREEN 13/13 (101 assertions).
- `--filter Principle Modules/Assign/Tests/Feature`: OK 134 (121 + 13).
- `--filter Annex Modules/Assign/Tests`: OK 128 (115 + 13).
- `--filter Contract Modules/Assign/Tests`: 672, 6E + 2F = đúng baseline (ContractHthtStepFlowTest ×7: phap_che_duyet_cuoi_promote, phap_che_duyet_hd_cu_da_co_type3_khong_nhan_doi, tp_luot_gui_lai_tinh_lai_tu_quy_che, nguoi_khac_duyet_truoc_thi_khong_ghi_de_htht, duyet_khoa_dong_hop_dong_truoc_khi_doc_buoc, khong_dung_dong_cua_contractable_type_khac, tp_duyet_cuoi_luu_da_duyet; ContractProfitAnalysisTest::test_hd_734_doi_chieu_tay).

## Lưu ý
- HĐNT (type 4) thông báo chờ duyệt vẫn về chi tiết, PLBS HĐNT về màn Duyệt — lệch nhau; màn Duyệt HĐNT đã có từ Task 8 nên có thể cho HĐNT về `/support-accounting` luôn (chưa làm — ngoài brief, cần controller quyết).
- Ca Hủy duyệt / Đóng HĐNT bị chặn dựng tay (HĐNT về Chờ KH ký trong khi PLBS Có hiệu lực) — thực tế khó xảy ra vì PLBS chỉ lập khi HĐNT Có hiệu lực; guard đúng theo brief.
- Ca dưới giá net chỉ kiểm qua `approve` (không gắn `PERM_APPROVE_BGD`); người có quyền BGĐ vẫn bỏ qua chặn như HĐ bán.
- FE chưa kiểm (task BE).
