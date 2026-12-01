# GĐ40 — Thiết kế lại panel liên hệ (cột hội thoại chat web)

User yêu cầu 23/11/2026: sau GĐ38 (thêm "Chức danh (Mã phòng)" dưới họ tên) panel liên hệ nhìn rối mắt.
Mockup: `mockup.html` (bản 1 — 3 phương án bố cục, đã bỏ) · `mockup-v2.html` (bản 2 — 3 kiểu ảnh, cột C là bản CHỐT).

## Vì sao rối (đo DOM trên mockup dựng theo CSS thật của ConversationRow.vue)

- Dòng cao cố định 66px mà nhét 3 tầng chữ ⇒ lề trên còn 5px (thiết kế 11px), các dòng dính nhau.
- Dòng chức danh (12.5px) và dòng tin cuối (13.5px) cùng màu xám `#6b7280` ⇒ không phân biệt được.
- Dòng 1–1 có 3 tầng, dòng nhóm có 2 tầng, không có vạch ngăn ⇒ danh sách lổn nhổn.

## Phương án đã xem

- Bản 1: PA1 chip mã phòng cạnh tên (chức danh vào tooltip) · PA2 giữ 3 dòng sắp thứ bậc · PA3 chức danh cùng dòng tên
  (cắt "…" ở mọi độ rộng). User: "chưa ổn". Muốn ảnh ấn tượng, khác phần mềm khác; chức danh khác màu, nhỏ hơn;
  có viền mờ và đệm thoáng hơn giữa các liên hệ.
- Bản 2: ảnh kiểu A Squircle chuyển màu (nhóm khảm 2×2) · B Vòng phòng ban (viền màu theo phòng, nhóm lục giác) ·
  C Thẻ nhân viên (dải mã phòng ở chân ảnh, nhóm chồng thẻ).

## Quyết định đã chốt (user 23/11/2026)

- **Ảnh: kiểu C "Thẻ nhân viên" + đổ bóng kiểu A.**
  - Cá nhân: khung 44×50 bo 10px. Phần ảnh cao 36px, dải đen `#1f2937` cao 14px ở chân in MÃ PHÒNG (8.5px đậm, chữ trắng).
    Không có mã phòng thì ảnh phủ kín 50px. Chấm trực tuyến xanh ở góc trên phải.
  - Nhóm: chồng thẻ, gồm 2 thẻ nghiêng phía sau và thẻ trước có tên viết tắt + "n người".
  - Bóng kiểu A: `0 4px 10px -3px <màu đậm của người/nhóm>`, viền sáng mép trên `inset 0 1px 0 rgba(255,255,255,.25)`,
    chữ có bóng nhẹ. Khi không có ảnh, nền ảnh là dải màu chéo 2 tông, chọn theo seed như ChatAvatar hiện tại.
- **Dòng chức danh:** 11.5px, màu **xanh ngọc đậm `#0e8f7e`**, có icon cặp ở đầu dòng. Chỉ in chức danh, KHÔNG lặp mã phòng
  vì mã phòng đã nằm trên thẻ. Dài thì cắt "…".
- **Dòng liên hệ:** viền dưới 1px `#eef1f4`, dòng cuối bỏ viền. Đệm 14px 12px, cao tối thiểu 76px
  (1–1 khoảng 89px). Bỏ bo góc 10px và margin 2px giữa các dòng. Dòng đang mở giữ nền `#e6f5f1` và vạch teal.
- Tiêu đề hội thoại khi mở dùng ảnh thẻ, dòng phụ "Chức danh · Mã phòng · Đang hoạt động".

## Đánh đổi đã biết

- Mỗi màn hiện ít hội thoại hơn khoảng 25% (khoảng 7 thay vì 9 ở cùng chiều cao).

- **Phạm vi ảnh thẻ (chốt 23/11):** CHỈ danh sách hội thoại (`ConversationRow`) + tiêu đề hội thoại (`ChatPane` đầu khung).
  Các chỗ khác dùng `ChatAvatar` (tin nhắn, Danh bạ, thành viên, gợi ý @, chuyển tiếp, bình luận, popup hồ sơ, màn nhóm)
  giữ nguyên ảnh tròn.

- **Số "n người" trên ảnh nhóm (chốt 23/11):** hiện. BE thêm `member_count` vào API danh sách hội thoại
  (`ConversationService::present`) bằng 1 query đếm gộp `GROUP BY conversation_id` cho cả trang (thành viên `left_at IS NULL`),
  không đếm từng dòng. Số chỉ cập nhật khi tải lại danh sách (không đẩy realtime khi có người vào/rời). Có PHPUnit.

- **App mobile TPE_APP làm cùng đợt (chốt 23/11):** `app/lib/ui/chat/widget/conversation_row.dart` (+ test
  `conversation_row_test.dart`) và đầu màn hội thoại theo cùng khuôn: ảnh thẻ + bóng, chức danh `#0e8f7e` nhỏ hơn tin,
  vạch mờ + đệm. Nhánh riêng tách origin/develop; tới người dùng cần build store mới (store hiện 113).
  Tỉ lệ cỡ chữ/khung trên app chốt khi đo máy ảo.

## Để người làm tự xử lý (kiểm khi code)

- Chế độ cột thu gọn (68px, chỉ hiện ảnh): thẻ 44×50 vẫn vừa, cần đo lại khi code.

## Điều chỉnh sau khi thử (user 23/11/2026 tối) — THAY phần "kiểu C" ở trên

- **Bỏ mọi dải nền đen** (mã phòng ở chân thẻ người, "n người" ở thẻ nhóm). Lý do user nêu: "nhìn không hợp về phong thuỷ".
- **Cá nhân:** thẻ ảnh 44×50 phủ kín, giữ bóng màu kiểu A. Dòng chức danh trở lại khuôn GĐ38 **"Chức danh (Mã phòng)"**,
  vẫn 11.5px xanh ngọc `#0e8f7e` + icon cặp.
- **Nhóm:** phải có ảnh thành viên (lấy từ `avatars`, ≤ 4 người, API đã trả). Chỉ hiện SỐ thành viên như Zalo, không có
  chữ "người". Mockup `mockup-v4-anh-nhom.html`: PA1 cụm ảnh tròn kiểu Zalo · PA2 lưới 2×2 trên thẻ · PA3 2 thẻ ảnh chồng
  + chấm số. Bản 3 (`mockup-v3-anh-nhom.html`, còn dải đen) đã bỏ. **Chờ user chọn PA.**
- **Chốt ảnh nhóm (user 23/11 tối): PA3 bản 4, kiểu dòng "Nhóm test vs TK của Thuý"** → mockup `mockup-v5-anh-nhom.html`.
  - Thẻ TRƯỚC = chữ tắt tên nhóm trên gradient theo id nhóm, có bóng màu. Sau này có chức năng chọn ảnh nhóm ⇒ thẻ trước hiện ảnh nhóm.
  - 2 thẻ SAU = ảnh 2 thành viên đầu trong `avatars`. Chấm số = `member_count` (≥ 100 ⇒ "99+"), không chữ "người".
  - Rê chuột vào ảnh nhóm (web): 2 thẻ sau xoè rộng + ảnh thành viên xoay vòng (≤ 4 người, 0.9s/lượt); rời chuột về như cũ.
    Nhóm ≤ 2 ảnh ⇒ chỉ xoè, không xoay.
  - Đánh đổi: lúc đứng yên 2 thẻ sau chỉ lộ một dải ~10px, mặt thành viên chỉ thấy rõ khi rê chuột.
  - **Web rê chuột (chốt):** xoè rộng hơn để thấy rõ mặt: thẻ trước nghiêng −6°, 2 thẻ sau ra left 20px / 38px (8° / 18°),
    đè tạm lên đầu dòng tên trong lúc rê chuột. Chấm số bám góc thẻ trước.
  - **App (chốt 1 + 2):** đứng yên như web lúc chưa rê chuột; NHẤN GIỮ ảnh nhóm ⇒ xoè + xoay như web, thả tay về như cũ.
- **Ảnh bị cắt mặt (user báo 23/11, NV Nguyễn Thị Cần trên máy ảo):** ảnh HRM là ảnh thẻ dọc 2:3 (vd 472×709), mặt ở ~10–55%
  chiều cao. Bản đang chạy chỉ cho ảnh ô 36px (dưới là dải mã phòng) + căn giữa ⇒ mất đỉnh đầu, dải đè lên cằm.
  **Sửa:** bỏ dải (đã chốt) ⇒ ảnh phủ 50px + căn lệch lên trên `object-position: 50% 15%` (Flutter `Alignment(0, -0.7)`)
  ⇒ thấy trọn đầu + mặt. Áp cho mọi ảnh thành viên trong thẻ (cá nhân, 2 thẻ sau của nhóm, đầu phòng chat). Đã so bằng 3 ảnh thật.
- **Ảnh cá nhân TRÒN (user 24/11/2026: "ảnh cá nhân vẫn bo tròn hợp lý hơn"):** đường kính 48px, giữ bóng màu + căn lệch lên
  trên, chấm xanh trực tuyến góc DƯỚI phải (như ảnh tròn cũ). Áp cho danh sách + đầu phòng chat 1–1, web + app. Nhóm giữ chồng thẻ.
