# SDD ledger — plan: /Users/dnsnamdang/Documents/DNSMEDIA/websites/ERP-HRM/HRM/.plans/gop-db/hop-dong-nguyen-tac/plan.md
Spec: /Users/dnsnamdang/Documents/DNSMEDIA/websites/ERP-HRM/HRM/docs/superpowers/specs/gop-db/2026-12-03-hop-dong-nguyen-tac-design.md
Worktrees: websites/wt-hop-dong-nguyen-tac/{hrm-api,hrm-client}, branch gop_db-hop-dong-nguyen-tac (api base f88920f5d, client base a3d0f0a84)
DB test: hrm_erp_rbac_rehearsal (.env worktree). Baseline ContractAnnexSupplementTest OK 9/167. rehearsal có 90 migration pending (KHÔNG chạy).
Scope Đợt 1 = Task 1–8.

## Pre-flight
| Cặp/Task | Chung | Kết quả |
|---|---|---|
| T1↔T2 | Contract.php | T1 thêm SALE_TYPES/PRINCIPLE_TYPES + scope; T2 thêm TYPE_* const. Không đụng nhau; T2 nên định nghĩa PRINCIPLE_TYPES qua TYPE_* — chấp nhận literal. |
| T2→T3,T5 | Quotation::isPrinciple, cột is_principle | Cột cần migration chạy ⇒ T3+ chờ user cho chạy migration T2. |
| T5↔T6↔T7 | ContractService, ContractController, Resources | tuần tự, interface rõ. |
| T6→T7 | activeConflicts | khớp. |
| T3→T4, T5–7→T8 | payload/cờ | khớp. |
| T1 | tự nhất quán | test chèn type=4 không cần cột mới — OK. |
| T2 | Step 4 cần chạy migration | DỪNG hỏi user. |
| T4, T8 | mockup user chốt trước Step 2 | DỪNG hỏi user. |
| T6 | catalog-sync | DỪNG hỏi user trước khi sync. |

Ruling: agent ĐƯỢC commit từng task trên nhánh gop_db-hop-dong-nguyen-tac — user cho phép rõ 03/12 (thắng dòng "Không commit" của plan) — sai thì squash/reset nhánh riêng, không ảnh hưởng gop_db.
Ruling: không push, không merge — user.
Ruling: workspace SDD để trong worktree (git-ignored), không symlink hrm-claude-config (thư mục sdd/plan ở đó đã thuộc plan khác) — mất worktree thì mất ledger; ledger có bản tóm ở plan.md.

## Tasks
Task 1: dispatched (base f88920f5d, implementer a0a4746d4a53fe8a1, sonnet)
Task 1: implementer DONE_WITH_CONCERNS commit 1326bff02. Review dispatched (a39ffd1186f6b86ff, sonnet).
Note T1→T5/T8: ContractViewScope (scopedQuery/visibleQuery/findViewable) nay chỉ trả type 1–3 ⇒ màn HĐNT cần scope xem riêng (Task 5 Resource/Task 8). ~20 nơi nhóm C "chỉ ĐHNT về sau" xét lại ở Đợt 3/5.
Baseline lỗi có sẵn: `--filter Contract` 67 tests 37 errors (fixture trùng quotation_id rehearsal); Assign/Tests Contract: ContractHthtStepFlowTest, ContractProfitAnalysisTest đỏ sẵn.
Task 1: complete (commits f88920f..1326bff, review clean; 3 Minor ghi nhận; type NOT NULL default 1 đã kiểm tinker)
Task 2: dispatched (base 1326bff02, implementer ab5cbe9739f250075, sonnet). Ruling: tên migration 2026_12_03_20000{1,2,3} thay 2026_12_xx — tránh trùng nhánh khác — sai thì đổi tên trước khi chạy.
Task 2: implementer DONE bf2c73f79; 3 migration CHƯA chạy, pretend OK; chờ user cho chạy. Review dispatched.
Task 2: review clean (3 Minor). SHOW INDEX binding kiểm tinker OK; test 3/3 OK. DỪNG: chờ user cho chạy 3 migration vào hrm_erp_rbac_rehearsal.
Migrations 2026_12_03_20000{1,2,3} ĐÃ CHẠY vào hrm_erp_rbac_rehearsal (user cho phép 03/12).
Task 2: complete (commits 1326bff..bf2c73f, review clean)
Task 3: dispatched (base bf2c73f79, implementer a12e6b3183cf65c97, sonnet)
Task 3: implementer DONE a293915a1. Regression Quotation 104→114 tests, cùng 7 lỗi có sẵn (ProductProjectReuseYchgTest x2, QuotationDirectExportShowChildrenTest x2, BomQuotationGoldenTest x3).
Ruling: cấm hàng tạm (không erp_product_id) ở BG NT — spec 3.1 "đơn giá = giá niêm yết, chỉ đọc", hàng tạm không có giá niêm yết — sai thì nới lại 1 rule.
Ruling: "doanh số vượt trội"/"chi phí khác" không có key payload ⇒ không chặn gì thêm — không có đường nhập — sai thì thêm khi có key.
Ruling: copy() BG NT phải giữ is_principle + chạy assertPrincipleRules (sao chép = lập mới cùng loại) — đưa vào fix loop Task 3 — sai thì bỏ 1 dòng.
Task 3: review clean (Approved, 0 Critical/Important).
Task 3: minor (deferred): QuotationController submit/selfApprove catch(Exception) nuốt ValidationException ⇒ chỉ 1 câu lỗi (store/update/createAndSubmit đúng).
Task 3: minor (deferred): payloadErrors coi quotation_discounts dòng giá trị 0 là vi phạm (stateErrors chỉ tính >0) ⇒ FE Task 4 không gửi mảng này, hoặc BE lọc dòng 0.
Task 3: minor (deferred): copy()/copyDraft BG NT ra báo giá thường (thay ruling trước: không đưa vào loop vì Minor; final review xét).
Task 3: minor (deferred): NT nháp khi giá niêm yết ERP đổi ⇒ submit bị chặn "Đơn giá phải bằng giá niêm yết" tới khi mở Sửa lưu lại — UX cứng, hỏi user ở bàn giao.
Task 3: complete (commits bf2c73f..a293915, review clean, 4 minor deferred)
Task 4: mockup dispatched (a8e340e50949cd6f0, opus) — chỉ tài liệu; Step 2 FE chờ user chốt mockup.
Ruling: làm Task 5 (BE) trước Task 4 Step 2 — Task 5 chỉ cần Task 2–3, không chung file với FE — sai thì không mất gì (thứ tự).
Task 5: dispatched (base a293915a1, implementer a3328f512d5dd86df, sonnet).
Ruling: mẫu in mặc định HĐNT = hrm_print_templates tên bắt đầu "Hợp đồng nguyên tắc" (rehearsal id 78), không lấy "Phụ lục…" (id 68 để Đợt 2) — spec "tra theo tên" — sai thì đổi điều kiện tên.
Ruling: index?type=4 trả HĐNT qua tham số tập type cho ContractViewScope (mặc định SALE_TYPES) — giữ chặn lọt Task 1 — quyền xem tạm dùng quyền HĐ bán, ghi rõ để hỏi user ở bàn giao.
Task 4: mockup BLOCKED — e2e/.auth/user.json 401, setup thiếu chromium + mật khẩu e2e/.env sai với DB :8000; tạo JWT bằng tinker bị auto-mode chặn ⇒ chờ user cấp phiên đăng nhập. Khảo sát + điểm tự chốt ở task-4-mockup-report.md.
Task 5: implementer DONE 271a95dc6; 18/18; Contract filter 615 tests cùng 6E+2F có sẵn.
Note T5→Đợt 3: isAnnex() đổi thành type NOT IN (1,4) ⇒ ĐHNT(6) đang bị coi là annex — Đợt 3 phải xét lại.
Ruling: HĐNT bỏ kiểm kế hoạch giao hàng + tiến độ thanh toán khi gửi duyệt — HĐNT không xuất hàng/thu tiền (đơn hàng NT làm) — sai thì bật lại 1 nhánh.
Task 5: security review (auto) 2 điểm, đã tự kiểm code: (S1) getCanExportAttribute: HĐNT type 4 status 6 + effective_date ⇒ true (Contract.php:102-118) — thật; (S2) maskPrices (DetailContractResource.php:253) thiếu credit_limit, payment_slow_limit — thật. Gộp vào fix round 1 Task 5.
Task 5: review Changes requested — I1 bản in đơn giá/thành tiền theo quoted_price (ContractPrintService ~175) lệch tổng theo allocated_price; I2 = S1 can_export HĐNT.
Task 5: minor (deferred): lineDiscountOverError/assertLinesNonNegative/sumBeforeVat/orderDiscountBase vẫn theo quoted_price (BG NT không có giảm giá ⇒ vô hại).
Task 5: minor (deferred): nút Thanh lý hiện với HĐNT (isAnnex=false) — hỏi user HĐNT có thanh lý không.
Task 5: minor (deferred): thiếu ca test show?type=4 với id HĐ bán ⇒ 404; assertImplementsComplete ném riêng trước khi gom lỗi (giống HĐ bán).
Task 5: fix round 1/5 (3 addressed, 0 open — I1 in theo allocated_price, I2 can_export false type 4/5, S2 mask credit_limit/payment_slow_limit; commits 271a95d..daff4a9)
Task 5: minor (deferred): ContractPrintService:444 dòng PL giảm theo quoted_price — chỉ liên quan khi HĐNT/PLBS HĐNT có PL giảm (Đợt 4 là PLG ĐHNT).
Task 5: full --filter Contract sau fix: 618 tests, 6E+2F đúng tập có sẵn (ContractHthtStepFlowTest, ContractProfitAnalysisTest).
Task 5: complete (commits a293915..daff4a9, review clean after 1 fix round, 5 minor deferred)
Task 6: dispatched (base daff4a9af, implementer a45b07af8333e35ef, opus — đụng ERP bảng chung + quyền). Rulings: under_net_price chỉ type 5 (Đợt 2) hook; onActivated phần ĐHNT HRM rỗng TODO Đợt 3; không chạy catalog-sync (hỏi user).
Task 4: mockup xong (6MB, 5 khung A/B/C/D1/D2), chờ user chốt.
Task 6: implementer DONE 714e0a7b5; 17/17; Principle 61; Contract 635 cùng 6E+2F có sẵn. catalog-sync CHƯA chạy.
Note T6→T7: HĐNT status 21 không bị HĐNT mới đẩy hết hiệu lực, không có trong activeConflicts ⇒ extend-approve phải kiểm lại activeConflicts.
Note T6→Đợt 3/5: luật TP áp isPrinciple() 4–7 (ĐHNT Đợt 3 có luồng riêng); ApprovalCenter ContractDefinition còn quyền TP HĐ bán; lệnh cảnh báo sắp hết hạn bỏ qua HĐNT; under-net dùng sale_max_percent lưu trên dòng (ERP đọc giá trị hiện tại); Task 8: notification type principle_contract_*, url /assign/principle-contracts/{id}.
Task 6: security review (auto) — luật 1 HĐNT hiệu lực không lọc company_id. Đã kiểm: ERP PrincipleContractController 509-562 cũng KHÔNG lọc công ty (customer + price_type); dữ liệu rehearsal 0 cặp khách+loại giá có HĐNT hiệu lực ở >1 công ty. Ruling: giữ đúng ERP (spec: khớp ERP) — hỏi user có cần lọc theo công ty không — sai thì thêm where company_id ở sameKeyHrm + 2 truy vấn firm_contracts.
Task 6: review Approved + 1 Important (I1 history 'expire' trên HĐNT mới). Đã kiểm tinker: price_type_id HRM và firm_contracts.price_type cùng bảng price_types (1–6) ⇒ so trực tiếp đúng. Fix round 1 gửi implementer.
Task 6: minor (deferred): TP step áp type 6/7 (chốt Đợt 3); url/type thông báo HĐNT chưa có FE/app (Task 8 + icon notificationIcon.js + TPE_APP); principle_conflicts 2 truy vấn/lần dựng detail (không đưa vào list).
Task 6: fix round 1/5 (1 addressed, 0 open — I1 principle_replaced; commits 714e0a7..6de11e7)
Task 6: complete (commits daff4a9..6de11e7, review clean after 1 fix round). catalog-sync chưa chạy — hỏi user.
Task 7: dispatched (base 6de11e758, implementer a83edab6f95e486cb, sonnet).
Ruling: status 21 + extend_from_status=6 coi là đang hiệu lực trong activeConflicts/onActivated (HĐNT mới đẩy về 20, xoá extend_*); extend-approve từ 20 kiểm lại activeConflicts — chặn 2 HĐNT cùng hiệu lực — sai thì bỏ nhánh 21.
Ruling: lệnh đêm không đẩy HĐNT 21; từ chối mà hạn cũ đã qua ⇒ về 20 ngay trong request — tránh kẹt "Có hiệu lực" quá hạn — sai thì để lệnh đêm xử lý.
Task 7: implementer DONE 200e06563; 17/17; Principle 78; Contract 652 cùng 6E+2F có sẵn.
Task 7: security (auto) S1 thật — assertCanAct/canApproveExtend chỉ kiểm mã quyền, thiếu department_id ∈ listManageDepartmentIds() như bước TP (ContractService:1124-1130) ⇒ gộp fix round 1.
Task 7: review Changes requested — I1 (= security S1) duyệt/từ chối gia hạn thiếu phạm vi phòng quản lý. Fix round 1 gửi implementer.
Task 7: minor (deferred): duyệt gia hạn không kiểm lại extend_until_date > hôm nay (duyệt trễ ⇒ Có hiệu lực hạn đã qua tới lệnh đêm).
Task 7: minor (deferred): race 2 HĐNT cùng khách+loại giá đều "21 từ 20" duyệt đồng thời (activeConflicts không khoá dòng kia).
Task 7: minor (deferred): extend — FormRequest chạy trước assertCanRequest (422 thay 403); tệp lên S3 trước transaction ⇒ mồ côi nếu lỗi.
Task 7: minor (deferred): N+1 ContractResource:118 activeConflicts cho HĐNT status 20 của người xem; comment lệch DetailContractResource:202.
Task 7: fix round 1/5 (1 addressed, 0 open — I1 phạm vi phòng quản lý; commits 200e065..efc6d08)
Task 7: minor (deferred): extendRequested lọc người nhận chưa có test riêng; doc comment assertCanAct.
Task 7: full --filter Contract 653 tests, 6E+2F đúng tập có sẵn.
Task 7: complete (commits 6de11e7..efc6d08, review clean after 1 fix round, 6 minor deferred)
Task 8: mockup HĐNT dispatched (resume a8e340e50949cd6f0) — chỉ tài liệu; FE chờ user chốt.
Task 4: mockup sửa hàng đầu (ô KH → V2BasePickerInput 1 dòng + ⓘ), B 128→47px @1366. Chờ user chốt + câu: PickerInput cho mọi BG không dự án hay chỉ BG NT.
USER 03/12: chốt mockup BG NT; ô KH 1 dòng (V2BasePickerInput) cho MỌI BG không dự án (cả BG thường); luật 1 HĐNT hiệu lực CHỈ cùng công ty; cho chạy catalog-sync.
Task 6 follow-up (company scope) gửi implementer a45b07af8333e35ef.
catalog-sync --dry-run trên rehearsal: thêm 68 · sửa 924 · ngừng dùng 5 (DB rehearsal lệch catalog nhiều) ⇒ phạm vi lớn hơn 1 quyền ⇒ HỎI LẠI user trước khi chạy.
Task 4 FE dispatched (hrm-client base a3d0f0a84).
Task 6 follow-up company scope: complete (commits efc6d08..462318e, review MET, 0 Critical/Important).
Task 6: minor (deferred): HĐNT company_id NULL ⇒ bỏ qua phần ERP (bất thường, nên chặn lập HĐNT thiếu công ty?); test cần ≥2 công ty.
Task 8: mockup HĐNT xong (9 khung), chờ user chốt; câu Q1 Thưởng NVKD có áp HĐNT?
Ruling: payment_slow_limit = số lần (ERP select 0–5) ⇒ bỏ che giá, rule integer 0..5 — Task 5 follow-up 2 (kèm lọc until_date_from/to, price_type_id, customer_id) gửi a3328f512d5dd86df.
Task 5 follow-up 2: complete (commits 462318e..c72c5fe, review MET).
Task 5: minor (deferred): until_date_from/to không validate định dạng (giống sign_date có sẵn).
Task 4: implementer DONE_WITH_CONCERNS hrm-client 9323d24d4 (+ e2e quotation-principle.spec.ts 7 ca, chưa chạy). Review dispatched (a64d1ef45de2f4e42, opus). Workspace client: hrm-client/.superpowers/sdd/plan.
Task 4 concerns: badge NT màu hard-code FE; popup Thêm dịch vụ còn chi phí khác (component dùng chung — hỏi user); picker KH chưa lọc NV đại lý; copy BG NT FE giữ cờ ≠ BE copy() ra BG thường; import Excel/Dữ liệu mẫu mở với BG NT.
Task 4: review Approved + 2 Important (e2e NT-03 không chứng minh điều kiện mới; NT-04 POST thật không dọn) + spec gap popup Thêm dịch vụ (hỏi user) + chưa kiểm trình duyệt (chờ user cho cổng). Fix round 1 gửi a59dba284294f56e5.
Ruling: copy BG NT giữ is_principle + luật NT — sao chép = lập mới cùng loại — gửi a12e6b3183cf65c97 (kèm quotation_kind_color từ BE).
Ruling: màu badge loại BG do BE trả (quotation_kind_color) — CLAUDE.md "màu do BE" — sai thì về hard-code như cũ.
Task 4: fix round 1 implementer xong hrm-client 02339bbb1 (chờ BE quotation_kind_color rồi re-review cả hai).
Task 4: fix round 1/5 (4 addressed, 0 open — e2e NT-03/NT-04, minor x2, badge màu BE; client 9323d24..02339bb) + Task 3 follow-up (api c72c5fe..36b6b15) review clean.
Task 4: CHƯA XONG — còn kiểm Playwright + chạy e2e (chờ user cho node_modules + cổng 3061/8061) và câu popup Thêm dịch vụ.
USER 03/12 (2): cho cài node_modules + cổng 3061/8061; BG NT + HĐNT CÓ dịch vụ đi kèm (bổ sung so ERP) ⇒ popup Thêm dịch vụ giữ nguyên; mockup HĐNT CHỐT; thưởng NVKD như ERP (ERP HĐNT không có thưởng ⇒ bỏ); catalog-sync toàn bộ ĐÃ CHẠY trên rehearsal (+68 ~924 -5; sale.hop_dong_nguyen_tac.approve on_hrm=1).
Servers tạm: API 127.0.0.1:8061 (php -S, worktree hrm-api, rehearsal) — 0.0.0.0 bị auto-mode chặn; Nuxt 3061 (NODE_OPTIONS 8192; lần đầu OOM). TẮT khi xong.
Task 8 FE dispatched.
Task 8: dispatched (client base 02339bbb1, implementer a80dc5878a06b00d7, opus).
Ruling: Task 4 kiểm trình duyệt chạy song song Task 8 trên cùng worktree hrm-client — khác file (quotations vs contracts/principle-contracts), git add theo đường dẫn — rủi ro thấp, đỡ chờ.
Task 4: browser verification xong — quotation-principle 7/7; cả bộ quotation 41 passed, 3 failed + 3 did not run do môi trường rehearsal (customer-demand-quotation thiếu cột meeting_investment_demands.customer_id; unit-select fixture id DB :8000). Fix f13ed0e96 (ép VNĐ khi danh mục về muộn).
Task 4: fix round 2 — controller thấy vòng lặp vô hạn forceVndCurrency khi danh mục đã nạp mà không có VND; gửi implementer.
Task 4: minor (deferred): customer-demand-quotation chưa kiểm được ô KH mới trên rehearsal; popup chọn KH chưa lọc NV đại lý.
Task 4: fix round 2/5 (1 addressed — vòng lặp forceVndCurrency; controller đọc diff 906e547 xác nhận thử lại tối đa 1 lần khi danh mục rỗng; e2e 7/7).
Task 4: complete (client a3d0f0a..906e547 + api 36b6b15, review clean, kiểm Playwright xong)
Task 8: implementer DONE client 46a488d37; principle-contracts e2e 7/7; contracts-* nhiều fail được giải thích là có sẵn (F12/F16/F33 spec cũ tab HTHT, DLV-1/P24-M2 class cũ, EX-1 dữ liệu, …) — review kiểm lại.
Task 8 BE gaps: list không trả bảng giá; export thiếu Hạn đến ngày; BE bắt need_install cho HĐNT (FE gửi 0); submit không bắt payment_method/duration_payment_day; detail thiếu người gửi gia hạn; HĐNT không ở danh sách chờ duyệt/TT phê duyệt. Cài đặt phân hệ: key sale::Bán hàng::Hợp đồng nguyên tắc bán hàng đang ẩn ⇒ kiểm khi deploy.
Task 8: review dispatched (a20db04e2c605606d, opus). BE follow-up 3 (5 gaps) gửi a3328f512d5dd86df song song.
Task 8: review Changes requested — I1 lỗi nhỏ giọt khi gửi duyệt (FE chưa kiểm payment_method/payment_method_content/duration_payment_day ≤31 như BE follow-up 3); I2 canPrintContract không ẩn In cho HĐNT khi hide_price (popup rỗng); spec: duyệt/từ chối gia hạn ở lại chi tiết — Ruling: về danh sách theo CLAUDE.md "thao tác xong quay về danh sách". Chờ BE follow-up 3 commit rồi gửi fix round FE gộp (cột Bảng giá, export, bỏ need_install).
Task 8: minor (deferred): openExtend catch nuốt lỗi ≠403; PrincipleExtendModal thiếu unsavedModalMixin; e2e thiếu ca duyệt gia hạn thành công / Gia hạn từ menu ⋮; alert Gia hạn bị từ chối dùng alert-danger; kiểm middleware menu-visibility với /assign/principle-contracts/{id}.
BE follow-up 3: implementer DONE 222a889c0 (price_type_name, export principle_contracts, need_install nullable type 4, submit bắt điều khoản TT như ERP, pending-approval?type=4).
BE follow-up 3: complete (36b6b15..222a889, review MET; need_install cột kiểm tinker).
Task 8: fix round 1 implementer xong 51f50f8df, e2e 8/8. BE gap mới: Contract::detailUrl() trả /assign/contracts/{id} cho type 4.
Task 8: fix round 1/5 (I1,I2,I3,wiring addressed; client 46a488d..51f50f8)
Task 8: complete (client 906e547..51f50f8, review clean after 1 fix round; e2e 8/8)
FINAL review dispatched (ac763101dd86b5838, opus): api f88920f..222a889, client a3d0f0a..51f50f8.
FINAL review: Ready with fixes — I1 nút Lập/Xem HĐ từ BG NT sai màn; I2 HTHT + lợi nhuận theo quoted_price; I3 BG NT đồng bộ ERP thành quotation_type 1; I4 detailUrl type 4. Controller đã tự kiểm cả 4 trong code (grep dòng).
Ruling: BG NT duyệt xong KHÔNG đồng bộ sang ERP (bỏ qua syncToErpAfterApproval khi is_principle) — spec §3.6 ERP không lập HĐNT mới, đồng bộ thành BG thường mở đường lập HĐ bán sai luồng — sai thì bật lại đồng bộ với quotation_type 3.
Ruling: fix wave gộp thêm FIX-BEFORE-MERGE: unsavedModalMixin PrincipleExtendModal, e2e duyệt gia hạn thành công + Gia hạn từ menu ⋮, M3 cờ is_can_request_* false cho HĐNT; customer-demand-quotation thử kiểm thủ công bằng Playwright (fixture tinker hỏng do rehearsal thiếu cột) — không kiểm được thì báo user.
FINAL fix wave: api ace89ec79, client 194430ada; F3 luồng BG từ nhu cầu chỉ ở nhánh gop_db-tao-nhu-cau-doc-lap (4b004e4c2, đã kiểm không có trong origin/gop_db) ⇒ chạy lại customer-demand-quotation sau khi merge 2 nhánh.
FINAL fix wave: re-review 7/7 ADDRESSED, 0 new breakage.
Parked — endpoint đồng bộ ERP thủ công (QuotationController ~2008) chưa chặn BG NT — Ruling: đang TẠM TẮT (code comment) nên không gọi được; khi bật lại phải thêm chặn is_principle.
Servers 3061/8061 tắt.
