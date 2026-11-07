"""Exact defined guest entry symbols in Apple's Mach-O nm output."""
import re


def linked_guest_entry_symbols(nm_output: str) -> list[str]:
    # LLVM may outline f_VA(...).cold.N fragments. They are implementation
    # details of the entry, not additional entries in the generated table.
    return re.findall(
        r'^\s*[0-9A-Fa-f]+\s+[Tt]\s+'
        r'(__ZN6recomp3gen10f_[0-9A-Fa-f]{8}ERNS_3CtxE)\s*$',
        nm_output, re.M)
