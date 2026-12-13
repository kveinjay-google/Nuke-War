#import <AppKit/AppKit.h>
#include <cstdlib>

void LoadMacGroupSettings() {
    @autoreleasepool {
        // Keep the command-line override available for reproducible map tests.
        if (std::getenv("NUKEWAR_ENHANCED_GROUPS")) return;
        NSUserDefaults* defaults = [NSUserDefaults standardUserDefaults];
        NSString* key = @"NukeWarEnhancedGroups";
        BOOL enhanced = [defaults boolForKey:key];
        if ([NSEvent modifierFlags] & NSEventModifierFlagOption) {
            [NSApplication sharedApplication];
            NSAlert* settings = [[NSAlert alloc] init];
            settings.messageText = @"Nuke War · 设置";
            NSButton* toggle = [NSButton checkboxWithTitle:@"编组增强（最多 24 个单位）"
                                                   target:nil action:nil];
            toggle.state = enhanced ? NSControlStateValueOn : NSControlStateValueOff;
            settings.accessoryView = toggle;
            [settings addButtonWithTitle:@"保存并启动"];
            [settings addButtonWithTitle:@"沿用原设置"];
            if ([settings runModal] == NSAlertFirstButtonReturn) {
                enhanced = toggle.state == NSControlStateValueOn;
                [defaults setBool:enhanced forKey:key];
            }
        }
        setenv("NUKEWAR_ENHANCED_GROUPS", enhanced ? "1" : "0", 1);
    }
}
