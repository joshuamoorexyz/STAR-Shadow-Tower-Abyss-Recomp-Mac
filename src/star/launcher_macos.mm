// The launcher's file dialog (macOS). Kept apart from launcher.cpp so Objective-C++ / Cocoa stays separate.
#include "star/launcher.h"

#if defined(__APPLE__)
#if !__has_feature(objc_arc)
#error "Compile this with -fobjc-arc"
#endif

#include <Cocoa/Cocoa.h>
#include <UniformTypeIdentifiers/UniformTypeIdentifiers.h>

namespace star::launcher
{
    bool pickDiscImage(void *window, std::filesystem::path &path)
    {
        (void)window;
        @autoreleasepool
        {
            NSOpenPanel *panel = [NSOpenPanel openPanel];
            [panel setTitle:@"Choose your Shadow Tower Abyss disc image"];
            [panel setCanChooseFiles:YES];
            [panel setCanChooseDirectories:NO];
            [panel setAllowsMultipleSelection:NO];
            if (@available(macOS 11.0, *))
            {
                NSMutableArray<UTType *> *types = [NSMutableArray array];
                for (NSString *ext in @[@"iso", @"chd"])
                {
                    UTType *t = [UTType typeWithFilenameExtension:ext];
                    if (t)
                        [types addObject:t];
                }
                if ([types count] > 0)
                {
                    [panel setAllowedContentTypes:types];
                    [panel setAllowsOtherFileTypes:YES];
                }
            }
            std::error_code error;
            if (!path.empty() && std::filesystem::is_directory(path.parent_path(), error))
            {
                NSString *dirStr = [NSString stringWithUTF8String:path.parent_path().c_str()];
                if (dirStr)
                    [panel setDirectoryURL:[NSURL fileURLWithPath:dirStr isDirectory:YES]];
            }
            if ([panel runModal] == NSModalResponseOK)
            {
                NSURL *url = [[panel URLs] firstObject];
                const char *fsPath = url ? [url fileSystemRepresentation] : nullptr;
                if (fsPath && *fsPath)
                {
                    path = std::filesystem::path(fsPath);
                    return true;
                }
            }
            return false;
        }
    }
}
#endif
