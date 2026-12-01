# Bàn giao phiên 28/11/2026 (restart máy) — đọc đầu tiên phiên sau

## 1. Phụ lục hợp đồng (Đợt 4 / Phase 40) — CHƯA CODE
- Thiết kế: `design-phase40-phu-luc.md` — ĐÃ DUYỆT 28/11 (Q1–Q7 + mục 9b "chỉ hàng cấp cha").
- Khảo sát ERP: `khao-sat-phu-luc-erp/01..04-*.md`.
- Bảng kiểm 133 file đọc `hrm_contracts`: `phase40-bang-kiem-noi-doc-hrm-contracts.md` (ERP: 9 file trực tiếp + 9 gián tiếp, KHÔNG phải 6).
- Plan: `plan.md` từ dòng ~2082 "# Phase 40 — Phụ lục hợp đồng (PLBS + PLG)" — 19 task (40.1–40.19, phần A–I).
- **Đang chờ user:**
  1. Duyệt plan.
  2. Chọn cách chạy: 1. Subagent-driven (đề xuất) / 2. Tự làm trong phiên.
  3. Sau đó hỏi riêng câu "làm" có phạm vi: repo hrm-api + hrm-client · nhánh mới `gop_db-phu-luc-hd` từ origin/gop_db · worktree `websites/wt-phu-luc-hd/` · 4 migration
     `2026_11_28_000001_add_annex_columns_to_hrm_contracts`, `..._000002_create_hrm_contract_annex_decreases_table`,
     `..._000003_add_decrease_columns_to_hrm_contract_lines`, `..._000004_seed_annex_print_templates` · DB đích (local/rehearsal).
  4. ERP (Task 40.19) hỏi phép riêng.
- Điểm em tự chốt trong plan (user chưa phản đối): PLG miễn lý do BGĐ VII/IX (chỉ VI); PLBS dùng route HĐ, PLG + danh sách dùng `/assign/contract-annexes`; không thêm quyền mới; không commit từng task.

## 2. Thanh lý — chỉ người lập HĐ được thanh lý — CODE XONG, CHƯA COMMIT
- Worktree `websites/wt-thanh-ly-nguoi-lap/`, nhánh `gop_db-thanh-ly-nguoi-lap` (cả hrm-api + hrm-client).
- hrm-api: sửa `ContractService.php`, `ContractResource.php`, `DetailContractResource.php`; mới `Tests/Feature/ContractLiquidateCreatorTest.php`.
- hrm-client: sửa `pages/assign/contracts/_id/index.vue`.
- Chờ user báo: commit / merge vào gop_db / push / deploy.

## 3. Việc tồn cũ
- Câu 18 phía ERP; build app; trả lại dữ liệu dev (BG 312, regulations 800–804 — xem memory video HDSD) — chỉ làm khi user bảo.

## 4. Lưu ý sau restart
- Server local (api/client các worktree) tắt hết — chỉ bật lại khi cần, theo memory "Hạn chế mở thêm cổng local".
- Scratchpad phiên cũ có thể mất — mọi thứ cần giữ đã nằm trong `.plans/hop-dong/`.
