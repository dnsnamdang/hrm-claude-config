# Task 10 — Nền loại phụ lục theo gốc + bảng kiểm type 5

Trạng thái: XONG, đã commit (không push).

## Đã làm
- `Contract.php`: `isPlbsHdnt()`, `isSupplementAnnex()` (type 2|5), `annexTypesOfRoot(Contract $root)` (HĐNT => [5], còn lại => [2,3]);
  `nextAnnexCode` nhận `TYPE_PLBS_HDNT` (nhãn PLBS, đếm riêng type 5 gồm số đã xoá trong lịch sử annex_deleted);
  `getValueAfterAnnexesAttribute` null khi `isPrinciple()` (trước đó HĐNT type 4 vẫn tính ra số); `detailUrl()` type 5 => `/assign/principle-contracts/{id}`.
- Test model (`PrincipleContractModelTest`, +4): `test_plbs_hdnt_code_and_seq`, `test_annex_types_of_root`, `test_principle_value_after_annexes_null`, `test_detail_url_plbs_hdnt`. RED: 2 Error (thiếu method) + 2 Failure (value_after type 4, detailUrl) trước khi cài; GREEN 7 ca.
- Test no-leak (`PrincipleNoLeakTest`, +1 `test_plbs_hdnt_does_not_leak_into_sale_annex_flows`): dòng type 5 Có hiệu lực cùng KH + 1 dòng type 5 trỏ ngược root = HĐ bán; kiểm `ContractAnnexController::index`, `familyDocumentIds`, `whereSelectableContractOrPlbs`, `withValueAfterAnnexes` + accessor, picker YCXH. Ca này xanh ngay (các guard `onlyAnnexes()`/type=1 đã có từ trước) — là khoá hồi quy, không có RED.
- Bảng kiểm (ngoài git): thêm mục E "Cột type 5" vào `HRM/.plans/gop-db/hop-dong-nguyen-tac/bang-kiem-noi-doc-hrm-contracts.md` — mọi nơi `onlyAnnexes()/TYPE_PLBS/isPlbs()` ghi Giữ / Task 11 / 12 / 15.

## Test
- `--filter Principle Modules/Assign/Tests/Feature`: OK 107 (102 base + 5 mới).
- `--filter Annex Modules/Assign/Tests`: baseline 98 OK => sau 101 OK (3 ca đếm thêm do tên "Annex" ở file Principle mới; không ca cũ đổi).
- `--filter Contract Modules/Assign/Tests`: 672 tests, 6 Errors + 2 Failures = đúng baseline (ContractHthtStepFlowTest/ContractProfitAnalysisTest; chưa đối chiếu tên từng ca vì log chỉ giữ tail).

## Lưu ý cho task sau
- `ContractService` 1591/1608 (đóng/kiểm phụ lục theo HĐ gốc dùng `onlyAnnexes()`) không bao gồm type 5 => Task 15 phải xử lý khi HĐNT đóng.
- `ContractDefinition::INBOX_TYPES` chưa có 5 => Task 12.
- `assertParentState`/`createFromQuotation` nhánh cha HĐNT => Task 11.
