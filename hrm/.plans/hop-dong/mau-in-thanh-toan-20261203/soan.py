"""Soạn lại khối thanh toán 10 mẫu HĐ bán (prod TPE, hrm_print_templates 85…107) — phương án 1 user chốt 03/12/2026:
{{THANH_TOAN}} -> {{THANH_TOAN_CO_DIEU_KIEN}}; bỏ LƯU Ý đỏ + câu mẫu có chỗ trống; giữ câu ràng buộc (bỏ số tiền/% mẫu).
Chạy: python3 -I soan.py <thư mục mẫu gốc> <thư mục ra>
"""
import sys, os, re, html as H
from html.parser import HTMLParser

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
V = '{{THANH_TOAN_CO_DIEU_KIEN}}'
CODES = {85: 'HD-04A', 86: 'HD-06A', 87: 'HD-02A', 88: 'HD-01A', 89: 'HD-03A', 100: 'HD-05A',
         103: 'HD-07B', 105: 'HD-01A.2', 106: 'HD-03A.2', 107: 'HD-02A.2'}


def once(s, sub, after=0):
    i = s.find(sub, after)
    assert i >= 0, 'không thấy: ' + sub[:80]
    return i


def cut(s, a, b, new):
    assert 0 <= a < b <= len(s)
    return s[:a] + new + s[b:]


def p_start(s, idx):
    return s.rfind('<p', 0, idx)


def p_end(s, idx):
    return once(s, '</p>', idx) + 4


def var_only(s):
    assert s.count('{{THANH_TOAN}}') == 1
    return s.replace('{{THANH_TOAN}}', V)


# ---- câu ràng buộc (giữ nguyên văn mẫu gốc, chỉ bỏ số tiền/% và tên đợt mẫu)
COC = 'Tiền đặt cọc sẽ được trừ vào giá trị Hợp đồng khi các Bên quyết toán Hợp đồng.'
CHAM_GIAO = ('Nếu Bên A không thanh toán đúng thời hạn thì Bên B sẽ chậm giao hàng tương ứng với số ngày chậm '
             'thanh toán của Bên A.')
THU_HANG_3 = ('Đối với đợt thanh toán khi giao hàng: nếu quá 3 ngày so với thời hạn mà Bên A chưa thanh toán thì '
              'Bên B sẽ tạm thời thu hàng về và Bên A phải chịu chi phí vận chuyển hai chiều từ địa điểm lắp đặt về '
              'kho Bên B. Bên B chỉ giao lại hàng và tiến hành lắp đặt, hướng dẫn sử dụng khi Bên A hoàn tất việc '
              'thanh toán cho Bên B.')


def hd01(s):
    """HD-01A / .2: {{THANH_TOAN}} đang nằm nhầm ở 3.1 (sau "vào số tài khoản:") ⇒ thay bằng 3 dòng tài khoản;
    3.2 "100% … trong vòng 03 ngày" cố định ⇒ đợt lấy từ phần mềm + giữ câu chậm giao hàng."""
    s = s.replace('{{THANH_TOAN}}', 'Số tài khoản: {{TK_CONG_TY}}<br />Tên tài khoản: {{CHU_TK}}<br />'
                                    'Tên ngân hàng: {{NGAN_HANG_CONG_TY}}', 1)
    a = once(s, '<strong>3.2.</strong>')
    b = once(s, 'của b&ecirc;n A.', a) + len('của b&ecirc;n A.')
    return cut(s, a, b, '<strong>3.2.</strong> Bên A thanh toán cho Bên B như sau:<br />' + V + CHAM_GIAO)


def hd02(s):
    """HD-02A / .2: LƯU Ý + a) b) c) cùng 1 <p> với 3.3 ⇒ cắt từ span đỏ tới <strong>3.3.</strong>."""
    s = var_only(s)
    a = once(s, '<span style="color:#e74c3c">', s.find(V))
    b = once(s, '<strong>3.3.</strong>', a)
    return cut(s, a, b, '<span style="font-family:Times New Roman,serif">' + COC + ' ' + CHAM_GIAO
               + '<br /> ' + THU_HANG_3 + '<br /> </span><span style="font-family:Times New Roman,serif">')


def hd03(s):
    """HD-03A / .2: LƯU Ý, a), b) là 3 <p> riêng ⇒ thay cả 3 bằng 1 <p> ràng buộc."""
    s = var_only(s)
    a = p_start(s, once(s, 'LƯU &Yacute;', s.find(V)))
    b = p_start(s, once(s, 'ĐIỀU', a))
    new = ('<p class="MsoBodyTextIndent" style="margin-bottom:8px; margin-top:8px; text-align:justify"><span '
           'style="font-size:18px"><span style="font-family:&quot;Times New Roman&quot;,serif">' + COC + ' '
           + CHAM_GIAO + '</span></span></p> ')
    return cut(s, a, b, new)


def hd06(s):
    """HD-06A: {{THANH_TOAN}} đứng riêng 1 <p> ở 3.1 ⇒ bỏ; 3.2 a) b) c) ⇒ đợt từ phần mềm + ràng buộc."""
    assert s.count('{{THANH_TOAN}}') == 1
    i = s.find('{{THANH_TOAN}}')
    s = cut(s, p_start(s, i), p_end(s, i), '')
    assert s.count('{{NGAN_HANG_CONG_TY_DAI_DIEN}}, chi tiết như sau :') == 1
    s = s.replace('{{NGAN_HANG_CONG_TY_DAI_DIEN}}, chi tiết như sau :', '{{NGAN_HANG_CONG_TY_DAI_DIEN}}.')
    a = once(s, '<strong>a)\xa0<u><em>Lần 1:</em></u></strong>')
    b = once(s, '</span></p>', a)
    em = lambda t: '<em>' + t + '</em>'
    new = (V + COC + '<br /> '
           '- Nếu quá 10 ngày kể từ ngày đến hạn thanh toán mà Bên A không thanh toán cho Bên B, Bên B được quyền '
           'thu hồi hàng Bên B đã cung cấp cho Bên A và Bên B không phải hoàn trả bất cứ khoản tiền nào mà Bên A đã '
           'thanh toán cho Bên B. Các khoản Bên A đã thanh toán cho Bên B theo "Hợp đồng" này được coi như tiền thuê '
           'thiết bị Bên A phải trả cho Bên B.<br /> '
           '- Đối với đợt thanh toán khi giao hàng: nếu quá 15 ngày so với thời hạn mà Bên A chưa thanh toán thì '
           'Bên B sẽ tạm thời thu hàng về và Bên A phải chịu chi phí vận chuyển hai chiều từ địa điểm lắp đặt về '
           'kho Bên B. Bên B chỉ giao lại hàng và tiến hành lắp đặt, hướng dẫn sử dụng khi Bên A hoàn tất việc '
           'thanh toán cho Bên B.<br /> '
           '- Nếu Bên A chậm thanh toán quá 30 ngày, thì Bên B sẽ đơn phương chấm dứt hợp đồng mà không phải trả '
           'lại cho Bên A bất kỳ khoản tiền nào mà Bên A đã thanh toán cho Bên B.<br /> '
           '- Đợt thanh toán cuối được thanh toán theo giá trị quyết toán hai bên thống nhất (theo giá trị quyết '
           'toán thực tế của Hợp đồng), sau khi nghiệm thu xong toàn bộ thiết bị và Bên B cấp cho Bên A các giấy '
           'tờ sau:<br /> 1) Hoá đơn tài chính theo quy định;<br /> 2) Biên bản bàn giao nghiệm thu thiết bị - '
           'hàng hóa: 01 bản gốc<br /> 3) Giấy chứng nhận xuất xứ (C/O) và Giấy chứng nhận chất lượng của nhà sản '
           'xuất (C/Q) : 01 Bản sao;<br /> 4) Tài liệu hướng dẫn sử dụng tiếng Việt: 01 bản<br /> '
           '- Nếu quá thời hạn thanh toán trên mà Bên A không thanh toán cho Bên B, thì Bảo lãnh thanh toán sẽ được '
           'trả cho Bên B. ' + em('(Để dòng này nếu HĐ có yêu cầu bảo lãnh lần 3)') + '<br /> '
           '- Nếu quá 30 ngày so với thời hạn thanh toán trên mà Bên A không thanh toán cho Bên B, thì Bên B có '
           'quyền tiến hành thu hồi hàng hóa mà không phải hoàn trả số tiền mà Bên A đã thanh toán cho Bên B. '
           + em('(Để dòng này nếu HĐ không yêu cầu bảo lãnh lần 3)'))
    return cut(s, a, b, new)


def hd07(s):
    """HD-07B (3 bên): LƯU Ý + Lần 1/2/3 mẫu (nhiều <p>) ⇒ 1 <p> hồ sơ thanh toán."""
    s = var_only(s)
    a = p_start(s, once(s, 'LƯU &Yacute;', s.find(V)))
    # ĐIỀU 4 nằm trong <div> (không phải <p>) ⇒ cắt tới hết </p> cuối cùng trước nó
    b = s.rfind('</p>', 0, once(s, 'ĐIỀU 4', a)) + 4
    new = ('<p class="MsoBodyTextIndent" style="margin-bottom:8px; margin-top:8px; text-align:justify"><span '
           'style="font-size:18px"><span style="font-family:&quot;Times New Roman&quot;,serif"><strong>Hồ sơ thanh '
           'toán:</strong><br /> '
           '+ Đợt thanh toán khi thiết bị được chuyển đến mặt bằng của Bên B hoặc hàng được gửi kho tại Bên C '
           '(theo khoản 2.2 Điều II của Hợp đồng), chưa tiến hành lắp đặt: Biên bản bàn giao thiết bị trước lắp '
           'đặt (từng lần, trường hợp hàng được giao nhiều lần) và Đề nghị thanh toán của Bên C.<br /> '
           '+ Đợt thanh toán cuối: giá trị được tính theo giá trị nghiệm thu thực tế (từng lần, trường hợp giao '
           'hàng và nghiệm thu nhiều lần), thanh toán sau khi Bên C hoàn thành việc lắp đặt thiết bị, hướng dẫn sử '
           'dụng cho Bên B và ba bên hoàn tất việc ký Biên bản nghiệm thu thiết bị. Đồng thời Bên C gửi Hóa đơn tài '
           'chính hợp pháp và các giấy tờ liên quan đến việc thanh toán cho Bên A.</span></span></p>')
    return cut(s, a, b, new)


RULES = {85: var_only, 100: var_only, 88: hd01, 105: hd01, 87: hd02, 107: hd02, 89: hd03, 106: hd03,
         86: hd06, 103: hd07}


class Bal(HTMLParser):
    VOID = {'br', 'img', 'hr', 'meta', 'input', 'col', 'wbr', 'link'}

    def __init__(self):
        super().__init__()
        self.st, self.err = [], []

    def handle_starttag(self, t, a):
        if t not in self.VOID:
            self.st.append(t)

    def handle_endtag(self, t):
        if t in self.VOID:
            return
        if t in self.st:
            while self.st and self.st[-1] != t:
                self.err.append('unclosed ' + self.st.pop())
            self.st.pop()
        else:
            self.err.append('stray </%s>' % t)


def bal(s):
    b = Bal()
    b.feed(s)
    return len(b.err) + len(b.st)


def text(seg):
    t = re.sub(r'<br\s*/?>', '\n', seg)
    t = re.sub(r'</p>|</div>|</tr>', '\n', t)
    t = H.unescape(re.sub(r'<[^>]+>', '', t))
    t = re.sub(r'[ \t\xa0]+', ' ', t)
    return re.sub(r'\n\s*\n+', '\n', t).strip()


def dieu3(s):
    a = s.find('ĐIỀU 3')
    if a < 0:
        a = max(0, s.find('Phương thức thanh to') - 200)
    b = s.find('ĐIỀU 4', a)
    if b < 0:
        b = len(s)
    return s[p_start(s, a) if p_start(s, a) > 0 else a:b]


report = []
for tid, fn in RULES.items():
    src = open(os.path.join(SRC, '%d.html' % tid), encoding='utf-8').read().rstrip('\n')
    out = fn(src)
    assert '{{THANH_TOAN}}' not in out and out.count(V) == 1, tid
    assert 'LƯU &Yacute;' not in out or tid in (85, 100), tid
    assert bal(out) <= bal(src), (tid, bal(src), bal(out))
    # phần ngoài Điều 3 không đổi
    a0, a1 = src.find('ĐIỀU 4'), out.find('ĐIỀU 4')
    if a0 >= 0:
        assert src[a0:] == out[a1:], tid
    name = '%d-%s.html' % (tid, CODES[tid])
    open(os.path.join(OUT, name), 'w', encoding='utf-8').write(out)
    report.append((tid, CODES[tid], text(dieu3(src)), text(dieu3(out)), dieu3(out)))
    print(tid, CODES[tid], 'len', len(src), '->', len(out), 'bal', bal(src), bal(out))

import json
json.dump([{'id': r[0], 'code': r[1], 'before': r[2], 'after': r[3], 'after_html': r[4]} for r in report],
          open(os.path.join(OUT, '_report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
