# -*- coding: utf-8 -*-
"""SRS - Danh sách loại hình XNK (form Danh mục quốc gia, TPE duyệt). Khuôn chép từ danh-muc-kho/docs/warehouses/gen_srs.py.

Nguồn (code HRM worktree develop, khớp origin/develop):
  FE hrm-client/pages/purchase/import-export-types/{index.vue, components/ImportExportTypeModal.vue},
     utils/purchase/catalogs.js, utils/print/list-targets/purchase.js, components/subsystem-menu/purchase.js,
     plugins/vee-validate.js (code_chars, max)
  BE Modules/Purchase: Entities/ImportExportType.php, Http/Requests/ImportExportTypeRequest.php,
     Http/Controllers/V1/{ImportExportTypeController, PurchaseCatalogController}.php, Routes/api.php,
     Services/{ImportExportTypeService, PurchaseCatalogService}.php, Transformers/ImportExportTypeResource/*;
     app/Rules/CodeChars.php, app/Services/CatalogHistoryService.php, app/ExcelExport/ExportColumnRegistry.php,
     app/Support/CatalogImportOutcome.php, app/Support/Permissions/Catalog/master_data.php (quyền)
  Nghiệp vụ: danh-muc-cang-dkgh/plan.md (checkpoint 03/12/2026 + #12407), khao-sat.md mục 5.
Chạy:  python gen_srs.py          (dựng + Word cập nhật mục lục + PDF out/ + tự kiểm)
       python gen_srs.py --no-word (chỉ dựng .docx)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'danh-muc-kho', 'docs'))
import _lib_win as L  # noqa: E402

TEN = 'Danh sách loại hình XNK'
OUT = os.path.join(HERE, 'SRS - %s.docx' % TEN)
PDF = os.path.join(HERE, 'out', 'SRS - %s.pdf' % TEN)
QUYEN = 'Quản lý danh sách loại hình XNK'
Q = 'Người dùng có quyền thực hiện chức năng (quyền "%s")' % QUYEN
DK = '1. Người dùng đăng nhập thành công.\n2. Người dùng có quyền "%s".' % QUYEN
TRUOC_LUU = '– Nếu có lỗi kiểm tra → gửi thông báo lỗi theo quy tắc thông báo chung SRS_Các quy tắc chung_VN_1.0, không thực hiện bước After.'
POPUP = 'Cửa sổ "%s" được mở ngay trên màn hình danh sách theo đường dẫn ở trên.'
TRUNG = 'Trạng thái đã bị thay đổi. Vui lòng load lại trang'
KHOA_423 = 'Bản ghi đang bị khoá, vui lòng mở khoá trước khi cập nhật.'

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


# ------------------------------------------------------------------ Phần 5 (dò code FE/BE 08/12/2026)
# Ngoài chính màn này, HRM chưa có màn nào chọn / hiển thị loại hình XNK. Dữ liệu tờ khai hải quan (chưa có màn trên HRM)
# chỉ được đọc để quyết định loại hình còn Xóa được hay không (BR-07).
P5 = [
    ('Mua hàng', 'Tờ khai hải quan (chưa có màn trên HRM; dữ liệu tờ khai đã chọn loại hình được dùng để chặn Xóa)', 'Chưa có trên HRM'),
]

FR = []

# 2.1 Xem danh sách -------------------------------------------------------------
FR.append({
    'ten': 'Xem danh sách loại hình XNK',
    'qtc': 'Màn Danh sách, Sắp xếp dữ liệu bảng, Phân trang, Cấu hình cột.',
    'gioi_thieu': [
        ['Tên chức năng', 'Xem danh sách loại hình XNK'],
        ['Mô tả', 'Hiển thị các loại hình xuất nhập khẩu (XNK) của công ty người dùng đang làm việc (cả Hoạt động lẫn Khóa), có phân trang, sắp xếp và các nút thao tác theo từng dòng.'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK],
        ['Dòng sự kiện chính', '1. Người dùng mở màn Danh sách loại hình XNK theo đường dẫn menu.\n2. Hệ thống tải trang đầu (10 dòng), loại hình tạo gần nhất ở trên cùng.\n3. Bảng hiển thị dữ liệu, chân bảng ghi "Hiển thị a–b / N".'],
        ['Dòng sự kiện phụ', '• Chỉ hiện loại hình của công ty đang làm việc (BR-01); không xác định được công ty → bảng trống.\n• Không có bản ghi khớp → bảng hiện "Không có dữ liệu phù hợp."\n• Lỗi tải dữ liệu → toast "Lỗi khi tải dữ liệu".\n• Phiên đăng nhập hết hạn → xử lý theo quy tắc chung (đưa về màn đăng nhập).'],
    ],
    'anh': [('01_list', 'Màn Danh sách loại hình XNK lúc mới truy cập'),
            ('03_rowmenu', 'Cột Hành động: dòng đủ 4 nút hiện Sửa, Xóa và nút ba chấm "Hành động khác" (Khóa, Lịch sử)')],
    'ui': ui(UI6, [
        ['Tiêu đề bảng', 'Label', 'Hiển thị', 'Danh sách loại hình XNK', 'Tiêu đề khối danh sách và tiêu đề trang.'],
        ['Nút Tạo mới', 'Button', 'Enable / Ẩn', 'Hiển thị', '- Mở cửa sổ "Tạo loại hình XNK" (mục 2.3).\n- Ẩn khi thiếu quyền.'],
        ['Nút In', 'Button', 'Enable', 'Hiển thị', 'Mở cửa sổ xem trước bản in danh sách (mục 2.10).'],
        ['Nút Xuất Excel', 'Button', 'Enable', 'Hiển thị', 'Mở cửa sổ "Chọn trường xuất file" (mục 2.9).'],
        ['Nút Import Excel', 'Button', 'Enable / Ẩn', 'Hiển thị', '- Mở cửa sổ "Import loại hình XNK" (mục 2.8).\n- Ẩn khi thiếu quyền.'],
        ['Nút Cấu hình cột hiển thị', 'Button', 'Enable', 'Hiển thị', 'Biểu tượng cột, mở cửa sổ "Tuỳ chỉnh cột" (mục 2.12).'],
        ['Cột STT', 'Table/Grid', 'Read-only', 'Hiển thị', 'Số thứ tự liên tục qua các trang. Cột khóa, không ẩn được.'],
        ['Cột Mã loại hình', 'Table/Grid', 'Read-only', 'Hiển thị', '- Sắp xếp được.\n- Chữ dạng liên kết: bấm vào mở cửa sổ "Xem loại hình XNK" (mục 2.11).\n- Cột khóa, không ẩn được.'],
        ['Cột Tên loại hình', 'Table/Grid', 'Read-only', 'Hiển thị', 'Sắp xếp được. Tên dài tự xuống dòng.'],
        ['Cột Khai kết hợp', 'Table/Grid', 'Read-only', 'Hiển thị', '"Có" / "Không", căn giữa.'],
        ['Cột Hướng dẫn sử dụng', 'Table/Grid', 'Read-only', 'Hiển thị', '- Hiện dạng chữ thường (đã bỏ định dạng đậm, nghiêng, bảng…), tối đa 2 dòng, phần dư thay bằng "…".\n- Rê chuột xem đủ nội dung.'],
        ['Cột Ghi chú', 'Table/Grid', 'Read-only', 'Hiển thị', 'Tối đa 2 dòng, rê chuột xem đủ.'],
        ['Cột Người cập nhật', 'Table/Grid', 'Read-only', 'Ẩn', 'Dạng "Họ tên - Mã phòng ban". Mặc định ẩn, bật ở Tuỳ chỉnh cột.'],
        ['Cột Ngày cập nhật', 'Table/Grid', 'Read-only', 'Ẩn', 'dd/mm/yyyy hh:mm. Sắp xếp được. Mặc định ẩn.'],
        ['Cột Người tạo', 'Table/Grid', 'Read-only', 'Hiển thị', 'Dạng "Họ tên - Mã phòng ban".'],
        ['Cột Ngày tạo', 'Table/Grid', 'Read-only', 'Hiển thị', 'dd/mm/yyyy hh:mm. Sắp xếp được.'],
        ['Cột Trạng thái', 'Table/Grid', 'Read-only', 'Hiển thị', '- "Hoạt động" nền xanh.\n- "Khóa" nền đỏ.'],
        ['Cột Hành động', 'Table/Grid', 'Read-only', 'Hiển thị', '- Sửa: bản ghi Hoạt động, có quyền.\n- Xóa: bản ghi Hoạt động, chưa có tờ khai hải quan nào dùng, có quyền (BR-07).\n- Khóa: bản ghi Hoạt động; Mở khóa: bản ghi đang Khóa (có quyền).\n- Lịch sử: luôn có.\n- Đủ 4 nút thì hiện 2 nút đầu, các nút còn lại nằm trong nút ba chấm "Hành động khác".\n- Nút không dùng được thì ẩn, không làm mờ. Cột khóa, không ẩn được.'],
        ['Phân trang', 'Table/Grid', 'Enable', '10 dòng/trang', 'Chọn 5 / 10 / 20 / 50 / 100 dòng mỗi trang, các nút « ‹ số trang › »; chân bảng "Hiển thị a–b / N".'],
    ]),
    'ui_widths': UI6W,
    'events': [
        ['Mở màn hình', 'System', 'Before:\n– Kiểm tra quyền "%s"; thiếu quyền → menu không hiện, mở thẳng màn bị từ chối.\nAfter:\n– Tải trang 1 theo công ty đang làm việc (BR-01), loại hình tạo gần nhất trên cùng.' % QUYEN],
        ['Bấm tiêu đề cột Mã loại hình / Tên loại hình / Ngày tạo / Ngày cập nhật', 'Click', 'After:\n– Đổi chiều sắp xếp tăng / giảm, tải lại từ trang 1.'],
        ['Chuyển trang / đổi số dòng mỗi trang', 'Click', 'After:\n– Giữ bộ lọc và thứ tự sắp xếp, tải lại dữ liệu; đổi số dòng thì quay về trang 1.'],
        ['Bấm Mã loại hình', 'Click', 'After:\n– Mở cửa sổ "Xem loại hình XNK" (mục 2.11).'],
    ],
})

# 2.2 Tìm kiếm và lọc ----------------------------------------------------------
FR.append({
    'ten': 'Tìm kiếm và lọc',
    'qtc': 'Kịch bản tìm kiếm, Bộ lọc, Dropdown, Phân trang.',
    'gioi_thieu': [
        ['Tên chức năng', 'Tìm kiếm và lọc danh sách loại hình XNK'],
        ['Mô tả', 'Thu hẹp danh sách bằng ô tìm kiếm nhanh (theo mã, tên loại hình) và các ô lọc ở khu vực Tìm kiếm nâng cao: Khai kết hợp, Trạng thái, Người cập nhật.'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK + '\n3. Đang ở màn Danh sách loại hình XNK.'],
        ['Dòng sự kiện chính', '1. Người dùng nhập từ khóa rồi bấm Tìm kiếm hoặc Enter; hoặc bấm Tìm kiếm nâng cao và chọn giá trị ở các ô lọc.\n2. Hệ thống áp đồng thời mọi điều kiện và tải lại danh sách từ trang 1.'],
        ['Dòng sự kiện phụ', '• Ô tìm nhanh chỉ lọc khi bấm Tìm kiếm / Enter; các ô chọn lọc ngay khi chọn.\n• Không có kết quả → "Không có dữ liệu phù hợp."\n• Bấm Làm mới → xoá mọi điều kiện, tải lại danh sách từ trang 1.\n• Bộ lọc không được giữ khi rời sang màn khác hoặc tải lại trang: quay lại là về mặc định.'],
    ],
    'anh': [('02_filter', 'Khu vực tìm kiếm và lọc (đã mở Tìm kiếm nâng cao)')],
    'ui': ui(['STT', 'Tên đối tượng', 'Loại', 'Trạng thái', 'Phạm vi', 'Giá trị ban đầu', 'Mô tả'], [
        ['Ô tìm kiếm nhanh', 'Textbox', 'Enable', 'Chuỗi ký tự', 'Trống', '- Placeholder "Tìm theo mã, tên loại hình".\n- Tìm gần đúng (chứa chuỗi) theo Mã loại hình hoặc Tên loại hình, không phân biệt hoa thường; ký tự % và _ được hiểu đúng là ký tự thường.'],
        ['Nút Tìm kiếm', 'Button', 'Enable', '–', '–', 'Áp dụng từ khóa và các ô lọc.'],
        ['Nút Làm mới', 'Button', 'Enable', '–', '–', 'Xoá mọi điều kiện lọc và sắp xếp, tải lại danh sách.'],
        ['Nút Tìm kiếm nâng cao', 'Button', 'Enable', '–', 'Thu gọn', 'Mở / đóng khu vực các ô lọc (khi mở, nút đổi thành "Ẩn tìm kiếm nâng cao").'],
        ['Nút Cài đặt bộ lọc', 'Button', 'Enable', '–', '–', 'Mở cửa sổ "Cài đặt bộ lọc" chọn ô lọc nào được hiển thị (áp dụng quy tắc chung).'],
        ['Ô Khai kết hợp', 'Dropdown', 'Enable', 'Có / Không', 'Trống', 'Bỏ trống thì không lọc; có nút × xoá lựa chọn.'],
        ['Ô Trạng thái', 'Dropdown', 'Enable', 'Hoạt động / Khóa', 'Trống', 'Bỏ trống thì hiện cả hai trạng thái.'],
        ['Ô Người cập nhật', 'Dropdown', 'Enable', 'Danh sách nhân viên', 'Trống', 'Lọc loại hình có người cập nhật gần nhất là người được chọn; có ô tìm.'],
    ]),
    'ui_widths': [0.45, 1.25, 0.85, 0.8, 1.05, 0.8, 2.6],
    'events': [
        ['Bấm Tìm kiếm / nhấn Enter ở ô tìm nhanh', 'Click', 'After:\n– Áp đồng thời từ khóa và các ô lọc, tải lại bảng từ trang 1.'],
        ['Chọn giá trị ở ô lọc', 'Change', 'After:\n– Tải lại bảng từ trang 1 (gõ ô tìm nhanh không tự tải).'],
        ['Bấm Làm mới', 'Click', 'After:\n– Xoá mọi điều kiện, tải lại danh sách đầy đủ.'],
        ['Bấm Tìm kiếm nâng cao', 'Click', 'After:\n– Mở / đóng khu vực ô lọc.'],
    ],
})

# 2.3 Thêm mới -------------------------------------------------------------------
FORM_ROWS = [
    ['Mã loại hình', 'Textbox', 'Enable', '1–50 ký tự: chữ không dấu, số, dấu - và _', 'Có', 'Trống', '- Placeholder "VD: A11".\n- Duy nhất trên toàn hệ thống, kể cả loại hình của công ty khác (BR-02).\n- Sai ký tự (kể cả khoảng trắng, chữ có dấu): báo đỏ ngay khi gõ "Chỉ gồm chữ không dấu, số, dấu - và _".\n- Quá 50 ký tự: "Vui lòng nhập tối đa 50 ký tự."\n- Bỏ trống: "Bắt buộc phải nhập". Trùng: "Đã tồn tại trên hệ thống".'],
    ['Tên loại hình', 'Textbox', 'Enable', '1–255 ký tự', 'Có', 'Trống', '- Placeholder "Nhập tên loại hình".\n- Được trùng tên với loại hình khác.\n- Quá 255 ký tự: báo đỏ ngay "Vui lòng nhập tối đa 255 ký tự."\n- Bỏ trống: "Bắt buộc phải nhập".'],
    ['Khai kết hợp', 'Checkbox', 'Enable', 'Tích / không tích', 'Không', 'Không tích', 'Tích = loại hình được khai kết hợp; danh sách hiện "Có" / "Không".'],
    ['Trạng thái', 'Dropdown', 'Enable', 'Hoạt động / Khóa', 'Không', 'Hoạt động', 'Không có nút xoá; chọn Khóa thì loại hình được tạo ở trạng thái Khóa.'],
    ['Hướng dẫn sử dụng', 'Rich text', 'Enable', 'Văn bản có định dạng', 'Không', 'Trống', '- Ô soạn thảo có thanh công cụ: kiểu đoạn, đậm, nghiêng, liên kết, danh sách số, danh sách chấm, trích dẫn, bảng, hoàn tác, làm lại.\n- Lưu giữ nguyên định dạng; danh sách, file Excel, bản in và lịch sử hiển thị dạng chữ thường (BR-04).\n- Chỉ có khoảng trắng / dòng trống thì coi như bỏ trống.'],
    ['Ghi chú', 'Textarea', 'Enable', 'Chuỗi ký tự', 'Không', 'Trống', 'Placeholder "Nhập ghi chú", 3 dòng; cắt khoảng trắng đầu / cuối.'],
]
FR.append({
    'ten': 'Thêm mới loại hình XNK', 'uc': 'uc_them',
    'qtc': 'Màn Thêm mới, Validate dữ liệu, Thông báo và UI/UX, Quy tắc ghi lịch sử.',
    'gioi_thieu': [
        ['Tên chức năng', 'Thêm mới loại hình XNK'],
        ['Mô tả', 'Tạo một loại hình XNK mới qua cửa sổ nhập liệu; loại hình thuộc công ty người tạo đang làm việc (BR-01).'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK],
        ['Dòng sự kiện chính', '1. Người dùng bấm Tạo mới.\n2. Hệ thống mở cửa sổ "Tạo loại hình XNK", Trạng thái mặc định Hoạt động.\n3. Người dùng nhập Mã loại hình, Tên loại hình (Khai kết hợp, Trạng thái, Hướng dẫn sử dụng, Ghi chú nếu cần) rồi bấm Lưu.\n4. Hệ thống kiểm tra dữ liệu, ghi loại hình với công ty = công ty đang làm việc của người tạo.\n5. Ghi nhận Tạo mới trong lịch sử.\n6. Đóng cửa sổ, tải lại danh sách, báo "Thêm mới thành công."'],
        ['Dòng sự kiện phụ', '• Thiếu / sai dữ liệu → báo đỏ dưới ô + toast "Bạn chưa nhập đầy đủ thông tin.", cửa sổ không đóng, dữ liệu đã nhập còn nguyên.\n• Bấm "Lưu và tiếp tục" → lưu rồi giữ cửa sổ, các ô về trống để nhập loại hình tiếp.\n• Bấm Đóng / (x) / bấm ra ngoài: chưa nhập gì thì đóng; đã nhập thì hỏi "Thông tin chưa lưu" (Thoát / Ở lại).'],
        ['Yêu cầu đặc biệt', 'Nút Lưu / Lưu và tiếp tục / Đóng bị khóa trong lúc đang lưu để tránh tạo trùng.'],
    ],
    'menu_them': ' => Tạo mới {icon:btn_taomoi}',
    'ghi_chu_layout': POPUP % 'Tạo loại hình XNK',
    'anh': [('10_create', 'Cửa sổ Tạo loại hình XNK'), ('11_code_error', 'Lỗi định dạng Mã loại hình báo ngay khi gõ'),
            ('18_unsaved', 'Hộp xác nhận Thông tin chưa lưu khi đóng cửa sổ đã nhập dữ liệu')],
    'ui': ui(UI8, FORM_ROWS + [
        ['Nút Lưu', 'Button', 'Enable', '–', '–', '–', 'Lưu rồi đóng cửa sổ.'],
        ['Nút Lưu và tiếp tục', 'Button', 'Enable', '–', '–', '–', 'Lưu rồi giữ cửa sổ, xoá trắng các ô.'],
        ['Nút Đóng', 'Button', 'Enable', '–', '–', '–', 'Đóng cửa sổ, không lưu (đã nhập thì hỏi xác nhận).'],
        ['Hộp Thông tin chưa lưu', 'Label', 'Enable / Ẩn', '–', '–', 'Ẩn', '- Nội dung "Bạn có thông tin chưa lưu. Có chắc chắn muốn thoát?"\n- Nút Thoát: đóng không lưu; nút Ở lại: quay về cửa sổ.'],
    ]),
    'ui_widths': UI8W,
    'events': [
        ['Bấm Tạo mới', 'Click', 'Before:\n– Kiểm tra quyền (thiếu quyền thì nút ẩn).\nAfter:\n– Mở cửa sổ với các ô trống, Trạng thái = Hoạt động, Khai kết hợp không tích.'],
        ['Gõ Mã loại hình / Tên loại hình', 'Change', 'During:\n– Mã sai ký tự hoặc quá 50 ký tự, Tên quá 255 ký tự → báo đỏ ngay dưới ô; gõ lại thì lỗi do hệ thống trả về của ô đó được xoá.'],
        ['Bấm Lưu', 'Click', 'Before:\n– Kiểm tra quyền; lỗi định dạng đang có thì không gửi đi.\nDuring:\n– Cắt khoảng trắng đầu / cuối Mã, Tên; kiểm tra bắt buộc, độ dài, ký tự Mã, trùng Mã trên toàn hệ thống.\n' + TRUOC_LUU + '\nAfter:\n– Ghi loại hình (công ty = công ty đang làm việc của người tạo).\n– Ghi nhận Tạo mới trong lịch sử.\n– Đóng cửa sổ, tải lại danh sách, báo "Thêm mới thành công."'],
        ['Bấm Lưu và tiếp tục', 'Click', 'During:\n– Như nút Lưu.\n' + TRUOC_LUU + '\nAfter:\n– Ghi như nút Lưu, giữ cửa sổ, các ô về trống, Trạng thái về Hoạt động.'],
        ['Bấm Đóng / (x) / bấm ra ngoài', 'Click', 'After:\n– Chưa nhập gì → đóng cửa sổ.\n– Đã nhập → hiện hộp "Thông tin chưa lưu": Thoát thì đóng không lưu, Ở lại thì quay về cửa sổ.'],
    ],
})

# 2.4 Chỉnh sửa ------------------------------------------------------------------
EDIT_ROWS = [[r[0], r[1], r[2], r[3], r[4], 'Dữ liệu hiện tại', r[6]] for r in FORM_ROWS]
EDIT_ROWS[0][6] = EDIT_ROWS[0][6] + '\n- Mã cũ có ký tự đặc biệt hoặc dài hơn 50 ký tự (dữ liệu trước đây) phải đổi sang mã đúng chuẩn mới lưu được (BR-02).'
EDIT_ROWS[3] = ['Trạng thái', 'Dropdown', 'Enable', 'Hoạt động / Khóa', 'Không', 'Dữ liệu hiện tại',
                'Chọn Khóa rồi Lưu = khóa loại hình; lịch sử ghi riêng dòng Khóa (BR-06).']
FR.append({
    'ten': 'Chỉnh sửa loại hình XNK', 'uc': 'uc_sua',
    'qtc': 'Validate dữ liệu, Thông báo, Quy định chung về danh mục, Quy tắc ghi lịch sử.',
    'gioi_thieu': [
        ['Tên chức năng', 'Chỉnh sửa loại hình XNK'],
        ['Mô tả', 'Sửa thông tin loại hình đang Hoạt động. Không đổi công ty của loại hình.'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK + '\n3. Loại hình đang Hoạt động và thuộc công ty người dùng đang làm việc.'],
        ['Dòng sự kiện chính', '1. Người dùng bấm Sửa ở cột Hành động.\n2. Hệ thống mở cửa sổ "Sửa loại hình XNK" với dữ liệu hiện tại.\n3. Người dùng sửa và bấm Lưu.\n4. Hệ thống kiểm tra, ghi thay đổi.\n5. Ghi nhận Thay đổi thông tin (đổi Trạng thái ghi riêng Khóa / Mở khóa) trong lịch sử.\n6. Đóng cửa sổ, tải lại danh sách, báo "Cập nhật thành công."'],
        ['Dòng sự kiện phụ', '• Giữ nguyên Mã của chính loại hình → không báo trùng.\n• Không đổi gì mà bấm Lưu → lưu thành công, lịch sử không ghi dòng Thay đổi thông tin.\n• Loại hình vừa bị người khác khóa → báo "%s".\n• Loại hình vừa bị người khác xóa → báo "%s", cửa sổ đóng.\n• Bấm Đóng khi đã sửa → hỏi "Thông tin chưa lưu".' % (KHOA_423, TRUNG)],
    ],
    'menu_them': ' => Sửa {icon:btn_sua}',
    'ghi_chu_layout': POPUP % 'Sửa loại hình XNK',
    'anh': [('12_edit', 'Cửa sổ Sửa loại hình XNK')],
    'ui': ui(UI8, EDIT_ROWS + [
        ['Nút Lưu', 'Button', 'Enable', '–', '–', '–', 'Lưu thay đổi rồi đóng cửa sổ.'],
        ['Nút Đóng', 'Button', 'Enable', '–', '–', '–', 'Đóng không lưu (đã sửa thì hỏi xác nhận). Cửa sổ Sửa không có nút Lưu và tiếp tục.'],
    ]),
    'ui_widths': UI8W,
    'events': [
        ['Bấm Sửa', 'Click', 'Before:\n– Nút chỉ hiện khi loại hình Hoạt động và người dùng có quyền.\nAfter:\n– Tải dữ liệu, mở cửa sổ; loại hình không còn → báo "%s", đóng cửa sổ.' % TRUNG],
        ['Bấm Lưu', 'Click', 'Before:\n– Kiểm tra quyền; loại hình phải đang Hoạt động (đang Khóa → "%s").\nDuring:\n– Kiểm tra như Thêm mới (bỏ qua trùng với chính loại hình).\n' % KHOA_423 + TRUOC_LUU + '\nAfter:\n– Ghi thay đổi; ghi nhận Thay đổi thông tin (giá trị cũ → mới) và Khóa nếu đổi Trạng thái trong lịch sử.\n– Đóng cửa sổ, tải lại danh sách, báo "Cập nhật thành công."'],
        ['Bấm Đóng / (x) / bấm ra ngoài', 'Click', 'After:\n– Chưa đổi gì → đóng; đã đổi → hỏi "Thông tin chưa lưu" (Thoát / Ở lại).'],
    ],
})

# 2.5 Xóa ---------------------------------------------------------------------------
FR.append({
    'ten': 'Xóa loại hình XNK', 'uc': 'uc_xoa',
    'qtc': 'Quy tắc Xóa, Thông báo, Quy định chung về danh mục, Quy tắc ghi lịch sử.',
    'gioi_thieu': [
        ['Tên chức năng', 'Xóa loại hình XNK'],
        ['Mô tả', 'Xóa hẳn loại hình đang Hoạt động và chưa được tờ khai hải quan nào sử dụng (BR-07). Loại hình đã được dùng thì chỉ Khóa được.'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK + '\n3. Loại hình đang Hoạt động, chưa có tờ khai hải quan dùng.'],
        ['Dòng sự kiện chính', '1. Người dùng bấm Xóa ở cột Hành động.\n2. Hệ thống hiện hộp "Xóa loại hình XNK": "Bạn có chắc muốn xóa loại hình XNK "<Mã> - <Tên>"?"\n3. Người dùng bấm Xóa.\n4. Hệ thống ghi nhận Xóa trong lịch sử, xóa loại hình.\n5. Tải lại danh sách, báo "Xóa thành công."'],
        ['Dòng sự kiện phụ', '• Bấm Hủy → đóng hộp, không thay đổi.\n• Loại hình vừa bị khóa → "%s"\n• Loại hình vừa được tờ khai dùng → "Loại hình XNK đang được sử dụng, không thể xóa."\n• Loại hình vừa bị người khác xóa → "%s".' % (KHOA_423, TRUNG)],
    ],
    'menu_them': ' => Xóa {icon:btn_xoa}',
    'ghi_chu_layout': POPUP % 'Xóa loại hình XNK',
    'anh': [('13_delete', 'Hộp xác nhận xóa loại hình XNK')],
    'ui': ui(UI4, [
        ['Nút Xóa (cột Hành động)', 'Button', 'Biểu tượng thùng rác màu đỏ; chỉ hiện khi loại hình Hoạt động, chưa có tờ khai hải quan dùng và người dùng có quyền.'],
        ['Tiêu đề hộp', 'Label', '"Xóa loại hình XNK".'],
        ['Nội dung', 'Label', '"Bạn có chắc muốn xóa loại hình XNK "<Mã> - <Tên>"?"'],
        ['Nút Xóa', 'Button', 'Xác nhận xóa.'],
        ['Nút Hủy', 'Button', 'Đóng hộp, không xóa.'],
    ]),
    'ui_widths': UI4W,
    'events': [
        ['Bấm Xóa ở cột Hành động', 'Click', 'After:\n– Hiện hộp xác nhận kèm mã và tên loại hình.'],
        ['Bấm Xóa trong hộp', 'Click', 'Before:\n– Kiểm tra quyền; loại hình đang Khóa → "%s"\nDuring:\n– Loại hình phải còn tồn tại và chưa có tờ khai hải quan dùng.\n' % KHOA_423 + TRUOC_LUU + '\nAfter:\n– Ghi nhận Xóa trong lịch sử, xóa hẳn loại hình.\n– Tải lại danh sách, báo "Xóa thành công."'],
        ['Bấm Hủy', 'Click', 'After:\n– Đóng hộp, không thay đổi.'],
    ],
})

# 2.6 Khóa / Mở khóa -----------------------------------------------------------
FR.append({
    'ten': 'Khóa / Mở khóa loại hình XNK', 'uc': 'uc_khoa',
    'qtc': 'Quy tắc Khóa/Mở khóa, Thông báo, Quy định chung về danh mục, Quy tắc ghi lịch sử.',
    'gioi_thieu': [
        ['Tên chức năng', 'Khóa / Mở khóa loại hình XNK'],
        ['Mô tả', 'Đổi trạng thái loại hình giữa Hoạt động và Khóa. Khóa được cả khi loại hình đã được tờ khai hải quan dùng (BR-06).'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK + '\n3. Khóa: loại hình đang Hoạt động. Mở khóa: loại hình đang Khóa.'],
        ['Dòng sự kiện chính', '1. Người dùng chọn Khóa (hoặc Mở khóa) ở cột Hành động.\n2. Hệ thống hiện hộp "Khóa loại hình XNK" / "Mở khóa loại hình XNK" kèm mã và tên.\n3. Người dùng bấm Khóa / Mở khóa.\n4. Hệ thống đổi trạng thái, ghi nhận Khóa / Mở khóa trong lịch sử.\n5. Tải lại danh sách, báo "Khóa thành công." / "Mở khóa thành công."'],
        ['Dòng sự kiện phụ', '• Bấm Hủy → không thay đổi.\n• Loại hình đã bị người khác đổi sang trạng thái đích hoặc đã bị xóa → "%s".\n• Sau khi Khóa: nút Sửa, Xóa ẩn, còn Mở khóa và Lịch sử; sau khi Mở khóa: nút Sửa hiện lại.' % TRUNG],
    ],
    'menu_them': ' => Khóa {icon:btn_khoa_row} / Mở khóa {icon:btn_mokhoa_row}',
    'ghi_chu_layout': POPUP % 'Khóa loại hình XNK / Mở khóa loại hình XNK',
    'anh': [('14_lock', 'Hộp xác nhận khóa loại hình XNK'),
            ('15_unlock', 'Hộp xác nhận mở khóa loại hình XNK (ảnh giả lập: dòng A11 được đổi tạm sang Khóa trên trình duyệt)')],
    'ui': ui(UI4, [
        ['Nút Khóa (cột Hành động)', 'Button', '- Biểu tượng ổ khóa; hiện khi loại hình Hoạt động, có quyền.\n- Dòng có nút Xóa thì Khóa nằm trong nút ba chấm "Hành động khác".'],
        ['Nút Mở khóa (cột Hành động)', 'Button', 'Biểu tượng ổ khóa mở; hiện khi loại hình đang Khóa, có quyền.'],
        ['Tiêu đề hộp', 'Label', '"Khóa loại hình XNK" hoặc "Mở khóa loại hình XNK".'],
        ['Nội dung', 'Label', '"Bạn có chắc muốn khóa loại hình XNK "<Mã> - <Tên>"?" / "Bạn có chắc muốn mở khóa loại hình XNK "<Mã> - <Tên>"?"'],
        ['Nút Khóa / Mở khóa', 'Button', 'Xác nhận đổi trạng thái.'],
        ['Nút Hủy', 'Button', 'Đóng hộp, không thay đổi.'],
    ]),
    'ui_widths': UI4W,
    'events': [
        ['Chọn Khóa / Mở khóa', 'Click', 'After:\n– Hiện hộp xác nhận kèm mã và tên loại hình.'],
        ['Bấm Khóa / Mở khóa trong hộp', 'Click', 'Before:\n– Kiểm tra quyền.\nDuring:\n– Loại hình đã ở trạng thái đích hoặc không còn → "%s".\n' % TRUNG + TRUOC_LUU + '\nAfter:\n– Đổi trạng thái, ghi nhận Khóa / Mở khóa trong lịch sử, tải lại danh sách, báo thành công.'],
        ['Bấm Hủy', 'Click', 'After:\n– Đóng hộp, không thay đổi.'],
    ],
})

# 2.7 Lịch sử --------------------------------------------------------------------
FR.append({
    'ten': 'Xem lịch sử thay đổi',
    'qtc': 'Quy tắc ghi lịch sử và hiển thị lịch sử.',
    'gioi_thieu': [
        ['Tên chức năng', 'Xem lịch sử thay đổi loại hình XNK'],
        ['Mô tả', 'Liệt kê các lần thao tác trên một loại hình (Tạo mới, Thay đổi thông tin, Khóa, Mở khóa, Xóa), mới nhất ở trên, kèm người thực hiện, thời điểm, giá trị cũ → mới.'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK],
        ['Dòng sự kiện chính', '1. Người dùng bấm Lịch sử ở cột Hành động (hoặc Xem lịch sử trong cửa sổ Xem loại hình XNK).\n2. Hệ thống mở cửa sổ "Lịch sử thay đổi: <Mã> - <Tên>" và liệt kê các mốc.'],
        ['Dòng sự kiện phụ', '• Lọc theo Loại hành động, Người thực hiện, Từ ngày / Đến ngày bằng nút Bộ lọc trong cửa sổ.\n• Các trường được ghi: Mã loại hình, Tên loại hình, Khai kết hợp (Có / Không), Hướng dẫn sử dụng (dạng chữ thường), Ghi chú, Trạng thái.\n• Loại hình tạo trước khi có chức năng ghi lịch sử → "Chưa có lịch sử thao tác nào."'],
    ],
    'menu_them': ' => Lịch sử {icon:btn_lichsu_row}',
    'ghi_chu_layout': POPUP % 'Lịch sử thay đổi',
    'anh': [('16_history', 'Cửa sổ Lịch sử thay đổi của loại hình XNK')],
    'ui': ui(UI6, [
        ['Nút Lịch sử (cột Hành động)', 'Button', 'Enable', 'Hiển thị', 'Luôn có ở mọi dòng (kể cả loại hình Khóa); dòng có 4 nút thì nằm trong nút ba chấm.'],
        ['Tiêu đề cửa sổ', 'Label', 'Hiển thị', 'Lịch sử thay đổi: <Mã> - <Tên>', ''],
        ['Nút Bộ lọc', 'Button', 'Enable', 'Thu gọn', 'Mở các ô lọc Loại hành động, Người thực hiện, Từ ngày, Đến ngày.'],
        ['Danh sách mốc', 'Table/Grid', 'Read-only', 'Theo dữ liệu', '- Mỗi mốc: thời điểm dd/mm/yyyy hh:mm, loại hành động, "Người thực hiện: Họ tên — Phòng ban".\n- Dòng thay đổi: "<Trường>: giá trị cũ → giá trị mới".\n- Chưa có dữ liệu: "Chưa có lịch sử thao tác nào."'],
        ['Nút Đóng', 'Button', 'Enable', 'Hiển thị', 'Đóng cửa sổ.'],
    ]),
    'ui_widths': UI6W,
    'events': [
        ['Bấm Lịch sử', 'Click', 'After:\n– Tải lịch sử của loại hình, mới nhất trên cùng.'],
        ['Chọn điều kiện ở Bộ lọc', 'Change', 'After:\n– Lọc lại các mốc; không có mốc khớp → "Không có lịch sử phù hợp bộ lọc."'],
        ['Bấm Đóng', 'Click', 'After:\n– Đóng cửa sổ.'],
    ],
})

# 2.8 Import ---------------------------------------------------------------------
FR.append({
    'ten': 'Import loại hình XNK từ file Excel', 'uc': 'uc_import',
    'qtc': 'Quy tắc Import file, Validate dữ liệu, Thông báo.',
    'gioi_thieu': [
        ['Tên chức năng', 'Import loại hình XNK từ file Excel'],
        ['Mô tả', 'Tạo nhiều loại hình XNK từ file Excel theo file mẫu. Mỗi dòng được kiểm tra và ghi như khi Tạo mới (thuộc công ty đang làm việc, ghi lịch sử Tạo mới) (BR-08).'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK],
        ['Dòng sự kiện chính', '1. Người dùng bấm Import Excel, hệ thống mở cửa sổ "Import loại hình XNK".\n2. Bấm Tải file mẫu (Mau_import_loai_hinh_xnk.xlsx), điền dữ liệu.\n3. Bấm Chọn file Excel, chọn file, bấm Load lên bảng: dữ liệu hiện ở bảng xem trước, ô Tổng = số dòng.\n4. Bấm Validate: hệ thống kiểm tra từng dòng (chưa ghi dữ liệu), hiện Tổng / Hợp lệ / Lỗi; dòng lỗi tô đỏ kèm lý do, dòng hợp lệ bị khóa.\n5. Sửa dòng lỗi rồi Validate lại, hoặc bấm Bỏ dòng lỗi.\n6. Khi không còn dòng lỗi, bấm Import: hệ thống ghi từng dòng, ghi nhận Tạo mới trong lịch sử, báo "Import thành công N loại hình XNK", tải lại danh sách.'],
        ['Dòng sự kiện phụ', '• File quá 500 dòng dữ liệu → báo vượt giới hạn 500 dòng mỗi lần, yêu cầu tách file.\n• Dòng vừa bị trùng mã do người khác tạo trong lúc Import → bị bỏ qua, báo "Import xong: a thành công, b dòng lỗi bị bỏ qua" kèm bảng lỗi (nút Sao chép).\n• Bấm Xoá trạng thái validate để sửa lại cả dòng đã khóa.\n• Bấm Làm mới để làm lại từ đầu; Đóng để thoát.'],
    ],
    'menu_them': ' => Import Excel {icon:btn_import}',
    'ghi_chu_layout': POPUP % 'Import loại hình XNK',
    'anh': [('21_import_open', 'Cửa sổ Import loại hình XNK khi vừa mở'), ('22_import_loaded', 'Dữ liệu sau khi Load lên bảng'),
            ('23_import_validated', 'Kết quả Validate — dòng lỗi nêu rõ lý do')],
    'ui': ui(UI7I, [
        ['Nút Chọn file Excel', 'Button', 'Enable', '–', '–', 'Chọn file .xlsx, hiện tên file bên cạnh.'],
        ['Nút Tải file mẫu', 'Button', 'Enable', '–', '–', 'Tải Mau_import_loai_hinh_xnk.xlsx: dòng 1 tên cột (cột bắt buộc có *), dòng 2 hướng dẫn, 2 dòng dữ liệu mẫu.'],
        ['Nút Load lên bảng', 'Button', 'Enable / Disable', '–', 'Disable', 'Bấm được khi đã chọn file; đọc file lên bảng xem trước.'],
        ['Nút Validate', 'Button', 'Enable / Disable', '–', 'Disable', 'Bấm được khi bảng có dữ liệu; kiểm tra từng dòng, chưa ghi dữ liệu.'],
        ['Nút Import', 'Button', 'Enable / Disable', '–', 'Disable', 'Chỉ bấm được khi đã Validate, còn ≥ 1 dòng hợp lệ và KHÔNG còn dòng lỗi.'],
        ['Ô Tổng / Hợp lệ / Lỗi', 'Label', 'Read-only', '–', 'Tổng: 0', 'Tổng hiện sau Load; Hợp lệ, Lỗi hiện sau Validate.'],
        ['Cột Mã loại hình *', 'Table/Grid', 'Enable', 'Có', 'Theo file', '- Chữ không dấu, số, dấu - và _, tối đa 50 ký tự.\n- Không trùng hệ thống ("Mã loại hình đã tồn tại trong hệ thống") và trong file ("Mã loại hình bị trùng với dòng n trong file").'],
        ['Cột Tên loại hình *', 'Table/Grid', 'Enable', 'Có', 'Theo file', 'Tối đa 255 ký tự.'],
        ['Cột Khai kết hợp', 'Table/Grid', 'Enable', 'Không', 'Theo file', '"Có" / "Không"; để trống = Không.'],
        ['Cột Hướng dẫn sử dụng', 'Table/Grid', 'Enable', 'Không', 'Theo file', 'Chữ thường; mỗi dòng trong ô thành 1 đoạn khi lưu.'],
        ['Cột Ghi chú', 'Table/Grid', 'Enable', 'Không', 'Theo file', 'Chuỗi ký tự.'],
        ['Cột Trạng thái', 'Table/Grid', 'Enable', 'Không', 'Theo file', '"Hoạt động" / "Khóa"; để trống = Hoạt động.'],
        ['Nút Bỏ dòng lỗi', 'Button', 'Enable', '–', '–', 'Loại các dòng lỗi khỏi bảng xem trước.'],
        ['Nút Xoá trạng thái validate', 'Button', 'Enable', '–', '–', 'Mở khóa mọi dòng để sửa lại, phải Validate lại.'],
        ['Nút Đóng', 'Button', 'Enable', '–', '–', 'Đóng cửa sổ.'],
        ['Nút Làm mới', 'Button', 'Enable', '–', '–', 'Xoá file và bảng, làm lại từ đầu.'],
    ]),
    'ui_widths': UI7IW,
    'events': [
        ['Bấm Load lên bảng', 'Click', 'During:\n– File không có dòng dữ liệu hoặc quá 500 dòng → báo lỗi, không lên bảng.\nAfter:\n– Hiện dữ liệu lên bảng xem trước, ô Tổng = số dòng.'],
        ['Bấm Validate', 'Click', 'Before:\n– Kiểm tra quyền.\nDuring:\n– Mỗi dòng: Mã trống ("Mã loại hình không được để trống"), sai ký tự ("Mã loại hình chỉ gồm chữ không dấu, số, dấu - và _"), quá 50 ký tự ("Mã loại hình tối đa 50 ký tự"), trùng; Tên trống ("Tên loại hình không được để trống") hoặc quá 255 ký tự ("Tên loại hình tối đa 255 ký tự"); Khai kết hợp khác Có / Không ("Khai kết hợp chỉ nhận "Có" hoặc "Không""); Trạng thái khác Hoạt động / Khóa ("Trạng thái chỉ nhận "Hoạt động" hoặc "Khóa"").\nAfter:\n– Hiện Tổng / Hợp lệ / Lỗi, thông báo "Validate xong: X hợp lệ, Y không hợp lệ" (hoặc "Validate thành công"); dòng lỗi tô đỏ kèm lý do, dòng hợp lệ bị khóa.'],
        ['Bấm Import', 'Click', 'Before:\n– Đã Validate, không còn dòng lỗi.\nDuring:\n– Hệ thống kiểm lại từng dòng ngay trước khi ghi.\n' + TRUOC_LUU + '\nAfter:\n– Ghi từng dòng như Tạo mới, ghi nhận Tạo mới trong lịch sử.\n– Báo "Import thành công N loại hình XNK", đóng cửa sổ, tải lại danh sách; có dòng bị bỏ qua thì báo "Import xong: a thành công, b dòng lỗi bị bỏ qua" kèm bảng lỗi.'],
        ['Bấm Bỏ dòng lỗi / Xoá trạng thái validate', 'Click', 'After:\n– Bỏ dòng lỗi khỏi bảng / mở khóa các dòng để sửa.'],
        ['Bấm Đóng / Làm mới', 'Click', 'After:\n– Đóng cửa sổ / xoá dữ liệu đang xem để làm lại.'],
    ],
})

# 2.9 Xuất Excel -------------------------------------------------------------------
FR.append({
    'ten': 'Xuất danh sách ra Excel', 'uc': 'uc_xuat',
    'qtc': 'Quy tắc Excel, Cấu hình cột.',
    'gioi_thieu': [
        ['Tên chức năng', 'Xuất danh sách loại hình XNK ra Excel'],
        ['Mô tả', 'Xuất toàn bộ loại hình khớp bộ lọc và thứ tự sắp xếp đang áp dụng (mọi trang) ra file Excel, người dùng chọn trường và thứ tự cột (BR-09).'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK],
        ['Dòng sự kiện chính', '1. Người dùng lọc danh sách (nếu cần), bấm Xuất Excel.\n2. Hệ thống mở cửa sổ "Chọn trường xuất file", tích sẵn các cột đang hiện trên bảng.\n3. Người dùng tích / bỏ tích, kéo ☰ đổi thứ tự rồi bấm Xuất file.\n4. Hệ thống tải file danh_sach_loai_hinh_xnk.xlsx, báo "Xuất Excel thành công."'],
        ['Dòng sự kiện phụ', '• Bỏ chọn hết trường → nút Xuất file không bấm được.\n• Kết quả rỗng vẫn xuất file (tiêu đề + tên cột).\n• Lỗi hệ thống → "Lỗi khi xuất Excel".'],
    ],
    'menu_them': ' => Xuất Excel {icon:btn_xuatexcel}',
    'ghi_chu_layout': POPUP % 'Chọn trường xuất file',
    'anh': [('20_export', 'Cửa sổ Chọn trường xuất file')],
    'ui': ui(UI6, [
        ['Dòng hướng dẫn', 'Label', 'Hiển thị', '–', '"Tích chọn trường cần xuất, kéo ☰ để đổi thứ tự cột trong file."'],
        ['Danh sách trường', 'Table/Grid', 'Enable', 'Tích theo cột đang hiện', '10 trường: Mã loại hình, Tên loại hình, Khai kết hợp, Hướng dẫn sử dụng, Ghi chú, Trạng thái, Người tạo, Ngày tạo, Người cập nhật, Ngày cập nhật. Mỗi trường có ô tích và biểu tượng ☰ kéo đổi vị trí.'],
        ['Nút Chọn tất cả', 'Button', 'Enable', '–', 'Tích mọi trường.'],
        ['Nút Bỏ chọn hết', 'Button', 'Enable', '–', 'Bỏ tích mọi trường.'],
        ['Dòng đếm', 'Label', 'Hiển thị', 'Đang chọn x/10 trường', ''],
        ['Nút Xuất file', 'Button', 'Enable / Disable', 'Enable', 'Tải file; không bấm được khi không còn trường nào được chọn.'],
        ['Nút Đóng', 'Button', 'Enable', '–', 'Đóng cửa sổ, không xuất.'],
    ]),
    'ui_widths': UI6W,
    'events': [
        ['Bấm Xuất Excel', 'Click', 'After:\n– Mở cửa sổ, tích sẵn theo cột đang hiện.'],
        ['Bấm Xuất file', 'Click', 'Before:\n– Kiểm tra quyền.\nAfter:\n– Tải file danh_sach_loai_hinh_xnk.xlsx: tiêu đề "Danh sách loại hình XNK", cột theo thứ tự đã chọn, mọi dòng khớp bộ lọc; Hướng dẫn sử dụng ở dạng chữ thường; báo "Xuất Excel thành công."'],
        ['Bấm Đóng', 'Click', 'After:\n– Đóng cửa sổ.'],
    ],
})

# 2.10 In danh sách ---------------------------------------------------------------
FR.append({
    'ten': 'In danh sách loại hình XNK', 'uc': 'uc_in',
    'qtc': 'Quy tắc In.',
    'gioi_thieu': [
        ['Tên chức năng', 'In danh sách loại hình XNK'],
        ['Mô tả', 'Xem trước và in danh sách loại hình khớp bộ lọc và thứ tự sắp xếp đang áp dụng (mọi trang) trên khổ A4, có tiêu đề công ty (BR-10).'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK],
        ['Dòng sự kiện chính', '1. Người dùng lọc danh sách (nếu cần), bấm In.\n2. Hệ thống mở cửa sổ "Xem trước: DANH SÁCH LOẠI HÌNH XNK".\n3. Người dùng bấm In trong cửa sổ để mở hộp thoại in của trình duyệt.'],
        ['Dòng sự kiện phụ', '• Bấm (x) → đóng cửa sổ xem trước, không in.\n• Kết quả rỗng → bản in chỉ có tiêu đề và tên cột.'],
    ],
    'menu_them': ' => In {icon:btn_in}',
    'ghi_chu_layout': POPUP % 'Xem trước: DANH SÁCH LOẠI HÌNH XNK',
    'anh': [('24_print', 'Cửa sổ xem trước bản in danh sách loại hình XNK')],
    'ui': ui(UI6, [
        ['Tiêu đề cửa sổ', 'Label', 'Hiển thị', 'Xem trước: DANH SÁCH LOẠI HÌNH XNK', ''],
        ['Nút In', 'Button', 'Enable', 'Hiển thị', 'Mở hộp thoại in của trình duyệt.'],
        ['Phần đầu bản in', 'Label', 'Read-only', 'Theo công ty', 'Logo, tên, địa chỉ, điện thoại, thư điện tử, trang web của công ty; tiêu đề "DANH SÁCH LOẠI HÌNH XNK".'],
        ['Bảng in', 'Table/Grid', 'Read-only', 'Theo bộ lọc', '9 cột cố định: STT, Mã loại hình, Tên loại hình, Khai kết hợp, Hướng dẫn sử dụng (chữ thường, giữ xuống dòng), Ghi chú, Người tạo, Ngày tạo, Trạng thái.'],
        ['Phần ký', 'Label', 'Read-only', 'Hiển thị', '"Ngày ...., tháng ...., năm ....", "Người lập", "(Ký, họ tên)".'],
        ['Nút (x)', 'Button', 'Enable', 'Hiển thị', 'Đóng cửa sổ xem trước.'],
    ]),
    'ui_widths': UI6W,
    'events': [
        ['Bấm In (màn danh sách)', 'Click', 'After:\n– Lấy mọi dòng khớp bộ lọc + thứ tự sắp xếp hiện tại, dựng bản xem trước chia trang A4.'],
        ['Bấm In (trong cửa sổ)', 'Click', 'After:\n– Mở hộp thoại in của trình duyệt.'],
        ['Bấm (x)', 'Click', 'After:\n– Đóng cửa sổ xem trước.'],
    ],
})

# 2.11 Xem chi tiết ----------------------------------------------------------------
FR.append({
    'ten': 'Xem chi tiết loại hình XNK', 'uc': 'uc_xem',
    'qtc': 'Màn Xem chi tiết, Phân quyền.',
    'gioi_thieu': [
        ['Tên chức năng', 'Xem chi tiết loại hình XNK'],
        ['Mô tả', 'Xem toàn bộ thông tin một loại hình ở chế độ chỉ đọc (Hướng dẫn sử dụng hiển thị đúng định dạng đã soạn), kèm khối Lịch sử.'],
        ['Tác nhân', Q],
        ['Điều kiện ban đầu', DK],
        ['Dòng sự kiện chính', '1. Người dùng bấm vào Mã loại hình trên bảng.\n2. Hệ thống mở cửa sổ "Xem loại hình XNK", mọi ô chỉ đọc.\n3. Bấm Xem lịch sử để mở khối Lịch sử ngay trong cửa sổ.'],
        ['Dòng sự kiện phụ', '• Loại hình vừa bị xoá → báo "%s", không mở cửa sổ.' % TRUNG],
    ],
    'menu_them': ' => Bấm Mã loại hình',
    'ghi_chu_layout': POPUP % 'Xem loại hình XNK',
    'anh': [('17_detail', 'Cửa sổ Xem loại hình XNK ở chế độ chỉ đọc'),
            ('17b_detail_history', 'Khối Lịch sử trong cửa sổ Xem loại hình XNK')],
    'ui': ui(UI6, [
        ['Mã loại hình, Tên loại hình', 'Textbox', 'Read-only', 'Dữ liệu hiện tại', 'Nền xám, không sửa được.'],
        ['Khai kết hợp', 'Checkbox', 'Read-only', 'Dữ liệu hiện tại', ''],
        ['Trạng thái', 'Dropdown', 'Read-only', 'Dữ liệu hiện tại', ''],
        ['Hướng dẫn sử dụng', 'Rich text', 'Read-only', 'Dữ liệu hiện tại', 'Ẩn thanh công cụ, cao theo nội dung, giữ định dạng.'],
        ['Ghi chú', 'Textarea', 'Read-only', 'Dữ liệu hiện tại', ''],
        ['Khối Lịch sử', 'Table/Grid', 'Enable', 'Thu gọn', '- Nút Xem lịch sử mở khối, hiện số mốc.\n- Nút Làm mới tải lại, Thu gọn đóng khối, Bộ lọc lọc mốc như mục 2.7.'],
        ['Nút Đóng', 'Button', 'Enable', 'Hiển thị', 'Đóng cửa sổ. Không có nút Lưu.'],
    ]),
    'ui_widths': UI6W,
    'events': [
        ['Bấm Mã loại hình', 'Click', 'After:\n– Tải dữ liệu, mở cửa sổ chỉ đọc.'],
        ['Bấm Xem lịch sử', 'Click', 'After:\n– Mở khối Lịch sử, tải các mốc.'],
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
        ['Dòng sự kiện phụ', '• Cột STT, Mã loại hình, Hành động là cột khóa: không bỏ tích, không kéo được.\n• Bấm Đóng → bỏ các thay đổi vừa chỉnh.'],
    ],
    'menu_them': ' => Cấu hình cột hiển thị {icon:btn_cauhinhcot}',
    'ghi_chu_layout': POPUP % 'Tuỳ chỉnh cột',
    'anh': [('25_colcfg', 'Cửa sổ Tuỳ chỉnh cột — STT, Mã loại hình, Hành động bị khóa')],
    'ui': ui(UI6, [
        ['Dòng hướng dẫn', 'Label', 'Hiển thị', '–', '"Tích chọn cột cần hiển thị, kéo ☰ để đổi thứ tự cột trên bảng."'],
        ['Danh sách cột', 'Table/Grid', 'Enable', 'Theo cấu hình đã lưu', '12 cột theo thứ tự trên bảng. Mặc định ẩn: Người cập nhật, Ngày cập nhật.'],
        ['Cột khóa', 'Table/Grid', 'Disable', 'Luôn tích', 'STT, Mã loại hình, Hành động: ô tích xám, không ẩn và không đổi vị trí được.'],
        ['Nút Chọn tất cả / Bỏ chọn hết', 'Button', 'Enable', '–', 'Tích / bỏ tích mọi cột (trừ cột khóa).'],
        ['Dòng đếm', 'Label', 'Hiển thị', 'Đang chọn x/12 cột', ''],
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

FRN = ['FR-%02d %s' % (i + 1, f['ten']) for i, f in enumerate(FR)]

S = {
    'ten': TEN,
    'menu': [('Mua hàng', 'menu_phanhe'), ('Danh mục', 'menu_nhom'), ('Danh sách loại hình XNK', 'menu_muc')],
    'muc_dich': [
        'Là căn cứ nghiệm thu chức năng.',
        'Mô tả phạm vi chức năng của màn: xem, tìm kiếm, thêm mới, chỉnh sửa, xóa, khóa / mở khóa, lịch sử, import, xuất Excel, in, xem chi tiết, tùy chỉnh cột.',
        'Làm rõ phạm vi dữ liệu theo công ty, chuẩn và tính duy nhất của Mã loại hình trên toàn hệ thống, điều kiện Xóa (chưa có tờ khai hải quan dùng) và Khóa.',
        'Dữ liệu loại hình XNK dùng để phân loại tờ khai hải quan khi nhập khẩu / xuất khẩu hàng hóa.',
    ],
    'thuat_ngu': [
        ['XNK', 'Xuất nhập khẩu.'],
        ['Loại hình XNK', 'Mã loại hình khai báo hải quan (vd A11 – Nhập kinh doanh tiêu dùng, H11 – Hàng nhập khẩu khác) dùng khi lập tờ khai hải quan.'],
        ['Khai kết hợp', 'Đánh dấu loại hình được khai kết hợp trên cùng tờ khai; hiển thị "Có" / "Không".'],
        ['Hướng dẫn sử dụng', 'Nội dung hướng dẫn khi nào dùng loại hình, soạn bằng ô có định dạng (đậm, nghiêng, danh sách, bảng…).'],
        ['Tờ khai hải quan', 'Chứng từ khai báo hàng hóa xuất nhập khẩu, có chọn một loại hình XNK. Loại hình đã được tờ khai dùng thì không xóa được.'],
        ['Hoạt động', 'Trạng thái loại hình đang dùng được.'],
        ['Khóa', 'Loại hình vẫn nằm trong danh sách, xem được lịch sử nhưng không còn được chọn khi lập chứng từ.'],
        ['Công ty đang làm việc', 'Công ty người dùng đang chọn làm việc; danh sách chỉ gồm loại hình của công ty này.'],
    ],
    'quyen_truoc': ['Màn hình dùng một quyền duy nhất "%s" (nhóm Quản trị › Danh mục dùng chung) cho cả xem lẫn thao tác. Quyền không chia mức phạm vi; dữ liệu luôn bó theo công ty đang làm việc. Thiếu quyền thì menu không hiện và mở thẳng màn bị từ chối.' % QUYEN],
    'quyen_rows': [[QUYEN, 'Xem danh sách, tìm kiếm, xem chi tiết, lịch sử, tùy chỉnh cột, xuất Excel, in; Thêm mới, Chỉnh sửa, Xóa, Khóa / Mở khóa, Import Excel.']],
    'ma_tran': [['Chức năng', QUYEN, 'Không có quyền']] + [[f, 'Có', 'Không'] for f in FRN],
    'ma_tran_widths': [2.6, 1.4, 1.1],
    'quyen_sau': ['Phạm vi dữ liệu: người dùng chỉ thấy và thao tác loại hình thuộc công ty đang làm việc của mình; loại hình tạo mới / import thuộc công ty đó (BR-01).',
                  'Điều kiện hiển thị nút: Sửa, Xóa chỉ ở loại hình Hoạt động; Xóa thêm điều kiện chưa có tờ khai hải quan dùng; Khóa ở loại hình Hoạt động, Mở khóa ở loại hình Khóa; Lịch sử luôn có.'],
    'fr': FR,
    'quy_tac': [
        ('BR-01', 'Phạm vi dữ liệu theo công ty', [
            '– Danh sách, tìm kiếm, xem, sửa, khóa, xóa, xuất Excel, in chỉ trên loại hình thuộc công ty đang làm việc của người dùng.',
            '– Loại hình tạo mới / import được gán công ty đang làm việc của người tạo.',
            '– Không xác định được công ty của người dùng → không thấy loại hình nào.',
            '– Thao tác trên loại hình ngoài phạm vi bị từ chối như dữ liệu không tồn tại.'], ['Xem danh sách', 'Thêm mới', 'Chỉnh sửa', 'Xóa', 'Khóa / Mở khóa', 'Xuất Excel', 'In', 'Import']),
        ('BR-02', 'Mã loại hình', [
            '– Bắt buộc, 1–50 ký tự, chỉ gồm chữ không dấu, số, dấu - và _ (không khoảng trắng); cắt khoảng trắng đầu / cuối trước khi kiểm tra.',
            '– Duy nhất trên TOÀN hệ thống, kể cả loại hình của công ty khác mà người dùng không nhìn thấy và loại hình đang Khóa → "Đã tồn tại trên hệ thống".',
            '– Áp dụng cả khi Sửa: loại hình cũ có mã sai chuẩn phải đổi mã mới lưu được.',
            '– Giữ nguyên chữ hoa / thường người dùng nhập.'], ['Thêm mới', 'Chỉnh sửa', 'Import']),
        ('BR-03', 'Tên loại hình', ['– Bắt buộc, tối đa 255 ký tự, cắt khoảng trắng đầu / cuối; được phép trùng tên.'], ['Thêm mới', 'Chỉnh sửa', 'Import']),
        ('BR-04', 'Hướng dẫn sử dụng', [
            '– Không bắt buộc; lưu nguyên định dạng soạn trong ô có định dạng.',
            '– Bảng danh sách, file Excel, bản in và lịch sử hiển thị dạng chữ thường (bỏ định dạng, giữ xuống dòng theo đoạn).',
            '– Nội dung chỉ có khoảng trắng / dòng trống được coi là trống.',
            '– Import: mỗi dòng trong ô Excel thành một đoạn.'], ['Thêm mới', 'Chỉnh sửa', 'Import', 'Xuất Excel', 'In', 'Lịch sử']),
        ('BR-05', 'Giá trị mặc định', [
            '– Khai kết hợp: không tích (Không); Trạng thái: Hoạt động.',
            '– Import: Khai kết hợp chỉ nhận "Có" / "Không", để trống = Không; Trạng thái chỉ nhận "Hoạt động" / "Khóa", để trống = Hoạt động.'], ['Thêm mới', 'Import']),
        ('BR-06', 'Khóa / Mở khóa', [
            '– Khóa được cả khi loại hình đã được tờ khai hải quan dùng.',
            '– Loại hình đang Khóa: ẩn Sửa, Xóa; hệ thống từ chối sửa / xóa với thông báo "%s"' % KHOA_423,
            '– Đổi Trạng thái trong cửa sổ Sửa cũng ghi lịch sử Khóa / Mở khóa riêng.',
            '– Hai người cùng khóa / mở khóa: người sau nhận "%s", không ghi lịch sử trùng.' % TRUNG], ['Khóa / Mở khóa', 'Chỉnh sửa', 'Xóa']),
        ('BR-07', 'Điều kiện và cách Xóa', [
            '– Chỉ xóa loại hình đang Hoạt động và CHƯA có tờ khai hải quan nào dùng; đã có thì không hiện nút Xóa, chỉ Khóa được.',
            '– Xóa là xóa hẳn khỏi hệ thống; Mã đã xóa dùng lại được.',
            '– Bị dùng trong lúc đang xóa → "Loại hình XNK đang được sử dụng, không thể xóa."'], ['Xóa']),
        ('BR-08', 'Import', [
            '– Mỗi dòng kiểm và ghi như Tạo mới (BR-01 → BR-05).',
            '– Trùng Mã giữa các dòng trong file → "Mã loại hình bị trùng với dòng n trong file".',
            '– Tối đa 500 dòng dữ liệu mỗi lần; chỉ Import khi đã Validate và không còn dòng lỗi; dòng không còn hợp lệ lúc ghi bị bỏ qua.'], ['Import']),
        ('BR-09', 'Xuất Excel', ['– Xuất mọi dòng khớp bộ lọc và thứ tự sắp xếp đang áp dụng (không chỉ trang đang xem), cột theo thứ tự người dùng chọn; tên file danh_sach_loai_hinh_xnk.xlsx, tiêu đề "Danh sách loại hình XNK".'], ['Xuất Excel']),
        ('BR-10', 'In danh sách', ['– In mọi dòng khớp bộ lọc và thứ tự sắp xếp đang áp dụng; 9 cột cố định, không phụ thuộc Tuỳ chỉnh cột; tiêu đề "DANH SÁCH LOẠI HÌNH XNK".'], ['In']),
        ('BR-11', 'Ghi lịch sử', ['– Ghi Tạo mới, Thay đổi thông tin (chỉ khi có trường đổi), Khóa, Mở khóa, Xóa; các trường Mã loại hình, Tên loại hình, Khai kết hợp, Hướng dẫn sử dụng, Ghi chú, Trạng thái.'], ['Thêm mới', 'Chỉnh sửa', 'Xóa', 'Khóa / Mở khóa', 'Import', 'Lịch sử']),
    ],
    'phan5': {
        'cau_dan': 'Hiện trên HRM chưa có màn hình nào khác chọn hoặc hiển thị dữ liệu loại hình XNK. Dữ liệu tờ khai hải quan đã chọn loại hình (chức năng chưa có trên HRM) chỉ được đọc để quyết định loại hình còn Xóa được hay không (BR-07).',
        'rows': P5,
    },
}

UML = {
    'actor': 'Người dùng có quyền "%s"' % QUYEN,
    'mains': [('FR-01', 'Xem danh sách loại hình XNK', 'view'), ('FR-03', 'Thêm mới loại hình XNK', 'crud'),
              ('FR-04', 'Chỉnh sửa loại hình XNK', 'crud'), ('FR-05', 'Xóa loại hình XNK', 'action'),
              ('FR-06', 'Khóa / Mở khóa loại hình XNK', 'action'), ('FR-08', 'Import loại hình XNK từ file Excel', 'io'),
              ('FR-09', 'Xuất danh sách loại hình XNK ra Excel', 'io'), ('FR-10', 'In danh sách loại hình XNK', 'io')],
    'subs': [('FR-02', 'Tìm kiếm và lọc loại hình XNK', 'view'), ('FR-11', 'Xem chi tiết loại hình XNK', 'view'),
             ('FR-12', 'Tùy chỉnh cột hiển thị', 'view'), ('FR-07', 'Xem lịch sử thay đổi', 'view')],
    'rieng': [('FR-03', 'Thêm mới loại hình XNK', 'crud', 'uc_them'), ('FR-04', 'Chỉnh sửa loại hình XNK', 'crud', 'uc_sua'),
              ('FR-05', 'Xóa loại hình XNK', 'action', 'uc_xoa'), ('FR-06', 'Khóa / Mở khóa loại hình XNK', 'action', 'uc_khoa'),
              ('FR-08', 'Import loại hình XNK từ file Excel', 'io', 'uc_import'),
              ('FR-09', 'Xuất danh sách loại hình XNK ra Excel', 'io', 'uc_xuat'),
              ('FR-10', 'In danh sách loại hình XNK', 'io', 'uc_in'),
              ('FR-11', 'Xem chi tiết loại hình XNK', 'view', 'uc_xem')],
}

if __name__ == '__main__':
    scr = L.Screen(HERE)
    print(L.draw_uml(scr, UML['actor'], UML['mains'], UML['subs'], UML['rieng']))
    print('docx:', L.build_srs(scr, S, OUT))
    if '--no-word' not in sys.argv:
        print('Số trang:', L.word_finalize(OUT, PDF))
        r = L.check_docx(OUT)
        assert r['ok'], 'Tự kiểm SRS chưa đạt: %r' % r
