# Brief chung — khảo sát phụ lục hợp đồng ERP (27/11/2026)

## Bối cảnh
HRM đã có "Hợp đồng bán hàng" (bảng `hrm_contracts`, module `hrm-api/Modules/Assign`, màn `/assign/contracts`) = chuyển
HĐ hãng ERP (`FirmContract`, bảng `firm_contracts`) sang, GỘP 3 loại HĐ ERP (bán / nguyên tắc / dự án) thành 1 HĐ, tạo 1-1 từ
báo giá. Tóm tắt HRM: `HRM/.plans/hop-dong/design.md`. HRM CHƯA có phụ lục. User chốt: "khảo sát thật kỹ ERP ⇒ làm đủ các loại
phụ lục như ERP". Khảo sát này là nền cho bản thiết kế, nên phải ĐÚNG và ĐỦ CHI TIẾT để người khác code lại được mà không mở ERP.

## Nguồn
- ERP: `/Users/dnsnamdang/Documents/DNSMEDIA/websites/ERP-HRM/ERP/TanPhatDev` (Laravel + AngularJS/Blade).
  ⚠️ Bản checkout local CHẬM 82 commit so với `origin/gop_db` ⇒ đọc bằng `git show origin/gop_db:<file>` và
  `git grep -n <pattern> origin/gop_db -- <path>` (đã fetch). Không checkout / không sửa gì trong repo.
- `firm_contracts.type` (đếm rehearsal): 1 HĐ hãng 17.675 · 2 PL bổ sung 1.141 · 3 PL giảm 1.067 · 4 HĐ dự án 398 ·
  5 PL bổ sung HĐDA 213 · 6 PL giảm HĐDA 45 · 7 = 761 · 8 = 5.948 · 9 = 628 · 10 = 75 (7/8/9/10: tự tra nghĩa trong code).
  Khảo sát 18/11: 9 = HĐNT PLBS, 10 = DHNT PLG; phụ lục điều khoản `contract_term_annexes` chỉ gắn bảng cũ `contracts`, 0 dòng.
- DB đọc được (CHỈ ĐỌC, chỉ SELECT): chạy trong `/Users/dnsnamdang/Documents/DNSMEDIA/websites/wt-thanh-ly-nguoi-lap/hrm-api`
  `php artisan tinker --execute='...DB::select("select ...")...' 2>/dev/null` (DB `hrm_erp_rbac_rehearsal`, có bảng ERP).
  Cảnh báo imagick ở stderr là bình thường. TUYỆT ĐỐI không INSERT/UPDATE/DELETE, không chạy migration.

## Yêu cầu báo cáo
- Viết tiếng Việt, ghi `file:dòng` (đường dẫn trong repo ERP, theo origin/gop_db) cho mọi khẳng định về code.
- Câu báo lỗi, nhãn nút, nhãn ô, tên quyền: chép NGUYÊN VĂN.
- Phân biệt rõ "đã kiểm trong code/DB" và "chưa kiểm xong". Không đoán. Thấy lỗi/điểm lạ của ERP thì ghi mục "Lỗi / điểm lạ ERP".
- Dùng DB để đối chiếu: số dòng theo status, cột thực sự có dữ liệu, ví dụ 1–2 phụ lục thật (chỉ id/mã/số, không chép tên khách / tên NV).
- Ghi báo cáo vào file được giao (Write), trả về cho controller CHỈ: đường dẫn file + 5–10 dòng tóm tắt điểm quan trọng nhất + các điểm chưa kiểm xong.
- Không dispatch subagent khác.
