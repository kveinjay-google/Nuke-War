#pragma once
namespace refrozen::ios {
// Manifest shape is part of the compiled-input contract, not supplied paths.
inline constexpr const char* kRequiredGameInputs[]={
  "war3.exe","game.dll","Storm.dll","Mss32.dll","msvcr80.dll","ijl15.dll",
  "redist/miles/Mp3dec.asi","redist/miles/Mssfast.m3d","redist/miles/Msseax2.m3d",
  "redist/miles/Mssdolby.m3d","redist/miles/Reverb3.flt",
  "war3.mpq","War3x.mpq","War3xLocal.mpq","War3Patch.mpq"
};
}
