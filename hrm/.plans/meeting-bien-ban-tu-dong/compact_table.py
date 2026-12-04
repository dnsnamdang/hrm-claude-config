# Bảng "Ghi nhận nội dung" dạng GỌN (user 01/12: "tối ưu UI/UX bảng nội dung + giao việc, nhìn rối quá").
# Nạp bằng exec() trong build_mockup2.py — dùng chung PK, R, QA, esc, btn, prio_badge, prio_seg của file đó.


def _chip(name):
    return f'<span {PK} class="csp-chip"><span {PK} class="csp-chip-text">{esc(name)}</span></span>'


def _assign_cell(r):
    content, sol, assign, prop, execs, due, ts, given, prio = r
    if not assign:
        return '<span class="ct-none">Chỉ ghi nhận</span>'
    people = ''.join(_chip(e) for e in execs) or '<span class="ct-miss"><i class="ri-user-line"></i> Chưa chọn người</span>'
    when = (f'<span class="ct-due"><i class="ri-calendar-line"></i> {due[:5]}</span>' if due
            else '<span class="ct-miss"><i class="ri-calendar-line"></i> Chưa có hạn</span>')
    sub = f'<div class="ct-sub">Đề xuất: {esc(prop)}</div>' if prop else ''
    return f'<div class="ct-assign">{people}{when}{prio_badge(prio)}</div>{sub}'


def _picker(inner, icon):
    return f'<div {PK} class="csp-control"><div {PK} class="csp-chips">{inner}</div><i {PK} class="csp-caret {icon}"></i></div>'


def _editor(r):
    content, sol, assign, prop, execs, due, ts, given, prio = r
    chips = ''.join(f'<span {PK} class="csp-chip"><span {PK} class="csp-chip-text">{esc(e)}</span>'
                    f'<i {PK} class="ri-close-line csp-chip-x"></i></span>' for e in execs)
    prop_html = f'<span {PK} class="csp-text">{esc(prop)}</span>' if prop else f'<span {PK} class="csp-placeholder">Chọn người đề xuất</span>'
    exec_html = chips or f'<span {PK} class="csp-placeholder">Chọn người thực hiện</span>'
    checked = 'checked' if assign else ''
    prio_html = prio_seg(prio).replace('class="mk-prio"', 'class="mk-prio" style="margin-top:0"')
    return (
        '<div class="ct-editor">'
        '<div class="ct-ed-grid">'
        f'<div><div class="ct-lb">Nội dung / Vấn đề trao đổi <span class="required">*</span></div>'
        f'<textarea {R} rows="2" class="form-control v2-textarea v2-textarea--sm">{esc(content)}</textarea></div>'
        f'<div><div class="ct-lb">Phương án xử lý</div><textarea {R} rows="2" class="form-control v2-textarea v2-textarea--sm">{esc(sol)}</textarea></div>'
        '</div>'
        '<div class="v2-checkbox__wrapper report-assignee-toggle v2-checkbox__wrapper--inline mt-2">'
        '<div class="custom-control custom-checkbox v2-checkbox v2-checkbox--sm">'
        f'<input type="checkbox" class="custom-control-input" id="ct-ck-{abs(hash(content)) % 99999}" {checked}>'
        f'<label class="custom-control-label" for="ct-ck-{abs(hash(content)) % 99999}"><span class="v2-checkbox__label">Giao người xử lý</span></label></div></div>'
        '<div class="ct-ed-row">'
        f'<div><div class="ct-lb">Người đề xuất</div>{_picker(prop_html, "ri-user-add-line")}</div>'
        f'<div><div class="ct-lb">Người thực hiện <span class="required">*</span></div>{_picker(exec_html, "ri-user-settings-line")}</div>'
        '<div><div class="ct-lb">Hạn dự kiến <span class="required">*</span></div>'
        f'<div class="mx-datepicker v2-datepicker v2-datepicker--sm"><div class="mx-input-wrapper"><input class="mx-input" placeholder="Chọn ngày..." value="{due}">'
        '<i class="ri-calendar-line ct-cal"></i></div></div></div>'
        f'<div><div class="ct-lb">Ưu tiên</div>{prio_html}</div>'
        '</div>'
        f'<div class="ct-ed-foot">{btn("Huỷ", "ri-close-line", "tertiary", cls="mr-2 mb-0")}{btn("Xong", "ri-check-line", "primary", cls="mb-0")}</div>'
        '</div>'
    )


def compact_table(num, rows, view, expand=None, ai_flag=False):
    if view == 'edit':
        acts = btn('Thêm dòng', 'ri-add-line', cls='mb-0')
    else:
        ready = sum(1 for r, _ in rows if r[2] and r[4] and r[5] and not r[7])
        acts = btn(f'Giao {ready} việc đã đủ người & hạn', 'ri-user-shared-line', 'primary', cls='mb-0') if ready else ''
    n_task = sum(1 for r, _ in rows if r[2])
    note = f'<span class="mk-keep">{len(rows)} dòng · {n_task} việc cần giao</span>'
    body = ''
    for i, (r, ai) in enumerate(rows, 1):
        content, sol, assign, prop, execs, due, ts, given, prio = r
        aiic = '<i class="ri-sparkling-line ct-ai" title="AI điền từ ghi âm"></i>' if ai else ''
        tsc = f' <span class="mai-ts"><i class="ri-time-line"></i>{ts}</span>' if ai and ts else ''
        solh = f'<div class="ct-sol">{esc(sol)}</div>' if sol else ''
        if view == 'edit':
            act = ('<button type="button" class="v2-btn v2-btn--sm v2-btn--quaternary v2-btn--quaternary-info ct-ic" title="Sửa"><i class="ri-edit-line"></i></button>'
                   '<button type="button" class="v2-btn v2-btn--sm v2-btn--quaternary v2-btn--quaternary-danger ct-ic" title="Xoá dòng"><i class="ri-delete-bin-6-line"></i></button>')
        elif not assign:
            act = ''
        elif given:
            act = f'<a class="ct-given"><i class="ri-checkbox-circle-line"></i> Đã giao {given}</a>'
        else:
            act = f'<button {QA} type="button" class="v2-quick-add" title="Giao nhiệm vụ"><i {QA} class="ri-user-shared-line"></i><span {QA}>Giao</span></button>'
        is_open = expand == i
        body += (f'<div class="ct-row{" is-open" if is_open else ""}{" is-task" if assign else ""}">'
                 f'<div class="ct-no">{i}{aiic}</div>'
                 f'<div class="ct-main"><div class="ct-content">{esc(content)}{tsc}</div>{solh}</div>'
                 f'<div class="ct-asg">{_assign_cell(r)}</div><div class="ct-act">{act}</div></div>'
                 + (_editor(r) if is_open else ''))
    return (f'<div {R}><div {R} class="d-flex justify-content-between align-items-center mb-3">'
            f'<div {R} class="sec-title"><i {R} class="ri-file-list-2-line text-brand mr-1"></i>{num}/ Ghi nhận nội dung meeting {note}</div>'
            f'<div {R} class="d-flex align-items-center">{acts}</div></div>'
            '<div class="ct"><div class="ct-head"><div>#</div><div>Nội dung trao đổi · Phương án xử lý</div><div>Giao việc</div><div></div></div>'
            f'{body}</div></div>'
            f'<div {R} class="mr-divider"></div>')


CT_CSS = """
.ct{border:1px solid #e5e7eb;border-radius:8px;overflow:hidden;background:#fff}
.ct-head,.ct-row{display:grid;grid-template-columns:52px minmax(0,1fr) 380px 96px;align-items:start}
.ct-head{background:#f8fafc;border-bottom:1px solid #e5e7eb;font-size:12px;font-weight:600;color:#374151}.ct-head>div{padding:7px 10px}
.ct-row{border-bottom:1px solid #f1f5f9;font-size:13px}.ct-row>div{padding:9px 10px}.ct-row:hover{background:#fafcfd}
.ct-row.is-open{background:#f0fdfa;border-bottom-color:transparent}
.ct-no{color:#6b7280;font-variant-numeric:tabular-nums;display:flex;align-items:center;gap:4px}.ct-ai{color:#7c3aed;font-size:13px}
.ct-content{color:#111827;line-height:1.45}.ct-content .mai-ts{margin-left:4px;vertical-align:1px}
.ct-sol{color:#6b7280;font-size:12.5px;margin-top:2px;line-height:1.45}.ct-sol::before{content:"\\2192  ";color:#94a3b8}
.ct-assign{display:flex;flex-wrap:wrap;gap:6px;align-items:center}.ct-sub{font-size:11.5px;color:#6b7280;margin-top:3px}
.ct-due{font-size:12.5px;color:#374151;display:inline-flex;align-items:center;gap:3px}
.ct-miss{font-size:12px;color:#d97706;display:inline-flex;align-items:center;gap:3px}
.ct-none{font-size:12px;color:#94a3b8}
.ct-act{display:flex;justify-content:flex-end;align-items:center;gap:2px}.ct-ic{width:28px;height:28px;padding:0!important;justify-content:center}
.ct-given{font-size:12px;color:#16a34a;font-weight:600;cursor:pointer;white-space:nowrap}
.ct-row .mk-prio-badge{margin-top:0}
.ct-editor{background:#f0fdfa;border-bottom:1px solid #e5e7eb;padding:4px 14px 12px 62px}
.ct-ed-grid{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.ct-ed-row{display:grid;grid-template-columns:1fr 1fr 150px auto;gap:10px;margin-top:8px;align-items:end}
.ct-lb{font-size:12px;color:#6b7280;margin-bottom:3px}.ct-editor .mx-input-wrapper{position:relative}.ct-cal{position:absolute;right:8px;top:8px;color:#94a3b8}
.ct-ed-foot{display:flex;justify-content:flex-end;margin-top:10px}
.ct-lb .required{color:#dc3545}
"""
