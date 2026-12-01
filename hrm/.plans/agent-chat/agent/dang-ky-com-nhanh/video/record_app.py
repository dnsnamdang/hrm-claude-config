#!/usr/bin/env python3
"""Video HDSD app — Đăng ký cơm nhanh qua TPE SMART AGENT (vai trò người đăng ký / BGĐ).

Động cơ dùng lại `.plans/app-video-huong-dan/video/vc.py` (1 máy ảo, bấm theo OCR, lời đọc theo bước).
Trước khi quay (DB local db_gop_6_11, NV 13 namdangit): `bash prep.sh up` — vai trò tạm có quyền cơm nhanh, 2 địa điểm,
người tiếp nhận, mốc check-in 23:59, xoá suất hôm nay. App tpeLocal ở màn chọn phân hệ.
Chạy:   python3 record_app.py            → quay
        python3 record_app.py --try 3 8  → chạy thử bước 3..8
Dựng:   NAME=comnhanh OUT=<thư mục>/huong-dan-dang-ky-com-nhanh-app TITLE='ĐĂNG KÝ CƠM NHANH QUA TPE SMART AGENT' \
        python3 <app-video>/build_app.py
Sau quay: `bash prep.sh down`.
"""
import os, subprocess, sys
sys.path.insert(0, '/Users/dnsnamdang/Documents/DNSMEDIA/websites/hrm-claude-config/hrm/.plans/app-video-huong-dan/video')
from vc import *   # noqa
import vc

HERE = os.path.dirname(os.path.abspath(__file__))

# OCR Vision hay đọc lẫn chữ Kirin giống Latin ("Нúỵ", "хác") ⇒ quy về Latin trước khi so
_CYR = str.maketrans('АВЕКМНОРСТУХаеорсухіјНн', 'ABEKMHOPCTYXaeopcyxijHh')
_nz0 = vc.nz
vc.nz = lambda t: _nz0(t.translate(_CYR))

# Lời ĐỌC (phụ đề giữ nguyên chữ): thuật ngữ tiếng Anh đọc kiểu Anh bằng phiên âm cho giọng HoaiMy (user chọn mẫu 1,
# 29/11), BGĐ đọc đủ "Ban giám đốc". Thứ tự: cụm dài trước.
import re as _re
SPEAK = [
    (r'TPE SMART AGENT', 'ti pi i, xờ mát ây giần'),
    (r'ERP TPE', 'i a pi, ti pi i'),
    (r'\bAGENT\b', 'Ây giần'),
    (r'Face ID', 'phây ai đi'),
    (r'\bAI\b', 'ây ai'),
    (r'BGĐ', 'Ban giám đốc'),
]


def speak(t):
    for a, b in SPEAK:
        t = _re.sub(a, b, t)
    return t


_voice0 = vc.voice
vc.voice = lambda i, say: _voice0(i, speak(say))
NEW_CHAT = (int(os.environ.get('NCX', '374')), int(os.environ.get('NCY', '88')))   # icon "Cuộc trò chuyện mới" góc phải trên
CARD = (0, 150, 402, 840)


def sql(q):
    subprocess.run(['bash', os.path.join(HERE, 'prep.sh'), 'q', q], capture_output=True)


def new_chat():
    tap(*NEW_CHAT)
    wait_text('Xin chào, tôi là')
    w(0.8)
    tap(200, 160)          # ô nhập tự focus khi mở cuộc mới ⇒ chạm vùng trống để ẩn bàn phím
    w(0.6)


def ask_rice():
    tap_text('Đăng ký cơm trưa hôm nay')


CH = ['Mở đầu', 'Mở TPE SMART AGENT', 'Đăng ký suất cơm', 'Đổi địa điểm', 'Hủy và đặt lại', 'Quá giờ ăn', 'Kết']


def S_(ch, say, act=None, **kw):
    return dict(ch=CH[ch], say=say, act=act, **kw)


S = [
    S_(0, 'Xin chào. Các bạn đang xem video hướng dẫn sử dụng Phần mềm quản trị ERP TPE.'),
    S_(0, 'Video này hướng dẫn Ban Giám đốc đăng ký cơm trưa nhanh qua TPE SMART AGENT trên ứng dụng di động: đặt suất, đổi địa điểm, hủy suất, và khi đã quá giờ ăn.'),
    S_(0, 'Không cần vào phân hệ Quản lý cơm, chỉ một chạm ngay trong khung chat.'),
    # Mở AGENT
    S_(1, 'Ở màn chọn phân hệ, bấm TPE SMART AGENT, nằm ngay dưới Trao đổi công việc.',
       lambda: (wait_text('TPE SMART AGENT', area=(0, 300, 402, 420)), hl('TPE SMART AGENT', area=(0, 300, 402, 420), full_row=True, h=60))),
    S_(1, 'Cửa sổ trò chuyện với TPE SMART AGENT mở ra ở màn chào, kèm các câu gợi ý. Câu đầu tiên, có biểu tượng dao dĩa, là Đăng ký cơm trưa hôm nay.',
       lambda: (tap_text('TPE SMART AGENT', area=(0, 300, 402, 420)), wait_text('Xin chào, tôi là'), w(0.6),
                hl('Đăng ký cơm trưa hôm nay', full_row=True, h=40))),
    # Đăng ký
    S_(2, 'Bấm vào câu gợi ý đó. AGENT hỏi anh chị muốn dùng bữa trưa ở đâu, kèm hai địa điểm hành chính đã cấu hình: Phòng ăn VIP, và Tại phòng BGĐ.',
       lambda: (ask_rice(), wait_text('Bấm để đặt'), w(0.4), hl('muốn dùng', full_row=True, h=200))),
    S_(2, 'Thao tác này không gửi câu hỏi tới AI, nên không bị trừ vào số câu hỏi trong ngày.',
       lambda: hl('câu hôm nay', padx=6)),
    S_(2, 'Lúc này đã qua giờ chốt đăng ký của nhân viên. Thẻ ghi rõ điều đó, nhưng Ban Giám đốc vẫn đặt được, và bộ phận bếp được báo ngay.',
       lambda: hl('Đã qua giờ chốt', full_row=True, h=40)),
    S_(2, 'Chọn Phòng ăn VIP.',
       lambda: tap_text('Phòng ăn VIP', area=CARD)),
    S_(2, 'Suất cơm được đặt ngay. AGENT đáp lại bằng lời chào kính ngữ, kèm tấm vé Ban Giám đốc: địa điểm, ngày, giờ đặt, và dấu Đã xác nhận.',
       lambda: (wait_text('BAN GIÁM ĐỐC', area=CARD), w(0.4), hl('BAN GIÁM ĐỐC', full_row=True, h=200))),
    S_(2, 'Suất này vào danh sách đăng ký cơm như suất thông thường, được đánh dấu đặt qua AGENT. Người tiếp nhận đã cấu hình cũng nhận được thông báo.'),
    # Đổi
    S_(3, 'Muốn đổi địa điểm, bạn bấm biểu tượng Cuộc trò chuyện mới ở góc phải trên.',
       lambda: hl(rect=(NEW_CHAT[0] - 22, NEW_CHAT[1] - 22, 44, 44))),
    S_(3, 'Màn chào hiện lại. Bấm lại câu gợi ý Đăng ký cơm trưa hôm nay.',
       lambda: (new_chat(), w(0.6), ask_rice())),
    S_(3, 'AGENT không đặt thêm suất, mà nhắc hôm nay anh chị đã có suất, kèm giờ đặt, và hỏi muốn đổi hay hủy.',
       lambda: (wait_text('hôm nay anh'), w(0.4), hl('hôm nay anh', full_row=True, h=80))),
    S_(3, 'Bấm Đổi. Hai ô địa điểm hiện ra, ô đang đặt ghi Đang chọn.',
       lambda: (tap_btn('Đổi', area=CARD), wait_text('Đang chọn'), w(0.4), hl('Đang chọn', full_row=True, h=40))),
    S_(3, 'Chọn Tại phòng BGĐ. Vé cập nhật địa điểm mới, bếp cũng được báo đổi.',
       lambda: (tap_text('Tại phòng BGĐ', area=(200, 300, 402, 840), nth=0), wait_text('được đặt tại'), w(1.5),
                hl('BAN GIÁM ĐỐC', full_row=True, h=200))),
    # Hủy
    S_(4, 'Muốn hủy suất, bấm Hủy trên vé. Hệ thống hỏi lại cho chắc.',
       lambda: (w(0.8), tap_btn('Hủy', area=CARD), wait_text('Xác nhận hủy suất cơm'))),
    S_(4, 'Bấm Hủy suất để xác nhận.',
       lambda: (tap_btn('Hủy suất', area=(0, 380, 402, 600)), wait_text('đã hủy'))),
    S_(4, 'Suất đã được hủy, bếp được báo lại. Ngay bên dưới, hai ô địa điểm hiện lại để đặt lại nếu cần.',
       lambda: (w(0.4), hl('đã hủy', full_row=True, h=180))),
    S_(4, 'Ví dụ chọn lại Phòng ăn VIP. Suất được đặt lại ngay.',
       lambda: (tap_text('Phòng ăn VIP', area=CARD), wait_text('BAN GIÁM ĐỐC', area=CARD))),
    # Quá giờ ăn
    S_(5, 'Đăng ký cơm nhanh chỉ dùng được tới hạn check in Face ID của bữa trưa, do hành chính thiết lập trong phân hệ Quản lý cơm.',
       lambda: sql("UPDATE rice_settings SET column_value_time='13:20:00' WHERE column_name='regular_time_check_in_face_id';")),
    S_(5, 'Sau mốc đó, bấm câu gợi ý chỉ còn xem được suất hôm nay. Thẻ ghi Đã quá giờ ăn trưa, và không còn nút đặt, đổi hay hủy.',
       lambda: (new_chat(), w(1.0), ask_rice(), wait_text('quá giờ ăn'), w(0.4), hl('quá giờ ăn', full_row=True, h=120))),
    # Kết
    S_(6, 'Đó là các chức năng chính của Đăng ký cơm nhanh qua TPE SMART AGENT trên ứng dụng di động.'),
    S_(6, 'Cảm ơn các bạn đã xem video!'),
]

if __name__ == '__main__':
    if '--try' in sys.argv:
        i = sys.argv.index('--try')
        run(S, 'comnhanh', only=(int(sys.argv[i + 1]), int(sys.argv[i + 2])))
    else:
        run(S, 'comnhanh')
