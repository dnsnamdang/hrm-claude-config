# -*- coding: utf-8 -*-
"""SRS - Danh mục địa chỉ lấy hàng (form Danh mục quốc gia, TPE duyệt). Khuôn: danh-muc-kho/docs/warehouses/gen_srs.py,
đổi cho màn CÂY 2 TẦNG (dòng Nhà cung cấp ▸ dòng địa chỉ) + popup Tạo / Sửa / Xem theo nhà cung cấp nhiều dòng + In.

Nguồn (worktree develop, khớp dev-hrm):
  FE hrm-client/pages/purchase/pick-up-addresses/{index.vue, components/PickUpAddressModal.vue},
     utils/print/list-targets/purchase.js, utils/purchase/catalogs.js, components/subsystem-menu/purchase.js
  BE Modules/Purchase: Routes/api.php (/pick-up-addresses), Http/Controllers/V1/{PickUpAddressController,
     PurchaseCatalogController}.php, Http/Requests/PickUpAddressSaveRequest.php, Services/{PickUpAddressService,
     PurchaseCatalogService}.php, Entities/PickUpAddress.php, Transformers/PickUpAddressResource/PickUpAddressRowResource.php;
     app/ExcelExport/ExportColumnRegistry.php, app/Services/CatalogHistoryService.php, Catalog quyền master_data.php
  Phần 5: grep FE/BE 08/12/2026 — chưa màn HRM nào đọc dữ liệu địa chỉ lấy hàng.
Chạy:  python gen_srs.py          (dựng + Word cập nhật mục lục + PDF out/ + tự kiểm)
       python gen_srs.py --no-word (chỉ dựng .docx)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'danh-muc-kho', 'docs'))
import _lib_win as L  # noqa: E402

TEN = 'Danh mục địa chỉ lấy hàng'
OUT = os.path.join(HERE, 'SRS - %s.docx' % TEN)
PDF = os.path.join(HERE, 'out', 'SRS - %s.pdf' % TEN)
QUYEN = 'Cập nhật địa chỉ lấy hàng'
Q = 'Người dùng có quyền thực hiện chức năng (quyền "%s")' % QUYEN
DK = '1. Người dùng đăng nhập thành công.\n2. Người dùng có quyền "%s".' % QUYEN
TRUOC_LUU = '– Nếu có lỗi kiểm tra → gửi thông báo lỗi theo quy tắc thông báo chung SRS_Các quy tắc chung_VN_1.0, không thực hiện bước After.'
POPUP = 'Cửa sổ %s được mở ngay trên màn hình danh sách theo đường dẫn ở trên.'
MAU1 = 'Nhập Địa điểm giao hàng hoặc chọn Cảng đi'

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


FR = []

# 2.1 Xem danh sách -------------------------------------------------------------
FR.append({
    'ten': 'Xem danh sách địa chỉ lấy hàng',
    'qtc': 'Màn Danh sách, Sắp xếp dữ liệu bảng, Phân trang, Cấu hình cột.',
    'gioi_thieu': [
        ['Tên chức năng', 'Xem danh sách địa chỉ lấy hàng'],
        ['Mô tả', 'Hiển thị địa chỉ lấy hàng dạng cây 2 tầng: mỗi nhà cung cấp là một dòng cha, các địa chỉ lấy hàng của nhà cung cấp đó là các dòng con ngay bên dưới. Chỉ hiện nhà cung cấp đã có ít nhất một địa chỉ (cả Hoạt động lẫn Khóa). Phân trang theo nhà cung cấp (BR-01).'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK],
        ['Dòng sự kiện chính', '1. Người dùng mở màn Danh mục địa chỉ lấy hàng theo đường dẫn menu.\n2. Hệ thống tải trang đầu (10 nhà cung cấp), nhà cung cấp có địa chỉ tạo gần nhất ở trên cùng; mọi nhà cung cấp trên trang được mở sẵn, hiện đủ dòng địa chỉ.\n3. Chân bảng ghi "Hiển thị a–b / N" với N là số nhà cung cấp khớp bộ lọc.'],
        ['Dòng sự kiện phụ', '• Bấm nút mũi tên ở cột STT để thu gọn / mở lại các địa chỉ của một nhà cung cấp.\n• Không có dữ liệu khớp → bảng hiện "Không có dữ liệu phù hợp."\n• Điều kiện giao hàng / Cảng đi của địa chỉ đã bị khóa ở danh mục gốc → hiện kèm biểu tượng ổ khóa trước tên (BR-06).'],
    ],
    'anh': [('01_list', 'Màn Danh mục địa chỉ lấy hàng lúc mới truy cập (cây Nhà cung cấp ▸ địa chỉ)'),
            ('01b_list_right', 'Cuộn ngang bảng sang phải: cột Trạng thái và Hành động của dòng nhà cung cấp / dòng địa chỉ'),
            ('03_collapsed', 'Nhà cung cấp đầu tiên đã được thu gọn bằng nút mũi tên ở cột STT')],
    'ui': ui(UI6, [
        ['Tiêu đề bảng', 'Label', 'Hiển thị', 'Danh mục địa chỉ lấy hàng', 'Tiêu đề khối danh sách và tiêu đề trang.'],
        ['Nút Tạo mới', 'Button', 'Enable / Ẩn', 'Hiển thị', 'Mở cửa sổ "Tạo địa chỉ lấy hàng" (mục 2.3).'],
        ['Nút In', 'Button', 'Enable', 'Hiển thị', 'Mở cửa sổ xem trước bản in danh sách (mục 2.10).'],
        ['Nút Xuất Excel', 'Button', 'Enable', 'Hiển thị', 'Mở cửa sổ "Chọn trường xuất file" (mục 2.9).'],
        ['Nút Import Excel', 'Button', 'Enable / Ẩn', 'Hiển thị', 'Mở cửa sổ "Import địa chỉ lấy hàng" (mục 2.8).'],
        ['Nút Cấu hình cột hiển thị', 'Button', 'Enable', 'Hiển thị', 'Biểu tượng cột, mở cửa sổ "Tuỳ chỉnh cột" (mục 2.12).'],
        ['Cột STT', 'Table/Grid', 'Read-only', 'Hiển thị', '- Dòng nhà cung cấp: số thứ tự liên tục qua các trang, kèm nút mũi tên mở / thu gọn địa chỉ.\n- Dòng địa chỉ: không đánh số, hiện ký hiệu nhánh cây.\n- Cột khóa, không ẩn được.'],
        ['Cột Nhà cung cấp', 'Table/Grid', 'Read-only', 'Hiển thị', '- Dòng cha: "Mã - Tên nhà cung cấp" dạng liên kết, bấm vào mở cửa sổ "Xem địa chỉ lấy hàng" (mục 2.11); dòng dưới ghi "<n> địa chỉ".\n- Sắp xếp được (theo tên nhà cung cấp).\n- Cột khóa, không ẩn được.'],
        ['Cột Điều kiện giao hàng', 'Table/Grid', 'Read-only', 'Hiển thị', 'Dòng địa chỉ: "Mã - Tên" điều kiện giao hàng; đã bị khóa thì có biểu tượng ổ khóa trước tên.'],
        ['Cột Địa điểm giao hàng', 'Table/Grid', 'Read-only', 'Hiển thị', 'Dòng địa chỉ: địa điểm giao hàng, dài thì xuống dòng.'],
        ['Cột Cảng đi', 'Table/Grid', 'Read-only', 'Hiển thị', 'Dòng địa chỉ: tên cảng đi; cảng đã bị khóa thì có biểu tượng ổ khóa trước tên.'],
        ['Cột Người cập nhật', 'Table/Grid', 'Read-only', 'Ẩn', 'Dạng "Họ tên - Mã phòng ban". Mặc định ẩn.'],
        ['Cột Ngày cập nhật', 'Table/Grid', 'Read-only', 'Ẩn', 'dd/mm/yyyy hh:mm. Mặc định ẩn. Sắp xếp được.'],
        ['Cột Người tạo', 'Table/Grid', 'Read-only', 'Hiển thị', 'Dạng "Họ tên - Mã phòng ban".'],
        ['Cột Ngày tạo', 'Table/Grid', 'Read-only', 'Hiển thị', 'dd/mm/yyyy hh:mm. Sắp xếp được.'],
        ['Cột Trạng thái', 'Table/Grid', 'Read-only', 'Hiển thị', '- Chỉ ở dòng địa chỉ.\n- "Hoạt động" nền xanh, "Khóa" nền đỏ.'],
        ['Cột Hành động', 'Table/Grid', 'Read-only', 'Hiển thị', '- Dòng nhà cung cấp: Sửa.\n- Dòng địa chỉ Hoạt động: Xóa, Khóa, Lịch sử.\n- Dòng địa chỉ Khóa: Mở khóa, Lịch sử.\n- Nút không dùng được thì ẩn, không làm mờ. Cột khóa, không ẩn được.'],
        ['Phân trang', 'Table/Grid', 'Enable', '10 dòng/trang', 'Đếm theo nhà cung cấp; chọn số dòng/trang, chuyển trang; chân bảng "Hiển thị a–b / N".'],
    ]),
    'ui_widths': UI6W,
    'events': [
        ['Mở màn hình', 'System', 'Before:\n– Kiểm tra quyền "%s"; thiếu quyền → menu không hiện, mở thẳng màn bị từ chối.\nAfter:\n– Tải trang 1, nhà cung cấp có địa chỉ tạo gần nhất trên cùng, mở sẵn mọi nhà cung cấp.' % QUYEN],
        ['Bấm nút mũi tên ở cột STT', 'Click', 'After:\n– Thu gọn / mở lại các dòng địa chỉ của nhà cung cấp đó (không tải lại dữ liệu).'],
        ['Bấm tiêu đề cột Nhà cung cấp / Ngày tạo / Ngày cập nhật', 'Click', 'After:\n– Đổi chiều sắp xếp tăng / giảm các NHÀ CUNG CẤP (BR-02), tải lại từ trang 1.'],
        ['Chuyển trang / đổi số dòng mỗi trang', 'Click', 'After:\n– Giữ bộ lọc và thứ tự sắp xếp, tải lại dữ liệu; đổi số dòng thì quay về trang 1.'],
        ['Bấm tên nhà cung cấp', 'Click', 'After:\n– Mở cửa sổ "Xem địa chỉ lấy hàng" (mục 2.11).'],
    ],
})

# 2.2 Tìm kiếm và lọc ----------------------------------------------------------
FR.append({
    'ten': 'Tìm kiếm và lọc',
    'qtc': 'Kịch bản tìm kiếm, Bộ lọc, Dropdown, Phân trang.',
    'gioi_thieu': [
        ['Tên chức năng', 'Tìm kiếm và lọc danh sách địa chỉ lấy hàng'],
        ['Mô tả', 'Thu hẹp danh sách bằng ô tìm kiếm nhanh và các ô lọc ở khu vực Tìm kiếm nâng cao: Điều kiện giao hàng, Cảng đi, Trạng thái, Người cập nhật. Điều kiện áp lên từng địa chỉ; nhà cung cấp hiện ra khi có ít nhất 1 địa chỉ khớp và chỉ kèm các địa chỉ khớp (BR-03).'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK + '\n3. Đang ở màn Danh mục địa chỉ lấy hàng.'],
        ['Dòng sự kiện chính', '1. Người dùng nhập từ khóa rồi bấm Tìm kiếm hoặc Enter; hoặc bấm Tìm kiếm nâng cao và chọn giá trị ở các ô lọc.\n2. Hệ thống áp đồng thời mọi điều kiện và tải lại danh sách từ trang 1.'],
        ['Dòng sự kiện phụ', '• Ô tìm nhanh chỉ lọc khi bấm Tìm kiếm / Enter; các ô chọn lọc ngay khi chọn.\n• Bấm Làm mới → xoá mọi điều kiện và tải lại danh sách.\n• Rời sang màn khác, tải lại trang hoặc mở tab mới thì bộ lọc trở về mặc định.'],
    ],
    'anh': [('02_filter', 'Khu vực tìm kiếm và lọc (đã mở Tìm kiếm nâng cao)'),
            ('04_search', 'Tìm theo địa điểm giao hàng: nhà cung cấp chỉ kèm các địa chỉ khớp từ khóa')],
    'ui': ui(['STT', 'Tên đối tượng', 'Loại', 'Trạng thái', 'Phạm vi', 'Giá trị ban đầu', 'Mô tả'], [
        ['Ô tìm kiếm nhanh', 'Textbox', 'Enable', 'Chuỗi ký tự', 'Trống', '- Placeholder "Tìm theo mã, tên nhà cung cấp, địa điểm giao hàng".\n- Tìm gần đúng theo Mã nhà cung cấp, Tên nhà cung cấp, Địa điểm giao hàng, không phân biệt hoa thường.'],
        ['Nút Tìm kiếm', 'Button', 'Enable', '–', '–', 'Áp dụng từ khóa và các ô lọc.'],
        ['Nút Làm mới', 'Button', 'Enable', '–', '–', 'Xoá mọi điều kiện lọc và tải lại danh sách.'],
        ['Nút Tìm kiếm nâng cao', 'Button', 'Enable', '–', 'Thu gọn', 'Mở / đóng khu vực các ô lọc.'],
        ['Nút Cài đặt bộ lọc', 'Button', 'Enable', '–', '–', 'Mở cửa sổ "Cài đặt bộ lọc" chọn ô lọc nào được hiển thị (áp dụng quy tắc chung).'],
        ['Ô Điều kiện giao hàng', 'Dropdown', 'Enable', 'Điều kiện giao hàng đang Hoạt động', 'Trống', 'Hiển thị "Mã - Tên"; lọc địa chỉ dùng điều kiện được chọn.'],
        ['Ô Cảng đi', 'Dropdown', 'Enable', 'Cảng đang Hoạt động', 'Trống', 'Lọc địa chỉ có cảng đi được chọn.'],
        ['Ô Trạng thái', 'Dropdown', 'Enable', 'Hoạt động / Khóa', 'Trống', 'Trạng thái của địa chỉ; bỏ trống thì hiện cả hai.'],
        ['Ô Người cập nhật', 'Dropdown', 'Enable', 'Danh sách nhân viên', 'Trống', 'Lọc địa chỉ có người cập nhật gần nhất là người được chọn.'],
    ]),
    'ui_widths': [0.45, 1.25, 0.85, 0.8, 1.05, 0.8, 2.6],
    'events': [
        ['Bấm Tìm kiếm / nhấn Enter ở ô tìm nhanh', 'Click', 'After:\n– Áp đồng thời từ khóa và các ô lọc, tải lại bảng từ trang 1.'],
        ['Chọn giá trị ở ô lọc', 'Change', 'After:\n– Tải lại bảng từ trang 1; nhà cung cấp không còn địa chỉ nào khớp thì không hiện.'],
        ['Bấm Làm mới', 'Click', 'After:\n– Xoá mọi điều kiện, tải lại danh sách đầy đủ.'],
        ['Bấm Tìm kiếm nâng cao', 'Click', 'After:\n– Mở / đóng khu vực ô lọc.'],
    ],
})

# 2.3 Thêm mới -------------------------------------------------------------------
FORM_ROWS = [
    ['Nhà cung cấp', 'Dropdown', 'Enable', 'Nhà cung cấp đang hoạt động', 'Có', 'Trống', '- Gõ mã hoặc tên để tìm (placeholder "Gõ mã hoặc tên nhà cung cấp"); mỗi lựa chọn "Mã - Tên", nhà cung cấp đã có địa chỉ ghi thêm "(đã có n địa chỉ)".\n- Chọn nhà cung cấp đã có địa chỉ → nạp sẵn các địa chỉ đó vào bảng, hiện dòng thông báo "Nhà cung cấp này đã có n địa chỉ lấy hàng — các địa chỉ đó đã được nạp vào bảng để sửa tiếp." (BR-04).\n- Bỏ trống: "Bắt buộc phải nhập".'],
    ['Bảng địa chỉ — cột STT', 'Label', 'Read-only', '–', '–', '1', 'Số thứ tự dòng trong bảng. Mặc định có sẵn 1 dòng trống.'],
    ['Cột Điều kiện giao hàng', 'Dropdown', 'Enable', 'Điều kiện giao hàng đang Hoạt động', 'Có', 'Trống', '- Hiển thị "Mã - Tên", có ô tìm.\n- Bỏ trống: "Bắt buộc phải nhập".'],
    ['Cột Địa điểm giao hàng', 'Textbox', 'Enable', '0–255 ký tự', 'Có điều kiện', 'Trống', '- Placeholder "Nhập địa điểm giao hàng"; ô không cho gõ quá 255 ký tự; có nút × xoá nhanh.\n- Icon ⓘ: "Nhập Địa điểm giao hàng hoặc chọn Cảng đi (có ít nhất 1)".\n- Cả Địa điểm lẫn Cảng đi đều trống: báo đỏ "%s" (BR-05).' % MAU1],
    ['Cột Cảng đi', 'Dropdown', 'Enable', 'Cảng đang Hoạt động', 'Có điều kiện', 'Trống', '- Placeholder "Chọn cảng đi", có ô tìm và nút × bỏ chọn.\n- Icon ⓘ như cột Địa điểm giao hàng; cả hai trống thì ô viền đỏ.'],
    ['Cột Trạng thái', 'Dropdown', 'Enable', 'Hoạt động / Khóa', 'Không', 'Hoạt động', 'Không có nút ×.'],
    ['Nút Xóa dòng', 'Button', 'Enable', '–', '–', '–', 'Biểu tượng thùng rác cuối dòng: bỏ dòng khỏi bảng (chưa ghi tới khi Lưu).'],
    ['Nút Thêm địa chỉ lấy hàng', 'Button', 'Enable', '–', '–', '–', 'Thêm 1 dòng trống vào cuối bảng.'],
]
FR.append({
    'ten': 'Thêm mới địa chỉ lấy hàng', 'uc': 'uc_them',
    'qtc': 'Màn Thêm mới, Validate dữ liệu, Thông báo và UI/UX, Quy tắc ghi lịch sử.',
    'gioi_thieu': [
        ['Tên chức năng', 'Thêm mới địa chỉ lấy hàng'],
        ['Mô tả', 'Khai báo một hoặc nhiều địa chỉ lấy hàng cho một nhà cung cấp trong cùng một cửa sổ: chọn nhà cung cấp, nhập bảng địa chỉ nhiều dòng rồi lưu một lần. Mỗi dòng trở thành một địa chỉ lấy hàng riêng (có trạng thái, lịch sử riêng).'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK],
        ['Dòng sự kiện chính', '1. Người dùng bấm Tạo mới.\n2. Hệ thống mở cửa sổ "Tạo địa chỉ lấy hàng" với 1 dòng trống, Trạng thái dòng mặc định Hoạt động.\n3. Người dùng chọn Nhà cung cấp; với từng dòng chọn Điều kiện giao hàng, nhập Địa điểm giao hàng và/hoặc chọn Cảng đi; bấm "Thêm địa chỉ lấy hàng" để thêm dòng.\n4. Người dùng bấm Lưu.\n5. Hệ thống kiểm tra, ghi từng dòng thành một địa chỉ của nhà cung cấp, ghi nhận Tạo mới trong lịch sử của từng địa chỉ.\n6. Đóng cửa sổ, tải lại danh sách, báo "Thêm mới thành công."'],
        ['Dòng sự kiện phụ', '• Thiếu / sai dữ liệu → báo đỏ ngay dưới ô của đúng dòng + toast "Bạn chưa nhập đầy đủ thông tin.", cửa sổ không đóng, dữ liệu đã nhập còn nguyên; mọi lỗi báo cùng lúc.\n• Xoá hết dòng rồi Lưu → bảng báo đỏ "Vui lòng nhập ít nhất 1 địa chỉ lấy hàng".\n• Chọn nhà cung cấp đã có địa chỉ → các địa chỉ cũ được nạp vào bảng để sửa tiếp; Lưu sẽ cập nhật cả bộ và báo "Cập nhật thành công." (BR-04).\n• Bấm "Lưu và tiếp tục" → lưu rồi giữ cửa sổ, đưa về trống để nhập nhà cung cấp khác.\n• Bấm Đóng / (x) / bấm ra ngoài: chưa nhập gì thì đóng; đã nhập thì hỏi "Thông tin chưa lưu" (Thoát / Ở lại).'],
        ['Yêu cầu đặc biệt', 'Nút Lưu / Lưu và tiếp tục bị khóa trong lúc đang lưu và lúc đang nạp địa chỉ của nhà cung cấp để tránh ghi trùng.'],
    ],
    'menu_them': ' => Tạo mới {icon:btn_taomoi}',
    'ghi_chu_layout': POPUP % '"Tạo địa chỉ lấy hàng"',
    'anh': [('10_create', 'Cửa sổ Tạo địa chỉ lấy hàng'),
            ('10b_create_merged', 'Chọn nhà cung cấp đã có địa chỉ: các địa chỉ cũ được nạp sẵn vào bảng'),
            ('11_required_error', 'Bấm Lưu khi còn thiếu dữ liệu: mọi ô lỗi báo đỏ cùng lúc'),
            ('18_unsaved', 'Hộp xác nhận Thông tin chưa lưu khi đóng cửa sổ đã nhập dữ liệu')],
    'ui': ui(UI8, FORM_ROWS + [
        ['Dòng thông báo nạp sẵn', 'Label', 'Hiển thị / Ẩn', '–', '–', 'Ẩn', 'Chỉ hiện khi chọn nhà cung cấp đã có địa chỉ.'],
        ['Nút Lưu', 'Button', 'Enable', '–', '–', '–', 'Lưu rồi đóng cửa sổ.'],
        ['Nút Lưu và tiếp tục', 'Button', 'Enable', '–', '–', '–', 'Lưu rồi giữ cửa sổ, đưa về trống (1 dòng trống).'],
        ['Nút Đóng', 'Button', 'Enable', '–', '–', '–', 'Đóng cửa sổ, không lưu (đã nhập thì hỏi xác nhận).'],
        ['Hộp Thông tin chưa lưu', 'Label', 'Enable / Ẩn', '–', '–', 'Ẩn', '- Nội dung "Bạn có thông tin chưa lưu. Có chắc chắn muốn thoát?"\n- Nút Thoát: đóng không lưu; nút Ở lại: quay về cửa sổ.'],
    ]),
    'ui_widths': UI8W,
    'events': [
        ['Bấm Tạo mới', 'Click', 'Before:\n– Kiểm tra quyền (thiếu quyền thì nút ẩn).\nAfter:\n– Nạp lại danh sách Điều kiện giao hàng / Cảng đi đang Hoạt động, mở cửa sổ với 1 dòng trống.'],
        ['Chọn Nhà cung cấp', 'Change', 'After:\n– Nhà cung cấp đã có địa chỉ → nạp các địa chỉ đó lên đầu bảng (giữ các dòng mới đã nhập), hiện dòng thông báo.'],
        ['Bấm Thêm địa chỉ lấy hàng / Xóa dòng', 'Click', 'After:\n– Thêm 1 dòng trống / bỏ dòng khỏi bảng (chưa ghi dữ liệu).'],
        ['Bấm Lưu', 'Click', 'Before:\n– Kiểm tra quyền.\nDuring:\n– Bảng phải còn ≥ 1 dòng; Nhà cung cấp bắt buộc; mỗi dòng: Điều kiện giao hàng bắt buộc, có Địa điểm giao hàng hoặc Cảng đi, Địa điểm ≤ 255 ký tự.\n– Điều kiện giao hàng / Cảng đi chọn mới phải đang Hoạt động ("Dòng n: điều kiện giao hàng không tồn tại hoặc đang bị khoá." / "Dòng n: cảng đi không tồn tại hoặc đang bị khoá.").\n' + TRUOC_LUU + '\nAfter:\n– Ghi từng dòng (BR-04), ghi nhận Tạo mới trong lịch sử từng địa chỉ.\n– Đóng cửa sổ, tải lại danh sách, báo "Thêm mới thành công." (nhà cung cấp đã có địa chỉ: "Cập nhật thành công.").'],
        ['Bấm Lưu và tiếp tục', 'Click', 'During:\n– Như nút Lưu.\n' + TRUOC_LUU + '\nAfter:\n– Ghi như nút Lưu, giữ cửa sổ, đưa về trống.'],
        ['Bấm Đóng / (x) / bấm ra ngoài', 'Click', 'After:\n– Chưa nhập gì → đóng.\n– Đã nhập → hiện hộp "Thông tin chưa lưu": Thoát thì đóng không lưu, Ở lại thì quay về cửa sổ.'],
    ],
})

# 2.4 Chỉnh sửa ------------------------------------------------------------------
EDIT_ROWS = [
    ['Nhà cung cấp', 'Textbox', 'Read-only', '–', '–', '"Mã - Tên" nhà cung cấp', 'Không đổi được nhà cung cấp khi sửa.'],
    ['Bảng địa chỉ', 'Table/Grid', 'Enable', '–', '–', 'Mọi địa chỉ hiện có của nhà cung cấp', '- Mỗi dòng như cửa sổ Tạo mới (Điều kiện giao hàng, Địa điểm giao hàng, Cảng đi, Trạng thái, nút Xóa dòng).\n- Thứ tự theo thứ tự tạo địa chỉ.'],
    ['Dòng địa chỉ đang Khóa', 'Table/Grid', 'Disable', '–', '–', 'Dữ liệu hiện tại', '- Cột STT có biểu tượng ổ khóa, rê chuột: "Địa chỉ đang khóa: chỉ đổi được Trạng thái. Chọn Hoạt động rồi Lưu để mở khóa, sau đó mới sửa nội dung."\n- Điều kiện giao hàng, Địa điểm, Cảng đi bị khóa; không có nút Xóa dòng; chỉ đổi được Trạng thái (BR-07).'],
    ['Giá trị đã bị khóa ở danh mục gốc', 'Dropdown', 'Enable', '–', '–', 'Dữ liệu hiện tại', 'Điều kiện giao hàng / Cảng đi đang dùng đã bị khóa vẫn hiện kèm biểu tượng ổ khóa, giữ nguyên thì lưu được; đổi sang giá trị khác thì chỉ chọn được giá trị đang Hoạt động (BR-06).'],
]
FR.append({
    'ten': 'Chỉnh sửa địa chỉ lấy hàng', 'uc': 'uc_sua',
    'qtc': 'Validate dữ liệu, Thông báo, Quy định chung về danh mục, Quy tắc ghi lịch sử.',
    'gioi_thieu': [
        ['Tên chức năng', 'Chỉnh sửa địa chỉ lấy hàng'],
        ['Mô tả', 'Sửa cả bộ địa chỉ lấy hàng của một nhà cung cấp trong một cửa sổ: sửa dòng có sẵn, thêm dòng mới, bỏ dòng; đổi Trạng thái từng địa chỉ. Hệ thống chỉ ghi các dòng thật sự thay đổi (BR-04).'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK + '\n3. Nhà cung cấp đã có ít nhất 1 địa chỉ lấy hàng.'],
        ['Dòng sự kiện chính', '1. Người dùng bấm Sửa ở dòng nhà cung cấp.\n2. Hệ thống mở cửa sổ "Sửa địa chỉ lấy hàng" với mọi địa chỉ hiện có.\n3. Người dùng sửa / thêm / bỏ dòng và bấm Lưu.\n4. Hệ thống kiểm tra, tạo dòng mới, cập nhật dòng thay đổi, xoá địa chỉ bị bỏ khỏi bảng; ghi lịch sử riêng từng địa chỉ (đổi Trạng thái ghi riêng Khóa / Mở khóa).\n5. Đóng cửa sổ, tải lại danh sách, báo "Cập nhật thành công."'],
        ['Dòng sự kiện phụ', '• Thiếu / sai dữ liệu → báo đỏ dưới ô của đúng dòng, toast "Bạn chưa nhập đầy đủ thông tin.".\n• Bỏ hết dòng rồi Lưu → "Vui lòng nhập ít nhất 1 địa chỉ lấy hàng" (muốn bỏ hết thì Xóa từng địa chỉ ở danh sách).\n• Địa chỉ vừa bị người khác xoá → "Dòng n: địa chỉ không còn tồn tại. Vui lòng load lại trang".\n• Địa chỉ vừa bị người khác khóa mà vẫn sửa nội dung → "Dòng n: địa chỉ đang bị khoá, vui lòng mở khoá trước khi cập nhật."; bỏ dòng đang khóa → "Không thể xóa địa chỉ đang bị khoá.".\n• Bấm Đóng khi đã sửa → hỏi "Thông tin chưa lưu".'],
    ],
    'menu_them': ' => Sửa {icon:btn_sua} (ở dòng nhà cung cấp)',
    'ghi_chu_layout': POPUP % '"Sửa địa chỉ lấy hàng"',
    'anh': [('12_edit', 'Cửa sổ Sửa địa chỉ lấy hàng'),
            ('12b_edit_locked', 'Dòng địa chỉ đang Khóa trong cửa sổ Sửa: chỉ đổi được Trạng thái (ảnh giả lập trạng thái trên trình duyệt)')],
    'ui': ui(UI8, EDIT_ROWS + [
        ['Nút Thêm địa chỉ lấy hàng', 'Button', 'Enable', '–', '–', '–', 'Thêm dòng trống cuối bảng.'],
        ['Nút Lưu', 'Button', 'Enable', '–', '–', '–', 'Lưu thay đổi rồi đóng cửa sổ.'],
        ['Nút Đóng', 'Button', 'Enable', '–', '–', '–', 'Đóng không lưu (đã sửa thì hỏi xác nhận). Cửa sổ Sửa không có nút Lưu và tiếp tục.'],
    ]),
    'ui_widths': UI8W,
    'events': [
        ['Bấm Sửa', 'Click', 'Before:\n– Nút chỉ hiện khi người dùng có quyền.\nAfter:\n– Nạp lại danh sách Điều kiện giao hàng / Cảng đi đang Hoạt động và mọi địa chỉ của nhà cung cấp, mở cửa sổ.'],
        ['Bấm Lưu', 'Click', 'Before:\n– Kiểm tra quyền.\nDuring:\n– Kiểm tra như Thêm mới; dòng đang Khóa chỉ được đổi Trạng thái; không được bỏ dòng đang Khóa.\n' + TRUOC_LUU + '\nAfter:\n– Dòng mới → tạo địa chỉ (lịch sử Tạo mới); dòng đổi → cập nhật (lịch sử Thay đổi thông tin / Khóa / Mở khóa); dòng bị bỏ → xoá địa chỉ (lịch sử Xóa); dòng không đổi → không ghi.\n– Đóng cửa sổ, tải lại danh sách, báo "Cập nhật thành công."'],
        ['Bấm Đóng / (x) / bấm ra ngoài', 'Click', 'After:\n– Chưa đổi gì → đóng; đã đổi → hỏi "Thông tin chưa lưu" (Thoát / Ở lại).'],
    ],
})

# 2.5 Xóa ---------------------------------------------------------------------------
FR.append({
    'ten': 'Xóa địa chỉ lấy hàng', 'uc': 'uc_xoa',
    'qtc': 'Quy tắc Xóa, Thông báo, Quy định chung về danh mục, Quy tắc ghi lịch sử.',
    'gioi_thieu': [
        ['Tên chức năng', 'Xóa địa chỉ lấy hàng'],
        ['Mô tả', 'Xóa hẳn một địa chỉ lấy hàng đang Hoạt động (BR-08). Nhà cung cấp không còn địa chỉ nào thì không còn hiện trên danh sách.'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK + '\n3. Địa chỉ đang Hoạt động.'],
        ['Dòng sự kiện chính', '1. Người dùng bấm Xóa ở dòng địa chỉ.\n2. Hệ thống hiện hộp "Xóa địa chỉ lấy hàng": "Bạn có chắc muốn xóa địa chỉ lấy hàng "<Điều kiện giao hàng · Địa điểm giao hàng (hoặc Cảng đi)>"?"\n3. Người dùng bấm Xóa.\n4. Hệ thống ghi nhận Xóa trong lịch sử, xoá địa chỉ.\n5. Tải lại danh sách, báo "Xóa thành công."'],
        ['Dòng sự kiện phụ', '• Bấm Hủy → đóng hộp, không thay đổi.\n• Địa chỉ vừa bị người khác khóa → "Bản ghi đang bị khoá, vui lòng mở khoá trước khi cập nhật."\n• Địa chỉ vừa bị người khác xóa → "Trạng thái đã bị thay đổi. Vui lòng load lại trang".'],
    ],
    'menu_them': ' => Xóa {icon:btn_xoa} (ở dòng địa chỉ)',
    'ghi_chu_layout': POPUP % '"Xóa địa chỉ lấy hàng"',
    'anh': [('13_delete', 'Hộp xác nhận xóa địa chỉ lấy hàng')],
    'ui': ui(UI4, [
        ['Nút Xóa (cột Hành động)', 'Button', 'Biểu tượng thùng rác; chỉ hiện ở dòng địa chỉ đang Hoạt động và người dùng có quyền.'],
        ['Tiêu đề hộp', 'Label', '"Xóa địa chỉ lấy hàng".'],
        ['Nội dung', 'Label', '"Bạn có chắc muốn xóa địa chỉ lấy hàng "<Điều kiện giao hàng · Địa điểm giao hàng>"?" (không có địa điểm thì ghi Cảng đi).'],
        ['Nút Xóa', 'Button', 'Xác nhận xóa.'],
        ['Nút Hủy', 'Button', 'Đóng hộp, không xóa.'],
    ]),
    'ui_widths': UI4W,
    'events': [
        ['Bấm Xóa ở cột Hành động', 'Click', 'After:\n– Hiện hộp xác nhận kèm thông tin địa chỉ.'],
        ['Bấm Xóa trong hộp', 'Click', 'Before:\n– Kiểm tra quyền.\nDuring:\n– Địa chỉ phải còn tồn tại và đang Hoạt động.\n' + TRUOC_LUU + '\nAfter:\n– Ghi nhận Xóa trong lịch sử, xoá hẳn địa chỉ.\n– Tải lại danh sách, báo "Xóa thành công."'],
        ['Bấm Hủy', 'Click', 'After:\n– Đóng hộp, không thay đổi.'],
    ],
})

# 2.6 Khóa / Mở khóa -----------------------------------------------------------
FR.append({
    'ten': 'Khóa / Mở khóa địa chỉ lấy hàng', 'uc': 'uc_khoa',
    'qtc': 'Quy tắc Khóa/Mở khóa, Thông báo, Quy định chung về danh mục, Quy tắc ghi lịch sử.',
    'gioi_thieu': [
        ['Tên chức năng', 'Khóa / Mở khóa địa chỉ lấy hàng'],
        ['Mô tả', 'Đổi trạng thái một địa chỉ giữa Hoạt động và Khóa. Địa chỉ Khóa vẫn nằm trong danh mục, xem được lịch sử nhưng không xóa được và chỉ đổi được Trạng thái trong cửa sổ Sửa (BR-07).'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK + '\n3. Khóa: địa chỉ đang Hoạt động. Mở khóa: địa chỉ đang Khóa.'],
        ['Dòng sự kiện chính', '1. Người dùng bấm Khóa (hoặc Mở khóa) ở dòng địa chỉ.\n2. Hệ thống hiện hộp "Khóa địa chỉ lấy hàng" / "Mở khóa địa chỉ lấy hàng" kèm thông tin địa chỉ.\n3. Người dùng bấm Khóa / Mở khóa.\n4. Hệ thống đổi trạng thái, ghi nhận Khóa / Mở khóa trong lịch sử.\n5. Tải lại danh sách, báo "Khóa thành công." / "Mở khóa thành công."'],
        ['Dòng sự kiện phụ', '• Bấm Hủy → không thay đổi.\n• Địa chỉ đã bị người khác đổi trạng thái / xóa → "Trạng thái đã bị thay đổi. Vui lòng load lại trang".\n• Có thể khóa / mở khóa ngay trong cửa sổ Sửa bằng cách đổi cột Trạng thái rồi Lưu.\n• Sau khi Khóa: nút Xóa ẩn; sau khi Mở khóa: nút Xóa hiện lại.'],
    ],
    'menu_them': ' => Khóa {icon:btn_khoa_row} / Mở khóa {icon:btn_mokhoa_row} (ở dòng địa chỉ)',
    'ghi_chu_layout': POPUP % '"Khóa địa chỉ lấy hàng" / "Mở khóa địa chỉ lấy hàng"',
    'anh': [('05_locked_row', 'Dòng địa chỉ đang Khóa: chỉ còn Mở khóa và Lịch sử (ảnh giả lập trạng thái trên trình duyệt)'),
            ('14_lock', 'Hộp xác nhận khóa địa chỉ lấy hàng'),
            ('15_unlock', 'Hộp xác nhận mở khóa địa chỉ lấy hàng (dòng Khóa giả lập trên trình duyệt)')],
    'ui': ui(UI4, [
        ['Nút Khóa (cột Hành động)', 'Button', 'Biểu tượng ổ khóa; hiện ở dòng địa chỉ Hoạt động, có quyền.'],
        ['Nút Mở khóa (cột Hành động)', 'Button', 'Biểu tượng ổ khóa mở; hiện ở dòng địa chỉ đang Khóa, có quyền.'],
        ['Tiêu đề hộp', 'Label', '"Khóa địa chỉ lấy hàng" hoặc "Mở khóa địa chỉ lấy hàng".'],
        ['Nội dung', 'Label', '"Bạn có chắc muốn khóa địa chỉ lấy hàng "<Điều kiện giao hàng · Địa điểm giao hàng>"?" / "Bạn có chắc muốn mở khóa địa chỉ lấy hàng "…"?"'],
        ['Nút Khóa / Mở khóa', 'Button', 'Xác nhận đổi trạng thái.'],
        ['Nút Hủy', 'Button', 'Đóng hộp, không thay đổi.'],
    ]),
    'ui_widths': UI4W,
    'events': [
        ['Bấm Khóa / Mở khóa', 'Click', 'After:\n– Hiện hộp xác nhận kèm thông tin địa chỉ.'],
        ['Bấm Khóa / Mở khóa trong hộp', 'Click', 'Before:\n– Kiểm tra quyền.\nDuring:\n– Địa chỉ đã ở trạng thái đích hoặc không còn → "Trạng thái đã bị thay đổi. Vui lòng load lại trang".\n' + TRUOC_LUU + '\nAfter:\n– Đổi trạng thái, ghi nhận Khóa / Mở khóa trong lịch sử, tải lại danh sách, báo thành công.'],
        ['Bấm Hủy', 'Click', 'After:\n– Đóng hộp, không thay đổi.'],
    ],
})

# 2.7 Lịch sử --------------------------------------------------------------------
FR.append({
    'ten': 'Xem lịch sử thay đổi',
    'qtc': 'Quy tắc ghi lịch sử và hiển thị lịch sử.',
    'gioi_thieu': [
        ['Tên chức năng', 'Xem lịch sử thay đổi địa chỉ lấy hàng'],
        ['Mô tả', 'Liệt kê các lần thao tác trên MỘT địa chỉ (Tạo mới, Thay đổi thông tin, Khóa, Mở khóa, Xóa), mới nhất ở trên, kèm người thực hiện, thời điểm, giá trị cũ → mới.'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK],
        ['Dòng sự kiện chính', '1. Người dùng bấm Lịch sử ở dòng địa chỉ.\n2. Hệ thống mở cửa sổ "Lịch sử thay đổi: <Mã - Tên nhà cung cấp> · <Điều kiện giao hàng>" và liệt kê các mốc.'],
        ['Dòng sự kiện phụ', '• Lọc theo Loại hành động, Người thực hiện, Từ ngày / Đến ngày bằng nút Bộ lọc trong cửa sổ.\n• Các trường được ghi: Điều kiện giao hàng ("Mã - Tên"), Địa điểm giao hàng, Cảng đi (tên cảng), Trạng thái.\n• Dòng nhà cung cấp không có nút Lịch sử (lịch sử ghi theo từng địa chỉ).'],
    ],
    'menu_them': ' => Lịch sử {icon:btn_lichsu_row} (ở dòng địa chỉ)',
    'ghi_chu_layout': POPUP % '"Lịch sử thay đổi"',
    'anh': [('16_history', 'Cửa sổ Lịch sử thay đổi của một địa chỉ lấy hàng')],
    'ui': ui(UI6, [
        ['Nút Lịch sử (cột Hành động)', 'Button', 'Enable', 'Hiển thị', 'Có ở mọi dòng địa chỉ (kể cả địa chỉ Khóa).'],
        ['Tiêu đề cửa sổ', 'Label', 'Hiển thị', 'Lịch sử thay đổi: <Mã - Tên nhà cung cấp> · <Điều kiện giao hàng>', ''],
        ['Nút Bộ lọc', 'Button', 'Enable', 'Thu gọn', 'Mở các ô lọc Loại hành động, Người thực hiện, Từ ngày, Đến ngày.'],
        ['Danh sách mốc', 'Table/Grid', 'Read-only', 'Theo dữ liệu', '- Mỗi mốc: thời điểm dd/mm/yyyy hh:mm, loại hành động, "Người thực hiện: Họ tên — Phòng ban".\n- Dòng thay đổi: "<Trường>: giá trị cũ → giá trị mới".\n- Chưa có dữ liệu: "Chưa có lịch sử thao tác nào."'],
        ['Nút Đóng', 'Button', 'Enable', 'Hiển thị', 'Đóng cửa sổ.'],
    ]),
    'ui_widths': UI6W,
    'events': [
        ['Bấm Lịch sử', 'Click', 'After:\n– Tải lịch sử của địa chỉ, mới nhất trên cùng.'],
        ['Chọn điều kiện ở Bộ lọc', 'Change', 'After:\n– Lọc lại các mốc; không có mốc khớp → "Không có lịch sử phù hợp bộ lọc."'],
        ['Bấm Đóng', 'Click', 'After:\n– Đóng cửa sổ.'],
    ],
})

# 2.8 Import ---------------------------------------------------------------------
FR.append({
    'ten': 'Import địa chỉ lấy hàng từ file Excel', 'uc': 'uc_import',
    'qtc': 'Quy tắc Import file, Validate dữ liệu, Thông báo.',
    'gioi_thieu': [
        ['Tên chức năng', 'Import địa chỉ lấy hàng từ file Excel'],
        ['Mô tả', 'Thêm nhiều địa chỉ lấy hàng từ file Excel theo file mẫu. Mỗi dòng file THÊM 1 địa chỉ cho nhà cung cấp, không xoá / sửa địa chỉ đang có (BR-09).'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK],
        ['Dòng sự kiện chính', '1. Người dùng bấm Import Excel, hệ thống mở cửa sổ "Import địa chỉ lấy hàng".\n2. Bấm Tải file mẫu (Mau_import_dia_chi_lay_hang.xlsx), điền dữ liệu.\n3. Bấm Chọn file Excel, chọn file, bấm Load lên bảng: dữ liệu hiện ở bảng xem trước.\n4. Bấm Validate: hệ thống kiểm tra từng dòng (chưa ghi dữ liệu), hiện Tổng / Hợp lệ / Lỗi; dòng lỗi tô đỏ kèm lý do.\n5. Sửa dòng lỗi rồi Validate lại, hoặc bấm Bỏ dòng lỗi.\n6. Khi không còn dòng lỗi, bấm Import: hệ thống ghi từng dòng, ghi nhận Tạo mới trong lịch sử, báo "Import thành công N địa chỉ lấy hàng", tải lại danh sách.'],
        ['Dòng sự kiện phụ', '• File quá 500 dòng dữ liệu → "File có X dòng dữ liệu, vượt quá giới hạn 500 dòng mỗi lần import. Vui lòng tách file và import nhiều lần."\n• Dòng không còn hợp lệ lúc ghi (dữ liệu vừa đổi) → bị bỏ qua, báo "Import xong: a thành công, b dòng lỗi bị bỏ qua".\n• Bấm Xoá trạng thái validate để sửa lại cả dòng đã khóa.\n• Bấm Làm mới để làm lại từ đầu; Đóng để thoát.'],
    ],
    'menu_them': ' => Import Excel {icon:btn_import}',
    'ghi_chu_layout': POPUP % '"Import địa chỉ lấy hàng"',
    'anh': [('21_import_open', 'Cửa sổ Import địa chỉ lấy hàng khi vừa mở'), ('22_import_loaded', 'Dữ liệu sau khi Load lên bảng'),
            ('23_import_validated', 'Kết quả Validate — dòng lỗi nêu rõ lý do')],
    'ui': ui(UI7I, [
        ['Nút Chọn file Excel', 'Button', 'Enable', '–', '–', 'Chọn file .xlsx, hiện tên file bên cạnh.'],
        ['Nút Tải file mẫu', 'Button', 'Enable', '–', '–', 'Tải Mau_import_dia_chi_lay_hang.xlsx: dòng 1 tên cột (cột bắt buộc có *), dòng 2 hướng dẫn, 2 dòng dữ liệu mẫu.'],
        ['Nút Load lên bảng', 'Button', 'Enable / Disable', '–', 'Disable', 'Bấm được khi đã chọn file; đọc file lên bảng xem trước.'],
        ['Nút Validate', 'Button', 'Enable / Disable', '–', 'Disable', 'Bấm được khi bảng có dữ liệu; kiểm tra từng dòng, chưa ghi dữ liệu.'],
        ['Nút Import', 'Button', 'Enable / Disable', '–', 'Disable', 'Chỉ bấm được khi đã Validate, còn ≥ 1 dòng hợp lệ và KHÔNG còn dòng lỗi.'],
        ['Ô Tổng / Hợp lệ / Lỗi', 'Label', 'Read-only', '–', 'Tổng: 0', 'Tổng hiện sau Load; Hợp lệ, Lỗi hiện sau Validate.'],
        ['Cột Mã nhà cung cấp *', 'Table/Grid', 'Enable', 'Có', 'Theo file', '- Mã nhà cung cấp đang hoạt động, không phân biệt hoa thường.\n- Trống: "Mã nhà cung cấp không được để trống"; sai: "Mã nhà cung cấp không tồn tại hoặc đã ngừng hoạt động".'],
        ['Cột Mã điều kiện giao hàng *', 'Table/Grid', 'Enable', 'Có', 'Theo file', '- Mã điều kiện giao hàng đang Hoạt động (VD: FOB, CIF).\n- Trống: "Mã điều kiện giao hàng không được để trống"; sai / khóa: "Mã điều kiện giao hàng không tồn tại hoặc đang bị khoá".'],
        ['Cột Địa điểm giao hàng', 'Table/Grid', 'Enable', 'Có điều kiện', 'Theo file', '- Tối đa 255 ký tự ("Địa điểm giao hàng tối đa 255 ký tự").\n- Trống cả Địa điểm lẫn Cảng đi: "Phải nhập Địa điểm giao hàng hoặc Cảng đi".'],
        ['Cột Cảng đi', 'Table/Grid', 'Enable', 'Có điều kiện', 'Theo file', 'Tên cảng đúng như Danh mục cảng, đang Hoạt động; sai: "Cảng đi không tồn tại hoặc đang bị khoá".'],
        ['Cột Trạng thái', 'Table/Grid', 'Enable', 'Không', 'Theo file', 'Hoạt động / Khóa; để trống = Hoạt động; giá trị khác: "Trạng thái chỉ nhận "Hoạt động" hoặc "Khóa"".'],
        ['Nút Bỏ dòng lỗi', 'Button', 'Enable', '–', '–', 'Loại các dòng lỗi khỏi bảng xem trước.'],
        ['Nút Xoá trạng thái validate', 'Button', 'Enable', '–', '–', 'Mở khóa mọi dòng để sửa lại, phải Validate lại.'],
        ['Nút Đóng / Làm mới', 'Button', 'Enable', '–', '–', 'Đóng cửa sổ / xoá file và bảng, làm lại từ đầu.'],
    ]),
    'ui_widths': UI7IW,
    'events': [
        ['Bấm Load lên bảng', 'Click', 'During:\n– Quá 500 dòng → báo giới hạn 500 dòng.\nAfter:\n– Hiện dữ liệu lên bảng xem trước, ô Tổng = số dòng.'],
        ['Bấm Validate', 'Click', 'Before:\n– Kiểm tra quyền.\nDuring:\n– Mỗi dòng kiểm theo BR-09; trùng hẳn 1 địa chỉ với dòng khác trong file: "Địa chỉ bị trùng với dòng n trong file"; đã có trong hệ thống: "Địa chỉ lấy hàng đã tồn tại trong hệ thống".\nAfter:\n– Hiện Tổng / Hợp lệ / Lỗi, toast "Validate xong: X hợp lệ, Y không hợp lệ" (hoặc "Validate thành công"); dòng lỗi tô đỏ kèm lý do, dòng hợp lệ bị khóa.'],
        ['Bấm Import', 'Click', 'Before:\n– Đã Validate, không còn dòng lỗi.\nDuring:\n– Hệ thống kiểm lại từng dòng ngay trước khi ghi.\n' + TRUOC_LUU + '\nAfter:\n– Ghi mỗi dòng thành 1 địa chỉ mới, ghi nhận Tạo mới trong lịch sử.\n– Báo "Import thành công N địa chỉ lấy hàng", đóng cửa sổ, tải lại danh sách; có dòng bị bỏ qua thì hiện bảng kết quả.'],
        ['Bấm Bỏ dòng lỗi / Xoá trạng thái validate', 'Click', 'After:\n– Bỏ dòng lỗi khỏi bảng / mở khóa các dòng để sửa.'],
        ['Bấm Đóng / Làm mới', 'Click', 'After:\n– Đóng cửa sổ / xoá dữ liệu đang xem để làm lại.'],
    ],
})

# 2.9 Xuất Excel -------------------------------------------------------------------
EXPORT_FIELDS = ['Mã nhà cung cấp', 'Tên nhà cung cấp', 'Điều kiện giao hàng', 'Địa điểm giao hàng', 'Cảng đi', 'Trạng thái',
                 'Người tạo', 'Ngày tạo', 'Người cập nhật', 'Ngày cập nhật']
FR.append({
    'ten': 'Xuất danh sách ra Excel', 'uc': 'uc_xuat',
    'qtc': 'Quy tắc Excel, Cấu hình cột.',
    'gioi_thieu': [
        ['Tên chức năng', 'Xuất danh sách địa chỉ lấy hàng ra Excel'],
        ['Mô tả', 'Xuất toàn bộ địa chỉ khớp bộ lọc đang áp dụng (mọi trang) ra file Excel dạng PHẲNG: mỗi dòng file là một địa chỉ, kèm Mã và Tên nhà cung cấp (BR-10).'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK],
        ['Dòng sự kiện chính', '1. Người dùng lọc danh sách (nếu cần), bấm Xuất Excel.\n2. Hệ thống mở cửa sổ "Chọn trường xuất file", tích sẵn các trường theo cột đang hiện (cột Nhà cung cấp tích cả Mã và Tên nhà cung cấp).\n3. Người dùng tích / bỏ tích, kéo ☰ đổi thứ tự rồi bấm Xuất file.\n4. Hệ thống tải file danh_muc_dia_chi_lay_hang.xlsx, báo "Xuất Excel thành công."'],
        ['Dòng sự kiện phụ', '• Bỏ chọn hết trường → nút Xuất file không bấm được.\n• Kết quả rỗng vẫn xuất file (tiêu đề + tên cột).\n• Lỗi hệ thống → "Lỗi khi xuất Excel".'],
    ],
    'menu_them': ' => Xuất Excel {icon:btn_xuatexcel}',
    'ghi_chu_layout': POPUP % '"Chọn trường xuất file"',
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
        ['Bấm Xuất file', 'Click', 'During:\n' + TRUOC_LUU + '\nAfter:\n– Tải file danh_muc_dia_chi_lay_hang.xlsx: tiêu đề "Danh mục địa chỉ lấy hàng", cột theo thứ tự đã chọn, mỗi địa chỉ khớp bộ lọc một dòng, nhà cung cấp theo đúng thứ tự đang sắp trên màn hình; báo "Xuất Excel thành công."'],
        ['Bấm Đóng', 'Click', 'After:\n– Đóng cửa sổ.'],
    ],
})

# 2.10 In ---------------------------------------------------------------------------
PRINT_COLS = ['STT', 'Mã NCC', 'Tên nhà cung cấp', 'Điều kiện giao hàng', 'Địa điểm giao hàng', 'Cảng đi', 'Người tạo', 'Ngày tạo', 'Trạng thái']
FR.append({
    'ten': 'In danh sách địa chỉ lấy hàng', 'uc': 'uc_in',
    'qtc': 'Quy tắc In.',
    'gioi_thieu': [
        ['Tên chức năng', 'In danh sách địa chỉ lấy hàng'],
        ['Mô tả', 'Xem trước và in danh sách địa chỉ khớp bộ lọc đang áp dụng (mọi trang) dạng PHẲNG, mỗi dòng một địa chỉ (BR-10).'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK],
        ['Dòng sự kiện chính', '1. Người dùng lọc danh sách (nếu cần), bấm In.\n2. Hệ thống mở cửa sổ xem trước bản in, tiêu đề "DANH MỤC ĐỊA CHỈ LẤY HÀNG", chia trang khổ A4.\n3. Người dùng bấm In trong cửa sổ để mở hộp thoại in của trình duyệt.'],
        ['Dòng sự kiện phụ', '• Bấm × ở góc phải → đóng cửa sổ xem trước, không in.\n• Danh sách rỗng → bản in chỉ có tiêu đề và tên cột.'],
    ],
    'menu_them': ' => In {icon:btn_in}',
    'ghi_chu_layout': POPUP % 'xem trước bản in',
    'anh': [('19_print', 'Cửa sổ xem trước bản in danh sách địa chỉ lấy hàng')],
    'ui': ui(UI6, [
        ['Tiêu đề bản in', 'Label', 'Hiển thị', 'DANH MỤC ĐỊA CHỈ LẤY HÀNG', 'Kèm tiêu đề công ty theo khuôn in chung.'],
        ['Bảng in', 'Table/Grid', 'Read-only', 'Theo bộ lọc', '%d cột: %s. Nhà cung cấp theo thứ tự đang sắp trên màn hình, địa chỉ trong một nhà cung cấp theo thứ tự tạo.' % (len(PRINT_COLS), ', '.join(PRINT_COLS))],
        ['Nút In', 'Button', 'Enable', '–', 'Mở hộp thoại in của trình duyệt.'],
        ['Nút × (góc phải)', 'Button', 'Enable', '–', 'Đóng cửa sổ xem trước.'],
    ]),
    'ui_widths': UI6W,
    'events': [
        ['Bấm In (thanh công cụ)', 'Click', 'After:\n– Lấy mọi địa chỉ khớp bộ lọc + thứ tự sắp xếp hiện tại, dựng bản in và mở cửa sổ xem trước.'],
        ['Bấm In trong cửa sổ', 'Click', 'After:\n– Mở hộp thoại in của trình duyệt.'],
        ['Bấm ×', 'Click', 'After:\n– Đóng cửa sổ.'],
    ],
})

# 2.11 Xem chi tiết ----------------------------------------------------------------
FR.append({
    'ten': 'Xem địa chỉ lấy hàng của nhà cung cấp', 'uc': 'uc_xem',
    'qtc': 'Màn Xem chi tiết, Phân quyền.',
    'gioi_thieu': [
        ['Tên chức năng', 'Xem địa chỉ lấy hàng của nhà cung cấp'],
        ['Mô tả', 'Xem toàn bộ địa chỉ lấy hàng của một nhà cung cấp ở chế độ chỉ đọc.'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK],
        ['Dòng sự kiện chính', '1. Người dùng bấm vào tên nhà cung cấp trên bảng.\n2. Hệ thống mở cửa sổ "Xem địa chỉ lấy hàng": ô Nhà cung cấp và bảng địa chỉ chỉ đọc (kể cả địa chỉ đang Khóa).'],
        ['Dòng sự kiện phụ', '• Nhà cung cấp không còn địa chỉ (vừa bị xoá hết) → báo "Nhà cung cấp không tồn tại.", không mở cửa sổ.'],
    ],
    'menu_them': ' => Bấm tên nhà cung cấp',
    'ghi_chu_layout': POPUP % '"Xem địa chỉ lấy hàng"',
    'anh': [('17_detail', 'Cửa sổ Xem địa chỉ lấy hàng ở chế độ chỉ đọc')],
    'ui': ui(UI6, [
        ['Nhà cung cấp', 'Textbox', 'Read-only', '"Mã - Tên" nhà cung cấp', 'Ô xám, không sửa được.'],
        ['Bảng địa chỉ', 'Table/Grid', 'Read-only', 'Mọi địa chỉ của nhà cung cấp', 'Cột STT, Điều kiện giao hàng, Địa điểm giao hàng, Cảng đi, Trạng thái; không có nút Xóa dòng, không có nút Thêm địa chỉ lấy hàng.'],
        ['Nút Đóng', 'Button', 'Enable', 'Hiển thị', 'Đóng cửa sổ. Không có nút Lưu.'],
    ]),
    'ui_widths': UI6W,
    'events': [
        ['Bấm tên nhà cung cấp', 'Click', 'After:\n– Tải địa chỉ của nhà cung cấp, mở cửa sổ chỉ đọc.'],
        ['Bấm Đóng', 'Click', 'After:\n– Đóng cửa sổ.'],
    ],
})

# 2.12 Tùy chỉnh cột ---------------------------------------------------------------
FR.append({
    'ten': 'Tùy chỉnh cột hiển thị',
    'qtc': 'Tùy chỉnh cột.',
    'gioi_thieu': [
        ['Tên chức năng', 'Tùy chỉnh cột hiển thị'],
        ['Mô tả', 'Ẩn / hiện và đổi thứ tự các cột của bảng danh sách; cấu hình lưu theo từng người dùng.'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK],
        ['Dòng sự kiện chính', '1. Người dùng bấm Cấu hình cột hiển thị.\n2. Hệ thống mở cửa sổ "Tuỳ chỉnh cột".\n3. Người dùng tích / bỏ tích, kéo ☰ đổi thứ tự, bấm Lưu.\n4. Hệ thống áp dụng lên bảng, lưu cấu hình, báo "Cập nhật thành công".'],
        ['Dòng sự kiện phụ', '• Cột STT, Nhà cung cấp, Hành động là cột khóa: không bỏ tích, không kéo được.\n• Bấm Đóng → bỏ các thay đổi vừa chỉnh.'],
    ],
    'menu_them': ' => Cấu hình cột hiển thị {icon:btn_cauhinhcot}',
    'ghi_chu_layout': POPUP % '"Tuỳ chỉnh cột"',
    'anh': [('25_colcfg', 'Cửa sổ Tuỳ chỉnh cột — STT, Nhà cung cấp, Hành động bị khóa')],
    'ui': ui(UI6, [
        ['Dòng hướng dẫn', 'Label', 'Hiển thị', '–', '"Tích chọn cột cần hiển thị, kéo ☰ để đổi thứ tự cột trên bảng."'],
        ['Danh sách cột', 'Table/Grid', 'Enable', 'Theo cấu hình đã lưu', '11 cột theo thứ tự trên bảng. Mặc định ẩn: Người cập nhật, Ngày cập nhật.'],
        ['Cột khóa', 'Table/Grid', 'Disable', 'Luôn tích', 'STT, Nhà cung cấp, Hành động: ô tích xám kèm biểu tượng khóa, không ẩn và không đổi vị trí được.'],
        ['Nút Chọn tất cả / Bỏ chọn hết', 'Button', 'Enable', '–', 'Tích / bỏ tích mọi cột (trừ cột khóa).'],
        ['Dòng đếm', 'Label', 'Hiển thị', 'Đang chọn x/11 cột', ''],
        ['Nút Lưu', 'Button', 'Enable', '–', 'Áp dụng và lưu cấu hình cho người dùng; báo "Cập nhật thành công" (lỗi: "Thao tác thất bại").'],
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
    'menu': [('Mua hàng', 'menu_phanhe'), ('Danh mục', 'menu_nhom'), ('Địa chỉ lấy hàng', 'menu_muc')],
    'muc_dich': [
        'Là căn cứ nghiệm thu chức năng.',
        'Làm rõ cách hiển thị cây Nhà cung cấp ▸ địa chỉ, cách lưu cả bộ địa chỉ của một nhà cung cấp trong một cửa sổ (chỉ ghi dòng thay đổi), điều kiện bắt buộc của một địa chỉ (Điều kiện giao hàng + Địa điểm giao hàng hoặc Cảng đi) và quy tắc Khóa / Xóa / Import theo từng địa chỉ.',
    ],
    'thuat_ngu': [
        ['NCC', 'Nhà cung cấp — khách hàng được đánh dấu là nhà cung cấp trong danh mục khách hàng.'],
        ['Địa chỉ lấy hàng', 'Nơi nhận hàng của một nhà cung cấp, gồm Điều kiện giao hàng + Địa điểm giao hàng và/hoặc Cảng đi. Một nhà cung cấp có thể có nhiều địa chỉ.'],
        ['Điều kiện giao hàng', 'Điều kiện giao nhận quốc tế (FOB, CIF, EXW…) lấy từ Danh mục điều kiện giao hàng, hiển thị "Mã - Tên".'],
        ['Cảng đi', 'Cảng xuất hàng, lấy từ Danh mục cảng đến - Cảng đi.'],
        ['Dòng cha / dòng con', 'Trên bảng danh sách: dòng cha là nhà cung cấp, dòng con là từng địa chỉ của nhà cung cấp đó.'],
        ['Hoạt động', 'Trạng thái địa chỉ đang dùng được.'],
        ['Khóa', 'Địa chỉ vẫn nằm trong danh mục, xem được lịch sử nhưng không xóa được và không sửa được nội dung cho tới khi mở khóa.'],
    ],
    'quyen_truoc': ['Màn hình dùng một quyền duy nhất "%s" (nhóm Danh mục dùng chung) cho cả xem lẫn thao tác. Danh mục dùng chung toàn hệ thống, không chia theo công ty.' % QUYEN],
    'quyen_rows': [[QUYEN, 'Xem danh sách, tìm kiếm, xem địa chỉ của nhà cung cấp, lịch sử, tùy chỉnh cột, In, Xuất Excel; Thêm mới, Chỉnh sửa, Xóa, Khóa / Mở khóa, Import Excel.']],
    'ma_tran': [['Chức năng', QUYEN, 'Không có quyền']] + [[f, 'Có', 'Không'] for f in FR_NAMES],
    'ma_tran_widths': [2.6, 1.3, 1.1],
    'quyen_sau': ['Thiếu quyền: mục "Địa chỉ lấy hàng" không hiện trên menu; mở thẳng màn hình thì bị từ chối, không thấy dữ liệu.',
                  'Phạm vi dữ liệu: mọi người dùng có quyền thấy và thao tác toàn bộ địa chỉ lấy hàng của mọi nhà cung cấp.'],
    'fr': FR,
    'quy_tac': [
        ('BR-01', 'Cây Nhà cung cấp ▸ địa chỉ', [
            '– Mỗi địa chỉ lấy hàng là một bản ghi danh mục riêng (trạng thái, người tạo / cập nhật, lịch sử riêng).',
            '– Danh sách chỉ hiện nhà cung cấp đã có ít nhất 1 địa chỉ; phân trang, số thứ tự và tổng "N" đếm theo NHÀ CUNG CẤP.',
            '– Mặc định mở sẵn mọi nhà cung cấp trên trang; địa chỉ trong một nhà cung cấp xếp theo thứ tự tạo.',
            '– Nhà cung cấp đã bị xoá khỏi danh mục khách hàng nhưng còn địa chỉ: vẫn hiện, xem / sửa được theo tên đã lưu kèm địa chỉ.'], ['Xem danh sách', 'Xem', 'Chỉnh sửa']),
        ('BR-02', 'Sắp xếp', [
            '– Mặc định: nhà cung cấp có địa chỉ tạo gần nhất lên đầu.',
            '– Cột Nhà cung cấp: theo tên nhà cung cấp; cột Ngày tạo / Ngày cập nhật: theo ngày tạo / ngày cập nhật GẦN NHẤT trong các địa chỉ của nhà cung cấp.',
            '– In và Xuất Excel theo đúng thứ tự nhà cung cấp đang sắp trên màn hình.'], ['Xem danh sách', 'In', 'Xuất Excel']),
        ('BR-03', 'Tìm kiếm và lọc theo địa chỉ', [
            '– Từ khóa tìm gần đúng theo Mã nhà cung cấp, Tên nhà cung cấp, Địa điểm giao hàng.',
            '– Mọi điều kiện áp lên từng địa chỉ: nhà cung cấp hiện ra khi có ít nhất 1 địa chỉ khớp và chỉ kèm các địa chỉ khớp; số "<n> địa chỉ" dưới tên là số địa chỉ khớp.',
            '– Ô lọc Điều kiện giao hàng / Cảng đi chỉ có giá trị đang Hoạt động.'], ['Tìm kiếm và lọc', 'In', 'Xuất Excel']),
        ('BR-04', 'Lưu theo nhà cung cấp', [
            '– Cửa sổ Tạo / Sửa lưu cả bảng địa chỉ của một nhà cung cấp trong một lần; bảng phải còn ít nhất 1 dòng.',
            '– Hệ thống so với dữ liệu đang có: dòng mới → tạo địa chỉ; dòng đã có mà đổi → cập nhật; địa chỉ bị bỏ khỏi bảng → xoá; dòng không đổi → giữ nguyên (không ghi lịch sử).',
            '– Tạo mới mà chọn nhà cung cấp đã có địa chỉ: nạp các địa chỉ cũ vào bảng để sửa tiếp, không tạo bộ thứ hai.',
            '– Không đổi được nhà cung cấp trong cửa sổ Sửa.'], ['Thêm mới', 'Chỉnh sửa']),
        ('BR-05', 'Dữ liệu một địa chỉ', [
            '– Điều kiện giao hàng: bắt buộc.',
            '– Địa điểm giao hàng hoặc Cảng đi: phải có ít nhất 1 ("%s").' % MAU1,
            '– Địa điểm giao hàng tối đa 255 ký tự, cắt khoảng trắng đầu / cuối.',
            '– Trạng thái: Hoạt động / Khóa, mặc định Hoạt động.'], ['Thêm mới', 'Chỉnh sửa', 'Import']),
        ('BR-06', 'Điều kiện giao hàng / Cảng đi bị khóa', [
            '– Chỉ chọn mới được Điều kiện giao hàng / Cảng đi đang Hoạt động.',
            '– Địa chỉ đang dùng giá trị đã bị khóa sau đó: danh sách và cửa sổ hiện kèm biểu tượng ổ khóa; giữ nguyên thì vẫn lưu được.'], ['Xem danh sách', 'Thêm mới', 'Chỉnh sửa', 'Import']),
        ('BR-07', 'Khóa / Mở khóa', [
            '– Khóa / Mở khóa theo từng địa chỉ, ở cột Hành động hoặc đổi Trạng thái trong cửa sổ Sửa.',
            '– Địa chỉ đang Khóa: ẩn Xóa; trong cửa sổ Sửa chỉ đổi được Trạng thái, không bỏ khỏi bảng được.',
            '– Thao tác trùng (người khác vừa khóa / mở khóa) → "Trạng thái đã bị thay đổi. Vui lòng load lại trang", không ghi lịch sử trùng.'], ['Khóa / Mở khóa', 'Chỉnh sửa']),
        ('BR-08', 'Xóa', [
            '– Chỉ xóa địa chỉ đang Hoạt động; xóa hẳn, có ghi lịch sử Xóa.',
            '– Không màn nào khác tham chiếu tới địa chỉ lấy hàng nên địa chỉ Hoạt động luôn xóa được.',
            '– Xóa địa chỉ cuối cùng → nhà cung cấp không còn hiện trên danh sách.'], ['Xóa', 'Chỉnh sửa']),
        ('BR-09', 'Import', [
            '– Mỗi dòng file thêm 1 địa chỉ mới cho nhà cung cấp, không xoá / sửa địa chỉ đang có.',
            '– Mã nhà cung cấp: nhà cung cấp đang hoạt động; Mã điều kiện giao hàng, Tên cảng đi: đang Hoạt động; so không phân biệt hoa thường.',
            '– Một dòng trùng hẳn (cùng nhà cung cấp, điều kiện, địa điểm, cảng) với dòng khác trong file hoặc với địa chỉ đã có thì bị báo lỗi.',
            '– Tối đa 500 dòng dữ liệu mỗi lần; chỉ Import khi đã Validate và không còn dòng lỗi.'], ['Import']),
        ('BR-10', 'In / Xuất Excel', [
            '– Lấy mọi địa chỉ khớp bộ lọc đang áp dụng (không chỉ trang đang xem), dạng phẳng mỗi dòng một địa chỉ.',
            '– Xuất Excel: tên file danh_muc_dia_chi_lay_hang.xlsx, cột theo thứ tự người dùng chọn.'], ['In', 'Xuất Excel']),
    ],
    'phan5': {
        'cau_dan': 'Tại thời điểm phát hành tài liệu (08/12/2026), chưa có màn hình nào trên HRM đọc hoặc chọn dữ liệu Địa chỉ lấy hàng; dữ liệu chỉ được quản lý tại chính màn hình này. Khi có màn hình sử dụng (ví dụ form vận chuyển hàng nhập khẩu) sẽ bổ sung vào bảng dưới.',
        'rows': [('', 'Chưa có màn hình tham chiếu', '')],
    },
}

UML = {
    'actor': 'Người dùng có quyền "%s"' % QUYEN,
    'mains': [('FR-01', 'Xem danh sách địa chỉ lấy hàng', 'view'), ('FR-03', 'Thêm mới địa chỉ lấy hàng', 'crud'),
              ('FR-04', 'Chỉnh sửa địa chỉ lấy hàng', 'crud'), ('FR-05', 'Xóa địa chỉ lấy hàng', 'action'),
              ('FR-06', 'Khóa / Mở khóa địa chỉ lấy hàng', 'action'), ('FR-08', 'Import địa chỉ lấy hàng từ Excel', 'io'),
              ('FR-09', 'Xuất danh sách ra Excel', 'io'), ('FR-10', 'In danh sách địa chỉ lấy hàng', 'io')],
    'subs': [('FR-02', 'Tìm kiếm và lọc', 'view'), ('FR-11', 'Xem địa chỉ lấy hàng của NCC', 'view'),
             ('FR-12', 'Tùy chỉnh cột hiển thị', 'view'), ('FR-07', 'Xem lịch sử thay đổi', 'view')],
    'rieng': [('FR-03', 'Thêm mới địa chỉ lấy hàng', 'crud', 'uc_them'), ('FR-04', 'Chỉnh sửa địa chỉ lấy hàng', 'crud', 'uc_sua'),
              ('FR-05', 'Xóa địa chỉ lấy hàng', 'action', 'uc_xoa'), ('FR-06', 'Khóa / Mở khóa địa chỉ lấy hàng', 'action', 'uc_khoa'),
              ('FR-08', 'Import địa chỉ lấy hàng từ Excel', 'io', 'uc_import'),
              ('FR-09', 'Xuất danh sách ra Excel', 'io', 'uc_xuat'), ('FR-10', 'In danh sách địa chỉ lấy hàng', 'io', 'uc_in'),
              ('FR-11', 'Xem địa chỉ lấy hàng của NCC', 'view', 'uc_xem')],
}

if __name__ == '__main__':
    scr = L.Screen(HERE)
    print(L.draw_uml(scr, UML['actor'], UML['mains'], UML['subs'], UML['rieng']))
    print('docx:', L.build_srs(scr, S, OUT))
    if '--no-word' not in sys.argv:
        print('Số trang:', L.word_finalize(OUT, PDF))
        r = L.check_docx(OUT)
        assert r['ok'], r
