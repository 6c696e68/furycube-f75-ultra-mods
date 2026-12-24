# Ghi chú kỹ thuật

Mọi địa chỉ dưới đây chỉ đúng với firmware V10.06, bản dump có sha256 `bb0b4c82…80dad`.

## Phần cứng và bộ nhớ

Vi điều khiển SinoWealth SH68F90A, lõi 8051, firmware viết bằng Keil C51.

| Vùng flash | Nội dung |
|---|---|
| `0000–97FF` | Code và bảng dữ liệu gốc |
| `9800–AFFF` | Trống; bản mod dùng `9900–99FF` |
| `B000–BBFF` | Dữ liệu đèn |
| `C400–D3FF` | Cấu hình và bảng phím |
| `DC00–DDFF` | Macro |
| `F000–FFFF` | Bootloader, không bao giờ ghi vào |

Bảng phím: `CC00 + layer × 100h + (cột × 6 + hàng) × 2`, byte cao trước. Byte cuối mỗi trang (`CCFF`, `CDFF`…) là dấu hợp lệ, không được sửa.

## Đường đi của một phím

1. Ngắt Timer2 `850E` gọi `28D5` để quét ma trận và chống rung.
2. Nhấn vào `006E` (chọn layer và ghi nhớ), nhả vào `001E` (dùng lại layer đã nhớ).
3. `7108` tra bảng phím, để mã vào XRAM `0CA8` (cao) và `0CA7` (thấp).
4. `582A` xử lý mã. Cờ `27h.2` bằng 1 khi nhả, 0 khi nhấn.

Ngắt `2FD0` chạy mỗi 1 ms: firmware gốc đếm 1000 nhịp thành 1 giây.

## Bản mod

Ba lệnh gốc được đổi để nhảy sang code mới:

| Địa chỉ | Gốc | Mod | Việc |
|---|---|---|---|
| `582A` | `E4 F5 11` | `02 99 94` | `KEY`: xử lý mỗi lần nhấn/nhả |
| `8547` | `12 28 D5` | `12 99 09` | `TICK`: chạy trước mỗi lần quét |
| `30C8` | `12 67 5B` | `12 99 00` | `MSTICK`: đếm mili giây |

Trạng thái nằm ở XRAM `0FF0–0FF6`, vùng firmware gốc không dùng và tự xoá khi khởi động.

- Nhấn phím có mã cao `43`: bật layer 3 và ghi thời điểm.
- Quá 200 ms, hoặc có phím khác được nhấn: huỷ chạm.
- Nhả khi chưa bị huỷ: gửi phím trong 100 ms, vì macOS có thể bỏ qua lần nhấn Caps quá ngắn.
- Mã cao từ `01` đến `1F`: tách thành phím bổ trợ và phím chính, rồi dùng đường có sẵn ở `79D9`.

Danh sách lệnh đầy đủ: `firmware/src/doan-sua.txt`.

## Tạo lại và thử

Cần Python 3 và Xcode Command Line Tools. Chạy trong thư mục dự án:

```bash
python3 firmware/src/build.py firmware/f75-ultra-full-20261224-121747.bin /tmp/mod.bin /tmp/doan-sua.txt
python3 test/test_patch.py /tmp/mod.bin
swiftc -O tools/keymap.swift -o tools/keymap
```

Lệnh đầu cho ra đúng file đã nạp (sha256 `a3cb5c6d…4b3204`).

## Đổi thời gian chạm/giữ

1. Trong `firmware/src/build.py`, sửa `HOLD_MS` (tối đa 250, vì bộ đếm chỉ có 8 bit), `TAP_MS` hoặc `GAP_MS`.
2. Tạo file và chạy bộ thử như trên. Các phép thử giả định khoảng 200 ms; đổi nhiều thì phải sửa thời điểm trong `caps_cases`.
3. Chỉ khi mọi phép thử đạt: chép file đè lên `firmware/mod-caps-f75-ultra.bin`, rồi sửa dòng `MOD=` trong `firmware/nap.command` thành mã `shasum -a 256` mới.

## Giới hạn của trình giả lập

Nó chạy đúng code firmware nhưng không có USB, sóng không dây hay đèn thật. Nó chỉ xem bộ đệm phím ở `089B` và `0BD6`. Bước lưu cấu hình (cờ `2Ah.1`) được coi là xong sau 5 ms.

Khi chuyển chế độ không dây, firmware tự xoá bộ đệm phím. Phím nhấn đúng lúc đó có thể mất hoặc còn tuỳ từng mili giây, ở cả bản gốc lẫn bản mod.

## Lỗi có sẵn của firmware gốc

- Không trả lời lệnh VIA `02`, nên VIA bị treo.
- Trả sai dữ liệu khi một lệnh đọc bảng phím vắt qua hai layer (mỗi layer 192 byte). `tools/keymap` tránh bằng cách không đọc vắt ranh giới.
- Không trả lời lệnh đọc từng phím (`04`).
