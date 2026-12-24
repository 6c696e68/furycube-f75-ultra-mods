#!/bin/bash
# Writes one of two known images to the F75 Ultra. Nothing is sent before the typed confirmation.
cd "$(dirname "$0")" || exit 1
MOD=a3cb5c6d608f78b5c37d639ccfc27b0a21d0222a5c5723ceef2a042c8b4e3204
GOC=7166680558b88592e2a55ea9276cd0be214c92bbd08f71abfd1a1513e7b8b8dd
TOOL=60923d181ef43be554b1b584afbf73e0a0adb65dcea6284098790c662391f962
ID=(--vendor_id 0x258a --product_id 0x010c)
stop() { echo; echo "DUNG: $1"; exit 1; }
sha() { shasum -a 256 "$1" | cut -d' ' -f1; }
[ "$(sha sinowisp)" = "$TOOL" ] || stop "Cong cu nap da bi thay doi. Chua gui gi toi ban phim."
[ "$(sha goc-f75-ultra.bin)" = "$GOC" ] || stop "File goc bi hong, khong co duong lui. Chua gui gi toi ban phim."
echo "1 = nap ban MOD (Caps cham/giu)"; echo "2 = tra ve firmware GOC"
read -r -p "Chon 1 hoac 2: " c
case "$c" in 1) f=mod-caps-f75-ultra.bin; want=$MOD ;; 2) f=goc-f75-ultra.bin; want=$GOC ;; *) stop "Da huy." ;; esac
[ "$(sha "$f")" = "$want" ] || stop "File $f khong dung ma kiem tra. Chua gui gi toi ban phim."
listing=$(./sinowisp list 2>&1)
if grep -q "0603:1020" <<<"$listing"; then
  echo "Ban phim dang o che do nap (lan truoc chua xong). Nap tiep duoc."
else
  grep -q "258a:010c" <<<"$listing" || stop "Khong thay ban phim. Cam day USB truc tiep vao may."
  mine=$(./sinowisp list "${ID[@]}" 2>&1)
  if grep -q "0xe00002e2" <<<"$mine"; then
    open "x-apple.systempreferences:com.apple.preference.security?Privacy_ListenEvent"
    stop "Can bat Terminal trong Input Monitoring, thoat han Terminal (Cmd+Q) roi chay lai file nay."
  fi
  grep -q 'product="Gaming Keyboard"' <<<"$mine" || stop "Khong dung ban phim F75 Ultra."
  grep -q "feature_report_ids=\[5\]" <<<"$mine" || stop "Khong thay cong nap. Chua gui gi toi ban phim."
fi
echo; echo "Dong het tab VIA. KHONG rut day, KHONG de may ngu trong luc nap (khoang 1 phut)."
echo "File: $f"
read -r -p "Go chu  nap  roi Enter de bat dau: " ok; [ "$ok" = nap ] || stop "Da huy."
sleep 1
log="nap-$(date +%Y%m%d-%H%M%S).log"
caffeinate -i ./sinowisp write -p sh68f90 "${ID[@]}" --isp_iface_num 0 --format bin -r 5 "$f" 2>&1 | tee "$log"
if [ "${PIPESTATUS[0]}" = 0 ] && grep -q "Successfully wrote 61440 bytes" "$log"; then
  echo; echo "XONG. Da doc lai va khop tung byte."
  echo "Neu phim chua go duoc: rut cap, gat cong tac nguon OFF, doi 10 giay, gat ON, cam lai."
else
  echo; echo "CHUA XONG. DUNG rut day. Bam dup file  cuu-bang-chuot.command  (khong can ban phim)."
  echo "Neu may khong thay phim nua: rut cap, cong tac nguon OFF 10 giay, ON, cam lai, roi bam dup  cuu-bang-chuot.command."
  exit 1
fi
