#!/usr/bin/env python3
"""Bounded classic map-reader adaptation; never modify the owner's PE or map."""
import pathlib
import sys

ORIGINAL = '''  { // 6F6577E3 cmp eax, 0x800000
    (void)Sub<4>(F, eax, 0x800000u);
  }'''
REPLACEMENT = '''  { // 6F6577E3 cmp eax, 0x800000 (Nuke War: 64 MiB map reader)
    (void)Sub<4>(F, eax, 0x4000000u);
  }'''


def transform(source):
    if source.count(ORIGINAL) != 1:
        raise ValueError('map-reader baseline mismatch: expected one 6F6577E3 size guard')
    return source.replace(ORIGINAL, REPLACEMENT)


if __name__ == '__main__':
    source, destination = map(pathlib.Path, sys.argv[1:])
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(transform(source.read_text()))
