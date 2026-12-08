# Design — KT không lập được PXBHM cho 2 phiếu YC cũ (type=3 dính loại-HĐ)

## Triệu chứng (08/12)
Màn HRM `/finance/borrow-sells/create?request_id=5762` (Lập phiếu xuất bán hàng mượn) — bấm Lập phiếu báo đỏ **"Chỉ hỗ trợ lập phiếu xuất bán cho yêu cầu hàng thường"**. Phiếu YC PYCXBHM-05762, HĐ loại "HĐ HRM".

## Nguyên nhân gốc (lần tới nơi — code gop_db + dữ liệu prod `hrm_erp_gop`)

Cột `borrow_sell_requests.type` = **loại hàng** (`HANG_THUONG=1` / `HANG_KM=2`), KHÔNG phải loại hợp đồng (loại HĐ nằm ở `contractable_type`).

- `BorrowSellService::store()` (`Modules/Finance/Services/BorrowSell/BorrowSellService.php:89`) guard mới (commit `99f08bf6cc`, feat T7): `if ((int)$parent->type !== HANG_THUONG) throw "Chỉ hỗ trợ...hàng thường"` — HRM chỉ port nhánh hàng thường, chưa port nhánh KM/tabs.
- `BorrowSellRequestService::fillHeader()` (`BorrowSellRequestService.php:232-235`, fix **#12359** commit `412a22c1f`, đợt Redmine 03/12): BE **ép** `type = HANG_THUONG` khi tạo YC, vì **FE cũ gửi nhầm `contract_type` vào `type`** (HĐ hãng=1, HĐ dịch vụ=2, HĐ HRM=3). Cả 2 commit **đã trên origin/gop_db và đã deploy prod**.

**Dữ liệu prod chứng minh:**
- `borrow_sell_requests` type phân bố: `{1: 5720, 3: 2}` — chỉ **2 dòng type=3**: id **5761** (10:07) và **5762** (10:13), cùng 08/12, đều `contractable_type = Modules\Assign\...\Contract` (HĐ HRM).
- Phiếu **5763** (11:45) cùng là HĐ HRM nhưng `type=1` → tạo được. ⇒ prod nhận fix #12359 trong khoảng **10:13–11:45** sáng 08/12.
- SP của 5761 (1 SP) và 5762 (11 SP): **0 sản phẩm KM** (`contract_promotion_id` đều rỗng) → thực chất là **hàng thường**, chỉ bị dán nhầm `type=3` (giá trị loại-HĐ "HĐ HRM" của FE cũ rò vào).

⇒ 2 phiếu 5761/5762 được tạo **trước khi prod có fix #12359** nên mang `type=3` sai. Guard mới (đúng thiết kế) đòi `type=1` nên **chặn nhầm** 2 phiếu hàng-thường này. Phiếu tạo sau fix (type=1) hoạt động bình thường.

## Kết luận
- **Code gop_db ĐÚNG, không sửa code.** Fix #12359 + guard đều đã lên gop_db + deploy.
- Đây là **dữ liệu cũ (stale)** — 2 YC tạo trong cửa sổ trước khi deploy fix, dính `type=3`.
- "Vừa bổ sung tính năng phải không" → ĐÚNG: đợt bán hàng mượn HĐ HRM mới thêm cả fix type lẫn guard.

## Hướng xử lý
**Sửa dữ liệu 2 dòng** (an toàn: cả 2 là HĐ HRM, 0 SP KM = hàng thường thật):
```sql
UPDATE borrow_sell_requests SET type = 1 WHERE id IN (5761, 5762) AND type = 3;
```
Sau update, KT lập phiếu xuất bán bình thường. **User tự chạy** (prod read-only với Claude).
- Không cần sửa code/guard. Nếu muốn chắc không tái diễn: fix đã deploy rồi nên YC mới luôn type=1; chỉ 2 dòng cũ này cần vá.
