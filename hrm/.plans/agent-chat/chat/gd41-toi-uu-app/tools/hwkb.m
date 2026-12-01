// Bật / tắt "bàn phím phần cứng" của 1 máy ảo iOS qua CoreSimulator (private API) — để bàn phím ảo hiện ra.
// Dùng: hwkb <UDID> on|off
#import <Foundation/Foundation.h>
#import <objc/message.h>
#include <dlfcn.h>
int main(int argc, const char *argv[]) {
  @autoreleasepool {
    if (argc < 3) { fprintf(stderr, "usage: hwkb <UDID> on|off\n"); return 2; }
    if (!dlopen("/Library/Developer/PrivateFrameworks/CoreSimulator.framework/CoreSimulator", RTLD_NOW)) { fprintf(stderr, "dlopen fail\n"); return 1; }
    NSString *devDir = @"/Applications/Xcode.app/Contents/Developer";
    NSError *err = nil;
    Class Ctx = NSClassFromString(@"SimServiceContext");
    id ctx = ((id(*)(id,SEL,id,NSError**))objc_msgSend)(Ctx, NSSelectorFromString(@"sharedServiceContextForDeveloperDir:error:"), devDir, &err);
    if (!ctx) { fprintf(stderr, "ctx: %s\n", err.description.UTF8String); return 1; }
    id set = ((id(*)(id,SEL,NSError**))objc_msgSend)(ctx, NSSelectorFromString(@"defaultDeviceSetWithError:"), &err);
    NSDictionary *byUDID = ((id(*)(id,SEL))objc_msgSend)(set, NSSelectorFromString(@"devicesByUDID"));
    id dev = byUDID[[[NSUUID alloc] initWithUUIDString:[NSString stringWithUTF8String:argv[1]]]];
    if (!dev) { fprintf(stderr, "device not found\n"); return 1; }
    BOOL on = strcmp(argv[2], "on") == 0;
    BOOL ok = ((BOOL(*)(id,SEL,BOOL,unsigned int,NSError**))objc_msgSend)(dev, NSSelectorFromString(@"setHardwareKeyboardEnabled:keyboardType:error:"), on, 0, &err);
    printf("%s hardware keyboard -> %s\n", ok ? "OK" : "FAIL", on ? "on" : "off");
    if (!ok) fprintf(stderr, "%s\n", err.description.UTF8String);
    return ok ? 0 : 1;
  }
}
