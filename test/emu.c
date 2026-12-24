// minimal 8051 emulator for the F75 Ultra dump (analysis only)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef uint8_t u8; typedef uint16_t u16;
u8 C[65536],X[65536],I[256],S[256]; u16 pc; unsigned long long cyc; 
u8 xr[65536],xw[65536],cr[65536],ex[65536]; int maxsp; 
#define ACC S[0xE0]
#define BR S[0xF0]
#define PSW S[0xD0]
#define SP S[0x81]
#define DPTR ((S[0x83]<<8)|S[0x82])
static void sdp(u16 v){S[0x83]=v>>8;S[0x82]=v;}
static int CY(){return PSW>>7;} static void sc(int c){PSW=(PSW&0x7f)|(c?0x80:0);}
static u8*R(int n){return &I[(PSW&0x18)+n];}
int sfrlog=0;
static u8 rd(u8 a){ if(a<0x80)return I[a]; if(a==0xD0){u8 p=0,x=ACC;while(x){p^=x&1;x>>=1;}PSW=(PSW&0xFE)|p;} return S[a];}
static void wr(u8 a,u8 v){ if(a<0x80)I[a]=v; else S[a]=v;}
static u8 ba(u8 b){return b<0x80?0x20+(b>>3):(b&0xF8);}
static int rb(u8 b){return (rd(ba(b))>>(b&7))&1;}
static void wb(u8 b,int v){u8 a=ba(b),x=rd(a);x=v?x|(1<<(b&7)):x&~(1<<(b&7));wr(a,x);}
static void push(u8 v){SP++;I[SP]=v;if(SP>maxsp)maxsp=SP;} static u8 pop(){return I[SP--];}
static u8 f(){return C[pc++];}
static void add(u8 v,int c){int a=ACC,r=a+v+c;sc(r>255);PSW=(PSW&~0x44)|(((a&15)+(v&15)+c>15)?0x40:0)|((((a^r)&(v^r))&0x80)?4:0);ACC=r;}
static void sub(u8 v){int a=ACC,c=CY(),r=a-v-c;sc(r<0);PSW=(PSW&~0x44)|(((a&15)-(v&15)-c<0)?0x40:0)|((((a^v)&(a^r))&0x80)?4:0);ACC=r;}
static u8 mx(u16 a){xr[a]=1;return X[a];} static void mw(u16 a,u8 v){xw[a]=1;X[a]=v;}
static u8 mc(u16 a){cr[a]=1;return C[a];}
static void rel(int c){int8_t d=f();if(c)pc+=d;}
static u8 src(int op){int l=op&15;if(l==5)return rd(f());if(l<8)return I[*R(l&1)];return *R(l&7);}
int bad=0;
void step(){
 ex[pc]=1; u8 op=f(); int l=op&15,h=op>>4; cyc++; u16 t;u8 a,v;int b;
 if((op&0x1f)==0x01){t=(pc+1);a=f();pc=(t&0xF800)|((op&0xE0)<<3)|a;return;}
 if((op&0x1f)==0x11){a=f();push(pc);push(pc>>8);pc=(pc&0xF800)|((op&0xE0)<<3)|a;return;}
 if(l>=5){ // regular columns
  switch(h){
  case 0: if(l==5){a=f();wr(a,rd(a)+1);}else if(l<8)I[*R(l&1)]++;else (*R(l&7))++;return;
  case 1: if(l==5){a=f();wr(a,rd(a)-1);}else if(l<8)I[*R(l&1)]--;else (*R(l&7))--;return;
  case 2: add(src(op),0);return; case 3: add(src(op),CY());return;
  case 4: ACC|=src(op);return; case 5: ACC&=src(op);return; case 6: ACC^=src(op);return;
  case 7: if(l==5){a=f();wr(a,f());}else if(l<8){u8 r=*R(l&1);I[r]=f();}else *R(l&7)=f();return;
  case 8: if(l==5){a=f();v=rd(a);a=f();wr(a,v);}else{a=f();wr(a,l<8?I[*R(l&1)]:*R(l&7));}return;
  case 9: sub(src(op));return;
  case 10: if(l==5){pc=pc;bad=op;return;} a=f();if(l<8)I[*R(l&1)]=rd(a);else *R(l&7)=rd(a);return;
  case 11: {u8 x,y; if(l==5){x=ACC;y=rd(f());}else{x=l<8?I[*R(l&1)]:*R(l&7);y=f();} sc(x<y);rel(x!=y);return;}
  case 12: if(l==5){a=f();v=rd(a);wr(a,ACC);ACC=v;}else{u8*p=l<8?&I[*R(l&1)]:R(l&7);v=*p;*p=ACC;ACC=v;}return;
  case 13: if(l==5){a=f();v=rd(a)-1;wr(a,v);rel(v!=0);return;} if(l<8){u8*p=&I[*R(l&1)];v=*p;*p=(v&0xF0)|(ACC&15);ACC=(ACC&0xF0)|(v&15);return;} v=--*R(l&7);rel(v!=0);return;
  case 14: ACC=src(op);return;
  case 15: v=ACC;if(l==5)wr(f(),v);else if(l<8)I[*R(l&1)]=v;else *R(l&7)=v;return;
  }}
 switch(op){
 case 0x00:return; case 0x02:t=f()<<8;t|=f();pc=t;return; case 0x12:t=f()<<8;t|=f();push(pc);push(pc>>8);pc=t;return;
 case 0x03:ACC=(ACC>>1)|(ACC<<7);return; case 0x04:ACC++;return; case 0x14:ACC--;return;
 case 0x13:b=ACC&1;ACC=(ACC>>1)|(CY()<<7);sc(b);return; case 0x23:ACC=(ACC<<1)|(ACC>>7);return; case 0x33:b=ACC>>7;ACC=(ACC<<1)|CY();sc(b);return;
 case 0x10:a=f();b=rb(a);if(b)wb(a,0);rel(b);return; case 0x20:a=f();rel(rb(a));return; case 0x30:a=f();rel(!rb(a));return;
 case 0x22:t=pop()<<8;t|=pop();pc=t;return; case 0x32:t=pop()<<8;t|=pop();pc=t;return;
 case 0x24:add(f(),0);return; case 0x34:add(f(),CY());return; case 0x94:sub(f());return;
 case 0x40:rel(CY());return; case 0x50:rel(!CY());return; case 0x60:rel(ACC==0);return; case 0x70:rel(ACC!=0);return;
 case 0x42:a=f();wr(a,rd(a)|ACC);return; case 0x43:a=f();v=f();wr(a,rd(a)|v);return; case 0x44:ACC|=f();return;
 case 0x52:a=f();wr(a,rd(a)&ACC);return; case 0x53:a=f();v=f();wr(a,rd(a)&v);return; case 0x54:ACC&=f();return;
 case 0x62:a=f();wr(a,rd(a)^ACC);return; case 0x63:a=f();v=f();wr(a,rd(a)^v);return; case 0x64:ACC^=f();return;
 case 0x72:a=f();sc(CY()|rb(a));return; case 0xA0:a=f();sc(CY()|!rb(a));return; case 0x82:a=f();sc(CY()&rb(a));return; case 0xB0:a=f();sc(CY()&!rb(a));return;
 case 0x73:pc=DPTR+ACC;return; case 0x74:ACC=f();return; case 0x80:rel(1);return;
 case 0x83:ACC=mc(pc+ACC);return; case 0x93:ACC=mc(DPTR+ACC);return;
 case 0x84: if(S[0x86]&8){unsigned n=(S[0xF1]<<8)|ACC,d=BR;if(d){unsigned q=n/d;BR=n%d;ACC=q;S[0xF1]=q>>8;}}else if(BR){a=ACC/BR;v=ACC%BR;ACC=a;BR=v;}sc(0);return;
 case 0xA4: if(S[0x86]&4){unsigned r=((S[0xF1]<<8)|ACC)*BR;ACC=r;BR=r>>8;S[0xF1]=r>>16;}else{t=ACC*BR;ACC=t;BR=t>>8;}sc(0);return;
 case 0x90:t=f()<<8;t|=f();sdp(t);return; case 0xA3:sdp(DPTR+1);return;
 case 0x92:wb(f(),CY());return; case 0xA2:sc(rb(f()));return;
 case 0xB2:a=f();wb(a,!rb(a));return; case 0xB3:sc(!CY());return; case 0xC2:wb(f(),0);return; case 0xC3:sc(0);return; case 0xD2:wb(f(),1);return; case 0xD3:sc(1);return;
 case 0xB4:v=f();b=ACC;sc(b<v);rel(b!=v);return;
 case 0xC0:push(rd(f()));return; case 0xD0:a=f();wr(a,pop());return; case 0xC4:ACC=(ACC<<4)|(ACC>>4);return;
 case 0xD4:{int x=ACC;if((x&15)>9||(PSW&0x40))x+=6;if(x>255)sc(1);if((x>>4)>9||CY())x+=0x60;if(x>255)sc(1);ACC=x;return;}
 case 0xE0:ACC=mx(DPTR);return; case 0xF0:mw(DPTR,ACC);return;
 case 0xE2:case 0xE3:ACC=mx(*R(op&1));return; case 0xF2:case 0xF3:mw(*R(op&1),ACC);return;
 case 0xE4:ACC=0;return; case 0xF4:ACC=~ACC;return;
 }
 bad=op;
}
