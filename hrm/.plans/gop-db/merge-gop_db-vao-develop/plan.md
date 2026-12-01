# Merge gop_db → develop + build cổng DEV — @cuong61n

Việc vận hành định kỳ: đưa code mới nhất của `gop_db` sang `develop` để test trên cổng DEV (hrm-dev, `/var/www/tpe`).

## 01/12/2026
- [x] 01/12 Kéo code mới (`fetch` cả hrm-api, hrm-client). Trước merge: hrm-api `gop_db` hơn `develop` 21 commit, hrm-client 4 commit.
- [x] 01/12 Merge `origin/gop_db` → `develop` bằng worktree tạm trong scratchpad (không đụng cây `gop_db-main` / worktree gop_db đang dùng chung). **0 xung đột.** hrm-api 15 file (+636/−35, có `ContractPrintPaymentVariablesTest`, `FetchAttendanceZktecoCommand`), hrm-client 3 file (chat: `CompanyPickModal.vue` mới, `RoleMemberPicker.vue`). `php -l` các file PHP đổi: sạch; không có migration mới.
- [x] 01/12 Push `develop`: hrm-api `a17952262..9eefbbae8`, hrm-client `b2814f129..eacaab52f`. Đã xoá worktree + nhánh tạm.
- [x] 01/12 Build DEV: kiểm trước server đứng `develop`, chỉ có file `.env.bak_*` chưa track. Chạy `~/build_tpe.sh` (log `~/build_tpe_0112_dev.log`) exit 0: "Nothing to migrate", build frontend xong, pm2 `hrm-client-tpe` online. HEAD server: api `9eefbbae8`, client `eacaab52f` khớp origin/develop.
- Trạng thái: ĐÃ deploy dev 01/12/2026. Chưa xem UI dev bằng mắt.
