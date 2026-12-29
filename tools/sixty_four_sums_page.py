#!/usr/bin/env python3
"""Card on family 382, "Sixty-four sums, four numbers": makes sixty_four_sums.html.

The page is tools/sixty_four_sums.template.html with the data file tools/sixty_four_sums.json put, byte for byte, into its
data block. Nothing else is changed, so the numbers the page shows are the numbers of the file, and the page's own checks
(in its script) run on exactly those.

Run: python3 tools/sixty_four_sums_page.py            writes sixty_four_sums.html
     python3 tools/sixty_four_sums_page.py --check    compares with the page on disk, and reads the data block back out of it

Standard library only.
"""
import hashlib, json, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
TEMPLATE = HERE / "sixty_four_sums.template.html"
DATA = HERE / "sixty_four_sums.json"
OUT = HERE.parent / "sixty_four_sums.html"
MARK = "@DATA@"
OPEN = '<script id="data" type="application/json">'


def build():
    template = TEMPLATE.read_text(encoding="utf-8")
    data = DATA.read_text(encoding="utf-8")
    if template.count(MARK) != 1:
        sys.exit("the template must hold the mark %s exactly once, found %d" % (MARK, template.count(MARK)))
    if "</script" in data.lower() or "<!--" in data:
        sys.exit("the data file holds text that would end or confuse a script block")
    json.loads(data)                                   # the block must be readable as JSON
    return template.replace(MARK, data.strip()), data


def main():
    page, data = build()
    if "--check" in sys.argv:
        on_disk = OUT.read_text(encoding="utf-8") if OUT.exists() else None
        same = on_disk == page
        print("sixty_four_sums.html", "is what this program makes" if same else "DIFFERS from what this program makes")
        if same:
            start = on_disk.index(OPEN) + len(OPEN)
            block = on_disk[start:on_disk.index("</script>", start)]
            back = block == data.strip()
            print("its data block", "is tools/sixty_four_sums.json, byte for byte" if back else "DIFFERS from tools/sixty_four_sums.json",
                  "(sha256 of the file %s)" % hashlib.sha256(DATA.read_bytes()).hexdigest()[:16])
            same = back
        sys.exit(0 if same else 1)
    OUT.write_text(page, encoding="utf-8")
    print("wrote", OUT.name, len(page.encode("utf-8")), "bytes; data", hashlib.sha256(DATA.read_bytes()).hexdigest()[:16])


if __name__ == "__main__":
    main()
