#pragma once
#include <stdexcept>
#include <string>
#include <string_view>
#include <vector>

namespace refrozen::ios {
// src/main.cpp joins argv entries verbatim into the guest Windows command
// line. Quote each guest value here so spaces, quotes and empty values survive.
inline std::string QuoteGuestArgument(std::string_view value) {
  if (!value.empty() && value.find_first_of(" \t\n\v\"") == std::string_view::npos)
    return std::string(value);
  std::string result = "\"";
  size_t slashes = 0;
  for (char ch : value) {
    if (ch == '\\') { ++slashes; continue; }
    if (ch == '"') {
      result.append(2 * slashes + 1, '\\');
    } else {
      result.append(slashes, '\\');
    }
    slashes = 0;
    result += ch;
  }
  result.append(2 * slashes, '\\');
  result += '"';
  return result;
}

inline std::vector<std::string> BuildGameArguments(const char* sandbox,
                                                  int argc, const char* const* argv) {
  if (!sandbox || !*sandbox || argc < 1 || !argv)
    throw std::invalid_argument("invalid iOS launch arguments");
  std::vector<std::string> result{"refrozen", "--game", sandbox};
  for (int i = 1; i < argc; ++i) {
    if (!argv[i]) throw std::invalid_argument("null guest argument");
    const std::string_view value(argv[i]);
    // devicectl preserves its leading option delimiter in application argv.
    // It belongs to the host launcher, not the original Windows command line.
    if (i == 1 && value == "--") continue;
    if (value == "--game" || value.starts_with("--game=") ||
        value == "--module" || value.starts_with("--module="))
      throw std::invalid_argument("host --game/--module options are forbidden on iOS");
    result.push_back(QuoteGuestArgument(value));
  }
  return result;
}
}  // namespace refrozen::ios
