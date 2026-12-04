#!/usr/bin/env python3
"""Ghép mockup "Tab Biên bản gộp (Nhập tay / Dùng AI)" từ DOM + CSS chép từ app thật (local :3000, 01/12/2026)."""
import json
import os
import re

S = os.path.dirname(os.path.abspath(__file__))
OUT = '/Users/dnsnamdang/Documents/DNSMEDIA/websites/ERP-HRM/HRM/.plans/meeting-bien-ban-tu-dong/mockup-gop-bien-ban.html'


def balanced_div(html, start):
    """Từ thẻ <div bắt đầu ở start, trả đúng phần tử đó (đếm cân <div>/</div>)."""
    depth, i = 0, start
    for m in re.finditer(r'<div\b|</div>', html[start:]):
        depth += 1 if m.group(0) != '</div>' else -1
        if depth == 0:
            return html[start:start + m.end()]
    raise ValueError('không cân thẻ')


def div_balance(html):
    return len(re.findall(r'<div\b', html)) - len(re.findall(r'</div>', html))


css = open(os.path.join(S, 'app.css')).read()
dom = open(os.path.join(S, 'mockup-bienban.dom.html')).read()
cfg = open(os.path.join(S, 'mockup-print-config.dom.html')).read()


def tagstart(i):
    return dom.rfind('<div', 0, i)


secs, pos = [], 0
while True:
    k = dom.find('class="card v2-form-section mr-sec"', pos)
    if k < 0:
        break
    secs.append(tagstart(k))
    pos = k + 10
tabs = dom[tagstart(dom.index('class="tabs-nav"')):tagstart(dom.index('class="space-stack tab-panel"'))]
sec1 = dom[secs[0]:secs[1]]
sec4 = dom[secs[1]:secs[2]]
footer = dom[tagstart(dom.index('class="footer"')):dom.rfind('</div>')]

# Thanh tab: bỏ tab "AI tạo biên bản" (gộp vào Biên bản)
tabs = re.sub(r'<button[^>]*tab-btn-root[^>]*>(?:(?!</button>).)*AI tạo biên bản(?:(?!</button>).)*</button>', '', tabs, flags=re.S)

# Khối Tài liệu đính kèm + dòng tiêu đề bảng Ghi nhận (giữ nguyên từ app) — cắt theo cân thẻ
_a = sec4.index('class="ri-folder-upload-line')
att = balanced_div(sec4, sec4.rfind('<div data-v-0f894101=""><div data-v-0f894101="" class="d-flex', 0, _a))
_h = sec4.index('class="row header-row px-1"')
REPORT_HEADER_ROW = balanced_div(sec4, sec4.rfind('<div', 0, _h))
REPORT_HEAD = '<div data-v-0f894101="" class="tbl-bordered">' + REPORT_HEADER_ROW  # đóng ở report_block

R = 'data-v-0f894101=""'   # scoped MeetingReport
SEG = 'data-v-15c309cc=""'  # scoped V2BaseSegmented
AI = 'data-v-cdf1014c=""'   # scoped MeetingAiMinutes


def btn(label, icon, kind='secondary', extra='', cls='mr-2 mb-2', attrs=''):
    return (f'<button type="button" class="{cls} v2-btn v2-btn--sm v2-btn--{kind} v2-btn--{kind}-info{extra} v2-btn--prefix-sm" {attrs}>'
            f'<div class="v2-btn__prefix--sm"><i class="{icon} mr-1"></i></div> {label} </button>')


def seg(mode_id):
    return (f'<div {SEG} class="v2-seg v2-seg--sm mk-seg" data-mk-seg>'
            f'<span {SEG} class="v2-seg__hover"></span><span {SEG} class="v2-seg__thumb"></span>'
            f'<button {SEG} type="button" class="v2-seg__opt" data-mode="manual"><i {SEG} class="v2-seg__icon ri-edit-2-line"></i><span {SEG}>Nhập tay</span></button>'
            f'<button {SEG} type="button" class="v2-seg__opt" data-mode="ai"><i {SEG} class="v2-seg__icon ri-sparkling-line"></i><span {SEG}>Dùng AI</span></button>'
            '</div>')


ROWS = [
    ('Báo cáo hàng có thể bán: "hàng đang xuất" tính cả YCXH đã Ban Giám đốc duyệt', 'Sửa điều kiện nhặt phiếu theo 2 bước duyệt', 'Anh Phong', 'Chị Thúy', '05/12/2026', '00:00:58'),
    ('Thêm tab Phê duyệt vào "Công việc của tôi", hiện tổng số phiếu cần duyệt', 'Giữ link Trung tâm phê duyệt riêng', 'Anh Phong', 'Anh Nam', '10/12/2026', '00:09:45'),
    ('Định nghĩa Vấn đề / Nhiệm vụ trên 2 tab của nhóm làm việc', '', 'Anh Phong', 'Anh Cường', '08/12/2026', '00:18:19'),
]


def report_rows(ai):
    out = []
    for i, (c, s, p, e, d, ts) in enumerate(ROWS, 1):
        tag = (f'<span class="mk-ai-tag" title="AI điền từ ghi âm — mốc {ts}"><i class="ri-sparkling-line"></i>AI</span>'
               f'<div class="mk-ts"><i class="ri-time-line"></i>{ts}</div>') if ai else ''
        out.append(
            f'<div {R} class="row px-1 mk-row">'
            f'<div {R} class="col-1 text-center">{i}{tag}</div>'
            f'<div {R} class="col-2">{c}</div><div {R} class="col-2">{s}</div>'
            f'<div {R} class="col-2">{p}</div><div {R} class="col-2">{e}</div><div {R} class="col-2">{d}</div>'
            f'<div {R} class="col-1 text-center"><a href="javascript:void(0)" class="mk-link">Giao nhiệm vụ</a></div></div>')
    return ''.join(out)


SURVEY = f'''
<div {R}>
  <div {R} class="d-flex justify-content-between align-items-center mb-3"><div {R} class="sec-title"><i {R} class="ri-survey-line text-brand mr-1"></i>1/ Khảo sát nhu cầu khách hàng <span class="mk-keep">giữ nguyên như hiện tại · dùng chung 2 chế độ</span></div></div>
  <div class="mk-survey">
    <div>1.1 Nhu cầu đầu tư trong thời gian tới: <b>Có</b></div>
    <div>1.2 Lĩnh vực và nhóm ngành quan tâm: Đang chọn 2 lĩnh vực · 3 nhóm ngành</div>
    <div>1.3 Mức đầu tư và thời gian dự kiến triển khai: <span class="mk-muted">(bảng như hiện tại)</span></div>
    <div>1.4 Nhu cầu dịch vụ sửa chữa, bảo dưỡng/bảo trì: <b>Không</b></div>
  </div>
</div>
<div {R} class="mr-divider"></div>'''

AI_BLOCK = f'''
<div {R} class="mk-only-ai">
  <div {R} class="d-flex justify-content-between align-items-center mb-3">
    <div {R} class="sec-title"><i {R} class="ri-mic-line text-brand mr-1"></i>2/ Ghi âm & AI soạn biên bản</div>
  </div>
  <p {AI} class="mai-note"><i {AI} class="ri-information-line"></i> Thông báo cho người tham gia trước khi ghi âm. File ghi âm và bản chữ chỉ người tạo / chủ trì xem được.</p>
  <div class="mk-state-empty">
    {btn('Ghi âm', 'ri-mic-line', 'primary')}{btn('Tải file ghi âm lên', 'ri-upload-2-line', 'secondary', cls='mb-2')}
  </div>
  <div class="mk-state-done">
    <div {AI} class="mai-current" style="border-top:0;margin-top:0;padding-top:0">
      <div {AI} class="mai-current__row"><span class="v2-badge v2-badge--muted v2-badge--xs" style="background-color: rgba(22, 163, 74, 0.1); color: rgb(22, 163, 74); border: 1px solid rgba(22, 163, 74, 0.2);">Đã có bản chữ</span>
        <span {AI} class="mai-current__info">test 4.webm · 30:30 · 5 người nói · xong lúc 10:11 01/12/2026</span></div>
      <div class="mt-2">{btn('Xem bản chữ & người nói', 'ri-file-text-line')}{btn('Tải file ghi âm', 'ri-download-line')}{btn('Ghi âm lại', 'ri-mic-line', 'tertiary', cls='mb-2')}</div>
    </div>
    <div class="mai-tabs mt-2">
      <button type="button" class="mai-tab mai-c-blue is-active"><i class="ri-file-list-3-line"></i>Nội dung chi tiết<span class="mai-tab__dot is-done"></span></button>
      <button type="button" class="mai-tab mai-c-violet"><i class="ri-quill-pen-line"></i>Tóm tắt<span class="mai-tab__dot is-done"></span></button>
    </div>
    <div class="mai-docbox mai-c-blue">
      <div class="mai-docbar"><div class="mai-docbar__t"><i class="ri-file-list-3-line"></i>Nội dung chi tiết <span class="mai-docbar__m">· bản 3 · 10:14 01/12/2026</span></div>
        <div class="mai-docbar__acts">{btn('Sửa', 'ri-edit-line', 'tertiary', cls='mr-1')}{btn('Lịch sử (3)', 'ri-history-line', 'tertiary', cls='mr-1')}{btn('Tạo lại', 'ri-refresh-line', 'tertiary', cls='')}</div></div>
      <div class="mai-doc" style="max-height:220px">
        <div class="mai-h">Điều kiện nhặt yêu cầu xuất hàng (từ 00:00:00)</div>
        <ul class="mai-ul"><li>Hàng đang xuất tính cả phiếu đã kế toán duyệt và đã Ban Giám đốc duyệt <span class="mai-ts"><i class="ri-time-line"></i>00:00:58</span></li>
        <li><b>Còn mở:</b> loại yêu cầu nào bắt buộc qua Ban Giám đốc duyệt <span class="mai-ts"><i class="ri-time-line"></i>00:01:10</span></li></ul>
        <div class="mai-h">Trung tâm phê duyệt (từ 00:08:07)</div>
        <ul class="mai-ul"><li><b>Chốt:</b> thêm tab Phê duyệt vào "Công việc của tôi" <span class="mai-ts"><i class="ri-time-line"></i>00:09:45</span></li></ul>
      </div>
    </div>
    <div class="mk-push">
      <div><b>Đưa vào biên bản</b> — AI điền bảng <i>Ghi nhận nội dung meeting</i> (việc + người + hạn) và ô <i>Kết luận</i> bên dưới. Bạn sửa tiếp trên form như nhập tay.</div>
      {btn('Đưa vào biên bản', 'ri-arrow-down-line', 'primary', cls='mb-0')}
    </div>
  </div>
</div>
<div {R} class="mr-divider mk-only-ai"></div>'''


def report_block(num, ai):
    acts = btn('Thêm dòng', 'ri-add-line', cls='mb-0 mr-1') + btn('Xóa hết', 'ri-delete-bin-line', cls='mb-0')
    note = '<span class="mk-keep">AI điền sẵn — sửa / xoá / thêm như nhập tay</span>' if ai else ''
    return (f'<div {R}><div {R} class="d-flex justify-content-between align-items-center mb-3">'
            f'<div {R} class="sec-title"><i {R} class="ri-file-list-2-line text-brand mr-1"></i>{num}/ Ghi nhận nội dung meeting {note}</div>'
            f'<div {R} class="d-flex align-items-center">{acts}</div></div>'
            f'{REPORT_HEAD}{report_rows(ai)}</div></div>'  # đóng tbl-bordered + khối
            f'<div {R} class="mr-divider"></div>')


def iv_section(ai):
    att_n = '4' if ai else '3'
    att_html = re.sub(r'2/ Tài liệu đính kèm', f'{att_n}/ Tài liệu đính kèm', att)
    return (f'<div {R} class="card v2-form-section mr-sec"><div class="card-header section-header py-2 d-flex align-items-center justify-content-between">'
            f'<h6 class="mb-0 font-weight-bold"><i {R} class="ri-discuss-line mr-ico"></i>IV/ Nội dung meeting</h6>'
            f'<div class="d-flex align-items-center mk-mode"><span class="mk-mode__lb">Cách lập biên bản</span>{seg("iv")}</div></div>'
            f'<div class="card-body">{SURVEY}{AI_BLOCK if ai else ""}{report_block("3" if ai else "2", ai)}{att_html}</div></div>')


def v_section(ai):
    act = btn('Lấy kết luận AI', 'ri-sparkling-line', cls='mb-0') if ai else ''
    body = ('<p><b>Đã thống nhất</b></p><ul><li>Thêm tab Phê duyệt vào "Công việc của tôi", vẫn giữ link riêng (00:09:45)</li>'
            '<li>Số giờ được giao không bắt buộc, kèm chú thích ý nghĩa (00:20:39)</li></ul>'
            '<p><b>Vấn đề còn mở</b></p><ul><li>Cơ chế đổi người thực hiện nhiệm vụ (00:23:04)</li><li>Quy ước mã phòng kèm mã công ty (00:28:34)</li></ul>')
    return (f'<div {R} class="card v2-form-section mr-sec"><div class="card-header section-header py-2 d-flex align-items-center justify-content-between">'
            f'<h6 class="mb-0 font-weight-bold"><i {R} class="ri-file-text-line mr-ico"></i>V/ Kết luận <span class="required">*</span></h6>'
            f'<div class="d-flex align-items-center">{act}</div></div>'
            f'<div class="card-body"><div class="mk-editor"><div class="mk-editor__bar">B&nbsp; I&nbsp; U&nbsp; • 1. &nbsp;…</div><div class="mk-editor__body">{body}</div></div></div></div>')


# Popup Cấu hình in: thêm 3 mục AI sau "Biên bản cuộc họp" (chỉ hiện ở chế độ Dùng AI)
extra = ''.join(
    f'<div class="mb-1 custom-control custom-checkbox mk-only-ai"><input type="checkbox" class="custom-control-input" id="mk-p{i}" {"checked" if ck else ""}>'
    f'<label class="custom-control-label" for="mk-p{i}">{lb} <span class="mk-ai-tag"><i class="ri-sparkling-line"></i>AI</span></label></div>'
    for i, (lb, ck) in enumerate([('Nội dung chi tiết', True), ('Tóm tắt', False), ('Bản chữ cuộc họp có người nói (phụ lục)', False)]))
cfg2 = cfg.replace('style="display: block;"', 'style="display: block;" data-mk-modal')
k = cfg2.index('Biên bản cuộc họp')
k = cfg2.index('</div>', k) + 6
cfg2 = cfg2[:k] + extra + cfg2[k:]
cfg2 = re.sub(r'(<input[^>]*type="checkbox"[^>]*value="(?:info|attendees|report|conclusion)")', r'\1 checked', cfg2)

PANEL = {
    'manual': f'<div class="space-stack tab-panel" data-v-6bf80c5e="">{sec1}{iv_section(False)}{v_section(False)}</div>',
    'ai': f'<div class="space-stack tab-panel" data-v-6bf80c5e="">{sec1}{iv_section(True)}{v_section(True)}</div>',
}

NOTES = '''
<b>Đã chốt 01/12/2026</b> — Hướng A "AI điền vào biên bản chuẩn":
<ol>
<li>Chỉ còn 1 tab <b>Biên bản</b>; tab "AI tạo biên bản" bỏ. Nút gạt <b>Nhập tay / Dùng AI</b> ở đầu khối IV, lưu theo từng cuộc họp, mặc định <b>Nhập tay</b> (user chốt, 01/12).</li>
<li>Dùng chung 2 chế độ: I–III Thông tin chung · Khảo sát nhu cầu KH · bảng Ghi nhận nội dung · Tài liệu đính kèm · V/ Kết luận · In / Xuất Excel.</li>
<li>Dùng AI: thêm khối "Ghi âm & AI soạn biên bản" (bản chữ, người nói, Nội dung chi tiết, Tóm tắt). Nút <b>Đưa vào biên bản</b> điền bảng Ghi nhận (dòng gắn nhãn AI + mốc giờ) và ô Kết luận; người dùng sửa tiếp như nhập tay. "Gợi ý nhiệm vụ" cũ gộp vào bảng Ghi nhận (giao nhiệm vụ từ cột Hành động như hiện tại).</li>
<li>Đổi chế độ khi đã có dữ liệu: <b>giữ dữ liệu cả 2</b>, chỉ hiện chế độ đang chọn (user chốt 2a, 01/12).</li>
<li>Phần AI (ghi âm, bản chữ) chỉ người tạo / chủ trì xem (user chốt 3a, 01/12). Người khác thấy biên bản đã đưa vào.</li>
<li>In / Xuất Excel: giữ nguyên các phần cũ; chế độ Dùng AI thêm 3 mục tuỳ chọn có nhãn AI.</li>
</ol>'''

MK_CSS = '''
body{margin:0;background:#f5f6f8}
.mk-bar{position:sticky;top:0;z-index:2000;background:#0f172a;color:#e2e8f0;padding:8px 16px;display:flex;gap:8px;align-items:center;flex-wrap:wrap;font:13px Roboto,sans-serif}
.mk-bar b{color:#fff;margin-right:6px}.mk-bar button{border:1px solid #334155;background:#1e293b;color:#e2e8f0;border-radius:6px;padding:4px 10px;cursor:pointer;font:inherit}
.mk-bar button.on{background:#1abc9c;border-color:#1abc9c;color:#fff}
.mk-wrap{max-width:1280px;margin:0 auto;padding:8px}
.mk-notes{background:#fff;border:1px solid #e5e7eb;border-radius:6px;padding:10px 14px;margin:8px 0;font:13px/1.55 Roboto,sans-serif;color:#374151}
.mk-notes ol{margin:4px 0 0 18px;padding:0}
.mk-mode{gap:8px}.mk-mode__lb{font-size:12px;color:#6b7280}
.mk-keep{margin-left:8px;font-size:12px;font-weight:400;color:#6b7280}
.mk-muted{color:#6b7280}
.mk-survey{font-size:13px;color:#374151;line-height:1.9;padding:0 4px}
.mk-ai-tag{display:inline-flex;align-items:center;gap:2px;margin-left:4px;padding:0 5px;border-radius:999px;font-size:10.5px;font-weight:600;color:#7c3aed;background:#f5f3ff;border:1px solid #ddd6fe;vertical-align:middle}
.mk-ts{font-size:11px;color:#6b7280;margin-top:2px}.mk-ts i{margin-right:2px}
.mk-link{color:#0a99a7}
.mk-push{display:flex;gap:12px;align-items:center;justify-content:space-between;margin-top:12px;padding:10px 12px;border:1px dashed #99f6e4;border-radius:8px;background:#f0fdfa;font-size:13px;color:#134e4a}
.mk-editor{border:1px solid #dcdfe6;border-radius:6px}.mk-editor__bar{padding:6px 10px;border-bottom:1px solid #eef0f3;background:#f8fafc;color:#6b7280;font-size:12px}
.mk-editor__body{padding:10px 14px;font-size:13px;color:#374151;min-height:120px}.mk-editor__body ul{margin:0 0 8px 18px;padding:0}.mk-editor__body p{margin:0 0 4px}
.mk-modal-bg{position:fixed;inset:0;background:rgba(0,0,0,.5);z-index:1040}
[data-mk-hide]{display:none!important}
.mk-wrap .footer{position:static!important;left:auto!important;right:auto!important;width:auto!important;box-shadow:none!important;border-top:1px solid #e5e7eb;margin-top:8px}
'''

JS = '''
const st={mode:'manual',ai:'done',print:false};
function render(){
  document.getElementById('panel-manual').style.display=st.mode==='manual'?'':'none';
  document.getElementById('panel-ai').style.display=st.mode==='ai'?'':'none';
  document.querySelectorAll('.mk-state-empty').forEach(e=>e.style.display=st.ai==='empty'?'':'none');
  document.querySelectorAll('.mk-state-done').forEach(e=>e.style.display=st.ai==='done'?'':'none');
  document.querySelectorAll('[data-mk-modal] .mk-only-ai').forEach(e=>e.style.display=st.mode==='ai'?'':'none');
  document.getElementById('mk-print').style.display=st.print?'':'none';
  document.querySelectorAll('.mk-bar [data-st]').forEach(b=>{const [k,v]=b.dataset.st.split('=');b.classList.toggle('on',String(st[k])===v)});
  document.querySelectorAll('[data-mk-seg]').forEach(seg=>{
    seg.querySelectorAll('.v2-seg__opt').forEach(o=>o.classList.toggle('is-on',o.dataset.mode===st.mode));
    const on=seg.querySelector('.v2-seg__opt.is-on'),th=seg.querySelector('.v2-seg__thumb');
    if(on&&on.offsetWidth){th.style.width=on.offsetWidth+'px';th.style.transform='translateX('+on.offsetLeft+'px)'}
  });
}
document.addEventListener('click',e=>{
  const b=e.target.closest('[data-st]');if(b){const [k,v]=b.dataset.st.split('=');st[k]=v==='true'?true:v==='false'?false:v;render();return}
  const o=e.target.closest('.v2-seg__opt');if(o){st.mode=o.dataset.mode;render();return}
  if(e.target.closest('.mr-sec button')&&/^\\s*In\\s*$/.test(e.target.closest('button').textContent)){st.print=true;render();return}
  if(e.target.closest('[data-mk-modal] .close, [data-mk-modal] .btn-outline-secondary')){st.print=false;render()}
});
window.addEventListener('load',render);
'''

html = f'''<!doctype html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Biên bản meeting gộp</title>
<!--
Mockup tab "Biên bản" gộp Nhập tay / Dùng AI — .plans/meeting-bien-ban-tu-dong (01/12/2026).
Style: CSS + DOM chép NGUYÊN từ app thật (local :3000, meeting 3076) — thanh tab, khối I–III, bảng Ghi nhận, Tài liệu,
nút, nút gạt V2BaseSegmented, khối AI (mai-*), popup Cấu hình in. Phần mới viết bằng đúng class + scoped attribute
của component gốc. Khảo sát nhu cầu KH vẽ rút gọn (giữ nguyên như hiện tại). Ô Kết luận vẽ giả CKEditor.
-->
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/remixicon@4.3.0/fonts/remixicon.css">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Roboto:wght@400;500;600;700&display=swap">
<style>{css}</style>
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/5.15.4/css/all.min.css">
<style>{MK_CSS}</style></head>
<body>
<div class="mk-bar"><b>MOCKUP</b>
<button data-st="mode=manual">Chế độ Nhập tay</button>
<button data-st="mode=ai">Chế độ Dùng AI</button>
<span style="opacity:.5">|</span>
<button data-st="ai=empty">AI: chưa ghi âm</button>
<button data-st="ai=done">AI: đã có kết quả</button>
<span style="opacity:.5">|</span>
<button data-st="print=true">Popup Cấu hình in</button>
</div>
<div class="mk-wrap">
<div class="mk-notes">{NOTES}</div>
<div data-v-6bf80c5e="" class="card p-1">
{tabs}
<div id="panel-manual">{PANEL['manual']}</div>
<div id="panel-ai" style="display:none">{PANEL['ai']}</div>
{footer}</div>
</div>
<div id="mk-print" style="display:none"><div class="mk-modal-bg"></div>{cfg2}</div>
<script>{JS}</script>
</body></html>'''
for name, part in [('sec1', sec1), ('att', att), ('ivM', iv_section(False)), ('ivA', iv_section(True)), ('vM', v_section(False)),
                   ('vA', v_section(True)), ('tabs', tabs), ('footer', footer)]:
    assert div_balance(part) == 0, (name, div_balance(part))
body = html[html.index('<body>'):]
assert div_balance(body) == 0, ('body', div_balance(body))
open(OUT, 'w').write(html)
print('ghi', OUT, len(html))
