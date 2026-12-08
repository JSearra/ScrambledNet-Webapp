"""Fill a Partner Center Store listing export with the listings in every game language.

Usage: python windows/store_listing.py EXPORT_CSV OUT_CSV

EXPORT_CSV comes from Partner Center (Store listings > Export listings). The result
can be loaded with Import listings. Per language it sets the title, description,
short description, features and search terms; the screenshots already uploaded for
English are reused for every language.

The description starts with the game's own translated introduction
(src/locales/<code>.json); the rest comes from windows/store-listing.json.
"""
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TITLE = "Scrambled Net"

# Game locale -> Partner Center listing language(s)
COLUMNS = {"en": ["en", "en-us"], "zh": ["zh-hans"], "zh-Hant": ["zh-hant"]}


def strip_tags(text: str) -> str:
    return re.sub(r"<[^>]+>", "", text)


def listing_values(code: str, listing: dict) -> dict:
    game = json.loads((ROOT / "src" / "locales" / f"{code}.json").read_text(encoding="utf-8"))
    values = {
        "Title": TITLE,
        "Description": "\n\n".join(
            [strip_tags(game["instructions.intro"]), strip_tags(game["instructions.goal"]), listing["controls"]]
        ),
        "ShortDescription": listing["short"],
    }
    for i, feature in enumerate(listing["features"], 1):
        values[f"Feature{i}"] = feature
    for i, term in enumerate(listing["keywords"], 1):
        values[f"SearchTerm{i}"] = term
    return values


def main() -> None:
    export_csv, out_csv = Path(sys.argv[1]), Path(sys.argv[2])
    rows = list(csv.reader(export_csv.open(encoding="utf-8-sig", newline="")))
    header = rows[0]
    field_row = {row[0]: row for row in rows[1:]}

    # Screenshots of the existing English listing, reused for every language.
    shared = {
        name: next((row[c] for c in range(3, len(header)) if row[c]), "")
        for name, row in field_row.items()
        if name.startswith("DesktopScreenshot") and not name.startswith("DesktopScreenshotCaption")
        or name == "OverrideLogosForWin10"
    }

    listings = json.loads((ROOT / "windows" / "store-listing.json").read_text(encoding="utf-8"))
    for code, listing in listings.items():
        values = listing_values(code, listing)
        for column_name in COLUMNS.get(code, [code.lower()]):
            if column_name not in header:
                header.append(column_name)
                for row in rows[1:]:
                    row.append("")
            column = header.index(column_name)
            for name, row in field_row.items():
                if name in values:
                    row[column] = values[name]
                elif name.startswith("Feature") or name.startswith("SearchTerm"):
                    row[column] = ""  # drop leftovers beyond the current list
                elif shared.get(name):
                    row[column] = shared[name]

    with out_csv.open("w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows(rows)
    print(f"Wrote {out_csv}: {len(header) - 4} languages")


if __name__ == "__main__":
    main()
