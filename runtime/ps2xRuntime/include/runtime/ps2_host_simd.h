#pragma once

#include <cstdint>

#if defined(_MSC_VER)
#include <intrin.h>
#elif defined(USE_SSE2NEON) || defined(__aarch64__) || defined(_M_ARM64)
#include "sse2neon.h"
#else
#include <xmmintrin.h>
#include <pmmintrin.h>
#include <smmintrin.h>
#endif

namespace ps2x::fpu
{
    inline unsigned getCsr() noexcept
    {
#if defined(__aarch64__) || defined(_M_ARM64)
        uint64_t fpcr = 0;
        __asm__ __volatile__("mrs %0, fpcr" : "=r"(fpcr));
        unsigned mxcsr = 0x1F80u;
        // FPCR RMode [23:22]: 00=RN, 01=RP, 10=RM, 11=RZ
        // MXCSR RC  [14:13]: 00=RN, 01=RM, 10=RP, 11=RZ
        const unsigned rmode = static_cast<unsigned>((fpcr >> 22) & 0x3u);
        switch (rmode)
        {
        case 1u: mxcsr |= 0x4000u; break; // RP
        case 2u: mxcsr |= 0x2000u; break; // RM
        case 3u: mxcsr |= 0x6000u; break; // RZ
        default: break;                   // RN
        }
        if ((fpcr & (1ull << 24)) != 0ull)
            mxcsr |= 0x8040u; // FTZ + DAZ
        return mxcsr;
#else
        return _mm_getcsr();
#endif
    }

    inline void setCsr(unsigned csr) noexcept
    {
#if defined(__aarch64__) || defined(_M_ARM64)
        uint64_t fpcr = 0;
        __asm__ __volatile__("mrs %0, fpcr" : "=r"(fpcr));
        uint64_t new_fpcr = fpcr & ~((0x3ull << 22) | (1ull << 24));
        const unsigned rc = (csr >> 13) & 0x3u;
        uint64_t rmode = 0;
        switch (rc)
        {
        case 1u: rmode = 2ull; break; // MXCSR RM -> FPCR RM
        case 2u: rmode = 1ull; break; // MXCSR RP -> FPCR RP
        case 3u: rmode = 3ull; break; // MXCSR RZ -> FPCR RZ
        default: rmode = 0ull; break; // RN
        }
        new_fpcr |= (rmode << 22);
        if ((csr & 0x8040u) != 0u)
            new_fpcr |= (1ull << 24); // FZ (flushes both inputs and outputs on AArch64)
        if (new_fpcr != fpcr)
            __asm__ __volatile__("msr fpcr, %0" : : "r"(new_fpcr));
#else
        _mm_setcsr(csr);
#endif
    }

    inline void setPs2Mode() noexcept
    {
#if defined(__aarch64__) || defined(_M_ARM64)
        // Round toward zero + flush denormals to zero
        setCsr(0x1F80u | 0x6000u | 0x8040u);
#else
        _MM_SET_ROUNDING_MODE(_MM_ROUND_TOWARD_ZERO);
        _MM_SET_FLUSH_ZERO_MODE(_MM_FLUSH_ZERO_ON);
        _MM_SET_DENORMALS_ZERO_MODE(_MM_DENORMALS_ZERO_ON);
#endif
    }

    inline void setHostMode() noexcept
    {
        setCsr(0x1F80u);
    }
}
