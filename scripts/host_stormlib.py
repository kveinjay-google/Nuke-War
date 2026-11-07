"""Locate a host StormLib without confusing the iPhoneOS dependency prefix."""
from pathlib import Path


def stormlib_path(root, homebrew='/opt/homebrew/opt/stormlib/lib/libstorm.dylib'):
    root = Path(root)
    candidates = (root/'lib/libstorm.dylib',
                  root/'tools/macos-stormlib/lib/libstorm.dylib', Path(homebrew))
    for path in candidates:
        if path.is_file():
            return str(path)
    raise FileNotFoundError('Host StormLib missing; checked: ' +
                            ', '.join(str(path) for path in candidates))
