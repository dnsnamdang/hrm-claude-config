# Chặn hợp đồng chọn hiệu lực "đặt cọc lần đầu" mà không có đợt cọc

Ngày 08/12/2026. Trạng thái: user duyệt 08/12, ĐÃ PUSH `gop_db` 08/12 (api `4ca9794ce` · client `ce73365d0`), CHƯA deploy prod / dev.

## Vì sao
HĐ bán id 17, 24 chọn hiệu lực "Theo ngày đặt cọc lần đầu" nhưng lịch thanh toán không có đợt cọc. Sau khi khách ký, HĐ
kẹt ở "KH đã ký": ngày hiệu lực chỉ có khi đã ghi sổ khoản thu đầu tiên (`ContractService::firstDepositDate`), và màn hình không sửa
được điều kiện nữa. Phải sửa dữ liệu prod (xem `gop-db/muon-ban-don-nguyen-tac/sua-du-lieu-prod-0812.md`).

## Hiện trạng (đọc `origin/gop_db` 08/12)
- Gửi duyệt (`ContractService::submit`) chỉ kiểm từng phần: `executionTermsErrors` (đã chọn điều kiện hiệu lực chưa) và
  `ContractPaymentScheduleService::submitErrors` (lịch thanh toán đủ ô, đủ 100%). Không phần nào đối chiếu hai bên.
- Đã có luật: từ 2 đợt trở lên, đợt 1 phải tính "Kể từ ngày ký" hoặc "Kể từ ngày hợp đồng có hiệu lực".
- Màn Sửa kiểm song song cùng luật (`pages/assign/contracts/_id/edit.vue`, `paymentScheduleErrors`).
- Tìm trong code HĐ hãng ERP không thấy điều kiện hiệu lực theo đặt cọc ⇒ đây là luật riêng của HRM.

## Phương án
1. Chỉ chặn lúc gửi duyệt. Ít việc nhất, nhưng không bắt được HĐ đã gửi duyệt trước khi có bản này.
2. **Chặn lúc gửi duyệt + nhắc ở hộp "Xác nhận khách hàng đã ký" (đề xuất).** Bắt được cả HĐ cũ đang chờ khách ký.
3. Như 2, thêm chức năng đổi điều kiện hiệu lực khi HĐ đã ký. Phải định người được đổi, người duyệt, chứng từ kèm; nên tách riêng nếu
   sau này vẫn hay gặp.

## Thiết kế theo phương án 2
Chỉ áp dụng HĐ bán (`type = 1`) có `effective_condition = 2`. PLBS, PLG, HĐNT, ĐHNT giữ nguyên. Lưu nháp không bị chặn.

### Luật khi gửi duyệt
| # | Điều kiện sai | Câu báo | Hiện ở ô |
|---|---|---|---|
| L1 | Đợt 1 không phải "Đặt cọc" hoặc "Tạm ứng" | Hợp đồng hiệu lực theo đặt cọc thì lần thanh toán 1 phải là Đặt cọc hoặc Tạm ứng. Khách không trả trước thì chọn "Kể từ ngày ký" | Điều kiện hiệu lực |
| L2 | Đợt 1 là Đặt cọc / Tạm ứng nhưng mốc không phải "Kể từ ngày ký" | Hợp đồng hiệu lực theo đặt cọc thì lần 1 phải tính kể từ ngày ký | Điều kiện thanh toán của lần 1 |

- L2 chặn chứ không chỉ cảnh báo: cọc chờ hiệu lực, hiệu lực lại chờ cọc nên không tính được hạn thu.
- Đợt 1 chưa chọn loại hoặc chưa chọn mốc thì chỉ báo "Bắt buộc phải nhập" như cũ, không báo chồng.
- Lỗi trả cùng lượt với các lỗi gửi duyệt khác.
- BE là nơi quyết định; màn Sửa kiểm cùng luật, cùng câu để các ô đỏ cùng lúc.
- Gửi duyệt từ màn Chi tiết: hiện đúng câu L1 / L2 rồi sang màn Sửa, không ghép thành "Hợp đồng còn thiếu: Điều kiện hiệu lực".

### Hộp "Xác nhận khách hàng đã ký"
HĐ vi phạm L1 thì hiện thêm dòng cảnh báo dưới câu ghi chú hiện có, vẫn cho bấm Xác nhận (khách đã ký thật thì không thể cấm ghi nhận):

    ⚠ Hợp đồng chưa có lần đặt cọc / tạm ứng. Xác nhận xong, hợp đồng chỉ có hiệu lực khi đã thu tiền và không sửa được
      điều kiện này. Nếu khách không trả trước, hãy nhờ người duyệt cuối hủy duyệt để sửa.

### File dự kiến sửa
- hrm-api: `ContractService.php` (`submit`), `ContractPaymentScheduleService.php` (hàm kiểm mới); test mới `ContractDepositConditionTest`.
- hrm-client: `pages/assign/contracts/_id/edit.vue`, `_id/index.vue`, `components/ContractCustomerSignedModal.vue`,
  `components/contractSubmitErrors.js`; thêm ca e2e.
- Không migration, không quyền mới, không sửa dữ liệu cũ.

### Kiểm
- BE: L1, L2; 1 đợt cọc 100% từ ngày ký qua được; Tạm ứng qua được; điều kiện 1 và 3 không đổi; lưu nháp không bị chặn; PLBS và ĐHNT không đổi.
- Màn hình (Playwright): lỗi đúng ô, sửa xong hết lỗi; gửi từ màn Chi tiết; hộp xác nhận có / không có cảnh báo.

## HĐ đang có trên prod (quét 08/12 17:59)
- Vi phạm L1: id 19 (KH đã ký, user chọn giữ nguyên chờ thu tiền), 20 (Chờ KH ký: thấy cảnh báo), 56 (Chờ TP duyệt).
- Vi phạm L2: 38 (Chờ KH ký), 43, 49 (Chờ BGĐ duyệt). Duyệt tiếp bình thường; chỉ bị kiểm khi gửi duyệt lại.

## Không làm
Đổi điều kiện hiệu lực sau khi khách ký; chặn ở bước duyệt của TP / Pháp chế / BGĐ; HĐ dịch vụ (phân hệ CSKH).

## Kết quả 08/12/2026
- BE: `ContractPaymentScheduleService::depositConditionErrors`, gọi trong `ContractService::submit`. `ContractDepositConditionTest` 8/8.
  Chạy 55 bộ test hợp đồng: 5 bộ có ca đỏ, trùng hệt danh sách ca đỏ trên code gốc.
- FE: file mới `components/contractDepositCondition.js` (luật + câu dùng chung), sửa form Sửa, Chi tiết, popup Xác nhận KH đã ký, câu báo gửi duyệt.
  Sửa điều kiện hoặc lần 1 cho khớp thì câu lỗi tự mất.
- E2E mới `contracts-deposit-condition.spec.ts` 3/3 (COC-1 đỏ trên code gốc). Ca cũ đỏ sẵn trên code gốc: F12, F33 (approval-flow), P20-M1 (form-layout),
  DLV-1 (delivery-plan). PAY-2 đỏ vì ca đã viết theo câu của phần thu/chi chưa commit. Các ca approval-flow về bản in / trang soạn (F16, F25–F47) chưa chạy.
- Deploy: BE và FE cùng lúc; không migration, không quyền.
