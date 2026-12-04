#!/usr/bin/env python3
"""Mockup ĐẦY ĐỦ tab Biên bản gộp (Nhập tay / Dùng AI) — luồng 7 bước. DOM + CSS chép từ app thật (local :3000)."""
import html as H
import os
import re

S = os.path.dirname(os.path.abspath(__file__))
OUT = '/Users/dnsnamdang/Documents/DNSMEDIA/websites/ERP-HRM/HRM/.plans/meeting-bien-ban-tu-dong/mockup-gop-bien-ban.html'


def balanced_div(src, start):
    depth = 0
    for m in re.finditer(r'<div\b|</div>', src[start:]):
        depth += 1 if m.group(0) != '</div>' else -1
        if depth == 0:
            return src[start:start + m.end()]
    raise ValueError('không cân thẻ')


def div_balance(x):
    return len(re.findall(r'<div\b', x)) - len(re.findall(r'</div>', x))


css = open(os.path.join(S, 'app.css')).read()
dom = open(os.path.join(S, 'mockup-bienban.dom.html')).read()
cfg = open(os.path.join(S, 'mockup-print-config.dom.html')).read()
rows_edit = open(os.path.join(S, 'rows-edit.dom.html')).read()

secs, pos = [], 0
while True:
    k = dom.find('class="card v2-form-section mr-sec"', pos)
    if k < 0:
        break
    secs.append(dom.rfind('<div', 0, k))
    pos = k + 10
tabs = balanced_div(dom, dom.rfind('<div', 0, dom.index('class="tabs-nav"')))
tabs = re.sub(r'<button[^>]*tab-btn-root[^>]*>(?:(?!</button>).)*AI tạo biên bản(?:(?!</button>).)*</button>', '', tabs, flags=re.S)
sec1 = balanced_div(dom, secs[0])
sec4 = balanced_div(dom, secs[1])
footer = balanced_div(dom, dom.rfind('<div', 0, dom.index('class="footer"')))
_a = sec4.index('class="ri-folder-upload-line')
att = balanced_div(sec4, sec4.rfind('<div data-v-0f894101=""><div data-v-0f894101="" class="d-flex', 0, _a))
HEAD_SHOW = balanced_div(sec4, sec4.rfind('<div', 0, sec4.index('class="row header-row px-1"')))
HEAD_EDIT = balanced_div(rows_edit, rows_edit.rfind('<div', 0, rows_edit.index('class="row header-row px-1"')))
_r = [m.start() for m in re.finditer(r'<div data-v-0f894101="" class="row g-2', rows_edit)]
ROW_PLAIN = balanced_div(rows_edit, _r[0])   # dòng chỉ ghi nhận
ROW_ASSIGN = balanced_div(rows_edit, _r[1])  # dòng đã tick "Giao người xử lý"

R = 'data-v-0f894101=""'
SEG = 'data-v-15c309cc=""'
AI = 'data-v-cdf1014c=""'
PK = 'data-v-41d53814=""'  # scoped V2BasePickerField (đo trong form meeting)
QA = 'data-v-6e1212ee=""'  # scoped V2BaseQuickAddButton


def esc(x):
    return H.escape(x or '')


def btn(label, icon, kind='secondary', cls='mr-2 mb-2', attrs='', status='info'):
    return (f'<button type="button" class="{cls} v2-btn v2-btn--sm v2-btn--{kind} v2-btn--{kind}-{status} v2-btn--prefix-sm" {attrs}>'
            f'<div class="v2-btn__prefix--sm"><i class="{icon} mr-1"></i></div> {label} </button>')


def ai_tag(ts):
    return (f'<span class="mk-ai-tag" title="AI điền từ ghi âm — căn cứ mốc {ts}"><i class="ri-sparkling-line"></i>AI</span>'
            f'<div class="mk-ts"><i class="ri-time-line"></i>{ts}</div>')


# ---- Dữ liệu mẫu: "Ghi nhận nội dung" AI soạn từ cuộc họp test 4 (dev, 01/12/2026) ----
# (nội dung, phương án, giao?, người đề xuất, người thực hiện[], hạn, mốc, đã giao)
AI_ROWS = [
    ('Điều kiện tính "hàng đang xuất" trên báo cáo hàng có thể bán', 'Tính cả yêu cầu xuất hàng đã kế toán duyệt và đã Ban Giám đốc duyệt; cho xem chi tiết số lượng đang xuất',
     True, 'Anh Phong', ['Chị Thúy'], '05/12/2026', '00:02:40', 0, 2),
    ('Loại yêu cầu bắt buộc qua Ban Giám đốc duyệt (hàng mượn, vượt hạn mức)', 'Còn mở — chưa chốt danh sách', False, '', [], '', '00:01:10', 0, 1),
    ('Đưa phê duyệt vào "Công việc của tôi"', 'Chốt: thêm tab Phê duyệt hiện tổng số phiếu cần duyệt, vẫn giữ link Trung tâm phê duyệt',
     True, 'Anh Phong', ['Anh Nam'], '10/12/2026', '00:09:45', 1, 1),
    ('Định nghĩa Vấn đề / Nhiệm vụ trên 2 tab của nhóm làm việc', 'Giao Cường làm', True, '', ['Anh Cường'], '', '00:18:19', 0, 1),
    ('Gọi Zalo / điện thoại ra ngoài và lưu lịch sử chăm sóc khách hàng', 'Nghiên cứu giải pháp kỹ thuật (tổng đài, số trung kế)', True, '', [], '', '00:12:42', 0, 3),
    ('Cơ chế đổi người thực hiện nhiệm vụ', 'Còn mở — các hướng: tạo nhiệm vụ mới để giao lại / đổi kèm thông báo', False, '', [], '', '00:23:04', 0, 1),
]
MANUAL_ROWS = [  # dòng nhập tay (chế độ Nhập tay / trước khi đưa vào)
    ('Chuẩn bị tài liệu demo cho buổi sau', '', True, 'Anh Phong', ['Chị Lan'], '03/12/2026', None, 0, 1),
]
PRIO = {1: ('Bình thường', '#94A3B8'), 2: ('Cao', '#F97316'), 3: ('Khẩn cấp', '#DC2626')}


def prio_seg(sel):
    opts = ''.join(f'<button {SEG} type="button" class="v2-seg__opt{" is-on" if k == sel else ""}" style="--seg-color: {c};">'
                   f'<i {SEG} class="v2-seg__icon {"ri-check-line" if k == sel else "ri-flag-line"}"></i><span {SEG}>{lb}</span></button>'
                   for k, (lb, c) in PRIO.items())
    return f'<div class="mk-prio" title="Mức độ ưu tiên khi giao nhiệm vụ"><div {SEG} class="v2-seg v2-seg--sm tkp-prio-seg">{opts}</div></div>'


def prio_badge(sel):
    lb, c = PRIO[sel]
    return (f'<span class="v2-badge v2-badge--muted v2-badge--xs mk-prio-badge" style="color:{c};background:color-mix(in srgb,{c} 10%,#fff);'
            f'border:1px solid color-mix(in srgb,{c} 35%,#fff)"><i class="ri-flag-line"></i> {lb}</span>')


def row_edit(i, r, ai):
    content, sol, assign, prop, execs, due, ts, _, prio = r
    x = (ROW_ASSIGN if assign else ROW_PLAIN)
    x = x.replace(f'class="col-1 text-center">{1 if not assign else 2}</div>', f'class="col-1 text-center">{i}{ai_tag(ts) if ai and ts else ""}</div>', 1)
    x = re.sub(r'(placeholder="Nội dung trao đổi\.\.\."[^>]*>)</textarea>', lambda m: m.group(1) + esc(content) + '</textarea>', x, count=1)
    x = re.sub(r'(placeholder="Phương án xử lý\.\.\."[^>]*>)</textarea>', lambda m: m.group(1) + esc(sol) + '</textarea>', x, count=1)
    if assign:
        x = x.replace('class="custom-control-input" value="true"', 'class="custom-control-input" value="true" checked', 1)
        _k = x.rfind('<div', 0, x.index('report-assignee-toggle'))
        _k += len(balanced_div(x, _k))  # ngay sau khung ô tick, vẫn trong cột Nội dung
        x = x[:_k] + prio_seg(prio) + x[_k:]
        if prop:
            x = x.replace(f'<span {PK} class="csp-placeholder">Chọn người đề xuất</span>', f'<span {PK} class="csp-text">{esc(prop)}</span>', 1)
        chips = ''.join(f'<span {PK} class="csp-chip"><span {PK} class="csp-chip-text">{esc(e)}</span><i {PK} class="ri-close-line csp-chip-x"></i></span>' for e in execs)
        if chips:
            x = x.replace(f'<span {PK} class="csp-placeholder">Chọn người thực hiện</span>', chips, 1)
        if due:
            x = x.replace('placeholder="Chọn ngày..." class="mx-input"', f'placeholder="Chọn ngày..." class="mx-input" value="{due}"', 1)
    return f'<div class="mk-row-wrap">{x}</div>'


def row_show(i, r, ai):
    content, sol, assign, prop, execs, due, ts, given, prio = r
    tag = ai_tag(ts) if ai and ts else ''
    ta = lambda v: f'<textarea {R} rows="2" class="form-control v2-textarea v2-textarea--sm" disabled>{esc(v)}</textarea>'
    pick = lambda inner: f'<div {PK} class="csp-control is-disabled"><div {PK} class="csp-chips">{inner}</div></div>'
    if assign:
        mid = (f'<div {R} class="col-2">{pick(f"<span {PK} class=csp-text>{esc(prop)}</span>" if prop else f"<span {PK} class=csp-placeholder>—</span>")}</div>'
               f'<div {R} class="col-2">{pick("".join(f"<span {PK} class=csp-chip><span {PK} class=csp-chip-text>{esc(e)}</span></span>" for e in execs) or f"<span {PK} class=csp-placeholder>Chưa chọn</span>")}</div>'
               f'<div {R} class="col-2"><input class="form-control v2-input v2-input--sm" disabled value="{due}" placeholder="Chưa có hạn"></div>')
        ready = bool(execs) and bool(due)
        act = (f'<div class="assigned-badge" {R}>Đã giao {given} nhiệm vụ</div>' if given else
               (f'<button {QA} type="button" class="v2-quick-add" title="Giao nhiệm vụ"><i {QA} class="ri-user-shared-line"></i><span {QA}>Giao</span></button>'
                + ('' if ready else '<div class="mk-miss">thiếu ' + ' · '.join(x for x, ok in (('người thực hiện', execs), ('hạn', due)) if not ok) + '</div>')))
    else:
        mid = f'<div {R} class="col-6"></div>'
        act = ''
    return (f'<div {R} class="row g-2 align-items-center mb-2"><div {R} class="col-1 text-center">{i}{tag}</div>'
            f'<div {R} class="col-2">{ta(content)}{prio_badge(prio) if assign else ""}</div><div {R} class="col-2">{ta(sol)}</div>{mid}'
            f'<div {R} class="col-1 text-center">{act}</div></div>')


def seg(mode):
    o = lambda m, ic, lb: (f'<button {SEG} type="button" class="v2-seg__opt{" is-on" if m == mode else ""}" data-mode="{m}">'
                           f'<i {SEG} class="v2-seg__icon {ic}"></i><span {SEG}>{lb}</span></button>')
    return (f'<div {SEG} class="v2-seg v2-seg--sm" data-mk-seg><span {SEG} class="v2-seg__hover"></span><span {SEG} class="v2-seg__thumb"></span>'
            + o('manual', 'ri-edit-2-line', 'Nhập tay') + o('ai', 'ri-sparkling-line', 'Dùng AI') + '</div>')


SURVEY = f'''<div {R}><div {R} class="d-flex justify-content-between align-items-center mb-3"><div {R} class="sec-title"><i {R} class="ri-survey-line text-brand mr-1"></i>1/ Khảo sát nhu cầu khách hàng <span class="mk-keep">giữ nguyên như hiện tại · dùng chung 2 chế độ</span></div></div>
<div class="mk-survey"><div>1.1 Nhu cầu đầu tư trong thời gian tới: <b>Có</b></div><div>1.2 Lĩnh vực và nhóm ngành quan tâm: Đang chọn 2 lĩnh vực · 3 nhóm ngành</div>
<div>1.3 Mức đầu tư và thời gian dự kiến triển khai: <span class="mk-muted">(bảng như hiện tại)</span></div><div>1.4 Nhu cầu dịch vụ sửa chữa, bảo dưỡng/bảo trì: <b>Không</b></div></div></div>
<div {R} class="mr-divider"></div>'''

DOCS = {
    'detail': ('mai-c-blue', 'ri-file-list-3-line', 'Nội dung chi tiết', '''
<div class="mai-h">Điều kiện tính hàng đang xuất (từ 00:00:00)</div><ul class="mai-ul">
<li>Hàng đang xuất tính cả yêu cầu xuất hàng đã kế toán duyệt và đã Ban Giám đốc duyệt <span class="mai-ts"><i class="ri-time-line"></i>00:00:58</span></li>
<li><b>Đề xuất:</b> báo cáo hàng có thể bán cho xem chi tiết số lượng đang xuất <span class="mai-ts"><i class="ri-time-line"></i>00:02:40</span></li>
<li><b>Còn mở:</b> loại yêu cầu nào bắt buộc qua Ban Giám đốc duyệt <span class="mai-ts"><i class="ri-time-line"></i>00:01:10</span></li></ul>
<div class="mai-h">Trung tâm phê duyệt (từ 00:08:07)</div><ul class="mai-ul">
<li><b>Chốt:</b> thêm tab Phê duyệt vào "Công việc của tôi", vẫn giữ link riêng <span class="mai-ts"><i class="ri-time-line"></i>00:09:45</span></li></ul>
<div class="mai-h">Nhiệm vụ / Vấn đề trong nhóm (từ 00:17:56)</div><ul class="mai-ul">
<li><b>Giao việc:</b> Cường thêm định nghĩa Vấn đề / Nhiệm vụ lên 2 tab nhóm làm việc <span class="mai-ts"><i class="ri-time-line"></i>00:18:19</span></li>
<li><b>Chốt:</b> số giờ được giao không bắt buộc, kèm chú thích ý nghĩa <span class="mai-ts"><i class="ri-time-line"></i>00:20:39</span></li></ul>'''),
    'summary': ('mai-c-violet', 'ri-quill-pen-line', 'Tóm tắt', '''
<p class="mai-p">Cuộc họp bàn điều kiện tính "hàng đang xuất" trên báo cáo hàng có thể bán, đưa phê duyệt vào "Công việc của tôi", hướng gọi/chat chăm sóc khách hàng, quy ước nhiệm vụ – vấn đề và mã phòng.</p>
<ul class="mai-ul"><li>Hàng đang xuất tính thêm yêu cầu đã Ban Giám đốc duyệt <span class="mai-ts"><i class="ri-time-line"></i>00:00:58</span></li>
<li><b>Chốt:</b> tab Phê duyệt trong "Công việc của tôi" <span class="mai-ts"><i class="ri-time-line"></i>00:09:45</span></li>
<li>Giao nghiên cứu gọi Zalo / điện thoại qua tổng đài, lưu lịch sử chăm sóc <span class="mai-ts"><i class="ri-time-line"></i>00:12:42</span></li>
<li><b>Còn mở:</b> cơ chế đổi người thực hiện nhiệm vụ <span class="mai-ts"><i class="ri-time-line"></i>00:23:04</span></li></ul>'''),
    'conclusion': ('mai-c-green', 'ri-checkbox-circle-line', 'Kết luận', '''
<div class="mai-h2">Đã thống nhất</div><ul class="mai-ul"><li>Thêm tab Phê duyệt vào "Công việc của tôi", vẫn giữ link riêng <span class="mai-ts"><i class="ri-time-line"></i>00:09:45</span></li>
<li>Số giờ được giao không bắt buộc, kèm chú thích ý nghĩa <span class="mai-ts"><i class="ri-time-line"></i>00:20:39</span></li></ul>
<div class="mai-h2">Vấn đề còn mở</div><ul class="mai-ul"><li>Loại yêu cầu bắt buộc qua Ban Giám đốc duyệt <span class="mai-ts"><i class="ri-time-line"></i>00:01:10</span></li>
<li>Cơ chế đổi người thực hiện nhiệm vụ <span class="mai-ts"><i class="ri-time-line"></i>00:23:04</span></li><li>Quy ước mã phòng kèm mã công ty <span class="mai-ts"><i class="ri-time-line"></i>00:28:34</span></li></ul>'''),
}


def ai_block(state):
    head = (f'<div {R} class="d-flex justify-content-between align-items-center mb-3"><div {R} class="sec-title"><i {R} class="ri-mic-line text-brand mr-1"></i>2/ Ghi âm & AI soạn biên bản</div></div>'
            f'<p {AI} class="mai-note"><i {AI} class="ri-information-line"></i> Thông báo cho người tham gia trước khi ghi âm. File ghi âm và bản chữ chỉ người tạo / chủ trì xem được.</p>')
    if state == 'empty':
        body = (btn('Ghi âm', 'ri-mic-line', 'primary') + btn('Tải file ghi âm lên', 'ri-upload-2-line', cls='mb-2')
                + '<div class="mk-hint">Họp xong: ghi âm hoặc tải file lên → máy chuyển chữ + tách người nói (≈ 1,3 lần thời lượng họp) → AI soạn Nội dung chi tiết, Tóm tắt, Kết luận và các dòng Ghi nhận.</div>')
    else:
        pills = ''.join(f'<button type="button" class="mai-tab {c}{" is-active" if k == "detail" else ""}" data-mk-doc="{k}"><i class="{ic}"></i>{lb}<span class="mai-tab__dot is-done"></span></button>'
                        for k, (c, ic, lb, _) in DOCS.items())
        docs = ''.join(f'<div class="mai-docbox {c}" data-mk-docbox="{k}" style="{"" if k == "detail" else "display:none"}">'
                       f'<div class="mai-docbar"><div class="mai-docbar__t"><i class="{ic}"></i>{lb} <span class="mai-docbar__m">· AI soạn 10:14 01/12/2026</span></div>'
                       f'<div class="mai-docbar__acts">{btn("Sửa", "ri-edit-line", "tertiary", cls="mr-1")}{btn("Lịch sử (2)", "ri-history-line", "tertiary", cls="mr-1")}{btn("Tạo lại", "ri-refresh-line", "tertiary", cls="")}</div></div>'
                       f'<div class="mai-doc" style="max-height:240px">{d}</div></div>' for k, (c, ic, lb, d) in DOCS.items())
        pushed = state != 'result'
        body = (f'<div {AI} class="mai-current" style="border-top:0;margin-top:0;padding-top:0"><div {AI} class="mai-current__row">'
                '<span class="v2-badge v2-badge--muted v2-badge--xs" style="background-color: rgba(22, 163, 74, 0.1); color: rgb(22, 163, 74); border: 1px solid rgba(22, 163, 74, 0.2);">Đã có bản chữ</span>'
                f'<span {AI} class="mai-current__info">test 4.webm · 30:30 · 5 người nói · xong lúc 10:11 01/12/2026</span></div>'
                f'<div class="mt-2">{btn("Xem bản chữ & người nói", "ri-file-text-line")}{btn("Tải file ghi âm", "ri-download-line")}{btn("Ghi âm lại", "ri-mic-line", "tertiary", cls="mb-2")}</div></div>'
                f'<div class="mai-tabs mt-1">{pills}</div>{docs}'
                '<div class="mk-push">'
                + ('<div><b>Đưa vào biên bản</b> — AI có <b>6 dòng ghi nhận</b> (4 dòng có việc cần giao) và phần <b>Kết luận</b>. '
                   'Bấm để xem trước và chọn dòng đưa vào bảng <i>Ghi nhận nội dung</i> + ô <i>V/ Kết luận</i>.</div>'
                   if not pushed else
                   '<div><i class="ri-checkbox-circle-line" style="color:#16a34a"></i> <b>Đã đưa vào biên bản</b> lúc 10:20 01/12/2026: 6 dòng ghi nhận + Kết luận. '
                   'Sửa tiếp ở bảng bên dưới. Tạo lại AI rồi đưa vào lần nữa sẽ <b>xoá cả bảng Ghi nhận + Kết luận</b> và thay bằng kết quả mới.</div>')
                + btn('Đưa vào biên bản' if not pushed else 'Đưa vào lại', 'ri-arrow-down-line', 'primary' if not pushed else 'secondary', cls='mb-0', attrs='data-mk-open="push"')
                + '</div>')
    return f'<div {R}>{head}{body}</div><div {R} class="mr-divider"></div>'


def report_block(num, rows, mode, ai_rows_flag):
    """mode: edit | show"""
    if mode == 'edit':
        acts = btn('Thêm dòng', 'ri-add-line', cls='mb-0 mr-2') + btn('Xóa hết', 'ri-delete-bin-line', cls='mb-0')
        head, body = HEAD_EDIT, ''.join(row_edit(i, r, ai) for i, (r, ai) in enumerate(rows, 1))
    else:
        ready = sum(1 for r, _ in rows if r[2] and r[4] and r[5] and not r[7])
        acts = btn(f'Giao các dòng đã đủ người & hạn ({ready})', 'ri-user-shared-line', 'primary', cls='mb-0')
        head, body = HEAD_SHOW, ''.join(row_show(i, r, ai) for i, (r, ai) in enumerate(rows, 1))
    note = '<span class="mk-keep">dòng có nhãn AI do AI điền — sửa / xoá / thêm như nhập tay</span>' if ai_rows_flag else ''
    return (f'<div {R}><div {R} class="d-flex justify-content-between align-items-center mb-3">'
            f'<div {R} class="sec-title"><i {R} class="ri-file-list-2-line text-brand mr-1"></i>{num}/ Ghi nhận nội dung meeting {note}</div>'
            f'<div {R} class="d-flex align-items-center">{acts}</div></div>'
            f'<div {R} class="tbl-bordered">{head}{body}</div></div>'
            f'<div {R} class="mr-divider"></div>')


exec(open(os.path.join(S, 'compact_table.py')).read())
exec(open(os.path.join(S, 'tab_v2.py')).read())


def iv_section(mode, ai_state, rows, view, view_key=''):
    ai = mode == 'ai'
    num_report = '3' if ai else '2'
    att_html = att.replace('2/ Tài liệu đính kèm', ('4' if ai else '3') + '/ Tài liệu đính kèm')
    return (f'<div {R} class="card v2-form-section mr-sec"><div class="card-header section-header py-2 d-flex align-items-center justify-content-between">'
            f'<h6 class="mb-0 font-weight-bold"><i {R} class="ri-discuss-line mr-ico"></i>IV/ Nội dung meeting</h6>'
            f'<div class="d-flex align-items-center mk-mode"><span class="mk-mode__lb">Cách lập biên bản</span>{seg(mode)}</div></div>'
            f'<div class="card-body">{SURVEY}{ai_block(ai_state) if ai else ""}'
            f'{compact_table(num_report, rows, view, EXPAND.get(view_key), any(a for _, a in rows))}{att_html}</div></div>')


CONCL = ('<p><b>Đã thống nhất</b></p><ul><li>Thêm tab Phê duyệt vào "Công việc của tôi", vẫn giữ link riêng (00:09:45)</li>'
         '<li>Số giờ được giao không bắt buộc, kèm chú thích ý nghĩa (00:20:39)</li></ul>'
         '<p><b>Vấn đề còn mở</b></p><ul><li>Loại yêu cầu bắt buộc qua Ban Giám đốc duyệt (00:01:10)</li><li>Cơ chế đổi người thực hiện nhiệm vụ (00:23:04)</li>'
         '<li>Quy ước mã phòng kèm mã công ty (00:28:34)</li></ul>')


def v_section(ai, filled, view):
    act = btn('Lấy kết luận AI', 'ri-sparkling-line', cls='mb-0') if ai and view == 'edit' else ''
    tag = ' <span class="mk-ai-tag"><i class="ri-sparkling-line"></i>AI</span>' if ai and filled else ''
    body = CONCL if filled else '<span class="mk-muted">Nhập kết luận cuộc họp…</span>'
    bar = '<div class="mk-editor__bar">B&nbsp; I&nbsp; U&nbsp; • 1. &nbsp;…</div>' if view == 'edit' else ''
    return (f'<div {R} class="card v2-form-section mr-sec"><div class="card-header section-header py-2 d-flex align-items-center justify-content-between">'
            f'<h6 class="mb-0 font-weight-bold"><i {R} class="ri-file-text-line mr-ico"></i>V/ Kết luận <span class="required">*</span>{tag}</h6>'
            f'<div class="d-flex align-items-center">{act}</div></div>'
            f'<div class="card-body"><div class="mk-editor{" is-view" if view == "show" else ""}">{bar}<div class="mk-editor__body">{body}</div></div></div></div>')


AI_R = [(r, True) for r in AI_ROWS]
# Dòng đang mở khung sửa ở từng bước (minh hoạ)
EXPAND = {'ai_pushed': 5}
MAN_R = [(r, False) for r in MANUAL_ROWS]
STATES = {
    # key: (nhãn, mode, ai_state, rows, view, kết luận đã điền, tiêu đề màn)
    'manual': ('1. Nhập tay', 'manual', None, MAN_R + [((AI_ROWS[2][0], AI_ROWS[2][1], True, 'Anh Phong', ['Anh Nam'], '10/12/2026', None, 0, 2), False)], 'edit', True, 'Sửa meeting'),
    'ai_empty': ('2. Dùng AI · chưa ghi âm', 'ai', 'empty', MAN_R, 'edit', False, 'Sửa meeting'),
    'ai_result': ('3. Dùng AI · có kết quả', 'ai', 'result', MAN_R, 'edit', False, 'Sửa meeting'),
    'ai_pushed': ('5. Sau khi đưa vào (màn Sửa)', 'ai', 'pushed', AI_R, 'edit', True, 'Sửa meeting'),
    'ai_show': ('6. Màn Chi tiết · giao nhiệm vụ', 'ai', 'pushed', AI_R, 'show', True, 'Chi tiết meeting'),
}

# ---- Popup "Đưa vào biên bản" ----
prev_rows = ''.join(
    f'<tr><td class="text-center"><input type="checkbox" checked></td><td>{esc(c)}<div class="mk-ts"><i class="ri-time-line"></i>{ts}</div></td><td>{esc(s)}</td>'
    f'<td class="text-center">{"<i class=\"ri-checkbox-line\" style=\"color:#16a34a\"></i>" if a else "—"}</td>'
    f'<td>{esc(", ".join(e)) or ("<span class=mk-miss>chưa rõ</span>" if a else "")}</td><td>{due or ("<span class=mk-miss>chưa rõ</span>" if a else "")}</td>'
    f'<td>{prio_badge(pr) if a else ""}</td></tr>'
    for c, s, a, p, e, due, ts, _, pr in AI_ROWS)
PUSH = f'''<div class="modal fade show" style="display:block" data-mk-modal="push"><div class="modal-dialog modal-xl modal-dialog-centered"><div class="modal-content">
<header class="modal-header"><h5 class="modal-title"><i class="ri-arrow-down-line mr-1"></i>Đưa vào biên bản</h5><button type="button" class="close" data-mk-close>×</button></header>
<div class="modal-body">
<div class="mk-pop-note">AI soạn từ bản chữ (5 người nói, đã hiệu đính). Bỏ tick dòng không muốn đưa vào. Dòng có ✔ ở cột <b>Giao người xử lý</b> sẽ được tick sẵn trong bảng kèm mức ưu tiên — người thực hiện / hạn "chưa rõ" thì bạn điền khi sửa.</div>
<table class="mk-prev"><thead><tr><th style="width:36px"><input type="checkbox" checked></th><th>Nội dung / Vấn đề trao đổi</th><th>Phương án xử lý</th><th style="width:96px">Giao người xử lý</th><th style="width:140px">Người thực hiện</th><th style="width:110px">Hạn dự kiến</th><th style="width:110px">Ưu tiên</th></tr></thead>
<tbody>{prev_rows}</tbody></table>
<div class="mk-pop-opts">
<div class="mk-warn"><i class="ri-error-warning-line"></i> Đưa vào sẽ <b>xoá toàn bộ bảng Ghi nhận hiện có (1 dòng)</b> và <b>thay ô Kết luận</b> bằng kết quả AI mới.
Nhiệm vụ đã giao từ các dòng cũ vẫn còn nguyên ở phân hệ Nhiệm vụ.</div>
<div class="mk-muted mt-1">Mức ưu tiên do AI gợi ý theo lời trong họp ("gấp", "trong tuần này"…) — sửa được ở bảng trước khi giao.</div>
</div></div>
<div class="mk-pop-foot">{btn("Huỷ", "ri-close-line", "tertiary", cls="mr-2 mb-0", attrs="data-mk-close")}{btn("Đưa vào biên bản (6 dòng + Kết luận)", "ri-arrow-down-line", "primary", cls="mb-0", attrs="data-mk-go=ai_pushed")}</div>
</div></div></div>'''

# ---- Popup Cấu hình in: thêm 3 mục AI ----
extra = ''.join(
    f'<div class="mb-1 custom-control custom-checkbox"><input type="checkbox" class="custom-control-input" id="mk-p{i}" {"checked" if ck else ""}>'
    f'<label class="custom-control-label" for="mk-p{i}">{lb} <span class="mk-ai-tag"><i class="ri-sparkling-line"></i>AI</span></label></div>'
    for i, (lb, ck) in enumerate([('Nội dung chi tiết (phụ lục)', False), ('Tóm tắt', False), ('Bản chữ cuộc họp có người nói (phụ lục)', False)]))
cfg2 = cfg.replace('style="display: block;"', 'style="display: block;" data-mk-modal="print"')
k = cfg2.index('Biên bản cuộc họp')
k = cfg2.index('</div>', k) + 6
cfg2 = cfg2[:k] + extra + cfg2[k:]
cfg2 = re.sub(r'(<input[^>]*type="checkbox"[^>]*value="(?:info|attendees|report|conclusion)")', r'\1 checked', cfg2)
cfg2 = cfg2.replace('<button type="button" aria-label="Close" class="close">', '<button type="button" aria-label="Close" class="close" data-mk-close>')
cfg2 = cfg2.replace('class="btn btn-outline-secondary">', 'class="btn btn-outline-secondary" data-mk-close>')

panels = ''.join(
    f'<div class="mk-state" data-mk-state="{key}" style="display:none"><div class="mk-pagetitle">{title}: TPE.MET.KH.26.3020</div>'
    f'<div data-v-6bf80c5e="" class="card p-1">{tabs}<div class="space-stack tab-panel" data-v-6bf80c5e="">'
    f'{build_panel_v2(key, mode, ai_state, rows, view, filled)}</div>{footer}</div></div>'
    for key, (lb, mode, ai_state, rows, view, filled, title) in STATES.items())

STEPS = [('manual', '1. Nhập tay'), ('ai_empty', '2. AI · chưa ghi âm'), ('ai_result', '3. AI · có kết quả'), ('push', '4. Popup Đưa vào biên bản'),
         ('ai_pushed', '5. Sau khi đưa vào (Sửa)'), ('ai_show', '6. Chi tiết · giao nhiệm vụ'), ('print', '7. Popup cấu hình in')]
bar = ''.join(f'<button data-mk-go="{k}">{lb}</button>' for k, lb in STEPS)

NOTES = '''<b>Ý tưởng (Hướng A — đã chốt 01/12/2026)</b>: 1 tab Biên bản, nút gạt <b>Nhập tay / Dùng AI</b> (mặc định Nhập tay, lưu theo cuộc họp, đổi chế độ không mất dữ liệu).
Dùng AI chỉ thêm khối <b>2/ Ghi âm & AI soạn biên bản</b>; kết quả AI <b>đổ vào đúng form chuẩn</b>:
<ul><li><b>Bảng Ghi nhận nội dung</b> ← phần AI "Ghi nhận nội dung" (mỗi vấn đề 1 dòng, AI soạn dựa trên Nội dung chi tiết). Dòng có việc → tick sẵn <i>Giao người xử lý</i> + người thực hiện / hạn nếu trong họp có nói.</li>
<li><b>V/ Kết luận</b> ← Kết luận AI.</li>
<li><b>Nội dung chi tiết / Tóm tắt</b> ở lại khối AI để đọc / sửa; in tuỳ chọn.</li>
<li><b>Nhiệm vụ</b>: 1 luồng chung — tick <i>Giao người xử lý</i> thì có thêm <b>Ưu tiên</b> (Bình thường / Cao / Khẩn cấp, AI gợi ý); giao từ dòng (nút <i>Giao</i>, ưu tiên mang sang form nhiệm vụ) hoặc <i>Giao các dòng đã đủ người & hạn</i>. Bỏ phần "Gợi ý nhiệm vụ" dạng thẻ cũ.</li>
<li><b>Đưa vào lần sau</b> (sau khi Tạo lại AI): <b>xoá cả bảng Ghi nhận + Kết luận</b>, thay bằng kết quả mới (user chốt 01/12). Nhiệm vụ đã giao vẫn còn ở phân hệ Nhiệm vụ.</li></ul>
<b>Bố cục tab v2</b>: thanh đầu tab (cách lập · hạn nhập · In / Xuất Excel; I–III tự thêm khi in ⓘ) → Khảo sát KH (thu gọn) → Ghi âm & AI (tự thu gọn sau khi đưa vào) → Ghi nhận nội dung → Kết luận → Tài liệu đính kèm. Bản in giữ số La Mã như cũ.<br>
<span class="mk-muted">Bấm các bước trên thanh đen để đi hết luồng. Ở bước 3 bấm Nội dung chi tiết / Tóm tắt / Kết luận để xem từng phần.</span>'''

MK_CSS = '''
body{margin:0;background:#f5f6f8}
.mk-bar{position:sticky;top:0;z-index:3000;background:#0f172a;color:#e2e8f0;padding:8px 16px;display:flex;gap:6px;align-items:center;flex-wrap:wrap;font:13px Roboto,sans-serif}
.mk-bar b{color:#fff;margin-right:6px}.mk-bar button{border:1px solid #334155;background:#1e293b;color:#e2e8f0;border-radius:6px;padding:4px 10px;cursor:pointer;font:inherit}
.mk-bar button.on{background:#1abc9c;border-color:#1abc9c;color:#fff}
.mk-wrap{max-width:1280px;margin:0 auto;padding:8px}
.mk-notes{background:#fff;border:1px solid #e5e7eb;border-radius:6px;padding:10px 14px;margin:8px 0;font:13px/1.55 Roboto,sans-serif;color:#374151}
.mk-notes ul{margin:4px 0 4px 18px;padding:0}
.mk-pagetitle{font:600 16px Roboto,sans-serif;color:#111827;margin:10px 4px}
.mk-mode{gap:8px}.mk-mode__lb{font-size:12px;color:#6b7280}
.mk-keep{margin-left:8px;font-size:12px;font-weight:400;color:#6b7280}
.mk-muted{color:#6b7280}.mk-hint{font-size:12.5px;color:#6b7280;margin-top:4px}
.mk-survey{font-size:13px;color:#374151;line-height:1.9;padding:0 4px}
.mk-ai-tag{display:inline-flex;align-items:center;gap:2px;margin-left:4px;padding:0 5px;border-radius:999px;font-size:10.5px;font-weight:600;color:#7c3aed;background:#f5f3ff;border:1px solid #ddd6fe;vertical-align:middle}
.mk-ts{font-size:11px;color:#6b7280;margin-top:2px}.mk-ts i{margin-right:2px}
.mk-miss{font-size:11px;color:#d97706;margin-top:2px}
.mk-push{display:flex;gap:12px;align-items:center;justify-content:space-between;margin-top:12px;padding:10px 12px;border:1px dashed #99f6e4;border-radius:8px;background:#f0fdfa;font-size:13px;color:#134e4a}
.mk-editor{border:1px solid #dcdfe6;border-radius:6px}.mk-editor.is-view{background:#f8fafc}
.mk-editor__bar{padding:6px 10px;border-bottom:1px solid #eef0f3;background:#f8fafc;color:#6b7280;font-size:12px}
.mk-editor__body{padding:10px 14px;font-size:13px;color:#374151;min-height:110px}.mk-editor__body ul{margin:0 0 8px 18px;padding:0}.mk-editor__body p{margin:0 0 4px}
.mk-wrap .footer{position:static!important;left:auto!important;right:auto!important;width:auto!important;box-shadow:none!important;border-top:1px solid #e5e7eb;margin-top:8px}
.mk-modal-bg{position:fixed;inset:0;background:rgba(0,0,0,.5);z-index:1040}
.mk-prev{width:100%;border-collapse:separate;border-spacing:0;font-size:12.5px;border:1px solid #e5e7eb;border-radius:8px;overflow:hidden}
.mk-prev th{background:#f8fafc;color:#374151;font-weight:600;padding:7px 8px;border-bottom:1px solid #e5e7eb;text-align:left}
.mk-prev td{padding:7px 8px;border-bottom:1px solid #f1f5f9;vertical-align:top;color:#374151}.mk-prev tr:last-child td{border-bottom:0}
.mk-pop-note{font-size:12.5px;color:#6b7280;margin-bottom:10px}
.mk-pop-opts{margin-top:12px;font-size:13px;color:#374151}
.mk-pop-foot{display:flex;justify-content:flex-end;padding:10px 16px;border-top:1px solid #e5e7eb}
.assigned-badge{font-size:11px;color:#16a34a;font-weight:600}
.mk-row-wrap .row{margin:0}
.mk-prio{display:flex;align-items:center;gap:6px;margin-top:6px;flex-wrap:wrap}.mk-prio__lb{font-size:12px;color:#6b7280}
.mk-prio-badge{display:inline-flex;align-items:center;gap:2px;margin-top:4px;font-weight:600}
.mk-warn{padding:8px 10px;border:1px solid #fde68a;background:#fffbeb;border-radius:6px;color:#92400e;font-size:12.5px}
'''

JS = '''
let cur='ai_result';
function show(k){
  const modal=(k==='push'||k==='print');
  const base=modal?(k==='push'?'ai_result':'ai_show'):k;
  document.querySelectorAll('.mk-state').forEach(e=>e.style.display=e.dataset.mkState===base?'':'none');
  document.getElementById('mk-pop-push').style.display=k==='push'?'':'none';
  document.getElementById('mk-pop-print').style.display=k==='print'?'':'none';
  document.querySelectorAll('.mk-bar [data-mk-go]').forEach(b=>b.classList.toggle('on',b.dataset.mkGo===k));
  cur=k; requestAnimationFrame(thumbs);
}
function thumbs(){document.querySelectorAll('[data-mk-seg]').forEach(seg=>{const on=seg.querySelector('.v2-seg__opt.is-on'),th=seg.querySelector('.v2-seg__thumb');if(on&&on.offsetWidth){th.style.width=on.offsetWidth+'px';th.style.transform='translateX('+on.offsetLeft+'px)'}})}
document.addEventListener('click',e=>{
  const g=e.target.closest('[data-mk-go]');if(g){show(g.dataset.mkGo);return}
  const o=e.target.closest('.v2-seg__opt');if(o){show(o.dataset.mode==='manual'?'manual':'ai_result');return}
  const d=e.target.closest('[data-mk-doc]');if(d){const box=d.closest('.mk-state');box.querySelectorAll('[data-mk-doc]').forEach(x=>x.classList.toggle('is-active',x===d));box.querySelectorAll('[data-mk-docbox]').forEach(x=>x.style.display=x.dataset.mkDocbox===d.dataset.mkDoc?'':'none');return}
  if(e.target.closest('[data-mk-open="push"]')){show('push');return}
  const p=e.target.closest('button');if(p&&/^\\s*In\\s*$/.test(p.textContent)&&(p.closest('.mr-sec')||p.closest('.tv-bar'))){show('print');return}
  if(e.target.closest('[data-mk-close]')){show(cur==='push'?'ai_result':'ai_show')}
});
window.addEventListener('load',()=>show('ai_result'));
'''

html = f'''<!doctype html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Biên bản meeting gộp</title>
<!--
Mockup ĐẦY ĐỦ tab "Biên bản" gộp Nhập tay / Dùng AI — .plans/meeting-bien-ban-tu-dong/design-gop-bien-ban.md (01/12/2026).
Style: CSS + DOM chép NGUYÊN từ app thật (local :3000): thanh tab, khối I–III, bảng Ghi nhận (dòng màn Sửa chép từ
/assign/meeting/create), Tài liệu, nút, V2BaseSegmented, khối AI (mai-*), popup Cấu hình in. Phần mới viết bằng class +
scoped attribute của component gốc. Khảo sát KH vẽ rút gọn (giữ nguyên). Ô Kết luận vẽ giả CKEditor.
Sinh bằng build_mockup2.py.
-->
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/remixicon@4.3.0/fonts/remixicon.css">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Roboto:wght@400;500;600;700&display=swap">
<style>{css}</style>
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/5.15.4/css/all.min.css">
<style>{MK_CSS}{CT_CSS}{TV_CSS}</style></head>
<body>
<div class="mk-bar"><b>MOCKUP · luồng</b>{bar}</div>
<div class="mk-wrap"><div class="mk-notes">{NOTES}</div>{panels}</div>
<div id="mk-pop-push" style="display:none"><div class="mk-modal-bg"></div>{PUSH}</div>
<div id="mk-pop-print" style="display:none"><div class="mk-modal-bg"></div>{cfg2}</div>
<script>{JS}</script>
</body></html>'''
body = html[html.index('<body>'):]
assert div_balance(body) == 0, div_balance(body)
open(OUT, 'w').write(html)
print('ghi', OUT, len(html))
