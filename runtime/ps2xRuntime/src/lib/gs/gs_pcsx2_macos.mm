#if !__has_feature(objc_arc)
#error "Compile this with -fobjc-arc"
#endif

#include <Cocoa/Cocoa.h>
#include <QuartzCore/QuartzCore.h>
#include <algorithm>
#include <cstdint>

@interface PS2XMetalChildView : NSView
@end

@implementation PS2XMetalChildView
- (NSView *)hitTest:(NSPoint)point
{
    (void)point;
    return nil; // click-through to raylib's OpenGL view underneath
}
- (BOOL)acceptsFirstResponder
{
    return NO;
}
@end

namespace ps2x::gs::macos
{
    void *createChildView(void *nsWindowPtr, uint32_t &width, uint32_t &height)
    {
        if (!nsWindowPtr)
            return nullptr;
        NSWindow *window = (__bridge NSWindow *)nsWindowPtr;
        NSView *content = [window contentView];
        if (!content)
            return nullptr;
        const NSRect bounds = [content bounds];
        PS2XMetalChildView *child = [[PS2XMetalChildView alloc] initWithFrame:bounds];
        [child setAutoresizingMask:NSViewWidthSizable | NSViewHeightSizable];
        [child setWantsLayer:YES];
        CAMetalLayer *layer = [CAMetalLayer layer];
        const CGFloat scale = [window backingScaleFactor];
        [layer setContentsScale:scale > 0.0 ? scale : 1.0];
        [child setLayer:layer];
        [content addSubview:child];
        const NSRect backing = [content convertRectToBacking:bounds];
        width = static_cast<uint32_t>(std::max<double>(1.0, backing.size.width + 0.5));
        height = static_cast<uint32_t>(std::max<double>(1.0, backing.size.height + 0.5));
        return (__bridge_retained void *)child;
    }

    void resizeChildView(void *nsViewPtr, void *nsWindowPtr, uint32_t &width, uint32_t &height)
    {
        if (!nsViewPtr || !nsWindowPtr)
            return;
        NSView *child = (__bridge NSView *)nsViewPtr;
        NSWindow *window = (__bridge NSWindow *)nsWindowPtr;
        NSView *content = [window contentView];
        if (!content)
            return;
        const NSRect bounds = [content bounds];
        [child setFrame:bounds];
        if ([[child layer] isKindOfClass:[CAMetalLayer class]])
        {
            const CGFloat scale = [window backingScaleFactor];
            [static_cast<CAMetalLayer *>([child layer]) setContentsScale:scale > 0.0 ? scale : 1.0];
        }
        const NSRect backing = [content convertRectToBacking:bounds];
        width = static_cast<uint32_t>(std::max<double>(1.0, backing.size.width + 0.5));
        height = static_cast<uint32_t>(std::max<double>(1.0, backing.size.height + 0.5));
    }

    void setChildViewHidden(void *nsViewPtr, bool hidden)
    {
        if (!nsViewPtr)
            return;
        NSView *child = (__bridge NSView *)nsViewPtr;
        [child setHidden:(hidden ? YES : NO)];
    }

    void lowerChildView(void *nsViewPtr, void *nsWindowPtr)
    {
        if (!nsViewPtr || !nsWindowPtr)
            return;
        NSView *child = (__bridge NSView *)nsViewPtr;
        NSWindow *window = (__bridge NSWindow *)nsWindowPtr;
        NSView *content = [window contentView];
        if (!content)
            return;
        [child removeFromSuperviewWithoutNeedingDisplay];
        [content addSubview:child positioned:NSWindowBelow relativeTo:nil];
    }

    void destroyChildView(void *nsViewPtr)
    {
        if (!nsViewPtr)
            return;
        NSView *child = (__bridge_transfer NSView *)nsViewPtr;
        [child removeFromSuperview];
    }
}
