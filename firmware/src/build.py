# Builds the patched image from the untouched 64 KB dump.
#   python3 build.py full-dump.bin out.bin listing.txt
import sys,hashlib
src,dst,lst=sys.argv[1:4]
b=bytearray(open(src,'rb').read())
assert hashlib.sha256(b).hexdigest()=='bb0b4c829617eeac7ab0d83b2628e4ee3b15b1c63cee59b66667b1161c380dad'
o=bytes(b)
# state bytes in XRAM, unused by the original firmware
M,H,HS,P,PS,K,Q=[0x0FF0+i for i in range(7)]   # ms clock, hold state, hold start, tap phase, tap start, tap key, queued tap
HOLD_MS,TAP_MS,GAP_MS=200,100,30
rows=[]
class Asm:
    def __init__(s,org): s.org=org;s.out=[];s.lab={};s.fix=[]
    def pc(s): return s.org+len(s.out)
    def L(s,n): s.lab[n]=s.pc(); rows.append((s.pc(),None,n+':'))
    def e(s,txt,*by,rel=None,abs_=None):
        a=s.pc(); s.out+=list(by)
        if rel: s.fix.append((len(s.out),rel,'r')); s.out.append(0)
        if abs_ is not None:
            if isinstance(abs_,str): s.fix.append((len(s.out),abs_,'a')); s.out+=[0,0]
            else: s.out+=[abs_>>8,abs_&255]
        rows.append((a,len(s.out)-(a-s.org),txt))
    def dptr(s,v,c=''): s.e('mov  DPTR,#%04X   %s'%(v,c),0x90,abs_=v)
    def ld(s,v,c=''): s.dptr(v,c); s.e('movx A,@DPTR',0xE0)
    def st(s): s.e('movx @DPTR,A',0xF0)
    def imm(s,v): s.e('mov  A,#%02X'%v,0x74,v)
    def done(s):
        for off,l,k in s.fix:
            t=s.lab[l]
            if k=='a': s.out[off]=t>>8; s.out[off+1]=t&255
            else:
                d=t-(s.org+off+1); assert -128<=d<=127,(l,d); s.out[off]=d&255
        return bytes(s.out)
def bit(byte,n): return (byte-0x20)*8+n
REL=bit(0x27,2); LOCK=bit(0x29,5)
a=Asm(0x9900)
# --- 1 ms clock
a.L('MSTICK'); a.ld(M,'; 1 ms clock'); a.e('inc  A',0x04); a.st(); a.e('ljmp 675B        ; original call',0x02,abs_=0x675B)
# --- before every matrix scan
a.L('TICK'); a.ld(H,'; Caps held alone?'); a.e('cjne A,#1,T1',0xB4,1,rel='T1')
a.ld(HS); a.e('mov  R7,A',0xFF); a.ld(M); a.e('clr  C',0xC3); a.e('subb A,R7',0x9F); a.e('clr  C',0xC3); a.e('subb A,#%d       ; hold limit ms'%HOLD_MS,0x94,HOLD_MS); a.e('jc   T1',0x40,rel='T1')
a.dptr(H); a.imm(2); a.st()
a.L('T1'); a.ld(P,'; tap phase'); a.e('jz   TDONE',0x60,rel='TDONE'); a.e('dec  A',0x14); a.e('mov  R6,A',0xFE); a.e('jz   TPRESS',0x60,rel='TPRESS')
a.ld(PS); a.e('mov  R7,A',0xFF); a.ld(M); a.e('clr  C',0xC3); a.e('subb A,R7',0x9F); a.e('clr  C',0xC3)
a.e('cjne R6,#1,TGAP',0xBE,1,rel='TGAP0')
a.e('clr  C',0xC3); a.e('subb A,#%d       ; tap length ms'%TAP_MS,0x94,TAP_MS); a.e('jc   TDONE',0x40,rel='TDONE')
a.e('mov  C,27h.2',0xA2,REL); a.e('mov  F0,C',0x92,0xD5); a.e('setb 27h.2       ; key up',0xD2,REL); a.imm(3); a.e('sjmp TSEND',0x80,rel='TSEND')
a.L('TGAP0'); a.e('clr  C',0xC3); a.e('subb A,#%d'%GAP_MS,0x94,GAP_MS); a.e('jc   TDONE',0x40,rel='TDONE')
a.ld(Q); a.e('mov  R7,A',0xFF); a.e('clr  A',0xE4); a.st(); a.dptr(P); a.e('mov  A,R7',0xEF); a.st(); a.e('sjmp TDONE',0x80,rel='TDONE')
a.L('TPRESS'); a.e('mov  C,27h.2',0xA2,REL); a.e('mov  F0,C',0x92,0xD5); a.e('clr  27h.2       ; key down',0xC2,REL); a.imm(2)
a.L('TSEND'); a.dptr(P); a.st(); a.ld(M); a.dptr(PS); a.st()
a.e('clr  A',0xE4); a.dptr(0x0CA9); a.st(); a.dptr(0x0CA8); a.st(); a.ld(K); a.dptr(0x0CA7); a.st()
a.e('push PSW',0xC0,0xD0); a.e('lcall 582D       ; original handler',0x12,abs_=0x582D); a.e('pop  PSW',0xD0,0xD0); a.e('mov  C,F0',0xA2,0xD5); a.e('mov  27h.2,C',0x92,REL)
a.L('TDONE'); a.e('ljmp 28D5        ; original scan',0x02,abs_=0x28D5)
# --- every key event
a.L('KEY'); a.e('clr  A           ; original 2 instructions',0xE4); a.e('mov  11h,A',0xF5,0x11)
a.ld(0x0CA8); a.e('cjne A,#43,NOTLT ; LT(3,key)',0xB4,0x43,rel='NOTLT'); a.e('jb   27h.2,LTREL',0x20,REL,rel='LTREL')
a.e('jb   29h.5,KRET',0x20,LOCK,rel='KRET'); a.imm(1); a.dptr(0x0891,'; layer 3 on'); a.st(); a.dptr(H); a.st(); a.ld(M); a.dptr(HS); a.st(); a.e('ret',0x22)
a.L('LTREL'); a.e('clr  A',0xE4); a.dptr(0x0891,'; layer 3 off'); a.st(); a.ld(H); a.e('mov  R7,A',0xFF); a.e('clr  A',0xE4); a.st(); a.e('cjne R7,#1,KRET  ; held or used',0xBF,1,rel='KRET')
a.ld(0x0CA7); a.dptr(K); a.st(); a.ld(P); a.e('jz   KSET',0x60,rel='KSET'); a.dptr(Q)
a.L('KSET'); a.imm(1); a.st()
a.L('KRET'); a.e('ret',0x22)
a.L('NOTLT'); a.e('jz   KPLAIN',0x60,rel='KPLAIN'); a.e('anl  A,#E0',0x54,0xE0); a.e('jnz  KPLAIN',0x70,rel='KPLAIN')
a.e('movx A,@DPTR     ; modifier + key',0xE0); a.e('jnb  ACC.4,KLEFT',0x30,0xE4,rel='KLEFT'); a.e('swap A',0xC4); a.e('anl  A,#F0',0x54,0xF0)
a.L('KLEFT'); a.dptr(0x0CA9); a.st(); a.e('clr  A',0xE4); a.dptr(0x0CA8); a.st()
a.L('KPLAIN'); a.e('jb   27h.2,KGO',0x20,REL,rel='KGO'); a.ld(H); a.e('cjne A,#1,KGO',0xB4,1,rel='KGO'); a.e('inc  A           ; Caps was used as a layer',0x04); a.st()
a.L('KGO'); a.e('ljmp 582D',0x02,abs_=0x582D)
code=a.done()
assert not any(b[0x98f0:0x9900+len(code)+16])
def put(at,old,new):
    assert o[at:at+len(old)]==old,hex(at); b[at:at+len(new)]=new
put(0x582A,bytes.fromhex('E4F511'),bytes([2])+a.lab['KEY'].to_bytes(2,'big'))
put(0x8547,bytes.fromhex('1228D5'),bytes([0x12])+a.lab['TICK'].to_bytes(2,'big'))
put(0x30C8,bytes.fromhex('12675B'),bytes([0x12])+a.lab['MSTICK'].to_bytes(2,'big'))
b[0x9900:0x9900+len(code)]=code
# --- keymap: Caps = LT(3,CAPS); layer 3 = copy of layer 0 + navigation keys
KM=0xCC00
def setk(l,r,c,v):
    i=KM+l*256+(c*6+r)*2; b[i]=v>>8; b[i+1]=v&255
b[KM+0x300:KM+0x3C0]=o[KM:KM+0xC0]
assert (o[KM+6],o[KM+7])==(0,0x39)
setk(0,3,0,0x4339)
for r,c,v in [(3,6,0x50),(3,7,0x51),(3,8,0x52),(3,9,0x4F),(2,6,0x4B),(2,10,0x4E),(2,7,0x0450),(2,9,0x044F),(1,13,0x4C)]: setk(3,r,c,v)
setk(3,3,0,0x4339)
b=b[:0xF000]  # the last 4 KB is the bootloader and is never written
open(dst,'wb').write(b)
with open(lst,'w') as f:
    for ad,n,t in rows: f.write(('%04X  %-9s %s\n'%(ad,b[ad:ad+n].hex(),t)) if n else '      %s\n'%t)
diff=[i for i in range(len(b)) if o[i]!=b[i]]
rg=[];
for i in diff:
    if rg and i-rg[-1][1]<=16: rg[-1][1]=i
    else: rg.append([i,i])
print('code bytes',len(code),'end %04X'%(0x9900+len(code)-1),'| labels',{k:'%04X'%v for k,v in a.lab.items() if k in('MSTICK','TICK','KEY')})
print('changed',len(diff),'bytes in',['%04X-%04X'%tuple(x) for x in rg]); print('sha256',hashlib.sha256(b).hexdigest())
