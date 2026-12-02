// The launcher's system helpers (macOS): opening URLs in the browser.
#include "star/update.h"

#if defined(__APPLE__)
#if !__has_feature(objc_arc)
#error "Compile this with -fobjc-arc"
#endif

#include <Cocoa/Cocoa.h>

namespace star::update
{
    std::string httpGet(const std::string &, std::string *, const std::filesystem::path *, uint64_t,
                        const std::function<bool(uint64_t, uint64_t)> &)
    {
        return "Automatic updates are not available on macOS.";
    }

    void openPage(const std::string &url)
    {
        if (url.compare(0, 8, "https://") != 0)
            return;
        @autoreleasepool
        {
            NSString *nsUrl = [NSString stringWithUTF8String:url.c_str()];
            if (nsUrl)
            {
                NSURL *target = [NSURL URLWithString:nsUrl];
                if (target)
                    [[NSWorkspace sharedWorkspace] openURL:target];
            }
        }
    }

    bool startProgram(const std::filesystem::path &, const std::string &)
    {
        return false;
    }
}
#endif
