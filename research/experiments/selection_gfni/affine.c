#include <immintrin.h>
#include <stdint.h>
#include <stddef.h>
#include <time.h>

// Within each of eight tiles, GFNI consumes matrix rows in reverse byte order.
static const unsigned char pack[64] __attribute__((aligned(64))) = {
#define P(k) 56+k,48+k,40+k,32+k,24+k,16+k,8+k,k
P(0),P(1),P(2),P(3),P(4),P(5),P(6),P(7)
};
static const unsigned char unpack[64] __attribute__((aligned(64))) = {
#define U(k) k,8+k,16+k,24+k,32+k,40+k,48+k,56+k
U(0),U(1),U(2),U(3),U(4),U(5),U(6),U(7)
};
void affine(const uint64_t *restrict a,uint64_t *restrict b,size_t blocks,uint64_t mask){
    const __m512i row_mask=_mm512_set1_epi64((long long)mask);
    const __m512i unit=_mm512_set1_epi64(0x0102040810204080ULL);
    for(size_t i=0;i<blocks;i++){
        __m512i input=_mm512_loadu_si512(a+8*i);
        __m512i tiles=_mm512_permutexvar_epi8(_mm512_load_si512(pack),input);
        __m512i cols=_mm512_gf2p8affine_epi64_epi8(unit,tiles,0);
        __m512i res=_mm512_gf2p8affine_epi64_epi8(row_mask,cols,0);
        _mm512_storeu_si512(b+8*i,_mm512_permutexvar_epi8(_mm512_load_si512(unpack),res));
    }
}
typedef void (*kernel)(const uint64_t*,uint64_t*,size_t,uint64_t);
uint64_t timer(kernel f,const uint64_t* x,uint64_t* y,size_t n,uint64_t mask,int rounds){
    struct timespec s,e;
    clock_gettime(CLOCK_MONOTONIC_RAW,&s);
    for(int i=0;i<rounds;i++)f(x,y,n,mask);
    clock_gettime(CLOCK_MONOTONIC_RAW,&e);
    return (e.tv_sec-s.tv_sec)*1000000000ULL+e.tv_nsec-s.tv_nsec;
}
