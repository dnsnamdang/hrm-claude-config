# Thu / chi cho hợp đồng bán HRM — bổ sung phần còn thiếu

> Phụ trách: @dnsnamdang · 08/12/2026 · USER ĐÃ DUYỆT 08/12 (bỏ nhắc thu tiền ĐHNT), chưa code
> Nguồn đã đọc: `origin/gop_db` (api c166bb536, client 15a7ca042). Dữ liệu đối chiếu: DB local `db_gop_6_11`. Chưa chạy thử luồng nào.

## 1. Mục đích
HRM đã có đủ màn thu/chi và HĐ bán (type 1) đã nối vào đề nghị thu, báo có, điều chỉnh công nợ, chi trả lại khách.
Đơn hàng nguyên tắc (ĐHNT, type 6) đã mở trên prod từ 07/12 nhưng chưa chọn được ở các phiếu này.
Số "Đã thu" trên HĐ cũng không trừ tiền đã chi trả lại khách.

## 2. User đã chốt (08/12)
- Chỉ bổ sung nghiệp vụ còn thiếu. KHÔNG làm tab / nút thu chi trên màn hợp đồng đợt này.
- Tách "Chi thưởng thực hiện hợp đồng" (loại chi 6) ra, làm cùng Quyết toán HĐ HRM.
  Lý do: xuất bán mới ghi thưởng ở TK 35241; phiếu chi đọc TK 3351, mà thưởng vào 3351 chủ yếu từ Quyết toán HĐ của ERP,
  và `settlement_contracts` trên DB local không có HĐ HRM nào.

## 3. Phạm vi

### 3.1 ĐHNT chọn được ở phiếu thu / chi
| Nơi | File (`hrm-api/Modules/Finance/Services`) | Đổi |
|---|---|---|
| Đề nghị thu, báo có, YC điều chỉnh công nợ, YC hạch toán bổ sung (chung 1 truy vấn) | `BillIncomeRequestService::searchSellContracts` | type 1 ⇒ type 1 + 6 |
| Đề nghị thanh toán, loại "Chi trả lại khách hàng" | `BillPaymentCustomerContractSource` | type 1 ⇒ type 1 + 6 |
| YC điều chỉnh công nợ, chọn nhanh | `BillAdjustDeptFastPickService` | type 1 ⇒ type 1 + 6 |
| Phiếu điều chỉnh công nợ | `BillAdjustDeptPickerService` | thêm type 6, riêng type 6 lọc trạng thái như dưới |

- Trạng thái: dùng `HRM_CONTRACT_SELECTABLE_STATUSES` sẵn có. ĐHNT không có bước KH ký nên thực tế chọn được từ Có hiệu lực.
- Người chọn: giữ nguyên luật từng màn (màn nào đang chỉ cho chọn HĐ của chính mình thì ĐHNT cũng vậy).
- Tiền ghi theo TỪNG ĐƠN, không dồn về HĐ nguyên tắc (ĐHNT có `root_contract_id = NULL`, chốt 05/12).
- HĐNT (4), PLBS HĐNT (5), PLG ĐHNT (7), phụ lục bán (2, 3) vẫn KHÔNG chọn được.
- Khai 1 hằng chung ở `Contract` cho các loại thu/chi được (1, 6), 4 nơi trên cùng dùng.

### 3.2 "Đã thu" trừ tiền chi trả lại khách
`ContractPaymentScheduleService::collected()`, áp cho HĐ bán và ĐHNT:
- Đã thu = (Có − Nợ) trên các TK con của 131, từ phiếu thu, báo có, điều chỉnh công nợ, **thêm phiếu chi và ủy nhiệm chi** đã hạch toán gắn HĐ. Không âm.
- Khai hằng riêng cho chứng từ trả lại. KHÔNG thêm vào `RECEIPT_TYPES`, vì hằng đó còn dùng để chặn Hủy duyệt ĐHNT với câu "chứng từ thu tiền".
- Không đổi: luật chuyển Đang thực hiện (đã chốt không tính phiếu chi), ngày đặt cọc lần đầu.
- Câu chú thích dưới bảng tiến độ (`ContractPaymentScheduleView.vue:97`) thêm ý "trừ tiền đã chi trả lại khách".

## 4. Không làm
Nhắc thu tiền cho ĐHNT (user bỏ 08/12, `warn()` giữ chỉ type 1) · Chi thưởng · Quyết toán HĐ · tab/nút trên màn hợp đồng · mượn bán, xuất giữ, công nợ đầu kỳ cho ĐHNT (còn lại của Đợt 5 HĐNT) · sửa ERP · migration · quyền mới.

## 5. Cách làm đã cân nhắc
1. **Mở rộng các ô chọn và công thức sẵn có (chọn).** Ít chỗ sửa, sổ cái và phiếu giữ nguyên cấu trúc, vì ĐHNT chung bảng và chung tên loại với HĐ bán.
2. Thêm nguồn ĐHNT riêng trong từng ô chọn. Tách bạch hơn nhưng lặp điều kiện ở 4 nơi, dễ lệch về sau.
3. Thu tiền theo HĐNT rồi phân bổ xuống đơn. Trái quyết định công nợ theo từng đơn và phải thêm màn phân bổ.

## 6. Giới hạn cần biết
- Khách trả hàng rồi được hoàn tiền: "Đã thu" giảm nhưng giá trị phải thu chỉ giảm khi có phụ lục giảm. Chưa lập phụ lục thì đợt đó hiện còn thiếu.
- PLG ĐHNT (Đợt 4) chưa vào `gop_db`. Khi gộp phải kiểm tiến độ thu của đơn tính theo giá trị sau PLG.
- Bước lưu phiếu chỉ kiểm tên loại hợp đồng, không kiểm id có thuộc loại được chọn. Đây là hiện trạng của mọi nguồn, không sửa đợt này.

## 7. Kiểm
- PHPUnit: 4 ô chọn thấy ĐHNT hợp lệ, không thấy type 2/3/4/5/7 và ĐHNT chưa hiệu lực; ĐHNT của người khác không hiện ở màn chỉ cho chọn của mình.
- PHPUnit: thu 100, trả lại 30 ⇒ Đã thu 70 (phiếu chi và ủy nhiệm chi); trả lại nhiều hơn thu ⇒ 0; lệnh nhắc thu vẫn không quét ĐHNT.
- `PrincipleNoLeakTest` đang khẳng định ĐHNT KHÔNG hiện ở các ô chọn này ⇒ sửa giả định cho type 6, giữ nguyên các loại khác.
- Playwright: lập đề nghị thu và đề nghị chi trả lại khách cho 1 ĐHNT; xem bảng tiến độ trên đơn và trên HĐ bán.
- Làm trên nhánh mới tách từ `origin/gop_db`. Code, chạy test vào DB nào: hỏi user riêng.
