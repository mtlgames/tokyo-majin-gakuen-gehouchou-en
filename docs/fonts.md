# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| fonts/spleen-8x16.bdf | https://github.com/fcambus/spleen 2.1.0 | BSD-2-Clause (`fonts/spleen-LICENSE`) | yes, as rendered glyphs; licence text goes in the release README | nothing since D41 (was: digraph cells); kept for reference | column 7 cleared on `T` and `*`; `…` and `—` drawn |
| fonts/KaushanScript-Regular.ttf | https://github.com/google/fonts/tree/main/ofl/kaushanscript (main, 2026-11-29) | SIL OFL 1.1 (`fonts/KaushanScript-OFL.txt`) | yes, as rendered pixels | brush lettering: battle turn banners (`gfx/banners.tsv`), other brush graphics | none |
| fonts/Cinzel.ttf | https://github.com/google/fonts/tree/main/ofl/cinzel (variable wght, main, 2026-11-29) | SIL OFL 1.1 (`fonts/Cinzel-OFL.txt`) | yes, as rendered pixels | display serif for titles and cards (graphics) | none |
| fonts/PTSansNarrow-Regular.ttf, -Bold.ttf | https://github.com/google/fonts/tree/main/ofl/ptsansnarrow (main, 2026-11-29) | SIL OFL 1.1 (`fonts/PTSansNarrow-OFL.txt`) | yes, as rendered pixels | small labels and condensed text in graphics; Regular 14 px = the proportional item-description font (`font.prop_letters`, VWF) and, since D41, all digraph text (`font.cell`) | none (comma / semicolon tail pixel set by hand in the rendered glyph) |
| fonts/LiberationSansNarrow-Regular.ttf, -Bold.ttf | Liberation Fonts 1.x, copied from tokyo-majin-gakuen-kenpuuchou-psx `font/` (2026-12-01) | GPL-2.0 (`fonts/LiberationSansNarrow-LICENSE.txt`; Liberation 1.x adds a font exception, not in that file: verify before release) | yes, as rendered pixels | Feng Shui narration pages (`gfx/bgpic.tsv` class feng), matching kenpuuchou's style | none |
