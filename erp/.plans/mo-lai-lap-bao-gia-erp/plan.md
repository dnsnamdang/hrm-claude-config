# Plan — Mở lại lập báo giá ERP

Xem [design.md](design.md).

- [x] Gỡ middleware 14 route (web 13: 11 quotation-create + 2 wr-quotation-create; api 1)
- [x] Trả nút Tạo mới / Sao chép (20 file)
- [x] Xoá target middleware
- [x] php -l, route:list không còn quotation-create, view:cache OK
- [ ] Deploy prod (`~/build_tpe.sh`, route:clear + view:clear) — user tự chạy
- [ ] User lập thử 1 báo giá thật
