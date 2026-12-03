# Quyết định — chỉ xem xét/duyệt quyết định của công ty đang làm việc

## Bối cảnh (03/12/2026)
Anh Trần Quang Hưng (ETEK GREEN) duyệt/từ chối được Quyết định ban hành quy chế lương và hỗ trợ #13 của CN Vinh (công ty khác).
Nguyên nhân (đã kiểm trên prod `hrm_erp_gop` + code):
- Quyền `decision.quyet_dinh.confirm|approve` tính theo công ty đang làm việc (`PermissionChecker::for(emp, CurrentCompany)`),
  nhưng màn "Chờ duyệt" (`DecisionService::filterDecision` nhánh `waiting-approve`, `WaitingApproveService::getWaitingApprove`)
  và API `toggleApprove` KHÔNG so `decisions.company_id` với công ty đang làm việc ⇒ có mã ở công ty A là thao tác được quyết định công ty B.
- Trung tâm phê duyệt (`BaseDecisionDefinition`) cố ý mô phỏng hành vi cũ (người duyệt = người giữ mã ở MỌI công ty).

## Quyết định
Áp cho MỌI loại quyết định (21 controller đều đi qua `DecisionService::toggleApprove`):
1. Màn chờ duyệt: chỉ hiện quyết định có `company_id = CurrentCompany::id()`.
2. `toggleApprove`: chặn (Exception) khi `decision.company_id ≠ CurrentCompany::id()`.
3. Trung tâm phê duyệt: `approvers()` = `PermissionApprovers::holdersInCompany(mã cấp, decision.company_id, role)`;
   `truth()` trả false khi khác công ty đang làm việc.
Người có quyền ở nhiều công ty phải chuyển sang đúng công ty của quyết định để thao tác.
