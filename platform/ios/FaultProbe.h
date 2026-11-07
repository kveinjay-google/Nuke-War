#pragma once
struct RFFaultProbeResult {
  bool installed = false;
  bool caught = false;
  bool writeKnown = false;
  bool wasWrite = false;
  bool pcPresent = false;
  bool addressMatched = false;
  bool handlerOnAltStack = false;
  bool restored = false;
};
RFFaultProbeResult rf_probe_fault_redirect();
