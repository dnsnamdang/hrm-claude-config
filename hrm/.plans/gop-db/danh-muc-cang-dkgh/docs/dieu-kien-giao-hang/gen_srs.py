# -*- coding: utf-8 -*-
"""SRS - Danh mục điều kiện giao hàng (form Danh mục quốc gia, TPE duyệt). Khuôn: ../cang/gen_srs.py.

Nguồn (worktree develop của hrm-client / hrm-api, 08/12/2026):
  FE pages/purchase/shipping-conditions/{index.vue, components/ShippingConditionModal.vue},
     utils/print/list-targets/purchase.js, components/subsystem-menu/purchase.js, middleware/checkPermission.js
  BE Modules/Purchase: Entities/ShippingCondition.php, Services/{ShippingConditionService, PurchaseCatalogService}.php,
     Http/Requests/ShippingConditionRequest.php, app/Rules/CodeChars.php, app/Services/CatalogHistoryService.php
  Phần 5: dò code FE/BE — màn Địa chỉ lấy hàng đọc danh mục điều kiện giao hàng (08/12/2026).
Chạy:  python gen_srs.py          (dựng + Word cập nhật mục lục + PDF out/ + tự kiểm)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', '..', '..', 'danh-muc-kho', 'docs')))
import _lib_win as L  # noqa: E402

TEN = 'Danh mục điều kiện giao hàng'
OUT = os.path.join(HERE, 'SRS - %s.docx' % TEN)
PDF = os.path.join(HERE, 'out', 'SRS - %s.pdf' % TEN)
QN = 'Quản lý điều kiện giao hàng'
DT = 'điều kiện giao hàng'
Q = 'Người dùng có quyền thực hiện chức năng (quyền "%s")' % QN
DK = '1. Người dùng đăng nhập thành công.\n2. Người dùng có quyền "%s".' % QN
TRUOC_LUU = '– Nếu có lỗi kiểm tra → gửi thông báo lỗi theo quy tắc thông báo chung SRS_Các quy tắc chung_VN_1.0, không thực hiện bước After.'
POPUP = 'Modal %s được mở ngay trên màn hình danh sách theo đường dẫn ở trên.'
KHOA_MSG = '"Bản ghi đang bị khoá, vui lòng mở khoá trước khi cập nhật."'
DOI_MSG = '"Trạng thái đã bị thay đổi. Vui lòng load lại trang"'
USED_MSG = '"Điều kiện giao hàng đang được sử dụng, không thể xóa."'
MA_MSG = '"Chỉ gồm chữ không dấu, số, dấu - và _"'

UI6 = ['STT', 'Tên đối tượng', 'Loại', 'Trạng thái', 'Giá trị ban đầu', 'Mô tả']
UI6W = [0.55, 1.35, 0.9, 0.8, 1.0, 2.6]
UI8 = ['STT', 'Tên đối tượng', 'Loại', 'Trạng thái', 'Phạm vi', 'Bắt buộc', 'Giá trị ban đầu', 'Mô tả']
UI8W = [0.55, 1.1, 0.85, 0.75, 0.95, 0.7, 0.9, 2.2]
UI4 = ['STT', 'Tên đối tượng', 'Loại', 'Mô tả']
UI4W = [0.5, 1.6, 1.0, 3.6]
UI7I = ['STT', 'Tên đối tượng', 'Loại', 'Trạng thái', 'Bắt buộc', 'Giá trị ban đầu', 'Mô tả']
UI7IW = [0.55, 1.3, 0.85, 0.8, 0.7, 0.9, 2.6]


def ui(header, rows):
    return [header] + [[str(i + 1)] + r for i, r in enumerate(rows)]


P5 = [
    ('Mua hàng', 'Địa chỉ lấy hàng (ô chọn Điều kiện giao hàng trong cửa sổ Tạo / Sửa, cột Điều kiện giao hàng, cột Mã điều kiện giao hàng của file Import)',
     'Mua hàng => Danh mục => Địa chỉ lấy hàng'),
]

FR = []

# 2.1 Xem danh sách ---------------------------------------------------------------
FR.append({
    'ten': 'Xem danh sách điều kiện giao hàng',
    'qtc': 'Màn Danh sách, Sắp xếp dữ liệu bảng, Phân trang, Cấu hình cột.',
    'gioi_thieu': [
        ['Tên chức năng', 'Xem danh sách điều kiện giao hàng'],
        ['Mô tả', 'Hiển thị toàn bộ điều kiện giao hàng của hệ thống (cả Hoạt động lẫn Khóa), dùng chung cho mọi công ty; có phân trang, sắp xếp và các nút thao tác theo từng dòng.'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK],
        ['Dòng sự kiện chính', '1. Người dùng mở màn Danh mục điều kiện giao hàng theo đường dẫn menu.\n2. Hệ thống tải trang đầu (10 dòng), bản ghi tạo gần nhất ở trên cùng.\n3. Bảng hiển thị dữ liệu, chân bảng ghi "Hiển thị a–b / N".'],
        ['Dòng sự kiện phụ', '• Không có bản ghi khớp → bảng hiện "Không có dữ liệu phù hợp."\n• Lỗi tải dữ liệu → toast "Lỗi khi tải dữ liệu".\n• Hết phiên đăng nhập → hệ thống đưa về màn đăng nhập theo quy tắc chung.\n• Thiếu quyền → menu không hiện; mở thẳng màn thì bị chuyển sang trang không tìm thấy (404).'],
    ],
    'anh': [('01_list', 'Màn Danh mục điều kiện giao hàng lúc mới truy cập')],
    'ui': ui(UI6, [
        ['Tiêu đề bảng', 'Label', 'Hiển thị', 'Danh mục điều kiện giao hàng', 'Tiêu đề khối danh sách và tiêu đề trang.'],
        ['Nút Tạo mới', 'Button', 'Enable / Ẩn', 'Hiển thị', '- Mở cửa sổ "Tạo điều kiện giao hàng" (mục 2.3).\n- Ẩn khi thiếu quyền.'],
        ['Nút In', 'Button', 'Enable', 'Hiển thị', 'Mở cửa sổ xem trước bản in danh sách (mục 2.10).'],
        ['Nút Xuất Excel', 'Button', 'Enable', 'Hiển thị', 'Mở cửa sổ "Chọn trường xuất file" (mục 2.9).'],
        ['Nút Import Excel', 'Button', 'Enable / Ẩn', 'Hiển thị', '- Mở cửa sổ "Import điều kiện giao hàng" (mục 2.8).\n- Ẩn khi thiếu quyền.'],
        ['Nút Cấu hình cột hiển thị', 'Button', 'Enable', 'Hiển thị', 'Biểu tượng cột, mở cửa sổ "Tuỳ chỉnh cột" (mục 2.12).'],
        ['Cột STT', 'Table/Grid', 'Read-only', 'Hiển thị', 'Số thứ tự liên tục qua các trang. Cột khóa, không ẩn được.'],
        ['Cột Mã', 'Table/Grid', 'Read-only', 'Hiển thị', '- Sắp xếp được.\n- Chữ dạng liên kết: bấm vào mở cửa sổ "Xem điều kiện giao hàng" (mục 2.11).\n- Cột khóa, không ẩn được, đứng yên khi cuộn ngang.'],
        ['Cột Tên', 'Table/Grid', 'Read-only', 'Hiển thị', 'Sắp xếp được. Dài thì xuống dòng.'],
        ['Cột Người cập nhật', 'Table/Grid', 'Read-only', 'Ẩn', 'Dạng "Họ tên - Mã phòng ban". Mặc định ẩn, bật ở Tuỳ chỉnh cột.'],
        ['Cột Ngày cập nhật', 'Table/Grid', 'Read-only', 'Ẩn', 'dd/mm/yyyy hh:mm. Sắp xếp được. Mặc định ẩn.'],
        ['Cột Người tạo', 'Table/Grid', 'Read-only', 'Hiển thị', 'Dạng "Họ tên - Mã phòng ban".'],
        ['Cột Ngày tạo', 'Table/Grid', 'Read-only', 'Hiển thị', 'dd/mm/yyyy hh:mm. Sắp xếp được.'],
        ['Cột Trạng thái', 'Table/Grid', 'Read-only', 'Hiển thị', '- "Hoạt động" nền xanh.\n- "Khóa" nền đỏ.'],
        ['Cột Hành động', 'Table/Grid', 'Read-only', 'Hiển thị', '- Sửa: bản ghi Hoạt động, có quyền.\n- Xóa: bản ghi Hoạt động, chưa được phiếu vận chuyển quốc tế nào dùng, có quyền (BR-05).\n- Khóa: bản ghi Hoạt động; Mở khóa: bản ghi đang Khóa (có quyền).\n- Lịch sử: luôn có.\n- Có 4 nút thì hiện 2 nút đầu, các nút còn lại nằm trong nút ba chấm "Hành động khác".\n- Nút không dùng được thì ẩn, không làm mờ. Cột khóa, không ẩn được.'],
        ['Phân trang', 'Table/Grid', 'Enable', '10 dòng/trang', 'Chọn số dòng/trang, chuyển trang; chân bảng "Hiển thị a–b / N".'],
    ]),
    'ui_widths': UI6W,
    'events': [
        ['Mở màn hình', 'System', 'Before:\n– Kiểm tra quyền "%s"; thiếu quyền → menu không hiện, mở thẳng màn thì chuyển sang trang 404.\nAfter:\n– Tải trang 1, bản ghi tạo gần nhất trên cùng.' % QN],
        ['Bấm tiêu đề cột Mã / Tên / Ngày tạo / Ngày cập nhật', 'Click', 'After:\n– Đổi chiều sắp xếp tăng / giảm, tải lại từ trang 1.'],
        ['Chuyển trang / đổi số dòng mỗi trang', 'Click', 'After:\n– Giữ bộ lọc và thứ tự sắp xếp, tải lại dữ liệu; đổi số dòng thì quay về trang 1.'],
        ['Bấm Mã', 'Click', 'After:\n– Mở cửa sổ "Xem điều kiện giao hàng" (mục 2.11).'],
    ],
})

# 2.2 Tìm kiếm và lọc ------------------------------------------------------------
FR.append({
    'ten': 'Tìm kiếm và lọc',
    'qtc': 'Kịch bản tìm kiếm, Bộ lọc, Dropdown, Phân trang.',
    'gioi_thieu': [
        ['Tên chức năng', 'Tìm kiếm và lọc danh sách điều kiện giao hàng'],
        ['Mô tả', 'Thu hẹp danh sách bằng ô tìm kiếm nhanh theo mã hoặc tên và 2 ô lọc: Trạng thái, Người cập nhật (nằm cùng hàng với ô tìm kiếm).'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK + '\n3. Đang ở màn Danh mục điều kiện giao hàng.'],
        ['Dòng sự kiện chính', '1. Người dùng nhập từ khóa rồi bấm Tìm kiếm hoặc Enter; hoặc chọn giá trị ở ô Trạng thái / Người cập nhật.\n2. Hệ thống áp đồng thời mọi điều kiện và tải lại danh sách từ trang 1.'],
        ['Dòng sự kiện phụ', '• Ô tìm nhanh chỉ lọc khi bấm Tìm kiếm / Enter; các ô chọn lọc ngay khi chọn.\n• Không có kết quả → "Không có dữ liệu phù hợp."\n• Bấm Làm mới → xoá mọi điều kiện và tải lại danh sách từ trang 1.\n• Bộ lọc không được giữ khi rời sang màn khác hoặc tải lại trang.'],
    ],
    'anh': [('01_list', 'Khu vực tìm kiếm và lọc ở đầu màn hình')],
    'ui': ui(['STT', 'Tên đối tượng', 'Loại', 'Trạng thái', 'Phạm vi', 'Giá trị ban đầu', 'Mô tả'], [
        ['Ô tìm kiếm nhanh', 'Textbox', 'Enable', 'Chuỗi ký tự', 'Trống', '- Placeholder "Tìm theo mã, tên điều kiện giao hàng".\n- Tìm gần đúng theo Mã HOẶC Tên (chứa chuỗi đã gõ), không phân biệt hoa thường; bỏ khoảng trắng đầu / cuối.'],
        ['Ô Trạng thái', 'Dropdown', 'Enable', 'Hoạt động / Khóa', 'Trống', 'Bỏ trống thì hiện cả hai trạng thái.'],
        ['Ô Người cập nhật', 'Dropdown', 'Enable', 'Danh sách nhân viên', 'Trống', 'Lọc bản ghi có người cập nhật gần nhất là người được chọn.'],
        ['Nút Tìm kiếm', 'Button', 'Enable', '–', '–', 'Áp dụng từ khóa và các ô lọc.'],
        ['Nút Làm mới', 'Button', 'Enable', '–', '–', 'Xoá mọi điều kiện lọc và sắp xếp, tải lại danh sách từ trang 1.'],
    ]),
    'ui_widths': [0.45, 1.25, 0.85, 0.8, 1.05, 0.8, 2.6],
    'events': [
        ['Bấm Tìm kiếm / nhấn Enter ở ô tìm nhanh', 'Click', 'After:\n– Áp đồng thời từ khóa và các ô lọc, tải lại bảng từ trang 1.'],
        ['Chọn giá trị ở ô lọc', 'Change', 'After:\n– Tải lại bảng từ trang 1 theo mọi điều kiện đang có.'],
        ['Bấm Làm mới', 'Click', 'After:\n– Xoá mọi điều kiện, tải lại danh sách đầy đủ từ trang 1.'],
    ],
})

# 2.3 Thêm mới ----------------------------------------------------------------------
FORM_ROWS = [
    ['Mã', 'Textbox', 'Enable', '1–50 ký tự: chữ không dấu, số, - và _', 'Có', 'Trống', '- Placeholder "VD: FOB". Chữ thường tự đổi thành chữ HOA ngay khi gõ.\n- Sai ký tự (dấu cách, có dấu, ký tự đặc biệt): báo đỏ ngay %s.\n- Duy nhất toàn hệ thống (BR-02).\n- Bỏ trống: "Bắt buộc phải nhập".\n- Quá 50 ký tự: "Vui lòng nhập tối đa 50 ký tự."\n- Trùng: "Đã tồn tại trên hệ thống".' % MA_MSG],
    ['Trạng thái', 'Dropdown', 'Enable', 'Hoạt động / Khóa', 'Không', 'Hoạt động', 'Để trống thì lưu là Hoạt động.'],
    ['Tên', 'Textbox', 'Enable', '1–255 ký tự', 'Có', 'Trống', '- Placeholder "Nhập tên điều kiện giao hàng". Bỏ khoảng trắng đầu / cuối khi lưu.\n- Được trùng tên với bản ghi khác.\n- Bỏ trống: "Bắt buộc phải nhập".\n- Quá 255 ký tự: "Vui lòng nhập tối đa 255 ký tự."'],
]
FR.append({
    'ten': 'Thêm mới điều kiện giao hàng', 'uc': 'uc_them',
    'qtc': 'Màn Thêm mới, Validate dữ liệu, Thông báo và UI/UX, Quy tắc ghi lịch sử.',
    'gioi_thieu': [
        ['Tên chức năng', 'Thêm mới điều kiện giao hàng'],
        ['Mô tả', 'Tạo một điều kiện giao hàng mới (vd FOB, CIF) qua cửa sổ nhập liệu.'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK],
        ['Dòng sự kiện chính', '1. Người dùng bấm Tạo mới.\n2. Hệ thống mở cửa sổ "Tạo điều kiện giao hàng", Trạng thái mặc định Hoạt động.\n3. Người dùng nhập Mã, Tên; chọn Trạng thái nếu cần; bấm Lưu.\n4. Hệ thống kiểm tra dữ liệu, ghi bản ghi mới (Mã viết HOA).\n5. Ghi nhận Tạo mới trong lịch sử.\n6. Đóng cửa sổ, tải lại danh sách, báo "Thêm mới thành công."'],
        ['Dòng sự kiện phụ', '• Mã sai ký tự → báo đỏ ngay khi gõ, không lưu được.\n• Thiếu / sai dữ liệu khi Lưu → báo đỏ dưới ô + toast "Bạn chưa nhập đầy đủ thông tin.", cửa sổ không đóng, dữ liệu đã nhập còn nguyên.\n• Bấm "Lưu và tiếp tục" → lưu rồi giữ cửa sổ, các ô về mặc định để nhập tiếp.\n• Bấm Đóng / (x) / bấm ra ngoài: chưa nhập gì thì đóng; đã nhập thì hỏi "Thông tin chưa lưu" (Thoát / Ở lại).'],
        ['Yêu cầu đặc biệt', 'Nút Lưu / Lưu và tiếp tục bị khóa trong lúc đang lưu để tránh tạo trùng.'],
    ],
    'menu_them': ' => Tạo mới {icon:btn_taomoi}',
    'ghi_chu_layout': POPUP % 'Tạo điều kiện giao hàng',
    'anh': [('10_create', 'Cửa sổ Tạo điều kiện giao hàng'), ('11_code_error', 'Mã có ký tự không hợp lệ thì báo đỏ ngay khi gõ (chữ tự viết HOA)'),
            ('18_unsaved', 'Hộp xác nhận Thông tin chưa lưu khi đóng cửa sổ đã nhập dữ liệu')],
    'ui': ui(UI8, FORM_ROWS + [
        ['Nút Lưu', 'Button', 'Enable', '–', '–', '–', 'Lưu rồi đóng cửa sổ.'],
        ['Nút Lưu và tiếp tục', 'Button', 'Enable', '–', '–', '–', 'Lưu rồi giữ cửa sổ, các ô về mặc định.'],
        ['Nút Đóng', 'Button', 'Enable', '–', '–', '–', 'Đóng cửa sổ, không lưu (đã nhập thì hỏi xác nhận).'],
        ['Hộp Thông tin chưa lưu', 'Label', 'Enable / Ẩn', '–', '–', 'Ẩn', '- Nội dung "Bạn có thông tin chưa lưu. Có chắc chắn muốn thoát?"\n- Nút Thoát: đóng không lưu; nút Ở lại: quay về cửa sổ.'],
    ]),
    'ui_widths': UI8W,
    'events': [
        ['Bấm Tạo mới', 'Click', 'Before:\n– Kiểm tra quyền (thiếu quyền thì nút ẩn).\nAfter:\n– Mở cửa sổ với các ô trống, Trạng thái = Hoạt động.'],
        ['Gõ Mã', 'Input', 'After:\n– Đổi chữ thường thành chữ HOA.\n– Kiểm tra ký tự và độ dài ngay, sai thì báo đỏ dưới ô.'],
        ['Bấm Lưu', 'Click', 'Before:\n– Kiểm tra quyền.\nDuring:\n– Kiểm tra Mã bắt buộc, đúng ký tự, tối đa 50, không trùng toàn hệ thống; Tên bắt buộc, tối đa 255 ký tự.\n' + TRUOC_LUU + '\nAfter:\n– Ghi bản ghi (Mã viết HOA), ghi nhận Tạo mới trong lịch sử.\n– Đóng cửa sổ, tải lại danh sách, báo "Thêm mới thành công."'],
        ['Bấm Lưu và tiếp tục', 'Click', 'During:\n– Như nút Lưu.\n' + TRUOC_LUU + '\nAfter:\n– Ghi như nút Lưu, tải lại danh sách, giữ cửa sổ, các ô về mặc định.'],
        ['Bấm Đóng / (x) / bấm ra ngoài', 'Click', 'After:\n– Chưa nhập gì → đóng cửa sổ.\n– Đã nhập → hiện hộp "Thông tin chưa lưu": Thoát thì đóng không lưu, Ở lại thì quay về cửa sổ.'],
    ],
})

# 2.4 Chỉnh sửa ----------------------------------------------------------------------
EDIT_ROWS = [[r[0], r[1], r[2], r[3], r[4], 'Dữ liệu hiện tại', r[6]] for r in FORM_ROWS]
EDIT_ROWS[1] = ['Trạng thái', 'Dropdown', 'Enable', 'Hoạt động / Khóa', 'Không', 'Dữ liệu hiện tại',
                'Chọn Khóa rồi Lưu = khóa bản ghi; lịch sử ghi riêng mốc Khóa (BR-06).']
FR.append({
    'ten': 'Chỉnh sửa điều kiện giao hàng', 'uc': 'uc_sua',
    'qtc': 'Validate dữ liệu, Thông báo, Quy định chung về danh mục, Quy tắc ghi lịch sử.',
    'gioi_thieu': [
        ['Tên chức năng', 'Chỉnh sửa điều kiện giao hàng'],
        ['Mô tả', 'Sửa Mã, Tên và Trạng thái của điều kiện giao hàng đang Hoạt động.'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK + '\n3. Bản ghi đang Hoạt động.'],
        ['Dòng sự kiện chính', '1. Người dùng bấm Sửa ở cột Hành động.\n2. Hệ thống mở cửa sổ "Sửa điều kiện giao hàng" với dữ liệu hiện tại.\n3. Người dùng sửa và bấm Lưu.\n4. Hệ thống kiểm tra, ghi thay đổi.\n5. Ghi nhận Thay đổi thông tin (đổi Trạng thái ghi riêng mốc Khóa / Mở khóa) trong lịch sử.\n6. Đóng cửa sổ, tải lại danh sách, báo "Cập nhật thành công."'],
        ['Dòng sự kiện phụ', '• Giữ nguyên Mã của chính bản ghi → không báo trùng.\n• Bản ghi vừa bị người khác khóa → báo %s.\n• Bản ghi vừa bị người khác xóa → báo %s.\n• Bấm Đóng khi đã sửa → hỏi "Thông tin chưa lưu".' % (KHOA_MSG, DOI_MSG)],
    ],
    'menu_them': ' => Sửa {icon:btn_sua}',
    'ghi_chu_layout': POPUP % 'Sửa điều kiện giao hàng',
    'anh': [('12_edit', 'Cửa sổ Sửa điều kiện giao hàng')],
    'ui': ui(UI8, EDIT_ROWS + [
        ['Nút Lưu', 'Button', 'Enable', '–', '–', '–', 'Lưu thay đổi rồi đóng cửa sổ.'],
        ['Nút Đóng', 'Button', 'Enable', '–', '–', '–', 'Đóng không lưu (đã sửa thì hỏi xác nhận). Cửa sổ Sửa không có nút Lưu và tiếp tục.'],
    ]),
    'ui_widths': UI8W,
    'events': [
        ['Bấm Sửa', 'Click', 'Before:\n– Nút chỉ hiện khi bản ghi Hoạt động và người dùng có quyền.\nAfter:\n– Tải dữ liệu, mở cửa sổ; bản ghi không còn → báo %s, đóng cửa sổ.' % DOI_MSG],
        ['Bấm Lưu', 'Click', 'Before:\n– Kiểm tra quyền; bản ghi phải đang Hoạt động (đang Khóa → %s).\nDuring:\n– Kiểm tra như Thêm mới (bỏ qua trùng Mã với chính bản ghi).\n' % KHOA_MSG + TRUOC_LUU + '\nAfter:\n– Ghi thay đổi, ghi nhận Thay đổi thông tin / Khóa trong lịch sử.\n– Đóng cửa sổ, tải lại danh sách, báo "Cập nhật thành công."'],
        ['Bấm Đóng / (x) / bấm ra ngoài', 'Click', 'After:\n– Chưa đổi gì → đóng; đã đổi → hỏi "Thông tin chưa lưu" (Thoát / Ở lại).'],
    ],
})

# 2.5 Xóa ------------------------------------------------------------------------------
FR.append({
    'ten': 'Xóa điều kiện giao hàng', 'uc': 'uc_xoa',
    'qtc': 'Quy tắc Xóa, Thông báo, Quy định chung về danh mục, Quy tắc ghi lịch sử.',
    'gioi_thieu': [
        ['Tên chức năng', 'Xóa điều kiện giao hàng'],
        ['Mô tả', 'Xóa hẳn điều kiện giao hàng đang Hoạt động và chưa được phiếu vận chuyển quốc tế nào chọn (BR-05).'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK + '\n3. Bản ghi đang Hoạt động, chưa được phiếu vận chuyển nào dùng.'],
        ['Dòng sự kiện chính', '1. Người dùng bấm Xóa ở cột Hành động.\n2. Hệ thống hiện hộp "Xóa điều kiện giao hàng": "Bạn có chắc muốn xóa điều kiện giao hàng "<Mã> - <Tên>"?"\n3. Người dùng bấm Xóa.\n4. Hệ thống ghi nhận Xóa trong lịch sử, xóa hẳn bản ghi.\n5. Tải lại danh sách, báo "Xóa thành công."'],
        ['Dòng sự kiện phụ', '• Bấm Hủy → đóng hộp, không thay đổi.\n• Bản ghi vừa bị khóa → %s\n• Bản ghi vừa được phiếu vận chuyển dùng → %s\n• Bản ghi vừa bị người khác xóa → %s.' % (KHOA_MSG, USED_MSG, DOI_MSG)],
    ],
    'menu_them': ' => Xóa {icon:btn_xoa}',
    'ghi_chu_layout': POPUP % 'Xóa điều kiện giao hàng',
    'anh': [('13_delete', 'Hộp xác nhận xóa điều kiện giao hàng')],
    'ui': ui(UI4, [
        ['Nút Xóa (cột Hành động)', 'Button', 'Biểu tượng thùng rác; chỉ hiện khi bản ghi Hoạt động, chưa được dùng và người dùng có quyền.'],
        ['Tiêu đề hộp', 'Label', '"Xóa điều kiện giao hàng".'],
        ['Nội dung', 'Label', '"Bạn có chắc muốn xóa điều kiện giao hàng "<Mã> - <Tên>"?"'],
        ['Nút Xóa', 'Button', 'Xác nhận xóa.'],
        ['Nút Hủy', 'Button', 'Đóng hộp, không xóa.'],
    ]),
    'ui_widths': UI4W,
    'events': [
        ['Bấm Xóa ở cột Hành động', 'Click', 'After:\n– Hiện hộp xác nhận kèm Mã - Tên.'],
        ['Bấm Xóa trong hộp', 'Click', 'Before:\n– Kiểm tra quyền; bản ghi đang Khóa → %s.\nDuring:\n– Bản ghi phải còn tồn tại, đang Hoạt động và chưa được phiếu vận chuyển nào dùng.\n' % KHOA_MSG + TRUOC_LUU + '\nAfter:\n– Ghi nhận Xóa trong lịch sử, xóa hẳn bản ghi.\n– Đóng hộp, tải lại danh sách, báo "Xóa thành công."'],
        ['Bấm Hủy', 'Click', 'After:\n– Đóng hộp, không thay đổi.'],
    ],
})

# 2.6 Khóa / Mở khóa ------------------------------------------------------------------
FR.append({
    'ten': 'Khóa / Mở khóa điều kiện giao hàng', 'uc': 'uc_khoa',
    'qtc': 'Quy tắc Khóa/Mở khóa, Thông báo, Quy định chung về danh mục, Quy tắc ghi lịch sử.',
    'gioi_thieu': [
        ['Tên chức năng', 'Khóa / Mở khóa điều kiện giao hàng'],
        ['Mô tả', 'Đổi trạng thái giữa Hoạt động và Khóa. Khóa được cả bản ghi đã được phiếu vận chuyển dùng; bản ghi Khóa vẫn nằm trong danh mục nhưng không chọn được ở dòng mới của màn Địa chỉ lấy hàng (BR-06).'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK + '\n3. Khóa: bản ghi Hoạt động. Mở khóa: bản ghi đang Khóa.'],
        ['Dòng sự kiện chính', '1. Người dùng chọn Khóa (hoặc Mở khóa) ở cột Hành động.\n2. Hệ thống hiện hộp "Khóa điều kiện giao hàng" / "Mở khóa điều kiện giao hàng" kèm Mã - Tên.\n3. Người dùng bấm Khóa / Mở khóa.\n4. Hệ thống đổi trạng thái, ghi nhận Khóa / Mở khóa trong lịch sử.\n5. Tải lại danh sách, báo "Khóa thành công." / "Mở khóa thành công."'],
        ['Dòng sự kiện phụ', '• Bấm Hủy → không thay đổi.\n• Bản ghi đã bị người khác đổi sang trạng thái đích hoặc đã bị xóa → %s.\n• Sau khi Khóa: nút Sửa, Xóa ẩn, chỉ còn Mở khóa và Lịch sử; sau khi Mở khóa: nút Sửa hiện lại.' % DOI_MSG],
    ],
    'menu_them': ' => Khóa {icon:btn_khoa_row} / Mở khóa {icon:btn_mokhoa_row}',
    'ghi_chu_layout': POPUP % 'Khóa / Mở khóa điều kiện giao hàng',
    'anh': [('14_lock', 'Hộp xác nhận khóa điều kiện giao hàng'), ('15_unlock', 'Hộp xác nhận mở khóa điều kiện giao hàng')],
    'ui': ui(UI4, [
        ['Nút Khóa (cột Hành động)', 'Button', '- Biểu tượng ổ khóa; hiện khi bản ghi Hoạt động, có quyền.\n- Dòng có nút Xóa thì Khóa nằm trong nút ba chấm "Hành động khác".'],
        ['Nút Mở khóa (cột Hành động)', 'Button', 'Biểu tượng ổ khóa mở; hiện khi bản ghi đang Khóa, có quyền.'],
        ['Tiêu đề hộp', 'Label', '"Khóa điều kiện giao hàng" hoặc "Mở khóa điều kiện giao hàng".'],
        ['Nội dung', 'Label', '"Bạn có chắc muốn khóa điều kiện giao hàng "<Mã> - <Tên>"?" / "Bạn có chắc muốn mở khóa điều kiện giao hàng "<Mã> - <Tên>"?"'],
        ['Nút Khóa / Mở khóa', 'Button', 'Xác nhận đổi trạng thái.'],
        ['Nút Hủy', 'Button', 'Đóng hộp, không thay đổi.'],
    ]),
    'ui_widths': UI4W,
    'events': [
        ['Chọn Khóa / Mở khóa', 'Click', 'After:\n– Hiện hộp xác nhận kèm Mã - Tên.'],
        ['Bấm Khóa / Mở khóa trong hộp', 'Click', 'Before:\n– Kiểm tra quyền.\nDuring:\n– Bản ghi không còn hoặc đã ở trạng thái đích → %s.\n' % DOI_MSG + TRUOC_LUU + '\nAfter:\n– Đổi trạng thái, ghi nhận Khóa / Mở khóa trong lịch sử, tải lại danh sách, báo thành công.'],
        ['Bấm Hủy', 'Click', 'After:\n– Đóng hộp, không thay đổi.'],
    ],
})

# 2.7 Lịch sử -------------------------------------------------------------------------
FR.append({
    'ten': 'Xem lịch sử thay đổi',
    'qtc': 'Quy tắc ghi lịch sử và hiển thị lịch sử.',
    'gioi_thieu': [
        ['Tên chức năng', 'Xem lịch sử thay đổi điều kiện giao hàng'],
        ['Mô tả', 'Liệt kê các lần thao tác trên một điều kiện giao hàng (Tạo mới, Thay đổi thông tin, Khóa, Mở khóa), mới nhất ở trên, kèm người thực hiện, thời điểm, giá trị cũ → mới.'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK],
        ['Dòng sự kiện chính', '1. Người dùng bấm Lịch sử ở cột Hành động (hoặc Xem lịch sử trong cửa sổ Xem điều kiện giao hàng).\n2. Hệ thống mở cửa sổ "Lịch sử thay đổi: <Mã>" và liệt kê các mốc.'],
        ['Dòng sự kiện phụ', '• Lọc theo Loại hành động, Người thực hiện, Từ ngày / Đến ngày bằng nút Bộ lọc trong cửa sổ.\n• Các trường được ghi: Mã, Tên, Trạng thái (BR-07).'],
    ],
    'menu_them': ' => Lịch sử {icon:btn_lichsu_row}',
    'ghi_chu_layout': POPUP % 'Lịch sử thay đổi',
    'anh': [('16_history', 'Cửa sổ Lịch sử thay đổi của điều kiện giao hàng')],
    'ui': ui(UI6, [
        ['Nút Lịch sử (cột Hành động)', 'Button', 'Enable', 'Hiển thị', 'Luôn có ở mọi dòng (kể cả bản ghi Khóa); dòng có 4 nút thì nằm trong nút ba chấm.'],
        ['Tiêu đề cửa sổ', 'Label', 'Hiển thị', 'Lịch sử thay đổi: <Mã>', ''],
        ['Nút Bộ lọc', 'Button', 'Enable', 'Thu gọn', 'Mở các ô lọc Loại hành động, Người thực hiện, Từ ngày, Đến ngày.'],
        ['Danh sách mốc', 'Table/Grid', 'Read-only', 'Theo dữ liệu', '- Mỗi mốc: thời điểm dd/mm/yyyy hh:mm, loại hành động (Tạo mới / Thay đổi thông tin / Thay đổi trạng thái), "Người thực hiện: Họ tên — Phòng ban".\n- Dòng thay đổi: "<Trường>: giá trị cũ → giá trị mới".\n- Chưa có dữ liệu: "Chưa có lịch sử thao tác nào."'],
        ['Nút Đóng', 'Button', 'Enable', 'Hiển thị', 'Đóng cửa sổ.'],
    ]),
    'ui_widths': UI6W,
    'events': [
        ['Bấm Lịch sử', 'Click', 'After:\n– Tải lịch sử của bản ghi, mới nhất trên cùng.'],
        ['Chọn điều kiện ở Bộ lọc', 'Change', 'After:\n– Lọc lại các mốc; không có mốc khớp → "Không có lịch sử phù hợp bộ lọc."'],
        ['Bấm Đóng', 'Click', 'After:\n– Đóng cửa sổ.'],
    ],
})

# 2.8 Import -------------------------------------------------------------------------
FR.append({
    'ten': 'Import điều kiện giao hàng từ file Excel', 'uc': 'uc_import',
    'qtc': 'Quy tắc Import file, Validate dữ liệu, Thông báo.',
    'gioi_thieu': [
        ['Tên chức năng', 'Import điều kiện giao hàng từ file Excel'],
        ['Mô tả', 'Tạo nhiều điều kiện giao hàng từ file Excel theo file mẫu. Mỗi dòng được kiểm tra và ghi như khi Tạo mới (ghi lịch sử Tạo mới) (BR-08).'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK],
        ['Dòng sự kiện chính', '1. Người dùng bấm Import Excel, hệ thống mở cửa sổ "Import điều kiện giao hàng".\n2. Bấm Tải file mẫu (Mau_import_dieu_kien_giao_hang.xlsx), điền dữ liệu.\n3. Bấm Chọn file Excel, chọn file, bấm Load lên bảng: dữ liệu hiện ở bảng xem trước, ô Tổng = số dòng.\n4. Bấm Validate: hệ thống kiểm tra từng dòng (chưa ghi dữ liệu), hiện Tổng / Hợp lệ / Lỗi; dòng lỗi tô đỏ kèm lý do.\n5. Sửa dòng lỗi rồi Validate lại, hoặc bấm Bỏ dòng lỗi.\n6. Khi không còn dòng lỗi, bấm Import: hệ thống kiểm lại và ghi từng dòng (Mã viết HOA), ghi nhận Tạo mới trong lịch sử, báo "Import thành công N điều kiện giao hàng.", tải lại danh sách.'],
        ['Dòng sự kiện phụ', '• File quá 500 dòng dữ liệu → "File có X dòng dữ liệu, vượt quá giới hạn 500 dòng mỗi lần import. Vui lòng tách file và import nhiều lần."\n• Dòng vừa bị trùng Mã với bản ghi người khác tạo trong lúc Import → bị bỏ qua, hiện bảng kết quả kèm lý do.\n• Bấm Xoá trạng thái validate để sửa lại cả dòng đã khóa.\n• Bấm Làm mới để làm lại từ đầu; Đóng để thoát.'],
    ],
    'menu_them': ' => Import Excel {icon:btn_import}',
    'ghi_chu_layout': POPUP % 'Import điều kiện giao hàng',
    'anh': [('21_import_open', 'Cửa sổ Import điều kiện giao hàng khi vừa mở'), ('22_import_loaded', 'Dữ liệu sau khi Load lên bảng'),
            ('23_import_validated', 'Kết quả Validate — dòng lỗi nêu rõ lý do')],
    'ui': ui(UI7I, [
        ['Nút Chọn file Excel', 'Button', 'Enable', '–', '–', 'Chọn file .xlsx / .xls, hiện tên file bên cạnh.'],
        ['Nút Tải file mẫu', 'Button', 'Enable', '–', '–', 'Tải Mau_import_dieu_kien_giao_hang.xlsx: dòng 1 tên cột (cột bắt buộc có *), dòng 2 hướng dẫn, 2 dòng dữ liệu mẫu (FOB, CIF).'],
        ['Nút Load lên bảng', 'Button', 'Enable / Disable', '–', 'Disable', 'Bấm được khi đã chọn file; đọc file lên bảng xem trước.'],
        ['Nút Validate', 'Button', 'Enable / Disable', '–', 'Disable', 'Bấm được khi bảng có dữ liệu; kiểm tra từng dòng, chưa ghi dữ liệu.'],
        ['Nút Import', 'Button', 'Enable / Disable', '–', 'Disable', 'Chỉ bấm được khi đã Validate, còn ≥ 1 dòng hợp lệ và KHÔNG còn dòng lỗi.'],
        ['Ô Tổng / Hợp lệ / Lỗi', 'Label', 'Read-only', '–', 'Tổng: 0', 'Tổng hiện sau Load; Hợp lệ, Lỗi hiện sau Validate.'],
        ['Cột Mã *', 'Table/Grid', 'Enable', 'Có', 'Theo file', '- Tối đa 50 ký tự, chữ không dấu, số, - và _; tự viết HOA.\n- Lỗi: "Mã không được để trống", "Mã chỉ gồm chữ không dấu, số, dấu - và _", "Mã tối đa 50 ký tự", "Mã đã tồn tại trong hệ thống", "Mã bị trùng với dòng n trong file".'],
        ['Cột Tên *', 'Table/Grid', 'Enable', 'Có', 'Theo file', '- Tối đa 255 ký tự.\n- Lỗi: "Tên không được để trống", "Tên tối đa 255 ký tự".'],
        ['Cột Trạng thái', 'Table/Grid', 'Enable', 'Không', 'Theo file', '- Hoạt động / Khóa; để trống = Hoạt động.\n- Sai: "Trạng thái chỉ nhận "Hoạt động" hoặc "Khóa"".'],
        ['Nút Bỏ dòng lỗi', 'Button', 'Enable', '–', '–', 'Loại các dòng lỗi khỏi bảng xem trước.'],
        ['Nút Xoá trạng thái validate', 'Button', 'Enable', '–', '–', 'Mở khóa mọi dòng để sửa lại, phải Validate lại.'],
        ['Nút Đóng', 'Button', 'Enable', '–', '–', 'Đóng cửa sổ.'],
        ['Nút Làm mới', 'Button', 'Enable', '–', '–', 'Xoá file và bảng, làm lại từ đầu.'],
    ]),
    'ui_widths': UI7IW,
    'events': [
        ['Bấm Load lên bảng', 'Click', 'During:\n– Chưa chọn file → "Vui lòng chọn file Excel trước."\n– File không có dòng dữ liệu → "Không có dòng dữ liệu hợp lệ."\n– Quá 500 dòng → báo giới hạn 500 dòng.\nAfter:\n– Hiện dữ liệu lên bảng xem trước, ô Tổng = số dòng.'],
        ['Bấm Validate', 'Click', 'Before:\n– Kiểm tra quyền.\nDuring:\n– Mỗi dòng kiểm như Tạo mới, cộng trùng Mã giữa các dòng trong file.\nAfter:\n– Hiện Tổng / Hợp lệ / Lỗi, toast "Validate xong: X hợp lệ, Y không hợp lệ" (hoặc "Validate thành công"); dòng lỗi tô đỏ kèm lý do.'],
        ['Bấm Import', 'Click', 'Before:\n– Đã Validate, không còn dòng lỗi.\nDuring:\n– Hệ thống kiểm lại từng dòng ngay trước khi ghi.\n' + TRUOC_LUU + '\nAfter:\n– Ghi từng dòng như Tạo mới, ghi nhận Tạo mới trong lịch sử.\n– Báo "Import thành công N điều kiện giao hàng.", đóng cửa sổ, tải lại danh sách; có dòng bị bỏ qua thì hiện bảng kết quả.'],
        ['Bấm Bỏ dòng lỗi / Xoá trạng thái validate', 'Click', 'After:\n– Bỏ dòng lỗi khỏi bảng / mở khóa các dòng để sửa.'],
        ['Bấm Đóng / Làm mới', 'Click', 'After:\n– Đóng cửa sổ / xoá dữ liệu đang xem để làm lại.'],
    ],
})

# 2.9 Xuất Excel ----------------------------------------------------------------------
EXPORT_FIELDS = ['Mã', 'Tên', 'Người tạo', 'Ngày tạo', 'Trạng thái', 'Người cập nhật', 'Ngày cập nhật']
FR.append({
    'ten': 'Xuất danh sách ra Excel', 'uc': 'uc_xuat',
    'qtc': 'Quy tắc Excel, Cấu hình cột.',
    'gioi_thieu': [
        ['Tên chức năng', 'Xuất danh sách điều kiện giao hàng ra Excel'],
        ['Mô tả', 'Xuất toàn bộ bản ghi khớp bộ lọc đang áp dụng (mọi trang, đúng thứ tự đang sắp xếp) ra file Excel; người dùng chọn trường và thứ tự cột (BR-09).'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK],
        ['Dòng sự kiện chính', '1. Người dùng lọc danh sách (nếu cần), bấm Xuất Excel.\n2. Hệ thống mở cửa sổ "Chọn trường xuất file", tích sẵn các cột đang hiện trên bảng.\n3. Người dùng tích / bỏ tích, kéo ☰ đổi thứ tự rồi bấm Xuất file.\n4. Hệ thống tải file danh_muc_dieu_kien_giao_hang.xlsx, báo "Xuất Excel thành công."'],
        ['Dòng sự kiện phụ', '• Bỏ chọn hết trường → nút Xuất file không bấm được.\n• Kết quả rỗng vẫn xuất file (tiêu đề + tên cột).\n• Lỗi hệ thống → "Lỗi khi xuất Excel".'],
    ],
    'menu_them': ' => Xuất Excel {icon:btn_xuatexcel}',
    'ghi_chu_layout': POPUP % 'Chọn trường xuất file',
    'anh': [('20_export', 'Cửa sổ Chọn trường xuất file')],
    'ui': ui(UI6, [
        ['Dòng hướng dẫn', 'Label', 'Hiển thị', '–', '"Tích chọn trường cần xuất, kéo ☰ để đổi thứ tự cột trong file."'],
        ['Danh sách trường', 'Table/Grid', 'Enable', 'Tích theo cột đang hiện', '%d trường: %s. Mỗi trường có ô tích và biểu tượng ☰ kéo đổi vị trí.' % (len(EXPORT_FIELDS), ', '.join(EXPORT_FIELDS))],
        ['Nút Chọn tất cả', 'Button', 'Enable', '–', 'Tích mọi trường.'],
        ['Nút Bỏ chọn hết', 'Button', 'Enable', '–', 'Bỏ tích mọi trường.'],
        ['Dòng đếm', 'Label', 'Hiển thị', 'Đang chọn x/%d trường' % len(EXPORT_FIELDS), ''],
        ['Nút Xuất file', 'Button', 'Enable / Disable', 'Enable', 'Tải file; không bấm được khi không còn trường nào được chọn.'],
        ['Nút Đóng', 'Button', 'Enable', '–', 'Đóng cửa sổ, không xuất.'],
    ]),
    'ui_widths': UI6W,
    'events': [
        ['Bấm Xuất Excel', 'Click', 'After:\n– Mở cửa sổ, tích sẵn theo cột đang hiện.'],
        ['Bấm Xuất file', 'Click', 'Before:\n– Kiểm tra quyền.\n' + TRUOC_LUU + '\nAfter:\n– Tải file danh_muc_dieu_kien_giao_hang.xlsx: tiêu đề "Danh mục điều kiện giao hàng", cột theo thứ tự đã chọn, mọi dòng khớp bộ lọc; báo "Xuất Excel thành công."'],
        ['Bấm Đóng', 'Click', 'After:\n– Đóng cửa sổ.'],
    ],
})

# 2.10 In danh sách ---------------------------------------------------------------------
FR.append({
    'ten': 'In danh sách điều kiện giao hàng', 'uc': 'uc_in',
    'qtc': 'Quy tắc In, Bộ lọc.',
    'gioi_thieu': [
        ['Tên chức năng', 'In danh sách điều kiện giao hàng'],
        ['Mô tả', 'Xem trước và in danh sách theo bộ lọc, thứ tự sắp xếp đang áp dụng trên màn (mọi trang, tối đa 2.000 dòng) (BR-10).'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK],
        ['Dòng sự kiện chính', '1. Người dùng lọc danh sách (nếu cần), bấm In.\n2. Hệ thống mở cửa sổ xem trước bản in "DANH MỤC ĐIỀU KIỆN GIAO HÀNG" chia theo trang A4.\n3. Người dùng bấm In trong cửa sổ để mở hộp thoại in của trình duyệt.'],
        ['Dòng sự kiện phụ', '• Danh sách rỗng → bản in chỉ có tiêu đề và dòng tên cột.\n• Bấm nút × → đóng cửa sổ xem trước, không in.'],
    ],
    'menu_them': ' => In {icon:btn_in}',
    'ghi_chu_layout': POPUP % 'xem trước bản in',
    'anh': [('19_print', 'Cửa sổ xem trước bản in danh sách điều kiện giao hàng')],
    'ui': ui(UI6, [
        ['Tiêu đề cửa sổ', 'Label', 'Hiển thị', 'Xem trước: DANH MỤC ĐIỀU KIỆN GIAO HÀNG', ''],
        ['Tiêu đề bản in', 'Label', 'Hiển thị', 'DANH MỤC ĐIỀU KIỆN GIAO HÀNG', 'Dưới phần tiêu đề công ty (logo, tên, địa chỉ) của người in theo quy tắc in chung.'],
        ['Bảng in', 'Table/Grid', 'Read-only', 'Theo bộ lọc', '6 cột: STT, Mã, Tên, Người tạo, Ngày tạo, Trạng thái.'],
        ['Nút In', 'Button', 'Enable', 'Hiển thị', 'Mở hộp thoại in của trình duyệt.'],
        ['Nút × (góc phải)', 'Button', 'Enable', 'Hiển thị', 'Đóng cửa sổ xem trước, không in.'],
    ]),
    'ui_widths': UI6W,
    'events': [
        ['Bấm In (thanh công cụ)', 'Click', 'After:\n– Lấy dữ liệu theo bộ lọc và thứ tự sắp xếp đang áp, dựng bản in, mở cửa sổ xem trước.'],
        ['Bấm In trong cửa sổ', 'Click', 'After:\n– Mở hộp thoại in của trình duyệt.'],
        ['Bấm nút ×', 'Click', 'After:\n– Đóng cửa sổ xem trước.'],
    ],
})

# 2.11 Xem chi tiết ----------------------------------------------------------------------
FR.append({
    'ten': 'Xem chi tiết điều kiện giao hàng', 'uc': 'uc_xem',
    'qtc': 'Màn Xem chi tiết, Phân quyền.',
    'gioi_thieu': [
        ['Tên chức năng', 'Xem chi tiết điều kiện giao hàng'],
        ['Mô tả', 'Xem thông tin một điều kiện giao hàng ở chế độ chỉ đọc, kèm khối Lịch sử.'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK],
        ['Dòng sự kiện chính', '1. Người dùng bấm vào Mã trên bảng.\n2. Hệ thống mở cửa sổ "Xem điều kiện giao hàng", mọi ô chỉ đọc.\n3. Bấm Xem lịch sử để mở khối Lịch sử ngay trong cửa sổ.'],
        ['Dòng sự kiện phụ', '• Bản ghi vừa bị xoá → báo %s, đóng cửa sổ.' % DOI_MSG],
    ],
    'menu_them': ' => Bấm Mã',
    'ghi_chu_layout': POPUP % 'Xem điều kiện giao hàng',
    'anh': [('17_detail', 'Cửa sổ Xem điều kiện giao hàng ở chế độ chỉ đọc'),
            ('17b_detail_history', 'Khối Lịch sử trong cửa sổ Xem điều kiện giao hàng')],
    'ui': ui(UI6, [
        ['Mã', 'Textbox', 'Read-only', 'Dữ liệu hiện tại', ''],
        ['Trạng thái', 'Dropdown', 'Read-only', 'Dữ liệu hiện tại', ''],
        ['Tên', 'Textbox', 'Read-only', 'Dữ liệu hiện tại', ''],
        ['Khối Lịch sử', 'Table/Grid', 'Enable', 'Thu gọn', '- Nút Xem lịch sử mở khối, hiện các mốc.\n- Lọc mốc như mục 2.7.'],
        ['Nút Đóng', 'Button', 'Enable', 'Hiển thị', 'Đóng cửa sổ. Không có nút Lưu.'],
    ]),
    'ui_widths': UI6W,
    'events': [
        ['Bấm Mã', 'Click', 'After:\n– Tải dữ liệu, mở cửa sổ chỉ đọc.'],
        ['Bấm Xem lịch sử', 'Click', 'After:\n– Mở khối Lịch sử, tải các mốc.'],
        ['Bấm Đóng', 'Click', 'After:\n– Đóng cửa sổ.'],
    ],
})

# 2.12 Tùy chỉnh cột ---------------------------------------------------------------------
FR.append({
    'ten': 'Tùy chỉnh cột hiển thị',
    'qtc': 'Tùy chỉnh cột.',
    'gioi_thieu': [
        ['Tên chức năng', 'Tùy chỉnh cột hiển thị'],
        ['Mô tả', 'Ẩn / hiện và đổi thứ tự các cột của bảng danh sách; cấu hình lưu theo từng người dùng.'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK],
        ['Dòng sự kiện chính', '1. Người dùng bấm Cấu hình cột hiển thị.\n2. Hệ thống mở cửa sổ "Tuỳ chỉnh cột".\n3. Người dùng tích / bỏ tích, kéo ☰ đổi thứ tự, bấm Lưu.\n4. Hệ thống áp dụng lên bảng, lưu cấu hình, báo "Cập nhật thành công".'],
        ['Dòng sự kiện phụ', '• Cột STT, Mã, Hành động là cột khóa: không bỏ tích, không kéo được.\n• Bấm Đóng → bỏ các thay đổi vừa chỉnh.'],
    ],
    'menu_them': ' => Cấu hình cột hiển thị {icon:btn_cauhinhcot}',
    'ghi_chu_layout': POPUP % 'Tuỳ chỉnh cột',
    'anh': [('25_colcfg', 'Cửa sổ Tuỳ chỉnh cột — STT, Mã, Hành động bị khóa')],
    'ui': ui(UI6, [
        ['Dòng hướng dẫn', 'Label', 'Hiển thị', '–', '"Tích chọn cột cần hiển thị, kéo ☰ để đổi thứ tự cột trên bảng."'],
        ['Danh sách cột', 'Table/Grid', 'Enable', 'Theo cấu hình đã lưu', '9 cột theo thứ tự trên bảng. Mặc định ẩn: Người cập nhật, Ngày cập nhật.'],
        ['Cột khóa', 'Table/Grid', 'Disable', 'Luôn tích', 'STT, Mã, Hành động: ô tích xám kèm biểu tượng khóa, không ẩn và không đổi vị trí được.'],
        ['Nút Chọn tất cả / Bỏ chọn hết', 'Button', 'Enable', '–', 'Tích / bỏ tích mọi cột (trừ cột khóa).'],
        ['Dòng đếm', 'Label', 'Hiển thị', 'Đang chọn x/9 cột', ''],
        ['Nút Lưu', 'Button', 'Enable', '–', 'Áp dụng và lưu cấu hình cho người dùng; báo "Cập nhật thành công".'],
        ['Nút Đóng', 'Button', 'Enable', '–', 'Đóng, bỏ thay đổi.'],
    ]),
    'ui_widths': UI6W,
    'events': [
        ['Bấm Cấu hình cột hiển thị', 'Click', 'After:\n– Mở cửa sổ theo cấu hình đang dùng.'],
        ['Tích / bỏ tích, kéo ☰', 'Drag', 'After:\n– Đổi trạng thái hiện / thứ tự trong cửa sổ (chưa áp dụng).'],
        ['Bấm Lưu', 'Click', 'After:\n– Áp dụng lên bảng, lưu cấu hình theo người dùng, báo "Cập nhật thành công".'],
        ['Bấm Đóng', 'Click', 'After:\n– Đóng, không áp dụng.'],
    ],
})

FR_NAMES = ['FR-%02d %s' % (i + 1, f['ten']) for i, f in enumerate(FR)]

S = {
    'ten': TEN,
    'menu': [('Mua hàng', 'menu_phanhe'), ('Danh mục', 'menu_nhom'), ('Điều kiện giao hàng', 'menu_muc')],
    'muc_dich': [
        'Là căn cứ nghiệm thu chức năng.',
        'Phạm vi: quản lý danh mục điều kiện giao hàng (điều kiện thương mại quốc tế như FOB, CIF, DAP…) dùng chung toàn hệ thống — xem, tìm kiếm, thêm, sửa, xóa, khóa / mở khóa, lịch sử, import, xuất Excel, in.',
        'Dữ liệu được dùng làm danh sách chọn Điều kiện giao hàng ở màn Địa chỉ lấy hàng và ở phiếu vận chuyển quốc tế của đơn đặt hàng.',
        'Làm rõ các ràng buộc quan trọng: Mã viết HOA, chỉ gồm chữ không dấu, số, - và _, duy nhất toàn hệ thống; chỉ xóa được bản ghi chưa được phiếu vận chuyển dùng; bản ghi Khóa không sửa / xóa được.',
    ],
    'thuat_ngu': [
        ['Điều kiện giao hàng', 'Điều kiện thương mại quốc tế quy định trách nhiệm, chi phí và rủi ro giữa người bán và người mua (vd FOB - Giao lên tàu, CIF - Tiền hàng, bảo hiểm và cước phí).'],
        ['Mã', 'Ký hiệu ngắn của điều kiện giao hàng, viết HOA, duy nhất toàn hệ thống.'],
        ['Phiếu vận chuyển quốc tế', 'Thông tin vận chuyển của đơn đặt hàng nhập khẩu, chọn cảng đi, cảng đến và điều kiện giao hàng.'],
        ['Hoạt động', 'Trạng thái bản ghi dùng được ở các màn nghiệp vụ.'],
        ['Khóa', 'Bản ghi vẫn nằm trong danh mục, xem được lịch sử nhưng không sửa / xóa được và không chọn được cho dữ liệu mới.'],
    ],
    'quyen_truoc': ['Màn hình dùng một quyền duy nhất "%s" (nhóm Danh mục dùng chung) cho cả xem lẫn thao tác. Danh mục dùng chung toàn hệ thống, không chia theo công ty.' % QN],
    'quyen_rows': [[QN, 'Xem danh sách, tìm kiếm, xem chi tiết, lịch sử, tùy chỉnh cột, xuất Excel, in; Thêm mới, Chỉnh sửa, Xóa, Khóa / Mở khóa, Import Excel.']],
    'ma_tran': [['Chức năng', QN, 'Không có quyền']] + [[f, 'Có', 'Không'] for f in FR_NAMES],
    'ma_tran_widths': [2.6, 1.2, 1.2],
    'quyen_sau': ['Không có quyền: mục "Điều kiện giao hàng" không hiện trên menu, mở thẳng màn hình thì bị chuyển sang trang không tìm thấy (404); mọi thao tác gọi trực tiếp đều bị từ chối.',
                  'Phạm vi dữ liệu: người có quyền thấy và thao tác toàn bộ điều kiện giao hàng của hệ thống (không chia theo công ty, phòng ban).'],
    'fr': FR,
    'quy_tac': [
        ('BR-01', 'Phạm vi dữ liệu', [
            '– Danh mục dùng chung cho mọi công ty; người có quyền thấy toàn bộ bản ghi, cả Hoạt động lẫn Khóa.',
            '– Sắp xếp mặc định: Ngày tạo giảm dần (bản ghi tạo mới nhất ở trên).'], ['Xem danh sách', 'Xuất Excel', 'In']),
        ('BR-02', 'Mã', [
            '– Bắt buộc, tối đa 50 ký tự, chỉ gồm chữ không dấu, số, dấu - và _ (không dấu cách); tự viết HOA khi gõ và khi lưu; bỏ khoảng trắng đầu / cuối.',
            '– Duy nhất trên TOÀN hệ thống (mọi trạng thái); so trùng không phân biệt chữ hoa / thường.'], ['Thêm mới', 'Chỉnh sửa', 'Import']),
        ('BR-03', 'Tên', [
            '– Bắt buộc, tối đa 255 ký tự, bỏ khoảng trắng đầu / cuối khi lưu.',
            '– Không bắt buộc duy nhất: nhiều mã được trùng tên.'], ['Thêm mới', 'Chỉnh sửa', 'Import']),
        ('BR-04', 'Trạng thái khi tạo', ['– Trạng thái để trống thì lưu là Hoạt động; được chọn Khóa ngay khi tạo.'], ['Thêm mới', 'Import']),
        ('BR-05', 'Điều kiện Xóa', [
            '– Chỉ xóa bản ghi đang Hoạt động và CHƯA được phiếu vận chuyển quốc tế nào chọn; nút Xóa ẩn nếu không đủ điều kiện.',
            '– Xóa là xóa hẳn khỏi hệ thống (ghi lịch sử trước khi xóa).',
            '– Bản ghi đã được dùng: không xóa được (%s), chỉ Khóa.' % USED_MSG], ['Xóa']),
        ('BR-06', 'Khóa / Mở khóa', [
            '– Khóa được cả bản ghi đang được phiếu vận chuyển dùng; mở khóa luôn được.',
            '– Bản ghi đang Khóa: ẩn Sửa, Xóa; thao tác sửa / xóa gửi lên bị chặn %s.' % KHOA_MSG,
            '– Bản ghi Khóa không chọn được cho dòng mới ở màn Địa chỉ lấy hàng (dòng cũ đang dùng hiện kèm biểu tượng khóa).',
            '– Đổi Trạng thái trong cửa sổ Sửa tính như Khóa / Mở khóa (ghi mốc riêng).',
            '– Hai người cùng đổi trạng thái: người sau nhận %s, không ghi mốc trùng.' % DOI_MSG], ['Khóa / Mở khóa', 'Chỉnh sửa']),
        ('BR-07', 'Lịch sử', [
            '– Ghi các mốc Tạo mới, Thay đổi thông tin, Thay đổi trạng thái (Khóa / Mở khóa, ghi Trạng thái: cũ → mới), Xóa kèm người thực hiện và thời điểm.',
            '– Trường được ghi: Mã, Tên, Trạng thái; chỉ ghi trường có thay đổi.'], ['Thêm mới', 'Chỉnh sửa', 'Khóa / Mở khóa', 'Xóa', 'Import']),
        ('BR-08', 'Import', [
            '– Mỗi dòng kiểm và ghi như Tạo mới (BR-02 → BR-04); Trạng thái nhận Hoạt động / Khóa.',
            '– Trùng Mã giữa các dòng trong file → "Mã bị trùng với dòng n trong file".',
            '– Tối đa 500 dòng dữ liệu mỗi lần; chỉ Import khi đã Validate và không còn dòng lỗi; dòng không còn hợp lệ lúc ghi bị bỏ qua.'], ['Import']),
        ('BR-09', 'Xuất Excel', ['– Xuất mọi dòng khớp bộ lọc đang áp dụng (không chỉ trang đang xem), theo thứ tự đang sắp xếp, cột theo thứ tự người dùng chọn; tên file danh_muc_dieu_kien_giao_hang.xlsx.'], ['Xuất Excel']),
        ('BR-10', 'In danh sách', ['– In mọi dòng khớp bộ lọc và thứ tự sắp xếp đang áp dụng, tối đa 2.000 dòng mỗi lần; 6 cột cố định: STT, Mã, Tên, Người tạo, Ngày tạo, Trạng thái.'], ['In']),
    ],
    'phan5': {
        'cau_dan': 'Màn hình dưới đây chọn hoặc lưu dữ liệu Điều kiện giao hàng; bản ghi đang Khóa không chọn được cho dòng mới.',
        'rows': P5,
    },
}

UML = {
    'actor': 'Người dùng có quyền "%s"' % QN,
    'mains': [('FR-01', 'Xem danh sách điều kiện giao hàng', 'view'), ('FR-03', 'Thêm mới điều kiện giao hàng', 'crud'),
              ('FR-04', 'Chỉnh sửa điều kiện giao hàng', 'crud'), ('FR-05', 'Xóa điều kiện giao hàng', 'action'),
              ('FR-06', 'Khóa / Mở khóa điều kiện giao hàng', 'action'), ('FR-08', 'Import từ file Excel', 'io'),
              ('FR-09', 'Xuất danh sách ra Excel', 'io'), ('FR-10', 'In danh sách', 'io')],
    'subs': [('FR-02', 'Tìm kiếm và lọc', 'view'), ('FR-11', 'Xem chi tiết điều kiện giao hàng', 'view'),
             ('FR-12', 'Tùy chỉnh cột hiển thị', 'view'), ('FR-07', 'Xem lịch sử thay đổi', 'view')],
    'rieng': [('FR-03', 'Thêm mới điều kiện giao hàng', 'crud', 'uc_them'), ('FR-04', 'Chỉnh sửa điều kiện giao hàng', 'crud', 'uc_sua'),
              ('FR-05', 'Xóa điều kiện giao hàng', 'action', 'uc_xoa'), ('FR-06', 'Khóa / Mở khóa điều kiện giao hàng', 'action', 'uc_khoa'),
              ('FR-08', 'Import từ file Excel', 'io', 'uc_import'),
              ('FR-09', 'Xuất danh sách ra Excel', 'io', 'uc_xuat'), ('FR-10', 'In danh sách', 'io', 'uc_in'),
              ('FR-11', 'Xem chi tiết điều kiện giao hàng', 'view', 'uc_xem')],
}

if __name__ == '__main__':
    scr = L.Screen(HERE)
    print(L.draw_uml(scr, UML['actor'], UML['mains'], UML['subs'], UML['rieng']))
    print('docx:', L.build_srs(scr, S, OUT))
    if '--no-word' not in sys.argv:
        print('Số trang:', L.word_finalize(OUT, PDF))
        L.check_docx(OUT)
