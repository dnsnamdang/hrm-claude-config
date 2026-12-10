# Chuyến xe khác — Plan

> Spec: `docs/superpowers/specs/gop-db/2026-10-27-chuyen-xe-khac-design.md` · Tóm tắt: `design.md`.
> Nhánh: tách mới từ `develop` (cả hrm-api + hrm-client) sau khi commit đợt báo cáo vận chuyển.
> Skill: `erp-to-hrm-screen` (quy trình 6 bước + checklist), `list-page`, `form-validate`, `print-page`, `export-excel`.

## Phase 0 — Chuẩn bị
- [x] Khảo sát ERP (controller / model / blade / dữ liệu gop_db) — spec mục 2-7
- [x] User chốt 4 điểm (phạm vi, quyền BE, sửa lỗi ERP, trần cước 2 chiều)
- [x] Commit đợt báo cáo vận chuyển → nhánh `feat/chuyen-xe-khac` từ develop (28/10, cả 2 repo)
- [x] Đọc màn khuôn — BE bám `WarehouseInventoryImport` (entity can* + trait quyền, write service, thông báo, file, lịch sử); đặt trong **`Modules/Transport`** (module mới của phân hệ, khuôn màn Danh mục mẫu báo giá vận chuyển)
- [x] Rà HRM: có bảng giá / xe / entity đọc `Finance\Entities\Delivery\OtherDeliveryTrip` (Đề nghị TT — KHÔNG đụng, tạo entity ghi riêng); chưa có tìm PXK/PNK theo NV → viết mới. ⚠️ gop_db local KHÔNG có bảng giá hiệu lực (erp_dev_24_09 có 3 bảng hết hạn 2025)

## Phase 1 — BE (`hrm-api/Modules/Transport`)
- [x] Quyền: thêm bản api còn thiếu ở CUỐI seeder (Xem chuyến xe ×3, Duyệt chuyến xe khác, Hạch toán chuyến xe khác,
      Hạch toán vận chuyển) — `permission:sync --dry-run` trước
- [x] `OtherDeliveryTripService`: danh sách + phạm vi 3 `type` + lọc + sort + phân trang; chi tiết (trả `can_*` theo điều
      kiện nút); filter-options
- [x] Lookups: xe cho form (`Vehicle::getForSelect` ERP), thông tin xe (NCC, lái xe theo `driver_type`, công thức TP), dòng xe
      / tải trọng / cước tuyến / đơn giá vượt trội theo bảng giá hiệu lực, tuyến, nhân viên, tìm PXK/PNK theo nhân viên
- [x] `OtherDeliveryTripWriteService`: lưu 3 kiểu form (validate theo spec 6; tổng dòng = cước, dung sai 0,01; trần cước Q4;
      VAT; sinh `code` / `name`; xoá-tạo lại dòng con), sửa, xoá (+ dòng con)
- [x] Chuyển trạng thái: xuất phát (chặn xe đang chạy), kết thúc, duyệt, không duyệt (màn duyệt → 2), không duyệt của
      kế toán (→ 6) — BE chặn đúng điều kiện (403 / 409); thông báo 3 loại
- [x] File đính kèm (khuôn AttachmentSection), lịch sử thay đổi
- [x] In phiếu (blade riêng giữ bố cục 329 — mẫu 329 trong DB tự đặt sai biến, ERP còn dùng nên không sửa DB) + in danh sách riêng; Excel danh sách (`export-rows`); Excel 1 phiếu `GET /{id}/export` (29/10 — `OtherDeliveryTripExport` FromView + letterhead, cùng nguồn `detailPairs()` với bản in)
- [x] Controller + route `transport/other-delivery-trips`; PHPUnit `OtherDeliveryTripApiTest` 5/5 (85 assertion) (phạm vi, validate 3 kiểu, trần cước, chuyển trạng thái,
      chặn quyền, xoá dòng con)

## Phase 2 — FE (`hrm-client/pages/transport/other-delivery-trips`)
- [x] Danh sách (khuôn list-page: bộ lọc nổi, cấu hình cột, xuất Excel, in danh sách, hành động dòng theo `can_*`)
- [x] `OtherDeliveryTripForm.vue` dùng chung Thêm / Sửa / Chi tiết / Xuất phát / Kết thúc (3 kiểu, công thức, khối Chi tiết +
      popup chọn PXK/PNK `VoucherPickerModal`, validate realtime, trần cước báo đỏ)
- [x] Xuất Excel 1 phiếu: hành động dòng + nút ở màn chi tiết (29/10)
- [x] Bước xuất phát / kết thúc là 2 trang `_id/start`, `_id/finish`; Duyệt / Không duyệt / Hạch toán (mở ERP) ở màn chi tiết
- [x] Menu Vận chuyển › Chuyến xe › Chuyến xe khác + lối vào chờ duyệt / chờ hạch toán (gate `isShow` theo quyền api)

## Phase 3 — Nghiệm thu
- [ ] Đối chiếu ngược ERP (Bước 5) + ngang 2 màn khuôn (Bước 5b)
- [x] Playwright 1366px (28/10): DS, chi tiết, tạo kiểu Gửi hàng (2 dòng, chia cước, chọn phiếu), xuất phát → kết thúc →
      duyệt → chờ hạch toán, không duyệt (màn duyệt → Đang tạo; kế toán → Không duyệt) → sửa → xoá, In, lối vào `?type=waiting`.
      Trần cước tuyến cố định chỉ kiểm bằng state giả lập (DB local không có bảng giá hiệu lực)
- [ ] Test tuyến cố định / không có sẵn với bảng giá thật (dev server)
- [x] Cập nhật STATUS + memory

## Checkpoint — 2026-10-28
Vừa hoàn thành: Phase 0 + Phase 1 BE (Modules/Transport), test 5/5. Phát hiện thêm: cột `name` UNIQUE → 2 chuyến cùng xe trong 1 phút ERP lỗi; HRM thêm giây khi trùng.
Đang làm dở: — (Phase 2 FE xong 28/10, test tay local đạt).
Bước tiếp theo: user review + commit; test tuyến cố định trên dev có bảng giá; chụp ảnh nút Xuất Excel.
Blocked: test tay tuyến cố định cần bảng giá hiệu lực trên DB local.

## Ngày 28/10/2026 (@junfoke)
- [x] 28/10/2026 — Làm chuyển đổi erp->hrm: Chuyến xe khác - 100% code: BE `Modules/Transport` (6 quyền mới cuối seeder, PHPUnit 5/5) + FE danh sách, form chung 3 kiểu, xuất phát/kết thúc, duyệt/không duyệt, hạch toán mở ERP, in, Excel DS, lịch sử, menu. Playwright 1366px đạt. CHƯA commit.
- [x] 28/10/2026 — Nuxt dev chết vì tràn heap (mã 134) sau nhiều lần HMR khi test → khởi động lại, không do code.

## Ngày 29/10/2026 (@junfoke)
- [x] 29/10/2026 — Bổ sung Excel 1 phiếu (ERP `otherDeliveryTrip.export`): BE `GET /{id}/export` (ô số kiểu số + `#,##0`, letterhead, tên file kèm mã), FE "Xuất Excel" ở hành động dòng + màn chi tiết. PHPUnit 5/5 (90 assertion), gọi HTTP thật 200 / ngoài phạm vi 404. Chưa chụp ảnh FE (profile Playwright bị giữ).
- [x] 29/10/2026 — Commit màn (api `4fcd3b774`, client `015d86f34`) + merge develop; conflict `Modules/Transport/Routes/api.php` (develop thêm route Bảng giá hiệu lực / Tổng hợp giá đề xuất / HĐ vận chuyển) giữ cả hai, seeder quyền tự gộp (6 quyền vẫn ở cuối), test lại 5/5 → merge `8760e2250`, `8ef8d7842`. Đã lên origin/develop.

## Ngày 02/11/2026 (@junfoke)
- [x] 02/11/2026 — Xuất testcase màn Chuyến xe khác: `testcase/testcase - Chuyen xe khac.xlsx`, 138 TC (P0 53%): phân quyền 16, luồng tạo → duyệt → xuất phát → kết thúc → hạch toán, đối chiếu ERP-HRM 13 (gồm nửa luồng mỗi bên), ảnh hưởng báo cáo vận chuyển 6, mục 9 ghi 13 điểm khác ERP đã chốt.
- [x] 02/11/2026 — Nghi lỗi code ghi lại khi viết TC (chưa sửa): thiếu ô lọc "Người tạo" ở danh sách (TC_02.010); thao tác khi trạng thái đã đổi báo "Bạn không có quyền…" thay vì "Trạng thái đã bị thay đổi" (chỉ Kết thúc đúng); kiểm cước khi Duyệt xuất phát / Kết thúc lấy bảng giá theo công ty người bấm, không theo công ty chuyến; thiếu VAT từng dòng và KM định mức tuyến không có sẵn (phiếu hạch toán ERP Km duyệt = 0).
- [x] 02/11/2026 — Hỗ trợ trả lời "bảng giá hiệu lực xem/cấu hình ở đâu" cho TC: không tạo tay, tự sinh khi duyệt Tổng hợp giá vận chuyển đề xuất (`syncPriceListValid`), xem ở Vận chuyển › Vận chuyển với NCC › Bảng giá hiệu lực vận chuyển (chỉ xem/in/gia hạn).
- [x] 02/11/2026 — Ô số đồng nhất (đậm, căn phải, phẩy hàng nghìn) — làm chung với Chuyến xe chở hàng, commit client `f3273c418` (xem plan `chuyen-xe-cho-hang`).

## Ngày 03/11/2026 (@junfoke)
- [x] 03/11/2026 — Lỗi #11967 (danh sách): thêm ô lọc Người tạo; cột Trạng thái bỏ sắp xếp; thêm cột Người cập nhật / Ngày cập nhật (sửa chuyến giờ ghi người cập nhật); nút Xoá đỏ theo chuẩn ở danh sách + chi tiết.
- [x] 03/11/2026 — Lỗi #11968 (tạo, loại Gửi hàng): biển số kèm tải trọng như ERP ("29C-09866 (cẩu) - 3.5 tấn"); ô tự lấy có placeholder "Tự lấy theo lái xe"…, bỏ ⓘ SĐT/NCC; câu lỗi bỏ tên trường; "Lấy hóa đơn VAT" canh giữa; bảng Chi tiết hết lệch khi có lỗi; nút "Thêm phiếu nhập/xuất" ngang tiêu đề khối.
- [x] 03/11/2026 — Lỗi #11977 (tạo, Tuyến cố định): chọn xe tự điền Dòng xe + Tải trọng (chỉ khi dòng xe có trong bảng giá hiệu lực); thêm ô "Số KM bắt đầu tính cước vượt trội" = Km tuyến + km miễn tính; tên nhóm mục như ERP; ⓘ chỉ ở ô có công thức; nút xoá dòng cùng kiểu file đính kèm; popup chọn phiếu nhập/xuất làm lại theo khuôn chuẩn (lọc mã/loại, phân trang). "Cước theo công thức" nhỏ hơn bảng giá: chưa ra nguyên nhân, gửi SQL bảng giá hiệu lực nhờ chạy dev.
- [x] 03/11/2026 — Lỗi #11979 (sửa): lưu không đổi gì không còn ghi lịch sử "Km vượt trội 100000.00 → 100000"; tiền trong lịch sử giữ số lẻ; sửa bảng Chi tiết có ghi lịch sử (`CatalogHistoryService`); thêm ⓘ cột Cước. Theo QA + user chốt: bỏ ⓘ ở 3 ô khoá màn Sửa (Loại chuyến, Biển số xe, Lái xe).
- [x] 03/11/2026 — Commit api `de4cfded3` (merge develop `dffe53867`), client `ee75050e6` (develop, worktree gop-db); đã lên origin/develop cùng merge Bảng cân đối. `DeliveryLookupService` dùng chung nên Chuyến xe chở hàng cũng hiện tải trọng ở danh sách xe.

## Ngày 04/11/2026 (@junfoke)
- [x] 04/11/2026 — Fix phản hồi #11981 (Tuyến không có sẵn): có vé cầu đường mà chưa đính kèm file thì báo lỗi như Tuyến cố định (chặn cả FE + BE); Nội dung vận chuyển và Ghi chú về cùng một dòng.
- [x] 04/11/2026 — Fix phản hồi #11982 (Không duyệt): nút Không duyệt đổi đỏ theo chuẩn; popup lý do dùng mẫu chung, bắt buộc nhập (FE báo đỏ + API chặn); áp cho cả bước Chờ duyệt và Chờ hạch toán; bỏ Không duyệt khỏi menu hành động ở danh sách (cần popup lý do nên chỉ ở màn chi tiết). Lỗi lịch sử QA báo: local không tái hiện (Không duyệt thật 1 chuyến Chờ hạch toán → lịch sử đủ, đã trả lại trạng thái) — nhờ QA thử lại sau deploy.
- [x] 04/11/2026 — Fix phản hồi #11983 (Hạch toán 404): đường dẫn sang ERP gõ sai `other-delivery-trip-accounting` → `other_delivery_trip_accounting` (đối chiếu route ERP).
- [x] 04/11/2026 — Nhãn xe ở popup chọn xe đổi theo mẫu ERP ("TP - 3.5 tấn - 15C-13876") do danh sách xe dùng chung với Chuyến xe chở hàng (#11987).
- [x] 04/11/2026 — Commit api `c7e9da2fc`, client `865e4319f` ("fix lỗi", develop worktree gop-db), đã lên `origin/develop`.

## Ngày 11/11/2026 (@junfoke)
- [x] 11/11/2026 — Fix phản hồi #11981 + #11968 (form Tạo chuyến xe khác, Tuyến cố định / Tuyến không có sẵn): lựa chọn Loại chuyến nằm cùng hàng nhãn; Nội dung vận chuyển luôn xuống hàng, cùng hàng Ghi chú; "Lấy hóa đơn VAT" canh giữa dọc với ô bên cạnh; chữ "/km" nằm trong ô Đơn giá vượt trội; câu lỗi "Chọn 1 bên chịu phí." (Gửi hàng) gọn 1 dòng. Client `6c2724f86` (develop, đã push).
- [x] 11/11/2026 — Fix phản hồi #11967 (Danh sách chuyến xe khác): gộp "Cước từ / Cước đến" thành 1 ô khoảng "Cước" giống "Ngày duyệt"; gõ số không tự tải lại, Enter / Tìm kiếm mới lọc. Client `39dedca2c` (develop, đã push).
- [x] 11/11/2026 — Phản hồi #11977 (Cước theo công thức nhỏ hơn bảng giá): không phải lỗi, HRM tính giống ERP — ngày QA tạo chuyến (02/11) công ty có 2 bảng giá cùng còn hiệu lực (BGHLVC-00002 06/07/2023 → 31/12/2026 và BGHLVC-00007), cả 2 hệ thống lấy bảng có trước BGHLVC-00002 (5,227,200 thay vì 5,324,000). Không sửa code, trả lời QA. Chờ user: có muốn ưu tiên bảng giá mới hơn khi 2 bảng chồng ngày (khác ERP, đụng hàm dùng chung).
- [x] 11/11/2026 — Lỗi #12107 (popup chọn phiếu nhập/xuất): bỏ chữ "Bấm để chọn" (bấm dòng vẫn chọn, dòng đang chọn có nhãn "Đang chọn"); mã phiếu thành link mở chi tiết Phiếu xuất kho / Phiếu nhập kho ở tab mới (bấm link không chọn dòng); nút bỏ chọn phiếu đổi ✕ → icon thùng rác đỏ như nút xoá dòng. Client `2ba6b8ba4` (develop, đã push).
- [x] 11/11/2026 — Lỗi #12110 (bản in chuyến xe khác): dòng "Chuyến xe: …" sát ngay dưới tiêu đề; khối thông tin chia cột Nhãn | : | Giá trị nên dấu ":" thẳng hàng dọc, nhãn dài nằm 1 dòng; sửa luôn mẫu in Chuyến xe chở hàng (cùng khuôn). Api `36eaaf62a` (develop, đã push).

## Ngày 30/11/2026 (@junfoke)
- [x] 30/11/2026 — Lỗi #12307: [ERP => HRM] - Chuyến xe khác (thiếu trạng thái của phiếu) ⇒ thêm badge trạng thái cạnh mã phiếu trên tiêu đề (`buildStatusTitle`, BE đã trả sẵn `status_text` / `status_color`, chỉ sửa FE) ở 4 màn Chi tiết, Sửa, Duyệt xe xuất phát, Kết thúc chuyến xe. Kiểm trình duyệt: hiện "Chờ hạch toán". Client `f78038f0a` (develop, đã push).

## Ngày 07/12/2026 — QA phản hồi #12107 (popup Chọn phiếu nhập / xuất kho) (@junfoke)
- [x] Bỏ hẳn cột cuối (chỉ còn nhãn "Đang chọn") — dòng đang chọn tô nền xanh nhạt + dấu ✓ sau mã phiếu.
- [x] Nút Tìm kiếm / Làm mới rớt 2 dòng: cột nút `col-md-3` co còn ~195px ⇒ `actions-col="col-auto"` (prop sẵn của V2BasePickerFilter, không sửa component chung).
- [x] Sort cột Mã phiếu: tại chỗ trên danh sách đã nạp (BE trả 200 phiếu mới nhất), so chuỗi có số.
- Kiểm local nuxt worktree develop cổng 3010 + API 8002, NV 185: chụp ảnh OK. Đã push develop `e87ebd7c2` (07/12).

## Ngày 07/12/2026 — QA #12499–#12505 (@junfoke) — đã push develop (api `95a5df16d`, client `ecebc56c7`)
- [x] #12499 Tạo mới: nút "Lưu và tiếp tục" (saveAndContinueMixin); radio Loại chuyến thẳng nhãn (bỏ margin-top 15px của V2BaseRadio); ô nhân viên nhãn chuẩn `employeeOptionLabel` (DeliveryLookupService — Chuyến xe chở hàng đổi theo).
- [x] #12500 Xem chi tiết: mã phiếu nhập/xuất ở bảng Chi tiết là link (helper `voucherLink` trong constants.js).
- [x] #12501 Lịch sử: đổi phiếu kho ĐÃ có log (dev phiếu 461 log 10:58) — báo QA; bước hạch toán (ERP) ghép từ `other_delivery_trip_accounting` khi đọc lịch sử.
- [x] #12502 Chờ duyệt có Ngày duyệt: finish không ghi approved_time; `OtherDeliveryTrip::approvedTimeOf()` chỉ trả khi trạng thái đã qua Duyệt; lọc Ngày duyệt kèm trạng thái.
- [x] #12505 Tuyến không có sẵn: nút × ô Điểm đầu/cuối/Cước; câu lỗi trần tiền/km rõ ràng (FE + BE).
- [x] #12504 Phiếu nhập lại: In + Lịch sử ở danh sách và chi tiết (route print-data/histories, log tạo + Đã xuất lại).
- [ ] Chờ user: PNL `canView` chỉ người tạo — có nới theo phạm vi như PXL không.

## Ngày 07/12/2026 — QA #12498 + lỗi In/Excel bên ERP (@junfoke)
- [x] 07/12/2026 — Lỗi #12498: danh sách Chuyến xe khác — Người tạo / Người cập nhật dạng "Tên - mã phòng"; Ngày tạo / cập nhật / duyệt có giờ; cột Trạng thái mặc định đứng ngay trước Hành động; dropdown Người tạo cùng nguồn, cùng dạng màn Khách hàng; sort Biển số xe, Nhà cung cấp; thêm cột Người duyệt — bấm Duyệt (kể cả từ Trung tâm duyệt) giờ ghi `approver_id`, chuyến duyệt trước đó tra lịch sử duyệt HRM, chuyến duyệt bên ERP để trống (ERP không ghi). Đã push develop: api `1c75fa150`, client `54ce8c3bb`.
- [x] 07/12/2026 — Xử lý lỗi ERP (dev-erp `/admin/other_delivery_trips`): In và Xuất Excel 1 chuyến lỗi "property 'name' of non-object" — `getDataPrint()` của `OtherDeliveryTripService` chỉ chạy đúng với tuyến cố định + có bảng giá hiệu lực ⇒ không còn sập khi thiếu tuyến / dòng xe / tải trọng / lái xe / bảng giá (ô thiếu để trống; "Tuyến không có sẵn" in "Điểm đi - Điểm đến"); bảng nhân viên không sập khi thiếu NV / phiếu; Excel nạp thêm thông tin nhân viên. ERP `45d6b4011e` (gop_db, đã push) + merge `gop_db` → `develop_02` `074310501b` (đã push, kéo theo 4 commit gop_db khác). Còn: mẫu in DB id 329 gắn nhầm tải trọng vào ô "Số km 1 chiều" — dữ liệu mẫu, chưa sửa.

## Ngày 08/12/2026 — Fix phản hồi #12505 #12501 #12107 (@junfoke)
- [x] 08/12/2026 — Fix phản hồi #12505: nút × cho Số Km, Phí cầu đường, Công tác phí (cùng khuôn ô Cước); thử ô Số Km trên màn.
- [x] 08/12/2026 — Fix phản hồi #12501: lịch sử bảng chi tiết — xoá 1 dòng giữa danh sách ghi sai thành nhiều dòng sửa ⇒ giờ chỉ ghi đúng dòng bị xoá (`OtherDeliveryTripWriteService`); thử chuyến 459 trong transaction rồi rollback. Ghi chú QA: đổi phiếu của 1 dòng hiện "xoá dòng cũ + thêm dòng mới".
- [x] 08/12/2026 — Fix phản hồi #12107: popup Chọn phiếu — phiếu đã chọn ở dòng khác của chuyến hiện mờ, chữ "Đã chọn", bấm không chọn được (khuôn `SelectEmployeesModal`); thử PXK-38026 trên màn.
- Push `develop`: api `a0980675f`, client `cb5ef49bf` (chung commit với #12495).

## Ngày 10/12/2026 (@junfoke)
- [x] 10/12/2026 — Rà logic so ERP (user nghi lệch luồng / dữ liệu) + sửa: màn Duyệt `/transport/other-delivery-trips/{id}/approve` sửa được form như ERP `submitApprove` (Duyệt / Không duyệt lưu lại toàn bộ form, validate lại; duyệt nhanh ở Trung tâm phê duyệt vẫn chỉ đổi trạng thái; ô KM đề xuất duyệt khoá + ⓘ vì ERP chỉ lưu ở bước Kết thúc); sửa cước ở Xuất phát / Kết thúc và tick Đi 2 chiều / đổi tuyến không tự đặt lại cước như ERP. Sau khi đối chiếu spec + testcase (13 điểm K1–K13) thì trả lại theo tài liệu: popup chọn phiếu chỉ phiếu xuất, thêm / xoá dòng vẫn chia đều cước (TC 011, 016), câu xác nhận theo TC 009. Approval-inbox verify 0 chênh. Test trên API 8102 + client 3100 chạy từ worktree với chuyến thử TPE_CXK_00509 (đã xoá). Push `gop_db` api `e8acb275a`, client `a5a8840d4`. Mục "Công ty hỗ trợ 31/07" trong memory không có code thật ⇒ bỏ, giữ logic hiện có.
