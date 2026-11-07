#pragma once
#include <algorithm>
#include <cerrno>
#include <cstdio>
#include <filesystem>
#include <string>
#include <fcntl.h>
#include <sys/stat.h>
#include <unistd.h>

namespace refrozen::ios {
inline bool WriteDiagnosticBytes(int fd, const char* bytes, size_t size) {
  while (size) {
    const auto written = write(fd, bytes, size);
    if (written < 0 && errno == EINTR) continue;
    if (written <= 0) return false;
    bytes += written;
    size -= size_t(written);
  }
  return true;
}

// Owns only part0..2 in an application-private session directory. The caller
// serializes rotation/export. dup2 keeps both stdio and signal-safe write(2)
// on the same log without replacing the runtime's fault handlers.
class DiagnosticLogStore {
 public:
  bool start(const std::filesystem::path& directory, size_t limit, int target) {
    if (!limit || target < 0) return false;
    directory_ = directory;
    limit_ = limit;
    target_ = target;
    for (unsigned part = 0; part < 3; ++part) {
      int fd = openPart(part);
      if (fd < 0) return false;
      close(fd);
    }
    sequence_ = 0;
    return redirect(0);
  }
  bool rotate() {
    struct stat st{};
    if (target_ < 0 || fstat(target_, &st) || st.st_size < 0 ||
        uint64_t(st.st_size) < limit_) return false;
    // part0 retains initialization, the other two retain the latest output.
    const auto next = sequence_ + 1;
    if (!redirect(1 + unsigned((next - 1) % 2))) return false;
    sequence_ = next;
    const auto header = "\nNuke War log continuation sequence=" + std::to_string(sequence_) + "\n";
    return WriteDiagnosticBytes(target_, header.data(), header.size());
  }
 private:
  int openPart(unsigned part) {
    const auto path = directory_ / ("part" + std::to_string(part) + ".log");
    // Check before truncation, so an unexpected symlink/device is untouched.
    int fd = open(path.c_str(), O_WRONLY | O_CREAT | O_NOFOLLOW | O_NONBLOCK | O_CLOEXEC, 0600);
    if (fd < 0) return -1;
    struct stat st{};
    if (fstat(fd, &st) || !S_ISREG(st.st_mode) || ftruncate(fd, 0)) {
      close(fd);
      return -1;
    }
    return fd;
  }
  bool redirect(unsigned part) {
    int fd = openPart(part);
    if (fd < 0) return false;
    const bool ok = dup2(fd, target_) >= 0;
    if (fd != target_) close(fd);
    return ok;
  }
  std::filesystem::path directory_;
  uint64_t sequence_ = 0;
  size_t limit_ = 0;
  int target_ = -1;
};

// Stream a fixed allowlisted file into an export. Avoid loading old multi-GB
// traces into memory. Explicit markers distinguish missing/truncated evidence.
inline bool AppendDiagnosticFile(int output, const std::filesystem::path& path, size_t limit) {
  auto header = "\n--- " + path.filename().string() + " ---\n";
  if (!WriteDiagnosticBytes(output, header.data(), header.size())) return false;
  int fd = open(path.c_str(), O_RDONLY | O_NOFOLLOW | O_NONBLOCK | O_CLOEXEC);
  struct stat st{};
  if (fd < 0 || fstat(fd, &st) || !S_ISREG(st.st_mode) || st.st_size < 0) {
    if (fd >= 0) close(fd);
    const std::string message = "[missing, unreadable or unsafe file]\n";
    return WriteDiagnosticBytes(output, message.data(), message.size());
  }
  const auto count = std::min<uint64_t>(uint64_t(st.st_size), limit);
  const auto omitted = uint64_t(st.st_size) - count;
  if (omitted) {
    const auto message = "[" + std::to_string(omitted) + " earlier bytes omitted]\n";
    if (!WriteDiagnosticBytes(output, message.data(), message.size())) { close(fd); return false; }
  }
  bool ok = lseek(fd, off_t(omitted), SEEK_SET) >= 0;
  uint64_t remaining = count;
  char buffer[16384];
  while (ok && remaining) {
    const auto got = read(fd, buffer, std::min<uint64_t>(remaining, sizeof(buffer)));
    if (got < 0 && errno == EINTR) continue;
    if (got <= 0) { ok = false; break; }
    ok = WriteDiagnosticBytes(output, buffer, size_t(got));
    remaining -= size_t(got);
  }
  close(fd);
  return ok;
}
}
