# reFrozen — Test coverage and mutation record

Required before any milestone sign-off from M3 on (AGENTS.md, "Mutation gate"). Each test's
expected values are derived independently of our code; each behaviour a milestone adds or
changes has mutants in `tests/mutants.py`, planted by `tests/mutate.py` in a scratch copy of the
sources (`build/mutate/`, never the real tree) after a passing baseline. A mutant counts as caught
only when the test fails on the check named for it; build failures and mutants that do not apply
are INVALID, never kills; a surviving mutant is either fixed by a better test or documented as
equivalent with the reason it cannot change behaviour.

  /opt/homebrew/bin/python3 -I tests/mutate.py [--milestone M3] [--tsv out.tsv]

## Tests and where their expected values come from

| Test | Covers | Checks | Expected values from |
|---|---|---|---|
| `tests/test_lifter_patches.py` | x86recomp lifter patches 0002–0006, 0010, 0011: relocated-pointer discovery, MMX/SSE/SSE2 forms, code sections, jump tables (incl. `mov reg,[t+i*4]; jmp reg` with a `.data` table), stored addresses in every data section, PUSH/POP slot sizes (segment registers, 66h forms) | 122 | Intel SDM lane definitions, worked by hand in the comments; the 53 packed-integer cases of 0010 also agree 53/53 with real x86-64 execution under Rosetta 2 (a one-off development check, not a test dependency) |
| `tests/test_loader.py` | patches 0007–0009, 0012: name/ordinal binding, DllMain order dependencies-first, static loads pinned, DllMain `lpReserved` non-NULL for static and NULL for dynamic loads, strict stubs, indirect-branch diagnostics, kernel32 functions of 0008, GetDiskFreeSpaceA, imm32, stack balance; an execute fault through the guest SEH chain (search pass, then unwind) and the loader's frame around DllMain (detach caught, FreeLibrary TRUE; attach a strict stop) | 23 (one of them 14 results, one 24) | MSDN (DllMain, the functions' documented results, EXCEPTION_ACCESS_VIOLATION's information), Wine's conformance tests (GetDiskFreeSpace), Wine's loader (`MODULE_InitDLL` catches entry-point exceptions), ReactOS imm32 |
| `tests/test_win32.py` | patches 0009, 0012, 0013, 0015 (follow file: appended lines, relative times, partial lines), 0017/0019 (mode X: an unhandled guest fault's report and FATAL_DUMP: plain, dereferenced and unreadable addresses, "-", "*" before "+", sums of expressions, 32-bit wrapping, numbers over 32 bits, signs, products by non-constants, trailing text and unclosed reads refused, 8 nested reads allowed and a 9th refused, reads side by side, the 0x1000-byte bound), 0018 (stall recorder, modes S/T: frames of known make-up — Sleep(160) waits, phases start-up/interactive/loading, file reads and bytes, a texture upload, a guest loop, the sampler's guest function, STALL_MAX, pure getters counted not timed, the recorder's own time never a stall, the first frame timed from start, the cost per import call): REG_DWORD seeding, GetProfileStringA, system language, named events/mutexes and type mismatch, I/O completion ports incl. a woken worker thread, TryEnterCriticalSection across threads, waveOutOpen without a device, EnumDisplayDevicesA, ChangeDisplaySettingsExA, window size-message sequences, glTexGeni, wglSwapLayerBuffers; painting (update regions, WM_PAINT synthesis order and validation, UpdateWindow, BeginPaint's PAINTSTRUCT and WM_ERASEBKGND, show/resize invalidation, DefWindowProc); minimize/restore by ShowWindow and system commands; M5: wsock32's Winsock 1.1 functions by ordinal, wave output (caps, format queries, CALLBACK_FUNCTION device, WOM_* order and thread, header flags, reset, close), overlapped file I/O through a completion port, fullscreen and pointer mapping (mode F: a maximized popup on a simulated 1000x500-point screen, Ctrl+Cmd+F twice, four clicks mapped to the client); nine stops for unimplemented forms (incl. GDI drawing) | 273 | MSDN; for 0018 the program's own make-up (Sleep's documented minimum, a GetTickCount-timed guest loop, its own read sizes); Wine's `user32/tests/msg.c` sequences (verified there on Windows); Wine's winmm/display tests; the GL 1.1 specification |
| `tests/test_gl_context.py` | patches 0012, 0013 via x86recomp's `gl_fog_test`, `gl_texture_test` and `fit_map_test`: the fog factor the device gets from glFog (linear/exp/exp2, translated and rotated eye space, off axis, colour, disabled); texel precision of RGBA4/RGB5_A1/RGB4/RGB5 and TexSubImage2D; presentation geometry (FitRect: pillar/letterbox, never stretched, rounding) and pointer mapping into the frame (FramePoint, clamped over the bars) | 54 (29 + 8 + 17) | GL 1.5 §3.10 (fog coordinate = eye distance, \|z_e\| allowed) and D3D9's vertex-fog rules for the device; GL's float-to-fixed conversion, worked by hand; the fit geometry worked by hand in the test's comments |
| `tests/test_font_keydata.py` | the installed key files' cipher, the installer's key step | 23 | MSVC `rand()` and IDEA published vectors, IDEA multiplication by definition, SDM shift semantics; the official installer's output (Wine oracle, test keys of the player's readme): decodes with valid checksums, holds exactly those keys, re-encodes byte for byte (key material compared, never printed) |
| `tests/test_jumptable_corrections.py` | lift-input correction of over-read jump tables | 5 | the script's documented contract |
| `tests/test_build_flags.py` | patches 0014, 0018, 0020: hot host paths (Dispatch, the stall recorder, the import path, GPU device, pixel formats, GL context, x87/SSE, mixer) optimised in a Debug configure | 12 | the measured profile of the AI map's load (FEASIBILITY §13) |
| `tests/test_m6_observe.py` | M6 observation tooling: scoreboard detection on OCR text, camera-box detection, the observer's decisions (verify, one retry, never blind, reopen, recentre), relative cursor paths, no hero orders in the match script | 66 | OCR text of real expanded/collapsed boards (run 1 m0125/m0126, probe m0005), positions measured on 800x600 frames, synthetic BMPs with boxes at known places |
| `tests/test_m6_watchdog.py` | M6 acceptance's watchdog rule (`scripts/m6_watchdog.py`): one map-loading frame of at most 10 s between the start and loaded shots allowed; reports in menus or the match, repeated reports, crashes, missing or duplicated phase shots, unverified or over-10-s loads rejected; the match script's start shot right after Start Game and before the first key | 24 | the user's approved policy (2026-10-26); log lines in the runtime's formats from real launches |
| `tests/test_builder_poc.py` | the experimental first-run builder (`scripts/poc/`) and the launcher's module checks (`src/main.cpp`, `REFROZEN_DYNAMIC_MODULE`): no Command Line Tools, a missing installed file, low disk, a compile failure, a cancel (workers stopped before it reports), each leaving nothing partial and the previous module; the launcher refusing a module from another build, a missing one and a swapped library | 8 | the builder's documented exit codes and install rule |
| `tests/test_first_run_setup.py` | the first-run setup (`app/setup`) through its command-line mode: CD-key and owner rules, input verification by SHA-256 (swapped installers named, a same-size fake tome refused), the status transitions, the map checks (header, extension, 8 MB), install refusing bad keys before writing anything, a cancel that stops the installer at once and leaves nothing, a full install byte-identical to the reference install with no CD key in its output or logs | 39 | `scripts/native_install.py`'s key and owner rules; the verified installers' hashes; the reference install |
| `tests/test_guest_alloc.py` | patch 0021: the runtime's VirtualAlloc reservations (GuestAllocator) against its earlier implementation kept verbatim in x86recomp's `tests/guest_alloc_test.cpp`: random sequences of lowest-free, top-down and at-address reservations, releases and permanent reservations (also overlapping, below lo, ending at 4 GiB, a 64 MiB arena that runs out); every address, Find and FreeGap identical | 6 | the earlier implementation (differential) |
| `tests/test_run_on_stack.py` | patch 0022: the main guest stack (RunOnStack) ends in a zeroed frame record inside the stack, so a stack walk there (backtrace(), which Metal calls when the game creates its device) ends inside it: x86recomp's `tests/run_on_stack_test.cpp` walks a switched stack filled with stale frame pointers, with the page above it unmapped | 2 | AAPCS64 and the x86-64 ABI: the frame-pointer chain ends with a null frame pointer |
| `tests/test_bnupdate_patch.py` | the 1.26a patcher (M0) | – | M0 |
| `ctest` (x86recomp) | upstream's tests (x87, SSE, atomics, Miles DSP, GL draw path, pacing, …) M4's `gl_fog`, `gl_texture` and M5's `fit_map` | 19 | upstream (`pacing` is a known timing flake on this Mac, FEASIBILITY §7) |

M1's 15 lifter mutations (patches 0001–0005) were run by hand before the gate existed and only
their counts were recorded (FEASIBILITY §7); they are not in the registry.

## Mutants (last full run: all milestones)

239 mutants: 1 EQUIVALENT, 238 KILLED. VirtualAlloc hole index (patch 0021) 2026-10-27 on m1-air: M6-V1–M6-V5 KILLED. Setup progress 2026-10-27 on m1-air: R-P1–R-P8 KILLED. Installer progress light and Show/Hide Details 2026-10-27 on m1-air: R-U1–R-U4 KILLED. Progress bar refinements (full-track light, navy-to-ice fill, glowing edge) 2026-10-27 on m1-air: R-V1–R-V8 KILLED; R-U1–R-U3 retired with the rule they guarded. Launch stack end frame (patch 0022) 2026-10-27 on m1-air: R-K1, R-K2 KILLED (R-K2 first SURVIVED: the test stack held a byte pattern, which the stack walk rejects without reading further; it now holds stale frame pointers, as a reused stack would). Builder in a folder with a space: R-B7 KILLED. Mini Launcher map import: R-S11, R-S12 KILLED (with R-S8, R-S9 re-run: KILLED). First-run setup 2026-10-27 on m1-air: R-S1–R-S10 KILLED (R-S10 first SURVIVED: a cancel that does not stop the installer still left nothing, only later; the test now requires the setup to exit within 3 s of the cancel). Builder (experimental) 2026-10-26 on m1-air: R-B1–R-B6, R-L1, R-L2 KILLED (R-B5 first SURVIVED: the cancel check waited 3 s, long enough for orphaned compilers to fail by themselves; it now checks at exit, and the builder waits for its workers). Loading watchdog rule 2026-10-26 on m1-air: M6-W1–M6-W12 KILLED, and every mutant of `m6_accept.sh` and `m6_observe.py` re-run: 13 KILLED. Import path at -O2 (patch 0020) 2026-10-26 on m1-air: M6-B1–M6-B6 KILLED, and the 17 mutants in the three files it recompiles (hle/hle.cpp, hle/kernel32.cpp, process.cpp) re-run: 17 KILLED. Full gate on m1-air (Apple M1) 2026-10-26: 186 run (all but 0019's), 185 KILLED, 1 EQUIVALENT (M6-B1 first INVALID, see below, then KILLED). FATAL_DUMP arithmetic (patch 0019) mutants M6-D1–M6-D12 run with M6-R1–M6-R4 and M6-S1–M6-S17: 33 KILLED. Stall recorder (patch 0018) mutants M6-S1–M6-S17 run alone 2026-10-26: 17 KILLED. Full gate 2026-10-25 (`build/mutate-m6.tsv`): 163 run, 161 KILLED, 1 EQUIVALENT, 1 INVALID (M6-O1: its anchor changed with the AI-board rule); M6-O1 re-expressed and M6-O9/M6-O10 added, then run alone: KILLED (M6-O10 first SURVIVED: the test's white mark had fewer pixels than the box outline; a heavier, non-box-shaped mark was added).

| Id | Area | Fault planted | File | Test | Expected failure | Result |
|---|---|---|---|---|---|---|
| M2-L1 | module loading | ordinal imports bound by name only | `x86recomp/src/runtime/process.cpp` | test_loader.py | DllMain order, ordinal + name binding | KILLED |
| M2-L2 | module loading | DllMain runs before the DLL's dependencies are loaded | `x86recomp/src/runtime/hle/kernel32.cpp` | test_loader.py | DllMain order, ordinal + name binding | KILLED |
| M2-L3 | module loading | static imports are not pinned (FreeLibrary unloads them) | `x86recomp/src/runtime/hle/kernel32.cpp` | test_loader.py | DllMain order, ordinal + name binding | KILLED |
| M2-L4 | error handling | an import with no handler returns 0 instead of stopping | `x86recomp/src/runtime/hle/hle.cpp` | test_loader.py | no-handler import diagnostic | KILLED |
| M2-L5 | module loading | static imports not initialised before the EXE entry | `x86recomp/src/runtime/process.cpp` | test_loader.py | DllMain order, ordinal + name binding | KILLED |
| M2-L6 | module loading | modules mapped as they are registered (an early importer binds to HLE stubs) | `x86recomp/src/runtime/process.cpp` | test_loader.py | importer mapped before its import is refused | KILLED |
| M2-L7 | error handling | indirect-branch diagnostic loses its wording | `x86recomp/src/runtime/dispatch.cpp` | test_loader.py | branch into a function diagnostic | KILLED |
| M2-K1 | synchronization | InterlockedCompareExchange returns the new value, not the initial one | `x86recomp/src/runtime/hle/kernel32.cpp` | test_loader.py | patch 0008 kernel32 results | KILLED |
| M2-K2 | Win32 API | SetCurrentDirectoryA accepts a file | `x86recomp/src/runtime/hle/kernel32_file.cpp` | test_loader.py | patch 0008 kernel32 results | KILLED |
| M2-K3 | Win32 API | DisableThreadLibraryCalls accepts any handle | `x86recomp/src/runtime/hle/kernel32.cpp` | test_loader.py | patch 0008 kernel32 results | KILLED |
| M3-F1 | game initialization | SHA rotations use a logical shift | `scripts/font_keydata.py` | test_font_keydata.py | rotations use an arithmetic shift | KILLED |
| M3-F2 | game initialization | SHA-1 message schedule (rol 1) instead of SHA-0's | `scripts/font_keydata.py` | test_font_keydata.py | RoC key file decodes | KILLED |
| M3-F3 | memory operations | SHA words loaded big-endian | `scripts/font_keydata.py` | test_font_keydata.py | RoC key file decodes | KILLED |
| M3-F4 | game initialization | wrong rand() multiplier | `scripts/font_keydata.py` | test_font_keydata.py | MSVC rand after srand(1) | KILLED |
| M3-F5 | game initialization | decoder subtracts the SHA bytes in forward order | `scripts/font_keydata.py` | test_font_keydata.py | RoC key file decodes | KILLED |
| M3-F6 | game initialization | encoder adds the SHA bytes in forward order | `scripts/font_keydata.py` | test_font_keydata.py | RoC key file re-encodes byte for byte | KILLED |
| M3-F7 | error handling | decoder skips the trailer checksum | `scripts/font_keydata.py` | test_font_keydata.py | bit flipped is rejected | KILLED |
| M3-F8 | game initialization | IDEA multiplication: 0 not taken as 65536 | `scripts/font_keydata.py` | test_font_keydata.py | IDEA multiplication modulo 65537 | KILLED |
| M3-F9 | game initialization | key string keeps zero rand() bytes | `scripts/font_keydata.py` | test_font_keydata.py | RoC key file decodes | EQUIVALENT |
| M3-F10 | game initialization | IDEA key expansion rotates by 8, not 25 | `scripts/font_keydata.py` | test_font_keydata.py | IDEA reference vector | KILLED |
| M3-F11 | game initialization | decoder uses the encryption subkeys | `scripts/font_keydata.py` | test_font_keydata.py | RoC key file decodes | KILLED |
| M3-F12 | game initialization | encoder writes the plaintext length off by one | `scripts/font_keydata.py` | test_font_keydata.py | RoC key file re-encodes byte for byte | KILLED |
| M3-F13 | game initialization | setup XORs the rand() bytes with the digest shifted by one | `scripts/font_keydata.py` | test_font_keydata.py | RoC key file decodes | KILLED |
| M3-K1 | Win32 API | GetDiskFreeSpaceA reports 4096-byte sectors | `x86recomp/src/runtime/hle/kernel32_file.cpp` | test_loader.py | M3 GetDiskFreeSpaceA results | KILLED |
| M3-K2 | Win32 API | GetDiskFreeSpaceA swaps free and total clusters | `x86recomp/src/runtime/hle/kernel32_file.cpp` | test_loader.py | M3 GetDiskFreeSpaceA results | KILLED |
| M3-K3 | error handling | GetDiskFreeSpaceA accepts any drive letter | `x86recomp/src/runtime/hle/kernel32_file.cpp` | test_loader.py | M3 GetDiskFreeSpaceA results | KILLED |
| M3-K4 | error handling | GetDiskFreeSpaceA fails without setting the last error | `x86recomp/src/runtime/hle/kernel32_file.cpp` | test_loader.py | M3 GetDiskFreeSpaceA results | KILLED |
| M3-K5 | Win32 API | the guest's C: root is not created at startup | `x86recomp/src/runtime/process.cpp` | test_loader.py | M3 GetDiskFreeSpaceA results | KILLED |
| M3-I1 | Win32 API | ImmAssociateContextEx reports success with IMM disabled | `x86recomp/src/runtime/hle/imm32.cpp` | test_loader.py | M3 imm32 results | KILLED |
| M3-I2 | Win32 API | ImmReleaseContext fails | `x86recomp/src/runtime/hle/imm32.cpp` | test_loader.py | M3 imm32 results | KILLED |
| M3-I3 | Win32 API | ImmGetContext returns a context | `x86recomp/src/runtime/hle/imm32.cpp` | test_loader.py | M3 imm32 results | KILLED |
| M3-I4 | memory operations | ImmGetConversionStatus writes its outputs | `x86recomp/src/runtime/hle/imm32.cpp` | test_loader.py | M3 imm32 results | KILLED |
| M3-I5 | Win32 API | ImmGetCompositionStringA pops the wrong argument count (stack imbalance) | `x86recomp/src/runtime/hle/imm32.cpp` | test_loader.py | M3 stack balanced | KILLED |
| M3-L1 | module loading | static imports attached with a NULL lpReserved (Storm then breaks every MPQ) | `x86recomp/src/runtime/hle/kernel32.cpp` | test_loader.py | DllMain order, ordinal + name binding | KILLED |
| M3-L2 | module loading | LoadLibrary treated as a static load (non-NULL lpReserved, pinned) | `x86recomp/src/runtime/hle/kernel32.cpp` | test_loader.py | DllMain order, ordinal + name binding | KILLED |
| M3-R1 | Win32 API | seeded DWORDs typed REG_BINARY | `x86recomp/src/runtime/hle/advapi32.cpp` | test_win32.py | reg: type REG_DWORD | KILLED |
| M3-R2 | memory operations | seeded DWORDs stored big-endian | `x86recomp/src/runtime/hle/advapi32.cpp` | test_win32.py | reg: the seeded value | KILLED |
| M3-P1 | Win32 API | GetProfileStringA keeps a value's quotes | `x86recomp/src/runtime/hle/kernel32_misc.cpp` | test_win32.py | profile: value found | KILLED |
| M3-P2 | Win32 API | GetProfileStringA compares key names case-sensitively | `x86recomp/src/runtime/hle/kernel32_misc.cpp` | test_win32.py | profile: value found | KILLED |
| M3-P3 | Win32 API | GetProfileStringA keeps the default's trailing blanks | `x86recomp/src/runtime/hle/kernel32_misc.cpp` | test_win32.py | profile: default, trailing blanks dropped | KILLED |
| M3-P4 | memory operations | GetProfileStringA fills the whole buffer (no room for the NUL) | `x86recomp/src/runtime/hle/kernel32_misc.cpp` | test_win32.py | profile: truncated to size - 1 | KILLED |
| M3-G1 | Win32 API | GetSystemDefaultLangID differs from the user default | `x86recomp/src/runtime/hle/kernel32.cpp` | test_win32.py | lang: GetSystemDefaultLangID is en-US | KILLED |
| M3-N1 | synchronization | OpenEventA looks for a mutex | `x86recomp/src/runtime/hle/kernel32_sync.cpp` | test_win32.py | named: OpenEventA finds it | KILLED |
| M3-N2 | error handling | opening another type's name reports ERROR_FILE_NOT_FOUND | `x86recomp/src/runtime/hle/kernel32_sync.cpp` | test_win32.py | named: type mismatch on open | KILLED |
| M3-N3 | synchronization | creating on another type's name hands back that object | `x86recomp/src/runtime/hle/kernel32_sync.cpp` | test_win32.py | named: CreateMutexA on an event's name | KILLED |
| M3-C1 | synchronization | GetQueuedCompletionStatus leaves *lpOverlapped on timeout | `x86recomp/src/runtime/hle/kernel32_sync.cpp` | test_win32.py | iocp: *lpOverlapped NULL on timeout | KILLED |
| M3-C2 | synchronization | completion packets dequeued last in, first out | `x86recomp/src/runtime/hle/kernel32_sync.cpp` | test_win32.py | iocp: FIFO bytes | KILLED |
| M3-C3 | threading | a post does not wake waiting threads | `x86recomp/src/runtime/hle/kernel32_sync.cpp` | test_win32.py | iocp: a post wakes a thread blocked | KILLED |
| M3-C4 | error handling | CreateIoCompletionPort(INVALID_HANDLE_VALUE, port) makes a new port | `x86recomp/src/runtime/hle/kernel32_sync.cpp` | test_win32.py | iocp: INVALID_HANDLE_VALUE with an existing port fails | KILLED |
| M3-C5 | error handling | associating a handle that is not a file silently succeeds | `x86recomp/src/runtime/hle/kernel32_file.cpp` | test_win32.py | stop 3 | KILLED |
| M3-W1 | Win32 API | waveOutOpen accepts a device that does not exist | `x86recomp/src/runtime/hle/winmm_wave.cpp` | test_win32.py | wave: device 1 is out of range | KILLED |
| M3-D1 | Win32 API | EnumDisplayDevicesA lists adapter 1 too | `x86recomp/src/runtime/hle/user32_window.cpp` | test_win32.py | display: no adapter 1 | KILLED |
| M3-D2 | Win32 API | the adapter is not flagged primary | `x86recomp/src/runtime/hle/user32_window.cpp` | test_win32.py | display: primary device | KILLED |
| M3-D3 | error handling | ChangeDisplaySettingsExA accepts any device name | `x86recomp/src/runtime/hle/user32_window.cpp` | test_win32.py | display: unknown device is DISP_CHANGE_BADPARAM | KILLED |
| M3-D4 | error handling | monitor enumeration silently reports no monitor | `x86recomp/src/runtime/hle/user32_window.cpp` | test_win32.py | stop 1 | KILLED |
| M3-S1 | Win32 API | popups get no size messages at creation | `x86recomp/src/runtime/hle/user32_window.cpp` | test_win32.py | W: popup: NCCREATE, CREATE, SIZE(RESTORED), MOVE | KILLED |
| M3-S2 | Win32 API | a popup's WM_MOVE comes before its WM_SIZE | `x86recomp/src/runtime/hle/user32_window.cpp` | test_win32.py | W: popup: NCCREATE, CREATE, SIZE(RESTORED), MOVE | KILLED |
| M3-S3 | Win32 API | maximizing at creation reports SIZE_RESTORED | `x86recomp/src/runtime/hle/user32_window.cpp` | test_win32.py | W: maximized popup: ... SIZE(RESTORED), MOVE, then MOVE, SIZE(MAXIMIZED) | KILLED |
| M3-S4 | memory operations | a maximized window one pixel narrower than the work area | `x86recomp/src/runtime/hle/user32_window.cpp` | test_win32.py | W: maximized popup: the maximized size | KILLED |
| M3-S5 | Win32 API | overlapped windows never get their deferred size messages | `x86recomp/src/runtime/hle/user32_window.cpp` | test_win32.py | W: overlapped: its first ShowWindow | KILLED |
| M3-S6 | error handling | WS_MINIMIZE at creation is ignored | `x86recomp/src/runtime/hle/user32_window.cpp` | test_win32.py | stop 5 | KILLED |
| M3-O1 | Win32 API | glTexGeni accepts SPHERE_MAP for R and Q | `x86recomp/src/runtime/gl/context.cpp` | test_win32.py | gl: SPHERE_MAP for R is INVALID_ENUM | KILLED |
| M3-O2 | error handling | glTexGeni allowed between glBegin and glEnd | `x86recomp/src/runtime/gl/context.cpp` | test_win32.py | gl: inside glBegin/glEnd is INVALID_OPERATION | KILLED |
| M3-O3 | error handling | glTexGeni accepts any pname | `x86recomp/src/runtime/gl/context.cpp` | test_win32.py | gl: pname OBJECT_PLANE is INVALID_ENUM | KILLED |
| M3-O4 | error handling | wglSwapLayerBuffers swaps for planes that do not exist | `x86recomp/src/runtime/hle/opengl32.cpp` | test_win32.py | P: a plane that does not exist stops the process | KILLED |
| M3-X1 | memory operations | PMADDWD multiplies unsigned words | `x86recomp/src/runtime/simd64.h` | test_lifter_patches.py | 0010 pmaddwd mm0, mm1 | KILLED |
| M3-X2 | memory operations | PACKUSWB saturates to signed bytes | `x86recomp/src/runtime/simd64.h` | test_lifter_patches.py | 0010 packuswb mm0, mm1 | KILLED |
| M3-X3 | memory operations | logical shifts by exactly the lane width do not clear (words would still clear: the shift is done in int; dwords keep their value) | `x86recomp/src/runtime/simd64.h` | test_lifter_patches.py | 0010 pslld mm0, 32 | KILLED |
| M3-X4 | memory operations | PMULHW takes the high word of an unsigned product | `x86recomp/src/runtime/simd64.h` | test_lifter_patches.py | 0010 pmulhw mm0, mm1 | KILLED |
| M3-X5 | memory operations | PCMPGTW compares unsigned | `x86recomp/src/runtime/simd64.h` | test_lifter_patches.py | 0010 pcmpgtw mm0, mm1 | KILLED |
| M3-X6 | memory operations | PSHUFW reads the order bits from the wrong pair | `x86recomp/src/runtime/simd64.h` | test_lifter_patches.py | 0010 pshufw mm0, mm1, 0x1B | KILLED |
| M3-X7 | memory operations | unpack-high takes the low half | `x86recomp/src/runtime/simd64.h` | test_lifter_patches.py | 0010 punpckhbw mm0, mm1 | KILLED |
| M3-X8 | memory operations | SSE2 packs pack each half separately | `x86recomp/src/runtime/sse.h` | test_lifter_patches.py | 0010 packssdw xmm0, xmm1 | KILLED |
| M3-X9 | memory operations | PSHUFHW shuffles the low half | `x86recomp/src/runtime/sse.h` | test_lifter_patches.py | 0010 pshufhw xmm0, xmm1, 0x1B | KILLED |
| M3-X10 | memory operations | MOVHPS store writes the low quadword | `x86recomp/tools/lifter/emit.cpp` | test_lifter_patches.py | 0010 movhps qword ptr [ebx], xmm1 | KILLED |
| M3-X11 | memory operations | PUNPCKL* with an m32 operand left unimplemented | `x86recomp/tools/lifter/emit.cpp` | test_lifter_patches.py | 0010 no unimplemented sites | KILLED |
| M3-X12 | memory operations | PADDSW lifted as an unsigned saturating add | `x86recomp/tools/lifter/emit.cpp` | test_lifter_patches.py | 0010 paddsw mm0, mm1 | KILLED |
| M3-T1 | module loading | any mov before jmp reg taken as the table load | `x86recomp/tools/lifter/function.cpp` | test_lifter_patches.py | 0010 jmp through another register is not a table jump | KILLED |
| M3-T2 | module loading | tables outside .text accepted without relocated slots | `x86recomp/tools/lifter/function.cpp` | test_lifter_patches.py | 0010 a table outside .text needs relocated slots | KILLED |
| M3-K6 | game initialization | the installer accepts 25-character keys | `scripts/native_install.py` | test_font_keydata.py | key: 25 characters refused | KILLED |
| M3-K7 | game initialization | the installer accepts characters outside the key alphabet | `scripts/native_install.py` | test_font_keydata.py | key: a character outside the alphabet refused | KILLED |
| M3-J1 | module loading | corrections applied to every module | `scripts/jumptable_corrections.py` | test_jumptable_corrections.py | another module's correction is ignored | KILLED |
| M3-J2 | error handling | a correction naming a missing case is ignored | `scripts/jumptable_corrections.py` | test_jumptable_corrections.py | a target the table lacks is an error | KILLED |
| M3-Y1 | synchronization | TryEnterCriticalSection lets a thread in while another owns the section | `x86recomp/src/runtime/hle/kernel32.cpp` | test_win32.py | cs: another thread is refused | KILLED |
| M3-Y2 | synchronization | TryEnterCriticalSection by the owner is not counted | `x86recomp/src/runtime/hle/kernel32.cpp` | test_win32.py | cs: RecursionCount 2 | KILLED |
| M3-T3 | module loading | relocated slots scanned only in sections named .rdata/.data | `x86recomp/tools/lifter/main.cpp` | test_lifter_patches.py | 0010 relocated slot in another data section lifts its target | KILLED |
| M3-T4 | module loading | unaligned relocated slots skipped | `x86recomp/tools/lifter/main.cpp` | test_lifter_patches.py | 0010 unaligned relocated slot lifts its target | KILLED |
| M4-P1 | memory operations | segment register pushed as a zero-extended dword | `x86recomp/tools/lifter/emit.cpp` | test_lifter_patches.py | 0011 push ds | KILLED |
| M4-P2 | memory operations | segment register pushed into a 2-byte slot (the original bug) | `x86recomp/tools/lifter/emit.cpp` | test_lifter_patches.py | 0011 push ds | KILLED |
| M4-P3 | memory operations | pop with a 16-bit operand size takes 4 bytes | `x86recomp/tools/lifter/emit.cpp` | test_lifter_patches.py | 0011 pop ax | KILLED |
| M4-P4 | memory operations | push imm16 (66h) takes 4 bytes | `x86recomp/tools/lifter/emit.cpp` | test_lifter_patches.py | 0011 push word 1234h | KILLED |
| M4-L1 | error handling | the loader's frame does not catch (exception reaches the top) | `x86recomp/src/runtime/hle/kernel32_seh.cpp` | test_loader.py | exception in DllMain(DETACH): handler, unwind, FreeLibrary TRUE | KILLED |
| M4-L2 | error handling | the loader's frame skips the unwind of the frames above it | `x86recomp/src/runtime/hle/kernel32_seh.cpp` | test_loader.py | exception in DllMain(DETACH): handler, unwind, FreeLibrary TRUE | KILLED |
| M4-L3 | error handling | execute access violation reported as a read | `x86recomp/src/runtime/hle/kernel32_seh.cpp` | test_loader.py | exception in DllMain(DETACH): handler, unwind, FreeLibrary TRUE | KILLED |
| M4-L4 | error handling | an exception in DllMain(ATTACH) is swallowed | `x86recomp/src/runtime/hle/kernel32.cpp` | test_loader.py | exception in DllMain(ATTACH) stops the process | KILLED |
| M4-L5 | error handling | a branch to unmapped memory stops without dispatching an exception | `x86recomp/src/runtime/dispatch.cpp` | test_loader.py | exception in DllMain(DETACH): handler, unwind, FreeLibrary TRUE | KILLED |
| M4-D1 | window messages | WM_PAINT never synthesised | `x86recomp/src/runtime/hle/user32_window.cpp` | test_win32.py | D: shown popup: paint count 1 | KILLED |
| M4-D2 | window messages | PM_REMOVE removes WM_PAINT (validates without painting) | `x86recomp/src/runtime/hle/user32_window.cpp` | test_win32.py | D: PM_REMOVE leaves WM_PAINT queued | KILLED |
| M4-D3 | window messages | BeginPaint does not validate | `x86recomp/src/runtime/hle/user32_window.cpp` | test_win32.py | D: validated: PeekMessage finds nothing | KILLED |
| M4-D4 | window messages | fErase inverted | `x86recomp/src/runtime/hle/user32_window.cpp` | test_win32.py | D: shown popup: fErase 1 | KILLED |
| M4-D5 | window messages | InvalidateRect ignores its rect (whole client) | `x86recomp/src/runtime/hle/user32_window.cpp` | test_win32.py | D: two rects: rcPaint (10,5)-(60,40) | KILLED |
| M4-D6 | window messages | a second rect replaces the update region instead of joining it | `x86recomp/src/runtime/hle/user32_window.cpp` | test_win32.py | D: two rects: rcPaint (10,5)-(60,40) | KILLED |
| M4-D7 | window messages | hidden windows keep an update region | `x86recomp/src/runtime/hle/user32_window.cpp` | test_win32.py | D: hidden: InvalidateRect left no update region | KILLED |
| M4-D8 | window messages | UpdateWindow does not paint | `x86recomp/src/runtime/hle/user32_window.cpp` | test_win32.py | D: two rects: paint count 2 | KILLED |
| M4-D9 | error handling | bad window handle reported with the wrong error | `x86recomp/src/runtime/hle/win32.h` | test_win32.py | D: InvalidateRect(bad hwnd): 1400 | KILLED |
| M4-D10 | window messages | a resize invalidates the whole client whatever the class style | `x86recomp/src/runtime/hle/user32_window.cpp` | test_win32.py | D: grown, class style 0: rcPaint (100,0)-(150,50) | KILLED |
| M4-D11 | window messages | CS_HREDRAW ignored on resize | `x86recomp/src/runtime/hle/user32_window.cpp` | test_win32.py | D: grown, CS_HREDRAW: rcPaint (0,0)-(120,50) | KILLED |
| M4-D12 | window messages | DefWindowProc(WM_PAINT) does not validate | `x86recomp/src/runtime/hle/user32_window.cpp` | test_win32.py | D: DefWindowProc's WM_PAINT validated it | KILLED |
| M4-D13 | window messages | DefWindowProc(WM_ERASEBKGND) claims to erase without a brush | `x86recomp/src/runtime/hle/user32_window.cpp` | test_win32.py | D: shown popup: fErase 1 | KILLED |
| M4-D14 | error handling | FillRect succeeds without drawing (fake success) | `x86recomp/src/runtime/hle/user32_window.cpp` | test_win32.py | stop 6: an unimplemented form stops the process | KILLED |
| M4-D15 | error handling | DrawTextA succeeds without drawing (fake success) | `x86recomp/src/runtime/hle/user32_window.cpp` | test_win32.py | stop 7: an unimplemented form stops the process | KILLED |
| M4-M1 | window messages | minimizing sends WM_SIZE(SIZE_RESTORED) | `x86recomp/src/runtime/hle/user32_window.cpp` | test_win32.py | M: ShowWindow(SW_MINIMIZE) | KILLED |
| M4-M2 | window messages | a minimized window keeps the activation | `x86recomp/src/runtime/hle/user32_window.cpp` | test_win32.py | M: ShowWindow(SW_MINIMIZE) | KILLED |
| M4-M3 | window messages | restoring sends no WM_SIZE | `x86recomp/src/runtime/hle/user32_window.cpp` | test_win32.py | M: ShowWindow(SW_RESTORE) | KILLED |
| M4-M4 | window messages | DefWindowProc ignores SC_MINIMIZE | `x86recomp/src/runtime/hle/user32_window.cpp` | test_win32.py | M: DefWindowProc(SC_MINIMIZE) minimizes | KILLED |
| M4-G1 | rendering | GL fog on the device's view-space z (no range fog: the original bug) | `x86recomp/src/runtime/gl/context.cpp` | test_gl_context.py | linear on axis | KILLED |
| M4-G2 | rendering | sized formats stored at 8 bits | `x86recomp/src/runtime/gl/context.cpp` | test_gl_context.py | RGBA4 | KILLED |
| M4-G3 | rendering | RGB5_A1 keeps 8-bit alpha | `x86recomp/src/runtime/gl/context.cpp` | test_gl_context.py | RGB5_A1 alpha 127 | KILLED |
| M4-G4 | rendering | glTexSubImage2D forgets the sized format | `x86recomp/src/runtime/gl/context.cpp` | test_gl_context.py | TexSubImage2D on RGB5_A1 | KILLED |
| M4-G5 | rendering | fixed-point conversion truncates instead of rounding | `x86recomp/src/runtime/gl/context.cpp` | test_gl_context.py | RGBA4 | KILLED |
| M5-O1 | file I/O | overlapped transfers ignore the OVERLAPPED's offset | `x86recomp/src/runtime/hle/kernel32_file.cpp` | test_win32.py | O: read data: 00 00 00 00 'ABCD' | KILLED |
| M5-O2 | file I/O | an associated handle's I/O completes synchronously without a packet | `x86recomp/src/runtime/hle/kernel32_file.cpp` | test_win32.py | O: overlapped WriteFile returns FALSE | KILLED |
| M5-O3 | file I/O | the completion packet loses the association's key | `x86recomp/src/runtime/hle/kernel32_file.cpp` | test_win32.py | O: packet key 55h | KILLED |
| M5-O4 | file I/O | a handle may be associated twice | `x86recomp/src/runtime/hle/kernel32_file.cpp` | test_win32.py | O: a second association fails | KILLED |
| M5-O5 | file I/O | offset FFFFFFFFh:FFFFFFFFh does not append | `x86recomp/src/runtime/hle/kernel32_file.cpp` | test_win32.py | O: append wrote at the end | KILLED |
| M5-O6 | file I/O | a read at the end of the file succeeds with 0 bytes | `x86recomp/src/runtime/hle/kernel32_file.cpp` | test_win32.py | O: ... ERROR_HANDLE_EOF | KILLED |
| M5-O7 | file I/O | hEvent's low bit does not suppress the packet | `x86recomp/src/runtime/hle/kernel32_file.cpp` | test_win32.py | O: low bit: no packet | KILLED |
| M5-O8 | file I/O | a synchronous handle's file pointer stays put | `x86recomp/src/runtime/hle/kernel32_file.cpp` | test_win32.py | O: ... file pointer at 5 | KILLED |
| M5-W1 | Win32 API | htons swaps 32 bits | `x86recomp/src/runtime/hle/shell_net.cpp` | test_win32.py | wsock: htons(1234h) = 3412h | KILLED |
| M5-W2 | Win32 API | inet_addr fails for every address (the upstream behaviour) | `x86recomp/src/runtime/hle/shell_net.cpp` | test_win32.py | wsock: inet_addr(127.0.0.1) in network order | KILLED |
| M5-W3 | Win32 API | inet_ntoa prints the address in host order | `x86recomp/src/runtime/hle/shell_net.cpp` | test_win32.py | wsock: inet_ntoa(127.0.0.1) | KILLED |
| M5-W4 | Win32 API | WSAGetLastError always 0 | `x86recomp/src/runtime/hle/shell_net.cpp` | test_win32.py | wsock: WSAGetLastError is the last error | KILLED |
| M5-A1 | audio | the resampler's held-back frames keep the last block queued | `x86recomp/src/runtime/hle/winmm_wave.cpp` | test_win32.py | V: both blocks returned in order | KILLED |
| M5-A2 | audio | no WOM_OPEN | `x86recomp/src/runtime/hle/winmm_wave.cpp` | test_win32.py | V: WOM_OPEN from waveOutOpen | KILLED |
| M5-A3 | audio | no WOM_CLOSE | `x86recomp/src/runtime/hle/winmm_wave.cpp` | test_win32.py | V: WOM_CLOSE from waveOutClose | KILLED |
| M5-A4 | audio | an unprepared block is accepted | `x86recomp/src/runtime/hle/winmm_wave.cpp` | test_win32.py | V: unprepared write: WAVERR_UNPREPARED | KILLED |
| M5-A5 | audio | waveOutReset returns before the blocks are | `x86recomp/src/runtime/hle/winmm_wave.cpp` | test_win32.py | V: waveOutReset returned the block first | KILLED |
| M5-A6 | audio | non-PCM formats accepted | `x86recomp/src/runtime/hle/winmm_wave.cpp` | test_win32.py | V: non-PCM query: WAVERR_BADFORMAT | KILLED |
| M5-A7 | audio | a device with queued blocks can be closed | `x86recomp/src/runtime/hle/winmm_wave.cpp` | test_win32.py | V: close while queued: STILLPLAYING | KILLED |
| M5-A8 | audio | caps report mono | `x86recomp/src/runtime/hle/winmm_wave.cpp` | test_win32.py | V: caps: 2 channels | KILLED |
| M5-F1 | display | the fitted frame is not centred (no left bar) | `x86recomp/src/runtime/gfx/device.cpp` | test_gl_context.py | 800x600 in 1512x982 | KILLED |
| M5-F2 | display | the fitted width truncates instead of rounding | `x86recomp/src/runtime/gfx/device.cpp` | test_gl_context.py | 800x600 in 1000x500 | KILLED |
| M5-F3 | input | pointer x mapped from the frame's top instead of its left | `x86recomp/src/runtime/gfx/device.cpp` | test_gl_context.py | 1512x982: centre | KILLED |
| M5-F4 | input | a pointer over a bar is not clamped to the frame | `x86recomp/src/runtime/gfx/device.cpp` | test_gl_context.py | 1512x982: left bar | KILLED |
| M5-F5 | input | pointer positions in a scaled or fullscreen window are not mapped to the client | `x86recomp/src/runtime/hle/user32_window.cpp` | test_win32.py | F: fullscreen: a click inside the frame | KILLED |
| M5-F6 | display | Ctrl+Cmd+F is swallowed without toggling | `x86recomp/src/runtime/hle/user32_window.cpp` | test_win32.py | F: Ctrl+Cmd+F: windowed, then fullscreen | KILLED |
| M5-F7 | display | the fullscreen policy ignores the player's windowed choice | `x86recomp/src/runtime/hle/user32_window.cpp` | test_win32.py | F: a maximized popup goes fullscreen on the simulated screen, and again after the toggles | KILLED |
| M5-F8 | display | background runs never simulate fullscreen (TEST_SCREEN ignored by the policy) | `x86recomp/src/runtime/hle/user32_window.cpp` | test_win32.py | F: a maximized popup goes fullscreen on the simulated screen, and again after the toggles | KILLED |
| M5-F9 | display | the windowed size is fitted to the real display, not the (simulated) screen | `x86recomp/src/runtime/hle/user32_window.cpp` | test_win32.py | F: windowed (Ctrl+Cmd+F): the scaled window maps to the client | KILLED |
| M5-F10 | display | simulated fullscreen leaves the window at its windowed size | `x86recomp/src/runtime/hle/user32_window.cpp` | test_win32.py | F: fullscreen: a click inside the frame | KILLED |
| M6-B1 | performance | Dispatch built at -O0 in a Debug build | `x86recomp/CMakeLists.txt` | test_build_flags.py | optimised in a Debug build: dispatch.cpp | KILLED |
| M6-B2 | performance | the GPU device built at -O0 in a Debug build | `x86recomp/CMakeLists.txt` | test_build_flags.py | optimised in a Debug build: gfx/gpu_device.cpp | KILLED |
| M6-B3 | performance | the GL context built at -O0 in a Debug build | `x86recomp/CMakeLists.txt` | test_build_flags.py | optimised in a Debug build: gl/context.cpp | KILLED |
| M6-B4 | performance | the import path (CallThunk) built at -O0 in a Debug build | `x86recomp/CMakeLists.txt` | test_build_flags.py | optimised in a Debug build: hle/hle.cpp | KILLED |
| M6-B5 | performance | kernel32's handlers (TlsGetValue, GetLastError) built at -O0 in a Debug build | `x86recomp/CMakeLists.txt` | test_build_flags.py | optimised in a Debug build: hle/kernel32.cpp | KILLED |
| M6-B6 | performance | CurrentThread built at -O0 in a Debug build | `x86recomp/CMakeLists.txt` | test_build_flags.py | optimised in a Debug build: process.cpp | KILLED |
| M6-V1 | performance | a new reservation does not update the hole above it | `x86recomp/src/runtime/guest_alloc.cpp` | test_guest_alloc.py | same as the reference: the runtime's arena (lo 0x10000, hi below the thunks), small reservations | KILLED |
| M6-V2 | performance | a released reservation does not update the hole above it | `x86recomp/src/runtime/guest_alloc.cpp` | test_guest_alloc.py | same as the reference: the runtime's arena (lo 0x10000, hi below the thunks), small reservations | KILLED |
| M6-V3 | performance | a reservation ending below lo moves the first candidate | `x86recomp/src/runtime/guest_alloc.cpp` | test_guest_alloc.py | same as the reference: an unaligned lo | KILLED |
| M6-V4 | performance | the hole index is used after reservations overlap | `x86recomp/src/runtime/guest_alloc.cpp` | test_guest_alloc.py | same as the reference: late permanent reservations | KILLED |
| M6-V5 | performance | a hole exactly the size requested is skipped | `x86recomp/src/runtime/guest_alloc.cpp` | test_guest_alloc.py | same as the reference | KILLED |
| M6-O1 | observation | one row label taken as an expanded scoreboard | `scripts/m6_observe.py` | test_m6_observe.py | board: one stray label is not a board | KILLED |
| M6-O2 | observation | a failed collapse does not stop the clicks (blind toggling) | `scripts/m6_observe.py` | test_m6_observe.py | fail: expanded periodic frames: still no clicks (never blind) | KILLED |
| M6-O3 | observation | more than one retry after a failed collapse | `scripts/m6_observe.py` | test_m6_observe.py | fail: still expanded after the retry: no more clicks | KILLED |
| M6-O4 | observation | a periodic shot taken as the pending verification | `scripts/m6_observe.py` | test_m6_observe.py | seq: a periodic shot before the verification: no input | KILLED |
| M6-O5 | observation | a collapse counted when the board is still expanded | `scripts/m6_observe.py` | test_m6_observe.py | seq: ... counted | KILLED |
| M6-O6 | observation | the camera recentred at exactly the tolerance | `scripts/m6_observe.py` | test_m6_observe.py | seq: camera moved within tolerance: no input | KILLED |
| M6-O7 | observation | the match script selects the hero during the match | `scripts/m6_accept.sh` | test_m6_observe.py | match script: no 'key F1' during the match | KILLED |
| M6-W1 | acceptance | the map-load frame allowed up to 20 s | `scripts/m6_watchdog.py` | test_m6_watchdog.py | limit: a 15 s load frame fails | KILLED |
| M6-W2 | acceptance | a load frame of exactly 10 s rejected | `scripts/m6_watchdog.py` | test_m6_watchdog.py | limit: a 10000 ms load frame passes | KILLED |
| M6-W3 | acceptance | repeated watchdog reports not rejected | `scripts/m6_watchdog.py` | test_m6_watchdog.py | repeat: two reports in the map load fail | KILLED |
| M6-W4 | acceptance | a crash still gets the loading exception | `scripts/m6_watchdog.py` | test_m6_watchdog.py | crash: a FATAL never gets the exception | KILLED |
| M6-W5 | acceptance | the map load starts before Start Game (no start boundary) | `scripts/m6_watchdog.py` | test_m6_watchdog.py | phase: a report between the slots shot and the start shot fails | KILLED |
| M6-W6 | acceptance | the map load runs into the match (no loaded boundary) | `scripts/m6_watchdog.py` | test_m6_watchdog.py | phase: a report after the loaded shot (key wait, match) fails | KILLED |
| M6-W7 | acceptance | a phase shot logged twice still classifies the phase | `scripts/m6_watchdog.py` | test_m6_watchdog.py | classification: a start shot twice fails | KILLED |
| M6-W8 | acceptance | an unverified map-load frame passes | `scripts/m6_watchdog.py` | test_m6_watchdog.py | verification: no frame report after the report fails | KILLED |
| M6-W9 | acceptance | the frame report before the watchdog report is used | `scripts/m6_watchdog.py` | test_m6_watchdog.py | verification: the report after the watchdog decides, not the one before | KILLED |
| M6-W10 | acceptance | the match script takes no start shot (the map load is never identified) | `scripts/m6_accept.sh` | test_m6_watchdog.py | match script: the Start Game click is followed by the start shot | KILLED |
| M6-W11 | acceptance | the start shot taken before the Start Game click | `scripts/m6_accept.sh` | test_m6_watchdog.py | match script: the Start Game click is followed by the start shot | KILLED |
| M6-W12 | acceptance | acceptance counts every watchdog report again (the rule not applied) | `scripts/m6_accept.sh` | test_m6_watchdog.py | acceptance: the watchdog verdict comes from m6_watchdog.py | KILLED |
| R-B1 | builder | no check for the Command Line Tools before building | `scripts/poc/build_module.sh` | test_builder_poc.py | no Command Line Tools: stops before writing | KILLED |
| R-B2 | builder | installed files not checked before the lift | `scripts/poc/build_module.sh` | test_builder_poc.py | an installed file missing: named | KILLED |
| R-B3 | builder | free disk not checked | `scripts/poc/build_module.sh` | test_builder_poc.py | not enough free disk | KILLED |
| R-B4 | builder | a compile failure not detected (the build goes on to link) | `scripts/poc/build_module.sh` | test_builder_poc.py | a file does not compile: stops | KILLED |
| R-B5 | builder | cancelling leaves the compile workers running | `scripts/poc/build_module.sh` | test_builder_poc.py | cancelled while compiling: workers stopped | KILLED |
| R-B6 | builder | a failed build leaves its temporary folder | `scripts/poc/build_module.sh` | test_builder_poc.py | a file does not compile: stops, nothing installed | KILLED |
| R-B7 | builder | the file list split at spaces (the default data folder, Application Support, has one) | `scripts/poc/build_module.sh` | test_builder_poc.py | a data folder with a space in its path: files compile | KILLED |
| R-L1 | builder | the launcher does not check the module's stamp file before loading it | `src/main.cpp` | test_builder_poc.py | launcher: a module from another build is refused before it is loaded | KILLED |
| R-L2 | builder | the launcher does not check the loaded library's stamp | `src/main.cpp` | test_builder_poc.py | launcher: a library that does not match its stamp file is refused | KILLED |
| R-S1 | setup | an input of the right size is accepted without its hash | `app/setup/Core.swift` | test_first_run_setup.py | verify: a tome of the right size but other content is refused | KILLED |
| R-S2 | setup | swapped installers are not named | `app/setup/Core.swift` | test_first_run_setup.py | verify: swapped installers are named | KILLED |
| R-S3 | setup | CD keys not checked against the key alphabet | `app/setup/Core.swift` | test_first_run_setup.py | key: A is not in the key alphabet | KILLED |
| R-S4 | setup | an owner name of 63 characters accepted | `app/setup/Core.swift` | test_first_run_setup.py | owner: 63 characters | KILLED |
| R-S5 | setup | a failed or cancelled install leaves its temporary folder | `app/setup/Core.swift` | test_first_run_setup.py | install: cancelled, nothing installed and no temporary folder | KILLED |
| R-S6 | setup | a module from another build counts as ready | `app/setup/Core.swift` | test_first_run_setup.py | status: a module from another build | KILLED |
| R-S7 | setup | a game folder without the install marker counts as installed | `app/setup/Core.swift` | test_first_run_setup.py | status: a game folder without the install marker | KILLED |
| R-S8 | setup | a file without the map header is accepted as a map | `app/setup/Core.swift` | test_first_run_setup.py | map: refused, no map header | KILLED |
| R-S9 | setup | maps over 8 MB accepted | `app/setup/Core.swift` | test_first_run_setup.py | map: refused, over 8 MB | KILLED |
| R-S10 | setup | cancelling does not stop the installer | `app/setup/Core.swift` | test_first_run_setup.py | install: a cancel stops the installer at once | KILLED |
| R-S11 | setup | the same map imported again is copied a second time | `app/setup/Core.swift` | test_first_run_setup.py | map: the same map again is already installed | KILLED |
| R-S12 | setup | a different map with the same name overwrites the installed one | `app/setup/Core.swift` | test_first_run_setup.py | map: a different map with the same name is added as (2), the installed one kept | KILLED |
| R-K1 | launch | the main guest stack hands makecontext its last 16 bytes (the launch crash, exit 4) | `x86recomp/src/runtime/platform.cpp` | test_run_on_stack.py | a stack walk on the switched stack stays inside it | KILLED |
| R-K2 | launch | the main guest stack's end frame record is left as whatever the memory held | `x86recomp/src/runtime/platform.cpp` | test_run_on_stack.py | a stack walk on the switched stack stays inside it | KILLED |
| R-P1 | setup | the progress can move back (no monotonic guard) | `app/setup/Core.swift` | test_first_run_setup.py | progress: stray, repeated or unknown lines never move it back | KILLED |
| R-P2 | setup | 100 % shown before the module is verified | `app/setup/Core.swift` | test_first_run_setup.py | progress: never 100 % before the module is verified | KILLED |
| R-P3 | setup | the Lift's estimate reaches 20 % before the Lift is done | `app/setup/Core.swift` | test_first_run_setup.py | progress: never 20 % before the Lift completes | KILLED |
| R-P4 | setup | a build after an install starts from zero | `app/setup/Core.swift` | test_first_run_setup.py | progress: a build after an install starts where the install ended | KILLED |
| R-P5 | setup | compile progress not mapped into its stage (resets the bar) | `app/setup/Core.swift` | test_first_run_setup.py | progress: halfway through compiling is halfway through the compile stage | KILLED |
| R-P6 | setup | the Lift's estimate runs at the measured speed, not five times slower | `app/setup/Core.swift` | test_first_run_setup.py | progress: one Lift estimate (60 s) in, the bar shows 6.2 % | KILLED |
| R-P7 | setup | a cancelled Lift keeps advancing | `app/setup/Core.swift` | test_first_run_setup.py | progress: a cancel freezes the bar where it stood | KILLED |
| R-P8 | setup | a retry starts below where the stopped attempt stood | `app/setup/Core.swift` | test_first_run_setup.py | progress: a retry starts where the stopped attempt stood | KILLED |
| R-U1 | setup | the progress light runs into the unfilled part of the bar | `app/setup/Core.swift` | test_first_run_setup.py | sweep: never past the fill | RETIRED (the full-track light replaced the rule; see R-V1–R-V8) |
| R-U2 | setup | the progress light flickers on a fill too short to show it | `app/setup/Core.swift` | test_first_run_setup.py | sweep: none on a fill too short to show it | RETIRED (the full-track light replaced the rule; see R-V1–R-V8) |
| R-U3 | setup | the progress light sweeps at one fixed period whatever the fill | `app/setup/Core.swift` | test_first_run_setup.py | sweep: constant speed | RETIRED (the full-track light replaced the rule; see R-V1–R-V8) |
| R-V1 | setup | the progress light runs past the end of the track | `app/setup/Core.swift` | test_first_run_setup.py | bar: the light never leaves the track | KILLED |
| R-V2 | setup | the light is as bright over the unfilled part as over the fill (reads as progress) | `app/setup/Core.swift` | test_first_run_setup.py | bar: the light is dimmer over the unfilled part | KILLED |
| R-V3 | setup | the light vanishes over the unfilled part (nothing shows at 3 %) | `app/setup/Core.swift` | test_first_run_setup.py | bar: at 3 % the light still shows | KILLED |
| R-V4 | setup | the light sweeps at one fixed period whatever the track | `app/setup/Core.swift` | test_first_run_setup.py | bar: the light moves at a constant speed | KILLED |
| R-V5 | setup | the fill ends in near-white (the v0.1.0 ice core) | `app/setup/Core.swift` | test_first_run_setup.py | bar: the fill ends in an icy blue, never white | KILLED |
| R-V6 | setup | the edge glow runs ahead of the progress | `app/setup/Core.swift` | test_first_run_setup.py | bar: the edge glow sits on the fill's end | KILLED |
| R-V7 | setup | the edge's rays keep moving under reduced motion | `app/setup/Core.swift` | test_first_run_setup.py | bar: under reduced motion the edge's rays stand still | KILLED |
| R-V8 | setup | the edge glow spills far past the bar's frame | `app/setup/Core.swift` | test_first_run_setup.py | bar: the edge glow stays within a few points of the frame | KILLED |
| R-U4 | setup | VoiceOver hears the details control's state reversed | `app/setup/Core.swift` | test_first_run_setup.py | details: collapsed says Show Details | KILLED |
| M6-O8 | observation | the cursor moved in one big jump (larger than the game takes per frame) | `scripts/m6_observe.py` | test_m6_observe.py | seq: expanded: toggle: steps of at most 200 points | KILLED |
| M6-O9 | observation | the AI board taken as expanded from one team line | `scripts/m6_observe.py` | test_m6_observe.py | board: one team line is not the AI board | KILLED |
| M6-O10 | observation | any white component taken as the camera box (no size check) | `scripts/m6_observe.py` | test_m6_observe.py | camera: a mark with more white pixels than the box, but not box-shaped, is not the box | KILLED |
| M6-S1 | stall recorder | every frame is reported, not only those over the threshold | `x86recomp/src/runtime/stall.cpp` | test_win32.py | S: a short frame is not reported | KILLED |
| M6-S2 | stall recorder | the recorder's own report time counts towards a stall | `x86recomp/src/runtime/stall.cpp` | test_win32.py | S: and never makes a stall | KILLED |
| M6-S3 | stall recorder | leaving a scope does not restore the category it interrupted | `x86recomp/src/runtime/stall.cpp` | test_win32.py | S: the guest loop is charged to guest code | KILLED |
| M6-S4 | stall recorder | import calls are not timed | `x86recomp/src/runtime/hle/hle.cpp` | test_win32.py | S: the sleep is charged to waits | KILLED |
| M6-S5 | stall recorder | Sleep is not a wait | `x86recomp/src/runtime/stall.cpp` | test_win32.py | S: the sleep is charged to waits | KILLED |
| M6-S6 | stall recorder | PeekMessage does not mark the frame as pumping messages | `x86recomp/src/runtime/hle/user32_window.cpp` | test_win32.py | S: phase of a frame that pumped messages: interactive | KILLED |
| M6-S7 | stall recorder | frames after the first pumping one are still called start-up | `x86recomp/src/runtime/stall.cpp` | test_win32.py | S: phase of a frame without pumping, after pumping: loading | KILLED |
| M6-S8 | stall recorder | ReadFile's bytes are not counted | `x86recomp/src/runtime/hle/kernel32_file.cpp` | test_win32.py | S: file reads counted (3 ops, 3 KB) | KILLED |
| M6-S9 | stall recorder | the graphics device's texture work is charged as plain graphics | `x86recomp/src/runtime/stall.cpp` | test_win32.py | S: the texture upload is texture work | KILLED |
| M6-S10 | stall recorder | lifted function names are not recognised (the mangled suffix read as hex) | `x86recomp/src/runtime/stall.cpp` | test_win32.py | S: the sampler names the guest function waiting in Sleep | KILLED |
| M6-S11 | stall recorder | the executable's code range is skipped instead of searched | `x86recomp/src/runtime/stall.cpp` | test_win32.py | S: the sampler names the guest function looping | KILLED |
| M6-S12 | stall recorder | STALL_MAX is ignored | `x86recomp/src/runtime/stall.cpp` | test_win32.py | S: STALL_MAX=1: one report | KILLED |
| M6-S13 | stall recorder | the categories are not reset per frame | `x86recomp/src/runtime/stall.cpp` | test_win32.py | S: the categories partition the frame | KILLED |
| M6-S14 | stall recorder | guest code called from the host is not charged to guest code | `x86recomp/src/runtime/process.cpp` | test_win32.py | S: the guest loop is charged to guest code | KILLED |
| M6-S15 | stall recorder | the first frame is not timed from the start | `x86recomp/src/runtime/stall.cpp` | test_win32.py | S: the first frame is timed from the start | KILLED |
| M6-S16 | stall recorder | untimed imports are not counted | `x86recomp/src/runtime/stall.h` | test_win32.py | S: pure getters are counted, not timed | KILLED |
| M6-S17 | stall recorder | GetTickCount is timed like other imports | `x86recomp/src/runtime/stall.cpp` | test_win32.py | S: pure getters are counted, not timed | KILLED |
| M6-R1 | fault report | an unhandled guest fault reported without its reason | `x86recomp/src/runtime/dispatch.cpp` | test_win32.py | X: the fault address and the reason | KILLED |
| M6-R2 | fault report | an unhandled guest fault reported without the guest's state (host-only report) | `x86recomp/src/runtime/dispatch.cpp` | test_win32.py | X: the guest registers (as of the call) | KILLED |
| M6-R3 | fault report | FATAL_DUMP's [expr] uses the address instead of the value read there | `x86recomp/src/runtime/dispatch.cpp` | test_win32.py | X: FATAL_DUMP: a dereferenced address (base + e_lfanew) reaches the PE signature | KILLED |
| M6-R4 | fault report | the requested guest memory is not dumped in a fatal report | `x86recomp/src/runtime/dispatch.cpp` | test_win32.py | X: FATAL_DUMP: a plain address is dumped | KILLED |
| M6-D1 | fault report | FATAL_DUMP's "-" adds | `x86recomp/src/runtime/dispatch.cpp` | test_win32.py | X: FATAL_DUMP: subtraction | KILLED |
| M6-D2 | fault report | FATAL_DUMP's "*" evaluated left to right with "+" and "-" (no precedence) | `x86recomp/src/runtime/dispatch.cpp` | test_win32.py | X: FATAL_DUMP: "*" binds tighter than "+" | KILLED |
| M6-D3 | fault report | FATAL_DUMP's sum takes only a number after "+" (the old grammar) | `x86recomp/src/runtime/dispatch.cpp` | test_win32.py | X: FATAL_DUMP: the sum of two expressions | KILLED |
| M6-D4 | fault report | FATAL_DUMP accepts numbers over 32 bits (truncated) | `x86recomp/src/runtime/dispatch.cpp` | test_win32.py | X: FATAL_DUMP: a number over 32 bits is malformed | KILLED |
| M6-D5 | fault report | FATAL_DUMP accepts a signed number (strtoul's sign) | `x86recomp/src/runtime/dispatch.cpp` | test_win32.py | X: FATAL_DUMP: a signed number is malformed | KILLED |
| M6-D6 | fault report | FATAL_DUMP multiplies by any expression | `x86recomp/src/runtime/dispatch.cpp` | test_win32.py | X: FATAL_DUMP: a product by a non-constant is malformed | KILLED |
| M6-D7 | fault report | FATAL_DUMP's nesting limit is off by one (9 reads allowed) | `x86recomp/src/runtime/dispatch.cpp` | test_win32.py | X: FATAL_DUMP: a 9th nested read is refused | KILLED |
| M6-D8 | fault report | FATAL_DUMP's nesting limit is off by one (only 7 reads allowed) | `x86recomp/src/runtime/dispatch.cpp` | test_win32.py | X: FATAL_DUMP: reads nest 8 deep | KILLED |
| M6-D9 | fault report | FATAL_DUMP's nesting depth is not restored after a read (reads in sequence count as nested) | `x86recomp/src/runtime/dispatch.cpp` | test_win32.py | X: FATAL_DUMP: reads side by side do not count as nested | KILLED |
| M6-D10 | fault report | FATAL_DUMP dumps are not bounded | `x86recomp/src/runtime/dispatch.cpp` | test_win32.py | X: FATAL_DUMP: a dump is at most 0x1000 bytes | KILLED |
| M6-D11 | fault report | FATAL_DUMP's arithmetic refuses to wrap (an overflowing sum is malformed) | `x86recomp/src/runtime/dispatch.cpp` | test_win32.py | X: FATAL_DUMP: addition wraps at 32 bits | KILLED |
| M6-D12 | fault report | FATAL_DUMP accepts an unclosed read | `x86recomp/src/runtime/dispatch.cpp` | test_win32.py | X: FATAL_DUMP: an unclosed read is malformed | KILLED |
| M6-T1 | observation | a partly written follow line is queued before it is complete | `x86recomp/src/runtime/hle/user32_window.cpp` | test_win32.py | FF: each complete appended line read once | KILLED |
| M6-T2 | observation | follow lines are read again at every poll | `x86recomp/src/runtime/hle/user32_window.cpp` | test_win32.py | FF: each complete appended line read once | KILLED |

## Survivors, equivalents and fixes found by the gate

- **M6-B1 became INVALID after patch 0018:** 0018 added `stall.cpp` to the `-O2` line its anchor
  named, and the mutant was not updated then. Re-expressed (drop `dispatch.cpp` from the line): KILLED.
- **0019's tests were shaped by two mutants before the first run:** a signed operand (M6-D5) is
  tested as `++4`, because `strtoull("-4")` already exceeds 32 bits and the range check would hide
  the missing digit check; a depth counter that is never restored (M6-D9) only shows with reads side
  by side, so nine summed reads are tested next to the eight nested ones.
- **M6-S2 needed a test aid:** whether the recorder's own report time can make a stall depends on how
  slow a report is. `<ID>_TEST_STALL_REPORT_MS` makes each report 150 ms slower, and the check requires
  every reported frame to be over the threshold without its recorder time.

- **M3-F9 (equivalent):** the key string's zero-byte filter never drops a byte for seed 0x150B
  (the first 19 `rand()` low bytes are non-zero), so removing it cannot change the output.
- **M3-X3 survived its first run:** shifting by exactly a lane's width is computed in `int` for
  words (still 0), but is undefined for dwords and kept the value on arm64. The tests had no
  dword shift by 32; `pslld/psrld mm0, 32` were added (SDM: counts above 31 clear the lane) and
  kill it.
- **M3-I5 survived its first run:** a handler popping the wrong number of stdcall arguments was
  invisible. Every guest mode now checks that `esp` is the same after its calls ("stack
  balanced").
- **M3-F6 was "killed" by the wrong check:** two mutants of equal size written within one second
  shared stale bytecode. The runner now purges `__pycache__` and runs Python tests with `-B`.
- **M2-L2 became INVALID in M3** (its text no longer matched after `LoadLifted` took the static
  CONTEXT) and was re-expressed for the same fault; it is killed.
- The first loader mutation run (M2) missed "DllMain before dependencies" because the test EXE
  imported the dependency first; the EXE now imports the dependent DLL first.
- Not observable, not mutated: `PUNPCKL*` reading 64 instead of 32 bits from memory gives the same
  result except at the end of mapped memory (the mutant that removes the m32 form, M3-X11, is
  killed by the unimplemented-site check instead).
- **M4-D7 survived its first run:** a hidden window keeping an update region was invisible to the
  checks (painting needs a visible window, and showing one invalidates it whole). It is observable
  on Windows through BeginPaint on the hidden window; mode D now checks that its rcPaint is empty.
- **M4-L4 was killed by the wrong check:** with the attach-time exception swallowed, the test EXE
  ended itself with code 4, which "stops the process" accepted. The check now excludes the EXE's
  own exit code, as the stop modes already do.
- **M3-C3, M3-C4, M3-C5, M3-W1 became INVALID in M5** (completion ports learned file association
  and posts went through `PostCompletion`; waveOut gained a real device) and were re-expressed for
  the same faults against the new code; all are killed.
- **M4-D3 and M4-D12 were killed by the wrong check in M5's first full run:** a runtime that never
  validates floods the queue with WM_PAINT, and mode F's pump loop (counting only empty-queue
  rounds) never ended, so the whole test timed out. Mode F now counts every round; both are killed
  by their own checks.

## iOS bring-up (2026-10-28; incomplete milestone)

`tests/test_ios_stack.py` uses Apple clang and a 15-second / 16-thread external
watchdog. Expected contracts come from AAPCS64 (aligned alternate SP,
nonvolatile state), same-pthread synchronous invocation, Darwin backtrace and
C++ unwinding. Repeated callbacks, callback-local exception and exception across
the assembly boundary pass on this Mac arm64. Full register-preservation vectors
and physical-device escaping-exception checks remain outstanding.

| Mutant | Fault / expected failure | Observed |
|---|---|---|
| IOS-S1 | Replace `mov sp, x9` with `nop`; callback local outside supplied stack; `FAIL ios-stack-contract` | KILLED (assertion, exit -6; watchdog peak 1 thread) |

The focused gate `python3 -I tests/ios/check_stack_mutation.py` compiles each
variant in a temporary source tree without configuring desktop dependencies.
The same mutation is registered in `tests/mutants.py`. The entire historical
mutation suite has NOT been run in this environment. Raw VM and upstream sibling
page tests pass under 15-second / 16-thread limits. No iOS milestone signed off.

`tests/test_ios_fault.py` verifies a real protected-page write, signal context
write/address/PC, alternate signal stack, redirect-to-throw, handler restoration
and repeated use. Debug Mac and Debug physical Air pass. An explicit `--optimize`
mode currently FAILS under Apple clang -O2 due nounwind optimization, recorded
in reference/ios/STATUS.md. That isolated negative control remains failing.
The separate opaque-boundary full-runtime scalar fixture below passes its
Release/ThinLTO physical-device gate; whole-game SEH remains unaccepted.


### iOS instruction-audit wrapper gate

`tests/test_ios_audit.py`: five fixture cases pass: native tool missing (must
reject before creating evidence), zero-exit ERROR, analysis timeout, missing
export, and complete exports. Before the guard change, native/error/timeout
cases failed by incorrectly accepting the run. No game bytes are used in these
fixtures. Actual lift HARD PASS and Ghidra coverage remain separate gates.

## iOS host bring-up: system UI language (2026-10-28)

`0026-runtime-system-ui-language.patch` implements the zero-argument
GetSystemDefaultUILanguage export for the runtime's modeled en-US system.
Independent expected LANGID 0x0409 comes from MSDN and Microsoft's language
identifier table. `tests/test_win32_ui_language.py` runs the focused actual
lifted PE guest in `test_win32.py --locale-ui-only` without an external
assembler. RED: missing import, exit 3; GREEN: pass. The normal Win32 suite now
includes this assertion; that entire suite was not run in this session because
llvm-mc/llvm-objcopy are absent.

IOS-LANG1 changes return LANGID to en-GB 0x0809. KILLED by the expected check
`lang: system UI language is en-US` (guest ExitProcess(1)). The isolated mutation
build reused unchanged runtime objects with a separately compiled mutant
kernel32 object and separate dylib, never mutating the real tree. Bounded
3.20 seconds / four peak threads. Raw logs under `build/ios-locale-ui-*.log`.
The registered generic mutation runner was not run; its own dependency/setup
gates remain distinct. The game still exits with the original resource pack's
Windows-language restriction, so this API fix does not sign off menu bring-up.

### Explicit guest locale startup gate (2026-10-28)

Patch0027 adds `REFROZEN_GUEST_LOCALE=zh-CN` (defaulten-US retained), consistent
LANGID/LCID/ACP/OEM metadata and direct-iconv CP936 conversion. Focused actual
lifted-guest en-US and zh-CN suites pass locale identities, `GetLocaleInfoW`,
`GetCPInfo`, GBK/UTF16 roundtrip counts/content, buffer122 and malformed-input1113.
Unsupported locale fails explicitly. Isolated IOS-LANG1 en-GB return mutant
is killed by the real guest test (2.00sec, peak4threads). Full mutation/full
Win32 suites remain unrun. Logs: `build/ios-guest-locale-{default,zh,invalid,mutation}.log`.
Original generated language-check instructions are unchanged. Mac zh-CN run
visually reaches Chinese TFT1.26.0.6401 main menu, then an ordinary BootyBay
map with human town hall/peasants/minimap/HUD; evidence and limits in
`reference/ios/ANALYZER_FINDINGS.md`. Menu run60.05sec/peak35threads ended by
external watchdog SIGTERM, not a game fault. No iOS gameplay acceptance claimed.


### Optimized full-runtime scalar fault fixture — strict Air evidence

`tests/test_ios_fault_runtime.py` uses a self-authored PE and five real lifted
functions. All 25 modes pass on Mac and physical Air (25 separate launches):
direct/indirect leaf/nonleaf read/write continue/unwind, actual HLE CallGuest
callbacks, nested-filter faults and repeated GuestResume. The guest checks
STATUS_ACCESS_VIOLATION, two parameters, exact primary 0x20000000 and read/write
kind 0/1, nested 0x21000000/write, plus exact counts, continuation and HLE depth.

Physical build ID:
`fad2286786bbab435147155620e067cabc19630b347dd240efaf70efefd4cc2e`.
Actual configuration: runtime Release defaults O3/ThinLTO, explicit final O2
on dispatch/HLE/process; generated O2/ThinLTO, non-call exceptions and frame
pointers. Reports bind the fixture hash, runtime source snapshot and configured
flags. The strict collector requires the expected ID and consistent metadata;
`tests/test_ios_fault_reports.py` passes a complete matrix and rejects seven
corrupted variants. Evidence is local/ignored under
`build/device-air-fault-runtime-strict/` and
`build/ios-fault-runtime/air-strict-summary.json`; see
`reference/ios/FAULT_RUNTIME.md` for the scope and reproduction commands.

`whole_game_seh_accepted` is false. This matrix does not establish atomic or raw
HLE fault correctness, arbitrary nested unwind, performance or long-session
resource behavior. The original optimized leaf reproducer still fails, and the
full registered fault mutation suite has not been run.

### Patch 0034: MB_PRECOMPOSED save-name regression gate (2026-10-28)

The focused real lifted-guest `test_win32_ui_language.py` gate now exercises
`MultiByteToWideChar` through its imported HLE binding. Independent expectations
come from the Windows API flag contract (`MB_PRECOMPOSED=1`,
`MB_ERR_INVALID_CHARS=8`; UTF-8 supports only 0/8), the CP936 mapping
D6 D0 CE C4 -> U+4E2D U+6587, and literal ASCII/UTF-16 bytes. Cases include
ACP/1252/936 ASCII length queries and conversions with flags1/9, CP936 Chinese
flags1 query/conversion, short-buffer122, rejected composite/glyph/unknown
flags, UTF-8 flag limits, and strict invalid-UTF-8 error1113. Previous real-HLE
RED and en-US/zh-CN GREEN logs remain in `build/save-name-trace/`.

The catalog previously had IOS-LANG1 but no mutants for patch0034. These three
focused mutants are now registered in `tests/mutants.py`:

| ID | Planted fault | Expected failing check | Observed result |
|---|---|---|---|
| IOS-MB1 | Restore mask8, rejecting legal legacy MB_PRECOMPOSED (the original blank-name failure) | `lang: system UI language is en-US` | KILLED; guest exits1 |
| IOS-MB2 | Use mask9 for UTF-8 too, incorrectly accepting flag1 | `lang: system UI language is en-US` | KILLED; guest exits1 |
| IOS-MB3 | Accept every legacy flag without implementing composite/glyph semantics | `lang: system UI language is en-US` | KILLED; guest exits1 |

The check label is the existing focused guest suite's aggregate label: it
covers all locale/conversion assertions, not merely the LANGID assertion. Each
mutant is a single exact replacement in kernel32.cpp, builds successfully,
and fails the named check; no build failure is counted as a kill. No survivors,
equivalents, timeouts, or INVALID cases were observed.

Executed command (from the repository root):

```sh
python3 -I scripts/ios/run_bounded.py --seconds 90 --threads 64 \
  python3 -I build/save-name-mutgate/run_gate.py
```

This local adapter invokes the **actual `tests/mutate.py` main coordinator and
registered catalog**, including its passing unmutated baseline, exact-one
replacement, build-result checks, failure classification, restoration and TSV
writer. To avoid repeating the full dependency/runtime build, its build hooks
compile only an isolated kernel32 object and link a separate runtime dylib
using the configured Mac build's actual compiler/link commands and unchanged
objects. The test executes the real lifted guest against that isolated dylib.
Compilation is serial (one job); the whole run is externally bounded at
90 seconds/64 threads. Result: **3/3 KILLED, exit0, 10.11 seconds, peak4 threads**.
Both the scratch source and final scratch dylib were rebuilt to the unmutated
state afterward. Hashes confirm the normal kernel32 source, Mac runtime dylib,
and game executable were unchanged throughout. A further restored-library
real guest run passes (`restored-test.log`, 1.30 seconds, peak3 threads).

Raw evidence: `build/save-name-mutgate/gate.log`, `results.tsv`, `test-1.log`
(passing baseline), `test-{2,3,4}.log` (mutants), `identity.json`,
`build-metadata.json`, per-phase compile/link commands and logs. The adapter is
retained locally at the executed path. The normal unadapted runner also selects
these mutants with `tests/mutate.py --only IOS-MB1,IOS-MB2,IOS-MB3`; its full
scratch setup/build was **not** rerun. Earlier milestones' full mutant suites
were not rerun; this is a focused patch0034 gate, not a new milestone sign-off.
No physical device or iOS game build was used in this host-only mutation run.

### Patch 0035: CriticalSection access and mutation gate (2026-10-28)

The real lifted PE fixture imports the actual five kernel32 CS APIs. Its 216-case
Release matrix covers eight operation states, three placements, committed controls,
READONLY/NOACCESS/decommit repair or GuestResume, and nested real Interlocked
faults. Final report: `build/hle-critical-section-final/report.json`; all pass,
with unchanged runtime hashes. The shared-helper regression also passes all 67
Interlocked cases. The runtime preflight is a full 24-byte valid-structure contract,
not a Windows oracle for malformed pointers; concurrency and other coverage
limits are recorded in `reference/ios/CRITICAL_SECTION_FINDINGS.md`.

The added `tests/test_ios_critical_section.py` focused gate checks committed Enter,
cross-page protected repair and GuestResume, then an adversarial handler that
repairs page two and revokes page one. Correct execution must fail closed with
the exact lost-access diagnostic; a build failure, generic abort or timeout is
not accepted for that oracle. Its expected values are the declared protection
and no-partial-mutation contract, independently asserted by the guest handler,
snapshot and field/sentinel checks.

| ID | Single planted fault | Result |
|---|---|---|
| IOS-CS1 | Enter omits its preflight | KILLED: protected cases bypass guest handler |
| IOS-CS2 | CS check covers only 8 bytes | KILLED: cross-page owner/recursion protection missed |
| IOS-CS3 | Omit full-range check after guest repair | KILLED: earlier-page revocation no longer fails closed |

The catalog entries use `ios-critical-section`; every mutation applied exactly
once and compiled. Actual `tests/mutate.py` main ran the passing baseline,
replacement/build/test/classification/restoration logic and TSV writer through
an isolated two-object adapter. It reuses the Release build's recorded compiler
and linker commands, compiling kernel32.cpp and hle.cpp serially and linking a
separate dylib; no normal source or runtime is overwritten. No INVALID, timeout,
survivor or equivalent was counted as a kill.

```sh
python3 -I scripts/ios/run_bounded.py --seconds 180 --threads 64 \
  python3 -I build/hle-cs-mutgate/run_gate.py
```

Result: **3/3 KILLED, exit0, 23.07 seconds, peak39 process threads** (serial
compilation; this includes compiler/linker internal threads). Scratch sources and
library restored to unmutated bytes; `identity.json` confirms both normal-tree
hashes unchanged and restoration. Raw local evidence: `build/hle-cs-mutgate/`
`gate.log`, `results.tsv`, `test-{1,2,3,4}.log`, `identity.json`, per-build
commands/logs, and `restored-test.log`. A setup attempt initially failed because
the isolated directory lacked sibling runtime libraries; that was a failed
baseline, never a kill. Sibling dylibs were linked into the isolated directory
before the successful gate. The complete unadapted scratch/milestone mutation
suite was not rerun, and no device/iOS game build was involved.

### Patch 0036: real SDL synthetic touch delivery gate

`tests/test_ios_touch_chain.py` links the pinned SDL 3.4.18 static library and
executes real touch-to-mouse synthesis with relative mode. Production mouse
handler cases and iOS hint statements are extracted, not reimplemented; guest
window mapping/queues are instrumented. The red baseline lost touch motion;
the corrected gate covers same-point taps after guest recenter, drag/release,
touch raw deltas in relative mode, ordinary mouse relative deltas and physical
button coordinates. It also checks a tap outside relative mode. This host gate
does not establish UIKit or signed-device touch acceptance.

Catalog IOS-T1–T4 all KILLED through the actual mutation coordinator with a
focused fixture-build adapter (passing baseline, exact-once replacement,
restoration and expected failure checks). See
`reference/ios/TOUCH_CHAIN_FINDINGS.md` for commands, scope and evidence.

### Native iOS touch controls model

`tests/test_ios_touch_controls.py` checks independent point/gesture/owner state:
ordered tap and box-drag edges, right-command button, cancellation, pan transition
and slow movement accumulation, no click after multi-touch, safe-area/mirror
placement and shared remapped-key ownership. The real iPhoneOS SDK also compiles
`TouchControls.mm` in an isolated arm64/ARC object. These are host gates, not
UIKit delivery or whole-match acceptance.

| Mutant | Expected failure | Result |
|---|---|---|
| IOS-TC1 | command uses right mouse | KILLED |
| IOS-TC2 | cancel releases drag | KILLED |
| IOS-TC3 | slow two finger motion accumulates | KILLED |
| IOS-TC4 | first owner release preserves second | KILLED |
| IOS-TC5 | clamp mirror safe placement | KILLED |

Actual standard coordinator ran its passing baseline, exact-once replacement,
classification, restoration and TSV writer using
`tests/ios/touch_controls_mutation_gate.py`. First mirroring mutant produced a
compile warning/error and was rejected as KILLED-OTHER; the valid replacement
then failed the intended assertion. No compile failure counted as a kill.
Final evidence: `build/touch-controls-mutants-final.log` (5/5, exit 0),
`build/touch-controls-mutation/results.tsv`. The normal coordinator now copies
`platform/` into scratch and the model test uses that copy when invoked there.

### 2026-10-29 touch preferences and refreshed model gate

Production `validatePreferences` executes in a Foundation/Objective-C++ host
fixture with the actual action/binding tables and method body. It covers valid
customization, malformed/immutable nested dictionaries, invalid IDs/types,
nonfinite scale/opacity, bounded positions, language fallback and manual race
fallback. RED: invalid group values survived. GREEN: all assertions pass.

The old TC1/TC3/TC6 replacement strings no longer matched the current gesture
model (3 INVALID, never counted as kills). They now target the current anchor
initialization and extracted pan helper, preserving their intended faults.
`tests/ios/touch_controls_mutation_gate.py` now runs TC1–TC9 and TP1–TP2:
11/11 KILLED with expected assertions; baseline PASS, normal source hashes
unchanged, scratch sources restored. TP1 retains invalid group entries without
an incidental Objective-C exception; TP2 incorrectly keeps a manual invalid
race. The first TP1 candidate caused an exception and was KILLED-OTHER; that
log is retained rather than relabeled. Final evidence:
`build/touch-controls-mutation-validated.log`, `build/touch-controls-mutation/results.tsv`,
`build/touch-controls-mutation/identity.json`. No physical input/visual claim.

### 2026-10-29 compiled game-data startup checks

`test_ios_game_data_validation.py`: seven synthetic-file tests, no owner data,
O2, CommonCrypto SHA256, exact 15-name/lowercase manifest, missing/version errors,
leaf/component/root symlinks, directories/FIFOs, streaming and read-only content/mtime.
`test_ios_game_data_bridge.py` compiles the actual Foundation `VerifyFiles` body:
invalid containers/types, embedded NUL names/hash suffixes and invalid UTF-16
are rejected. Its NUL-name assertion failed before length-preserving conversion.
Both PASS; complete iPhoneOS compile/link and input-stamp/arguments tests PASS.

Standard coordinator: IOS-GD1 hash comparison, GD2 leaf symlink, GD3 regular-file,
GD4 extra manifest, GD5 Foundation byte-length preservation: **5/5 KILLED** at
intended assertions. Normal/scratch identities restored. Initial GD5 SURVIVED
because the fixture read the normal Entry; explicit scratch source override fixed
the harness. Historical log retained, never counted as successful fault detection.
Evidence: `build/game-data-mutation-five-final.log`,
`build/game-data-mutation/results.tsv`, `build/game-data-mutation/identity.json`,
`build/game-data-bridge-red.log`, `build/game-data-bridge-green.log`.
This is startup validation, not transactional import or immutable-file lifetime.

### 2026-10-29 private game-data activation transaction

`test_ios_game_data_import.py`: O2 synthetic-file fixture; 9 tests PASS. First
install consumes candidate via RENAME_EXCL; replacement uses RENAME_SWAP and
retains the entire old directory including saves. Covers separate private/
Documents parents, malformed leaf names, wrong hashes, missing inputs, symlink
candidate/active, regular-file active, and a real EACCES atomic-rename failure
with both original directories still intact. The first fixture compile failed
before the header existed; separate-parent API also failed before implementation.

IOS-GI1–GI5 mutate validation, atomic exchange, same-leaf rejection, active type,
and failed-commit propagation. Standard coordinator now runs GD1–GD5 + GI1–GI5:
10/10 KILLED at intended assertions, three baseline scripts PASS, normal and
scratch identities verified. Evidence `build/game-data-import-nine.log`,
`build/game-data-import-mutation-final.log`, `build/game-data-mutation/results.tsv`
and `identity.json`. Same production header compiled with iPhoneOS26.5/arm64/O2,
iOS18 minimum; `build/game-data-import/check-ios.o`. Existing resource validator
7 tests and full App incremental compile/link also PASS. Activation is not yet
called by the App; Files picker/private-copy orchestration remains separate.

### Private core-copy preparation (2026-10-29, no device)

`python3 -I tests/test_ios_game_data_prepare.py` compiles production header O2;
8 synthetic tests cover exact copying/source bytes and mtime preserved, exclusion
of arbitrary source files, cancellation, byte budget, existing candidate protection,
wrong version, source symlink, traversal and actual RLIMIT_FSIZE write failure.
Logs: build/game-data-prepare-red.log (missing header),
build/game-data-prepare-green.log; SDK compile build/game-data-prepare-ios.log.
Not App UI integration or actual full-disk ENOSPC acceptance.

Standard game-data mutation coordinator: 13/13 KILLED;
`build/game-data-prepare-mutation-final.log`, scratch restored identity verified.

### Full import transaction and optional maps (2026-10-29)

`python3 -I tests/test_ios_game_data_transaction.py`: 11 O2 synthetic tests PASS,
actual production transaction/maps/core/activation code. Covers map bytes/hash,
exclusion of arbitrary files, absent optional Maps, symlink file/root, shared
budget, map and final-boundary cancellation, impossible reserve before mkdir,
corrupt core, depth and 4096-entry bounds. No user source touched.
`python3 -I tests/ios/game_data_mutation_gate.py`: 19/19 KILLED including six new
transaction/maps mutants; all normal/scratch source identity checks true.
Evidence: build/game-data-transaction-{red,green,mutation,ios}.log.
iPhoneOS arm64/iOS16/O2 cross-compile PASS. Not yet App/UI integration.

### Native pre-start import UI (2026-10-29, no physical device)

- Actual Foundation bridge RED/GREEN for normalized manifest handoff: invalid
  manifests rejected, UTF8 byte lengths retained. Resource coordinator 19/19
  KILLED after Entry change (build/game-import-ui-resource-mutation.log).
- Explicit simulator runner:
  `python3 -I tests/test_ios_game_import_ui.py --simulator <SIMULATOR_UUID> --language zh`
  (also en; --out selects retained evidence). iPad Air13 M4 simulator UUID
  5CAB2CEA-3580-4173-A668-E384385CC587; iPhone17 simulator UUID
  637E50D2-C2F0-42CC-BBE2-878BA99D9E2B; both iOS26.5. No physical device used.
  90-second test deadline/32 test-App threads; compile30s/boot180s. Test stops
  only its own synthetic App. Caller may shut down this project's simulator.
- Tests actual UIKit controller with synthetic core+map, NSFileCoordinator,
  transaction, retained save, Start handler and synchronous resume; records
  rectangles/nonoverlap/centering/44pt targets and screenshots before resume.
  Narrow layout red caught unused cancel button; fixed by hiding outside import.
- Standard simulator mutation coordinator:
  `python3 -I tests/ios/game_import_ui_mutation_gate.py --simulator <SIMULATOR_UUID>`
  baseline required, restores source hashes. IOS-GUI1 restores old dispatch-main
  completion; harness reports explicit FAIL main-runloop-completion (not timeout).
- Complete iPhoneOS incremental build and link evidence:
  build/ios-game-import-ui-final-build.log; iOS platform2/94560 functions/registrars
  build/ios-import-ui-final-link-report.json; GameImportUI.mm.o retained in map.
  Actual Ninja Entry/UI compile commands O2/noLTO recorded in
  build/ios-import-ui-compile-flags.json (ObjC++ missing from CMake JSON export).
  Current App not installed/launched this phase. No Files picker or physical
  touch routing acceptance is claimed from direct controller-handler tests.

## iOS build cache selection (2026-10-29)

`python3 -I tests/test_ios_build_settings.py`: cached paths with spaces, matching
and conflicting overrides, incomplete cache, fresh defaults and invalid mode PASS.
Legacy defaults reproduced `cached-settings` failure before the fix.
`python3 -I tests/ios/build_settings_mutation_gate.py`: standard IOS-BC1 ignores
cache → FAIL cached-settings; IOS-BC2 accepts conflict → FAIL conflicting-override.
Both KILLED; source and scratch hashes restored. Final log
build/ios-build-settings-mutation-final.log; earlier KILLED-OTHER retained.
Only configuration parsing tested; no game resources or device calls.

The actual build_game.sh shell path is also run in a synthetic checkout with a
stamp sentinel which exits before CMake. A conflicting existing cache must be
rejected before the sentinel and leave its bytes unchanged. IOS-BC3 deliberately
bypasses the cache in both shell resolver calls; FAIL wrapper-before-stamp.
Final three-mutant gate: build/ios-build-settings-wrapper-mutation.log, 3/3 KILLED.
No real cache or input stamp was changed by this integration test.

## Retained import recovery pagination (2026-10-29)

`python3 -I tests/test_ios_import_recovery.py`: O2 Foundation fixture, 25 retained
directories, symlink/file filtering, newest-first, 12/12/1 pages, extreme index,
date/name and missing-directory error; 10s/8-thread bounded runner.
`python3 -I tests/ios/import_recovery_mutation_gate.py`: standard RC1 cap20,
RC2 oldest-first, RC3 missing page entries all KILLED; identity restored.
`python3 -I tests/ios/game_import_ui_mutation_gate.py --simulator <UUID>`:
GUI1 main-queue starvation and RC4 same-page Next both KILLED with named FAIL,
not timeout; normal/scratch hashes unchanged/restored.
UIKit simulator integration: `tests/test_ios_game_import_ui.py --simulator <UUID>
--language zh|en --out <directory>`. iPad zh/en and iPhone en pass three-page
navigation, cancel, complete synthetic import and Start synchronous return.
Recovery geometry and screenshots retained in build/import-recovery-final-*;
centered bounds and >=44pt footer checked; screenshots reviewed. The simulator
screenshot may preserve portrait device orientation while the App is landscape.
No physical device, Files provider picker or full game acceptance claimed.

## Failed import retry UI (2026-10-29)

Actual UIKit synthetic harness now performs a second import from an empty
folder, verifies active data against the full synthetic manifest after failure,
requires retained Start availability, old save, and synchronous return. The old
implementation produced FAIL failed-retry-preserves-start in
build/import-retry-red.log. iPad en/zh green logs retained. Standard IOS-GUI2
reinstates disabled Start and is KILLED; GUI1/RC4 regression also KILLED (3/3),
build/import-retry-mutation.log. Full iPhoneOS build/link/strict signing refreshed;
this is not physical device or game acceptance.

## Existing verified import entry (2026-10-29)

Synthetic actual UIKit test constructs the controller with verified active data
and requires Start to be available without a redundant import. Semantic red:
build/import-existing-semantic-red.log, FAIL initial-verified-entry. Final
baseline passes and IOS-GUI1/GUI2/GUI3/RC4 are all KILLED (4/4), each with named
failure: build/import-existing-mutation.log. Full iPhoneOS Entry/UI rebuild,
link integrity and strict signing pass; no physical device execution claimed.

## Camera mode snapshot (2026-10-29)

`python3 -I tests/test_ios_touch_mode.py` executes C++20 O2 snapshot tests and
existing selection-count tests under a 10s/8-thread watchdog, plus actual
singlePanAt handler wiring inspection. Covers normal/other/missing modes,
invalid UI, every read failure, identity changes and complete-word wrap bounds.
Missing guard red FAIL other-mode retained. `python3 -I
tests/ios/touch_mode_mutation_gate.py` uses standard mutate coordinator:
IOS-TM1..4 KILLED 4/4, named failures, no timeouts. Normal/scratch SHA identity
recorded. This does not prove game-thread synchronization or physical gestures.
Full cached iPhoneOS build/link/sign passes; no device operations.

## iOS task watchdog session accounting (2026-10-29)

POSIX session membership is the independent contract: setpgid children retain
the session created by start_new_session; unrelated sessions must survive.
Small real subprocesses (one root, one four-thread child) expose Ninja-style
PGID separation without resource stress. Thread breach, timeout, normal root
exit, TERM-resistant residual child and unrelated-process survival are covered.
NaN, infinity and nonpositive timeouts are rejected before command launch.

Red: build/watchdog-session-red.log (thread ceiling + three cleanup failures).
Green: build/watchdog-session-green.log; standard coordinator final baseline
also includes the four invalid-timeout cases. Final gate:
`python3 -I tests/mutate.py --only IOS-WD1,IOS-WD2,IOS-WD3 --timeout 120 --tsv build/watchdog-session-mutation.tsv`.
3/3 KILLED, named failures; build/watchdog-session-mutation.log and
watchdog-session-identity.json bind restored normal/scratch sources.
Deliberately daemonized setsid children are outside the trusted runner contract.
Historical PGID-only build thread peaks undercount compiler groups; build exit
status is unaffected. This test is not a physical-device or game exception gate.

## Read-only guest hover sampler (2026-10-29)

`tests/test_ios_touch_target_sampler.py`: eight synthetic LLDB contracts,
including undefined-before-loaded symbol resolution, actual base, register slots,
target fields, 12-sample cap, wrap rejection without memory access, and read
failure stop/evidence. Initial missing-tool RED; GREEN all eight pass. Actual
committed sampler also completed 12 samples/6 enter-leave pairs in the current
Mac game; no guest calls or target memory writes. TS1–3 standard coordinator:
`python3 -I tests/mutate.py --only IOS-TS1,IOS-TS2,IOS-TS3 --tsv build/touch-target-sampler-mutation.tsv`.
3/3 KILLED (named symbol, bounds and ceiling failures), no timeout/other kills.
Logs: build/touch-target-sampler-{red,green,mutation}.log. These are diagnostic
tests; automatic contextual commands and physical touch remain unaccepted.

## Host StormLib prefix resolution (2026-10-29)

`tests/test_ios_host_stormlib.py`: temporary fixture paths independently assert
packaged/local-host/Homebrew priority, directory rejection, missing dependency
path diagnostic. On this Mac, actual native install `--help` and a minimal
packaged copy with the real pinned host library both load successfully. Both
kit recipes include the helper and pass bash-n. Final normal run10 checks;
scratch mutation baseline does not have the ignored host library and skips the
two real-library smoke checks, retaining eight hermetic checks. HS1–3 standard
gate KILLED3/3 with named expected failures (host prefix, kit priority, file
type). build/host-stormlib-{red,green,mutation}.log. No full kit or installer
run, input mutation or device operation is claimed.

## 2026-10-29 Selection word address bounds (no device)

- `test_ios_touch_mode.py` compiles the production selection helper with `-O2`. Independent guest address arithmetic requires each 4-byte read to start at or before `0xfffffffc`: player+0x34 implies player<=0xffffffc8; selection+0x10 implies selection<=0xffffffec. Six formerly accepted out-of-range pointers now return unknown without attempting the field read; the two last-valid endpoints remain readable.
- Red: `build/touch-selection-bounds-red.log`, `FAIL player-word-wrap`. Green: `build/touch-selection-bounds-green.log`, all mode/selection/handler checks PASS.
- Standard mutation gate `tests/mutate.py --only IOS-TSB1,IOS-TSB2 --tsv build/touch-selection-bounds-mutation.tsv`: 2/2 KILLED with named `player-word-wrap` / `selection-word-wrap` checks, no survivors. Log `build/touch-selection-bounds-mutation.log` (7.12s, peak4 session threads). No guest memory writes, original input semantics unchanged.

## Target-event discriminator (2026-10-29, no device)

`test_ios_touch_target_sampler.py` independently seeds event+8=1a0066 and
requires that field in the JSON diagnostic. Red named event-discriminator;
green9 checks PASS. Standard IOS-TS1..4 KILLED4/4, including TS4 deliberately
reading event+34 instead of +8. build/touch-target-event-kind-{red,green,
mutation}.log / mutation.tsv. Actual12-sample Mac receipt under
 game/attempts/host-touch-event-kind-20261029 confirms event type1a0066;
synthetic and debugger results do not prove contextual touch behavior.

## World-entry target snapshot (2026-10-29, no device)

`test_ios_touch_target_sampler.py`: final13 checks PASS; separate red
world-event-abi/world-target-identity observed. Independent synthetic Ctx ABI,
float32 bit patterns, raw fields, target identity, exact world-entry symbol and
unknown-phase rejection join existing bounds/error/ceiling tests. Standard
IOS-TS1..7 KILLED7/7, no survivors: new TS5 swapped coordinates, TS6 wrong entry,
TS7 wrong target identity offset; existing TS4 now mutates shared discriminator
read. build/touch-world-event-{green,mutation}.log / mutation.tsv. Actual12-row
host-touch-world-identity-20261029 receipt uses final exact tool hash; no input
or exception semantics acceptance is inferred from a debugger snapshot.


### iOS read-only target relationship diagnostic, 2026-10-29

`python3 -I tests/test_ios_touch_target_sampler.py`: 29 checks PASS.
`python3 -I tests/mutate.py --only IOS-TR1,IOS-TR2,IOS-TR3,IOS-TR4,IOS-TR5,IOS-TR6,IOS-TS1,IOS-TS2,IOS-TS3,IOS-TS4,IOS-TS5,IOS-TS6,IOS-TS7 --tsv build/touch-reference-mutation.tsv`: KILLED13/13.
TR1 sign-mask -> reference-secondary-sign-mask; TR2 generation -> reference-generation;
TR3 slot tag -> reference-free-slot; TR4 relation pointer -> relation-pointer-indirection;
TR5 zero mask -> relation-zero-mask-valid; TR6 owner virtual -> relation-unknown-owner-virtual.
Existing TS1–7 all remain KILLED. No survivors/timeouts/invalid final results.
Fixed original x86 instructions independently supply expected resolver/layout values.
Real Mac diagnostic12 rows and hash receipt in host-touch-relations-20261029,
30.72s/84 threads; no devices, automatic commands or SEH acceptance claimed.


### iOS picker stopped-thread diagnostic

`tests/test_ios_touch_picker_sampler.py`: 10 independent synthetic checks from
original 126a argument setup, including no-hit/output bounds, nested/thread
matching and explicit return-breakpoint disable. Standard `tests/mutate.py`
IOS-PK1..6 all KILLED; `build/touch-picker-mutation.{log,tsv}`. PK1/3 first
KILLED-OTHER from missing wrong-path addresses; added poison fixture entries
then reran all6 with expected named failures. Real Mac final12returns/zeroerrors
and matching source receipts in `game/attempts/host-touch-picker-fixed-20261029/`;
first run stopped on duplicate return callback and is retained. Read-only
sampling does not validate contextual input, iPad or guest exception semantics.


Picker reinstall follow-up: eleven checks PASS; IOS-PK1–7 all KILLED with
expected labels (`build/touch-picker-reinstall-mutation.{log,tsv}`). New PK7
reproduces leaving old callback handles armed across install/reset. Seven
sequential offline touch suites exit0, each with90s subprocess timeout;
`build/offline-touch-final-regression.{json,log}`. No production game or device
acceptance follows from these diagnostic tests.


Typed dispatcher sampling: target sampler32checks PASS; TD1 wrong event class,
TD2 wrong object offset andTD3 wrong entry all KILLED. ExistingTS1–7/TR1–6
rerun together:16/16 KILLED, build/touch-dispatch-all-mutation.{log,tsv}.
TS7 initially INVALID due duplicate source match; scoped to world branch and
reran full set. Actual current-source Mac12samples/one thread/zeroerrors in
host-touch-dispatch-typed-20261029. No production contextual input acceptance.


Target sampler reinstall:33synthetic checksPASS after failing red;
IOS-TD4 leaves an old callback armed and is KILLED with expected
`target-reinstall-retires-breakpoints`. TD1–4+TS1–7+TR1–6 all17KILLED,
`build/touch-target-reinstall-all-mutation.{log,tsv}`; picker11checksPASS.
No production input/runtime/SEH or device acceptance inferred.


Touch provenance: native gesture model and extracted production ObjC++ event
emission compile with -O2/-flto; fixed SDL3.4.18/HLE chain compiles with -O2.
TO1 loses completed-tap identity, TO2 marks box-drag as tap, TO3 makes every
native SDL edge clicks=1: all3 KILLED with their cataloged failure labels.
Logs build/touch-tap-origin-final-mutation.{log,tsv}; previousTC/TP11/11
KILLED in touch-tap-origin-prior-mutation.log. Chain explicitly proves clicks0
and1 retain WM_LBUTTONDOWN/UP+coordinates and physical clicks2 remains
WM_LBUTTONDBLCLK. This is input provenance groundwork, not guest contextual
command recognition, UIKit delivery or physical-device acceptance.

Qualification sampler:16checksPASS. QA1 wrong fourth argument, QA2 overflowing
stack, QA3 falsified return, QA4 wrong entry allKILLED; PK1–7 rerun together,
11/11KILLED in build/touch-qualification-final-mutation.{log,tsv}. Real current
sampler observed hpea/htow DC and ngol/LTlt0 with smartD0003 on fixed Mac game;
see TOUCH_TARGET_FINDINGS.md for receipts and limits. Read-only diagnostic,
no production smart-tap, runtime exception or device acceptance claim.


### IOS touch preference persistence — 2026-10-29

Actual production save/load/validation/reset methods execute with Foundation
NSUserDefaults in an isolated random suite. Independent writer/reader processes,
-O2 -flto; external10s/8thread watchdog each. Custom position, hidden icon,
English/handedness, scale/opacity, Human theme, binding/group values survive;
restored nested dictionaries remain editable and reset persists while retaining
language. No UIKit or device lifecycle claim. Existing preference validation
and localization regressions PASS.

| Mutant | Fault | Expected/observed | Result |
|---|---|---|---|
| IOS-PS1 | Save discarded | persisted custom position | KILLED |
| IOS-PS2 | Wrong preference version key | persisted custom position | KILLED |

Standard coordinator tests/ios/touch_persistence_mutation_gate.py; logs
build/touch-persistence-{green,mutation,validation-regression,language-regression}.log.
Normal source unchanged and scratch restored, recorded identity.json.

## iOS BC fallback (2026-10-29)

Production decoder hand-computed vectors and extracted actual GPU allocation/upload methods pass -O2/LTO. GPU sink records calls/bytes; does not prove rendering. `tests/ios/bc_fallback_mutation_gate.py`: IOS-BCF1 transparent endpoint, BCF2 alpha nibble, BCF3 opaque sentinel, BCF4 short pitch, BCF5 unsupported allocation, BCF6 raw compressed upload: all 6 KILLED at intended checks. Logs `build/bc-fallback-mutation-final.log`, results/identity under `build/bc-fallback-mutation/`; source unchanged and scratch restored. 40-patch replay and complete iPhoneOS build/link/sign PASS. Source pointer length unavailable in existing API; no source-length safety claim.

BC decoder ASan+UBSan (-O2, nonrecovering) fixed-vector/bounds run PASS, build/bc-decode-sanitized.log. Aggregate no-device regression:25 host test scripts PASS; simulator-only import UI invocation rejected missing explicit simulator argument and is NOT counted. Detailed exits in build/no-device-{regression-20261029,extra-regression}.json. Mac cached complete target build PASS; no game launch from that build.


## 2026-10-29 Typed click diagnostics (host only)

`test_ios_touch_target_sampler.py`:39 checks PASS. New click phase uses original
6F381F30 ABI, distinct active/normal mode, bounded typed reads. Independent
x86 6F37C18D establishes class1A0065 target+38 rather than class64+30.
CL1 wrong entry, CL2 modal identity, CL3 click routing, CL4 shared target
offset: all KILLED at named checks. Focused standard gate also reruns
TD1–4/TR1–6/TS1–7/QA1–4/PK1–7:32/32 KILLED, baseline PASS, scratch
restored/source unchanged. Evidence build/touch-event65-{red,green}.log and
build/touch-click-sampler-mutation.log. No production runtime change or
physical-device test; actual left dispatch remains under investigation.


## 2026-10-29 Raw button diagnostic boundary

43 target-sampler checks PASS. Raw event400500C8 +14 button/+24,+28
coordinates uses original6F3983E0 independently of world hover. RB1–3
all KILLED; prior32 diagnostics also KILLED, total35/35. Initial ambiguous
TS5 match was INVALID and excluded until corrected rerun. Commands:
`python3 -I tests/test_ios_touch_target_sampler.py` and
`python3 -I tests/ios/touch_sampler_mutation_gate.py`. Logs
build/touch-raw-phase-green-final.log and touch-raw-phase-mutation-verified.log.
Full Mac sample12 alternating1/4 records without hover fields; does not
validate contextual command conversion or optimized iOS fault recovery.


### iOS guest input ring provenance candidate (no device, 2026-10-29)

- Original6F6C6040/60B0/6130 independently decoded; actual Mac28-row trace:
  11ring pairs, timestamp updates, wrap and6alternating raw buttons. This is
  ordinary input diagnostics, not a complete match or touch integration.
- tests/test_ios_touch_queue_provenance.py:14hand-computed checks, actual C++
  candidate-O2/LTO plus ASan/UBSan; external10s/8thread bound.
- Standard IOS-TQP1 timestamp, TQP2 consume-once, TQP3 overflow discard,
  TQP4 unknown/physical overwrite, TQP5 edited payload, TQP6 reset:6/6KILLED,
  no survivors/INVALID; scratch restored and real source hash unchanged.
  build/touch-queue-mutation.log and build/touch-queue-mutation/identity.json.
- Scope: sidecar is not linked into App and has no guest hooks/native token
  carrier yet. No claim of contextual gather/attack or full runtime recovery.

### iOS nested dispatch provenance candidate — 2026-10-29

24 optimized O2/LTO ASan/UBSan host checks PASS; iPhoneOS O2 compile only PASS.
IOS-TQP7 unknown nested callback must mask outer token, TQP8 nested scope must
restore outer token, TQP9 token must not leak after return: all KILLED by the
named runtime assertions. Existing TQP1–6 rerun: all KILLED. Full final gate
build/touch-dispatch-mutation-final.log,11.58s/9 total session threads, exit0;
identity.json confirms real header unchanged/scratch restored. The test uses
ld_classic after the default-linker run exceeded the16-thread bound. No change
to production App link; no full runtime GuestResume or device evidence.

### Native gesture envelope (2026-10-29, host only)

IOS-NTE1–8, IOS-TO3 and IOS-T1–4: 13/13 KILLED by expected assertions, `build/native-touch-mutation-final.log`. O2/LTO real pinned SDL event test; O2/LTO ASan/UBSan actual message queue fixture. No device or contextual command acceptance. Initial TO3 compile failure excluded and corrected before rerun.

### Native MSG export and callback lifecycle (2026-10-29, host only)

0042: IOS-NMX1 address, NMX2 seven-word snapshot, NMX3 unknown overwrite,
NMX4 identity mint, NMX5 bounded capacity; IOS-NCB1/2 outer scope restore,
NCB3 default nested callback mask, NCB4 guest-thread isolation; IOS-NMW1 enqueue
mint, NMW2 PutMsg export, NMW3 DispatchMessage callback transport. These12 and
prior13: final25/25 KILLED by named expected assertions, no INVALID/OTHER.
Log build/native-touch-exports-single-owner-mutation-verified.log; all listed
source hashes unchanged and scratch restored in native-touch-mutation/identity.json.
Initial compiler rejection and wrong first-failure assertion are retained in
intermediate logs and excluded. O2/LTO ASan/UBSan fixtures use actual runtime
bodies, with instrumented memory/dispatch only; fixed SDL event test remains.

Full actual Mac runtime process.cpp O2/no-LTO plus self-authored lifted PE
O2/LTO scalar-memory prototype:25/25 provenance/SEH/GuestResume/real ExitThread
stack restoration and mapping-release cases PASS, including postfault token
restore. build/native-message-full-runtime-stack-release-final.log. Before
runtime-owned central TLS, DSO callback modes16/17 failed (preserved log).
Mode16 token41→handler0→repaired callback41; mode17 escaping continuation0.
This does not prove cross16-byte atomics, whole-game exception recovery,
write-restore detection, guest input ring integration or contextual commands.
Full iOS App relink/platform/94560function/map/strict-sign checks PASS; no device.

### Existing manifest replace runtime boundary (2026-10-29)

Self-authored generated guest leaf/nonleaf functions wrapped through the fixed
lifter's existing replace directive:25/25 actual-runtime cases PASS O2/LTO,
including direct/indirect/HLE callback and normal/unwind/repeated GuestResume.
Command:python3 -I tests/test_ios_fault_runtime.py --prototype --lto
--native-touch --wrapped-functions --thread-exit --output-dir <isolated-dir>.
Original unwrapped control25/25 PASS. Generated code byte-identical after two
definition renames, table unchanged:build/native-ring-replacement-identity.json.
Scratch test-driver negative control removes leaf observation (retains original
execution); successful build then all25 named WRAPPED count checks fail.
No runtime/lifter production behavior changed; no guest ring or device claim.
Logs:native-ring-replacement-isolated.log, native-ring-original-runtime.log,
native-ring-skip-observer-mutant.log. Initial bit64 counter expectation failed
because continuation explicitly calls leaf a second time; corrected from the
assembly rather than changing execution or suppressing a check.


2026-10-29 game-ring integration: tests/test_ios_touch_game_queue.py108assertions
(O2/LTO ASan/UBSan; real generated enqueue/dequeue, shim pump/dispatcher);
tests/ios/touch_game_queue_mutation_gate.py7/7expected runtime kills. Validator
retained-body and lift-before-output preflight regression PASS. Actual runtime
replacement scalar prototype25/25PASS. Full iOS/Mac link, iOS8symbols/platform2/
94560table/strict signature PASS; fresh11moduleHARDPASS and repeat242cppidentity.
Mac wrapped BootyBay renders/selection/gold500→540; LLDB attach timeout is NOT
queue-trace acceptance. Detailed scope and evidence:ios/TOUCH_QUEUE_INTEGRATION.md.
No physical device operations, contextual orders or whole-game SEH acceptance.
Final independent Mac O2 queue-boundary run:44.23s/36threads, watchdogexit0,
normal input and gold500→540 screenshot verified; game intentionally-15. Current
compiler database confirms3affectedTUs/targetO2/noLTO. No full-match acceptance.

2026-10-29 native test input: tests/test_ios_native_test_input.py executes the actual production parser with pinned SDL3.4.18 atO2/LTO,14assertionsPASS; origin/release mutations2/2expected assertion kills. Queue108assertionsPASS. ActualMac map trace shows native tokens1/2 accepted by real game dispatcher and ordinary click0;24.35s/36threads, controlledSIGTERM, not a match/clean-exit proof. FulliOS link/static integrity/signaturePASS, no device operation. Evidence:STATUS.md native lightweight provenance section and build/native-test-input-*.

2026-10-29 target observers:tests/test_ios_touch_target_bridge.py actual observers/shim original callees,6assertions per enabled/disabled mode plus exact scoped rowsPASS, O2/LTO/ASan/UBSan. Full11module freshHARDPASS, only2definition renames in1TU. ActualMac token1/2 reaches real raw-handler and picker; distinct coordinate targeting NOT accepted because Mac harness retained old cursor. FulliOS link/signaturePASS; no device operation. Evidence:STATUS.md and build/touch-target-bridge-*.

2026-10-29 native coordinates: production decoder preamble plus actual motion/button handlers under pinned SDL, host-native and iOS testmodesPASS; host red failed expected coordinate assertion. ActualMac native token1 picksngol andtoken2 pickshpea, ordinaryclick0;24.54s/35threads, intentional termination. Target observer also logs original vtable/field30 and tests exactvalues. parser14/queue108 regressionsPASS. FulliOS link/signPASS; no automatic orders or fullmatch acceptance.


## iOS contextual touch and layout — 2026-10-29

- `tests/test_ios_touch_context.py`: bounded ownership/worker/resource/alliance,
  stale refs/cycles/limits; actual TouchGameTarget.cpp wrapper with stub picker,
  native-only provenance, fresh friendly target, cached EBX/raw button coherence,
  original ABI, event/frame restoration, modal guard, tree mask restoration.
  O2 + ASan/UBSan; wrapper additionally LTO. Logs touch-context-tree-green.log.
- `tests/ios/touch_context_mutation_gate.py`: IOS-CTX1..9 all KILLED in
  touch-context-tree-mutations-final.log. Earlier2 INVALID duplicate-string
  selectors corrected to unique branch expressions; not counted as kills.
- Existing target bridge, controls, mode, preferences all PASS in
  build/touch-context-tree-{target,controls,mode,preferences}.log.
- Air actual3-test session cached-branch: camera/selection, individual layout
  drag/hide/cold relaunch, contextual gold gather;157.84s,21threads,PASS.
  Screenshots manually reviewed: gold500→550/mine12500→12450, reverse pan,
  pinch geometry and persisted position. Enemy attack and tree gather remain
  unaccepted; final tree-mask binary installed but device disconnected midtest.


## 2026-10-29 direct camera displacement

- Original TFT middle drag independently observed in true Mac BootyBay:
  120 one-pixel samples at60Hz move scene approximately120px inversely to
  camera. Evidence game/attempts/camera-middle-oracle-window; not Air evidence.
- tests/test_ios_touch_controls.py: O2/LTO PASS, subpixel stream, anchor/down/move,
  immediate lift, cancellation, second-finger rebase and pinch release ordering.
- IOS-TC3 updated from obsolete direction-mask mutation to lost subpixel movement;
  expected FAIL active pan preserves slow subpixel diagonal motion without deadband.
- IOS-TC10 wrong middle→left button: expected anchor assertion, KILLED.
- IOS-TC11 missing middle release: expected immediate lift assertion, KILLED.
- touch_controls_mutation_gate: IOS-TC1..12, IOS-TP1..2 all14 KILLED;
  build/touch-direct-pan-mutations.log; scratch/production hashes restored.
- Pointer, mode, context bridge, native event and Foundation preference regression
  PASS in build/touch-direct-pan-{pointer,mode,context,native-event,preferences}.log.
- Full iPhoneOS App rebuilt/link verified/signed; device unavailable prevents new
  install and UIKit/camera smoothness validation. No full-match claim.

- Final lift coordinate regression first failed in touch-direct-pan-end-red.log;
  fixed by consuming finite final coordinate before release. IOS-TC12 discards
  final coordinate: KILLED. Revised full App rebuilt and signed.


## 2026-10-29 full tree picking filters

- Original game live query oracle236(left) versus212(right), request3, recorded
  context-tree-pick-mask-mac. Updated production-wrapper fixture uses these
  values, returns tree only for right mask; no expected values from mask code.
- touch-tree-flags-red.log FAIL tree pickup under old clear20; green and
  touch-tree-full-filter-final-tests.log PASS O2/LTO/ASan/UBSan.
- IOS-CTX9 retained full-mask removal, IOS-CTX10 restores only-clear20 defect;
  expected native worker tree picker includes destructibles, both KILLED.
  All10 context mutants KILLED in touch-tree-flags-mutations.log.
- Mac complete generated/runtime integration observed real tree object and
  lumber150→210: game/attempts/context-tree-full-filter-mac;70s/35threads.
  Air unverified, match not completed. User Hero tests remain unmodified by us.

- Final Mac gold regression: native farmer→mine,500→650, context-gold-full-filter-mac;52s/35threads, resource screenshot viewed. No resource/game-state modification. Final iOS link/sign PASS (94,560 guest functions), not installed because Air unavailable.

- Air test05 fixture now requires readable positive selection and sends a single
  Mac-proven canopy tap before resource-cycle screenshots. Runner build/sign
  PASS in touch-tree-full-filter-acceptance-build.log; device test unexecuted.

## 2026-10-29 continuous camera gestures

- Reproduced long-pan-to-pinch failure in touch-pan-pinch-red.log; translation-dominant baseline rebasing fixes it without discarding slow span accumulation.
- Reproduced dropped final two-finger centroid in touch-multi-end-red.log; first lift now consumes final finite coordinate before middle release.
- O2/LTO production model PASS: touch-pan-pinch-green.log. IOS-TC13/14/15 respectively remove baseline rebase, reset span every callback, and drop final centroid; all KILLED. Entire focused gate17/17 KILLED: touch-pan-pinch-mutations.log.
- Full iPhoneOS App rebuilt, link verified94560 generated functions, signed: touch-pan-pinch-{ios-build,link,sign}.log. Air unavailable; no device success claimed.

## 2026-10-29 pinch back to pan

- Failure first observed in touch-zoom-pan-red.log: zooming remained latched until fingers lifted. Translation-dominant switch now resumes original middle drag at last zoom position; minor drift remains zoom.
- O2/LTO green plus final gate20/20 KILLED (touch-zoom-pan-mutations-final.log). TC16 disables switch, TC17 uses stale origin, TC18 removes drift threshold. Initial catalog had duplicate match for TC13 and unused-variable compilation failure for TC16; retained raw initial log, corrected catalog, reran full gate successfully.
- Full App rebuilt/link verified/signed. Acceptance runner builds/signs; camera selection assertion now requires positive readable selection. Device execution blocked by Air unavailable, not counted as acceptance.

## 2026-10-29 native camera HLE chain

- Added120 native middle-drag motion samples at(+0.25,-0.125) against extracted production HLE handlers and pinned real SDL3.4.18. Guest recenter between every sample; verifies final absolute230,185 and raw cumulative(+30,-15), no contextual tap. O2 PASS, touch-camera-chain-green.log. This is host backend evidence, not UIKit/device smoothness.
- IOS-T5 overwrites fractional remainder; IOS-T6 filters native raw delta. Both detected by cumulative displacement assertion. Existing T2/T3 mutation strings updated for native-button envelope branch. Initial gate had2 INVALID matches, not acceptance; final touch-camera-chain-mutations-final.log6/6 KILLED.

## 2026-10-29 direct-device launch delimiter

- Direct devicectl launch with -- -loadfile recorded guest-arguments3 and displayed menu, despite valid map. Platform previously forwarded leading launcher separator to Windows command line. Only argv1 standalone -- is now consumed; later guest -- and existing sandbox host-option rejection remain unchanged.
- ios-launch-delimiter-red.log reproduces; optimized header test green. New GA1 omission/GA2 internal stripping mutants2/2 KILLED in ios-launch-delimiter-mutations-verified.log. Intermediate harness missing copied fixture and assertion-marker classification failures preserved, not counted as acceptance.
- Complete App build/link/sign and Air install passed (ios-launch-delimiter-* logs). Device screenshot ios-launch-delimiter-air-map.png reviewed: real Booty Bay terrain, Human peasants and HUD. XCTest automatic touch remains blocked before execution by system authentication; map launch does not prove touch or match acceptance.

## 2026-10-29 actual UIKit emission regression recovery

- test_ios_touch_event_origin.py failed before compilation because it still ended extraction at removed camera: method. Bound production movePointer:/mouse: extraction at singlePanAt: and removed obsolete fixture stub.
- Actual Objective-C++ methods now also execute middle camera begin, fractional (+0.25,-0.125) motion, held-button state and idempotent cancellation through SDL recording sink. O2/LTO PASS: build/touch-event-origin-current.log. No UIKit/device delivery claim.
- Existing full native transport gate25/25 KILLED: build/touch-native-current-mutations.log, with restored-source identity checks. Local gesture, malformed preferences, Foundation persistence/localization, contextual picker and real SDL HLE chain tests also passed this checkpoint.

- Observer bridge regression also exposed a stale fixture: current diagnostics read request kind/filter words, but its sparse memory omitted both. Added original request3/flags236 fixture words; production remains unchanged. O2/LTO/ASan/UBSan actual-wrapper test passes with tracing both enabled/disabled, unwind restoration and exact target rows: build/touch-target-bridge-current.log.
- Picker/target sampler, qualification capability/body regressions PASS: build/touch-remaining-local-regression.log. Queue production bridge/provenance, mode/selection and pointer tests also passed; no device gesture claim.

## 2026-10-29 simultaneous camera lift

- Existing UIKit loop reproduced loss of half final translation when both fingers end together: touch-simultaneous-end-red.log. New endMany samples all final coordinates before ordered release; UIKit uses one batch. O2/LTO green covers final centroid, reversed finger identities, no replay, single tap provenance and ignored unknown finger.
- IOS-TC19 removes complete final batch sampling; killed at exact centroid assertion. Complete focused gate21/21 KILLED: touch-simultaneous-end-mutations.log. Actual Objective-C++ emission regression passed. Full iPhoneOS App compile/link/strict-sign/install passed,94560 guestfunctions,platform2; device gesture effect remains unverified.

## 2026-10-29 replacement finger after pinch

- Existing model deterministically reproduced stale zoom state after one finger is lifted/replaced: touch-replacement-finger-red.log. New pair resets zoom latch and uses fresh centroid; O2/LTO green verifies first pan anchor300→301 rather than old150→301, subsequent pinch and no final click.
- IOS-TC20 removes only new-pair zoom reset; exact regression assertion kills it. Full model/preferences gate22/22 KILLED: touch-replacement-finger-mutations.log. Complete App rebuilt/link verified/signed/installed to Air; this does not certify UIKit delivery or perceived smoothness.

### Air UIKit selection readiness — 2026-10-29

Test-only change: retain nonempty real guest selection requirement but poll accessibility for up to5seconds after native tap (guest queue + refresh asynchronous). Original immediate read failed; trace subsequently selected-count=1 and screenshot showed farmer. Rebuilt/signed runner and focused test05 passed on Air M4: `build/air-tree-selection-ready-20261029.log` (78.47s, peak21 watched hostthreads). Reviewed resource-cycle4 shows lumber180 vs150 start and originalpicker LTlt + TOUCH_CONTEXT raw-original-right. No production semantic change/new mutant needed. Prior full touch model22/22 and native transport25/25 gates reused unaffected. First test04 directgold screenshots500→550,620; its treepoint missed and is not counted as successfultree. Fullmatch remains unaccepted.

### Air economy/layout and enemy production wrapper — 2026-10-29

Air layout persistence and native training tests completed in air-layout-economy-20261029 (140.51s, peak21 watched hostthreads). Reviewed screenshots prove worker training500→425 gold / population5→6. The old farm placement was invalid despite test PASS; corrected to independently observed open(.74,.53), where actual construction spent80gold/20wood and showed scaffold. Observation runner was killed before completion; farm completion remains unaccepted. Corrected test03/test04 runner build/sign passed; these modified cases not rerun.

Production TouchGameTarget wrapper tests now cover owned nonworker enemy original-right ABI, event/picker/provenance restoration, allied left selection, and unchanged physical mouse. O2/LTO/ASan/UBSan PASS: touch-enemy-production-bridge.log. Existing full context mutation gate freshly10/10 KILLED: touch-context-post-air-mutations.log (22.20s/11 watched hostthreads). No runtime semantics changed, existing focused mutants reused. Device enemy attack remains unverified.

### Read-only resource evidence — 2026-10-29

New host checker fails closed for missing, duplicate, malformed, nonnumeric and lowconfidence HUD OCR; ignores tooltip cost regions, checks explicit resource deltas only. Five deterministic tests pass; red logs preserve absent-tool and malformed-input failures. Optimized Swift Vision reader builds; metadata orientation8 from actual XCTest PNG is honored and ROI-local coordinates converted. Existing Air screenshot pairs prove expected training/gold/tree/farm-start deltas; invalid farm negative returns1. See reference/ios/HUD_EVIDENCE.md and build/hud-*-evidence.json. These checks do not access a device or establish completed construction/match acceptance. No runtime behavior change; runtime mutation requirement unaffected.

Native XCTest resource assertions prepared: actual shared Swift reader-O host test7/7 (five Air screenshot values, corrupt bytes, lostorientation). test03 requires training cost/population plus farm cost/supplycap+6; tests04/05 require actualgold/lumber growth. iPhoneOS runner build/signPASS with2jobs,2.29s/peak56 buildtoolthreads (not gameworkers); modified tests not run on device. Logs hud-native-host-evidence.log, hud-assertion-acceptance-final-build.log. Current App remains previously installed code; no production behavior change or device action.

### Native text Backspace — 2026-10-30

Actual production sendKey/backspaceText compiled by test_ios_touch_event_origin.py with O2/LTO; recorded events assert exactly one BACKSPACE down/up pair targeting window7. IOS-TEXT5 omit-down and IOS-TEXT6 omit-up both KILLED; full IOS-TEXT1–6 gate 6/6 KILLED (build/air-resume-text-mutations.log). Touch model and native text encoding fresh PASS. Air installed full O2/noLTO App confirms bs30abc→bs30ab, no file-list selection leakage: build/air-bs-insert.png and air-bs-deleted.png. No existing save overwritten. This closes this edit action only, not complete gameplay acceptance.

### Native pinch emission and guest transport — 2026-10-30

Production Objective-C++ outputs runs under O2/LTO: signed vertical wheel ticks, SDL normal direction, touch origin/window and last logical pointer, plus destroyed-window rejection. Actual HLE wheel case is now included in pinned SDL3.4.18/O2 chain fixture: ticks2/-3 become DirectInput240/-360 and signed WM_MOUSEWHEEL high words, zero/missing-window are silent, no contextual-tap metadata. Host-native branch also PASS. Logs build/air-pinch-emission-regression.log, air-pinch-hle-chain.log, air-pinch-host-native.log. IOS-ZOOM1 direction inversion, IOS-ZOOM2 missing live-window guard, IOS-ZOOM3 dropped120 factor all KILLED (build/air-zoom-mutations.log/tsv). No production semantics changed. Air camera visual effect remains unverified; current screenshot proves XCTest TouchID authorization prompt, not a game touch failure.


### Keyboard/finger coexistence

`tests/test_ios_touch_controls.py` now requires finger gestures with a connected
keyboard while preserving overlay-hide assertions. New
`tests/test_ios_touch_device_filter.py` compiles the actual RFGameGesture
initializer with a recording UIKit boundary at O2/LTO and asserts Direct-only
input. This does not emulate actual UIKit delivery. Registry mutants IOS-KT1
(keyboard disables recognizer) and IOS-KT2 (indirect pointer admitted) both
KILLED in build/keyboard-touch-mutations.log/tsv. Initial KT2 SURVIVED because
the new fixture read the normal source instead of the mutation scratch path;
fixed scratch selection, reran both baselines and mutants, and retained the
final results. Production SDL emission regression PASS at
build/keyboard-touch-emission-regression.log.

## Hero terrain tap regression — 2026-10-30

Original pinned picker 6F397900 returns 2 for terrain; raw caller 398654/398657 routes it to 398660 and copies event button at3986A2. Existing native context bridge required a nonzero object target, so it never translated terrain. Added terrain-only owned-selection authorization after full list validation, guarded by normal mode and native provenance. It retains original dispatch and restores event on return/unwind.

Red: build/hero-ground-red.log fails `owned hero ground tap dispatches original right move`. O2/LTO ASan/UBSan green: hero-ground-green.log. Physical terrain clicks, unowned selection, spell-target mode, ally selection and prior resource/enemy behavior covered. IOS-GROUND1 plus existing IOS-CTX1–10 freshly11/11 KILLED: build/hero-ground-mutations-verified.log and hero-ground-mutations.tsv. Initial tree mutants survived because the shim only counted right routing; tightened to independently require picker object result1 rather than terrain2, then reran all baselines/mutants. Original observer regression PASS: hero-ground-observer-regression.log. This is boundary-fixture evidence, not actual movement acceptance.


2026-10-30: ios-touch-context adds own-structure assist/repair routing, worker
versus hero and own-unit guards, physical mouse and modal target preservation.
IOS-BUILD1/2/3 killed; existing IOS-GROUND1 and IOS-CTX1–10 killed with new rule.
ios-touch-controls adds active/background/uninstalled display wake policy;
IOS-WAKE1 killed. O2/LTO plus context ASan/UBSan fixtures pass. UIKit lifecycle
wiring is additionally compiled by full iPhoneOS App; physical screen brightness
requires device observation and cannot be asserted from the pure predicate.

## 2026-10-31 native launcher

Python zipfile fixtures independently define stored/deflate, data-descriptor and
nested-directory ZIP contents. Host tests check exact output bytes and reject
CRC damage, traversal, absolute/drive/backslash paths, duplicate/case collisions,
symlinks, excessive output and cancellation. Loopback socket tests check the
HTTP response, random-token route, duplicate lengths, oversized bodies, exact
stored bytes and bounded stop/join during an incomplete upload. No game inputs.

`tests/ios/launcher_mutation_gate.py` uses the common registry via
`tests/launcher_mutants.py`: IOS-ZIP1 CRC, ZIP2 output budget, ZIP3 traversal,
LAN1 request budget, LAN2 session route — **5/5 KILLED** in
`build/launcher-mutations/results.tsv`. The first LAN budget mutant survived
because an empty oversized body later timed out and also returned 400. The test
now supplies a complete oversized body, proving rejection at the request budget;
it kills the mutant without weakening production checks.

Actual UIKit imports a nested Python-created ZIP with synthetic required inputs
and map, verifies/activates them, preserves prior save, navigates all recovery
pages, rejects invalid retry without disabling verified data, then returns through
Start. Both languages on dedicated iPad/iPhone simulators pass. Native-view renders
and separate simulator captures are retained in `build/launcher-{pad,phone}-*`
and `build/launcher-ui-en-final`. Rectangle checks reject horizontal overflow and
control collisions; the compact iPhone's controls fit the checked landscape view.

The existing UIKit mutation gate was extended with the new headers/art/fixture
input. IOS-GUI1 now targets the import completion block specifically (the upload
callback also uses CFRunLoopPerformBlock). GUI1/2/3 and RC4 remain **4/4 KILLED**;
`build/game-import-ui-mutation/identity.json` proves normal source unchanged and
scratch restored. Full iOS link/symbol inspection is recorded separately; these
checks do not prove real-device import, game startup, or a complete match.

## Five-page launcher — 2026-10-31

Production UIKit tests now cover all five pages, Home import/ready/busy routing,
six bilingual help sections, official website action target, all 12 offline legal
entries and full-original reader contents. Tests scroll license buttons into
visible bounds before tapping and verify Back preserves the list offset. Initial
missing navigation assertion failed; cache omission reproduced
`license-back-offset expected=40 actual=0`, then passed with cached pages.

Final iPad/iPhone zh/en runs: `build/launcher-pages-{pad,phone}-{zh,en}/result.json`,
all PASS, bounded 32-thread test-App ceiling. Three license origin/hash/config
tests PASS. Command: `python3 -I tests/test_ios_launcher_licenses.py`.
`python3 -I tests/ios/game_import_ui_mutation_gate.py --simulator
A1D7923D-1C84-4CA6-8556-8CEECB5BF034` killed **8/8**: new IOS-LP1..4
(Home routing, navigation, original text, reading position), plus existing
IOS-GUI1..3 and IOS-RC4 (completion/retry/reopened verified data/recovery).
Evidence: `build/launcher-pages-mutations.log`,
`build/game-import-ui-mutation/results.tsv` and `identity.json` (normal source
unchanged and scratch restored). Synthetic data and native UIKit renders prove
launcher behavior only, not real-device game execution.

## iOS touch catalogue and runtime options — 2026-11-02

Focused optimized tests execute the production joystick model, Foundation palette /
preferences methods, telemetry arithmetic and real pinned SDL-to-HLE pointer chain.
O2+LTO is used for small native arithmetic/persistence tests; the complete iOS App
actually uses O2 without LTO. `tests/ios/runtime_settings_mutation_gate.py` runs
serially with per-test timeouts. Final result: **14/14 KILLED**, no INVALID or
surviving mutants. Normal source unchanged and scratch restored, recorded in
`build/runtime-settings-mutation/identity.json`. Full expected/observed failures:
`build/runtime-settings-mutation/results.tsv`; log
`build/touch-settings-verified/mutation-all.log`.

| Mutant | Expected failing assertion | Observed |
|---|---|---|
| IOS-CAT1 | joystick deadzone | KILLED, exact assertion |
| IOS-CAT2 | joystick cancel releases key | KILLED, exact assertion |
| IOS-CAT3 | invalid joystick sample releases key | KILLED, exact assertion |
| IOS-CAT4 | reserved control enables its group | KILLED, exact assertion |
| IOS-CAT5 | adding control leaves reserve neighbors hidden | KILLED, exact assertion |
| IOS-RTS1 | inverted mouse positive | KILLED, exact assertion |
| IOS-RTS2 | touch direction preserved | KILLED, exact assertion |
| IOS-RTS3 | present count | KILLED, exact assertion |
| IOS-RTS4 | elapsed frame and CPU rates | KILLED, exact assertion |
| IOS-RTS5 | elapsed frame and CPU rates | KILLED, exact assertion |
| IOS-RTS6 | inverted physical relative mouse | KILLED, exact assertion |
| IOS-RTS7 | inverted physical raw deltas | KILLED, exact assertion |
| IOS-PS1 | runtime options survive process restart | KILLED, exact assertion |
| IOS-PS2 | runtime options survive process restart | KILLED, exact assertion |

The existing preference gate was updated for the new runtime-options header and
rerun: 2/2 KILLED (`touch-settings-verified/persistence-gate.log`). Two real Air
XCTest runs pass: `testSettingsAndPaletteOnRealMap` and
`testRuntimeOptionsPersistAndDisable` (`row-test.xcresult`, `options-test.xcresult`).
They verify actual settings toggles, hide/restore, numerical telemetry, saved
layout and cross-process option persistence in the complete App on Booty Bay.
They do not prove hardware mouse feel or a complete match. Prior failed UI click
runs are retained; final full-row controls fix the observed hit-target failure.

## 2026-11-02 system-owned thermal policy

- Requirement from user: no additional application thermal frame cap; iOS owns thermal management. `thermalFrameLimit` returns zero for nominal/fair/serious/critical and unknown states. Existing foreground idle-wake behavior remains covered.
- `python3 -I tests/test_ios_touch_controls.py`: red with the old policy, green with system policy under -O2/-flto. `build/system-thermal-{red,green}.log`.
- `python3 -I tests/mutate.py --only IOS-THERMAL1 --timeout 30 --tsv build/system-thermal-mutation.tsv`: baseline PASS, restoring a 30FPS cap KILLED by `system manages thermal pressure without app frame cap`; scratch restored.
- Complete arm64 iPhoneOS App build/link/sign/install PASS; no new runtime device test PASS: device locked. This change does not override system/display synchronization or guest game timing.

## 2026-11-02 movable controls and model-top original command popup

Focused production model/bridge/extracted runtime helper PASS at O2 with
ASan/UBSan (`build/popup-final-test.log`). Independent reference: original TFT
509260/514840/514820 current animation extent, original 4x3 CGrid and 4E6C80
world-camera output; game-derived audit stays ignored/local. Mutation gate
`python3 -I tests/ios/command_popup_mutation_gate.py`: **19/19 KILLED**, no
INVALID/survivors, exact expected assertions below. Normal sources unchanged and
scratch restored (`build/command-popup-mutation/identity.json`).

| Mutant | Expected and observed failure | Result |
|---|---|---|
| IOS-POPUP1 | FAIL four columns three rows row-major indexing | KILLED |
| IOS-POPUP2 | FAIL selection generation captured | KILLED |
| IOS-POPUP3 | FAIL changed command page invalidates old command | KILLED |
| IOS-POPUP4 | FAIL 750ms deadline enforced | KILLED |
| IOS-POPUP5 | FAIL replay rejected | KILLED |
| IOS-POPUP6 | FAIL capture limited to four Hz | KILLED |
| IOS-POPUP7 | FAIL unselected object cannot anchor | KILLED |
| IOS-POPUP8 | FAIL selection changed during readback cannot publish | KILLED |
| IOS-POPUP9 | FAIL foreign owner rejected | KILLED |
| IOS-POPUP10 | FAIL all context and pointer/key state restored | KILLED |
| IOS-POPUP11 | FAIL original move down up and key state | KILLED |
| IOS-POPUP12 | FAIL release normal mode anchors selected target | KILLED |
| IOS-POPUP13 | FAIL insufficient roof clearance never flips over building | KILLED |
| IOS-POPUP14 | FAIL perspective roof uses highest projected corner | KILLED |
| IOS-POPUP15 | FAIL zoom distance updates roof | KILLED |
| IOS-POPUP16 | FAIL rotated model uses all eight corners | KILLED |
| IOS-POPUP17 | FAIL bridge uses actual model roof not tapped center | KILLED |
| IOS-POPUP18 | FAIL current sequence extent restores animated building popup | KILLED |
| IOS-POPUP19 | FAIL current sequence extent restores animated building popup | KILLED |

Production UIKit simulator checks pass in zh/en: all 41 actions and 7 utilities
(including settings/collapse/editor/group tabs) draggable and saved, catalogue
centered clear of default controls, title drag/close/reopen, reconstruction,
extreme displacement and rotation-size clamping. Twelve original command slots
remain 44 pt; real local worker/hall captures render above their model roof plus
calibrated half-centimeter clearance. Logs/screens: `build/movable-simulator-final-{zh,en}.log`, `build/touch-layout-ui-A1D7923D-{zh,en}/`. The harness invokes
production pan handlers and stubs guest/SDL boundaries: it does not prove physical
gesture arbitration or run the complete game in the simulator.

Actual Mac game captures on Booty Bay confirm selected worker/hall produce valid
command snapshots (`popup-hall-final.log`, `popup-worker-final-capture.log`).
Latest iPhoneOS O2/no-LTO object compiles pass; latest complete App relink remains
deferred below startup-disk 10 GiB safety threshold. No iPad operation this request.
Recovery/limits: `reference/ios/TOUCH_LAYOUT_POPUP.md`.


### 2026-11-02 contextual popup visibility follow-up

IOS-POPUP20 restores the collapsed-shortcuts exclusion in a scratch overlay.
The production UIKit test must fail with `hidden fixed controls must retain
contextual popup`; baseline zh/en PASS and mutant KILLED, with normal source
unchanged and scratch restored. Gate:
`python3 -I tests/ios/command_popup_visibility_mutation.py --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 --fixtures build/popup-local-ui-fixtures`.
Logs: `build/popup-air-runtime/ui-targets-mutation.log` and
`build/popup-visibility-mutation/{result.json,baseline.log,mutant.log}`.

The same production UIKit harness also checks all12 worker/hall popup targets
via window hit-testing and native button press/release/cancel handlers with
fixed controls visible and collapsed. Correct slot/frame forwarding is checked
at the queue boundary; full game/physical touch is explicitly not claimed.
Fresh O2+ASan/UBSan bridge/helper regression PASS in
`build/popup-air-runtime/popup-final-recheck.log`; real Air logs prove valid
peasant selection, ROI capture and visible UIKit geometry, but no system screen
capture or real popup command acceptance yet. External auth blockers and the
unsigned latest diagnostic artifact are recorded in `ios/TOUCH_LAYOUT_POPUP.md`.

The scoped staged-source run additionally passes zh/en and kills IOS-POPUP20
without the other dirty feature changes. `REFROZEN_TOUCH_SOURCE` selects the
staged source directory for both baseline and mutation. Source hashes and
scratch restoration are in the gate receipt; logs use `scoped-*` as above.


### 2026-11-02 popup temporary-state recovery

`python3 -I tests/test_ios_command_popup.py`: production bridge/helper and model
PASS under O2+ASan/UBSan. New regression fails against the previous clear-on-
invalid-state code, then passes after preserving only the selected anchor.
Tests cover target mode, grid rebuild, repeated recovery without re-picking,
invalid image/queued-command rejection, selection change/generation and
non-revival of discarded anchors. `build/popup-air-runtime/transient-{red,green,precommit}.log`.

`python3 -I tests/ios/command_popup_mutation_gate.py`: 21/21 KILLED, no
INVALID/survivors; preexisting19 plus the two below. Source/scratch hashes
verified in `build/command-popup-mutation/identity.json`; original full output
retained in `build/popup-air-runtime/transient-mutation.log`.

| Mutant | Expected and observed failure | Result |
|---|---|---|
| IOS-POPUP21 | FAIL normal selection restores popup without another pick | KILLED |
| IOS-POPUP22 | FAIL temporary mode cancels outstanding command | KILLED |

Complete iOS relink/platform/registrar checks PASS; Mac game F10/Escape
re-captures selected peasants without a second pick. These are bridge/link
results, not Air visual/production-command acceptance. Separate IOS-POPUP20
UIKit evidence remains valid and is not included in this21-mutant count.


### iOS popup overlay suspension (2026-11-02)

Production C++ bridge O2+ASan/UBSan RED/GREEN;22/22 C++ model/bridge/helper
mutants KILLED (`build/popup-air-runtime/suspension-mutation.log`). New UIKit
production-bridge mode also demonstrates RED/GREEN through actual UI handlers,
then passes zh/en; the old fixture-only stub could not test bridge state loss.

| Mutant | Expected/observed failure | Result |
|---|---|---|
| IOS-POPUP23 | FAIL same selection restores after overlay suspension without another pick | KILLED |
| IOS-POPUP24 | settings close restores production popup without repick | KILLED |

IOS-POPUP23 restores destructive clear-on-disable. IOS-POPUP24 restores the
releaseInputs dismissal and runs with `--production-bridge` in the separate
UIKit gate. Existing IOS-POPUP20 also KILLED. Both gate receipts record normal
source hashes unchanged and scratch restored; no INVALID or survivors. See
`build/popup-visibility-mutation/result.json` and
`build/command-popup-mutation/identity.json`. Scope is integration behavior with
guest-memory/GPU boundaries doubled, not Air gameplay acceptance.


### 2026-11-02 Winsock transport, IOCP and AcceptEx

VERIFIED: production socket/file/IOCP sources, actual O2+ASan/UBSan, no LTO,
real loopback UDP/TCP. Latest serial gate **55/55 KILLED**, each at its expected
assertion; no survivors, invalids or timeouts. 159.73 seconds, peak22 total
process threads. Evidence: `build/lan-investigation/progress-full-mutation.log`,
`progress-mutation-results.tsv`, `progress-mutation-identity.json`. Normal sources
unchanged and scratch restored. This supersedes the earlier47/47 gate after
patches0054–0057; original earlier failed/invalid runs remain retained.

| Mutant | Expected and observed assertion | Result |
|---|---|---|
| IOS-SOCK1 | FAIL startup required | KILLED |
| IOS-SOCK2 | FAIL Windows sockaddr ABI | KILLED |
| IOS-SOCK3 | FAIL empty nonblocking recv WSAEWOULDBLOCK | KILLED |
| IOS-SOCK4 | FAIL UDP truncation WSAEMSGSIZE | KILLED |
| IOS-SOCK5 | FAIL discovery delivered by real unicast | KILLED |
| IOS-SOCK6 | FAIL invalid IPv4 peers rejected before network access | KILLED |
| IOS-SOCK7 | FAIL peer parser deduplicates | KILLED |
| IOS-SOCK8 | FAIL peer count bounded at sixteen | KILLED |
| IOS-SOCK9 | FAIL peer text bounded at 1024 bytes | KILLED |
| IOS-SOCK10 | FAIL UDP loopback bind | KILLED |
| IOS-SOCK11 | FAIL failed connect is exceptional not readable or writable | KILLED |
| IOS-SOCK12 | FAIL failed connect is exceptional not readable or writable | KILLED |
| IOS-SOCK13 | FAIL select preserves failed connect SO_ERROR | KILLED |
| IOS-SOCK14 | FAIL canonical deduplicated peers | KILLED |
| IOS-SOCK15 | FAIL empty restores broadcast | KILLED |
| IOS-SOCK16 | FAIL NULL host lookup resolves local name | KILLED |
| IOS-SOCK17 | FAIL empty host lookup resolves local name | KILLED |
| IOS-IOCP1 | FAIL listener socket associated with IOCP | KILLED |
| IOS-IOCP2 | FAIL per-socket pending queue capped at sixty-four | KILLED |
| IOS-IOCP3 | FAIL total outstanding operations capped at1024 | KILLED |
| IOS-IOCP4 | FAIL queued completions retain bounded credits | KILLED |
| IOS-IOCP5 | FAIL each canceled operation drains once | KILLED |
| IOS-IOCP6 | FAIL event low bit suppresses completion packet | KILLED |
| IOS-IOCP7 | FAIL event wait progresses suppressed socket completion without IOCP dequeue | KILLED |
| IOS-IOCP8 | FAIL pending read resets previously signaled event | KILLED |
| IOS-IOCP9 | FAIL cancel status and shared handle release | KILLED |
| IOS-IOCP10 | FAIL submitted write completion dequeued once | KILLED |
| IOS-IOCP11 | FAIL submitted write completion dequeued once | KILLED |
| IOS-IOCP12 | FAIL socket OVERLAPPED success status | KILLED |
| IOS-IOCP13 | FAIL real socket completion dequeued | KILLED |
| IOS-IOCP14 | FAIL pending status and no synchronous bytes | KILLED |
| IOS-IOCP15 | FAIL pending status and no synchronous bytes | KILLED |
| IOS-IOCP16 | FAIL existing overlapped file write | KILLED |
| IOS-IOCP17 | FAIL blocking accept cannot stall unrelated IOCP wait | KILLED |
| IOS-IOCP18 | FAIL synchronous UDP ReadFile reports WSAEMSGSIZE | KILLED |
| IOS-IOCP19 | FAIL overlapped UDP ReadFile reports WSAEMSGSIZE | KILLED |
| IOS-IOCP20 | FAIL overlapped write reaches real peer before IOCP dequeue | KILLED |
| IOS-IOCP21 | FAIL event wait progresses suppressed socket completion without IOCP dequeue | KILLED |
| IOS-IOCP22 | FAIL queued application packets cannot starve network progress | KILLED |
| IOS-ACCEPT1 | FAIL mswsock provided DLL is loadable | KILLED |
| IOS-ACCEPT2 | FAIL pending target cannot be reused | KILLED |
| IOS-ACCEPT3 | FAIL receive length waits for actual data | KILLED |
| IOS-ACCEPT4 | FAIL remote address uses actual peer port | KILLED |
| IOS-ACCEPT5 | FAIL accept uses listener completion key | KILLED |
| IOS-ACCEPT6 | FAIL accept pending status | KILLED |
| IOS-ACCEPT7 | FAIL pending accept preserves synchronous byte output | KILLED |
| IOS-ACCEPT8 | FAIL short address block rejected | KILLED |
| IOS-ACCEPT9 | FAIL accept requires real listening socket | KILLED |
| IOS-ACCEPT10 | FAIL accept address pointers and lengths | KILLED |
| IOS-ACCEPT11 | FAIL accept preserves target options before context update | KILLED |
| IOS-ACCEPT12 | FAIL accept context inherits real listener options | KILLED |
| IOS-ACCEPT13 | FAIL update accept context | KILLED |
| IOS-ACCEPT14 | FAIL unmapped accept address output fails completion | KILLED |
| IOS-ACCEPT15 | FAIL accept pending queue capped at sixty-four | KILLED |
| IOS-ACCEPT16 | FAIL accept preserves target nonblocking mode | KILLED |

Reproduce serially: `python3 -I tests/test_winsock_lan.py`,
`python3 -I tests/test_winsock_iocp.py`, `python3 -I tests/test_winsock_acceptex.py`,
`python3 -I tests/test_ios_lan_settings.py`; then
`python3 -I scripts/ios/run_bounded.py --seconds 600 --threads 32 python3 -I -u tests/ios/winsock_lan_mutation_gate.py`.
Fixed-runtime ordered patch replay and limits: `ios/LAN_IOCP.md`.
Full Mac Booty Bay room hosting is OBSERVED on the earlier0053 build; same-host
client UDP bind fails. Latest0057 Mac runtime and complete iPhoneOS App build/link
PASS (`progress-{mac,ios}-build.log`, `progress-ios-link.json`), but no new game
launch, Air deployment, peer discovery/join, synchronized map or LAN match
acceptance. This gate does not prove physical popup visibility.


## iOS ground-item pickup — focused gate

Original CItem RTTI/constructor and original left/right picker filters are the
independent expectations; see `ios/ITEM_PICKUP.md`. Actual model O2 and production
wrapper O2/LTO/ASan/UBSan pass. Isolated staged-source baseline PASS and 5/5
intended kills: `build/item-pickup/scoped-mutation.log`; scratch identity confirms
restoration. This gate alone does not prove a live hero inventory transaction; the separate
Air scroll pickup and walk-back transactions are documented in `ios/ITEM_PICKUP.md`.

| Mutant | Required failing assertion | Observed |
|---|---|---|
| IOS-ITEM1 | owned hero item tap uses original right pickup | KILLED |
| IOS-ITEM2 | owned hero picker matches original right filters | KILLED |
| IOS-ITEM3 | foreign hero cannot order item pickup | KILLED |
| IOS-ITEM4 | native worker tree picker includes destructibles | KILLED |
| IOS-ITEM5 | untagged physical left unaffected | KILLED |

Reproduce: `python3 -I tests/ios/item_pickup_mutation_gate.py`.


## 2026-11-03 TestFlight 4 integration gate

Fresh optimized production/model checks and isolated scratch fault injection:

| Registry / gate | Observed result | Raw evidence |
|---|---|---|
| IOS-WORK1–11 | 11/11 KILLED | build/worker-task-mutation/results.tsv |
| IOS-CHEAT1–12 | 12/12 KILLED | build/game-cheats-mutation/results.tsv |
| IOS-ITEM1–5 | 5/5 KILLED | build/item-pickup/mutation/results.tsv |
| IOS-POPUP1–19,21–23,25–26 | 24/24 KILLED | build/command-popup-mutation/results.tsv |
| IOS-POPUP20,24 (UIKit) | 2/2 KILLED | build/popup-visibility-mutation/result.json |
| IOS-TC1–23, IOS-TP1–2 | 25/25 KILLED | build/touch-controls-mutation/results.tsv |
| Runtime settings gate | 16/16 KILLED | build/runtime-settings-mutation/results.tsv |
| IOS-NAME1–4, IOS-RALLY1–3 | 7/7 KILLED | build/player-rally-mutation/results.tsv |

POPUP25/26 exercise right-button forwarding through production bridge and original
Win32 helper; TC22/23 reject left-button substitution and duplicate release.
RALLY1's expected assertion now names the earlier structure-tree rally failure:
all owned selections already use the right picker after the hero pickup change.
Worker gate now copies the complete production header graph and runs its fixture
under REFROZEN_ROOT, fixing an incomplete snapshot without relaxing assertions.
Source identity/scratch restoration receipts retained beside each TSV. Baseline
and final logs in build/testflight-004-checks. Chinese/English production UIKit,
synthetic resource+map import, O2 complete-App link and 11-module validator PASS.
These are not new live-device skill-autocast, LAN peer-match, or full-match proof.

## Current camera transport checks (2026-11-03)

`tests/ios/touch_camera_mutation_gate.py`: 8/8 exact KILLED, production unchanged and scratch restored (`build/touch-camera-mutation/identity.json`). IOS-CAM1 catches reversed stick key mapping; IOS-CAM2 catches missing panel cancellation; CAT1–3 catch deadzone/cancel/invalid samples; TO3 catches tap provenance; ZOOM1/2 catch wheel sign/window lifetime. Production Objective-C++ handlers are extracted into an O2+LTO Foundation recording fixture. This does not prove UIKit touch delivery or actual camera movement. Live camera acceptance compiled/signed but device automation authentication timed out before any game action. See `reference/ios/CAMERA_CONTROL_TESTS.md`.

## 2026-11-03 selection camera follow

O2+LTO production bridge/model and original four generated camera/coordinate bodies PASS (lower-callee fixture). Expected arithmetic centroid, half-life50/75% vectors and split-frame equality are independently calculated; original cdecl/stdcall verified against local generated bodies. IOS-FOLLOW1–17: all intended KILLED; centroid, owner, suspension, cadence, targeting, Ctx/scratch restoration, cancel epoch, original ABI, smoothing/teleport, pan/joystick unlock, pinch preservation, suspension without input polls. `build/camera-follow-mutation/{results.tsv,identity.json}`; baseline and each raw test retained. Source unchanged and scratch restored. UIKit zh/en PASS, full iOS O2/no-LTO compiled/linked. Live device follow unverified; see ios/CAMERA_FOLLOW.md.


## 2026-11-03 inventory, text and hardware gate

Original pinned TFT inventory/target command disassembly supplies slot/frame and
button expectations; gestures/visibility follow the explicit user requirements.
O2/LTO model, production bridge and original-helper ASan/UBSan tests PASS.
22/22 model/bridge/hardware exact kills in
`build/inventory-touch-mutation/results.tsv`; all production identities unchanged
and scratch restored (`identity.json`). No survivors/invalids counted as passes.

| Mutant | Required failure (observed exact KILLED) |
|---|---|
| IOS-INVENTORY1 | FAIL inventory tap arms drop without item use |
| IOS-INVENTORY2 | FAIL early inventory drag never uses or drops |
| IOS-INVENTORY3 | FAIL second finger and lifecycle cancel inventory |
| IOS-INVENTORY4 | FAIL hold then drag releases drop target |
| IOS-INVENTORY5 | FAIL nonfinite inventory point rejected |
| IOS-INVENTORY6 | FAIL empty inventory cannot arm drop |
| IOS-INVENTORY7 | FAIL item generation included in inventory lease |
| IOS-INVENTORY8 | FAIL hidden inventory rejected |
| IOS-INVENTORY9 | FAIL sixth inventory slot usable |
| IOS-INVENTORY10 | FAIL owner rejects expired inventory transaction |
| IOS-INVENTORY11 | FAIL owner rejects changed inventory reference |
| IOS-INVENTORY12 | FAIL inventory dispatch consumes pending request |
| IOS-INVENTORY13 | FAIL inventory tap reaches original right slot |
| IOS-INVENTORY14 | FAIL inventory drag never targets HUD |
| IOS-INVENTORY15 | FAIL inventory wrong window rejected |
| IOS-INVENTORY16 | FAIL repeated enabled refresh preserves sampled inventory |
| IOS-INVENTORY17 | FAIL either hardware device hides shortcuts |
| IOS-INVENTORY18 | FAIL touch defaults and explicit hardware override |
| IOS-INVENTORY22 | FAIL six actual inventory frames and slot order |
| IOS-INVENTORY23 | FAIL six actual inventory frames and slot order |
| IOS-INVENTORY24 | FAIL empty world geometry rejected |
| IOS-INVENTORY19 | FAIL original refusal never emits stray ground move |

Actual production UIKit+bridge: IOS-INVENTORY20 catches loss of direct inventory
gestures,21 catches failure to hide shortcuts for hardware,25 catches missing
Return Input press/release. Each baseline0, mutant1, expected assertion observed,
production unchanged and scratch restored:
`build/popup-visibility-mutation/result-IOS-INVENTORY20-IOS-INVENTORY21.json`
and `result-IOS-INVENTORY25.json`; raw logs alongside. Chinese/English UIKit
PASS in `build/inventory-final-review/{input-ui-zh,input-ui-en}.log`.
24 pre-existing popup regressions re-run and KILLED:
`build/inventory-popup-regression-mutation.log`.

Reproduce: `python3 -I tests/ios/inventory_touch_mutation_gate.py`; UIKit:
`python3 -I tests/ios/command_popup_visibility_mutation.py --simulator
A1D7923D-1C84-4CA6-8556-8CEECB5BF034 --fixtures <local-fixtures>
--only IOS-INVENTORY20,IOS-INVENTORY21,IOS-INVENTORY25`.
Pinned SDL3.4.18 keyboard/WM/DirectInput and mouse queue fixtures pass; physical
Bluetooth is UNVERIFIED. Full iPhoneOS App linked/signed locally, not installed
in this phase. Live original game evidence and scope: `ios/INVENTORY_TOUCH.md`.

Latest target-confirmation repair extends the same inventory gate to **32/32
intended KILLED**, with production unchanged and scratch restored. Raw final
`build/inventory-continuation/paced-mutation.log`, TSV and identity receipt in
`build/inventory-touch-mutation/`. IOS-INVENTORY19 now expects original target
completion after the deferred mode transition; independent refusal coverage
remains in the bridge test. Additional faults:

| Mutants | Observed assertion coverage |
|---|---|
| 26–29 | original controller class, target branch, lease identity during targeting, changed item before deferred queue |
| 30–35 | target motion/40ms interval, balanced down/up, physical gesture exclusion, queued cancellation epoch, cancellation before press |

Final actual SDL production chain passed in host and iOS conditionals; pinned
keyboard chain passed freshly in `build/inventory-continuation/current-keyboard-chain.log`.
Final production UIKit/bridge zh/en passed in `keypad-ui-{zh,en}.log` there.
Mac full-game drop→pickup→original Keypad7 use was visually reviewed, separate
from fixture passes. The 78-second diagnostic ended under its watchdog and is
not complete-match, physical touch, native iOS keyboard or Bluetooth proof.


## Inventory review continuation — intended 39/39 kills

`build/inventory-continuation/review-mutation-confirmed.log` completes 39/39
intended KILLED (no KILLED-OTHER). `build/inventory-touch-mutation/results.tsv`
and `identity.json` confirm production unchanged and scratch restored.

New checks 36–42 cover production FitRect/FramePoint round trips (pillarbox,
letterbox, scaled source), queued and active keyboard cancellation, revoked
leases, changed item generation, 750ms expiry and original target controller.
RED logs `review-red-{coordinate,keyboard,guard,queued}.log` precede fixes;
GREEN `review-green-{chain,queued,bridge}.log` and `review-host-final.log` cover
the actual SDL handler and O2/ASan/UBSan production bridge. ID37's final
expected assertion is the earliest keyboard-invalidates-unconsumed-envelope
check; an earlier KILLED-OTHER run is superseded, not counted as intended.

Actual UIKit/production bridge `review-fitted-ui-{zh,en}.log` passes off-center
source targets through both bar orientations and 2x Retina. These fixtures
cannot certify physical Bluetooth, system keyboard presentation or gameplay.
Complete Mac game `build/inventory-complete-snapshot` separately proves normal
drop → same item picked up → original Keypad7 use, using screenshots and all
six copied inventory slots. The diagnostic's earlier snapshot helper returned
no snapshot for an empty inventory; its false flag was not a targeting failure.
The test-only adapter now exposes valid empty copied slots without guest writes.

### 2026-11-03 native-text fixture boundary recheck

The text-only fixture formerly extracted every handler preceding SDL decoding,
including newly added inventory target handlers without their window/state
boundaries. Its compile failure is preserved in
`build/inventory-continuation/text-local-recheck/test_ios_native_text_event.py.log`.
It now compiles the exact production text-dispatch block with the same HWND/Post
boundary, leaving target cancellation to the existing full-chain tests.
Fresh O2/LTO pinned-SDL text queue PASS; IOS-TEXT1 (corrupt WM_CHAR byte) and
IOS-TEXT2 (accept ordinary keys as committed text) both precisely KILLED in an
isolated source copy. Source/scratch equality and raw output are recorded in
`mutation-results.json` and per-mutant logs in that directory. No production
runtime change or weakened assertion. Text session and encoding also exit0.


## Real UIKit camera integration — 2026-11-03 local only

`tests/ios/touch_camera_uikit_mutation_gate.py` executes the actual production
UIKit overlay with the production popup bridge, at O2 on the dedicated
simulator. Its explicit UITouch/SDL/guest boundaries do not qualify as physical
iOS acceptance. Baseline passes; all four exact faults are KILLED:

| Fault ID | Injected defect | Intended assertion |
|---|---|---|
| CAM-UI-BATCH | deliver paired movement sequentially | paired translation never pinches/clicks |
| CAM-UI-RELEASE | omit final held mouse release | lifecycle releases middle exactly once |
| CAM-UI-STICK | map right stick to Left | actual joystick right down/up and neutral |
| CAM-UI-ZOOM | invert emitted SDL wheel | matching native pinch zoom direction |

Raw logs and restored source/scratch hashes:
`build/touch-camera-uikit-mutation/{results,identity}.json`.
The test observes final SDL events as well as gesture outputs so lifecycle
releases that bypass `outputs:` are counted. An earlier trace-only failure was
corrected at the observation boundary; production code is unchanged.
Fresh eight-fault camera gate remains 8/8 exact KILLED in
`build/inventory-continuation/camera-model-mutation-current.log`.
Six focused optimized host regressions all exit0 in `camera-final-focused.json`.
The old emission fixture extraction was narrowed before `sourcePoint:` after
its independently reproduced UIKit-type compile error. Original assertions
and all eight relevant mutation kills are retained.


## Native UIKit text prompt — 2026-11-03 simulator only

O2 production `ShowGameText` is compiled into the isolated UIKit fixture with
`tests/test_ios_touch_layout_ui.py --text-prompt`. Chinese and English pass
on the explicit dedicated simulator. Assertions cover original NukeHour,
first-responder focus, enabled Done for valid ACP input, disabled Done for
empty/oversized/unencodable text, and no commit while editing.

`tests/ios/touch_text_uikit_mutation_gate.py` runs an unmodified baseline and
three isolated exact mutations. All are KILLED at the intended assertion:

| ID | Injected defect | Expected failure |
|---|---|---|
| TEXT-UI-NAME | replace original text with worldedit | focuses with original name |
| TEXT-UI-VALIDATE | enable Done unconditionally | rejects invalid or oversized input |
| TEXT-UI-FOCUS | resign focus after presenting | focuses with original name |

Logs: `build/inventory-continuation/text-prompt-{zh,en}-final.log` and
`text-prompt-mutation.log`; per-fault logs, `results.json`, `identity.json` in
`build/touch-text-uikit-mutation`. Production unchanged / scratch restored.
UITextField normalizes assigned `A\nB` to `A B` before EditingChanged; this
UIKit behavior has a separate assertion. Raw control-byte rejection remains
covered by the unchanged host encoder tests. The original failed assumption is
retained in `text-prompt-normalization.log`, not silently waived.

`text-session-checkpoint-recheck.log`, `text-encoding-checkpoint.log`, and
`text-bridge-checkpoint.log` cover session, encoding and actual guest wrappers.
This fixture does not test tapping Done/Cancel, visible software keyboard,
physical Bluetooth or full game behavior. Screenshots were inspected; only the
native focused field is proven at this checkpoint.


## Production hardware refresh — dedicated simulator, 2026-11-03

VERIFIED at the UIKit/production-refresh boundary only: `--production-bridge
--hardware-refresh` exercises actual `Refresh()` at `-O2`, no LTO. Test-only
GameController class-method boundaries model keyboard, mouse, both, then none;
SDL window and read-only map-present values are isolated stubs. No game runtime
or physical Bluetooth is claimed. Both languages pass; screenshots retain only
the clickable settings gear with hardware, restoring touch shortcuts on detach.
Every transition releases held Ctrl exactly once; explicit show-with-hardware,
finger surface, collapse control, map exit are checked. All swizzled methods
are restored in finally. Production sources and shipped hardware policy unchanged.

`build/hardware-refresh-zh.log` (App peak28),
`build/hardware-refresh-en-final.log` (App peak7), and fresh ordinary production
bridge `build/hardware-regression-layout-zh.log` (App peak9) all exit0.
Five isolated faults are precisely KILLED in
`build/touch-hardware-uikit-mutation/{results,identity}.json`: keyboard ignored,
mouse ignored, transition omits key release, overlay hides settings with hardware,
and finger gesture disabled with hardware. Source identities unchanged/restored.
External mutation runner peak16 threads, exit0; simulator App ceiling32.

```sh
python3 -I scripts/ios/run_bounded.py --seconds 100 --threads 32 \
 python3 -I tests/test_ios_touch_layout_ui.py \
 --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 \
 --fixtures build/popup-local-ui-fixtures --language en \
 --production-bridge --hardware-refresh
python3 -I scripts/ios/run_bounded.py --seconds 450 --threads 32 \
 python3 -I tests/ios/touch_hardware_uikit_mutation_gate.py \
 --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 \
 --fixtures build/popup-local-ui-fixtures
```


## Native chat shortcut — simulator/Mac only, 2026-11-03

VERIFIED: eight host text faults exact KILLED, exit0/16.26s/peak22 in
`build/chat-native-text-mutation.log`; IOS-CHAT-BYTES fails “chat rejects128
bytes”, IOS-CHAT-ACP fails “chat bounds encoded bytes not characters”. Six prior
encoding faults remain in the same run. The standalone registry is imported
by tests/mutants.py; focused gate is tests/test_ios_text_mutations.py.

CHAT-UI-OPEN/CANCEL/SEND each exact KILLED on the explicit simulator at O2/noLTO.
OPEN removes native editor dispatch; expected “input button opens native editor
directly”. CANCEL sends Return instead of Escape; SEND sends Escape instead of
Return. Both fail exact “chat ordered Return Escape bytes Return”. Baseline
passed first; isolated copies only; production unchanged/scratch restored in
`build/touch-chat-uikit-mutation/{results,identity}.json`.
Confirmed runner exit0/115.19s/peak21: `build/chat-uikit-mutation-confirmed.log`.
The earlier classification failure is preserved, not counted as a kill.

Fresh final zh/en chat interactions pass (`build/chat-final-{zh,en}.log`,
App peaks28/22). Eight focused regressions exit0 in
`build/chat-focused-final/results.json`; ordinary full production bridge UI
passes in `build/chat-full-ui-current.log`. Native keyboard screenshot and
original Mac chat consumer evidence are explained in ios/CHAT_INPUT.md.
This fixture supplies SDL/guest/hardware boundaries and does not prove full
simulator gameplay, physical Bluetooth, device chat or optimized SEH.

```sh
python3 -I scripts/ios/run_bounded.py --seconds 600 --threads 64 \
 python3 -I tests/ios/touch_text_uikit_mutation_gate.py --chat \
 --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 \
 --fixtures build/popup-local-ui-fixtures
```


### Chat guards and failed enqueue — simulator only

VERIFIED: five further exact kills in
`build/touch-chat-edges-uikit-mutation/{results,identity}.json` and
`build/chat-edge-mutations.log` (exit0/239.25s/outerpeak15).
CHAT-UI-WINDOW removes live-window guard: “chat dead-window guard emits no
Return”. CHAT-UI-MODAL removes presented-controller guard: “chat modal guard
emits no Return”. CHAT-UI-VALIDATE substitutes generic encoding limit: “128
encoded bytes cannot send”. CHAT-UI-PARTIAL continues into submit after byte
rejection; CHAT-UI-ABORT sends Return instead of Escape: both fail “chat rejected
byte cancels without submit”. All production identities unchanged, scratch restored.

Actual UIKit Send/Cancel with injected second-byte rejection, first accepted A,
and original key ordering are asserted; no game runtime or physical device.
The runner additionally rejects total0 XCTest results even when xcodebuild
returns0; original zero-case evidence retained as described in ios/CHAT_INPUT.md.
No production behavior changed in this follow-up.

Final independent en/zh guard cases and ordinary English chat / generic Chinese editor all exit0; exact one-test xcresult gate active. Logs: chat-edge-final-{en,zh}, chat-reviewed-normal-en, chat-reviewed-generic-zh.


## 2026-11-03 skill long-press/autocast

SKILL-UI-FRESH (pressed frame reused), SKILL-UI-RIGHT (left replaces right),
SKILL-UI-TAP (world command mode contaminates HUD short tap), SKILL-UI-TIMER
(delayed callback disabled): all exact KILLED with passing baselines; production
unchanged/scratch restored. Expected failures respectively fresh identical frame
survives hold (first two), short skill tap stays left, HUD delayed hold sends
exactly one right click. O2 bilingual production UIKit bridge final runs PASS;
gesture/popup/inventory host suites PASS. Full scope and retained failed test
orchestration evidence in `reference/ios/SKILL_AUTOCAST.md`. Synthetic UITouch and
recognizer lifecycle/guest/SDL boundaries do not prove full device gameplay.

Original complete Mac consumer: actual Moon Well tooltip disabled→enabled→disabled,
then original short-left choose-target and Escape restore observed; production
queue accepted3/3 with guest-owner buttons3/3/1. V3 evidence.json and screenshots
local;300s controlled termination, peak38threads, cleaned=true. This is not an
iPad touch or complete-match result.


## 2026-11-04 Skill down-swipe and safe inspection

VERIFIED six exact production UIKit mutations, each baseline exit0 / mutant
exit1, scratch restored, production unchanged. Registry `skill_hold_mutants.py`
now tests the approved replacement of hold-right. Evidence:
`build/command-gesture-20261104/mutations.log`; model O2/LTO, production bridge
ASan/UBSan, existing inventory/touch regressions and bilingual simulator recheck
all exit0 under `recheck/`. Synthetic touch delivery/guest boundaries remain
fixture scope, separate from original Mac repair consumer screenshots in
`build/command-gesture-original-v5` and historical Moon Well results.

| Mutant | Expected and observed exact failure | Result |
|---|---|---|
| SKILL-UI-FRESH | popup hold hovers original HUD without buttons (old press lease) | KILLED |
| SKILL-UI-RIGHT | popup hold hovers original HUD without buttons (right replaces hover) | KILLED |
| SKILL-UI-TAP | short skill tap stays left in world command mode | KILLED |
| SKILL-UI-TIMER | HUD delayed hold inspects without clicking | KILLED |
| SKILL-UI-SWIPE | popup downward swipe reaches original right button | KILLED |
| SKILL-UI-HOVER | popup hold hovers original HUD without buttons (helper receives0) | KILLED |

### Inventory inspection / rearrange — 2026-11-04

15/15 exact host kills in `build/inventory-rearrange-20261104/mutations-final-v2.log`:
IOS-INVENTORY1–5,10,11,13,14,43–48. New43 rejects held release;44 rejects repeated
inspection;45 requires zero-click hover;46 forbids hover target/button1;47 forbids
self-target;48 accepts other occupied/empty cell. Expected exact failures are in
`tests/inventory_touch_mutants.py`; baseline0, mutant1, scratch restored, production
unchanged. Two exact UIKit kills IOS-INVENTORY-HOLD (no delayed inspection) and
IOS-INVENTORY-HOLD-STATE (changed item generation): Chinese production bridge
baselines pass, expected assertion reached, source identity restored. English
production bridge and four host suites freshly pass. These are fixture tests;
original Mac queued stwp slot roundtrip is independently recorded in INVENTORY_TOUCH.


### Expanded control groups / custom chords — 2026-11-04

VERIFIED4host and7UIKit exact KILLED, each baseline0/mutant1 at its named
assertion; production unchanged, scratch restored. Evidence:
`build/expanded-touch-keys-20261104/mutations-host-final-verified.log`,
`mutations-ui-final.log`, `assessment.json`; registry `tests/expanded_keys_mutants.py`.

| Mutants | Expected and observed exact failure | Result |
|---|---|---|
| KEY-HOST-MASK / INTEGER / ID | only bounded custom modifier masks retained | KILLED |
| KEY-HOST-PERSIST | custom position key and modifiers survive process restart | KILLED |
| KEY-UI-GROUP | all ten groups retain original Ctrl assignment order | KILLED |
| KEY-UI-MODIFIER | custom chord emits exactly six edges | KILLED |
| KEY-UI-ORDER | custom modifiers enclose primary in reverse release order | KILLED |
| KEY-UI-RELEASE | lifecycle releases custom primary before modifiers | KILLED |
| KEY-UI-EDITOR | modifier editor saves the configured chord | KILLED |
| KEY-UI-LABEL / COMPACT | custom floating label identifies saved chord | KILLED |

Final7host tests and zh/en O2 production UIKit pass in verification-final.json.
Shared primary/modifier overlap, duplicate-down, lifecycle release, palette add,
editor and recreation tested through real overlay methods with synthetic fixture
boundaries. Full iPhoneOS link/signature identity separately checked; no physical
input/map-specific response or complete game acceptance inferred.


### Controls Help settings page — 2026-11-04

VERIFIED three exact UIKit mutation kills with baseline0/mutant1, production
unchanged and scratch restored. Registry: `tests/controls_help_mutants.py`;
coordinator: `tests/ios/command_popup_visibility_mutation.py`. Raw log:
`build/controls-help-20261104/mutations-final.log`; receipt:
`build/popup-visibility-mutation/result-HELP-UI-NAV-HELP-UI-FIT-HELP-UI-COPY.json`.

| Mutant | Expected and observed failure | Result |
|---|---|---|
| HELP-UI-NAV | controls help topics complete | KILLED |
| HELP-UI-FIT | controls help text fits actual width | KILLED |
| HELP-UI-COPY | controls help distinguishes swipe and inspection | KILLED |

Chinese/English O2 UIKit also checks fifth-tab localization/navigation, all12
sections, responsive iPad/phone text fitting, nonoverlap, end scrolling and no
input emission. Seven affected host suites pass. These are production overlay
methods with synthetic game fixtures, not physical gameplay acceptance. See
`ios/CONTROLS_HELP.md` for scope and reproducible commands.


## 2026-11-04 release launch regression

`test_ios_release_launch_gate.py`: packaging rejects the pending stamp that the
production SDL_main withholds; authentic Boolean permission, explicit scope,
valid hashes/schema required, missing/corrupt files rejected before external
tools/output. Valid scoped observation remains distinct from optimized SEH.
RED/GREEN logs: build/air-build5-failure-20261104. IOS-RLG1/RLG2/RLG3 all exact
KILLED by tests/ios/release_launch_mutation_gate.py (0 survivors); source unchanged,
scratch restored. Input-stamp/provenance and cached-settings regression PASS.


## 2026-11-04 persistent follow/settings correction

O2/LTO production follow bridge: retained 17 earlier mutants, adapted manual
pause assertions, added IOS-FOLLOW18–22. All22 exact KILLED (0 survivors),
`build/follow-persistent-mutations-final.log`. New intended failures: arm during
settings suspension; empty selection keeps intent; manual pan prevents guest
calls; fault latch prevents repeat guest calls; map reset preserves intent.

Production UIKit scratch coordinator: FOLLOW-UI-ARM/SAVE/RESTORE,
SETTINGS-UI-HUD/COPY all exact KILLED; expected failures respectively arm before
selection, immediate save, restore after state reset, legacy settings position
below top bar, and no instruction paragraphs in settings. Receipt source hash
matches final TouchControls.mm; production unchanged and scratch restored.
`build/follow-persistent-ui-mutations.log` and
`build/follow-persistent-delivery/receipt.json` retain identities and commands.
Fresh final zh/en O2 UIKit and O2/LTO owner bridge pass; separate-process actual
Foundation persistence and generated camera-body checks pass. These fixture
results do not prove physical gameplay or complete optimized exception recovery.


## 2026-11-04 view-control cadence / stable roof / idle / map exploration

VERIFIED production follow bridge O2/LTO; model/production popup bridge O2 with
ASan/UBSan; actual SDL event emission and separate-process Foundation persistence.
Actual installed UIKit CADisplayLink is exercised via the simulator runloop,
including a camera matrix change, not merely a direct manual update call.
Original minimap frame is validated independently of selection; touches keep
original left-click events and latch follow exploration without erasing intent.
RED/GREEN logs include view-minimap-{red,green}.log,
view-minimap-ui-{red,green}.log and view-follow-toggle-{red,green}.log.

Fresh serial gates:26/26 exact KILLED in view-follow-mutations-final.log;
36/36 exact KILLED in view-popup-mutations-delivery.log (92.77s,peak4 threads);
7/7 exact KILLED in view-ui-mutations-delivery.log (227.27s,peak21 threads).
Zero survivors/invalids/timeouts/other-failure kills. Production identities and
restored scratch identities verified. Popup27 now actually replaces the saved
body transform with the animated palette path, reproducing the intended
regression rather than injecting an arbitrary position offset.

| New / updated mutant | Exact expected and observed failure | Result |
|---|---|---|
| IOS-FOLLOW23 | FAIL fifteen millisecond frame is not skipped | KILLED |
| IOS-FOLLOW24 | FAIL manual release retains exploration position | KILLED |
| IOS-FOLLOW25 | FAIL changed selection resumes exploration | KILLED |
| IOS-FOLLOW26 | FAIL recycled address new generation resumes exploration | KILLED |
| IOS-POPUP27 | FAIL stable body roof ignores animated effect bones | KILLED |
| IOS-POPUP28 | FAIL flashing effect geoset never changes stable roof | KILLED |
| IOS-POPUP29 | FAIL moving panel shares immutable pixels without frame copies | KILLED |
| IOS-POPUP30 | FAIL three second idle hides panel | KILLED |
| IOS-POPUP31 | FAIL same unit new activation reopens panel | KILLED |
| IOS-POPUP32 | FAIL release after hold renews idle timeout | KILLED |
| IOS-POPUP33 | FAIL auto hide disabled retains panel | KILLED |
| IOS-POPUP34 | FAIL roof position updates between pixel captures | KILLED |
| IOS-POPUP35 | FAIL minimap frame uses original bottom left top right | KILLED |
| IOS-POPUP36 | FAIL time of day widget cannot impersonate minimap | KILLED |
| IOS-POPUP37 | FAIL expired minimap frame rejected | KILLED |
| IOS-POPUP38 | FAIL minimap navigation uses original frame without overhead anchor | KILLED |
| FOLLOW-UI-EXPLORE-OFF | settings can disable follow during exploration | KILLED |
| SETTINGS-UI-COPY | controls settings contains controls without instruction paragraphs | KILLED |
| POPUP-UI-TICK | display link publishes popup without manual update | KILLED |
| POPUP-UI-IDLE | UIKit idle hides despite fresh capture | KILLED |
| POPUP-UI-HOLD | UIKit held command survives idle deadline | KILLED |
| POPUP-UI-IDLE-SWITCH | disabled idle retains UIKit commands | KILLED |
| FOLLOW-UI-MINIMAP | UIKit original minimap suspends follow without clearing intent | KILLED |

Unchanged earlier cases retain their independently derived assertions. IOS-POPUP20
is retired in the existing registry;24 is the separate prior UIKit suspension
case, not counted among36. The actual generated-function check controls lower
callees and is not full-runtime/physical-game acceptance. Original minimap
constructor evidence is local original-byte disassembly, not committed game data.

Full O2/noLTO iPhoneOS App link/platform/HLE/function-table verification passed
(build/view-full-build-delivery.log and view-full-link-delivery.json). Air build10
installed over the same bundle without removing game/save data. Device lockstate
reports passcodeRequired=true; no new actual game launch/Altar/follow acceptance.
The latest receipt binds evidence and sources. No TestFlight delivery, detached
minimap/HUD-hide implementation or completed match is claimed by these tests.


## 2026-11-05 — Hidden lower HUD, detached minimap and sustained camera stick

Production O2 ASan/UBSan compositor and extracted `ClientPoint` pass. GPU calls,
SDL window metadata and guest-memory reads are recording boundaries; these
checks do not prove physical Metal pixels. Actual Chinese/English O2 UIKit
checks include the reachable settings switch, upper-right initial placement,
whole-module screen constraints, drag/save/reload and original-coordinate map
inverse. Persistence uses separate Foundation processes. The joystick fixture
executes UIControl tracking and the production long-press delegate; sustained
physical finger delivery remains a device acceptance check.

| Exact new mutant | Expected assertion, observed exact failure | Result |
|---|---|---|
| HUD-WORLD | bottom tap maps to original world not HUD | KILLED |
| HUD-MAP | detached minimap center maps original | KILLED |
| HUD-TOP | top resource and upkeep strip preserved | KILLED |
| HUD-RELEASE | scratch copied composed and released once | KILLED |
| HUD-MENU | loading or menu never crops game | KILLED |
| HUD-POINT | equal-size ClientPoint applies minimap mapping | KILLED |
| HUD-ORIGINAL | original target transactions bypass remapping | KILLED |
| HUD-UI-SWITCH | HUD toggle requests compositor and saves state | KILLED |
| HUD-UI-DRAG | detached minimap follows drag | KILLED |
| HUD-UI-SOURCE | moved UIKit minimap tap maps original center | KILLED |
| HUD-UI-LEFT | left-handed minimap follows physical drag | KILLED |
| STICK-UI-HOLD | deflected joystick must not be cancelled by long-press editor | KILLED |

Evidence: `build/hud-mutation/receipt.json`, `build/hud-mutations-final.log`,
`build/hud-ui-mutations.log`, and the four-ID receipt under
`build/popup-visibility-mutation/`. All scratch sources restored and production
hashes unchanged. Final production fixtures ran after UIKit mutations (Chinese
peak9 / English peak7 threads). Command hover tests now require the explicit
original-HUD pointer provenance, rather than treating it as a world touch;
no assertion accepts arbitrary mouse events. The production bridge's test-only
Device declaration matches the real class declaration. Scratch dependency lists
include the new header closure. Persistence assertions were reordered to keep
the existing runtime persistence failure first; none was removed or weakened.

The complete existing popup mutation gate was rerun: 36/36 KILLED
(`build/hud-popup-mutations-regression.log`); persistence2 and expanded-key4 exact
mutations also KILLED. Earlier unchanged functional tests are reused only within
their previous bounds. Actual native SDL event, pointer, joystick, malformed
preferences and command capture/owner-dispatch regressions passed. Full
O2/noLTO iPhoneOS runtime/generated-game link verified platform2, static HLE and
94560 functions. Patch0060 replay equals the pinned patched runtime byte-for-byte.

Development build12 installed on the specified Air M4; build11 launch explicitly
refused with Locked and build12 post-install lockstate remains locked. The actual GPU composition, minimap navigation after drag and
continuous physical stick motion are **NOT VERIFIED**. Original match/SEH/
cold-save-load gates remain open. See reference/ios/HUD_CONTROLS.md and the local
delivery receipt. Historical statements that detached HUD was not implemented
apply to their earlier checkpoints.

Final dependent regressions: controls25 and runtime-settings16 exact mutations
KILLED; real SDL touch chain passed (`hud-controls-mutations-final.log`,
`hud-runtime-settings-mutations-delivery.log`, `hud-touch-chain-regression.log`).
The inventory bridge scratch closure also requires PopupIdle.h. Its unmutated
production bridge passed, and IOS-INVENTORY11 was exactly KILLED
(`hud-inventory-bridge11-check.log`). The exploratory IOS-INVENTORY10 run was
KILLED-OTHER: changing shared freshness to 1500ms first trips the earlier
"expired minimap frame rejected" assertion. This is not counted as an exact
inventory expiry kill or a complete inventory mutation gate pass; production
was unchanged. Its raw result is `hud-inventory-bridge-check.log`.

Left-handed map drag RED→GREEN and exact HUD-UI-LEFT mutation KILLED;
`build/hud-left-ui-red.log`, `hud-left-ui-green.log`,
`hud-left-ui-mutation.log`, final English `hud-left-ui-final-en.log`. The final
App was rebuilt/re-signed as build12 after the coordinate persistence fix.


### Air direct joystick follow-up (2026-11-05)

Prior UIControl hook coverage did not prove physical dispatch. Replaced it with
production RFJoystickGesture tests for first-finger ownership, moving from
centre, extra finger, end/cancel/reset and layout gating. STICK-UI-DIRECT,
STICK-UI-MOVE, STICK-UI-CANCEL and existing CAM-UI-BATCH/RELEASE/STICK/ZOOM
are exactly KILLED (`build/stick-ui-mutations-resumed.log`); final zh/en
O2 production fixture PASS, O2/LTO stick model PASS. HUD-ART-CLIP and
HUD-MAP-FRAME plus previous7host mutations exactly KILLED
(`hud-map-art-mutations.log`), current popup36 KILLED (`hud18-popup-mutations.log`).

Air build20 actual normal-map centre drags/held2s and four directions/diagonal
show changing viewport rectangles; released1s screenshots preserve positions.
`build/stick-delivery20/stick20-live-center-drag.xcresult` and contact sheet
are authoritative. Earlier same-named non-live run hit a defeat modal and is
not counted. User independently confirms stick movement. See HUD_CONTROLS.md
for remaining smoothness and map-letterbox work; not a completed-match claim.

### Proportional camera / minimap content / reserve palette (2026-11-05)

ProductionO2/LTO camera boundary35exact kills (`touch-polish-follow-gate.log`),
HUD15exact (`touch-polish-hud-gate.log`), transport8exact
(`touch-polish-transport-gate.log`) reused with unchanged affected sources.
`touch-polish-generated.log` runs4real generated camera/coordinate bodies.
These do not sign off complete optimizedSEH or matches.

UIKit O2 production RED: `build/palette-drag-red.log` (size assertion), GREEN:
`palette-drag-green.log`, `palette-drag-final-en.log`. Real TouchControls.mm,
zh/en, phone/tablet/portrait safe bounds, add/remove/cancel/persistence and
left-handed physical point, no game simulation at this layer.

ExactUIKit gate:20kills in `palette-drag-uikit-gate.log`, remaining2in
`palette-drag-uikit-gate-final.log`; combined22in
`build/touch-camera-uikit-mutation/combined-results.json`. Both identity records
match byte-for-byte and attest production unchanged/scratch restored. Initial
PALETTE-UI-NEIGHBORS broad injection was KILLED-OTHER at an earlier layout check,
not counted. Scoped left-hand insertion injection then exactly KILLED the
intended isolation assertion. `--only` allows focused unchanged-source reruns.

| Mutant | Exact expected failure | Result |
|---|---|---|
| STICK-UI-DIRECT | camera stick owns direct recognizer instead of UIButton tracking hooks | KILLED |
| STICK-UI-MOVE | moving stick centre claims direct camera input | KILLED |
| STICK-UI-CANCEL | direct stick cancellation releases camera and follow gate | KILLED |
| CAM-UI-BATCH | UIKit paired translation never pinches or clicks on finger lift | KILLED |
| CAM-UI-RELEASE | UIKit lifecycle releases camera middle once | KILLED |
| CAM-UI-STICK | UIKit stick publishes analog sample without duplicate arrows | KILLED |
| CAM-UI-ZOOM | UIKit pinch emits native wheel with matching zoom direction | KILLED |
| POLISH-UI-WIDE | UIKit wide map frame fits content aspect | KILLED |
| POLISH-UI-TALL | UIKit tall map frame fits content aspect | KILLED |
| POLISH-UI-SAVED | saved custom layout overrides recommendation | KILLED |
| POLISH-UI-PRESET | recommendation resets positions only on explicit action | KILLED |
| POLISH-UI-PRESS | press feedback scales gently | KILLED |
| POLISH-UI-SIZE | primary attack larger and below secondary command arc | KILLED |
| PALETTE-UI-SIZE | palette expands with screen size | KILLED |
| PALETTE-UI-DRAG | reserve icon has direct drag gesture | KILLED |
| PALETTE-UI-REMOVE | screen icon dropped in palette becomes hidden | KILLED |
| PALETTE-UI-IN | drop inside palette does not add icon | KILLED |
| PALETTE-UI-EDGE | outside safe area does not add icon | KILLED |
| PALETTE-UI-LEFT | reserve drag adds at physical drop point with left hand layout | KILLED |
| PALETTE-UI-CANCEL | cancelled screen drag restores position and visibility | KILLED |
| PALETTE-UI-NEIGHBORS | adding reserve icon keeps group neighbors hidden | KILLED |
| PALETTE-UI-PREVIEW | palette drag cleans preview | KILLED |

Command:
```sh
python3 -I tests/ios/touch_camera_uikit_mutation_gate.py --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 --fixtures build/touch-layout-ui-A1D7923D-en-bridge/LayoutTest.app/PopupFixtures
# Following preserved20exact results at identical production source identity:
python3 -I tests/ios/touch_camera_uikit_mutation_gate.py --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 --fixtures build/touch-layout-ui-A1D7923D-en-bridge/LayoutTest.app/PopupFixtures --only PALETTE-UI-NEIGHBORS PALETTE-UI-PREVIEW
```

Airbuild22 normal map: playersequence exit0 shows changing camera then stopped
viewport and large palette. Actual drag screenshots show hero removed/added.
That second sequence exits 65 at its final accessibility Done lookup; the two drag
screenshots are observations, not a passing end-to-end result. A following
coordinate-based finish/reopen sequence records the exit separately. Still
images do not prove continuous smoothness/frame pacing or completed matches.

`palette22-finish.xcresult` exit0 confirms coordinate Done closes the editor,
centrehold reopens it and Done closes again. This corrects testdriver locator
failure without changing applicationruntime. Final nonmutantEnglish production
fixture `palette-drag-production-final-en.log` PASS/24peakthreads.

`palette22-map.xcresult` exits 0; the fitted-minimap tap moves the viewport to
the base in the reviewed attachment. Final boundary reruns are recorded in
`build/touch-polish-final-boundary-checks.log`; unchanged hashes tie these
checks and the previous exact mutation results to the installed build22.


## 2026-11-05 — Palette scroll/hold separation (build23)

The old immediate icon pan fails the real UIKit XCTest on the first upward
icon swipe (`build/palette-hold-gesture-red-fixed-driver.log`); its earlier
Swift compile-error attempt is INVALID, not a behavioral RED. The new O2
production overlay passes `build/palette-hold-gesture-green3.log`: icon-started
up/down swipes across palette borders scroll without preference changes; taps
and held drops inside do nothing; held drops outside add at the physical
screen coordinate; screen-to-palette removal remains. Initial GREEN diagnostics
compared UIKit local positions against XCTest screen coordinates in a letterboxed
simulator; final assertions compare XCTest element frames to XCTest drop points.
No production coordinate change or weaker positional tolerance was used.

The complete actual-UIKit exact mutation registry was rerun at the current
production identity: **27 KILLED**, zero survivors/INVALID/KILLED-OTHER. Earlier
22-case results remain historical. Evidence: `build/palette-hold-mutation.log`,
`build/palette-hold-delivery23/mutation/{results,identity}.json`. Production bytes
unchanged and scratch restored. New cases and updated drag assertion:

| ID | Expected failing assertion | Result |
|---|---|---|
| PALETTE-UI-DRAG | reserve drag requires stationary hold before scrolling can become adding | KILLED |
| PALETTE-UI-HOLD | reserve drag requires stationary hold before scrolling can become adding | KILLED |
| PALETTE-UI-MOTION | reserve swipe movement fails unrecognized hold | KILLED |
| PALETTE-UI-TAP | reserve tap has no add action | KILLED |
| PALETTE-UI-DELEGATE | layout editor accepts palette hold | KILLED |
| PALETTE-UI-TOUCHES | reserve hold owns one finger and cancels button taps | KILLED |

Reproduce (explicit simulator, serial):
```sh
python3 -I tests/test_ios_touch_layout_ui.py --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 --fixtures build/touch-layout-ui-A1D7923D-en-bridge/LayoutTest.app/PopupFixtures --language zh --production-bridge --palette-interaction
python3 -I tests/ios/touch_camera_uikit_mutation_gate.py --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 --fixtures build/touch-layout-ui-A1D7923D-en-bridge/LayoutTest.app/PopupFixtures
```

This isolates SDL/guest boundaries while running production UIKit gesture
arbitration, not the complete game. Full iPhoneOS O2/noLTO link/static-HLE/94560
function retention/sign/install/independent process launch passed separately
in `build/palette-hold-delivery23`. New physical gestures/full-gameplay are not
claimed; unchanged optimized SEH and full-match gates remain open.

Final nonmutant English deterministic UIKit PASS (`build/palette-hold-final-en-retry.log`,
21 peak threads) and actual English touch XCTest PASS
(`build/palette-hold-gesture-final-en.log`, app11/runner31 peak threads).
An earlier English invocation used its destination fixture directory as its
source and failed with SameFileError before tests; rerun used the separate
Chinese fixture copy, no production change. Chinese baseline and real gestures
passed separately. Both language runs use the same production source identity.


## 2026-11-05 — original racial touch badges (build24)

O2 production UIKit, explicit A1D7923D simulator, final serial zh/en PASS;
Chinese synthesized palette touches PASS. RED old art failed “painted commands
replace generic system glyphs”. Art tests derive semantic order from the brief,
and independently compare the inspected209px attack cell of each named source
sheet; check144 distinct paintings, all action mappings, cache reuse, bounded
sizes and caption placement. Simulator checks do not prove physical gameplay.

Registry: `tests/mutants.py::IOS_TOUCH_ARTWORK_MUTANTS`; coordinator:
`tests/ios/touch_artwork_mutation_gate.py`. All8 exact mutants **KILLED** at the
named expected assertion (no INVALID/TIMEOUT/survivor). Evidence:
`build/touch-artwork-mutation/results.json`, `identity.json`, individual logs.

| ID | Injected fault / observed expected failure |
|---|---|
| ART-UI-MAP | Attack mapped to Stop / semantic order |
| ART-UI-RACE | Night Elf and Undead swapped / inspected source attack cell |
| ART-UI-CROP | Column shifted / inspected source attack cell |
| ART-UI-CACHE | Ignore warm cache / immediate cached object reuse |
| ART-UI-BOUND | Accept4096px width / allocation validation |
| ART-UI-SHELF | Move caption into object / empty shelf bounds |
| ART-UI-WIDE | Move wide title onto badge / side-by-side bounds |
| ART-UI-FALLBACK | Remove fallback glyph / visible native fallback |

Earlier input/camera/palette mutation results remain valid by unchanged gesture
semantics. New actual Chinese synthesized palette regression covers swipe,
stationary hold, inside/outside drop and remove. Two overlapping simulator runs
are explicitly excluded from acceptance; final serial receipts are used.
Full App O2/noLTO compiled/linked/signed, platform2/staticHLE/94560 entries and
bundled art hashes verified: `build/touch-artwork-delivery24`. Not installed or
physically tested; no TestFlight upload. Full SEH/match/save gates remain open.


## 2026-11-05 — complete racial touch system, build25

Original four-row chrome sheet adds painted joystick wells/thumbs, wide utility
bars, palette/settings frames and themed original-command popup framing. Human,
Orc, Night Elf, Undead order is checked against the inspected source. Game command
pixels, callback logic and saved layouts remain authoritative and unchanged.

RED: old joystick fails independently cropped base/thumb composition
(`build/touch-chrome-red.log`). Panel RED with insufficient16pt caps fails the
independent96-source-pixel/32pt corner raster (`touch-chrome-panel-caps-red.log`).
Final production UIKit checks both160×90 and780×650 panels at1x/2x/3x against
nine separately cropped regions, preserving full ornaments rather than stretching
them. No popup background subview is added:12 original command targets retain
ordering; actual production bridge checks the frame for each race.

Exact gate: `python3 -I tests/ios/touch_artwork_mutation_gate.py --simulator A1D7923D-1C84-4CA6-8556-8CEECB5BF034 --fixtures build/touch-layout-ui-A1D7923D-en-bridge/LayoutTest.app/PopupFixtures --system`.
All21 exact **KILLED**; no INVALID/TIMEOUT/survivor. Production and scratch hashes
unchanged/restored: `build/touch-system-mutation/{results,identity}.json`;
coordinator `build/touch-chrome-mutations-final3.log` and per-case logs.

| ID | Observed exact failure |
|---|---|
| ART-UI-MAP | art semantic order matches independent brief |
| ART-UI-RACE | racial theme and crop match inspected source attack tile |
| ART-UI-CROP | racial theme and crop match inspected source attack tile |
| ART-UI-CACHE | warm artwork lookup uses bounded cache |
| ART-UI-BOUND | art allocations reject invalid size race and index |
| ART-UI-SHELF | localized captions remain inside empty artwork shelf |
| ART-UI-WIDE | wide utility artwork stays beside caption |
| ART-UI-FALLBACK | unavailable artwork has visible native fallback |
| CHROME-PANEL-CAPS | large panel raster keeps fixed size racial corners |
| CHROME-POPUP | popup frame uses player racial material |
| CHROME-STATUS | editor status follows racial accent |
| CHROME-SETTINGS | settings panel uses matching racial material |
| CHROME-RACE-NAMES | settings racial names match actual skin indices |
| CHROME-RACE | complete racial joystick base and thumb use independent painted sprites |
| CHROME-THUMB | complete racial joystick base and thumb use independent painted sprites |
| CHROME-TRAVEL | complete racial joystick base and thumb use independent painted sprites |
| CHROME-CAPS | panel chrome preserves nine-slice corners |
| CHROME-LAYER | large panel raster keeps fixed size racial corners |
| CHROME-CACHE | chrome lookup reuses bounded component cache |
| CHROME-LIVE | live joystick keeps round painted well without rectangular button chrome |
| CHROME-PALETTE | actual editor palette uses racial panel chrome |

Earlier exploration is retained, excluded from final acceptance: initial popup
mutant SURVIVED because the new assertion was in the non-production test branch;
assertion now also executes in the actual production bridge, checks all4 races,
and kills it. See `build/touch-chrome-mutations-final2.log` and preserved
`build/touch-system-mutation-before-popup-coverage`. Initial panel attempts used
different raster scales, then only48px protected corner art; final independent
oracle matches screen scale and protects all96px of each ornament. Do not count
intermediate GREEN screenshot as correct large-panel styling.

One English run failed unchanged minimap-center mapping
(`build/touch-chrome-en-final3.log`); added geometry diagnostics, same assertion
passed (`touch-chrome-en-diagnostic.log`), no production mapping change made and
no root-cause claim. Final acceptance uses the subsequent nonmutant runs.
An initial synthesized-palette attempt failed initial hit-test and runner teardown
exceeded its128-thread ceiling; stopped owned runner, retained failure
(`touch-chrome-palette-final.log`), excluded. Diagnostic rerun passed; no silent
retry or weakened hit assertion. Latest palette result is in delivery receipt.

Full build25 O2/noLTO compiled/linked/signed, iOS platform2/staticHLE/94560 functions
and bundled chrome SHA verified; local `build/touch-system-delivery25` receipt.
No physical installation/TestFlight upload or gameplay acceptance in this task.
Optimized full SEH, cold save/load and complete ordinary/DotA matches remain open.

Final serial nonmutant: `touch-chrome-zh-final4.log` PASS (28 threads),
`touch-chrome-en-final4.log` PASS (20). Final synthesized palette
`touch-chrome-palette-final2.log` PASS (fixture8, runner27), actual XCTest
`result-1793894380129965000.xcresult`: 1 test, 0 failures.
Delivery25 previews/results refreshed from these final nonmutant runs.


## iOS selected control-group numbers — 2026-11-05 build26

VERIFIED locally at actual O2/noLTO: bounded original-memory group reader,
production guest-owner sampler and real UIKit badge/number-button integration.
Independent oracle: pinned original TFT1.26a 6F421F00/6F421A80 disassembly and
GroupEnumUnitsSelected selection-manager chain. Fixed hand-built memory graphs
supply list/member/identity expectations, without proprietary data in the test.
No guest call or memory write is added; one coherent atomic observation crosses
to UIKit, with750ms expiry and100ms sampling bound.

Focused host test passes (1 peak thread). Existing production command-popup,
inventory and original HUD-click helper regression tests pass, including their
ASan/UBSan configurations. Palette extractor test passes after replacing its
obsolete removed-method boundary with the adjacent symbolFor: method; old
failure retained, no palette production change.

Mutation evidence: build/control-group-host-mutations.log (9),
build/control-group-ui-mutations-final.log (5); all14 KILLED at the exact expected
assertion. Separate host-results.json preserves the earlier host gate results;
final results.json contains UIKit cases. Scratch/source identities verified;
no INVALID, TIMEOUT, SURVIVED or KILLED-OTHER result counted as a kill.

| Mutant | Expected failing assertion | Observed |
|---|---|---|
| GROUP-EXACT | group matches unordered full selection | KILLED |
| GROUP-ORDER | group matches unordered full selection | KILLED |
| GROUP-IDENTITY | unit generation participates in identity | KILLED |
| GROUP-TEN | all matching groups including ten | KILLED |
| GROUP-BOUND | selection count bounded | KILLED |
| GROUP-CYCLE | cycle rejected | KILLED |
| GROUP-SESSION | session mutation rejected | KILLED |
| GROUP-EXPIRY | stale snapshot hidden | KILLED |
| GROUP-ZERO | digit mapping including zero | KILLED |
| GROUP-LANGUAGE | explicit group language override | KILLED |
| GROUP-OWNER | owner group membership reaches localized badge | KILLED |
| GROUP-BADGE | owner group membership reaches localized badge | KILLED |
| GROUP-HIGHLIGHT | only matched group button highlights | KILLED |
| GROUP-BINDING | remapped group button follows its actual key | KILLED |

UIKit additionally checks all four racial accents, actual touch pass-through,
multiple matching numbers including10, stale presentation, menu/settings/editor
hiding, keyboard visibility, remapped number binding and reassignment clearing.
System-language fallback and explicit English/Chinese use independent locale or
literal expectations. The review-found default-English localization failure is
retained in control-group-language-red.log. A strengthened multiple-group fixture
had the wrong offset initially (control-group-ui-zh-final.log); fixed against
original layout, not by changing production behavior or weakening the assertion.

Final normal-run logs: build/control-group-ui-zh-accepted.log and
build/control-group-ui-en-accepted.log; screenshots/results and exact source hashes
are copied into build/control-group-delivery26. They are simulator memory/UI
fixtures, not a running Warcraft map. Existing four-race artwork tests are reused
where untouched; no fresh physical art or gameplay claim.

Complete App build26: compiled/linked/signed, iOS platform2, static HLE registrars
and94560 generated functions checked; compile_commands.json confirms O2/noLTO.
No installation, TestFlight upload or physical gameplay was performed. Live
assignment/recall, unit removal/death, map transitions and complete ordinary/DotA
matches remain unverified. See reference/ios/CONTROL_GROUP_BADGE.md for commands.


## Native expanded HUD viewport — 2026-11-05

Five focused tests passed: `test_ios_viewport_hooks.py`, `test_ios_current_graphics.py`,
`test_ios_native_viewport.py`, `test_ios_native_projection.py` and
`test_ios_hud_presentation.py`. Runtime cases use O2 ASan/UBSan, external10s
timeouts and8-thread ceilings; observed peak1 thread. Logs:
`build/hud-native-diagnostic/test_ios_*-final.log`. Cache adoption checks are
atomic on validation failure and idempotent, without game bytes in test fixtures.

Mutation receipts `build/hud-mutation/receipt.json` and
`build/native-viewport-mutations/receipt.json` retain matching current-source
SHA256, all production files unchanged and scratch restored. Exact expected
assertions below, with no INVALID/TIMEOUT counted as a kill.

| Mutant | Expected failing assertion | Result |
|---|---|---|
| HUD-ART-CLIP | only lower console replaced leaving top and left portraits intact | KILLED |
| HUD-MAP-FRAME | scratch copied composed and released once | KILLED |
| HUD-WORLD | world never crops or scales | KILLED |
| HUD-MAP | detached minimap center maps original | KILLED |
| HUD-TOP | top resource and upkeep strip preserved | KILLED |
| HUD-RELEASE | scratch copied composed and released once | KILLED |
| HUD-MENU | loading or menu never crops game | KILLED |
| HUD-POINT | equal-size ClientPoint applies minimap mapping | KILLED |
| HUD-ORIGINAL | original target transactions bypass remapping | KILLED |
| HUD-CONTENT-X | tall map crops horizontal padding | KILLED |
| HUD-CONTENT-Y | wide map removes only documented texture padding | KILLED |
| HUD-CONTENT-READY | uninitialized map cannot publish content | KILLED |
| HUD-CONTENT-BOUND | invalid map padding rejected | KILLED |
| HUD-ASPECT-WIDE | detached map preserves actual pixel aspect | KILLED |
| HUD-ASPECT-TALL | tall compositor shrinks width and publishes aspect | KILLED |
| HUD-IDENTITY | world pixels restored exactly one to one | KILLED |
| HUD-SNAPSHOT-RELEASE | scratch copied composed and released once | KILLED |
| HUD-TEARDOWN | device teardown retires pending snapshot | KILLED |
| VIEW-EXPAND | original update receives native extended rectangle | KILLED |
| VIEW-BASELINE | repeated expansion retains original lens baseline | KILLED |
| VIEW-PARENT | shared parent rectangle restored | KILLED |
| VIEW-RESTORE | original update receives native extended rectangle | KILLED |
| VIEW-PUBLISH | successful native update publishes expansion | KILLED |
| VIEW-CAPTURE | world render visits current graphics owner | KILLED |
| VIEW-CAPTURE-OFF | disabled compositor never captures world | KILLED |
| LENS-GLOBAL | horizontal focal length never zooms | KILLED |
| LENS-PREPARE | horizontal focal length never zooms | KILLED |
| LENS-RESTORE | temporary camera FOV restored | KILLED |
| LENS-ANGLE | horizontal focal length never zooms | KILLED |
| GRAPHICS-TEARDOWN | destruction observer runs before graphics device destruction | KILLED |
| GRAPHICS-VISITOR | complete context makes synchronous visit | KILLED |

Initial native gate LENS-PREPARE replacement-count failure was a harness INVALID;
matching the complete assignment fixed it. Initial candidate viewport/projection
failures and diagnostic attempts remain local, not accepted evidence. Final
validator HARD PASS, patch replay, actual Mac map/input and full iPhoneOS link
evidence are described in `reference/ios/NATIVE_VIEWPORT.md`. Ordinary C++ unwind
checks do not prove optimized full runtime signal/SEH. No new device GPU/input,
portrait dragging or complete-match acceptance claimed.


### Hidden source-HUD input review fix

`test_ios_hidden_hud_input.py` executes unchanged production ObjC++ hit-test
method bodies under O2 on Mac; UIKit geometry/lifecycle and guest sampling are
explicit recording boundaries. RED fails at the hidden occupied inventory;
GREEN passes visible/restored inventory/skill handling, old minimap terrain,
detached minimap ownership and single inverse mapping, including fitted surfaces.
External10s/8-thread watchdog, observed1 thread. Final six focused checks all pass
in `build/hud-native-diagnostic/test_ios_*-accepted.log`. Earlier31 mutation
source identities were rechecked unchanged before reusing their receipts.

| Mutant | Expected failing assertion | Result |
|---|---|---|
| HUD-INPUT-INVENTORY | hidden inventory never claims expanded terrain | KILLED |
| HUD-INPUT-SKILL | hidden skill never claims expanded terrain | KILLED |
| HUD-INPUT-MAP | hidden old minimap is pannable terrain | KILLED |
| HUD-INPUT-INVERSE | detached minimap inverse applies once | KILLED |

Run `python3 -I tests/ios/hidden_hud_input_mutation_gate.py` for scratch-only
reproduction. Receipt: `build/hidden-hud-input-mutations/receipt.json` (all
production/scratch identities checked). Added actual UIKit recognizer cases
compile but are **not run successfully**: three launch attempts on two isolated
project simulators timed out. No new result.json exists for them; old results
are excluded. A fixture CGPoint assignment compile error was corrected and
retained as `uikit-compile-fixture-error.log`; final compile exit0 is recorded.
No claim of new OS event delivery or device correctness. Independent review
recheck found no further confirmed issue. Full updated iPhoneOS App links at O2,
peak23 build threads, then strict development signature verification passes;
Air remains build26, no physical device use in this phase.


## Native original portrait drag — 2026-11-05

Six final focused O2 tests and bilingual production UIKit timer/recognizer tests
pass; UIKit events are synthetic, guest calls/GPU are separate recording boundaries.
The original Mac game independently shows relocated hero/worker rendering and
native hit selection. See `ios/NATIVE_PORTRAITS.md` for evidence and limitations.

Run `tests/ios/portrait_mutation_gate.py` with Python -I. All 23 exact mutants
are KILLED at their expected assertions, never compiler failures; source SHA
and restored scratch are checked. Receipt `build/portrait-mutations/receipt.json`.
Updated HUD/viewport scratch dependencies include PortraitLayout.h; all 18 HUD
and 13 viewport mutants pass again against the final production sources.

| Mutant | Expected failing assertion | Result |
|---|---|---|
| PORTRAIT-VISIBLE | hidden hero never hit | KILLED |
| PORTRAIT-GRID | hero count bounded | KILLED |
| PORTRAIT-TYPE | lower selected portrait cannot impersonate hero bar | KILLED |
| PORTRAIT-RECT | all original hero slots and idle-worker sampled | KILLED |
| PORTRAIT-TTL | stale or time-reversed geometry rejected | KILLED |
| PORTRAIT-TARGET | target input finite and bounded | KILLED |
| PORTRAIT-SLOP | movement before hold cancels without order | KILLED |
| PORTRAIT-OFFSET | drag retains finger-to-portrait offset | KILLED |
| PORTRAIT-CLAMP | portrait remains below resource bar inside safe viewport | KILLED |
| PORTRAIT-CONTEXT | native anchor calls restore complete guest context | KILLED |
| PORTRAIT-ANCHOR | original hero frame centered relative to root layout | KILLED |
| PORTRAIT-SIGN | native coordinates preserve top-left origin and vertical sign | KILLED |
| PORTRAIT-RESET | reset layout restores original center | KILLED |
| PORTRAIT-LEFT | portrait short tap uses original left selection even in right command mode | KILLED |
| PORTRAIT-CANCEL | second finger cancels and restores target without click pan or save | KILLED |
| PORTRAIT-STALE | replaced native object rejects delayed tap | KILLED |
| PORTRAIT-SAVE | hold drag commits one normalized position without world or selection events | KILLED |
| PORTRAIT-INVERSE | portrait inverse mapping handles horizontal and vertical black bars | KILLED |
| PORTRAIT-IDS | native portrait positions survive reload with bounded IDs | KILLED |
| PORTRAIT-REVALIDATE | persisted position revalidated against native frame size | KILLED |
| PORTRAIT-MAP | fully covered safe region rejects placement | KILLED |
| PORTRAIT-MAP-RESTORE | restored portrait avoids current detached minimap | KILLED |
| PORTRAIT-MAP-DROP | portrait drop never disappears beneath detached minimap | KILLED |

Initial new MAP-RESTORE mutant did not compile due to an unused variable and is
INVALID, not a kill; final expression preserves variable use and dies at the
specified map-restore assertion. Simulator fixture self-copy failed prelaunch;
separate fixture final zh/en passed. Logs remain in build/portrait-drag.
No physical device or complete-match acceptance is inferred.

## 2026-11-05 release touch-art inventory

OBSERVED: the first build7 packaging attempt rejected the new `TouchArt`
directory before output creation. CMake already bundles five authored PNGs;
the old packager whitelist predated them. `validate_payload` now accepts only
that exact atlas set and verifies each file against the repository artwork.
Missing/replaced/extra files, nested files, symlinks and original PE files
remain rejected. No gameplay or launch permission change.

RED authored-atlas rejection retained in
`build/testflight-007-checks/payload-red.log`; GREEN six cases and existing
launch checks PASS. Exact source-only mutation gate **7/7 KILLED** (three
existing launch cases plus four payload cases), production unchanged/scratch
restored. First new gate reported four KILLED-OTHER because unittest detail
was not printed in the gate's line format; final test reports the same
assertions explicitly, without weakening them.

| Mutant | Expected failure | Observed |
|---|---|---|
| IOS-RLG4 | release accepts authored racial atlases | KILLED |
| IOS-RLG5 | release rejects unlisted touch assets | KILLED |
| IOS-RLG6 | release rejects replaced touch atlas | KILLED |
| IOS-RLG7 | release rejects unexpected bundle entry | KILLED |

Commands: `python3 -I tests/test_ios_release_payload.py` and
`python3 -I tests/ios/release_launch_mutation_gate.py`. Final raw log:
`build/testflight-007-checks/release-mutations-final.log`; identity and TSV:
`build/release-launch-mutation`. Package signing/upload status is separate.

## 2026-11-05 original command occupancy and compact popup

Independent reference: pinned TFT 1.26a original button visibility at +0x94,
command data at +0x190, and original 6F35E390 dispatch fields. Actual Booty Bay
worker/militia descriptors and original captures are local only. See
`ios/COMMAND_POPUP_OCCUPANCY.md` for evidence, scope and reproduction commands.

O2 ASan/UBSan model, production bridge and original runtime HUD helper PASS
(`build/popup-militia/green.log`). Full host gate **43/43 KILLED**, including
unchanged earlier cases; identity receipt confirms production unchanged and
scratch restored. Added UIKit gate **3/3 KILLED**, same identity conditions.

| Mutant | Expected assertion | Observed |
|---|---|---|
| IOS-POPUP39 | same allocation changed order invalidates command lease | KILLED |
| IOS-POPUP40 | empty militia slot cannot accept a command lease | KILLED |
| IOS-POPUP41 | hidden original command cannot accept a command lease | KILLED |
| IOS-POPUP42 | foreign command data rejected | KILLED |
| IOS-POPUP43 | foreign button rejected | KILLED |
| IOS-POPUP44 | six commands use two compact rows | KILLED |
| IOS-POPUP45 | empty original HUD cell rejects touch command | KILLED |
| IOS-POPUP46 | militia empty original commands hidden | KILLED |
| IOS-POPUP47 | militia command positions packed without terrain holes | KILLED |
| IOS-POPUP48 | popup original slot routing | KILLED |

Chinese/English recorded-game-fixture UIKit and production-bridge UIKit PASS
(`ui-actual-{zh,en}.log`, `ui-production-{zh,en}.log`); original slot identity,
44pt targets and six-command two-row packing asserted. Fixtures are synthetic
touches over actual game captures, not physical-device input acceptance.
Final iPhoneOS O2/noLTO and Mac O2 compile/link PASS. Link checker verifies
iOS platform2, static HLE and94560 generated functions. Final 32s bounded Mac
gameplay run records original worker→militia changes; exit124 is planned
timeout, not full-match acceptance. Its screenshot directory was missing, so
no screenshots from that final run are claimed. Locale-omitting attempts are
preserved as failed resource-language prerequisite runs, not popup regressions.
WorldEdit migration and direct-building expansion remain outside this fix.


## 2026-11-05 circular controls and original hero skills

Expected identities/order binding derive from original TFT1.26a HERO predicate
6F3C7EB7/6F03FDC0 and target controller creation6F3658B0/6F37C420/6F37AAA0
(read-only original evidence retained locally); command slots are original
button descriptors, not assumed hotkeys. Drag thresholds, cancellation,
360-degree targeting and saved display settings derive from the touch design
contract in reference/ios/CIRCULAR_HERO_CONTROLS.md. Aspect/edge positions are
hand-computed in tests/ios/hero_skill.cpp. ASan/UBSan O2 model/production bridge
and original HUD helper PASS. Exact gate command is documented there.

| Mutant | Expected runtime assertion | Observed |
|---|---|---|
| HERO-LEASE-RELEASE | stale hero dispatch releases queue without a roof pick or reset | KILLED |
| HERO-LEASE-TICKET | duplicate old hero ticket cannot erase the newer command | KILLED |
| HERO-UI-PHONE-CTRL | notched phone sticky Ctrl clears centered palette | KILLED |
| HERO-UI-PHONE-PALETTE | notched phone follow control clears centered palette | KILLED |
| HERO-UI-AIM-OWNER | hidden neighbor cannot erase active skill reticle | KILLED |
| HERO-UI-EXTRA-LABEL | extra skill editor labels have valid localized ordinals | KILLED |
| HERO-UI-RETICLE | stationary held aim follows updated hero and camera | KILLED |
| HERO-UI-CONCURRENT | skill aiming allows concurrent camera and action controls | KILLED |
| HERO-UI-EXTRA-EDITOR | all twelve hero skill positions participate in layout editor | KILLED |
| HERO-UI-EXTRA-POSITIONS | extended hero skill circles do not overlap | KILLED |
| HERO-UI-EXTRA-CUSTOM | extra hero skill position survives validation and reaches dock | KILLED |
| HERO-OWNER | enemy hero has no controllable skill dock | KILLED |
| HERO-FLAG | original hero exclusion flag | KILLED |
| HERO-MIXED | ambiguous mixed selection not a guessed hero | KILLED |
| HERO-ORDERS | real ability order slots retained, move and attack omitted | KILLED |
| HERO-CANCEL | outside stick cancel radius sends no cast | KILLED |
| HERO-INSPECT | inspection does not cast on release | KILLED |
| HERO-ASPECT | vertical aiming respects screen aspect and world bounds | KILLED |
| HERO-AUTO-CAPTURE | hero skills captured automatically without a world pick | KILLED |
| HERO-TARGET-BIND | unrelated original target order cannot finish skill drag | KILLED |
| HERO-TARGET-IDENTITY | recycled target controller command rejected | KILLED |
| HERO-TARGET-GENERATION | hero generation changed before target rejects | KILLED |
| HERO-SUPERSEDE | superseded aim never finishes later | KILLED |
| HERO-NO-STALL | new skill supersedes pending aim without a 750ms input stall | KILLED |
| HERO-INVENTORY-REPLACE | inventory command supersedes pending skill aim | KILLED |
| HERO-POPUP-REPLACE | popup command supersedes pending skill aim | KILLED |
| HERO-SLOT | hero ability click uses original slot not QWER | KILLED |
| HERO-UI-OPACITY | hero dock respects saved button opacity | KILLED |
| HERO-UI-HIDDEN | extra hero skills respect individual saved hiding | KILLED |
| HERO-UI-COLLAPSE | hide all controls also hides automatic hero dock | KILLED |
| HERO-UI-GROUP | explicit disabled skill group hides automatic hero dock | KILLED |
| HERO-UI-TAP | hero tap dispatches actual skill slot | KILLED |
| HERO-UI-AIM | aim release queues target toward finger deflection | KILLED |
| HERO-UI-MULTITOUCH | multitouch stays cancelled until every contact lifts | KILLED |
| HERO-UI-AUTOCAST | lower chevron downward gesture retains autocast | KILLED |
| HERO-UI-CIRCLE | round controls have transparent corners, not square frames | KILLED |
| HERO-UI-SPACING | default hero skill circles have a visible gap | KILLED |
| HERO-UI-FILL | spell art fills circular well without an inset square | KILLED |
| HERO-UI-POPUP-CIRCLE | round controls have transparent corners, not square frames | KILLED |

All39 killed by the named runtime assertions; no compiler failure/timeout
counted. Final host and UIKit identity receipts confirm production unchanged
and scratch restored. Earlier target-controller identity mutation survivor
was corrected by changing payload+18 independently of the order triple;
earlier aspect survivor was corrected with a non-clamped expected .2 target.
Those failed attempts are preserved in build/hero-skill-tests, not passed off
as kills. The older43 popup host mutants were rerun and all KILLED too.

Final Chinese/English iPad and iPhone hero UIKit PASS; actual
production overlay/bridge Chinese/English iPad and English iPhone regressions
PASS and recorded in the local receipt. The harness validates
painted circular corners/well fill, default48pt skill gaps at phone/tablet
sizes, real button event handlers, original slot routing, tap/aim/inspection/
autocast, multiple-contact cancellation, selection invalidation, hardware and
saved hiding/opacity. Synthetic descriptor fixtures do not prove actual hero
spell execution, all-hero coverage or physical multi-touch acceptance.
Complete iPhoneOS O2/noLTO compile/link PASS, platform2/staticHLE/94560functions;
not re-signed/installed/launched on device. See build/hero-skill-tests receipts.

Review-derived RED logs:stale-lease-red,reticle-red,extra-slots-red,
hidden-neighbor-red and extra-label-red. Final39-case gate includes18host and
21UIKit mutations; each requires its exact runtime assertion. Original-source
and scratch-restored identity checks PASS. Extra12-slot editing/hidden-state
fixtures include phone-safe gaps and saved positions. The general phone
fixture retains a0.001pt rounding tolerance for UIKit's 12pt upkeep margin;
its failed diagnostic evidence is preserved, not counted as a runtime kill.

The phone regression also reproduced default follow/Ctrl overlap with the
centered palette under notch insets(0,62,20,62). Defaults moved; saved user
positions remain authoritative. Named RED logs and both exact mutants retained.
Phone production bridge now explicitly checks insufficient roof headroom
suppression, then translates its synthetic camera Y by-6 to make room for the
12-cell panel. Original fitting remains unchanged. The later display-link
camera fixture uses the same base translation and a relative .2 movement.
Prior phone failures are retained as diagnostic evidence, not accepted runs.
Host18 and old popup43 results reuse unchanged compiled C++ sources verified
against their identity receipts; the final21 UI gate includes both layout fixes.
Subsequent harness-only changes add headroom assertions; final full regressions
rerun, with no production edits after the final UI mutation gate.


## Optional hero movement joystick — 2026-11-06

VERIFIED: final O2 ASan/UBSan model, production CommandPopup bridge and extracted original HUD helper PASS. Changed behavior uses original TFT Move851986/Stop851972 descriptors, saved default-off opt-in and camera fallback.

| Mutant | Expected runtime assertion | Observed |
|---|---|---|
| HM-DEADZONE | dead zone cannot issue hero move | KILLED |
| HM-PACING | held move rate bounded to 160ms | KILLED |
| HM-HOLD | hero stick starts immediately | KILLED |
| HM-NORMALIZE | hero vector is finite and normalized | KILLED |
| HM-STOP | neutral requests immediate original stop | KILLED |
| HM-SUSPEND | spell aim pauses repeated move | KILLED |
| HM-IDENTITY | changed selection generation rejects move | KILLED |
| HM-RETRY | stop retry expires after 750ms | KILLED |
| HM-CLOCK | backward clock cannot flood commands | KILLED |
| HM-CANCEL | invalid vector cancels without commands | KILLED |
| HM-ORDER | completed aimed spell allows new hero movement | KILLED |
| HM-OWNER | movement dispatch rejects hero ownership changes | KILLED |
| HM-QUEUED | skill release itself preempts queued movement | KILLED |
| HM-GUARD | suspend revokes paced movement target guard | KILLED |
| HM-DEFER | quick skill waits for original Move cancellation | KILLED |
| HM-ESCAPE | cancel cannot Escape an unrelated original controller | KILLED |
| HM-ARTWORK | verified Move target transition preserves skill dock | KILLED |
| HM-INFLIGHT | mid-dispatch skill cancels Move before targeting | KILLED |
| HM-OFFERED | new gesture revokes deferred skill already offered to SDL | KILLED |
| HM-SPELL-COMPLETE | completed aimed spell allows new hero movement | KILLED |
| HM-COMPLETE | completed Move cannot stall next skill or Escape selection | KILLED |
| HM-SUPERSEDE | new explicit gesture revokes older deferred skill | KILLED |
| HM-ITEM-SUPERSEDE | new inventory command revokes older deferred skill | KILLED |
| HM-DEFER-DISPATCH | deferred quick skill reaches original ability slot | KILLED |
| HM-UI-DEFAULT | camera stick remains default mode | KILLED |
| HM-UI-ROUTE | optional hero stick sends movement without camera pan | KILLED |
| HM-UI-SUSPEND | skill gesture preempts move and release Stop | KILLED |
| HM-UI-TOGGLE | settings toggle enables optional hero movement | KILLED |
| HM-UI-PERSIST | hero movement option persists across overlay creation | KILLED |

New24host+5UIKit all KILLED by their exact named assertions; no timeout or compiler error counted. Final previous18hero host mutations also all KILLED. Each final identity receipt matches current production source and confirms scratch restoration. Earlier invalid harness attempts remain diagnostic, not kills. Results: build/hero-movement-mutations/{host,ui}-{results,identity}.json; build/hero-skill-mutations/{results,identity}.json.

Final clean Chinese iPad and iPhone hero UIKit fixtures PASS; English tablet/phone and production bridge fixtures are indexed in build/hero-movement-tests/receipt.json. UIKit tests execute real handlers with synthetic touches/descriptors; they do not prove physical gameplay. Full actual O2/noLTO iPhoneOS runtime/game compile+link PASS, platform2/staticHLE/94560functions; no new signing/install/gameplay launch. See reference/ios/HERO_MOVEMENT.md for reproducible commands and remaining acceptance.

## 2026-11-06 local signing launch gate

Independent expected behavior: Entry.mm refuses a pending host preflight before
the launcher; an installable local package must therefore reject that state too.
`test_ios_sign_probe.py` now has seven passing tests. New cases reject missing
and pending full-game stamps, accept a valid scoped observation, preserve probe
behavior, and prove CLI rejection occurs before profile access or App mutation.
RED: build/hero-delivery29/sign-launch-gate-red.log (two intended assertions).
GREEN and fresh exact mutations: build/sign-launch-mutation/results.tsv and
identity.json. The initial KILLED-OTHER run was a missing unittest marker-output
adapter, not a passing gate; retained diagnostic logs are superseded by the exact
results below. Only assertion failure markers are emitted, never tool errors.

| Mutant | Expected assertion | Observed | Result |
|---|---|---|---|
| IOS-SLG1: skip shared full-game launch validation | FAIL sign-game-launch-gate | FAIL sign-game-launch-gate | KILLED |
| IOS-SLG2: sign CLI reads profile without launch validation | FAIL sign-pending-before-tools | FAIL sign-pending-before-tools | KILLED |

Commands: `/opt/homebrew/bin/python3 -I tests/test_ios_sign_probe.py`,
`tests/test_ios_release_launch_gate.py`, `tests/test_ios_input_stamp.py` and
`tests/ios/sign_launch_mutation_gate.py` (same Python invocation). Existing release
gate rerun: seven exact KILLED, zero survivors, source unchanged/scratch restored.
Air build30's signature/link checks and actual launcher screenshot are separate
deployment evidence in build/hero-delivery30/receipt.json. No new map, optimized
full-runtime SEH or complete-game acceptance is inferred.


## 2026-11-07 Persistent mouse-placement diagnostics

`tests/ios/diagnostics_mutation_gate.py` uses the standard mutation runner on a
scratch copy. Final serial run has nine exact KILLED, no survivors or invalid
results. `build/diagnostics-mutation/identity.json` confirms unchanged production
sources and restored scratch copies. Earlier race/overlap/compiler/screenshot
transport failures are retained and excluded from acceptance.

| Mutant | Independent contract | Observed failure |
|---|---|---|
| IOS-DLG1 | Preserve startup across tail rotation | keep startup |
| IOS-DLG2 | Export no more than requested bytes | export tail bound |
| IOS-DLG3 | Do not dereference exported symlinks | symlink excluded |
| IOS-DLG4 | Keep small logs in the current part | small logs stay |
| IOS-DMW1 | Record physical button down and up | both mouse edges recorded |
| IOS-DMW2 | Record SDL event device and coordinates faithfully | mouse identity and position recorded |
| IOS-DUI1 | Keep prior session after abrupt process exit/relaunch | previous_session |
| IOS-DUI2 | Include runtime's separate fault reports | runtime_reports |
| IOS-DUI3 | Export only allowlisted runtime report names | private_excluded |

Production O2 storage runs with ASan/UBSan. Mouse watcher runs against the pinned
SDL 3.4.18 queue and verifies no coordinate mutation, no event consumption and
no typed-text collection. UIKit fixture uses synthetic log/report data and an
intentional `_exit(73)`, then actual launcher export/share presentation. It does
not reproduce the reported iPhone 12 Pro / iOS 16.2 building crash. Full iPhoneOS
link validation and original launcher import/LAN UI regressions are separate
checks. No new device installation or physical gameplay acceptance is claimed.
