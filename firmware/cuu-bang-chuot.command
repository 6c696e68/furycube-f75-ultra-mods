#!/bin/bash
# Mouse-only rescue: writes ONLY the original firmware back to the F75 Ultra.
cd "$(dirname "$0")" || exit 1
GOC=7166680558b88592e2a55ea9276cd0be214c92bbd08f71abfd1a1513e7b8b8dd
TOOL=60923d181ef43be554b1b584afbf73e0a0adb65dcea6284098790c662391f962
ID=(--vendor_id 0x258a --product_id 0x010c)
box() { osascript -e "display dialog \"$1\" with title \"F75 Ultra\" buttons {$2} default button 1" 2>/dev/null; }
stop() { echo "DUNG: $1"; box "$1" '"OK"' >/dev/null; exit 1; }
sha() { shasum -a 256 "$1" | cut -d' ' -f1; }
[ "$(sha sinowisp)" = "$TOOL" ] || stop "Cong cu nap da bi thay doi. Chua gui gi."
[ "$(sha goc-f75-ultra.bin)" = "$GOC" ] || stop "File goc bi hong. Chua gui gi."
listing=$(./sinowisp list 2>&1)
grep -q -e "0603:1020" -e "258a:010c" <<<"$listing" || stop "May khong thay ban phim. Rut cap, cong tac nguon OFF 10 giay, ON, cam lai, roi mo lai file nay."
box "Tra firmware GOC ve ban phim? Khong rut day trong khoang 1 phut." '"Huy", "Tra ve goc"' | grep -q "Tra ve goc" || stop "Da huy. Chua gui gi."
log="cuu-$(date +%Y%m%d-%H%M%S).log"
caffeinate -i ./sinowisp write -p sh68f90 "${ID[@]}" --isp_iface_num 0 --format bin -r 5 goc-f75-ultra.bin 2>&1 | tee "$log"
if [ "${PIPESTATUS[0]}" = 0 ] && grep -q "Successfully wrote 61440 bytes" "$log"; then
  box "XONG, da ve firmware goc. Neu chua go duoc: rut cap, nguon OFF 10 giay, ON, cam lai." '"OK"' >/dev/null
else
  stop "CHUA XONG. Khong rut day, mo lai file nay de thu lai."
fi
