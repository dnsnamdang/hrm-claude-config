"""Hình MINH HOẠ (HTML/CSS) cho các màn trình duyệt / hệ điều hành mà không chụp được.
Mỗi hàm trả 1 khối HTML; vòng đỏ .hl = chỗ cần bấm. Dữ liệu là tên giả.
"""

LOGO = ''  # data URI logo app, gen_hdsd_app.py gán trước khi gọi
SHOT = ''  # data URI ảnh màn Tin nhắn (h01), dùng làm nội dung cửa sổ app

CSS = '''
.mk { font-family: -apple-system, "Segoe UI", "Helvetica Neue", Arial, sans-serif; font-size: 12px; color: #111827;
      position: relative; margin: 0 auto; text-align: left; line-height: 1.35; }
.mk .tag { position: absolute; top: 4px; right: 6px; font-size: 9px; color: #9ca3af; font-style: italic; z-index: 5; }
.mk * { box-shadow: none !important; }
.dlg, .noti-mac, .menu, .win { border: 1px solid #9ca3af !important; }
.hl { outline: 3px solid #e11d48; outline-offset: 3px; border-radius: 6px; }
.mk .ico { width: 30px; height: 30px; border-radius: 7px; }
.chrome { border: 1px solid #cbd5e1; border-radius: 10px; overflow: hidden; background: #fff; box-shadow: 0 2px 8px rgba(0,0,0,.08); }
.chrome .tabs { background: #dfe3ea; height: 30px; display: flex; align-items: flex-end; padding-left: 70px; }
.chrome .tabs .t { background: #fff; border-radius: 8px 8px 0 0; padding: 6px 14px; font-size: 11px; display:flex; gap:6px; align-items:center; }
.chrome .bar { display: flex; align-items: center; gap: 10px; padding: 6px 10px; border-bottom: 1px solid #e5e7eb; }
.chrome .omni { flex: 1; background: #f1f3f4; border-radius: 16px; padding: 6px 12px; display: flex; align-items: center; gap: 8px; color: #374151; }
.chrome .omni .sp { flex: 1; }
.svgi { width: 16px; height: 16px; vertical-align: middle; }
.dlg { background: #fff; border-radius: 12px; box-shadow: 0 8px 30px rgba(0,0,0,.22); padding: 18px 20px; width: 330px; border: 1px solid #e5e7eb; }
.dlg h4 { margin: 0 0 12px; font-size: 15px; }
.dlg .row { display: flex; gap: 12px; align-items: center; }
.dlg .btns { display: flex; justify-content: flex-end; gap: 8px; margin-top: 16px; }
.b { border-radius: 16px; padding: 6px 16px; font-size: 12px; border: 1px solid #d1d5db; background: #fff; color: #1a56db; }
.b.p { background: #1a56db; color: #fff; border-color: #1a56db; }
.muted { color: #6b7280; font-size: 11px; }
.win { border: 1px solid #cbd5e1; border-radius: 9px; overflow: hidden; background: #fff; box-shadow: 0 4px 16px rgba(0,0,0,.15); }
.win .tb { height: 28px; display: flex; align-items: center; gap: 8px; padding: 0 10px; font-size: 11px; background: #0b3a8a; color: #fff; }
.win .tb .dots span { display:inline-block; width:10px; height:10px; border-radius:50%; margin-right:5px; }
.win img.body { display: block; width: 100%; }
.dock { margin: 10px auto 0; background: rgba(229,231,235,.9); border: 1px solid #d1d5db; border-radius: 16px; padding: 6px 10px; display: flex; gap: 8px; width: max-content; }
.dock .app { width: 38px; height: 38px; border-radius: 9px; background: #cbd5e1; position: relative; }
.dock .app img { width: 38px; height: 38px; border-radius: 9px; }
.badge { position: absolute; top: -5px; right: -5px; background: #ef4444; color: #fff; font-size: 10px; font-weight: 700; border-radius: 9px; min-width: 18px; height: 18px; line-height: 18px; text-align: center; }
.taskbar { margin-top: 10px; background: #1f2937; border-radius: 6px; padding: 5px 10px; display: flex; gap: 10px; align-items: center; justify-content: center; }
.taskbar .app { width: 32px; height: 32px; border-radius: 6px; background: #374151; position: relative; }
.taskbar .app img { width: 32px; height: 32px; border-radius: 6px; }
.taskbar .app.on::after { content: ''; position: absolute; bottom: -4px; left: 9px; width: 14px; height: 3px; background: #60a5fa; border-radius: 2px; }
.noti-mac { width: 330px; background: rgba(245,245,247,.97); border-radius: 14px; box-shadow: 0 8px 24px rgba(0,0,0,.2); padding: 10px 12px; border: 1px solid #e5e7eb; }
.noti-mac .hd { display: flex; align-items: center; gap: 6px; font-size: 10px; color: #6b7280; }
.noti-mac .hd img { width: 16px; height: 16px; border-radius: 4px; }
.noti-mac .ct { display: flex; gap: 10px; margin-top: 6px; }
.av { width: 34px; height: 34px; border-radius: 50%; background: #93c5fd; color: #1e3a8a; font-weight: 700; display:flex; align-items:center; justify-content:center; font-size: 12px; flex: none; }
.noti-mac .acts { display: flex; gap: 6px; margin-top: 8px; }
.noti-mac .acts span { flex: 1; text-align: center; background: #e5e7eb; border-radius: 7px; padding: 5px; font-size: 11px; }
.noti-win { width: 340px; background: #2b2b2b; color: #f3f4f6; border-radius: 8px; box-shadow: 0 8px 24px rgba(0,0,0,.35); padding: 10px 12px; }
.noti-win .hd { display: flex; align-items: center; gap: 6px; font-size: 10px; color: #d1d5db; }
.noti-win .hd img { width: 16px; height: 16px; border-radius: 3px; }
.noti-win .ct { display: flex; gap: 10px; margin-top: 8px; }
.noti-win .acts { display: flex; gap: 6px; margin-top: 10px; }
.noti-win .acts span { flex: 1; text-align: center; background: #3f3f46; border-radius: 4px; padding: 6px; font-size: 11px; }
.desk { background: linear-gradient(135deg,#c7d2fe,#e0e7ff); border-radius: 10px; padding: 12px; }
.set { display: flex; border: 1px solid #d1d5db; border-radius: 10px; overflow: hidden; background: #fff; }
.set .side { width: 140px; background: #f3f4f6; padding: 10px 8px; font-size: 11px; }
.set .side div { padding: 4px 6px; border-radius: 5px; }
.set .side .on { background: #2563eb; color: #fff; }
.set .main { flex: 1; padding: 12px 14px; }
.set .main h5 { margin: 0 0 10px; font-size: 13px; }
.line { display: flex; align-items: center; justify-content: space-between; padding: 8px 4px; border-bottom: 1px solid #f1f5f9; gap: 10px; }
.tg { width: 30px; height: 17px; border-radius: 9px; background: #22c55e; position: relative; flex: none; }
.tg::after { content: ''; position: absolute; right: 2px; top: 2px; width: 13px; height: 13px; border-radius: 50%; background: #fff; }
.tg.off { background: #d1d5db; } .tg.off::after { right: auto; left: 2px; }
.seg { display: inline-flex; border: 1px solid #d1d5db; border-radius: 6px; overflow: hidden; font-size: 10px; }
.seg span { padding: 3px 8px; } .seg .on { background: #2563eb; color: #fff; }
.menu { background: #fff; border: 1px solid #e5e7eb; border-radius: 8px; box-shadow: 0 6px 18px rgba(0,0,0,.16); padding: 5px 0; width: 230px; font-size: 12px; }
.menu div { padding: 5px 14px; } .menu .sep { border-top: 1px solid #e5e7eb; margin: 4px 0; padding: 0; }
.menu .sel { background: #2563eb; color: #fff; }
.chk { display:inline-block; width: 13px; height: 13px; border: 1px solid #9ca3af; border-radius: 3px; vertical-align: middle; margin-right: 6px; background: #fff; }
.explorer { border: 1px solid #cbd5e1; border-radius: 8px; overflow: hidden; background: #fff; }
.explorer .tb { background: #f3f4f6; padding: 6px 90px 6px 10px; font-size: 11px; border-bottom: 1px solid #e5e7eb; }
.explorer .bd { padding: 14px; display: flex; gap: 18px; }
.explorer .f { width: 70px; text-align: center; font-size: 10px; }
.explorer .f img { width: 40px; height: 40px; border-radius: 8px; }
'''


def _tag():
    return '<div class="tag">Hình minh hoạ</div>'


def install_icon_svg():
    return ('<svg class="svgi" viewBox="0 0 24 24" fill="none" stroke="#374151" stroke-width="2">'
            '<rect x="3" y="4" width="18" height="13" rx="2"/><path d="M8 21h8M12 17v4M12 7v6M9 10l3 3 3-3"/></svg>')


def chrome_bar(extra_right=''):
    return f'''<div class="chrome"><div class="tabs"><div class="t"><img src="{LOGO}" style="width:12px;height:12px;border-radius:3px"> Không gian trao đổi công việc</div></div>
<div class="bar"><span style="color:#6b7280">←&nbsp; →&nbsp; ⟳</span>
<div class="omni"><span>🔒</span><span>hrm.eteksofts.com/assign/messages</span><span class="sp"></span>
<span class="hl" style="padding:2px 3px">{install_icon_svg()}</span><span>☆</span></div>{extra_right}<span>⋮</span></div></div>'''


def m01():
    return f'<div class="mk" style="width:560px">{_tag()}{chrome_bar()}</div>'


def m02():
    return f'''<div class="mk" style="width:560px">{_tag()}{chrome_bar()}
<div class="dlg" style="position:relative;margin:-4px 0 0 auto;margin-right:10px">
<h4>Cài đặt ứng dụng?</h4>
<div class="row"><img class="ico" src="{LOGO}"><div><b>ETEKSOFTS</b><div class="muted">hrm.eteksofts.com</div></div></div>
<div class="btns"><span class="b">Huỷ</span><span class="b p hl">Cài đặt</span></div></div></div>'''


def m03_mac():
    return f'''<div class="mk" style="width:100%">{_tag()}<div class="desk">
<div class="win"><div class="tb" style="background:#e5e7eb;color:#111827"><span class="dots"><span style="background:#ef4444"></span><span style="background:#f59e0b"></span><span style="background:#22c55e"></span></span>ETEKSOFTS</div>
<img class="body" src="{SHOT}"></div>
<div class="dock"><div class="app"></div><div class="app"></div><div class="app hl"><img src="{LOGO}"></div><div class="app"></div></div></div></div>'''


def m03_win():
    return f'''<div class="mk" style="width:100%">{_tag()}<div class="desk">
<div class="win"><div class="tb"><img src="{LOGO}" style="width:14px;height:14px;border-radius:3px">ETEKSOFTS<span style="margin-left:auto">—&nbsp;&nbsp;☐&nbsp;&nbsp;✕</span></div>
<img class="body" src="{SHOT}"></div>
<div class="taskbar"><div class="app"></div><div class="app"></div><div class="app on hl"><img src="{LOGO}"></div><div class="app"></div></div></div></div>'''


def m04():
    return f'''<div class="mk" style="width:560px">{_tag()}<div class="chrome"><div class="bar"><div class="omni"><span>🔒</span><span>hrm.eteksofts.com/assign/messages</span></div></div></div>
<div class="dlg" style="margin:-2px 0 0 20px;width:300px">
<div style="font-size:13px;margin-bottom:8px"><b>hrm.eteksofts.com</b> muốn</div>
<div>🔔&nbsp; Hiển thị thông báo</div>
<div class="btns"><span class="b">Chặn</span><span class="b p hl">Cho phép</span></div></div></div>'''


def _msg():
    return '<div><b>Nguyễn Văn An</b><div>Anh xem giúp em báo cáo tuần này nhé</div></div>'


def m05_mac():
    return f'''<div class="mk" style="width:100%">{_tag()}<div class="desk" style="display:flex;justify-content:flex-end">
<div class="noti-mac"><div class="hd"><img src="{LOGO}">ETEKSOFTS<span style="margin-left:auto">bây giờ</span></div>
<div class="ct"><div class="av">NA</div>{_msg()}</div>
<div class="acts"><span class="hl">Trả lời</span><span class="hl">Đã đọc</span></div></div></div></div>'''


def m05_win():
    return f'''<div class="mk" style="width:100%">{_tag()}<div class="desk" style="display:flex;justify-content:flex-end;align-items:flex-end;min-height:150px">
<div class="noti-win"><div class="hd"><img src="{LOGO}">ETEKSOFTS<span style="margin-left:auto">✕</span></div>
<div class="ct"><div class="av">NA</div>{_msg()}</div>
<div class="acts"><span class="hl">Trả lời</span><span class="hl">Đã đọc</span></div></div></div></div>'''


def m06_mac():
    return f'''<div class="mk" style="width:100%">{_tag()}<div class="desk" style="padding:30px 12px">
<div class="dock"><div class="app"></div><div class="app"></div><div class="app hl"><img src="{LOGO}"><span class="badge">3</span></div><div class="app"></div></div></div></div>'''


def m06_win():
    return f'''<div class="mk" style="width:100%">{_tag()}<div class="desk" style="padding:30px 12px">
<div class="taskbar"><div class="app"></div><div class="app"></div><div class="app on hl"><img src="{LOGO}"><span class="badge">3</span></div><div class="app"></div></div></div></div>'''


def m07_mac():
    return f'''<div class="mk" style="width:100%">{_tag()}<div class="set">
<div class="side"><div>Wi‑Fi</div><div>Bluetooth</div><div class="on">Notifications</div><div>Focus</div><div>General</div></div>
<div class="main"><h5><img src="{LOGO}" style="width:18px;height:18px;border-radius:4px;vertical-align:middle"> ETEKSOFTS</h5>
<div class="line"><span>Allow notifications</span><span class="tg hl"></span></div>
<div class="line"><span>Alert style</span><span class="seg hl"><span>None</span><span>Banners</span><span class="on">Alerts</span></span></div>
<div class="line"><span>Badge application icon</span><span class="tg"></span></div>
<div class="line"><span>Play sound for notifications</span><span class="tg"></span></div></div></div></div>'''


def m07_win():
    return f'''<div class="mk" style="width:100%">{_tag()}<div class="set">
<div class="side"><div>System</div><div style="padding-left:12px" class="on">Notifications</div><div>Bluetooth</div><div>Apps</div></div>
<div class="main"><h5>System › Notifications</h5>
<div class="line"><span>Notifications</span><span class="tg"></span></div>
<div class="line"><span>Do not disturb</span><span class="tg off hl"></span></div>
<div class="line"><span><img src="{LOGO}" style="width:16px;height:16px;border-radius:3px;vertical-align:middle"> ETEKSOFTS</span><span class="tg hl"></span></div>
<div class="line"><span>Google Chrome</span><span class="tg"></span></div></div></div></div>'''


def m08_mac():
    return f'''<div class="mk" style="width:100%">{_tag()}<div class="desk" style="display:flex;gap:6px;align-items:flex-end;justify-content:center">
<div><div class="menu" style="width:150px"><div>Mở cửa sổ mới</div><div class="sep"></div><div class="sel">Tuỳ chọn ▸</div><div class="sep"></div><div>Thoát</div></div>
<div class="dock" style="margin-top:6px"><div class="app"></div><div class="app"><img src="{LOGO}"></div></div></div>
<div class="menu hl" style="width:150px;margin-bottom:58px"><div>✓ Giữ trong Dock</div><div class="sel">✓ Mở khi đăng nhập</div><div>Hiện trong Finder</div></div></div></div>'''


def m08_win():
    return f'''<div class="mk" style="width:100%">{_tag()}<div class="explorer">
<div class="tb">📁 › AppData › Roaming › Microsoft › Windows › Start Menu › Programs › <b>Startup</b></div>
<div class="bd"><div class="f hl"><img src="{LOGO}"><div>ETEKSOFTS</div></div></div></div></div>'''


def _appwin(inner, w='560px'):
    return f'''<div class="mk" style="width:{w}">{_tag()}<div class="win"><div class="tb" style="background:#e5e7eb;color:#111827">
<img src="{LOGO}" style="width:14px;height:14px;border-radius:3px">ETEKSOFTS<span class="hl" style="margin-left:auto;padding:0 6px;font-size:14px">⋮</span></div>
<div style="position:relative;height:210px;background:#f8fafc">{inner}</div></div></div>'''


def m09():
    return _appwin('''<div class="menu" style="position:absolute;right:6px;top:4px">
<div>Sao chép đường liên kết</div><div>Mở trong Chrome</div><div class="sep"></div>
<div class="sel hl">Cài đặt ứng dụng…</div><div>Gỡ cài đặt ETEKSOFTS…</div><div class="sep"></div><div>In…</div><div>Thu phóng &nbsp; − 100% +</div></div>''')


def m10():
    return f'''<div class="mk" style="width:560px">{_tag()}<div class="chrome"><div class="bar"><div class="omni"><span>Chrome</span><span>chrome://app-settings</span></div></div>
<div style="padding:14px 18px"><div style="display:flex;gap:10px;align-items:center;margin-bottom:10px"><img class="ico" src="{LOGO}"><b style="font-size:14px">ETEKSOFTS</b></div>
<div class="line"><span>Mở dưới dạng cửa sổ</span><span class="tg"></span></div>
<div class="line hl"><span>Khởi động ứng dụng khi bạn đăng nhập</span><span class="tg"></span></div>
<div class="line"><span>Thông báo</span><span class="muted">Cho phép</span></div></div></div></div>'''


def m11():
    return f'''<div class="mk" style="width:560px">{_tag()}<div class="dlg" style="margin:0 auto">
<h4>Gỡ cài đặt "ETEKSOFTS"?</h4>
<div><span class="chk hl"></span>Đồng thời xoá dữ liệu khỏi Chrome <span class="muted">(KHÔNG tích)</span></div>
<div class="btns"><span class="b">Huỷ</span><span class="b p hl">Gỡ cài đặt</span></div></div></div>'''


MOCKS = {'01-mac': m01, '02-mac': m02, '03-mac': m03_mac, '03-win': m03_win, '04-mac': m04,
         '05-mac': m05_mac, '05-win': m05_win, '06-mac': m06_mac, '06-win': m06_win,
         '07-mac': m07_mac, '07-win': m07_win, '08-mac': m08_mac, '08-win': m08_win,
         '09-mac': m09, '10-mac': m10, '11-mac': m11}
