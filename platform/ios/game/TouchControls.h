#pragma once
// Call once on the UIKit main thread before synchronous guest startup. The
// installer attaches to visible SDL UIKit windows when they become available.
// Repeated calls are safe. No guest runtime headers are required by Entry.mm.
#ifdef __cplusplus
extern "C" {
#endif
void RFInstallTouchControls(void);
void RFUninstallTouchControls(void);
#ifdef __cplusplus
}
#endif
