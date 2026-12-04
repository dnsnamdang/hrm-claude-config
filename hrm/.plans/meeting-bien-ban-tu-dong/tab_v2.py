# Bố cục tab Biên bản v2 (user 01/12: "tối ưu lại tổng thể toàn bộ Tab biên bản — logic, khoa học, gọn hơn").
# Nạp bằng exec() trong build_mockup2.py sau compact_table.py. Dùng R, SEG, AI, btn, seg, esc, compact_table, DOCS, CONCL.


def _card(icon, title, body, actions='', extra_cls='', sub=''):
    return (f'<div {R} class="card v2-form-section mr-sec tv-card {extra_cls}"><div class="card-header section-header py-2 d-flex align-items-center justify-content-between">'
            f'<h6 class="mb-0 font-weight-bold"><i {R} class="{icon} mr-ico"></i>{title}{sub}</h6>'
            f'<div class="d-flex align-items-center">{actions}</div></div><div class="card-body">{body}</div></div>')


def tv_toolbar(mode, view):
    seg_html = seg(mode) if view == 'edit' else (
        f'<span class="tv-mode-ro"><i class="{"ri-sparkling-line" if mode == "ai" else "ri-edit-2-line"}"></i>'
        f'{"Dùng AI" if mode == "ai" else "Nhập tay"}</span>')
    return (
        '<div class="tv-bar">'
        f'<div class="tv-bar__l"><span class="tv-lb">Cách lập biên bản</span>{seg_html}'
        '<span class="tv-auto" title="Mục I – Thông tin cuộc họp, II – Thời gian, III – Thành phần tham gia do phần mềm tự thêm khi in / xuất Excel">'
        '<i class="ri-information-line"></i> I–III tự thêm khi in</span></div>'
        '<div class="tv-bar__r"><span class="tv-deadline"><i class="ri-timer-line"></i> Hạn nhập biên bản: <b>17:00 02/12/2026</b></span>'
        f'<span class="tv-btns">{btn("In", "ri-printer-line", cls="mr-2 mb-0")}{btn("Xuất Excel", "ri-file-excel-2-line", cls="mb-0", status="success")}</span></div>'
        '</div>')


def tv_survey():
    body = ('<div class="tv-sum">'
            '<span class="tv-kv">Nhu cầu đầu tư <b>Có</b></span><span class="tv-dot">·</span>'
            '<span class="tv-kv">2 lĩnh vực · 3 nhóm ngành</span><span class="tv-dot">·</span>'
            '<span class="tv-kv">Mức đầu tư <b>1,200,000,000</b></span><span class="tv-dot">·</span>'
            '<span class="tv-kv">Bảo trì, sửa chữa <b>Không</b></span></div>')
    return _card('ri-survey-line', 'Khảo sát nhu cầu khách hàng', body,
                 btn('Mở chi tiết', 'ri-arrow-down-s-line', 'tertiary', cls='mb-0'), 'tv-collapsed',
                 '<span class="mk-keep">thu gọn · nội dung như hiện tại</span>')


def tv_ai(state):
    note = (f'<p {AI} class="mai-note mb-2"><i {AI} class="ri-information-line"></i> Thông báo cho người tham gia trước khi ghi âm. '
            'File ghi âm và bản chữ chỉ người tạo / chủ trì xem được.</p>')
    if state == 'empty':
        body = (note + btn('Ghi âm', 'ri-mic-line', 'primary') + btn('Tải file ghi âm lên', 'ri-upload-2-line', cls='mb-2')
                + '<div class="mk-hint">Họp xong: máy chuyển chữ + tách người nói (≈ 1,3 lần thời lượng họp) → AI soạn Nội dung chi tiết, '
                  'Tóm tắt, Kết luận và các dòng Ghi nhận để bạn đưa vào biên bản.</div>')
        return _card('ri-mic-line', 'Ghi âm & AI soạn biên bản', body)
    if state == 'pushed':
        body = ('<div class="tv-pushed"><span class="v2-badge v2-badge--muted v2-badge--xs" style="background-color: rgba(22, 163, 74, 0.1); '
                'color: rgb(22, 163, 74); border: 1px solid rgba(22, 163, 74, 0.2);"><i class="ri-check-line"></i> Đã đưa vào biên bản</span>'
                '<span class="tv-pushed__t">10:20 01/12/2026 · 6 dòng ghi nhận + Kết luận · từ <b>test 4.webm</b> (30:30, 5 người nói)</span></div>')
        acts = (btn('Xem kết quả AI', 'ri-arrow-down-s-line', 'tertiary', cls='mr-2 mb-0')
                + btn('Bản chữ', 'ri-file-text-line', 'tertiary', cls='mr-2 mb-0')
                + btn('Đưa vào lại', 'ri-refresh-line', 'tertiary', cls='mb-0', attrs='data-mk-open="push"'))
        return _card('ri-mic-line', 'Ghi âm & AI soạn biên bản', body, acts, 'tv-collapsed')
    # result
    pills = ''.join(f'<button type="button" class="mai-tab {c}{" is-active" if k == "detail" else ""}" data-mk-doc="{k}"><i class="{ic}"></i>{lb}'
                    f'<span class="mai-tab__dot is-done"></span></button>' for k, (c, ic, lb, _) in DOCS.items())
    docs = ''.join(f'<div class="mai-docbox {c}" data-mk-docbox="{k}" style="{"" if k == "detail" else "display:none"}">'
                   f'<div class="mai-docbar"><div class="mai-docbar__t"><i class="{ic}"></i>{lb} <span class="mai-docbar__m">· AI soạn 10:14 01/12/2026</span></div>'
                   f'<div class="mai-docbar__acts">{btn("Sửa", "ri-edit-line", "tertiary", cls="mr-1")}{btn("Lịch sử (2)", "ri-history-line", "tertiary", cls="mr-1")}'
                   f'{btn("Tạo lại", "ri-refresh-line", "tertiary", cls="")}</div></div>'
                   f'<div class="mai-doc" style="max-height:220px">{d}</div></div>' for k, (c, ic, lb, d) in DOCS.items())
    meta = ('<div class="tv-meta"><span class="v2-badge v2-badge--muted v2-badge--xs" style="background-color: rgba(22, 163, 74, 0.1); color: rgb(22, 163, 74); '
            'border: 1px solid rgba(22, 163, 74, 0.2);">Đã có bản chữ</span><span class="tv-meta__t">test 4.webm · 30:30 · 5 người nói</span></div>')
    acts = (btn('Bản chữ & người nói', 'ri-file-text-line', 'tertiary', cls='mr-2 mb-0') + btn('Tải file', 'ri-download-line', 'tertiary', cls='mr-2 mb-0')
            + btn('Ghi âm lại', 'ri-mic-line', 'tertiary', cls='mb-0'))
    push = ('<div class="mk-push"><div><b>6 dòng ghi nhận</b> (4 việc cần giao) + <b>Kết luận</b> sẵn sàng. '
            'Đưa vào sẽ thay toàn bộ bảng Ghi nhận và ô Kết luận.</div>'
            + btn('Đưa vào biên bản', 'ri-arrow-down-line', 'primary', cls='mb-0', attrs='data-mk-open="push"') + '</div>')
    return _card('ri-mic-line', 'Ghi âm & AI soạn biên bản', meta + f'<div class="mai-tabs mt-2">{pills}</div>{docs}{push}', acts)


def tv_report(rows, view, expand):
    t = compact_table('', rows, view, expand)
    # bỏ tiêu đề con của compact_table (đã có tiêu đề card) — lấy nút + phần bảng
    acts = re.search(r'<div data-v-0f894101="" class="d-flex align-items-center">(.*?)</div></div><div class="ct">', t, re.S).group(1)
    table = balanced_div(t, t.index('<div class="ct">'))
    n_task = sum(1 for r, _ in rows if r[2])
    return _card('ri-file-list-2-line', 'Ghi nhận nội dung meeting', table, acts, '',
                 f'<span class="mk-keep">{len(rows)} dòng · {n_task} việc cần giao</span>')


def tv_conclusion(ai, filled, view):
    act = btn('Lấy kết luận AI', 'ri-sparkling-line', 'tertiary', cls='mb-0') if ai and view == 'edit' else ''
    tag = ' <span class="mk-ai-tag"><i class="ri-sparkling-line"></i>AI</span>' if ai and filled else ''
    body = CONCL if filled else '<span class="mk-muted">Nhập kết luận cuộc họp…</span>'
    bar = '<div class="mk-editor__bar">B&nbsp; I&nbsp; U&nbsp; • 1. &nbsp;…</div>' if view == 'edit' else ''
    inner = f'<div class="mk-editor{" is-view" if view == "show" else ""}">{bar}<div class="mk-editor__body">{body}</div></div>'
    return _card('ri-file-text-line', 'Kết luận <span class="required">*</span>' + tag, inner, act)


def tv_attach(view):
    body = ('<div class="tv-empty"><i class="ri-attachment-2"></i> Chưa có tài liệu đính kèm'
            + (btn('Thêm tài liệu', 'ri-upload-2-line', cls='mb-0 ml-2') if view == 'edit' else '') + '</div>')
    return _card('ri-folder-upload-line', 'Tài liệu đính kèm', body)


def build_panel_v2(key, mode, ai_state, rows, view, filled):
    ai = mode == 'ai'
    parts = [tv_toolbar(mode, view), tv_survey()]
    if ai:
        parts.append(tv_ai(ai_state))
    parts += [tv_report(rows, view, EXPAND.get(key)), tv_conclusion(ai, filled, view), tv_attach(view)]
    return ''.join(parts)


TV_CSS = """
.tv-bar{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;padding:8px 12px;margin-bottom:10px;
 background:#fff;border:1px solid #e7eaed;border-radius:6px}
.tv-bar__l,.tv-bar__r{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.tv-lb{font-size:12.5px;color:#6b7280}
.tv-btns{display:inline-flex;align-items:center}
.tv-auto{font-size:12px;color:#94a3b8;cursor:help}.tv-auto i{vertical-align:-1px}
.tv-deadline{font-size:12.5px;color:#374151;margin-right:4px}.tv-deadline i{color:#d97706;vertical-align:-1px}
.tv-mode-ro{display:inline-flex;align-items:center;gap:4px;font-size:12.5px;font-weight:600;color:#059669;background:#ecfdf5;border:1px solid #a7f3d0;border-radius:999px;padding:2px 10px}
.tv-card{margin-bottom:10px!important}
.tv-collapsed .card-body{padding-top:8px;padding-bottom:8px}
.tv-sum{display:flex;flex-wrap:wrap;align-items:center;gap:6px;font-size:13px;color:#374151}.tv-dot{color:#cbd5e1}
.tv-pushed{display:flex;align-items:center;gap:10px;flex-wrap:wrap}.tv-pushed__t{font-size:13px;color:#374151}
.tv-meta{display:flex;align-items:center;gap:8px}.tv-meta__t{font-size:13px;color:#374151}
.tv-empty{display:flex;align-items:center;font-size:13px;color:#6b7280}.tv-empty i{margin-right:6px;color:#94a3b8}
"""
