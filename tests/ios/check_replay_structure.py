#!/usr/bin/env python3
"""Bounded offline TFT replay inspection; does not determine match outcome.

Version-1 header: magic[28], header/file/version/raw/block uint32 fields,
product[4], game-version uint32, build/flags uint16, duration/checksum uint32.
Each block has compressed/raw uint16 lengths and a uint32 checksum. TFT emits
independently decodable zlib fragments without a final trailer, and may pad
the last decoded block. Checksums and action records are not validated here.
"""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import zlib

MAX_FILE = 64 * 1024 * 1024
MAX_RAW = 64 * 1024 * 1024


def inspect(data):
    if not 68 <= len(data) <= MAX_FILE:
        raise ValueError('replay file length outside inspection bounds')
    if data[:28] != b'Warcraft III recorded game\x1a\x00':
        raise ValueError('replay magic mismatch')
    header, size, version, raw, count = struct.unpack_from('<5I', data, 28)
    if header != 68 or size != len(data) or version != 1:
        raise ValueError('unsupported header or file size mismatch')
    if not 0 < raw <= MAX_RAW or not 0 < count <= 8192 or count > (size - header) // 9:
        raise ValueError('replay raw size or block count outside bounds')
    product, game_version, build, flags, duration, _ = struct.unpack_from('<4sIHHII', data, 48)
    if product != b'PX3W':
        raise ValueError('only TFT replay product supported')
    position, decoded_total, final_size = header, 0, 0
    for _ in range(count):
        if position + 8 > len(data):
            raise ValueError('truncated replay block header')
        compressed, decoded, _ = struct.unpack_from('<HHI', data, position)
        position += 8
        if not compressed or not decoded or position + compressed > len(data):
            raise ValueError('invalid replay block lengths')
        if decoded_total + decoded > MAX_RAW:
            raise ValueError('decoded replay exceeds inspection bound')
        decoder = zlib.decompressobj()
        try:
            output = decoder.decompress(data[position:position + compressed], decoded + 1)
        except zlib.error as error:
            raise ValueError('invalid replay deflate fragment') from error
        if len(output) != decoded or decoder.unconsumed_tail or decoder.unused_data:
            raise ValueError('decoded replay block length mismatch')
        decoded_total += decoded
        final_size = decoded
        position += compressed
    if position != len(data) or not 0 <= decoded_total - raw < final_size:
        raise ValueError('trailing bytes or decoded/header length mismatch')
    return {'structural_fragments_verified': True, 'sha256': hashlib.sha256(data).hexdigest(),
            'file_bytes': len(data), 'blocks': count, 'declared_raw_bytes': raw,
            'decoded_bytes': decoded_total, 'version': game_version, 'build': build,
            'flags': flags, 'duration_ms': duration, 'checksums_verified': False,
            'gameplay_outcome_verified': False, 'physical_acceptance': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('replay', type=Path)
    args = parser.parse_args()
    # Read at most the bound plus a sentinel even if the file grows after stat.
    with args.replay.open('rb') as stream:
        result = inspect(stream.read(MAX_FILE + 1))
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
