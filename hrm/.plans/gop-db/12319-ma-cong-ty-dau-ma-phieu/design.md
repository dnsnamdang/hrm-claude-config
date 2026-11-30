# #12319 — Mã công ty đứng đầu mã phiếu (@khoipv)

Form chuẩn: `{mã cty của phiếu}.{TIỀN TỐ}.{YYYY}{id 6 số}` qua `companyDocumentCode()` (#12316, Trần Cư). Chỉ áp khi tạo mới; bản ghi cũ không đổi.

Quyết định (user chốt 30/11/2026): áp CẢ 28 nơi, kể cả chứng từ kế toán trước đây đánh số liên tục theo tháng (`{cty}.PT{mmyy}.{5 số}`) —
chấp nhận mất số liên tục theo tháng; số theo id nên không cần khoá đếm. Phiếu đếm MAX+1 chuyển sang INSERT mã tạm `TMP-…` rồi ghi mã thật
theo id ngay trong cùng transaction. API xem trước mã của Phiếu kế toán / YC điều chỉnh công nợ trả rỗng (FE không dùng).
Danh sách tiền tố + file: plan.md.
