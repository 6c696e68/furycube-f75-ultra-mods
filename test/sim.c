#include "emu.c"
// Runs an image in the emulator, plays key events, prints every change of the report buffer.
// sim image instr_per_scan instr_per_ms nested(0|1) mode(0=USB, 1..4=wireless) "ms:row,col+" "ms:row,col-" ...
int MSI,SCI,nested; unsigned long long ms; int inms=0,inscan=0; int spms,spsc; u8 lastrep[40]; int show=1;
u8 raw[16];
static void isr(int v){push(pc);push(pc>>8);pc=v;}
static void report(){ static u8 cur[40]; memcpy(cur,X+0x89B,8);cur[8]=X[0xBD6];memcpy(cur+9,X+0x980,16);
 if(memcmp(cur,lastrep,30)){memcpy(lastrep,cur,30); printf("%6llu ms mod=%02X n=%d keys=",ms,cur[0],cur[8]);for(int i=1;i<8;i++)printf("%02X ",cur[i]);printf("| bitmap:");for(int i=0;i<16;i++)for(int j=0;j<8;j++)if(cur[9+i]>>j&1)printf(" %02X",i*8+j);printf(" | L3=%d\n",X[0x891]);}}
int main(int c,char**v){ FILE*fp=fopen(v[1],"rb");fread(C,1,65536,fp);fclose(fp);SCI=atoi(v[2]);MSI=atoi(v[3]);nested=atoi(v[4]);int wl=atoi(v[5]);
 memset(X,0xA5,65536);pc=0;while(pc!=0x6DBF&&!bad)step(); 
 unsigned bootx=0;for(int i=0xE6E;i<0x1000;i++)if(X[i])bootx++; 
 memset(X+0x994,0xFF,16);memset(X+0x964,0xFF,16); if(wl>=0)X[0x313]=wl; 
 I[0x2B]&=~5; I[0x2A]&=~2; I[0x26]&=~4; I[0x2C]&=~0x10; S[0xA8]|=0x80;
 X[0x992]=X[0x993]=0;
 maxsp=0; memset(xr,0,65536);memset(xw,0,65536);memset(cr,0,65536);
 printf("start: 0305=%d 0308=%d 0313=%d hi-xram-nonzero=%u 0893=%d\n",X[0x305],X[0x308],X[0x313],bootx,X[0x893]); report();
 int na=6; unsigned long long n=0,nextms=MSI,nextsc=SCI,end=0; 
 // events
 struct{int t,col,row,up;}ev[200];int ne=0; for(;na<c;na++){int t,r,cl;char s;if(sscanf(v[na],"%d:%d,%d%c",&t,&r,&cl,&s)==4){ev[ne].t=t;ev[ne].row=r;ev[ne].col=cl;ev[ne].up=s=='-';ne++;}}
 int ei=0; unsigned long long stop=(ne?ev[ne-1].t:0)+500; int mainonly=0;
 while(ms<stop&&!bad){
  while(ei<ne&&ev[ei].t<=ms){int m=1<<ev[ei].row; if(ev[ei].up)X[0x994+ev[ei].col]|=m;else X[0x994+ev[ei].col]&=~m; printf("%6llu ms   [%s row%d col%d]\n",ms,ev[ei].up?"up  ":"DOWN",ev[ei].row,ev[ei].col);ei++;}
  if(n>=nextms){ if(!inms&&(nested||!inscan)){nextms+=MSI;ms++;inms=1;spms=SP;isr(0x63);} }
  else if(n>=nextsc&&!inscan&&!inms){nextsc=n+SCI;inscan=1;spsc=SP;isr(3);}
  step();n++;
  // 2Ah.1 = busy saving; the lighting interrupt (57FB) clears it on hardware, here it clears after 5 ms
  {static unsigned long long busy;if(!(I[0x2A]&2))busy=ms;else if(ms-busy>5&&!inms&&!inscan)I[0x2A]&=~2;}
  if(inms&&SP==spms&&C[0]==2)inms=0; 
  else if(inscan&&!inms&&SP==spsc)inscan=0;
  if(!inms&&!inscan)report();
 }
 printf("end891=%d ",X[0x891]);printf("end bad=%02X pc=%04X maxsp=%02X 2B=%02X 2A=%02X 26=%02X\n",bad,pc,maxsp,I[0x2B],I[0x2A],I[0x26]);
 int s=-1;printf("xram >=0E40 touched:");for(int i=0xE40;i<0x1000;i++)if(i>=0xE6E&&(xr[i]||xw[i]))printf(" %04X",i);printf("\ncode reads:");
 for(int i=0;i<=65536;i++){int q=i<65536&&cr[i];if(q&&s<0)s=i;if(!q&&s>=0){printf(" %04X-%04X",s,i-1);s=-1;}}printf("\n");
}
