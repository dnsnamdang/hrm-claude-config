# Nội dung hỏi CMC về băng thông (soạn 06/12/2026)

**Tiêu đề:** Tân Phát — xác nhận băng thông dịch vụ COLO 106434439 / 106434442 và báo giá nâng cấp

Kính gửi bộ phận chăm sóc khách hàng CMC,

Công ty Tân Phát đang thuê chỗ đặt máy chủ theo hợp đồng **001442/2024**, máy chủ tại **U8/P4C/SVR1/3F**, gồm 2 dịch vụ:

| Mã dịch vụ | Phụ lục | IP | Băng thông ghi trên hợp đồng |
|---|---|---|---|
| 106434439 | 001442/2024/MB/ME1 | 124.158.4.23/27 | 200/10/5 Mbps |
| 106434442 | 001442/2024/MB/ME2 | 124.158.4.24/27 | 200/10/5 Mbps |

Chúng tôi chuẩn bị đưa vào dùng hệ thống họp trực tuyến nội bộ (âm thanh + hình) trên IP **124.158.4.23**, nhờ CMC xác nhận giúp:

1. Ký hiệu **200/10/5 Mbps** có phải là: 200 Mbps trong nước / 10 Mbps quốc tế / 5 Mbps quốc tế cam kết không?
2. 200 Mbps trong nước là **riêng cho từng dịch vụ** (IP .23 và IP .24 mỗi IP 200 Mbps) hay **dùng chung một cổng** cho cả 2 IP? Hiện cả 2 IP chạy trên cùng 1 cổng mạng vật lý của máy chủ.
3. 200 Mbps áp cho **chiều đi, chiều về, hay cả hai chiều** (full-duplex)? Có giới hạn tốc độ tức thời (burst) hay tính theo trung bình/95th percentile?
4. Báo giá nâng **dịch vụ 106434439 (IP 124.158.4.23)** lên **300 Mbps** và **500 Mbps** trong nước (giữ quốc tế như cũ), và chi phí nếu nâng quốc tế lên 20 Mbps.
5. CMC có cung cấp biểu đồ lưu lượng theo từng IP/cổng cho khách hàng colo không (để theo dõi giờ cao điểm)?

Thông tin kỹ thuật thêm: lưu lượng dự kiến giờ cao điểm khoảng 150–300 Mbps chiều ra (máy chủ gửi hình/tiếng cho người dùng), chủ yếu người dùng trong nước (mạng văn phòng + 4G).

Trân trọng,
Công ty Tân Phát
