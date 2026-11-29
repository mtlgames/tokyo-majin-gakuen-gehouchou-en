News pages (瓦版), group `news`. One data file per issue: gfx/news/NN.txt (NN = issue number 01..23); the code is
tools/gfx_news.py (never edit it to add an issue). Rebuild: python -X utf8 tools/gfx_news.py [N ..]

Adding issue N (TIM base b = 8*(N-1); tiles b+0 and b+4 are blank paper):
 1. Stitch: python -X utf8 tools/gfx_news.py  needs a data file first, so for the first look run
      python -X utf8 -c "import sys;sys.path.insert(0,'tools');import gfx_news as g;g.stitch(N).save('work/gfx/tmp_news/pN.png')"
    Page is 360x768, upright (see gfx_news.py docstring). Read it zoomed: crop + resize x3..x5 (LANCZOS) in pieces;
    furigana rows are the tiny text above each text row. Text rows run LEFT TO RIGHT, top to bottom (not vertical).
 2. Copy gfx/news/01.txt to NN.txt, keep its block order and kinds, change coordinates and English.
 3. Find each clear rect: it must lie strictly INSIDE the paper (the clear step erases every dark pixel in it,
    frame lines included). Check with pageNN_en.png vs pageNN_jp.png in work/gfx/tmp_news/ and adjust.
 4. Run tools/gfx_news.py N; it asserts nothing changes outside the rects, rewrites gfx/news.tsv rows (kept for the
    other issues) and gfx/out/news/*.png. Then check: gfx.encode for each TIM and sheet.py compare as in the brief.

Block syntax:  @kind x,y,w,h [clear=x,y,w,h;x,y,w,h] [align=l|c]   then English lines (joined with a space;
a line containing | forces line breaks). clear= defaults to the block rect. Comment lines start with #.
Kinds (font, size, fixed for every issue): mast Kaushan Script <=30 shrink-to-fit one line; head PT Sans Narrow
Bold 12, centred, wraps; body PT Sans Narrow Regular 12, pitch 13, left, wraps, top aligned; label PT Sans Narrow
Bold 12 centred wraps (boxes, caption, signature); list Bold 11 one line, squeezed up to 20 percent to fit;
rot Bold 11 rotated CCW (left border date strip). Ink colour is near black (12,12,8), snapped to the CLUT.
An overflowing block aborts the run with its size: shorten the English (never drop a fact silently, note it).
