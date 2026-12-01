# Phiên bản nội dung — tab "AI tạo biên bản" (Meeting)

Ngày: 20/11/2026 · Trạng thái: CHỜ DUYỆT · Nhánh: `meeting-ai-bien-ban` (rồi cherry-pick `develop` như các đợt trước — user chấp nhận để ở develop 20/11)

## Mục đích
Mỗi lần AI soạn / Tạo lại / người dùng sửa, bản trước KHÔNG mất. Người dùng (người tạo / chủ trì meeting) cần:
**xem lại** bản cũ · **khôi phục** bản cũ khi cần · **so sánh** 2 bản.

## Phạm vi
- Áp cho 4 phần: Nội dung chi tiết · Tóm tắt · Kết luận · Nhiệm vụ (user chọn phương án 1 cho Nhiệm vụ).
- Ngoài phạm vi: lịch sử theo file ghi âm (tải file mới ⇒ biên bản mới, lịch sử bắt đầu lại v1 — như hiện tại);
  không giới hạn số phiên bản.

## Khi nào sinh phiên bản
| Sự kiện | Nhãn nguồn |
|---|---|
| AI soạn lần đầu một phần | AI soạn |
| Bấm Tạo lại | AI tạo lại |
| Sửa → Lưu (3 phần chữ) · Lưu nháp (Nhiệm vụ) | Sửa tay |
| Khôi phục vN | Khôi phục từ vN |

- *(Claude chốt)* Nội dung trùng y hệt phiên bản mới nhất ⇒ không sinh bản mới (bấm Lưu không đổi gì).
- *(Claude chốt)* Bấm **Giao nhiệm vụ** (chỉ đổi trạng thái gợi ý ⇒ đã giao) KHÔNG sinh phiên bản.
- *(Claude chốt)* Dữ liệu đã có trước khi làm tính năng: không chạy migration dữ liệu. Lần đầu phần đó sắp có bản
  mới mà chưa có lịch sử ⇒ ghi nội dung hiện tại thành v1 "Bản trước khi có lịch sử" rồi mới ghi bản mới.

## Khôi phục
- Khôi phục KHÔNG xoá/ghi đè lịch sử: nội dung vN thành bản đang dùng + thêm 1 phiên bản mới "Khôi phục từ vN".
- 3 phần chữ: thay toàn bộ nội dung.
- Nhiệm vụ: việc **đã giao** hiện tại luôn giữ nguyên; chỉ thay các gợi ý **chưa giao** bằng các gợi ý chưa giao
  của vN (gợi ý nào trong vN nay đã giao — trùng id — thì bỏ qua).
- Hỏi xác nhận trước khi khôi phục; đang sửa / AI đang soạn phần đó thì không cho khôi phục.

## So sánh
- Chọn 2 phiên bản ⇒ xem 2 cột cạnh nhau.
- 3 phần chữ: so theo dòng, dòng bị bỏ nền đỏ, dòng thêm nền xanh. Hàm so sánh tự viết (LCS theo dòng), không cài gói.
- Nhiệm vụ: so theo từng việc (khớp theo id gợi ý, không khớp được thì theo tên): Thêm · Bỏ · Đổi (tên / người làm /
  hạn / số giờ / ưu tiên — tô đúng trường đổi).

## Giao diện
- Thanh mỗi phần thêm nút nhỏ **"Lịch sử (n)"** cạnh Sửa / Copy / Tạo lại (style V2BaseButton size sm như nút sẵn có).
- Bấm mở panel lịch sử (khuôn panel/modal sẵn có của app — chốt khi làm mockup):
  ```
  Lịch sử · Tóm tắt                         [So sánh 2 bản đã chọn]
  ☐ v4  Khôi phục từ v2 · Nam · 20/11 19:40   (đang dùng)
  ☐ v3  Sửa tay        · Nam · 20/11 19:10   [Xem] [Khôi phục]
  ☐ v2  AI tạo lại     · Nam · 20/11 18:55   [Xem] [Khôi phục]
  ☐ v1  AI soạn        · Nam · 20/11 18:30   [Xem] [Khôi phục]
  ```
- Xem: nội dung hiển thị đúng dạng tài liệu như phần chính (meetingAiHtml) / thẻ nhiệm vụ chỉ đọc.
- Làm mockup HTML trước để user duyệt.

## Lưu trữ (user chọn hướng 1)
Bảng mới `meeting_ai_minute_versions` (1 migration):
`id · minute_id · part (detail|summary|conclusion|tasks) · version_no · source (ai|ai_regen|manual|restore|baseline) ·
restored_from (version_no, null) · content (longtext, phần chữ) · tasks_json (json, phần Nhiệm vụ) · created_by · created_at`
— index (minute_id, part, version_no) unique.

- Bảng `meeting_ai_minutes` vẫn giữ bản đang dùng như nay ⇒ luồng hiện tại gần như không đổi; ghi phiên bản trong
  cùng transaction với lúc ghi bản đang dùng (job GenerateMeetingAiPart · API saveParts · API khôi phục mới).
- API mới (cùng group `/{id}/ai-minutes`, quyền như cũ `Meeting::canEdit`):
  `GET  {minute}/versions?part=` (danh sách, không kèm nội dung) ·
  `GET  {minute}/versions/{version}` (nội dung) ·
  `POST {minute}/versions/{version}/restore`.
- Resource biên bản trả thêm số phiên bản mỗi phần (cho nút "Lịch sử (n)").

## Kiểm
- Test BE: sinh phiên bản theo từng sự kiện, bỏ qua khi trùng, baseline, khôi phục 3 phần chữ, khôi phục Nhiệm vụ giữ
  việc đã giao, quyền (không phải người tạo/chủ trì ⇒ 403).
- Playwright local + dev: nút Lịch sử, xem, so sánh (đếm dòng đỏ/xanh trong DOM), khôi phục rồi số phiên bản tăng.
