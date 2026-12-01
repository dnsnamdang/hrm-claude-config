#!/usr/bin/env python3
"""Dựng HDSD cài ứng dụng ETEKSOFTS (PWA) ra PDF.

Ảnh trong HRM: hdsd_app_shots/ (Claude chụp). Ảnh trình duyệt / hệ điều hành: ~/Desktop/hdsd-app/<số>-<mac|win|edge>.png
(user chụp theo DANH-SACH-ANH-CAN-CHUP.txt). Ảnh chưa có ⇒ khung "Chờ ảnh".
Chạy: python3 gen_hdsd_app.py  ⇒ ra "HDSD_Cai dat ung dung ETEKSOFTS.pdf" cùng thư mục.
"""
import base64, html, os, subprocess, glob, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hdsd_mocks

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, 'hdsd_app_shots')
ICONS = os.path.join(SHOTS, 'icons')
USER = os.path.expanduser('~/Desktop/hdsd-app')
OUT_HTML = os.path.join(HERE, 'hdsd_app_shots', '_hdsd_app.html')
OUT_PDF = os.path.join(HERE, 'HDSD_Cai dat ung dung ETEKSOFTS.pdf')
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'

fig_no = 0
missing = []
mocked = []


def data_uri(path):
    ext = os.path.splitext(path)[1].lower().lstrip('.')
    mime = 'image/jpeg' if ext in ('jpg', 'jpeg') else 'image/png'
    with open(path, 'rb') as f:
        return f'data:{mime};base64,' + base64.b64encode(f.read()).decode()


def btn(name):
    return f'<img class="btn" src="{data_uri(os.path.join(ICONS, name + ".png"))}">'


def find_user(key):
    for ext in ('png', 'jpg', 'jpeg', 'PNG', 'JPG'):
        p = os.path.join(USER, f'{key}.{ext}')
        if os.path.exists(p):
            return p
    return None


def fig(caption, path=None, key=None, width=None):
    """Ảnh + chú thích 'Hình N'. key = tên ảnh user chụp (vd '05-mac')."""
    global fig_no
    fig_no += 1
    if key:
        path = find_user(key)
    style = f' style="max-width:{width}"' if width else ''
    if path:
        body = f'<img class="shot" src="{data_uri(path)}"{style}>'
    elif key in hdsd_mocks.MOCKS:
        mocked.append(key)
        body = hdsd_mocks.MOCKS[key]()
    else:
        missing.append(key)
        body = f'<div class="ph"><span>Chờ ảnh&nbsp;<b>{html.escape(key)}</b></span></div>'
    return f'<figure>{body}<figcaption>Hình {fig_no}: {html.escape(caption)}</figcaption></figure>'


def two(cap_mac, key_mac, cap_win, key_win):
    return f'<div class="two"><div><div class="os">macOS</div>{fig(cap_mac, key=key_mac)}</div>' \
           f'<div><div class="os">Windows</div>{fig(cap_win, key=key_win)}</div></div>'


def steps(*items):
    out = []
    n = 0
    for it in items:
        if it.startswith('Hoặc') or it.startswith('<b>macOS') or it.startswith('<b>Windows'):
            out.append(f'<li class="sub">{it}</li>')
        elif it.startswith('<figure') or it.startswith('<div class="two"'):
            out.append(f'<li class="figli">{it}</li>')
        else:
            n += 1
            out.append(f'<li><span class="bn">Bước {n}:</span> {it}</li>')
    return '<ul class="steps">' + ''.join(out) + '</ul>'


hdsd_mocks.LOGO = data_uri(os.path.join(SHOTS, 'logo.png'))
hdsd_mocks.SHOT = data_uri(os.path.join(SHOTS, 'h01_dai_nhac.png'))

parts = []
parts.append(f'''
<section class="cover">
  <div class="logo"><img src="{data_uri(os.path.join(SHOTS, 'logo.png'))}"></div>
  <h1 class="title">HƯỚNG DẪN SỬ DỤNG</h1>
  <div class="sub-title">Cài ứng dụng ETEKSOFTS trên máy tính<br>và nhận thông báo tin nhắn</div>
  <div class="meta">Áp dụng: Windows (Google Chrome, Microsoft Edge) · macOS (Google Chrome)<br>Phiên bản 1.0 · 23/11/2026</div>
</section>''')

parts.append('''
<section>
<h2>TỔNG QUAN</h2>
<h3>1. Thuật ngữ sử dụng trong tài liệu</h3>
<table><tr><th>Thuật ngữ</th><th>Giải thích</th></tr>
<tr><td>Ứng dụng ETEKSOFTS</td><td>Phần mềm HRM cài lên máy tính từ trình duyệt, mở bằng biểu tượng riêng trên Dock (macOS) / thanh tác vụ (Windows), cửa sổ riêng, mở thẳng vào màn Tin nhắn.</td></tr>
<tr><td>Thông báo</td><td>Ô báo tin nhắn mới hiện ở góc màn hình (macOS: góc trên phải · Windows: góc dưới phải), kể cả khi đang làm ở ứng dụng khác.</td></tr>
<tr><td>Số trên biểu tượng</td><td>Số hội thoại đang có tin chưa đọc (1 người nhắn nhiều tin vẫn tính là 1).</td></tr>
</table>
<h3>2. Cập nhật tài liệu</h3>
<table><tr><th>Phiên bản</th><th>Ngày</th><th>Người cập nhật</th><th>Nội dung</th></tr>
<tr><td>1.0</td><td>23/11/2026</td><td>DNS</td><td>Tạo mới</td></tr></table>
<h3>3. Yêu cầu</h3>
<p>Google Chrome hoặc Microsoft Edge bản mới. Tài khoản đăng nhập được phần mềm HRM. Không cần quyền riêng.</p>\n<p>Hình có ghi \"Hình minh hoạ\" là hình vẽ lại màn của trình duyệt / hệ điều hành; giao diện trên máy có thể khác đôi chút theo phiên bản. Khung đỏ là chỗ cần bấm.</p>
</section>''')

parts.append('<section><h2>PHẦN 1: CÀI ỨNG DỤNG</h2>' + steps(
    f'Đăng nhập phần mềm HRM trên Chrome / Edge, bấm biểu tượng Tin nhắn {btn("btn_chat_topbar")} trên thanh trên cùng, chọn mở trang Tin nhắn.',
    f'Bấm {btn("btn_cai_app")} ở đầu danh sách hội thoại.',
    f'Hoặc bấm {btn("btn_bacham")} rồi chọn {btn("item_cai_app")}.',
    'Hoặc bấm biểu tượng cài ứng dụng ở mép phải thanh địa chỉ.',
    fig('Nút cài ứng dụng trong màn Tin nhắn', os.path.join(SHOTS, 'h02_menu_cai_app.png'), width='78%'),
    fig('Biểu tượng cài ứng dụng trên thanh địa chỉ', key='01-mac', width='78%'),
    'Bấm <b>Cài đặt</b> (Install) trong hộp "Cài đặt ứng dụng?".',
    fig('Hộp Cài đặt ứng dụng', key='02-mac', width='60%'),
    'Ứng dụng ETEKSOFTS mở ra cửa sổ riêng, có biểu tượng trên Dock / thanh tác vụ.',
    '<b>macOS:</b> chuột phải biểu tượng trên Dock › <b>Tuỳ chọn</b> (Options) › <b>Giữ trong Dock</b> (Keep in Dock).',
    '<b>Windows:</b> chuột phải biểu tượng trên thanh tác vụ › <b>Ghim vào thanh tác vụ</b> (Pin to taskbar).',
    two('Cửa sổ ứng dụng trên macOS', '03-mac', 'Cửa sổ ứng dụng trên Windows', '03-win'),
) + '</section>')

parts.append('<section><h2>PHẦN 2: BẬT THÔNG BÁO</h2>' + steps(
    f'Trong màn Tin nhắn, bấm {btn("btn_bat_thong_bao")} ở đầu danh sách hội thoại.',
    f'Hoặc bấm {btn("btn_bacham")} rồi chọn {btn("item_bat_thong_bao")}.',
    fig('Dải nhắc Bật thông báo', os.path.join(SHOTS, 'h01_dai_nhac.png'), width='78%'),
    'Bấm <b>Cho phép</b> (Allow) trong hộp trình duyệt hỏi quyền hiển thị thông báo.',
    fig('Hộp hỏi quyền thông báo', key='04-mac', width='60%'),
    'Bật thông báo trong cài đặt của máy:',
    '<b>macOS:</b> System Settings › Notifications › <b>ETEKSOFTS</b> › bật Allow notifications, chọn kiểu <b>Alerts</b> (Cảnh báo) để thông báo nằm lại tới khi bấm.',
    '<b>Windows:</b> Settings › System › Notifications › bật <b>Google Chrome</b> / <b>ETEKSOFTS</b>, tắt <b>Do not disturb</b> (Không làm phiền).',
    two('Cài đặt thông báo macOS', '07-mac', 'Cài đặt thông báo Windows', '07-win'),
) + '</section>')

parts.append('<section><h2>PHẦN 3: NHẬN VÀ XỬ LÝ THÔNG BÁO</h2>' + steps(
    'Để cửa sổ ứng dụng mở (thu nhỏ được, không đóng hẳn). Khi có tin nhắn mới lúc đang làm ở ứng dụng khác, thông báo hiện ở góc màn hình.',
    'Bấm <b>Trả lời</b> để mở đúng hội thoại, con trỏ đặt sẵn ở ô soạn tin.',
    'Hoặc bấm <b>Đã đọc</b> để đánh dấu đã đọc, không mở cửa sổ.',
    'Hoặc bấm vào thông báo để mở đúng hội thoại.',
    two('Thông báo tin nhắn trên macOS', '05-mac', 'Thông báo tin nhắn trên Windows', '05-win'),
    'Xem số hội thoại chưa đọc trên biểu tượng ứng dụng ở Dock / thanh tác vụ.',
    two('Số chưa đọc trên Dock', '06-mac', 'Số chưa đọc trên thanh tác vụ', '06-win'),
) + '</section>')

parts.append('<section><h2>PHẦN 4: TỰ KHỞI ĐỘNG CÙNG MÁY TÍNH</h2>' + steps(
    'Trong cửa sổ ứng dụng, bấm <b>⋮</b> ở góc trên phải › <b>Cài đặt ứng dụng</b> (App settings).',
    fig('Menu của ứng dụng', key='09-mac', width='60%'),
    'Bật <b>Khởi động ứng dụng khi bạn đăng nhập</b> (Start app when you sign in).',
    fig('Cài đặt ứng dụng', key='10-mac', width='78%'),
    '<b>macOS</b> (nếu không thấy mục trên): chuột phải biểu tượng trên Dock › <b>Tuỳ chọn</b> › <b>Mở khi đăng nhập</b> (Open at Login).',
    '<b>Windows</b> (nếu không thấy mục trên): bấm Win + R, gõ <b>shell:startup</b>, Enter, kéo shortcut ETEKSOFTS vào thư mục vừa mở.',
    two('Mở khi đăng nhập trên macOS', '08-mac', 'Thư mục khởi động trên Windows', '08-win'),
) + '</section>')

parts.append('<section><h2>PHẦN 5: GỠ ỨNG DỤNG</h2>' + steps(
    'Trong cửa sổ ứng dụng, bấm <b>⋮</b> ở góc trên phải › <b>Gỡ cài đặt ETEKSOFTS</b> (Uninstall).',
    'Hoặc mở Chrome, gõ chrome://apps, chuột phải biểu tượng › <b>Xoá khỏi Chrome</b>.',
    'Bấm <b>Gỡ cài đặt</b> để xác nhận. KHÔNG tích ô "Xoá cả dữ liệu khỏi Chrome" (tích vào sẽ bị đăng xuất HRM trên trình duyệt).',
    fig('Hộp xác nhận gỡ ứng dụng', key='11-mac', width='60%'),
) + '</section>')

CSS = '''
@page { size: A4; margin: 16mm 15mm 16mm 15mm; }
body { font-family: "Times New Roman", serif; font-size: 12.5pt; color: #1f2937; line-height: 1.45; }
section { page-break-before: always; }
section.cover { page-break-before: auto; text-align: center; padding-top: 50mm; }
.cover .logo img { width: 42mm; height: 42mm; }
.title { font-size: 26pt; color: #0b3a8a; margin: 14mm 0 4mm; letter-spacing: 1px; }
.sub-title { font-size: 17pt; font-weight: bold; color: #1f2937; }
.meta { margin-top: 30mm; color: #6b7280; font-size: 12pt; }
h2 { font-size: 15pt; color: #0b3a8a; border-bottom: 2px solid #0b3a8a; padding-bottom: 2mm; margin: 0 0 4mm; }
h3 { font-size: 13pt; margin: 5mm 0 2mm; }
table { border-collapse: collapse; width: 100%; font-size: 11.5pt; }
th, td { border: 1px solid #9ca3af; padding: 4px 7px; vertical-align: top; text-align: left; }
th { background: #dbe7f6; }
ul.steps { list-style: none; padding: 0; margin: 0; }
ul.steps li { margin: 2.2mm 0; }
ul.steps li.sub { margin-left: 14mm; }
ul.steps li.figli { margin: 3mm 0; }
.bn { font-weight: bold; }
img.btn { height: 0.24in; vertical-align: middle; margin: 0 2px; border-radius: 3px; }
figure { margin: 0; text-align: center; page-break-inside: avoid; }
img.shot { max-width: 100%; border: 1px solid #d1d5db; border-radius: 4px; }
figcaption { font-style: italic; color: #374151; font-size: 11pt; margin-top: 1.5mm; }
.ph { border: 2px dashed #9ca3af; color: #6b7280; height: 45mm; display: flex; align-items: center; justify-content: center; border-radius: 6px; background: #f9fafb; }
.two { display: flex; gap: 6mm; page-break-inside: avoid; }
.two > div { flex: 1; }
.os { font-weight: bold; font-size: 11pt; color: #0b3a8a; margin-bottom: 1mm; }
'''

doc = f'<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>HDSD cài ứng dụng ETEKSOFTS</title><style>{CSS}{hdsd_mocks.CSS}</style></head><body>{"".join(parts)}</body></html>'
with open(OUT_HTML, 'w') as f:
    f.write(doc)
subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--no-pdf-header-footer',
                f'--print-to-pdf={OUT_PDF}', 'file://' + OUT_HTML], check=True,
               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print('PDF:', OUT_PDF)
print('Số hình:', fig_no, '· minh hoạ:', len(mocked), '· chờ ảnh:', len(missing), missing)
