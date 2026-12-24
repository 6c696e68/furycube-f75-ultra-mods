#!/bin/bash
# Reads the F75 Ultra firmware to a file. Never uses the tool's write command.
cd "$(dirname "$0")" || exit 1
ID=(--vendor_id 0x258a --product_id 0x010c)
stop() { echo; echo "DUNG: $1"; exit 1; }
RESCUE="Neu ban phim khong go duoc: rut cap, gat cong tac nguon ve OFF, doi 10 giay, gat ON (hoac che do USB), cam cap lai."
listing=$(./sinowisp list "${ID[@]}" 2>&1)
grep -q "258a:010c" <<<"$listing" || stop "Khong thay ban phim. Cam day USB truc tiep vao may."
if grep -q "0xe00002e2" <<<"$listing"; then
  open "x-apple.systempreferences:com.apple.preference.security?Privacy_ListenEvent"
  stop "Can bat Terminal trong Input Monitoring, thoat han Terminal (Cmd+Q) roi chay lai file nay."
fi
grep -q "feature_report_ids=\[5\]" <<<"$listing" || { echo "$listing"; stop "Khong thay cong nap (report 5). Chua gui gi toi ban phim."; }
echo "Hay dong het tab VIA. Ban phim se ngung go vai giay."
read -r -p "Go chu  dump  roi Enter de bat dau: " ok; [ "$ok" = dump ] || stop "Da huy."
sleep 1; out="f75-ultra-full-$(date +%Y%m%d-%H%M%S).bin"
./sinowisp read -p sh68f90 "${ID[@]}" --isp_iface_num 0 -s full --format bin -r 3 "$out" 2>&1 | tee "$out.log"
[ -f "$out" ] || stop "Khong doc duoc. $RESCUE"
[ "$(stat -f %z "$out")" = 65536 ] || stop "File sai kich thuoc, khong dung. $RESCUE"
boot=$(tail -c 4096 "$out" | md5)
echo; echo "Bootloader MD5: $boot"
case "$boot" in
  3e0ebd0c440af5236d7ff8872343f85d|2d169670eae0d36eae8188562c1f66e8|cfc8661da8c9d7e351b36c0a763426aa) echo "KHOP voi dong SH68F90 da biet." ;;
  *) echo "KHONG khop mau da biet. Giu file, dung nap gi ca." ;;
esac
chmod 444 "$out"; echo "XONG: $PWD/$out"
echo "$RESCUE"
