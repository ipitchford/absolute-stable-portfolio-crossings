// Independent enclosure of the folded-stable witnesses using MPFI/MPFR on entire angular cells.
// Build with MPFI development headers: c++ -O2 -std=c++17 mpfi_check.cpp -lmpfi -lmpfr -lgmp -o mpfi_check
// (macOS/Homebrew: add -I/opt/homebrew/include -L/opt/homebrew/lib). Run: ./mpfi_check chen ; ./mpfi_check low
// Every check calls require(), which exits with status 1 on failure, independent of NDEBUG.
#include <algorithm>
#include <array>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <set>
#include <vector>
#if __has_include(<mpfi.h>)
#include <mpfi.h>
#else
// Public C data layouts used by MPFR 4 and MPFI 1.5 on Linux x86-64,
// for systems providing the linked runtime libraries without development headers.
#include <gmp.h>
static_assert(sizeof(long)==8 && sizeof(mp_limb_t)==8);
extern "C" {
struct Float {long prec; int sign; long exp; mp_limb_t* data;};
struct Box {Float left,right;};
using mpfi_t=Box[1];
using mpfr_t=Float[1];
void mpfi_init2(Box*,long); void mpfi_clear(Box*);
void mpfr_init2(Float*,long); void mpfr_clear(Float*);
int mpfi_get_left(Float*,const Box*); int mpfi_get_right(Float*,const Box*);
double mpfr_get_d(const Float*,int);
int mpfi_set_si(Box*,long); int mpfi_set(Box*,const Box*); int mpfi_const_pi(Box*);
int mpfi_interv_si(Box*,long,long);
#define BINARY(f) int mpfi_##f(Box*,const Box*,const Box*);
BINARY(add) BINARY(sub) BINARY(mul) BINARY(div)
#define UNARY(f) int mpfi_##f(Box*,const Box*);
UNARY(atan) UNARY(tan) UNARY(sin) UNARY(cos) UNARY(log) UNARY(exp) UNARY(abs)
}
constexpr int MPFR_RNDD=3, MPFR_RNDU=2;
#endif

struct I {
    mpfi_t a;
    I(long x=0) {mpfi_init2(a,160); mpfi_set_si(a,x);}
    I(const I& x) {mpfi_init2(a,160); mpfi_set(a,x.a);}
    I& operator=(const I& x) {mpfi_set(a,x.a); return *this;}
    ~I() {mpfi_clear(a);}
};
#define OP(symbol,f) I operator symbol(const I& x,const I& y){I z; mpfi_##f(z.a,x.a,y.a); return z;}
OP(+,add) OP(-,sub) OP(*,mul) OP(/,div)
#define FUNC(f) I f(const I& x){I z; mpfi_##f(z.a,x.a); return z;}
FUNC(atan) FUNC(tan) FUNC(sin) FUNC(cos) FUNC(log) FUNC(exp) FUNC(abs)
I interval(long a,long b){I z;mpfi_interv_si(z.a,a,b);return z;}
static void require(bool ok,const char* what){ if(!ok){ std::cerr<<"CHECK FAILED: "<<what<<"\n"; std::exit(1);} }
using Int=std::int64_t;
constexpr Int scale=1000000,cap=110000,limit=1000*scale, divisor=1000000000;
struct Bounds {Int l,h;};
Bounds quantise(const I& x) {
    I z=x*scale;
    mpfr_t lo,hi; mpfr_init2(lo,160); mpfr_init2(hi,160);
    mpfi_get_left(lo,z.a); mpfi_get_right(hi,z.a);
    double l=mpfr_get_d(lo,MPFR_RNDD), h=mpfr_get_d(hi,MPFR_RNDU);
    mpfr_clear(lo); mpfr_clear(hi);
    require(std::isfinite(l) && std::isfinite(h) && h>=l && l>=0,"finite nonnegative factor bounds");
    return {Int(std::min(double(limit),std::floor(l))), h>=limit ? -1:Int(std::ceil(h))};
}
using Histogram=std::vector<Int>;
using Count=__int128;
Count pairs(const Histogram& hist, int large, int small, Int threshold) {
    Histogram cum=hist;
    for(std::size_t j=1;j<cum.size();++j) cum[j]+=cum[j-1];
    Count sum=0;
    for(Int i=0;i<=cap && large*i<=threshold;++i){
        Int j=(threshold-large*i)/small;
        require(j<cap,"threshold below the sentinel cell");
        sum+=Count(hist[i])*cum[j];
    }
    return sum;
}
struct Case {const char* name; long an,ad,bn,bd; long r1,s1,r2,s2; long tlow,thigh; long N;};
int main(int argc,char** argv){
    const Case cases[2]={{"chen",99,100,3,10, 3,2,4,1, 15500,21000, 65536},
                         {"low", 49,50, 3,5,  1,1,1,3, 14750,19000, 131072}};
    const char* want = argc>1 ? argv[1] : "chen";
    const Case* c=nullptr;
    for(const Case& k:cases) if(std::strcmp(k.name,want)==0) c=&k;
    require(c!=nullptr,"case name (chen or low)");
    const long N=c->N; constexpr long E=1024,refine=16384,den=E*refine;
    I pi; mpfi_const_pi(pi.a);
    I alpha=I(c->an)/c->ad, gamma=I(c->ad-c->an)/c->an;
    I d=I(c->bn)/c->bd*tan(pi*alpha/2), phase=atan(d);
    I log_amp=log(I(1)+d*d)/(2*alpha);
    std::vector<Bounds> knots(N);
    for(long j=0;j<N;++j){
        if(j==0 || j==N-1){knots[j]={0,-1};continue;}
        I u=pi*interval(2*j-N,2*j+2-N)/(2*N);
        I th=alpha*u+phase;
        // Enclose the full cell with interval extensions of the elementary functions.
        I amplitude=exp(log_amp-log(cos(u))/alpha+gamma*log(cos(u-th)));
        knots[j]=quantise(amplitude*abs(sin(th)));
    }
    std::set<long> edges;
    for(long i=0;i<=E;i++)edges.insert(i*refine);
    for(long i=1;i<=refine;i*=2){edges.insert(i);edges.insert(den-i);}
    Histogram lower(cap+1),upper(cap+1);
    long previous=0;
    for(long now:edges){
        if(now==0) continue;
        Bounds b;
        if(previous==0 || now==den){b={0,-1};}
        else{
            I t=interval(previous,now)/den;
            b=quantise(exp((I(0)-gamma)*log(I(0)-log(t))));
        }
        for(const Bounds k:knots){
            Int l=std::min(cap,k.l*b.l/divisor);
            Int h=(k.h<0 || b.h<0) ? cap : std::min(cap,(k.h*b.h+divisor-1)/divisor);
            lower[l]+=now-previous; upper[h]+=now-previous;
        }
        previous=now;
    }
    Count denom=Count(N)*den*N*den;
    std::cout<<"case="<<c->name<<" alpha="<<c->an<<"/"<<c->ad<<" beta="<<c->bn<<"/"<<c->bd<<" angular cells="<<N<<"\n";
    for(long t:{c->tlow,c->thigh}){
        std::vector<std::array<Count,2>> out;
        for(int k=0;k<2;++k){
            long r= k==0 ? c->r1 : c->r2, s= k==0 ? c->s1 : c->s2;
            require((r+s)*t < std::min(r,s)*cap,"threshold times weight sum below the sentinel");
            Count l=pairs(upper,r,s,(r+s)*t), h=pairs(lower,r,s,(r+s)*t);
            out.push_back({l,h});
            std::cout<<"t="<<t<<"/1000 weights="<<r<<":"<<s
            <<" CDF x 10^7 in ["<<long(l*10000000/denom)<<", "<<long((h*10000000+denom-1)/denom)<<"]\n";
        }
        if(t==c->tlow) require(out[0][0]>out[1][1],"strict reversal at the lower threshold");
        else require(out[0][1]<out[1][0],"strict order at the upper threshold");
    }
    std::cout<<"Full-cell MPFI enclosures verified both inequalities.\n";
}
