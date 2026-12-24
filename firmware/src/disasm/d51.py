# 8051 disassembler helpers. Usage: python3 -i d51.py dump.bin, then dis(0x582A)
# minimal 8051 recursive disassembler
import sys
B=open(sys.argv[1],'rb').read()
SFR={0x81:'SP',0x82:'DPL',0x83:'DPH',0x87:'PCON',0x88:'TCON',0xa8:'IEN0',0xa9:'IEN1',0xb8:'IPL0',0xd0:'PSW',0xe0:'ACC',0xf0:'B',0x86:'INSCON',0xb1:'RSTSTAT',0xf7:'XPAGE',0xb6:'FLASHCON',0xb7:'IB_OFFSET'}
def dn(x): return SFR.get(x,'%02Xh'%x)
def bn(x): return ('%02Xh.%d'%(0x20+x//8,x%8)) if x<0x80 else dn(x&0xf8)+'.%d'%(x&7)
def dis(a):
    o=B[a];b=lambda n:B[(a+n)&0xffff];rel=lambda n:(a+n+1+((b(n)^0x80)-0x80))&0xffff
    lo=o&15;hi=o>>4;rn='R%d'%(o&7);ri='@R%d'%(o&1)
    if o&0x1f==0x01: t=((a+2)&0xf800)|(o>>5<<8)|b(1);return 2,'ajmp',['%04X'%t],t
    if o&0x1f==0x11: t=((a+2)&0xf800)|(o>>5<<8)|b(1);return 2,'acall',['%04X'%t],t
    f={0:(1,'nop',[]),0x02:(3,'ljmp',0),0x12:(3,'lcall',0),0x22:(1,'ret',[]),0x32:(1,'reti',[]),0x73:(1,'jmp',['@A+DPTR']),0xa5:(1,'db A5',[]),
       0x03:(1,'rr',['A']),0x13:(1,'rrc',['A']),0x23:(1,'rl',['A']),0x33:(1,'rlc',['A']),0xc4:(1,'swap',['A']),0xd4:(1,'da',['A']),0xe4:(1,'clr',['A']),0xf4:(1,'cpl',['A']),
       0x83:(1,'movc',['A','@A+PC']),0x93:(1,'movc',['A','@A+DPTR']),0xe0:(1,'movx',['A','@DPTR']),0xf0:(1,'movx',['@DPTR','A']),0xa3:(1,'inc',['DPTR']),0x84:(1,'div',['AB']),0xa4:(1,'mul',['AB']),
       0xc3:(1,'clr',['C']),0xd3:(1,'setb',['C']),0xb3:(1,'cpl',['C'])}
    if o in(2,0x12): t=b(1)<<8|b(2);return 3,f[o][1],['%04X'%t],t
    if o in f: return f[o][0],f[o][1],f[o][2],None
    if o in(0xe2,0xe3): return 1,'movx',['A',ri],None
    if o in(0xf2,0xf3): return 1,'movx',[ri,'A'],None
    if o==0x90: return 3,'mov',['DPTR','#%04X'%(b(1)<<8|b(2))],None
    J={0x40:'jc',0x50:'jnc',0x60:'jz',0x70:'jnz',0x80:'sjmp'}
    if o in J: return 2,J[o],['%04X'%rel(1)],rel(1)
    if o in(0x10,0x20,0x30): return 3,{0x10:'jbc',0x20:'jb',0x30:'jnb'}[o],[bn(b(1)),'%04X'%rel(2)],rel(2)
    S={0xc0:('push',),0xd0:('pop',)}
    if o in S: return 2,S[o][0],[dn(b(1))],None
    Z={0xc2:('clr',),0xd2:('setb',),0xb2:('cpl',)}
    if o in Z: return 2,Z[o][0],[bn(b(1))],None
    if o==0xa2: return 2,'mov',['C',bn(b(1))],None
    if o==0x92: return 2,'mov',[bn(b(1)),'C'],None
    if o in(0x72,0xa0,0x82,0xb0): return 2,{0x72:'orl',0xa0:'orl',0x82:'anl',0xb0:'anl'}[o],['C',('/' if o in(0xa0,0xb0) else '')+bn(b(1))],None
    if o in(0x42,0x52,0x62): return 2,{4:'orl',5:'anl',6:'xrl'}[hi],[dn(b(1)),'A'],None
    if o in(0x43,0x53,0x63): return 3,{4:'orl',5:'anl',6:'xrl'}[hi],[dn(b(1)),'#%02X'%b(2)],None
    if o==0x75: return 3,'mov',[dn(b(1)),'#%02X'%b(2)],None
    if o==0x85: return 3,'mov',[dn(b(2)),dn(b(1))],None
    if o==0xd5: return 3,'djnz',[dn(b(1)),'%04X'%rel(2)],rel(2)
    if hi==0xd and lo>=8: return 2,'djnz',[rn,'%04X'%rel(1)],rel(1)
    if hi==0xb and lo>=4:
        x={4:['A','#%02X'%b(1)],5:['A',dn(b(1))]}.get(lo) or [(ri if lo<8 else rn),'#%02X'%b(1)];return 3,'cjne',x+['%04X'%rel(2)],rel(2)
    src={5:dn(b(1)),6:ri,7:ri}.get(lo,rn);n=2 if lo==5 else 1
    if hi==0x7: return 2,'mov',[{4:'A'}.get(lo,ri if lo<8 else rn),'#%02X'%b(1)],None
    if hi==0x8: return 2,'mov',[dn(b(1)),ri if lo<8 else rn],None
    if hi==0xa: return 2,'mov',[ri if lo<8 else rn,dn(b(1))],None
    if hi in(0,1): return (n,['inc','dec'][hi],['A' if lo==4 else src],None)
    A={2:'add',3:'addc',4:'orl',5:'anl',6:'xrl',9:'subb'}
    if hi in A: return (2,A[hi],['A','#%02X'%b(1)],None) if lo==4 else (n,A[hi],['A',src],None)
    if hi==0xc: return n,'xch',['A',src],None
    if hi==0xd: return 1,'xchd',['A',ri],None
    if hi==0xe: return n,'mov',['A',src],None
    if hi==0xf: return n,'mov',[src,'A'],None
    return 1,'db %02X'%o,[],None
# Keil helper jump tables: ?C?CCASE (table inline after lcall)
def trace(entries,ccase=()):
    code={};refs={};st=list(entries);funcs=set(entries)
    while st:
        a=st.pop()
        while a<0xf000 and a not in code:
            n,m,ops,t=dis(a);code[a]=(n,m,ops,t)
            if t is not None:
                refs.setdefault(t,[]).append((a,m))
                if t<0xf000: st.append(t)
                if m in('lcall','acall'): funcs.add(t)
            if m=='lcall' and t in ccase:
                p=a+3
                while True:
                    d=B[p]<<8|B[p+1]
                    if d==0:
                        st.append(B[p+2]<<8|B[p+3]);refs.setdefault(B[p+2]<<8|B[p+3],[]).append((a,'default'));break
                    refs.setdefault(d,[]).append((a,'case %02X'%B[p+2]));st.append(d);p+=3
                break
            if m in('ret','reti','ljmp','ajmp','sjmp') or (m=='jmp') or m.startswith('db'): break
            a+=n
    return code,refs,funcs
def show(code,refs,s,e):
    a=s
    while a<e:
        if a in code:
            n,m,o,t=code[a];r=refs.get(a);c=''
            print('%04X%s %-6s %s%s'%(a,':' if r else ' ',m,', '.join(o),'   ; <- '+' '.join('%04X(%s)'%x for x in r[:6]) if r else ''));a+=n
        else:
            z=a
            while z<e and z not in code: z+=1
            print('%04X  .db %s'%(a,B[a:min(z,a+48)].hex()+('..' if z-a>48 else '')));a=z
