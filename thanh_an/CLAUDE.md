# HRM Project — Hướng dẫn cho AI

## Nguyên tắc chung

- Luôn gợi ý và làm việc bằng tiếng Việt
- Không xử lý commit hay đẩy code lên git
- Không đọc file thư viện hệ thống — tốn token không cần thiết
- Ưu tiên dùng helper có sẵn, tạo helper mới nếu logic dùng lại nhiều nơi
- Khi cần sửa hàm dùng chung → hỏi ý kiến trước khi làm
- FE: Tuân thủ style list của module đang triển khai (mỗi module có thể khác nhau)
- Trước khi làm màn danh sách mới → hỏi có cần phân quyền theo cấp không
- Trước khi viết accessor `is_can_delete` → hỏi điều kiện xóa cụ thể của màn đó
- `.claude`, `.plans`, `docs`, `CLAUDE.md`, `demos` là symlink sang `hrm-claude-config/thanh_an/` — ghi file vào các path này bình thường, KHÔNG cần hỏi xác nhận
- **File demo/prototype HTML standalone** → LUÔN tạo trong thư mục `demos/` (symlink sang `hrm-claude-config/thanh_an/demos/` để đẩy chung repo config). Đặt tên `demo-<ten-man-hinh>.html` (tiếng Việt không dấu, gạch ngang). Cập nhật `demos/README.md` (index). KHÔNG để file demo rải rác trong `hrm-thanhan-api` / `hrm-thanhan-client`.

---

## Tech Stack

| | |
|---|---|
| **Backend** | PHP 7.4, Laravel 8 (`^8.65`), MySQL, Redis |
| **Auth** | JWT (`tymon/jwt-auth ^1.0`) + Laravel Sanctum |
| **Permission** | `spatie/laravel-permission ^5.4` |
| **Module** | `nwidart/laravel-modules ^8.2` |
| **Excel** | `maatwebsite/excel ^3.1` |
| **Storage** | AWS S3 |
| **Frontend** | Nuxt 2.14 (Vue 2), Node 14.21.3 |
| **CSS** | Bootstrap 4 + Bootstrap-Vue 2.15 |
| **State** | Vuex 3.5 |
| **HTTP** | @nuxtjs/axios |
| **Date** | dayjs, vue2-datepicker |
| **Editor** | Quill, CKEditor 5 |
| **Chart** | ApexCharts, Highcharts, Chart.js |

---

## Kiến trúc Module

| # | Module | Backend | Frontend |
|---|--------|---------|----------|
| 1 | Hành chính nhân sự | `Modules/Human` | `pages/human` |
| 2 | Chấm công | `Modules/Timesheet` | `pages/timesheet` |
| 3 | Tính lương | `Modules/Payroll` | `pages/payroll` |
| 5 | Giao việc | `Modules/Assign` | `pages/assign` |
| 6 | Dự án | `Modules/Category` | `pages/category`, `bid_package`, `contract`, `contractor`, `plan`, `sale` |

---

## Tài liệu chi tiết

| Cần gì | Đọc file nào |
|--------|-------------|
| Base classes, Base components (Bootstrap-Vue), Vuex API actions | `docs/shared.md` |
| Pattern CRUD đầy đủ (code mẫu) | `docs/conventions.md` |
| Onboarding dev mới | `docs/onboarding.md` |
| Spec chi tiết của từng feature | `docs/superpowers/specs/YYYY-MM-DD-<feature>-design.md` |

**Skills tự động:** Trước khi thực hiện bất kỳ task nào, quét `.claude/skills/` → đọc tên thư mục → nếu task khớp với tên skill thì đọc `SKILL.md` tương ứng và follow hướng dẫn bên trong. Ví dụ: yêu cầu "tạo SRS" → đọc `.claude/skills/srs-documenter/SKILL.md`, yêu cầu "fix bug" → đọc `.claude/skills/bug-fixer/SKILL.md`.

---

## Quản lý session

**Bắt đầu session mới — bắt buộc theo thứ tự:**
1. Đọc `.plans/STATUS.md`
2. Tìm feature đang ở mục "Đang làm"
3. Đọc `.plans/[feature]/design.md` + `plan.md`
4. Báo lại: "Đang làm [feature], checkpoint cuối: [X], task tiếp theo: [Y]"
5. Chờ xác nhận trước khi bắt đầu


**Khi nhận yêu cầu "tạo tính năng mới" / "tạo feature" — làm NGAY:**
1. Tạo folder `.plans/[feature-name]/`
2. Tạo file `.plans/[feature-name]/design.md` (placeholder, sẽ fill sau brainstorming)
3. Tạo file `.plans/[feature-name]/plan.md` (placeholder, sẽ fill sau khi lên plan)
4. Tạo file `docs/superpowers/specs/YYYY-MM-DD-<feature-name>-design.md` (placeholder, sẽ fill sau brainstorming)
5. Cập nhật `STATUS.md` → thêm vào "Đang làm" (kèm link tới spec chi tiết)
6. Sau đó mới bắt đầu brainstorming / hỏi yêu cầu

**Phân biệt 3 tài liệu của 1 feature:**
- `.plans/[feature]/design.md` — **TÓM TẮT** (1-2 trang): mục tiêu, scope, các quyết định lớn, link sang spec chi tiết
- `.plans/[feature]/plan.md` — task **TỔNG QUÁT** theo Phase → BE/FE (định dạng progress-manager)
- `docs/superpowers/specs/YYYY-MM-DD-<feature>-design.md` — **SPEC ĐẦY ĐỦ**: schema DB, migration script, API contract, validation rule, business rule chi tiết, edge case, downstream impact, UX chi tiết
- Khi brainstorming: fill `docs/superpowers/specs/...` trước (chi tiết) → tóm tắt vào `.plans/[feature]/design.md`
- Khi `wrap up` lần đầu: cả 2 file design phải đầy đủ

**Khi nhận yêu cầu mới (feature/fix/task) — BẮT BUỘC trước khi code:**
1. Cập nhật `.plans/[feature]/plan.md` với danh sách task cụ thể
2. Đánh `[x]` khi xong mỗi task
3. Kể cả fix bug nhỏ cũng phải có task trong plan.md

**Khi nghe "wrap up" — làm ngay 4 việc theo thứ tự:**
1. Cập nhật `plan.md` — đánh `[x]` task xong, ghi checkpoint
2. Cập nhật `STATUS.md` — trạng thái feature hiện tại
3. Nếu là lần wrap up đầu tiên của feature (design.md còn trống hoặc chỉ có placeholder) → cập nhật `.plans/[feature]/design.md` (tóm tắt) VÀ `docs/superpowers/specs/YYYY-MM-DD-<feature>-design.md` (chi tiết đầy đủ) dựa trên hiểu biết đã tích luỹ trong session (scope, data structure, UI, business rules, API endpoints, edge case, downstream impact)
4. Báo ra chat: "Đã cập nhật xong. Bước tiếp theo: [X]"

Không làm gì khác cho đến khi 3 việc này xong.

**Checkpoint format bắt buộc:**
```
### Checkpoint — [timestamp]
Vừa hoàn thành: [task vừa xong]
Đang làm dở: [file + dòng + dừng ở đâu]
Bước tiếp theo: [hành động cụ thể]
Blocked: [để trống nếu không có]
```

**Quy tắc STATUS.md — chỉ cập nhật khi có 1 trong 4 sự kiện:**
1. Tạo feature mới → thêm vào "Đang làm"
2. Nghe "wrap up" → cập nhật Checkpoint
3. Chuyển feature → move giữa các mục
4. Merge xong → move vào "Hoàn thành"

---

## Quy tắc team

- `CLAUDE.md`, `.claude/skills/`, `docs/` là tài sản chung — sửa qua PR, không tự ý sửa
- Mỗi dev KHÔNG tạo CLAUDE.md, .claude/skills/, docs/ riêng
- Mỗi feature trong `.plans/` ghi rõ người phụ trách (`@username`)
- Muốn thêm skill mới → tạo PR với SKILL.md đầy đủ
- Dev mới vào → đọc `docs/onboarding.md` trước

---

## Custom skills

Các skill tùy chỉnh nằm trong `.claude/skills/`.
Trước khi implement bất kỳ pattern lặp lại nào,
kiểm tra `.claude/skills/` xem đã có SKILL.md chưa.
Nếu có → đọc trước khi viết code.

**Skill bắt buộc đọc theo ngữ cảnh:**

| Khi làm gì | Đọc skill nào |
|---|---|
| Tạo/sửa **button** (nút bấm) trên FE hrm-thanhan-client — nhất là cột Thao tác của màn danh sách | `.claude/skills/button-convention/SKILL.md` (Phần A: màn V2 · Phần B: màn cũ) |
| Tạo màn **danh sách** mới / chuyển màn danh sách sang V2 (phân quyền theo cấp, bộ lọc, cột, xuất Excel) | `.claude/skills/list-page/SKILL.md` (Phần A: V2 · Phần B: cũ) |
| Thêm/sửa **phân trang** (danh sách chính, bảng trong form/chi tiết/popup, API `meta` paginate) — khuôn màn Phiếu xuất kho | `.claude/skills/pagination/SKILL.md` |
| Làm **modal / popup** ở màn V2 (V2BaseModal, xác nhận, popup có bảng) | `.claude/skills/modal-popup/SKILL.md` |
| Làm **popup Tạo mới / Sửa / Xem của màn danh mục** (danh mục không có màn chi tiết, mã mở popup Xem) | `.claude/skills/catalog-popup/SKILL.md` |
| Làm **form nhập liệu** ở màn V2 (validate realtime, lỗi 422, bảng nhiều dòng) | `.claude/skills/form-validate/SKILL.md` |
| Làm **select / ô nhập** ở màn V2 (danh mục khoá 🔒, allowClear, chip, ô disabled, nhãn nhân viên) | `.claude/skills/select-and-input-state/SKILL.md` |
| Tạo **bộ khung feature mới** (module BE + page FE) | `.claude/skills/feature-scaffolder/SKILL.md` |
| **Fix bug** (trace nguyên nhân, đọc log) | `.claude/skills/bug-fixer/SKILL.md` |
| **Review code** trước khi merge / sau khi xong feature | `.claude/skills/code-reviewer/SKILL.md` |
| Viết tài liệu **SRS** / đặc tả yêu cầu màn hình | `.claude/skills/srs-documenter/SKILL.md` |
| Viết tài liệu **API** cho mobile / bên thứ 3 | `.claude/skills/api-documenter/SKILL.md` |
| Viết **test case** (.xlsx) cho màn hình | `.claude/skills/testcase-writer/SKILL.md` |
| Setup / viết **test E2E Playwright** | `.claude/skills/playwright-setup/SKILL.md` |

→ Gặp ngữ cảnh trên → **đọc SKILL.md trước khi viết code**, không cần user nhắc.

---

## Lưu ý fix bug

Lỗi BE → đọc log tại:
`hrm-thanhan-api/storage/logs/laravel-[ngày-hôm-nay].log`

---
## Khi làm việc với git
- Repo API nằm ở: /hrm-thanhan-api
- Repo Client nằm ở: /hrm-thanhan-client

## Không làm

- Không commit hay push git khi chưa có yêu cầu
- Không đọc file trong `vendor/`, `node_modules/`
- Không tự sửa hàm dùng chung khi chưa được xác nhận
- Không tự quyết định điều kiện `is_can_delete` — phải hỏi
- Không tự thêm phân quyền theo cấp — phải hỏi
