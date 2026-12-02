#if defined(__APPLE__)

#include <IOKit/pwr_mgt/IOPMLib.h>
#include <atomic>
#include <cstdio>

void ps2xHostKeepDisplayAwake() noexcept
{
    static std::atomic<bool> started{false};
    if (started.exchange(true, std::memory_order_acq_rel))
        return;
    static IOPMAssertionID assertionId = 0;
    const IOReturn rc = IOPMAssertionCreateWithName(
        kIOPMAssertionTypePreventUserIdleDisplaySleep,
        kIOPMAssertionLevelOn,
        CFSTR("STAR: Shadow Tower Abyss"),
        &assertionId);
    if (rc == kIOReturnSuccess)
        std::fprintf(stderr, "[window] macOS display sleep inhibited (IOKit)\n");
    else
        std::fprintf(stderr, "[window] macOS display sleep inhibit failed (0x%x)\n", static_cast<unsigned>(rc));
}

#endif
