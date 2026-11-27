# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| fonts/spleen-8x16.bdf | https://github.com/fcambus/spleen 2.1.0 | BSD-2-Clause (`fonts/spleen-LICENSE`) | yes, as rendered glyphs; licence text goes in the release README | all English text (digraph cells, `tools/font.py`) | column 7 cleared on `T` and `*`; `…` and `—` drawn |
