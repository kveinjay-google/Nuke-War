# Five-page launcher

The user requests Home, Resources, Help, About and Licenses, with a simple Home that shows Start game only when validated data exists, otherwise Import resources. Reuse the original frost citadel art, restrained gold/blue UIKit typography and controls; use persistent bottom navigation with five destinations, safe areas and scrollable secondary pages. No new artwork is necessary.

Resources retains all existing transactional import, cancellation, recovery and diagnostics. Page switches must retain progress and verification state; never bypass validation. Home's import action enters Resources; its Start action uses the existing synchronous startup gate. During import, Home's primary action returns to progress instead of starting.

Help provides complete bilingual folder/ZIP, Files/iCloud/external/SMB, Finder and trusted-LAN instructions, required version, storage, validation, recovery and troubleshooting. About credits upstream and iOS work without inventing an organization, exposes the upstream official website from .website/README.md, source repository, version and non-affiliation. Licenses provides offline full texts and component roles, separating runtime components from host-only tools and proprietary game data. Package actual retained dependency license files, including FFmpeg LGPL build configuration, rather than assuming the macOS release inventory applies to iOS.

Acceptance: synthetic UIKit navigation and import tests in both languages and iPad/iPhone landscape; visual inspection; existing import mutation gate; full optimized iPhoneOS link and audit, signed personal package. Device work remains paused for cooling. Preserve existing dirty thermal/player test files. No public release.
