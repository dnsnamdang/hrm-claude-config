# YÊU CẦU HẠ TẦNG — Máy chủ cuộc gọi thoại / video (LiveKit)

> Ngày 25/11/2026 · Gửi: người phụ trách máy chủ / mạng (máy chủ công ty đặt tại CMC)
> Mục đích: dựng máy chủ trung chuyển cuộc gọi thoại / video cho Chat nội bộ (web HRM + app mobile), phần mềm mã nguồn mở
> LiveKit. Dùng **IP công khai thứ 2 (đang trống)**, tách riêng khỏi HRM hiện tại.

## 1. Máy ảo
| Mục | Yêu cầu |
|---|---|
| Hệ điều hành | Ubuntu Server 22.04 hoặc 24.04 LTS, 64-bit |
| CPU / RAM / Ổ | 4 vCPU · 8 GB RAM · 40 GB SSD |
| Mạng | Gán **IP công khai thứ 2** cho máy ảo theo kiểu **NAT 1:1** (mọi cổng của IP này đi thẳng vào máy ảo) hoặc gắn IP trực tiếp. KHÔNG dùng chung cổng với IP HRM đang chạy |
| Ra Internet | Được phép (cài gói, xin chứng chỉ TLS, gọi về `https://hrm.eteksofts.com`) |
| Quản trị | Tài khoản SSH có sudo cho đội phát triển (cổng SSH tuỳ anh/chị chọn, chỉ cần báo lại) |
| Phần mềm | Đội phát triển tự cài (LiveKit + Caddy), anh/chị chỉ cần giao máy ảo sạch |

## 2. Tên miền (DNS)
Tạo 2 bản ghi **A** trỏ về **IP công khai thứ 2**:
| Tên | Dùng cho |
|---|---|
| `call.eteksofts.com` | Kết nối điều khiển cuộc gọi (HTTPS / WSS) |
| `turn.eteksofts.com` | Máy chủ TURN — cho người dùng ở mạng 4G / mạng công ty chặn UDP |

(Tên có thể đổi; nếu đổi xin báo lại.) Chứng chỉ TLS: đội phát triển tự xin Let's Encrypt trên máy ảo ⇒ cần mở cổng 80 ở mục 3.

## 3. Cổng cần mở từ Internet vào IP công khai thứ 2
| Cổng | Giao thức | Dùng cho | Bắt buộc |
|---|---|---|---|
| 80 | TCP | Xin / gia hạn chứng chỉ TLS (Let's Encrypt) | Có |
| 443 | TCP | HTTPS / WSS — điều khiển cuộc gọi (`call.`) | Có |
| 7881 | TCP | Truyền media qua TCP khi UDP bị chặn | Có |
| 3478 | UDP | TURN/UDP | Có |
| 5349 | TCP | TURN/TLS (`turn.`) — mạng chỉ cho TCP | Có |
| **50000–60000** | **UDP** | **Truyền tiếng / hình (WebRTC)** — quan trọng nhất | Có |
| SSH | TCP | Quản trị — nên giới hạn theo IP văn phòng | Tuỳ anh/chị |

Chiều ra (từ máy ảo ra Internet): mở toàn bộ, hoặc tối thiểu TCP 80/443 + UDP 50000–60000 + 3478.

## 4. Lưu ý với tường lửa / CMC
- **Không bật SIP ALG / kiểm tra sâu gói UDP**, không giới hạn số kết nối UDP trên dải 50000–60000 — các tính năng này hay làm
  rớt tiếng / mất hình.
- Không đặt thời gian chờ phiên UDP quá ngắn (khuyến nghị ≥ 60 giây).
- Nếu tường lửa của CMC đứng trước máy chủ: nhờ CMC mở đúng các cổng trên cho IP thứ 2.

## 5. Băng thông (ước tính, sẽ đo lại khi chạy thử)
- Mỗi người trong cuộc gọi video ≈ 1,5 Mbps lên + 1,5 Mbps xuống qua máy chủ; cuộc gọi thoại ≈ 50 Kbps.
- 30 cuộc gọi video 1–1 cùng lúc (60 người) ≈ **~90 Mbps mỗi chiều** ở giờ cao điểm. Xin cho biết băng thông cam kết của
  đường truyền tại CMC và lưu lượng này có tính phí riêng không.

## 6. Kiểm tra sau khi bàn giao (đội phát triển làm)
1. `call.eteksofts.com` và `turn.eteksofts.com` phân giải ra đúng IP thứ 2.
2. Từ mạng ngoài (4G): kết nối được TCP 443, 7881, 5349; gửi / nhận được UDP 3478 và 1 cổng trong dải 50000–60000.
3. Chạy công cụ kiểm tra kết nối của LiveKit (`livekit-cli load-test` / trang kiểm tra kết nối) từ 4G và từ mạng văn phòng.

## 7. Xin anh/chị báo lại
- IP công khai thứ 2: ……………… · IP nội bộ máy ảo: ………………
- Tài khoản + cổng SSH: ………………
- Tên miền đã tạo: ………………
- Băng thông cam kết tại CMC: ………………
