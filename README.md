# Furycube F75 Ultra Mods

Bộ mod cho bàn phím **Furycube F75 Ultra** (USB `258A:010C`, firmware V10.06), dùng trên macOS.

> **Chỉ dùng cho đúng F75 Ultra, firmware V10.06.** F75 thường và F75S trùng mã USB nhưng khác bo mạch. Đừng nạp file ở đây vào chúng, và cũng đừng nạp file của chúng vào F75 Ultra.

> **Rủi ro bạn tự chịu.** Nạp firmware có thể làm phím không dùng được nữa, và có thể mất bảo hành. Đây không phải dự án của Furycube.

**Bản trên GitHub có kèm file dump, firmware gốc và bản mod chỉ Caps**, lấy từ bàn phím của tác giả. Muốn tạo từ bàn phím của bạn, đọc [Dùng từ bản GitHub](#dùng-từ-bản-github) trước.

## Có những mod nào

| # | Mod | Nằm ở đâu | Trạng thái |
|---|---|---|---|
| 1 | [Caps chạm/giữ](#1-caps-chạmgiữ) | Firmware trên phím | Đã nạp ngày 24/12/2026 |
| 2 | [Một phím gửi cả tổ hợp](#2-một-phím-gửi-cả-tổ-hợp) | Firmware trên phím | Đã nạp cùng mod 1 |
| 3 | [Sửa lỗi VIA không nhận phím](#3-sửa-lỗi-via-không-nhận-phím) | Extension Chrome | Đã cài vào Chrome |
| 4 | [VIA tự kết nối](#4-via-tự-kết-nối) | Cấu hình macOS | Đã cài |
| 5 | [Đổi chỗ Option và Command](#5-đổi-chỗ-option-và-command) | Cài đặt macOS | Đang bật |

Mod 1 và 2 nằm trong bàn phím nên cắm sang máy khác vẫn còn. Mod 3, 4, 5 chỉ có trên máy Mac này.

---

## 1. Caps chạm/giữ

| Thao tác | Kết quả |
|---|---|
| Chạm Caps (dưới 0,2 giây) | Bật/tắt Caps Lock |
| Giữ Caps rồi nhả | Không bật/tắt gì |
| Giữ Caps + `H` `J` `K` `L` | ← ↓ ↑ → |
| Giữ Caps + `U` | Về đầu dòng |
| Giữ Caps + `O` | Về cuối dòng |
| Giữ Caps + `Y` / `P` | Page Up / Page Down |
| Giữ Caps + `Backspace` | Xoá ký tự phía sau (Delete) |
| Giữ Caps + phím khác | Ra đúng phím đó |

Mẹo:

- Dùng chung với Shift được: giữ Caps + Shift + `H` để bôi đen sang trái.
- Đã bấm phím khác trong lúc giữ thì khi nhả, Caps Lock không đổi, dù bạn giữ rất ngắn.

Giới hạn:

- **`U` và `O` cần mod 5.** Chúng gửi Option + mũi tên, rồi macOS đổi thành Command + mũi tên. Qua Bluetooth, 2.4G hoặc trên máy khác, chúng có thể chỉ nhảy theo từng chữ.
- **Chế độ Mac của phím (`Fn` + `A`) không có mod này.** Ở đó Caps là phím Caps thường. Bấm `Fn` + `A` lần nữa để quay lại.

## 2. Một phím gửi cả tổ hợp

Firmware gốc bỏ qua các mã kiểu `⌘C`; gán vào thì phím không ra gì. Bản mod cho phép dùng chúng trên mọi phím.

Trong VIA, chọn phím cần đổi, vào nhóm **Special**, bấm **Any** rồi nhập mã. Mã gồm hai phần `0x` + *phím bổ trợ* + *phím chính*:

| Phím bổ trợ | Số | Trên máy Mac này, khi cắm dây (có mod 5) |
|---|---|---|
| Ctrl | `01` | Control |
| Shift | `02` | Shift |
| Alt | `04` | **Command** |
| Win | `08` | **Option** |

Bấm nhiều phím bổ trợ thì cộng lại (hệ 16), ví dụ Shift + Alt là `06`.

| Muốn phím ra | Nhập |
|---|---|
| ⌘C (chép) | `0x0406` |
| ⌘V (dán) | `0x0419` |
| ⌘Z (hoàn tác) | `0x041D` |
| ⌘Tab (đổi ứng dụng) | `0x042B` |
| ⇧⌘4 (chụp một vùng màn hình) | `0x0621` |

### Thêm phím chạm/giữ khác

Mã `0x43` + *phím chính* biến một phím bất kỳ thành: chạm ra phím đó, giữ thì mở layer 3. Ví dụ `0x432C` cho phím cách. Phím chỉ được gửi lúc bạn nhả tay, nên dùng cho phím chữ hay phím cách sẽ thấy trễ khi gõ nhanh.

Các mã khác chạy được: `0x5221` giữ để mở layer 1 (chính là `Fn`), `0x5223` giữ để mở layer 3. **Chạm/giữ chỉ hỗ trợ layer 3**; các mã `LT(1,…)`, `LT(2,…)` làm phím không ra gì.

## 3. Sửa lỗi VIA không nhận phím

VIA hỏi phím một câu mà firmware không bao giờ trả lời, nên trang bị treo; VIA cũng không có sẵn sơ đồ của phím này. Extension `VIA fix for Furycube F75 Ultra` trả lời thay và đưa sơ đồ cho VIA. Nó chỉ chạy trên trang `usevia.app`.

Cài lại khi cần:

1. Mở `chrome://extensions`, bật **Developer mode**.
2. Bấm **Load unpacked**, chọn thư mục `via/VIA-F75-Fix`.
3. Tải lại trang `usevia.app`.

> Chrome chạy extension ngay từ thư mục bạn đã chọn. Đừng xoá hay chuyển thư mục đó, trừ khi bạn cài lại từ chỗ mới. Trên máy của tác giả, thư mục đang dùng là `~/Documents/VIA-F75-Fix`.

## 4. VIA tự kết nối

File `via/VIA-F75-Ultra-tu-ket-noi.mobileconfig` cho phép `usevia.app` dùng bàn phím mà không hỏi lại mỗi lần. Mở file, rồi xác nhận trong **System Settings › General › Device Management**. Muốn gỡ thì xoá mục **VIA - F75 Ultra auto connect** ở cùng chỗ đó.

## 5. Đổi chỗ Option và Command

Phím cạnh phím cách thành Command, giống bàn phím Apple. Chỉ áp dụng cho F75 Ultra khi cắm dây, bàn phím khác không đổi.

Vào **System Settings › Keyboard › Keyboard Shortcuts… › Modifier Keys**, chọn **Gaming Keyboard**. Bật: đặt Option thành Command và Command thành Option. Tắt: bấm **Restore Defaults**. Tắt mod này thì `U`/`O` ở mod 1 và bảng mã ở mod 2 đổi theo.

---

## Tự đổi phím bằng VIA

1. Cắm dây, mở [usevia.app](https://usevia.app) bằng Chrome.
2. Chọn layer: **0** là phím thường, **1** là khi giữ `Fn`, **2** là chế độ Mac, **3** là khi giữ Caps.
3. Bấm vào phím cần đổi rồi chọn phím mới. Phím nhớ ngay, không cần nạp lại firmware.

**VIA hiện sai vài phím ở hàng trên cùng.** Đây là lỗi có sẵn của firmware khi đọc dữ liệu; phím thật vẫn đúng:

| Layer | Hiện sai ở |
|---|---|
| 1 | Esc, F1 |
| 2 | Esc, F1, F2, F3 |
| 3 | Esc, F1, F2, F3, F4, F5 |

Vì vậy **đừng dùng Save rồi Load layout của VIA**: nó có thể ghi các giá trị sai này vào phím. Dùng công cụ dưới đây để sao lưu.

### Đọc và ghi phím bằng dòng lệnh

Đóng hết tab VIA trước, rồi chạy trong thư mục dự án:

```bash
tools/keymap read backup/keymap-cua-toi.json   # lưu cả 4 layer
tools/keymap set 3,3,5,004C                    # layer 3, hàng 3, cột 5 (phím G) = Delete
```

Hàng và cột đếm từ 0. Giá trị chuẩn có sẵn trong `backup/keymap-goc.json` và `backup/keymap-mod.json`.

## Phím Fn có sẵn

| `Fn` + | Chức năng |
|---|---|
| `1` `2` `3` | Bluetooth 1, 2, 3 |
| `4` / `5` | 2.4G / USB |
| `A` | Đổi chế độ Win/Mac |
| ↑ / ↓ | Đèn sáng hơn / tối hơn |
| → / ← | Hiệu ứng nhanh hơn / chậm hơn |
| Page Down / Page Up | Đổi kiểu đèn / đổi màu |
| Option (phím thứ hai từ trái, hàng dưới) | Khoá phím Win |
| `Insert` (ngay bên phải Backspace) | Xem pin |
| `Backspace` | Ghi Game Mode |
| `G` | Bài kiểm tra của nhà máy, đừng bấm |
| `Esc` | **Đặt lại bàn phím** (xem dưới) |

`Fn` + `Esc` có thể đưa bảng phím về mặc định, khi đó Caps mất chạm/giữ. Nếu gặp, chạy lại `nap.command` và chọn `1`.

---

## Nạp hoặc gỡ firmware

Chuẩn bị: cắm dây trực tiếp vào máy, đóng hết tab VIA, để sẵn chuột.

| Muốn | Làm |
|---|---|
| Nạp bản mod | Mở `firmware/nap.command`, chọn `1`, gõ `nap` |
| Về firmware gốc | Mở `firmware/nap.command`, chọn `2`, gõ `nap` |
| Về gốc khi phím không gõ được | Bấm đúp `firmware/cuu-bang-chuot.command`, chỉ cần chuột |

Mất khoảng 1 phút, **không rút dây** trong lúc nạp. Terminal cần quyền ở **System Settings › Privacy & Security › Input Monitoring**.

Nạp lại sẽ đưa bảng phím và cài đặt đèn về lúc tạo file (24/12/2026), nên hãy lưu bảng phím trước nếu bạn đã tự đổi.

### Khi gặp sự cố

| Hiện tượng | Cách xử lý |
|---|---|
| Nạp xong phím chưa gõ được | Rút dây, gạt công tắc nguồn OFF, đợi 10 giây, gạt ON, cắm lại |
| Báo `CHUA XONG` | Không rút dây, bấm đúp `cuu-bang-chuot.command` |
| Máy không thấy phím | Làm như dòng đầu, rồi chạy `cuu-bang-chuot.command` |
| Vẫn không thấy | Phải mở vỏ và nạp bằng mạch ngoài (sinodude) |
| VIA đứng ở Loading | Kiểm tra extension ở mod 3 còn bật không |

## Dùng từ bản GitHub

Mod 3, 4, 5 dùng được ngay. Mod 1 và 2 cần firmware lấy từ chính bàn phím của bạn:

1. Biên dịch [sinowisp](https://github.com/karstx/sinowisp) (bản đã dùng: commit `8290646`) và chép file chạy vào `firmware/sinowisp`.
2. Chạy `firmware/dump.command` để đọc firmware ra file `firmware/f75-ultra-full-….bin`. Bước này không ghi gì vào phím.
3. Tạo file gốc và file mod, thay `DUMP` bằng tên file vừa đọc:

```bash
head -c 61440 firmware/DUMP > firmware/goc-f75-ultra.bin
python3 firmware/src/build.py firmware/DUMP firmware/mod-caps-f75-ultra.bin firmware/src/doan-sua.txt
python3 test/test_patch.py
```

**Nhiều khả năng bước 3 sẽ dừng với `AssertionError` trên phím của bạn.** `build.py` chỉ nhận đúng bản dump của tác giả, mà bản dump chứa cả bảng phím và cài đặt đèn riêng của từng phím. Đây là chốt an toàn: chỉ sửa mã kiểm tra khi bạn đã đối chiếu được vùng code `0000–AFFF` và hiểu [ghi chú kỹ thuật](docs/KY-THUAT.md). `nap.command` và `cuu-bang-chuot.command` cũng kiểm tra mã SHA-256 (`MOD`, `GOC`, `TOOL`), nên phải cập nhật theo file của bạn.

## Đã kiểm tra tới đâu

| Phần | Kết quả |
|---|---|
| Nạp vào phím | Đã đọc lại, khớp từng byte |
| Bảng phím trên phím thật | Khớp cả 384 ô với file mod |
| Caps chạm/giữ, tổ hợp phím, chế độ không dây | Đạt 147 phép thử **trên trình giả lập** |
| Cảm giác gõ Caps thật, đèn, Bluetooth, 2.4G sau khi nạp | **Chưa có ai xác nhận** |

## Trong dự án có gì

```
firmware/   file nạp, file gốc, script nạp và cứu, công cụ sinowisp
  src/      mã tạo bản mod và danh sách lệnh đã thêm
test/       trình giả lập và bộ thử, không đụng tới bàn phím
via/        extension, cấu hình tự kết nối, sơ đồ phím của hãng
tools/      công cụ đọc/ghi bảng phím (biên dịch: xem ghi chú kỹ thuật)
backup/     bảng phím gốc và bảng phím mod
docs/       ghi chú kỹ thuật, cách tự sửa bản mod
```

Muốn sửa thời gian chạm/giữ hoặc hiểu cách bản mod hoạt động, đọc [docs/KY-THUAT.md](docs/KY-THUAT.md).

Firmware gốc trong các file `.bin` thuộc về hãng. Sơ đồ phím của hãng chỉ có ở bản trên máy. Công cụ nạp [sinowisp](https://github.com/karstx/sinowisp) dùng giấy phép MIT, xem `firmware/sinowisp-LICENSE.txt`.
