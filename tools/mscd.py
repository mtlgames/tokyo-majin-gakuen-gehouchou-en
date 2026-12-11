"""MSCD bytecode walker (docs/re/formats.md §MSCD; VM at SLPS 0x8003A314, jump table 0x800111B8).

    python -X utf8 tools/mscd.py FILE.MFP   # walks every MSCD entry, prints op counts and jump targets check

Header: 'MSCD', u32 3, u32 size, u32 ?; code from 0x10. Instructions (u16 op first, each 4-aligned):
  5 jump: u32 @4 = target offset from the code (0x10)     6 host command: u16 @2 = arg bytes, 4 + that
  7 var op 12   8 text: u16 slot, u16 len incl NUL, 6 + len   9 compare (skips the next instruction) 12
  10 host 4   11 host 8   12 host 12   13 host 16   14 host 20
"""
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import font  # noqa: E402

FIXED = {7: 12, 9: 12, 10: 4, 11: 8, 12: 12, 13: 16, 14: 20, 5: 8}


def walk(m):
    """MSCD entry bytes -> [(offset, op, length)]; raises on an unknown op or a walk that misses the end."""
    end = int.from_bytes(m[8:12], "little")
    pos, out = 0x10, []
    while pos < end:
        op = int.from_bytes(m[pos:pos + 2], "little")
        if op == 6:
            n = 4 + int.from_bytes(m[pos + 2:pos + 4], "little")
        elif op == 8:
            n = 6 + int.from_bytes(m[pos + 4:pos + 6], "little")
        elif op in FIXED:
            n = FIXED[op]
        else:
            raise ValueError(f"op {op} at {pos:#x}")
        out.append((pos, op, n))
        pos = (pos + n + 3) & -4
    if pos != end:
        raise ValueError(f"walk ends at {pos:#x}, size {end:#x}")
    return out


def target(m, pos):
    """Jump target as an entry offset: the u32 counts from the code start (0x10); every target in EFCADV/EFCSLG/
    EFCSIKI lands on an instruction or the end."""
    return 0x10 + int.from_bytes(m[pos + 4:pos + 8], "little")


def place(m, texts, screen=320, margin=8):
    """EFCADV/EFCSLG: each text line's x is baked in the op-7 `var 0xB3 = x` before it (sub-op 0), set for the JP
    width (8 px a byte). -> m with x redone for the new widths: a line centred in the JP (on the screen, or sharing
    its centre with a line of another width) stays centred on that centre; left-aligned lines sharing an x shift left
    together, only as far as the longest needs to end `margin` px from the edge. Same size, so offsets keep."""
    lines, xpos = [], None  # (x value offset, x, JP width, new width)
    for p, op, n in walk(m):
        if op == 7 and m[p + 2:p + 6] == b"\xb3\0\0\0":
            xpos = p + 8
        elif op == 8:
            if xpos is not None:
                wj = 8 * (int.from_bytes(m[p + 4:p + 6], "little") - 1)
                lines.append((xpos, int.from_bytes(m[xpos:xpos + 4], "little"), wj,
                              font.text_px(texts[p]) if p in texts else wj))  # px: proportional credits (D44)
            xpos = None
    centre = Counter()
    for _, x, wj, _ in {(0, x, wj, 0) for _, x, wj, _ in lines}:
        centre[x * 2 + wj] += 1  # 2 * centre
    shift = Counter()
    for _, x, wj, we in lines:
        if not (abs(x * 2 + wj - screen) <= 16 or centre[x * 2 + wj] > 1):
            shift[x] = max(shift[x], x + we - (screen - margin))
    out = bytearray(m)
    for xpos, x, wj, we in lines:
        c2 = x * 2 + wj
        nx = (c2 - we) // 2 if abs(c2 - screen) <= 16 or centre[c2] > 1 else x - shift[x]
        nx = max(0, min(nx, screen - margin - we)) if we + 2 * margin <= screen else max(0, (screen - we) // 2)
        out[xpos:xpos + 4] = nx.to_bytes(4, "little")
    return bytes(out)


def recentre(m, texts, screen=320):
    """EFCSLG tutorial pages: x counts half pixels (a JP line centred on the screen has x + 8 px a byte = 320).
    -> m with those centred lines re-centred for their new widths. Lines placed beside figures, or holding a
    button-icon gap (a 　 the icon is drawn over at a fixed spot), keep their x. Same size, so offsets keep."""
    out, xpos = bytearray(m), None
    for p, op, _ in walk(m):
        if op == 7 and m[p + 2:p + 6] == b"\xb3\0\0\0":
            xpos = p + 8
        elif op == 8:
            n = int.from_bytes(m[p + 4:p + 6], "little") - 1
            if xpos is not None and p in texts and "　" not in m[p + 6:p + 6 + n].decode("cp932", "replace") \
                    and abs(int.from_bytes(m[xpos:xpos + 4], "little") + 8 * n - screen) <= 16:
                out[xpos:xpos + 4] = max(0, screen - 8 * len(texts[p])).to_bytes(4, "little")
            xpos = None
    return bytes(out)


def rebuild(m, texts):
    """texts: {offset of an op-8 instruction: new string bytes (no NUL)} -> new entry, jumps relocated."""
    ins = walk(m)
    size = int.from_bytes(m[8:12], "little")
    new, moved = bytearray(m[:0x10]), {}
    for p, op, n in ins:
        moved[p] = len(new)
        if p in texts:
            s = texts.pop(p) + b"\0"
            new += m[p:p + 4] + len(s).to_bytes(2, "little") + s
        else:
            new += m[p:(p + n + 3) & -4]  # pad bytes are not always 0 (stale bytes after a shortened string)
        new += b"\0" * ((-len(new)) % 4)
    assert not texts, f"no text instruction at {sorted(map(hex, texts))}"
    moved[size] = len(new)
    for p, op, n in ins:
        if op == 5:
            t = target(m, p)
            assert t in moved, f"jump at {p:#x} to {t:#x}: no instruction start"
            q = moved[p]
            new[q + 4:q + 8] = (moved[t] - 0x10).to_bytes(4, "little")
    new[8:12] = len(new).to_bytes(4, "little")
    return bytes(new + m[size:])  # bytes after the code (MFP entry padding) stay


def main():
    sys.path.insert(0, __file__.rsplit("\\", 1)[0].rsplit("/", 1)[0])
    import mfp
    from collections import Counter
    d = open(sys.argv[1], "rb").read()
    ops, bad, n = Counter(), 0, 0
    for _, o, s in mfp.parse(d)[1]:
        m = d[o:o + s]
        if m[:4] != b"MSCD":
            continue
        n += 1
        try:
            ins = walk(m)
        except ValueError as e:
            print(f"entry @{o:#x}: {e}")
            bad += 1
            continue
        starts = {p for p, _, _ in ins} | {int.from_bytes(m[8:12], "little")}
        for p, op, _ in ins:
            ops[op] += 1
            if op == 5 and target(m, p) not in starts:
                print(f"entry @{o:#x}: jump at {p:#x} -> {target(m, p):#x} not an instruction")
                bad += 1
        assert rebuild(m, {}) == m, f"entry @{o:#x}: identity rebuild differs"
    print(f"{n} MSCD entries, {bad} bad; ops {dict(sorted(ops.items()))}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
