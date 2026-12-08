# #12503 — [ERP => HRM] Popup xác nhận Không duyệt, Hủy duyệt — @khoipv
Redmine http://quanly.dnsmedia.vn/issues/12503 · phân hệ ghi trên task: Vận chuyển · nhánh `develop` (con của gop_db)

Yêu cầu (nguyên văn): Đồng bộ UI popup theo màn hình Không duyệt của màn https://dev-hrm.eteksofts.com/transport/other-delivery-trips

## Chốt với user (08/12/2026)
- Phạm vi: **toàn bộ màn port ERP** (màn mới có V2Base), không chỉ Vận chuyển.
- HĐ vận chuyển giữ chữ **"Từ chối"** như ERP, chỉ đồng bộ khung.
- Cách làm: **helper MỚI `this.$rejectReason({...})`** (`plugins/reject-reason-dialog.js`) — mount chính `V2BaseRejectApproveModal` (không sửa component chung nào), trả Promise.
- Câu giải thích / hỏi lại trong thân popup: bỏ câu hỏi lại, câu nói hậu quả chuyển vào **placeholder** ô lý do.
- Subagent: Opus 5.5.

## Khuôn chuẩn (màn Chuyến xe khác, `OtherDeliveryTripForm.vue` + `V2BaseRejectApproveModal`)
- Header: icon tròn đỏ `ri-close-circle-line` + tiêu đề "Không duyệt <đối tượng> <MÃ>" (có mã phiếu) + ×.
- Thân: đúng 1 ô "Lý do không duyệt *" (V2BaseTextarea), lỗi đỏ ngay dưới ô; hậu quả ghi ở placeholder.
- Footer: nút đỏ đặc icon `ri-close-circle-line` "Không duyệt" (/"Hủy duyệt"/"Từ chối") + nút tertiary "Hủy" icon `fas fa-arrow-left` (nút xác nhận là "Hủy duyệt" thì nút thoát là "Đóng").

## Phạm vi (new-screens-sweep)
```
python .claude/skills/new-screens-sweep/inventory.py --has "Không duyệt|Hủy duyệt|Huỷ duyệt" --format paths   # 101 file
+ pages/transport/delivery-contracts/{components/ApproveModal.vue,_id/index.vue} (popup "Từ chối")
```
Chia 6 lô theo phân hệ (transport+warehouse+components / assign / customer-care / finance b-d-f / finance p / finance còn lại+payroll+admin).

## Phase 1 — Helper + màn mẫu
- [x] `plugins/reject-reason-dialog.js` — `$rejectReason({ title, reasonLabel?, reasonPlaceholder, textAccept='Không duyệt', textClose?, max?, field='reason', onSubmit? })`; bắt buộc lý do, 422 dưới ô, lỗi khác toast; đăng ký `nuxt.config.js` (client)
- [x] Màn mẫu: Chuyến xe chở hàng `DeliveryTripApproveForm.vue` — bỏ V2BaseModal tự dựng (tiêu đề thiếu mã, nút Hủy thiếu icon) → `$rejectReason`

## Phase 2 — Áp đồng loạt (subagent 6 lô, Opus 5.5)
- [x] Lô 1 transport + warehouse + components: SplitJoinRejectModal, ProductForm (hàng tạm), PriceAsking (XNK Hủy duyệt nhóm), PriceCalculate, THGVC + HĐVC (tách Không duyệt/Từ chối khỏi ApproveModal, "Từ chối" giữ chữ), Báo hàng thừa thiếu (xoá RejectModal), 2 màn kiểm kê (ApproveNoteModal chỉ còn Duyệt)
- [x] Lô 2 assign: Hợp đồng + Phụ lục giảm (Từ chối / Hủy duyệt tách khỏi popup mode-chung, popup cũ còn Đóng), Hỗ trợ kế toán HĐ, Bàn giao
- [x] Lô 3 customer-care: Chờ giao việc (Hủy duyệt HĐ), Phiếu xử lý yêu cầu, Phiếu cung cấp thông tin (Từ chối tiếp nhận), Phiếu nhập kết quả, HĐ dịch vụ
- [x] Lô 4 finance b/d/f: Điều chỉnh công nợ + YC vận chuyển (xoá RejectModal), Đề nghị thu tiền, Quyết toán thưởng (F: chỉ hỏi Có/Không — giữ, chỉnh tiêu đề + icon), xuất/gia hạn hàng mượn, YC hạch toán mua DV
- [x] Lô 5 finance p: hủy/gia hạn/điều chuyển/xuất giữ hàng, YC xuất hàng, chuyển hàng nhập thẳng, YC nhập hàng, duyệt giá bán (1 + hàng loạt), YC chuyển hàng
- [x] Lô 6 finance còn lại: YC hạch toán DV, YC hạch toán BHSC, Phiếu nhập kho
- [x] Tự làm: 4 mixin riêng màn (`utils/mixins/businessTarget|divisionMarket|divisionMarketEmployee|employeePlanActionsMixin.js` — Từ chối / Hủy duyệt), Đề nghị xuất kho + Phiếu xuất kho (Từ chối)
- [x] Helper: không toast lần 2 các lỗi interceptor `plugins/axios.js` đã toast (mất mạng/401/403/428/500/504)
- [x] Verify: vcheck 56 file đổi → `OK 56`; 4 RejectModal đã xoá không còn import; grep `$confirm` Không duyệt/Hủy duyệt chỉ còn Quyết toán thưởng (F)

## Phase 3 — Phiếu chi (user chốt gộp 08/12)
- [x] FE `BillPaymentRequestForm.vue`: Từ chối gọi `$rejectReason` — 1 ô "Lý do từ chối *", gửi cùng nội dung vào cột ghi chú của cấp đang giữ phiếu (note / note_accountant_dept / note_chief_accountant / note_board_of_manager theo status 2-5) LẪN `reject_comment`; lỗi 422 theo khoá cột ghi chú; xoá `components/RejectModal.vue` (không ai khác import)
- [x] BE `BillPaymentApprovalService::rejectNote()`: lý do trùng ghi chú cấp thì lịch sử chỉ ghi 1 lần (phiếu cũ 2 ô khác nhau vẫn ghi đủ). `php -l` OK

## Còn mở — chờ user quyết
- `assign/my-job/components/AssignBusinessTab.vue` (Phiếu công tác, dùng `confirm-cancel-approve` cũ, BE không bắt lý do) — chưa sửa (F).
- `finance/warehouse-prepick-requests` nút Không duyệt không có popup (như ERP) — giữ.
- `components/finance/split-join-export`: nút trên màn ghi "Từ chối", popup ghi "Không duyệt".
- Ngoài phạm vi, chưa đụng: các popup "Từ chối tiếp nhận xử lý" (Chờ giao việc, HĐ dịch vụ), "Từ chối" báo giá (`QuotationRejectModal`), phiếu đặt phòng, gia hạn task/issue; màn assign cũ dùng `confirm-cancel-approve`.

### Checkpoint — 2026-12-08
Vừa hoàn thành: Phase 1 + 2 + 3 — ĐÃ PUSH develop 08/12: client `ae6227a03`, api `d75780ba8`. Không migration.
Đang làm dở: —
Bước tiếp theo: user mở trình duyệt kiểm (Ctrl+Shift+R; có thêm plugin mới trong nuxt.config → phải restart nuxt); quyết các mục "Còn mở".
Blocked: chờ user
