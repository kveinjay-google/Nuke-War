#include "platform/ios/game/GameArguments.h"
#include <cassert>
#include <cstdio>
#include <stdexcept>
#include <string>
using refrozen::ios::BuildGameArguments;
int main() {
  const char* input[] = {"App", "-loadfile", "Maps\\My Map.w3x", "", "trail \\", "say\"hi"};
  auto args = BuildGameArguments("/sandbox/Game", 6, input);
  assert(args.size() == 8);
  assert(args[0] == "refrozen" && args[1] == "--game" && args[2] == "/sandbox/Game");
  assert(args[3] == "-loadfile");
  assert(args[4] == "\"Maps\\My Map.w3x\"");
  assert(args[5] == "\"\"");
  assert(args[6] == "\"trail \\\\\"");
  assert(args[7] == "\"say\\\"hi\"");
  const char* launcher[] = {"App", "--", "-loadfile", "Maps/(2)BootyBay.w3m"};
  auto launched = BuildGameArguments("/sandbox/Game", 4, launcher);
  if (!(launched.size() == 5 && launched[3] == "-loadfile" &&
        launched[4] == "Maps/(2)BootyBay.w3m")) {
    std::fprintf(stderr, "FAIL launcher delimiter omitted\n"); return 1;
  }
  const char* internal[] = {"App", "-name", "--"};
  if (BuildGameArguments("/sandbox/Game", 3, internal).back() != "--") {
    std::fprintf(stderr, "FAIL internal separator preserved\n"); return 1;
  }
  const char* plain[] = {"App"};
  assert(BuildGameArguments("/sandbox/Game", 1, plain).size() == 3);
  for (const char* host : {"--game", "--module", "--game=/outside", "--module=bad"}) {
    const char* bad[] = {"App", host, "/outside"};
    bool rejected = false;
    try { BuildGameArguments("/sandbox/Game", 3, bad); }
    catch (const std::invalid_argument&) { rejected = true; }
    assert(rejected);
  }
  const char* nullArg[] = {"App", nullptr};
  bool rejected = false;
  try { BuildGameArguments("/sandbox/Game", 2, nullArg); }
  catch (const std::invalid_argument&) { rejected = true; }
  assert(rejected);
}
