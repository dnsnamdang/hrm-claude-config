# Phát hành app HRM TPE (tpeProd) — iOS + Android (không có số Redmine) — @cuong61n

## Đợt 08/12 — HRM TPE 2.4.0 (125)
- [x] 08/12 Kéo code mới nhất `origin/develop` (CSKH trước bán, chat gợi ý nhắc tên #133, họp trực tuyến khoá mic, sửa nhãn Việc của tôi…) và merge vào `tpe` — không conflict, commit merge `99b708b` (local, chưa push).
- [x] 08/12 Bump tpeProd 2.4.0 (124) → 2.4.0 (125): `TpeProd.xcconfig` + `build.gradle` (production CH Play đang ở code 124).
- [x] 08/12 Build IPA + upload TestFlight (`make release_ipa env=tpeProd`, khoá ASC): kiểm IPA đúng `com.tanphat.soft.app` 2.4.0 (125), tên hiển thị ETEK SOFTS (có từ build 112), có ShareExtension.appex, profile App Store. Build VALID ⇒ ghi chú vi + gửi Beta App Review (APPROVED) + gán nhóm external "Tân Phát" (public link) qua App Store Connect API v1 bằng JWT khoá ASC — lần gán đầu báo 404 do build vừa VALID, gọi lại sau ~1 phút được 204. Cảnh báo Apple: từ 04/2027 phải build bằng iOS 27 SDK.
- [x] 08/12 Build AAB (`make release_aab env=tpeProd`, ~10 phút), SHA-1 khớp upload key; `play_release.py release` gửi production 100% versionCode 125 kèm ghi chú vi ⇒ Google kiểm edit hợp lệ, chờ duyệt rồi tự phát hành.
- [ ] Commit bump 125 + push nhánh `tpe` — chờ user cho phép (merge `99b708b` + 2 file version đang ở local).

## Đợt 08/12 (sáng) — HRM TPE 2.4.0 (126)
- [x] 08/12 `origin/develop` có 11 commit mới (bảng trắng trong phòng họp — xem bảng / vẽ hình / theo trang chủ trì; sửa giật bàn phím khung chat + bàn phím tự bật lại sau khi gửi; sửa loa ngoài cuộc gọi bị về loa trong) ⇒ merge vào `tpe`, không conflict, commit merge `c2ed3b7` (local, chưa push).
- [x] 08/12 Bump tpeProd 2.4.0 (125) → 2.4.0 (126): `TpeProd.xcconfig` + `build.gradle`.
- [x] 08/12 Build IPA + upload TestFlight: IPA `com.tanphat.soft.app` 2.4.0 (126), có ShareExtension, profile App Store (lỗi `exportArchive No Accounts` ở lượt xuất đầu của flutter là bình thường — script xuất lại bằng khoá ASC). Build VALID ⇒ ghi chú vi + gán nhóm external "Tân Phát" (204) + gửi Beta App Review (201).
- [x] 08/12 Build AAB, SHA-1 khớp upload key; `play_release.py release` gửi production 100% versionCode 126 + ghi chú vi ⇒ edit hợp lệ, đã gửi Google xét duyệt (thay bản 125).
- [ ] Commit bump + push nhánh `tpe` — chờ user cho phép.
