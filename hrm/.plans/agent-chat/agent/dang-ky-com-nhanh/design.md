# Đăng ký cơm nhanh qua TPE SMART AGENT (BGĐ) — design tóm tắt

> Phụ trách: @namdangit · 29/11/2026 · bản thiết kế chờ user duyệt, CHƯA đụng source
> Spec đầy đủ: `docs/superpowers/specs/agent-chat/2026-11-29-dang-ky-com-nhanh-design.md`

## Mục tiêu
BGĐ bấm câu gợi ý "Đăng ký cơm trưa hôm nay" trong khung chat AGENT (web + app) → thẻ 2 nút địa điểm (Phòng ăn VIP /
Tại phòng BGĐ) → 1 chạm là xong, kể cả sau giờ chốt. Suất vào danh sách đăng ký như suất thường. Người tiếp nhận cấu hình
sẵn nhận thông báo hệ thống mỗi lần đăng ký / đổi địa điểm / huỷ.

## Quyết định lớn
- Kiến trúc: thao tác nhanh = 1 lượt AGENT `kind=action`, **không qua AI**, không tính hạn mức/ngân sách/thống kê.
- Quyền mới `rice.dang_ky_com_nhanh_agent.create`, gán cho vai trò Ban giám đốc.
- Cấu hình ở Thiết lập QL cơm: địa điểm hiện trên thẻ + người tiếp nhận (2 key `rice_settings` dạng json).
- BGĐ là ngoại lệ riêng: bỏ qua hạn giờ, trần đăng ký, trần huỷ; không chiếm slot nhân viên; huỷ không đẩy người chờ.
- Cột `rice_registrations.source` đánh dấu suất qua AGENT; báo cáo chi tiết phân biệt được.
- Kênh báo: thông báo hệ thống chung (chuông + push + toast). Chat vào "My files" để đợt sau.

## Phạm vi kỹ thuật
- 2 migration: `agent_turns.kind` thêm `action` (DB chính) · `rice_registrations.source` (DB cơm `mysql_tpe`).
- Sửa hàm dùng chung `countRegisterRiceRegistration` (loại suất `agent`) — hỏi user trước.
- Repo: hrm-api, hrm-client, TPE_APP.

## Trạng thái code (29/11/2026)
- **29/11 ĐÃ DEPLOY PROD TPE** (api 11ede7f6d · client 3df61cc05, có chặn sau giờ ăn): 2 migration 2026_11_29_000001/000002 đã chạy; site 200. App develop 26c465d CHƯA phát hành store. Còn việc tay: cấp quyền BGĐ, cấu hình địa điểm + người tiếp nhận.
- 29/11: ĐÃ lên origin/gop_db (api eb7451cd2 · client 151b78685), app develop 07450a2; CHƯA deploy prod. Worktree wt-com-nhanh ĐÃ XOÁ (nhánh còn trên origin: gop_db-dang-ky-com-nhanh). (Trước đó: code ở) Worktree `/Users/dnsnamdang/Documents/DNSMEDIA/websites/wt-com-nhanh/{hrm-api,hrm-client}` nhánh `gop_db-dang-ky-com-nhanh` (từ origin/gop_db api 02eff1074 · client 29ae18903); app `wt-com-nhanh/TPE_APP` nhánh `feature/agent-dang-ky-com-nhanh` (từ develop 0fecd05).
- E2E (không nằm trong git): `HRM/e2e/tests/agent/agent-rice-quick.spec.ts`.
- Test BE nằm ngoài phpunit.xml ⇒ chạy theo đường dẫn: `php vendor/bin/phpunit Modules/Rice/Tests` và `Modules/Agent/Tests/Feature/AgentActionApiTest.php`.
- 2 migration ĐÃ chạy trên DB local db_gop_6_11.

## Checklist deploy
1. hrm-api: chạy LẺ 2 migration bằng `--path`:
   - `Modules/Agent/Database/Migrations/2026_11_29_000001_add_action_kind_to_agent_turns.php` (DB chính — enum `agent_turns.kind` thêm `action`)
   - `database/migrations/2026_11_29_000002_add_source_to_rice_registrations_table.php` (bảng cơm — cột `source` + index)
2. Kiểm prod `DB_DATABASE_TPE` == `DB_DATABASE` (migration cơm chạy trên connection mặc định như migration rice cũ). Khác nhau ⇒ chạy lại migration 2 với `--database=mysql_tpe`.
3. `permission:catalog-sync` (build_tpe tự chạy) ⇒ có mã `rice.dang_ky_com_nhanh_agent.create`.
4. `/admin/roles`: cấp mã trên cho vai trò Ban giám đốc; BGĐ phải có sẵn `assign.tpe_agent.use` (quyền dùng AGENT).
5. Hành chính: Thiết lập QL cơm → tab "Đăng ký cơm nhanh (BGĐ)" chọn địa điểm (Phòng ăn VIP, Tại phòng BGĐ) + người tiếp nhận. Người tiếp nhận cần quyền xem Báo cáo cơm chi tiết (bấm thông báo mở màn này).
6. `php artisan queue:restart` (job mới `NotifyAgentQuickReceivers` trên queue `rice_notifications`).
7. hrm-client: build như thường.
8. App TPE_APP: phát hành bản mới. App cũ gặp thẻ `rice_quick` sẽ không vẽ được (chỉ BGĐ có quyền mới tạo ra thẻ này).
