"""Graphics-text static sweep: render every TIM in the given disc files into labelled contact sheets.

    python -X utf8 tools/gfx_sweep.py --out work/gfx/sweep [--max-side 1600] FILE..   (paths under work/disc1/tree)

Writes <out>/<file>_NN.png sheets (each tile labelled with its index) and <out>/index.tsv
(sheet, tile, file, offset, bpp, w, h). Prints every file it skipped and why; never drops one silently."""
import argparse
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tim  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "work", "disc1", "tree")


def sheets(items, max_side):
    """Shelf-pack (label, image) pairs into sheets no wider/taller than max_side."""
    pages, cur, x, y, rowh = [], [], 0, 0, 0
    for label, img in items:
        w, h = min(img.width, max_side), min(img.height + 10, max_side)
        if x + w > max_side:
            x, y, rowh = 0, y + rowh + 4, 0
        if y + h > max_side and cur:
            pages.append(cur)
            cur, x, y, rowh = [], 0, 0, 0
        cur.append((x, y, label, img))
        x += w + 4
        rowh = max(rowh, h)
    if cur:
        pages.append(cur)
    return pages


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-side", type=int, default=1600)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    idx = open(os.path.join(a.out, "index.tsv"), "a", encoding="utf-8")
    for rel in a.files:
        path = os.path.join(ROOT, rel)
        if not os.path.isfile(path):
            print(f"SKIP {rel}: not found")
            continue
        found = list(tim.scan(open(path, "rb").read()))
        if not found:
            print(f"SKIP {rel}: no TIM (other image format or none)")
            continue
        tag = rel.replace("/", "_")
        items = []
        for i, (info, img) in enumerate(found):
            bg = Image.new("RGBA", img.size, (64, 64, 64, 255))
            bg.alpha_composite(img)
            items.append((f"{i}", bg.convert("RGB")))
        for n, page in enumerate(sheets(items, a.max_side)):
            W = max(px + min(im.width, a.max_side) for px, _, _, im in page)
            H = max(py + min(im.height + 10, a.max_side) for _, py, _, im in page)
            sheet = Image.new("RGB", (W, H), (128, 0, 128))
            d = ImageDraw.Draw(sheet)
            for px, py, label, im in page:
                sheet.paste(im, (px, py + 10))
                d.text((px, py), label, fill=(255, 255, 0))
                info = found[int(label)][0]
                idx.write(f"{tag}_{n:02d}.png\t{label}\t{rel}\t{info['off']:#x}\t{info['bpp']}\t{info['w']}\t{info['h']}\n")
            sheet.save(os.path.join(a.out, f"{tag}_{n:02d}.png"))
        print(f"{rel}: {len(found)} TIMs")


if __name__ == "__main__":
    main()
