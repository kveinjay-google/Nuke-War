# Touch artwork

The active artwork is `TouchBadges{Human,Orc,NightElf,Undead}-v2.png`: four
original painted fantasy command sheets, 36 semantic cells each. The runtime
automatically follows the local player's race unless a manual theme is saved.
Runtime order is Human, Orc, Night Elf, Undead.

Each 1254px sheet has a regular 6×6 grid of 209px cells. Independent cached
small rasters keep sheet memory bounded. Captions use native Chinese/English
text in the empty lower shelf; no duplicate keyboard-shortcut subtitles.
Wide editor controls use a small object crop beside their caption. The camera
stick retains its analog input geometry with an independently painted base and thumb. A native
fallback remains visible if an optional art file is unavailable.

See `TouchBadges-v2.json` for dimensions and hashes, `TouchBadges-v2-prompts.md`
for generation direction, and `TouchButtonArtwork.h` for semantic mappings.
The four v2 sheets and `TouchChrome-v3.png` are packaged under `TouchArt`.

The v3 1086×1448 transparent sheet has three columns (travel well, thumb,
nine-slice frame), four rows in runtime race order and 362px cells. Frame
centers stretch while corners retain their scale (32pt protected corner
regions for panels; compact 16pt caps for narrow button bars). Wide tools, palette and
settings chrome share these materials. Cache contains at most 12 components;
joystick motion does not allocate raster variants. See `TouchChrome-v3.json`
and `TouchChrome-v3-prompts.md` for dimensions, hashes and internal provenance.

`RaceActionAtlas.png` is the preserved 2026-10-28 experiment (8 columns/4 rows),
not consumed by the active renderer. None of these assets is extracted or
official Blizzard artwork. Internal provenance is recorded in the prompt file.
