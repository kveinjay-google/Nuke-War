#pragma once
namespace refrozen::touch {
// Call at process lifetime boundaries, with guest execution stopped.
void ResetTouchGameQueue();
void RegisterTouchCancel();
}
