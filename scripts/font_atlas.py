#!/usr/bin/env python3
"""Repair classic ARGB glyph-cache recycling in private generated build copies.

Only the pinned glyph-relocation and ARGB cell-write sites are adapted. Reject
changed baselines rather than silently patching a different engine function.
Original PE files, glyph rasters and generated input files stay unchanged.
"""
from pathlib import Path
import argparse

RELOCATE = '''  { // 6F7BB9EE mov dword ptr [ecx+0x58], 0x01
    const uint32_t m0 = uint32_t(ecx + 0x58u);
    Wr<uint32_t>(B, m0, uint32_t(0x1u));
  }'''
REARM = '''
  // The ARGB writer consumes +24, independently of the other uploader's +58.
  // A cached raster needs uploading again whenever its atlas span changes.
  Wr<uint32_t>(B, ecx + 0x24u, 1u);'''
CELL = '''  { // 6F7C1D83 lea esi, [esi+eax*4]
    const uint32_t m1 = uint32_t(esi + eax * 4u);
    esi = uint32_t(uint32_t(esi + eax * 4u));
  }'''
CLEAR = '''
  // Clear the complete reserved cell before the original nonzero-only writer.
  // Include transparent pixels and top/bottom/shadow padding, but no neighbours.
  {
    const uint32_t cellHeight = Rd<uint32_t>(B, esp + 0x38u);
    const uint32_t cellWidth = Rd<uint32_t>(B, edi + 0x30u);
    for (uint32_t row = 0; row < cellHeight; ++row)
      std::memset(B + uint32_t(esi + row * 0x400u), 0, size_t(cellWidth) * 4u);
  }'''


def transform(source, module):
    if module == '174':
        old, extra = RELOCATE, REARM
    elif module == '175':
        old, extra = CELL, CLEAR
    else:
        raise ValueError('font atlas module must be 174 or 175')
    if source.count(old) != 1 or extra in source:
        raise ValueError('font atlas baseline mismatch: expected exactly one unpatched ' + module)
    return source.replace(old, old + extra, 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('module', choices=('174', '175'))
    parser.add_argument('source', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    result = transform(args.source.read_text(), args.module)
    if args.source.resolve() == args.destination.resolve():
        parser.error('destination must be a separate build copy')
    args.destination.parent.mkdir(parents=True, exist_ok=True)
    args.destination.write_text(result)


if __name__ == '__main__':
    main()
