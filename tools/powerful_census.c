/* Census of powerful numbers up to N = 10^E (E <= 19): several questions in one pass.
 * A powerful number is a^2 b^3 with b squarefree, uniquely; all (a, b) are listed, slice by slice, sorted, scanned.
 * Build: cc -O2 -o powerful_census tools/powerful_census.c -lm
 * Usage: powerful_census E SLICES        (19 512: three and a half minutes on one core; the output must not depend
 *                                         on SLICES: 512 and 333 give the same bytes)
 * Output lines:
 *   1 n        n and n+1 powerful
 *   2 n        n and n+2 powerful
 *   A d m      m, m+d, m+2d powerful, d <= 100
 *   S d y      y-d, y, y+d powerful, d*d <= 4*y          (step at most twice the square root of the middle)
 *   T w u v    u < v < u+w three NEIGHBOURS in the list of powerful numbers, w <= u^0.30
 *   Q g u      three neighbours in the list with equal gaps g: u, u+g, u+2g
 *   C count    how many powerful numbers <= N
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
typedef unsigned __int128 u128; typedef uint64_t u64;
#define G 100
#define R 1024
static u64 isqrt64(u64 x){ u64 r=(u64)sqrt((double)x); while((u128)r*r>x) r--; while((u128)(r+1)*(r+1)<=x) r++; return r; }
static void radix(u64*a,u64*t,size_t n){
  static size_t cnt[65536];
  for(int pass=0;pass<4;pass++){
    int sh=16*pass; memset(cnt,0,sizeof cnt);
    for(size_t i=0;i<n;i++) cnt[(a[i]>>sh)&65535]++;
    if(cnt[(a[0]>>sh)&65535]==n) continue;
    size_t s=0; for(int d=0;d<65536;d++){ size_t c=cnt[d]; cnt[d]=s; s+=c; }
    for(size_t i=0;i<n;i++) t[cnt[(a[i]>>sh)&65535]++]=a[i];
    memcpy(a,t,n*sizeof(u64));
  }
}
int main(int argc,char**argv){
  if(argc<2){ fprintf(stderr,"usage: census2 E [K]\n"); return 2; }
  int E=atoi(argv[1]); int K=argc>2?atoi(argv[2]):64;
  if(E<1||E>19){ fprintf(stderr,"E must be 1..19\n"); return 2; }
  u64 N=1; for(int i=0;i<E;i++) N*=10;
  u64 B=(u64)cbrt((double)N)+2; while((u128)B*B*B>N) B--;
  char*sf=malloc(B+1); memset(sf,1,B+1); sf[0]=0;
  for(u64 p=2;p*p<=B;p++) for(u64 m=p*p;m<=B;m+=p*p) sf[m]=0;
  size_t nb=0; for(u64 b=1;b<=B;b++) if(sf[b]) nb++;
  u64*bs=malloc(nb*sizeof(u64)); { size_t j=0; for(u64 b=1;b<=B;b++) if(sf[b]) bs[j++]=b; }
  size_t cap=1u<<20; u64*buf=malloc(cap*sizeof(u64)); u64*tmp=malloc(cap*sizeof(u64));
  u64 ring[R]; int rn=0; u64 total=0, last=0, rt=0;   /* rt = floor(sqrt(z)), kept up as z grows */
  for(int k=0;k<K;k++){
    u64 lo=(u64)(((u128)N*(u128)k*(u128)k)/((u128)K*(u128)K))+1;
    u64 hi=(k==K-1)?N:(u64)(((u128)N*(u128)(k+1)*(u128)(k+1))/((u128)K*(u128)K));
    if(hi<lo) continue;
    size_t n=0;
    for(size_t i=0;i<nb;i++){
      u64 b=bs[i]; u64 b3=b*b*b; if(b3>hi) break;
      u64 amax=isqrt64(hi/b3);
      u64 c=lo/b3+(lo%b3?1:0);
      u64 amin=isqrt64(c); if(amin*amin<c) amin++; if(amin<1) amin=1;
      if(amax<amin) continue;
      size_t need=n+(size_t)(amax-amin+1);
      if(need>cap){ while(cap<need) cap*=2; buf=realloc(buf,cap*sizeof(u64)); tmp=realloc(tmp,cap*sizeof(u64)); if(!buf||!tmp){ fprintf(stderr,"no memory\n"); return 3; } }
      for(u64 a=amin;a<=amax;a++) buf[n++]=a*a*b3;
    }
    if(n==0) continue;
    radix(buf,tmp,n);
    for(size_t i=0;i<n;i++){
      u64 z=buf[i];
      if(z<=last){ fprintf(stderr,"ORDER OR DUPLICATE FAULT at %llu after %llu\n",(unsigned long long)z,(unsigned long long)last); return 4; }
      if(z<lo||z>hi){ fprintf(stderr,"RANGE FAULT %llu\n",(unsigned long long)z); return 4; }
      last=z; total++;
      while((u128)(rt+1)*(rt+1)<=z) rt++;
      u64 W=4*rt+8; if(W<2*G) W=2*G;                    /* how far back the ring must reach for this z */
      int s=0; while(rn-s>2 && ring[s]+W<z) s++;
      if(s>0){ memmove(ring,ring+s,(size_t)(rn-s)*sizeof(u64)); rn-=s; }
      if(rn>=2){
        u64 u=ring[rn-2], v=ring[rn-1], w=z-u;
        if(v-u==z-v) printf("Q %llu %llu\n",(unsigned long long)(v-u),(unsigned long long)u);
        if((double)w<=pow((double)u,0.30)) printf("T %llu %llu %llu\n",(unsigned long long)w,(unsigned long long)u,(unsigned long long)v);
      }
      for(int q=rn-1;q>=0;q--){
        u64 y=ring[q]; u64 d=z-y;
        if(d==1) printf("1 %llu\n",(unsigned long long)y);
        if(d==2) printf("2 %llu\n",(unsigned long long)y);
        int small=(d<=G), root=((u128)d*d<=(u128)4*y);
        if(!small&&!root){ if(d>W) break; else continue; }
        if(y>d){ u64 t=y-d; for(int j=q-1;j>=0&&ring[j]>=t;j--) if(ring[j]==t){
            if(small) printf("A %llu %llu\n",(unsigned long long)d,(unsigned long long)t);
            if(root)  printf("S %llu %llu\n",(unsigned long long)d,(unsigned long long)y);
        } }
      }
      if(rn==R){ fprintf(stderr,"ring overflow at %llu\n",(unsigned long long)z); return 5; }
      ring[rn++]=z;
    }
    fprintf(stderr,"slice %d of %d done, %llu so far\n",k+1,K,(unsigned long long)total);
  }
  printf("C %llu\n",(unsigned long long)total);
  return 0;
}
