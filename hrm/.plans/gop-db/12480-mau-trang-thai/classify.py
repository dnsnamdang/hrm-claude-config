"""Phân nhóm tên trạng thái -> mã màu chuẩn (#12480, quy chuẩn chung IV.5)."""
import re, unicodedata
G = {
 'done':  '#16A34A', 'doing': '#2563EB', 'wait': '#D97706', 'warn': '#F59E0B', 'bad': '#DC2626',
 'track': '#0EA5E9', 'close': '#7C3AED', 'draft': '#64748B', 'off': '#6B7280'}
def n(s):
    s = unicodedata.normalize('NFC', s).lower().strip()
    return s.replace('huỷ', 'hủy').replace('khoá', 'khóa').replace('xoá', 'xóa')
RULES = [  # thứ tự quan trọng: cụ thể trước
 ('draft', r'^(nháp|lưu nháp|đang tạo|mới tạo|mới ghi nhận|chờ bắt đầu|mới|tạo mới|chưa gửi)$|^đang tạo'),
 ('off',   r'^(đã )?hủy|^đóng|^đã đóng|hết hiệu lực|^chưa duyệt|không áp dụng|đã thu hồi|^thu hồi'),
 ('bad',   r'từ chối|không duyệt|^dừng|quá hạn|^khóa|^đã khóa|ngừng|trả lại|không đạt|thất bại|lỗi|không có giá|^trượt|^thua'),
 ('warn',  r'sắp (tới|đến) hạn|tạm dừng|cần bổ sung|yêu cầu sửa|cần sửa|chờ bổ sung'),
 ('wait',  r'^chờ|^đợi|đang chờ|^trình duyệt|^gửi duyệt|đã gửi duyệt'),
 ('close', r'chốt|thương thảo|dự toán|trúng thầu'),
 ('track', r'đã phân công|phê duyệt triển khai|đã tạo hợp đồng|đang khảo sát|đã lập'),
 ('doing', r'^đang|^đã gửi|^đã tiếp nhận'),
 ('done',  r'hoàn thành|hoàn tất|^đã duyệt|^duyệt|xử lý xong|^tiếp nhận|^đã |^hoạt động|^đạt|^đã nhập|^đã xuất|^có hiệu lực|^hiệu lực'),
]
def classify(name):
    s = n(name)
    for g, rx in RULES:
        if re.search(rx, s): return g
    return None
