/* The complete family of one seed. Seed: powerful numbers u < v < w in progression (step g = v - u).
 * A multiple (Pu, Pv, Pw) is again a progression of powerful numbers when every prime of P has exponent at least 2
 * or divides all three of u, v, w. It is a triple of NEIGHBOURS in the list of powerful numbers exactly when the open
 * interval (Pu, Pw) holds no powerful number but Pv. Only finitely many P can work: three neighbours with step g and
 * middle v have g^2 <= 4v (no square lies between two neighbours), so P <= 4v/g^2. This program tests every allowed
 * multiplier up to the slightly larger bound ((2*sqrt(w)+1)/g)^2 + 3, by listing all a^2 b^3 (b squarefree) inside
 * the interval. Output: "M P" for every P that works, then "B bound tested members".
 * Build: cc -O2 -o powerful_family tools/powerful_family.c -lm        Usage: powerful_family U V W
 * (tools/powerful_families.py runs it on every seed of the census and compares.)
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
typedef unsigned __int128 u128; typedef uint64_t u64;
static u128 isqrt128(u128 x){ u128 r=(u128)sqrt((double)x); while(r*r>x) r--; while((r+1)*(r+1)<=x) r++; return r; }
static void pr(u128 x){ char s[48]; int i=47; s[i]=0; if(x==0) s[--i]='0'; while(x){ s[--i]='0'+(int)(x%10); x/=10; } fputs(s+i,stdout); }
int main(int argc,char**argv){
  if(argc<4){ fprintf(stderr,"usage: family U V W\n"); return 2; }
  u64 u=strtoull(argv[1],0,10), v=strtoull(argv[2],0,10), w=strtoull(argv[3],0,10);
  if(!(u<v&&v<w&&v-u==w-v)){ fprintf(stderr,"not a progression\n"); return 2; }
  u64 g=v-u;
  /* bound: the largest P with P*g <= 2*sqrt(P*w)+1, searched upward exactly */
  double sw=sqrt((double)w); u64 PB=(u64)(((2*sw+1)/g)*((2*sw+1)/g))+3;
  /* squarefree b up to cbrt(PB*w) */
  u128 top=(u128)PB*w; u64 B=(u64)cbrt((double)top)+3; while((u128)B*B*B>top) B--;
  char*sf=malloc(B+1); memset(sf,1,B+1); sf[0]=0;
  for(u64 p=2;p*p<=B;p++) for(u64 m=p*p;m<=B;m+=p*p) sf[m]=0;
  /* allowed multipliers k up to PB: k*u, k*v, k*w must all be powerful. In a seed every prime of a member has
     exponent >= 2, so a prime p of k may have exponent 1 only if p divides all three members (a common prime);
     every other prime of k needs exponent >= 2. The common primes divide gcd(u, v, w), which divides g. */
  u64 G=u; { u64 x=v; while(x){ u64 t=G%x; G=x; x=t; } x=w; while(x){ u64 t=G%x; G=x; x=t; } }
  u64 cp[64]; int ncp=0; { u64 m=G; for(u64 p=2;p*p<=m;p++) if(m%p==0){ cp[ncp++]=p; while(m%p==0) m/=p; } if(m>1) cp[ncp++]=m; }
  char*pw=calloc(PB+1,1);
  for(u64 k=1;k<=PB;k++){
    u64 m=k; int ok=1;
    for(u64 p=2;p*p<=m&&ok;p++) if(m%p==0){ int e=0; while(m%p==0){ m/=p; e++; }
      if(e==1){ int c=0; for(int i=0;i<ncp;i++) if(cp[i]==p) c=1; if(!c) ok=0; } }
    if(ok&&m>1){ int c=0; for(int i=0;i<ncp;i++) if(cp[i]==m) c=1; if(!c) ok=0; }
    pw[k]=(char)ok;
  }
  u64 tested=0, members=0;
  for(u64 P=1;P<=PB;P++){
    if(!pw[P]) continue;
    tested++;
    u128 lo=(u128)P*u, mid=(u128)P*v, hi=(u128)P*w;
    int ok=1;
    for(u64 b=1;b<=B&&ok;b++){
      if(!sf[b]) continue;
      u128 b3=(u128)b*b*b; if(b3>=hi) break;
      u128 a=isqrt128(lo/b3)+1;                 /* smallest a with a^2 b^3 > lo */
      while(a*a*b3<=lo) a++;
      while(a>1&&(a-1)*(a-1)*b3>lo) a--;
      for(;;a++){ u128 x=a*a*b3; if(x>=hi) break; if(x!=mid){ ok=0; break; } }
    }
    if(ok){ members++; printf("M %llu\n",(unsigned long long)P); }
  }
  printf("B %llu %llu %llu\n",(unsigned long long)PB,(unsigned long long)tested,(unsigned long long)members);
  return 0;
}
