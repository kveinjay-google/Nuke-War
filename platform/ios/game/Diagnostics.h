#pragma once
#import <Foundation/Foundation.h>
// Install before SDL/runtime startup, on the main thread.
void RFStartDiagnostics(NSURL* support);
// Atomically replaces the streamed report in Caches. Caller presents a share sheet.
NSURL* RFExportDiagnostics(NSURL* support, NSError** error);
void RFDiagnosticPhase(const char* phase);
