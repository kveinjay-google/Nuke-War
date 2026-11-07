# Game-data import transaction (in progress, no device acceptance)

The chosen flow is: copy into an App-owned private preparation directory,
validate the complete compiled-input manifest, then atomically activate. The
original owner source stays read-only. Never merge directly into a working Game
directory. No non-atomic rename fallback is permitted.

`GameDataImport.h` currently implements only activation of a completed candidate
with no concurrent writer, before guest startup. It reuses the exact existing
15-file hash checker, opens held source/destination parent descriptors, rejects traversal/symlink leaves,
checks candidate identity after validation and uses Darwin renameatx_np:
RENAME_EXCL for first install; RENAME_SWAP for replacement. On replacement the
entire previous directory (including saves/maps/settings within it) is retained
at the private candidate location, even when active lives in Documents. Nothing is deleted. A failed syscall reports failure.
This is an atomic namespace transition, not a guarantee of persistence after
power loss, nor protection against a caller violating the no-writer precondition.

`GameDataPrepare.h` now implements the private core-copy phase: fixed 15 inputs,
held descriptor traversal with NOFOLLOW, exclusive new candidate/files, 64 KiB
buffer, EINTR/short-write handling, per-chunk cancellation and caller byte budget.
It flushes each file and revalidates the copied manifest before reporting ready.
Only core inputs are copied; arbitrary source files (including key files) are not.
Failures retain an incomplete private candidate for diagnosis and never activate it.
The caller must use a fresh candidate on retry; there is no merge or automatic
deletion. The byte budget is not a physical free-space reservation. Actual write
errors propagate. Callbacks run on the caller worker, never implicitly on UIKit.
Cancellation does not interrupt the final synchronous hash pass.

`GameDataMaps.h` copies only .w3m/.w3x (ASCII case-insensitive extension)
from optional Maps, retaining subdirectories and reporting each copied SHA256.
It rejects symlinks/nonregular entries, limits traversal to depth 8, 4096 total
entries (including skipped files/directories), 1024 relative-path bytes and the
remaining copy budget. An unsupported file is skipped, never executed. A missing
Maps is allowed. This validates containment/copying, not map compatibility.

`GameDataTransaction.h` now composes core preparation, maps, a final cancellation
boundary and atomic activation to Documents/Game. Initial statvfs free bytes minus
caller reserve bound the shared core+map budget with overflow protection; this is
an estimate, not a reservation. Failed/cancelled preparation never activates.
After the last cancellation boundary activation finishes and reports its actual
result; cancellation arriving during final validation/rename is not retroactive.
All previous directory data remains under the private candidate name on replacement.

`GameImportUI.mm` is now linked into the complete App. Entry checks the host
preflight/manifest first, then presents recovery for missing/mismatched data (or
explicit REFROZEN_IMPORT_DATA). The Files folder picker uses a security-scoped URL
and NSFileCoordinator; one background work item runs the transaction. UIKit stays
on the main thread. A pre-start native RunLoop keeps controls responsive, and
completion is delivered through CFRunLoopPerformBlock (dispatching to the same
main queue can deadlock if recovery was itself entered from that queue).
Cancellation also cancels outstanding file coordination; background expiration
requests cancellation and releases its background assertion. It cannot roll back
a completed atomic transition. Start is enabled only after success and Entry
revalidates the active data again before guest startup.

A JSON import receipt records map hashes and retained directory identity under
Application Support/GameImports. Retained folders can be selected for recovery,
which copies into a fresh candidate and revalidates; incomplete candidates may
also appear and are never assumed valid. No automatic cleanup/deletion occurs.

Simulator integration uses a separate synthetic test App, not the game App.
It invokes the actual import controller and button handler, checks copied maps,
retained old save, enabled Start, main-thread continuation and layout rectangles.
It does not automate the Files provider picker, security permission prompts,
physical touches or full game execution. Those remain unverified on device.
Retained recovery now lists all candidate directories newest-first, with local
modification dates and full unique names, in 12-entry pages. A centered scroll
panel keeps navigation/cancel visible on landscape iPad and iPhone. Pagination
updates views directly: UIKit alert transition completion was starved under the
pre-start synchronous run loop. Listing excludes symlinks; it does not establish
valid input. Selecting any entry still copies to a fresh candidate and performs
full validation. No candidate is deleted.

Further work: real Files-provider coordination/interruption tests and same-build
game startup/acceptance. Simulator handler tests do not establish provider or
physical touch behavior.

After a verified successful import, a failed replacement attempt restores the
Start button and explains that existing data remains available. An unverified
initial state stays disabled. Entry still revalidates all active core inputs
before guest startup; button state never bypasses that check. Synthetic UIKit
coverage executes success -> invalid source -> failure -> full active hash check
-> Start return. Provider cancellation and real interruptions remain unverified.

When explicitly opening import settings with already verified active data, Entry
passes that verification result and Start is immediately available. The API
default remains false for unverified callers. Final Entry validation still runs
after the controller returns; the UI flag never establishes data validity.
