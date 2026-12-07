# Khảo sát giao diện app TPE_APP để vẽ mockup phòng họp trực tuyến

Nguồn: đọc code `TPE_APP/app/lib` (đường dẫn rút gọn bỏ tiền tố `TPE_APP/app/lib/`) + `HRM/.plans/meeting-online/mockup-giao-dien-v2.html`. Chưa chạy app, chỉ đọc code.

Font: KHÔNG khai font riêng. `pubspec.yaml` mục `flutter: fonts` đang comment (dòng 170-177), grep `fontFamily` chỉ ra icon / Georgia riêng cho 1 widget agent. Vậy app dùng font hệ thống: SF Pro (iOS) / Roboto (Android). Mockup web cũng ghi `Roboto, Helvetica Neue, Arial` (html dòng 38). Cỡ chữ hay gặp: 11 / 11.5 / 12 / 12.5 / 13 / 14 / 14.5 / 15 / 16 / 17 / 24. `AppTextStyle` thêm `letterSpacing 0.03` (`resource/styles/app_text_styles.dart:15`) nhưng các widget cuộc gọi tự đặt `TextStyle` thẳng nên không có.

## A. Cuộc gọi 1-1 (`ui/chat/call/ui/`)

### A1. Màu và hiệu ứng kính (`call_theme.dart` + `call_glass_bar.dart`)
| Token | Giá trị | Ghi chú |
|---|---|---|
| c1 / c2 / c3 | #123C74 / #0E2F5F / #0A1C3D | navy, `call_theme.dart:7-9` |
| Nền cuộc gọi `CallBackground` | Linear chéo (-0.34,-1)→(0.34,1), c1→c2→c3, stops 0/0.52/1; phủ thêm Radial tâm (0,-0.32) bán kính 0.9, `glow` #38BDF8 alpha .35 → trong suốt, stops 0/0.55 | `call_glass_bar.dart:11-38`. Web: `--surface` 160deg cùng 3 màu |
| red / green | #E5484D / #1ABC9C | nút Kết thúc/Huỷ, viền "đang nói" |
| soft | #A8B8D0 | dòng trạng thái, đồng hồ |
| name | trắng | tên, user chốt 26/11 |
| barLabel / roundLabel | #CBD5E1 / #E2E8F0 | nhãn dưới nút |
| warn | #FBBF24; nền chip cảnh báo #FBBF24 alpha .14 (0x24) | mạng yếu / kết nối lại |
| glassFill / Strong / Round | trắng .10 / .12 / .16 | |
| glassBorder / BorderRound | trắng .16 / .22 | |
| chipFill | trắng .08 | |
| waveRing / waveTalk | #7DD3FC alpha .55 / #1ABC9C alpha .70 | vòng sóng đổ chuông / người kia nói |
| videoShadeTop / Bottom | #0F172A alpha .45 / .60 | phủ trên hình video, gradient 4 điểm stops 0/.22/.68/1 (trên đậm, giữa trong suốt, dưới đậm), `call_window_view.dart:303-316` |
| Blur | thanh kính sigma 18; nút tròn góc trên sigma 10 | `BackdropFilter` |

### A2. Thành phần kính (`call_glass_bar.dart`)
| Widget | Số đo |
|---|---|
| `CallGlassBar` (dòng 41-67) | cao 92, bo 30, nền glassFill, viền glassBorder 1px, blur 18, Row `spaceAround` |
| `CallBarButton` (73-137) | cột rộng 64: vòng 52 (bo 26) + cách 6 + nhãn 11.5 màu barLabel. Icon 23. Normal: nền glassFillStrong, icon trắng. `on`: nền TRẮNG, icon c3 (navy). `end`: viên đỏ 64×52 bo 24, icon trắng |
| `CallGlassIconButton` (140-178) | tròn 40, nền glassFillStrong, viền glassBorder, blur 10, icon 24 trắng (dùng cho ⌄ thu nhỏ) |
| `CallChip` (181-221) | cao 26, bo 13, đệm ngang 10, icon 14 + cách 5, chữ 12.5, màu soft (cảnh báo: warn), số tabular |
| `CallClock` (224-265) | đồng hồ `mm:ss`, quá 1h thì `h:mm:ss`, tabularFigures, tự cập nhật mỗi giây |

### A3. Màn đang gọi (`call_window_view.dart`)
| Hạng mục | Giá trị (dòng) |
|---|---|
| Safe area | `top = pad.top + 4` (262). Đáy `barBottom = max(36, pad.bottom + 8)` (263) |
| Thanh nút | `left/right 14`, `bottom barBottom` (493-498). Ẩn khi `ended` |
| Hàng trên | `top`, `left/right 14`: ⌄ (40) · giữa là cột (tên 16 w700 trắng + đổ bóng) + chip · khoảng trống 40 bên phải (398-455) |
| Tự ẩn chrome | chạm màn để ẩn / hiện; tự ẩn sau 4s, chỉ khi đang có hình người kia; mờ 200ms (35, 275-282) |
| Vuốt xuống | thu nhỏ, ngưỡng vận tốc > 400, tắt khi đang có khung camera mình (288-294) |
| Có hình người kia | `VideoTrackRenderer` fit cover, nền c3, phủ gradient A1. Tên nằm ở hàng trên (16 w700) |
| KHÔNG có hình (camera tắt) | `CallBackground` + logo + vòng sóng. Khối giữa `top = top + 98`, `left/right 24`: `CallVoiceRing` (ô 132, ảnh 112) → cách 22 → TÊN 24 w700 trắng, đổ bóng alpha .4, tối đa 2 dòng, giữa → cách 6 → dòng trạng thái 14.5 màu soft (icon 16 + cách 6). Camera người kia tắt: chip "Camera tạm dừng" (icon `Icons.videocam_off`) |
| Khung camera mình (local) | 96×140, bo 14, viền glassBorderRound, bóng #000 alpha .35 blur 18 offset (0,6), nền c3, cover. Kéo được, hít 4 góc. `insets` L/R 12, trên `top+52`, dưới `barBottom+92+12`, mặc định góc trên phải (456-491) |
| Logo thương hiệu | `call_brand_logo.dart`: SVG Tân Phát trắng, rộng 220 (cao = 220×840/4800 = 38.5), opacity .85, đặt ở top = cao màn × 452/720, chỉ flavor TPE, KHÔNG vẽ khi có hình video, tự ẩn nếu không đủ chỗ |
| Icon nút (Material) | mic `mic_none_rounded` / tắt `mic_off_rounded` · loa `volume_up_outlined` · camera `videocam_outlined` · đổi camera `cameraswitch_outlined` · kết thúc `call_end_rounded` · thu nhỏ `keyboard_arrow_down_rounded` · chip Mã hoá `lock_outline_rounded` · mạng yếu `signal_wifi_bad_rounded` · kết nối lại `sync_rounded` |
| Trạng thái nút | mic tắt = kind `on` (nền trắng, icon navy). Loa bật = `on`. Camera bật = `on`. Nhãn: "Tắt mic"/"Bật mic", "Loa ngoài", "Bật video"/"Camera", "Đổi camera", "Kết thúc", "Huỷ" |
| Bộ nút | đang gọi đi: [loa, mic, Huỷ]. Chờ tạo cuộc: chỉ [Huỷ]. Đang gọi: [loa, mic, Bật video, Kết thúc]. Camera bật: [Đổi camera, mic, Camera(on), Kết thúc] |
| Chip chữ | "Mã hoá" (trước khi vào cuộc) rồi đồng hồ (icon khoá) · "Mạng yếu" · "Đang kết nối lại…" |

### A4. `CallVoiceRing` (`call_voice_ring.dart`)
| Hạng mục | Giá trị |
|---|---|
| Kích thước | ô 132, ảnh `ChatPersonAvatar` 112, bóng #000 alpha .35 blur 30 offset (0,8) |
| Sóng | 2 vòng viền 2px, scale 0.82→1.35, opacity 0.9→0, lệch pha 0.5 |
| Chu kỳ | đổ chuông 2s (màu #7DD3FC .55); đang nói 1.2s (màu #1ABC9C .70); still = không sóng |
| Giảm chuyển động | vòng đứng yên, opacity .4, scale 1.08 |

### A5. Cửa sổ thu nhỏ và PiP (`call_mini.dart`, `call_pip_view.dart`)
| Hạng mục | Giá trị |
|---|---|
| Vị trí | `CallSnapDraggable`, `insets L/R 12, trên pad.top+8, dưới 96 + bàn phím` (nằm trên thanh tab đáy). Thoại: hít mép trái / phải. Video: hít 4 góc (`call_mini.dart:163-172`) |
| Mini thoại | viên cao 56, bo 28, đệm ngang 6, gradient c1→c3 chéo, viền #FFFFFF alpha .14 (0x24), bóng #0A1C3D alpha .45 blur 28 offset (0,10). Ảnh 42, quầng xanh ngọc `spreadRadius 3` #1ABC9C alpha .55 khi người kia nói. Tên 13 w700 trắng, dòng dưới 12 soft (maxWidth 130). 2 nút tròn 40, icon 19: mic (glassFillStrong) và kết thúc (đỏ), cách 8 |
| Mini video | 112×168, bo 16, cùng viền + bóng, nền c3. Chip đồng hồ góc trên trái (8,8): đệm 6×1, bo 8, nền #0F172A alpha .55, chữ 11 trắng. Nút đỏ 44×30 bo 15 (icon 16) giữa đáy, cách đáy 8 |
| PiP Android | thoại: gradient c1→c3, ảnh 54 + quầng xanh ngọc, tên 12.5 w700, dòng dưới 12 soft, rộng thiết kế 120 rồi FittedBox. Video: hình phủ kín + chip đồng hồ trái trên 8/8 (cùng kiểu mini). Không có nút |

### A6. Hộp xin quyền (`call_permission_prompt.dart`)
Chỉ dùng `showAppConfirm` chung (mục C5): icon `phone_outlined`, tiêu đề "Nhận cuộc gọi khi khoá máy", nút "Mở Cài đặt" / "Để sau". Không có style riêng. Hiện tối đa 1 lần / 7 ngày, chỉ Android + flavor TPE.

## B. Hub Meeting (`ui/meeting/meeting_hub/meeting_hub_page.dart`, `ui/meeting/widget/meeting_widgets.dart`)

### B1. Màu phân hệ Meeting (`resource/styles/app_module.dart`)
| Token | Hex | Dòng |
|---|---|---|
| `AppModule.meeting.color` (= `currentColor` khi đang ở phân hệ meeting) | #0E8FA8 | 11 |
| `meeting.color2` (đầu gradient nút) | #2CC3D6 | 11 |
| `heroColors` header (sáng → gốc → tối) | #1597AE → #0B6B80 → #063B4D | 59 |
| `heroGlow` | #4FD8EA alpha .55 | 69 |
| watermark chìm trên header | `Icons.event_rounded` | 78 |
| Gradient header | Alignment(0.36,-1)→(-0.36,1), stops 0/.55/1 | 94-99 |
| Nút chính | gradient `color2 → color`, từ trên phải xuống dưới trái | 29-33 |
| `tint` | color alpha .12 | |
| Navy chung khi chưa chọn phân hệ | #2763B5 (header #2763B5/#17457F/#0B254F) | 39 / 85 |

Khác với cuộc gọi: Meeting là TEAL-XANH #0E8FA8, cuộc gọi là NAVY #123C74/#0A1C3D. Mockup phòng họp nên dùng navy cho phòng và teal Meeting cho hub (hoặc nút "Vào họp").

### B2. Các khối trong Hub
| Khối | Số đo |
|---|---|
| `_hero` (686-745) | dải trắng tràn viền, đáy kẻ #E8E8E8, đệm ngang 16 / dọc 14. Dòng 1: mã 12 w600 #9AA3AD + `StatusBadge` bên phải. Cách 8. Tên 16 w700 #1A1A1A, height 1.35. Rồi 3 dòng meta (mỗi dòng cách trên 8): icon 14 #9AA3AD + cách 6 + chữ 12 #666666. Icon dòng: `calendar_today_outlined` (giờ · thứ, dd/MM/yyyy), `videocam_outlined` nếu online / `location_on_outlined`, `person_outline_rounded` (Chủ trì). Online hiện "Online · <link>" |
| `_roomStrip` (753-868) | chỉ khi có phiếu đặt phòng Chờ duyệt / Đã duyệt. Nền module alpha .06, đáy #E8E8E8, đệm ngang 16 / dọc 12. Ô icon 40, bo 10, nền trắng, viền module alpha .3, icon `key_rounded` 20. Tên phòng 14.5 w700 #1A1A1A + `RoomStatusBadge`. Dòng dưới 12.5 màu module alpha .9. Nút phải dense: Check-in (`login_rounded`) hoặc Check-out (`logout_rounded`, outline) |
| `_attendanceConfirm` (874-960) | dải trắng đáy #E8E8E8, đệm 16×12. Dòng đầu: icon `how_to_reg_outlined` 18 màu module + tiêu đề "Xác nhận tham dự" 14 w700 #0F172A + `StatusBadge` (nền màu alpha .10, chữ màu): "Đã xác nhận: Có mặt" #16A34A · "Đã báo: Vắng có lý do" #D97706 · "Vắng không lý do" #DC2626 · "Chưa phản hồi" #64748B. Hàng nút chia đôi cách 10: `PrimaryButton` "Có mặt" (`check_rounded`) + `SecondaryButton` "Vắng có lý do" (`person_off_outlined`). Bị chặn: icon `lock_outline_rounded` 15 + lý do 12.5 #64748B |
| Nền thân + danh sách khối | `ListView` đáy đệm 24, nền `pageBg` #F2F4F7. Danh sách khối: dải trắng, mỗi dòng kẻ đáy #F0F0F0 |
| `_bottomBar` (1147-1180) | `BottomActionBar` (mục C4). Nháp: [Lưu nháp (Secondary), Lên lịch, Chốt lịch]. Đã lên lịch: [Lưu, Chốt lịch (`event_available_rounded`)]. Đã chốt: [Lưu, Hoàn thành (`task_alt_rounded`)] kèm `note` giải thích nếu chưa tới giờ. Còn lại: [Quay lại (`arrow_back_rounded`)] |
| Banner Hub | `MeetingBanner` (bên dưới): Lý do hủy, Quá hạn / Hạn nhập biên bản dùng loại error |

### B3. `MeetingBanner` / `MeetingHubRow` (`meeting_widgets.dart`)
| Widget | Số đo |
|---|---|
| `MeetingBanner` (29-72) | error: nền #FEE2E2, chữ/icon #B91C1C, `error_outline_rounded`. locked: nền #F1F5F9, chữ #475569, `lock_outline_rounded`. info: nền #E3F2FD, chữ #1D4ED8, `info_outline_rounded`, dạng THẺ bo 10 cách đáy 12 (hai loại kia full-width). Đệm 16×10. Icon 18 + cách 8. Tiêu đề 13 w700, nội dung 12.5 height 1.35 |
| `MeetingHubRow` (77-203) | nền trắng (lỗi: #FEF2F2), đáy kẻ #F0F0F0, đệm 16×12. Ô icon 34×34 bo 10, icon 18. Tiêu đề 14 w600 #1A1A1A (+ " *" đỏ #DC2626 nếu bắt buộc). Gợi ý 12 #999999 tối đa 2 dòng (lỗi: đỏ). Giá trị phải 13 w600. Chevron `chevron_right_rounded` 18 #BBBBBB. Ô icon: đủ = icon #43A047 / nền #E8F5E9; trống = icon #64748B / nền #EEF2F6; còn lại = màu module / nền module alpha .10; lỗi = nền #FEE2E2 + icon #DC2626. Haptic selectionClick khi bấm. Hằng: `kMeetingRed` #DC2626, `kMeetingGreen` #16A34A, `kMeetingSlate` #64748B, `kMeetingOrange` #D97706 |

### B4. Badge trạng thái (`common_view/status_badge.dart`)
`StatusBadge(text, color, textColor)`: bo 4, đệm 8×3, viền 1px màu chữ alpha .25, chữ 11 w600 một dòng. Cách dùng ở hero: nền = màu trạng thái alpha .10 trộn lên trắng, chữ = màu trạng thái (từ `form.statusColor`).

## C. Thành phần dùng chung

### C1. `PrimaryAppBar` (`custom_view/primary_app_bar.dart`)
| Hạng mục | Giá trị |
|---|---|
| Cao | 48 cố định (`kAppBarHeight`, dòng 192) |
| Nền | `ModuleHeaderDecor`, gradient `heroColors` của phân hệ + vệt sáng + icon chìm. Màu nền dự phòng = màu giữa của `heroColors` |
| Nút kính trái/phải | vuông 36 (`kAppBarButtonSize`), bo 10, nền trắng .12, viền trắng .20, icon trắng 20. Quay lại = `chevron_left_rounded`, đóng = `close_rounded`, menu = `menu_rounded`, nhà = `home_outlined` |
| Tiêu đề | trắng, 17, w600, căn giữa |
| Bên phải | luôn có nút chat (flavor chat) rồi chuông thông báo, mỗi nút cách 8, mép phải 16 |
| Thanh chạy loading | mép dưới header, cao ~3 |

### C2. Nút hành động (`custom_view/primary_button.dart`)
| Nút | Số đo |
|---|---|
| Chung (`_ActionButton`) | cao 44 cố định (`kAppButtonHeight`), bo 12, icon 17 bên TRÁI chữ + cách 7, chữ 14.5 w600 (thu nhỏ scaleDown, không cắt), đệm ngang 14. Đang chạy: vòng xoay thay icon. Icon tự gán theo chữ (`appButtonIcon`) |
| `PrimaryButton` | gradient `AppModule.currentButtonGradient` (module `color2→color`), chữ + icon trắng |
| `SecondaryButton` | nền trắng, viền #D0D0D0 1.5, chữ/icon #444444 |
| `DangerButton` | nền #FEF2F2, viền #FCA5A5 1.5, chữ/icon #DC2626 |
| Icon gán sẵn đáng dùng | "Kết thúc" → `event_busy_outlined`, "Rời" → `logout_rounded`, "Chia sẻ" → `share_outlined`, "Sao chép" → `copy_rounded`, "Đóng/Hủy" → `close_rounded`, "Thử lại" → `refresh_rounded`, "Mở cài đặt" → `settings_outlined`, "Quay lại" → `arrow_back_rounded`. Nút phụ cạnh nút chính thì luôn Hủy / Đóng ở cuối |

### C3. `BottomActionBar` (`custom_view/app_card.dart:173`)
Nền trắng, bóng `#0F172A alpha .06` offset (0,-2) blur 10 (KHÔNG phải viền trên như comment). Đệm 16 ngang, 12 trên, đáy = safe-area + 12. Các nút chia đều, cách 12. Tuỳ chọn `note`: dòng icon `info_outline_rounded` 15 + chữ 12.5 #64748B phía trên, cách 10.

### C4. Bottom sheet "Hành động" (`custom_view/action_menu_sheet.dart`)
Khối trắng, bo trên 16, đệm trên 8. Tay cầm 40×4 bo 2 màu #D8DCE1, cách đáy 8. Tiêu đề: đệm (16,4,16,12), kẻ đáy #F0F0F0, tiêu đề 16 w700 #1A1A1A, dòng phụ 12 #9AA3AD. Dòng thường: đệm 16×14 (cao ≈ 49), icon 19 + cách 12 + chữ 15 w600 #444444, kẻ #F5F5F5. Nguy hiểm: icon + chữ #DC2626. Dòng có mô tả: ô icon 36 bo 10 (nền tint) + tên 15 w600 + mô tả 12.5 #64748B + chevron 20 #94A3B8. Đáy safe-area tối thiểu 8. `useRootNavigator: true`, nền modal trong suốt.

### C5. `showAppConfirm` / `AppDialog` (`custom_view/app_dialog.dart`)
Bo 16, margin ngang 26, đệm (20,22,20,18). Vòng icon 56 (icon 26) nền màu alpha .12, cách 14. Tiêu đề 17 w700 #1A1A1A (giữa nếu có icon). Mô tả 13 #666666 height 1.5. Hàng nút chia đều cách 12: nút hành động trước, nút Hủy (`close_rounded`) cuối. Danger: `delete_outline_rounded` đỏ #DC2626 + `DangerButton`. Mặc định: `help_outline_rounded` màu module + `PrimaryButton`. Cảnh báo chưa lưu: icon `warning_amber_rounded` #D97706, nút xếp dọc.

### C6. `AppToast` (`custom_view/app_toast.dart`)
Viên nền #1F2937 ở ĐẦU màn (dưới tai thỏ +8, lề 16), bo 22, đệm (12,10,16,10), elevation 8. Icon 20 theo loại: success #22C55E `check_circle_rounded` · error #F87171 `cancel_rounded` · warning #FBBF24 `warning_amber_rounded` · info #60A5FA `info_rounded`. Chữ trắng 14 w500, tối đa 4 dòng. Nút hành động "Thử lại" #93C5FD 14 w700. Tự ẩn 2.5s (success/info), 4s (error/warning), 6s (có nút). Vuốt lên / chạm để ẩn.

### C7. `ChatPersonAvatar` (`ui/chat/widget/conversation_row.dart:173-250`)
| Hạng mục | Giá trị |
|---|---|
| Bảng màu seed (`seed.abs() % 6`) | #0EA5E9 · #DB2777 · #D97706 · #7C3AED · #059669 · #2563EB (nền phẳng, KHÔNG gradient) |
| Chữ | trắng, cỡ = size×0.36, w700 |
| Chữ cái | `ChatAvatar.initials`: chữ đầu của 2 từ cuối, in hoa ("Nguyễn Văn An" → "VA"); 1 từ → 1 chữ; rỗng → "?" |
| Chấm online | đường kính size×0.29, #22C55E (`ChatColors.online`), viền trắng 2, lệch (-1,-1) góc phải dưới |
| Có ảnh | cắt tròn, load mạng; lỗi / chưa có thì dùng chữ cái |
| Cỡ đã dùng | 112 (màn gọi), 54 (PiP), 48 (dòng chat, mặc định `ChatDimens.avatar`), 42 (mini) |
| Khách (không có mã NV) | app chưa có quy ước. Web v2 đề xuất xám `.gx` gradient #94A3B8→#475569. Trong app nên dùng seed cố định hoặc màu xám phẳng #64748B |

### C8. Chip công ty và dòng chức danh (`conversation_row.dart`)
| Hạng mục | Giá trị |
|---|---|
| Chip mã công ty (`tag`, dòng 351-359) | nền `ChatColors.chipBg` #F1F3F5, bo 4, đệm 5×1, chữ 11 w700 `ChatColors.textSub` #6B7280. Đứng sau tên (cách 6) |
| Dòng chức danh (386-406) | cách tên 2; icon `Icons.work_outline_rounded` 12 + cách 4 + chữ 12 height 1.25, cả hai màu `ChatColors.role` #0E8F7E (xanh ngọc), 1 dòng, cắt "…" |
| Tên dòng | 16 w600, `ChatColors.text` #111827 |
| Màu chat khác | brand #225AA6 · navy #193463 · tint #EAF1FB · textSub #6B7280 · textMuted #9CA3AF · divider #EEF0F3 · danger #DC2626 · orange #E77D00 |

## D. Token navy của web v2 (`mockup-giao-dien-v2.html`)

| Token | Giá trị (dòng) |
|---|---|
| `--navy / --navy1 / --navy2 / --navy3 / --navy-deep` | #14417E / #123C74 / #0E2F5F / #0A1C3D / #0B1730 (33) |
| `--teal / --teal-d / --teal-t / --teal-bg / --teal-line` | #1ABC9C / #149A86 / #0E8F7E (chức danh) / #E6F5EF / #CDEBE0 (32) |
| `--brand` | #225BA8 (34) |
| `--on-navy / --on-navy2` | #DBE5F3 / #A8B8D0 (36) |
| `--danger` | #E5484D (37) — trùng `CallColors.red` |
| `--co-bg / --co-ink` (chip công ty) | #FEF3C7 / #92400E (37), 11 w500 bo 4, dòng cao 18. Khác chip xám app (#F1F3F5) |
| `--surface` / `--stage` (nền phòng, mobile `.mroom`) | linear 160deg #123C74 0% → #0E2F5F 52% → #0A1C3D 100% (39, 181) — cùng 3 màu `CallBackground` |
| `--topbar` (thanh trên web) | radial(75% 180% at 80% -55%, #6FB2FF alpha .22 → trong suốt 60%) + radial(45% 150% at 10% 0%, #35D2DF alpha .10 → trong suốt 70%) + linear 100deg #0A1C3D 0% / #0E2F5F 42% / #14417E 76% / #1A5AA0 100% (38). Mobile `.mtop`: đệm (4,14,10), logo cao 20, tên 14 w500, dòng phụ 11.5 `--on-navy2` |
| Ô hình `.tile` | bo 12 (mobile 10), nền gradient 135deg #1E3A6A → #0E2F5F; ô có camera #24324A (322 `.tile.cam`) |
| Biển tên `.plate` | cách mép 10 (mobile 6); khung `rgba(10,20,40,.62)` blur 6, bo 10 (mobile 8), đệm 6×10 (mobile 4×8). Tên 13.5 w500 trắng (mobile 12). Dòng 2 chức danh 12 `#DBE5F3` (mobile 10.5), khách "Khách mời" `#A8B8D0` |
| Nhãn góc trên trái `.tb` | viên `rgba(15,23,42,.6)` blur 4, 11.5 w500, đệm 2×8, bo 999. Chủ trì chữ #FCD34D, Khách chữ #E2E8F0 |
| Mic tắt `.micx` | tròn 28 (mobile 22) góc trên phải, nền #E5484D, icon trắng |
| Đang nói `.tile.speak` | viền trong 3px `#1ABC9C` + quầng ngoài 1px `rgba(26,188,156,.4)`; chấm loa `.spk` tròn 28, nền #1ABC9C |
| Chip `.chipn` | cao 28, bo 999, đệm 0×11, nền `rgba(255,255,255,.10)`, chữ #DBE5F3 12.5. `timer`: chữ trắng, chấm live 7px #1ABC9C + quầng 3px alpha .25. `rec`: nền trong suốt, viền `rgba(255,255,255,.18)`, chữ #7F93B3 (chưa ghi). `host`: nền `rgba(251,191,36,.14)` chữ #FCD34D. `warn`: nền cùng, chữ #FDE68A. (Chip ghi âm ĐANG ghi: xem dòng 181-190 phần pa2 trong html. Mockup web không có biến riêng cho trạng thái đang ghi, cần quyết khi vẽ) |
| Nút điều khiển `.cb` | tròn 48 (mobile `.mctl .cb` 50), nền `rgba(255,255,255,.12)`, icon trắng 21. `off` nền #E5484D. `act` nền trắng icon #0A1C3D. `on` nền #1ABC9C. Huy hiệu `.bd` min 19 bo 10, nền #2563EB (amb #F59E0B), viền 2px cùng nền stage |
| Thanh nút mobile `.mctl` | đệm (10,14,28), nền `rgba(10,20,40,.35)`, 5 nút cách đều (justify space-between), nút kết thúc `.end` đỏ, icon điện thoại xoay 135° |
| Lưới mobile `.mstage` | 2 cột, gap 6, đệm 8, ô `wide` span 2 |
| Ô mình mobile `.mself` | 96×132, bo 12, `right 14, bottom 108`, bóng `0 6 18 rgba(0,0,0,.4)` + viền 2px `rgba(255,255,255,.25)` |
| Sheet mobile `.sheetm` | cao 72%, bo trên 18, nền trắng, bóng `0 -10 30 rgba(0,0,0,.35)`, tay cầm 40×5 màu #D6DBE2 (margin 8/6). `.dim` nền `rgba(5,12,26,.5)` |
| Phòng chờ `.lobbybar` | nền #FFFBEB, viền trong #FDE68A, bo 10, chữ #8A5A00 12.5, nút "Xem" nhỏ teal |
| Nhãn `.lb` | 11 w500, line 18, bo 4: Chủ trì `#FFF4D6/#8A5A00` · Khách `#EEF2F7/#475569` · Nhân viên `#E0EDFF/#1D4ED8` · Bạn `#E6F5EF/#149A86` |
| Dòng người `.prow` | ảnh 38, tên 13.5 w500, dòng 2 12 #64748B (chức danh teal #0E8F7E) |
| Chat | bong bóng người khác `#F1F5F9` bo (4,10,10,10); của mình nền teal-bg `#E6F5EF` bo (10,4,10,10). Chữ 13 #334155. Giờ 11 #9AA3AF |
| Nút web `.btn` | cao 40, bo 8, chữ 13 w600 (khác app: cao 44, bo 12, chữ 14.5) |
| Frame 5 "Khách mobile" (1084-1165) | khách chỉ có mic, camera, chat, người tham gia, rời họp. Thanh đáy 5 nút cách đều, nút rời đỏ ngoài cùng bên phải. KHÔNG có chia sẻ màn hình trên mobile (trình duyệt mobile không hỗ trợ). Người tham gia = tấm trượt từ đáy. Không có SĐT, không có nút thao tác chủ trì |

## E. Đề xuất khuôn cho mockup phòng họp app (dựa trên mục trên)

Quy ước chung: nền phòng và mọi thứ "trong cuộc" dùng NAVY của cuộc gọi (A1 / D). Màn ngoài phòng (hub, chuẩn bị, sheet, hộp thoại) dùng khuôn Meeting (B / C) với màu #0E8FA8. Phòng họp web là teal #1ABC9C cho trạng thái "bật / đang nói", cuộc gọi app cũng dùng cùng #1ABC9C cho "đang nói". Nút đỏ #E5484D dùng chung.

| Frame | Lấy khuôn từ | Ghi chú dựa trên code |
|---|---|---|
| (1) Hub + "Vào họp" + thẻ lịch | B2 `_hero` + `_roomStrip` làm khuôn nút / dải; B3 `MeetingHubRow` cho thẻ lịch; C2 `PrimaryButton` (gradient teal Meeting #2CC3D6→#0E8FA8, cao 44, bo 12) | `_hero` đã có sẵn dòng `videocam_outlined` + "Online · <link>" (dòng 689-691), đây là chỗ đặt nút "Vào họp". Trong code hiện KHÔNG có widget "Vào họp" (grep `Vào họp` trong `ui/` không thấy), cần vẽ mới. Dải kiểu `_roomStrip` (nền module alpha .06, ô icon 40, nút dense bên phải) hợp để làm dải "Họp trực tuyến đang diễn ra · Vào họp". Đặt cùng chỗ với `_attendanceConfirm` |
| (2) Màn chuẩn bị | A3 `CallBackground` + A4 `CallVoiceRing` (ảnh 112, bóng) + A2 `CallBarButton` (nút mic / camera dạng `on` trắng khi bật, A3 Bộ nút) + `CallChip` | khuôn gần nhất là màn đang gọi khi camera tắt: ảnh giữa, tên 24 w700, dòng trạng thái 14.5 soft, thanh kính đáy 92. Ô xem trước camera mình dùng cỡ khung local (96×140, bo 14, viền glassBorderRound) hoặc ô lớn hơn. Nút "Vào họp" dùng teal #1ABC9C (nút chính web) hoặc viên đỏ/trắng đối xứng A2. Logo `CallBrandLogo` (A3) đặt ở khoảng trống như web v2 |
| (3) Lưới 1 / 2 / 3–4 / 5+ | D `.mstage` (2 cột, gap 6, đệm 8, bo 10, ô `wide` span 2) + `.plate` + `.tb` + `.micx`; A3 mô hình "có hình / không hình" | khi camera tắt: ảnh chữ (C7) ở giữa ô + nền #1E3A6A→#0E2F5F, khác mặt người của cuộc gọi 1-1 (nền navy toàn màn + ảnh 112). 1 người: dùng toàn màn như cuộc gọi 1-1 (remote cover + phủ gradient A1). 2 người: giống A3 (đối phương toàn màn + ô mình 96×140). 3-4: lưới 2×2. 5+: lưới 2 cột cuộn hoặc phân trang. Ô nói = viền teal 3px (D). Ô mình mobile web: 96×132 (app đang 96×140) |
| (4) Chia sẻ màn hình dọc / ngang | D `.share` (nền #0B1730, đệm 18) + `.sharelab` + `.strip` (rộng 208 cột trái, hoặc hàng ngang ở dọc); A1 `videoShadeTop/Bottom`; A3 chrome tự ẩn 4s | code app có tự ẩn chrome khi xem hình người kia (A3). Màn chia sẻ nên theo hành vi đó (chạm để hiện thanh). Web ghi rõ KHÔNG có chia sẻ trên trình duyệt mobile, app thì chưa có quyết định. Phải chốt trước khi vẽ: app có CHIA SẺ hay chỉ XEM |
| (5) Thanh điều khiển + menu ⋯ | A2 `CallGlassBar` (cao 92, bo 30, blur 18) + `CallBarButton` (52, nhãn 11.5, `on` trắng / `end` đỏ 64×52); menu ⋯ dùng C4 `showActionMenuSheet` | thanh app chỉ chứa 4 nút (A3). Web mobile v2 có 5 nút cách đều. Nên thêm 1 nút `⋯` ở vị trí thứ 5 vì thanh `spaceAround` tự chia đều. Nút `end`: giữ viên đỏ 64×52 nhưng nhãn "Rời họp" (icon `call_end_rounded`). Menu ⋯: bottom sheet C4 (tay cầm 40×4, dòng 49, icon 19) |
| (6) Người tham gia / phòng chờ / thao tác chủ trì | C4 bottom sheet + dòng "ô icon 36" + C7 avatar (cỡ 38) + C8 chip công ty / dòng chức danh `work_outline_rounded` xanh ngọc #0E8F7E; thanh cảnh báo phòng chờ theo `MeetingBanner` (B3) hoặc `.lobbybar` (D) | web: 3 tab (đề xuất), dòng người = ảnh 38 + tên 13.5 + chip công ty + nhãn (Chủ trì / Khách / Bạn) + dòng 2 chức danh; app dùng ĐÚNG khuôn dòng hội thoại (tên 16 w600 + chip xám #F1F3F5 + dòng chức danh 12 #0E8F7E). Chip công ty app là xám (khác web vàng `--co-bg` #FEF3C7), nên giữ xám của app. Thao tác chủ trì (cho vào / từ chối / tắt mic / mời ra) = `ActionMenuItem` có nút nguy hiểm đỏ. Chấp nhận / từ chối ở phòng chờ: `PrimaryButton` + `DangerButton` hoặc `SecondaryButton` |
| (7) Chat trong họp | C4 khung sheet (cao 72% như web `.sheetm`) + D `.cm` | bong bóng của mình #E6F5EF; của người khác #F1F5F9. App CHAT có màu khung chat `ChatColors.chatBg` #EDF2F9 và tin của mình theo màu brand riêng, nên nếu cần giống CHAT thì lấy từ `ui/chat/` (chưa đọc kỹ file bong bóng, ghi ở mục "chưa tìm được") |
| (8) Chỉ báo ghi âm + nút ghi của chủ trì | A2 `CallChip` (cao 26, bo 13, icon 14, chữ 12.5) cho chỉ báo; nút ghi của chủ trì trong menu ⋯ hoặc `CallBarButton` | web D `.chipn.rec` (chưa ghi: viền, chữ #7F93B3) và `.chipn.host`. Chip ghi âm ĐANG ghi: app chưa có, dùng màu đỏ #E5484D chấm tròn + chữ "REC mm:ss" trong `CallChip` kiểu `warn` (nền đỏ alpha .14 thay vàng). Đây là phần tự đặt, KHÔNG có sẵn trong code |
| (9) Cửa sổ thu nhỏ trong app | A5 `_VoiceMini` (viên 56, bo 28, gradient c1→c3, 2 nút 40) và `_VideoMini` (112×168, bo 16) | họp nhóm không có "người kia" duy nhất: viên mini lấy ảnh người đang nói (hoặc nhóm ô ghép), dòng 2 = đồng hồ hoặc "N người". Giữ nguyên vị trí `insets` (12, pad.top+8, 12, 96 + bàn phím), hít mép trái / phải |
| (10) Lỗi và kết thúc | A3 màn "đã kết thúc" (status "Cuộc gọi đã kết thúc · m:ss" 14.5 soft, ẩn thanh nút, 1.5s) + C5 `AppDialog` + C6 `AppToast` + B3 `MeetingBanner` error | kết thúc: dùng nền `CallBackground`, tên 24, dòng "Cuộc họp đã kết thúc · m:ss" cùng khuôn, nút "Về trang họp" `PrimaryButton`. Lỗi (không vào được, bị mời ra, mất mạng): `AppDialog` icon 56 + 2 nút (chính + Đóng), hoặc `CallChip` warn "Mạng yếu" / "Đang kết nối lại…" (A3 chip chữ) ngay trong phòng. Câu lỗi lấy qua `AppMessages` (C6) |

## Chưa tìm được / chưa kiểm xong
1. Không có widget hay màn "Vào họp trực tuyến" trong app hiện tại (grep `Vào họp|joinOnline|meeting_online|online_room` trong `ui/` rỗng). Frame (1) và (2) phải vẽ mới trên nền `_hero` / `_roomStrip`.
2. Chưa đọc `ui/chat/` phần bong bóng tin nhắn (cho frame 7): chỉ có `ChatColors.chatBg` #EDF2F9 / brand #225AA6. Chưa đo bong bóng thật.
3. Chưa đọc `call_incoming_view.dart`, `call_layer.dart`, `call_message_card.dart`, `chat_calls_page.dart` (ngoài danh sách yêu cầu). Màn cuộc gọi đến (nút tròn xanh / đỏ + `roundLabel` #E2E8F0) chưa ghi số đo.
4. Chưa đọc `ModuleHeaderDecor` (vệt sáng + icon chìm của header), chỉ biết màu `heroColors` / `heroGlow` / watermark `event_rounded` của meeting.
5. `ChatCallPerson` / `CallSnapDraggable` chỉ đọc qua nơi dùng. Số đo mini lấy từ `call_mini.dart`.
6. Chưa chạy app / simulator, mọi giá trị lấy từ code. `Dimen.current.w/h/sp` ở vài nơi (padding Hub, `MeetingBanner`) nhân theo kích thước màn nên giá trị thật có thể lệch nhẹ trên máy khác (ví dụ padding 16 ở màn 402pt). Chưa đo hệ số.
7. Font hệ thống xác định bằng việc không có khai báo font trong `pubspec.yaml`. Chưa kiểm `MaterialApp.theme` có đặt `fontFamily` hay không (grep `ThemeData(` chỉ ra `checkboxTheme` cục bộ, chưa thấy theme gốc).
