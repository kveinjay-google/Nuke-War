#pragma once
#include <SDL3/SDL.h>
#include <cstdio>

// Passive event watcher. It runs on the SDL producer and never reads guest
// memory, changes an input, or records typed text.
inline bool RFDiagnosticMouseEvent(void*, SDL_Event* event) {
  if (event->type == SDL_EVENT_MOUSE_BUTTON_DOWN || event->type == SDL_EVENT_MOUSE_BUTTON_UP) {
    std::fprintf(stderr, "input-mouse: ticks=%llu edge=%s device=%u window=%u button=%u clicks=%u xy=%.2f,%.2f\n",
      (unsigned long long)SDL_GetTicks(), event->type == SDL_EVENT_MOUSE_BUTTON_DOWN ? "down" : "up",
      event->button.which, event->button.windowID, event->button.button, event->button.clicks,
      event->button.x, event->button.y);
  }
  return true;
}
