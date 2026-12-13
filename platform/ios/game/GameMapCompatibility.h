#pragma once

#include <StormLib.h>
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <functional>

namespace refrozen::ios {
enum class MapIssue { None, Envelope, NewMapInfo, NewTerrain, LuaOnly, Staging, Cancelled };

namespace game_maps_detail {
inline uint32_t MapU32(const unsigned char* bytes) {
  return uint32_t(bytes[0]) | uint32_t(bytes[1]) << 8 |
         uint32_t(bytes[2]) << 16 | uint32_t(bytes[3]) << 24;
}

inline MapIssue InspectClassicArchive(const std::filesystem::path& path,
                                     const std::array<unsigned char, 32>& header,
                                     uint64_t preamble) {
  const uint32_t size = MapU32(header.data() + 8);
  const uint32_t hashOffset = MapU32(header.data() + 16);
  const uint32_t blockOffset = MapU32(header.data() + 20);
  const uint32_t hashCount = MapU32(header.data() + 24);
  const uint32_t blockCount = MapU32(header.data() + 28);
  // Protected or unusual maps can still work in the game. Only open classic
  // tables with bounded allocation requirements in the launcher.
  if (header[14] == 0 || header[14] > 7 || header[15] || !hashCount || hashCount > 65536 ||
      (hashCount & (hashCount - 1)) || blockCount > 65536 ||
      hashOffset > size || blockOffset > size ||
      uint64_t(hashCount) * 16 > size - hashOffset ||
      uint64_t(blockCount) * 16 > size - blockOffset)
    return MapIssue::None;

  struct Archive {
    HANDLE handle = nullptr;
    ~Archive() { if (handle) SFileCloseArchive(handle); }
  } archive;
  DWORD flags = MPQ_OPEN_READ_ONLY | MPQ_OPEN_NO_LISTFILE |
                MPQ_OPEN_NO_ATTRIBUTES | MPQ_OPEN_FORCE_MPQ_V1;
  if (!preamble) flags |= MPQ_OPEN_NO_HEADER_SEARCH;
  if (!SFileOpenArchive(path.c_str(), 0, flags, &archive.handle))
    return MapIssue::None;

  ULONGLONG headerOffset = 0;
  if (!SFileGetFileInfo(archive.handle, SFileMpqHeaderOffset, &headerOffset,
                        sizeof(headerOffset), nullptr) || headerOffset != preamble)
    return MapIssue::None;

  auto readPrefix = [&](const char* name, unsigned char* bytes, DWORD length) {
    struct Member {
      HANDLE handle = nullptr;
      ~Member() { if (handle) SFileCloseFile(handle); }
    } member;
    if (!SFileOpenFileEx(archive.handle, name, SFILE_OPEN_FROM_MPQ, &member.handle))
      return false;

    DWORD decodedSize = 0, storedSize = 0, memberFlags = 0;
    ULONGLONG offset = 0;
    auto info = [&](SFileInfoClass key, auto& value) {
      return SFileGetFileInfo(member.handle, key, &value, sizeof(value), nullptr);
    };
    constexpr DWORD metadataLimit = 1024 * 1024;
    if (!info(SFileInfoFileSize, decodedSize) || !info(SFileInfoCompressedSize, storedSize) ||
        !info(SFileInfoFlags, memberFlags) || !info(SFileInfoByteOffset, offset) ||
        (memberFlags & (MPQ_FILE_PATCH_FILE | MPQ_FILE_DELETE_MARKER)) ||
        decodedSize < length || decodedSize > metadataLimit ||
        !storedSize || storedSize > metadataLimit ||
        offset < 32 || offset > size || storedSize > size - offset ||
        (!(memberFlags & MPQ_FILE_COMPRESS_MASK) && decodedSize != storedSize))
      return false;
    DWORD count = 0;
    return SFileReadFile(member.handle, bytes, length, &count, nullptr) && count == length;
  };
  auto has = [&](const char* name) { return SFileHasFile(archive.handle, name); };
  if ((has("war3map.lua") || has("Scripts\\war3map.lua")) &&
      !has("war3map.j") && !has("Scripts\\war3map.j"))
    return MapIssue::LuaOnly;

  std::array<unsigned char, 8> prefix{};
  if (readPrefix("war3map.w3i", prefix.data(), 4)) {
    // Documented W3I layouts introduced in patches 1.31 and later.
    const auto version = MapU32(prefix.data());
    if (version == 28 || version == 31 || version == 32 || version == 33 || version == 39) return MapIssue::NewMapInfo;
  }
  if (readPrefix("war3map.w3e", prefix.data(), 8) &&
      std::memcmp(prefix.data(), "W3E!", 4) == 0) {
    // W3E v12 was introduced in patch 2.0.3.
    if (MapU32(prefix.data() + 4) == 12) return MapIssue::NewTerrain;
  }
  return MapIssue::None;
}

inline MapIssue ProcessStandaloneMap(const std::filesystem::path& path,
                                    const std::filesystem::path& scratch,
                                    const std::function<bool()>& keepGoing,
                                    bool& normalized) {
  std::ifstream in(path, std::ios::binary | std::ios::ate);
  const auto end = in.tellg();
  if (end < 32) return MapIssue::Envelope;
  const uint64_t length = static_cast<uint64_t>(end);
  std::array<unsigned char, 32> header{};
  auto readAt = [&](uint64_t offset, auto& buffer) {
    in.seekg(static_cast<std::streamoff>(offset));
    return bool(in.read(reinterpret_cast<char*>(buffer.data()), buffer.size()));
  };
  if (!readAt(0, header)) return MapIssue::Envelope;
  const uint64_t preamble = std::memcmp(header.data(), "HM3W", 4) == 0 ? 512 : 0;
  if (preamble && !readAt(preamble, header)) return MapIssue::Envelope;

  uint64_t offset = preamble;
  const bool wrapped = std::memcmp(header.data(), "MPQ\x1b", 4) == 0;
  if (wrapped) {
    const uint32_t size = MapU32(header.data() + 4);
    const uint32_t displacement = MapU32(header.data() + 8);
    const uint32_t userHeader = MapU32(header.data() + 12);
    // Only remove a padding-only wrapper. The original archive, including
    // its map preamble, must account for every byte of the resulting file.
    if (userHeader != 16 || size < userHeader || size > displacement ||
        displacement < 512 || displacement % 512 || displacement > 1024 * 1024 ||
        displacement > length - preamble - header.size())
      return MapIssue::Envelope;
    offset += displacement;
    in.seekg(static_cast<std::streamoff>(preamble + userHeader));
    std::array<char, 4096> padding{};
    for (uint64_t remaining = displacement - userHeader; remaining;) {
      if (!keepGoing()) return MapIssue::Cancelled;
      const auto count = std::min<uint64_t>(remaining, padding.size());
      if (!in.read(padding.data(), count) ||
          std::any_of(padding.begin(), padding.begin() + count, [](char c) { return c != 0; }))
        return MapIssue::Envelope;
      remaining -= count;
    }
    if (!readAt(offset, header)) return MapIssue::Envelope;
  }

  const uint32_t headerSize = MapU32(header.data() + 4);
  const uint32_t archiveSize = MapU32(header.data() + 8);
  const bool classic = header[12] == 0 && header[13] == 0 && headerSize == 32;
  if (std::memcmp(header.data(), "MPQ\x1a", 4) != 0 || headerSize < 32 ||
      archiveSize < headerSize || archiveSize > length - offset)
    return MapIssue::Envelope;
  if (wrapped) {
    if (!classic || archiveSize != length - offset) return MapIssue::Envelope;
    std::ofstream out(scratch, std::ios::binary | std::ios::trunc);
    if (!out) return MapIssue::Staging;
    std::array<char, 65536> buffer;
    if (preamble) {
      in.seekg(0);
      if (!in.read(buffer.data(), preamble) || !out.write(buffer.data(), preamble))
        return MapIssue::Staging;
    }
    in.seekg(static_cast<std::streamoff>(offset));
    for (uint64_t remaining = archiveSize; remaining;) {
      if (!keepGoing()) return MapIssue::Cancelled;
      const auto count = std::min<uint64_t>(remaining, buffer.size());
      if (!in.read(buffer.data(), count) || !out.write(buffer.data(), count))
        return MapIssue::Staging;
      remaining -= count;
    }
    out.close();
    if (!out) return MapIssue::Staging;
    in.close();
    std::filesystem::rename(scratch, path);
    normalized = true;
  }
  return classic ? InspectClassicArchive(path, header, preamble) : MapIssue::None;
}
}
}
