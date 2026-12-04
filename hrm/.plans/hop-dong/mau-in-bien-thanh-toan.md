# Mẫu in HĐ bán — biến thanh toán tách đợt (01/12/2026)

**ĐÃ DEPLOY PROD TPE 01/12/2026** (api `442f0a117`, client không đổi, không migration).
Code: hrm-api nhánh `gop_db-hd-bien-thanh-toan` → đã lên gop_db (`ContractPrintService::paymentVariables`, `PrintTemplateVariable::salePaymentVariables`).
Chốt cách áp vào mẫu: **người quản trị tự sửa mẫu trên màn Mẫu in** (không migration đè mẫu prod).
Lưu ý: HĐ lưu bản sao lời văn lúc tạo ⇒ sửa mẫu chỉ áp cho HĐ tạo sau.

## Biến

| Biến | Giá trị |
|---|---|
| `SO_DOT_THANH_TOAN` | Số đợt |
| `THANH_TOAN` | (giữ nguyên) các đợt, mỗi đợt 1 dòng |
| `THANH_TOAN_CO_DIEU_KIEN` | như `THANH_TOAN` + điều kiện mỗi đợt |
| `BANG_THANH_TOAN` | bảng Đợt · Loại · Tỷ lệ · Số tiền · Điều kiện · Hạn · Ghi chú + tổng |
| `THANH_TOAN_DOT_N_LOAI` | tạm ứng / đặt cọc / thanh toán (chữ thường) |
| `THANH_TOAN_DOT_N_PHAN_TRAM` | 30% |
| `THANH_TOAN_DOT_N_SO_TIEN` | 271,296,864 |
| `THANH_TOAN_DOT_N_SO_TIEN_BANG_CHU` | Hai trăm … đồng |
| `THANH_TOAN_DOT_N_DIEU_KIEN` | trong vòng 7 ngày kể từ ngày ký hợp đồng · ngay khi giao hàng đợt 2 |
| `THANH_TOAN_DOT_N_HAN` | dd/mm/yyyy (thực tế, chưa có thì dự kiến; chưa xác định ⇒ trống) |
| `THANH_TOAN_DOT_N_GHI_CHU` | ghi chú đợt |

N = 1…5 có trong danh sách biến; đợt không có ⇒ rỗng; HĐ > 5 đợt vẫn dùng được N = 6, 7…

Điều kiện sinh từ (mốc + số ngày): ký hợp đồng · hợp đồng có hiệu lực · phê duyệt thiết kế · giao hàng đợt N /
giao đủ toàn bộ hàng hoá · lắp đặt · chạy thử · nghiệm thu; số ngày > 0 ⇒ "trong vòng N ngày kể từ ngày …", = 0 ⇒ "ngay khi …".

## Đoạn dán vào mẫu (mục 3.2 của HD-01A … HD-07B)

Mở mẫu → nút **Nguồn** (Source) của trình soạn → tìm đoạn có `{{THANH_TOAN}}` → thay theo 1 trong 3 cách.

### Cách A — đổi 1 biến (nhanh nhất)

Thay `{{THANH_TOAN}}` bằng `{{THANH_TOAN_CO_DIEU_KIEN}}`. Có thể xoá luôn đoạn đỏ "LƯU Ý: … tham khảo theo mẫu …" và các dòng a) b) c) điền tay bên dưới.

### Cách B — câu riêng từng đợt (thay đoạn "LƯU Ý" + a) b) c))

Dành cho mẫu cố định số đợt (vd HD-02A 3 đợt). Đợt không nhập trên phần mềm sẽ in câu rỗng ⇒ chỉ dùng khi số đợt cố định.

```html
<p class="MsoBodyTextIndent" style="margin-bottom:8px; margin-top:8px; text-align:justify"><span style="font-size:18px"><span style="line-height:1.2"><span style="font-family:Times New Roman,serif">
<strong>a) Thanh toán lần 1:</strong> Bên A {{THANH_TOAN_DOT_1_LOAI}} cho Bên B {{THANH_TOAN_DOT_1_PHAN_TRAM}} tổng giá trị hợp đồng, tương đương số tiền là: {{THANH_TOAN_DOT_1_SO_TIEN}} đồng (Bằng chữ: {{THANH_TOAN_DOT_1_SO_TIEN_BANG_CHU}}) {{THANH_TOAN_DOT_1_DIEU_KIEN}} để Bên B chuẩn bị giao hàng cho Bên A. Tiền đặt cọc sẽ được trừ vào giá trị Hợp đồng khi các Bên quyết toán Hợp đồng.<br />
<strong>b) Thanh toán lần 2:</strong> Bên A thanh toán tiếp cho Bên B {{THANH_TOAN_DOT_2_PHAN_TRAM}} tổng giá trị hợp đồng, tương đương số tiền là: {{THANH_TOAN_DOT_2_SO_TIEN}} đồng (Bằng chữ: {{THANH_TOAN_DOT_2_SO_TIEN_BANG_CHU}}) {{THANH_TOAN_DOT_2_DIEU_KIEN}}.<br />
<strong>c) Thanh toán lần 3:</strong> Bên A thanh toán nốt cho Bên B {{THANH_TOAN_DOT_3_PHAN_TRAM}} tổng giá trị hợp đồng, tương đương số tiền là: {{THANH_TOAN_DOT_3_SO_TIEN}} đồng (Bằng chữ: {{THANH_TOAN_DOT_3_SO_TIEN_BANG_CHU}}) {{THANH_TOAN_DOT_3_DIEU_KIEN}}.
</span></span></span></p>
```

Giữ nguyên các câu ràng buộc riêng của mẫu gốc (chậm giao hàng tương ứng, thu hàng về…) — chỉ thay phần "……… đồng (Bằng chữ………) trong vòng … ngày …" bằng biến.

### Cách C — bảng

Thay `{{THANH_TOAN}}` bằng:

```html
<div>{{BANG_THANH_TOAN}}</div>
```

(Đặt trong `<div>`, không đặt trong `<p>` — bảng nằm trong thẻ `<p>` là HTML sai, trình soạn có thể tách đoạn.)

## Đã kiểm (01/12/2026, rehearsal, HĐ 734 sửa tạm rồi trả)

- PHPUnit `ContractPrintPaymentVariablesTest` 8/8; 5 bộ bản in / tiến độ thanh toán cũ 45/45.
- Bản in: biến điền đủ, không sót `{{…}}`; bảng rộng = khung (716px), viền 1px.
- Màn sửa mẫu 64: nhóm "III. THANH TOÁN" đủ 38 biến.
