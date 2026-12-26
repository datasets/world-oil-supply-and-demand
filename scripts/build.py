#!/usr/bin/env python3
"""How much oil the world produces and uses each month, and how much output is lost to outages, from table 3 of the
US Energy Information Administration's Short-Term Energy Outlook.

pip install openpyxl==3.1.5
python3 scripts/build.py            fetch the newest outlook and put its months into data/
python3 scripts/build.py --offline  rebuild from archive/ (five outlooks, 2010 to December 2026)
Then python3 scripts/guard.py ... (see .github/workflows/update.yml) compares with the published version.
"""
import calendar, csv, datetime, gzip, io, re, sys, time, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
URL = "https://www.eia.gov/outlooks/steo/xls/STEO_m.xlsx"
RAW, WORLD, LANDS = ROOT / "archive" / "steo-oil.csv.gz", ROOT / "data" / "world.csv", ROOT / "data" / "by-country.csv"
MONTHS = list(calendar.month_abbr)[1:]
# column: (code, words its label must contain)
COLS = {"production": ("papr_world", ("world",)), "consumption": ("patc_world", ("world",)), "outages_opec": ("padi_opec", ("opec",)), "outages_other": ("padi_nonopec", ("non-opec",)), "spare_capacity_opec": ("cops_opec", ("opec",)),
        "stocks_rich_countries": ("pasc_oecd_t3", ("oecd",)), "consumption_rich_countries": ("patc_oecd", ("oecd",)), "consumption_us": ("patc_us", ("united states", "u.s.")), "consumption_china": ("patc_ch", ("china",)), "consumption_india": ("patc_in", ("india",))}
CRUDE = {"Saudi Arabia": "sa", "Iran": "ir", "Iraq": "iz", "Kuwait": "ku", "Libya": "ly", "Nigeria": "ni", "Venezuela": "ve", "Algeria": "ag"}
LIQUID = {"United States": "us", "Russia": "rs", "China": "ch", "Canada": "ca", "Brazil": "br", "Norway": "no", "Mexico": "mx", "Kazakhstan": "kz", "Oman": "mu", "Colombia": "co", "India": "in", "United Arab Emirates": "tc", "Qatar": "qa"}
LATE = {"papr_tc", "papr_qa"}   # not on this measure in the older editions, so used from 2022
LAND = {**{("crude oil", c): (f"copr_{k}", (c.lower(),)) for c, k in CRUDE.items()}, **{("all oil liquids", c): (f"papr_{k}", (c.lower(), "u.s.") if k == "us" else (c.lower(),)) for c, k in LIQUID.items()}}
NEED = {**COLS, **LAND}
def fetch(url):
    for i in range(5):
        try: return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "DataHub (+https://datahub.io)"}), timeout=180).read()
        except OSError:
            if i == 4: raise
            time.sleep(15 * (i + 1))
def read(blob):
    """The month an outlook was issued, and its {(month, code): value} for table 3."""
    import openpyxl
    book = openpyxl.load_workbook(io.BytesIO(blob), read_only=True, data_only=True)
    d = {str(r[0]).strip(): r[3] for r in book["Dates"].iter_rows(values_only=True, max_row=9) if r[0]}
    issue = datetime.datetime.strptime(d["Forecast Month -"], "%B %Y").strftime("%Y-%m-01"); out = {}
    for name in [n for n in book.sheetnames if n[:1] == "3"]:
        rows = [list(r) for r in book[name].iter_rows(values_only=True)]; year, at = None, {}
        for i, (a, b) in enumerate(zip(rows[2], rows[3])):
            if isinstance(a, (int, float)): year = int(a)
            if b in MONTHS: at[i] = f"{year}-{MONTHS.index(b) + 1:02d}-01"
        assert len(set(at.values())) == 72 and max(at.values()) >= issue, ("months changed", name, len(at))
        for r in rows[4:]:
            code = str(r[0] or "").strip().lower(); words = next((w for c, w in NEED.values() if c == code), None)
            if not words: continue
            label = str(r[1] or "").lower(); assert any(w in label for w in words), ("row changed", code, label)
            for i, m in at.items():
                v = r[i]
                if isinstance(v, (int, float)): assert abs(out.get((m, code), v) - v) < 1e-6, ("two values for one series", code, m); out[m, code] = v
    gone = {c for c, _ in NEED.values()} - {c for _, c in out}; assert not gone or (issue < "2023" and gone <= LATE), ("series gone", issue, gone)
    return issue, out
def write(path, rows):
    with open(path, "w", newline="") as h: w = csv.DictWriter(h, list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)
live = "--offline" not in sys.argv
if live: issue, V = read(fetch(URL)); books = {issue: V}; world = {r["month"]: r for r in csv.DictReader(open(WORLD))}; lands = {(r["month"], r["country"]): r for r in csv.DictReader(open(LANDS))}
else:
    books, world, lands = {}, {}, {}
    for r in csv.DictReader(gzip.open(RAW, "rt")): books.setdefault(r["outlook"], {})[r["month"], r["code"]] = float(r["value"])
old = {m: dict(r) for m, r in world.items()}
for issue in sorted(books):
    V = books[issue]; f = lambda m, c, n=2: f"{V[m, c]:.{n}f}" if (m, c) in V else ""
    for m in sorted({m for m, _ in V}):
        p, c = V.get((m, "papr_world")), V.get((m, "patc_world")); a, b = V.get((m, "padi_opec")), V.get((m, "padi_nonopec")); past = m < issue
        world[m] = {"month": m, "kind": "past" if past else "forecast", "production": f(m, "papr_world"), "consumption": f(m, "patc_world"), "surplus": f"{p - c:.2f}", "outages": f"{a + b:.2f}" if past and a is not None and b is not None else "",
                    **{k: (f(m, code) if past or not k.startswith("outages") else "") for k, (code, _) in COLS.items() if k not in ("production", "consumption", "stocks_rich_countries")}, "stocks_rich_countries": f(m, "pasc_oecd_t3", 0)}
        for (what, land), (code, _) in LAND.items():
            if past and (m, code) in V and (code not in LATE or m >= "2022"): lands[m, land] = {"month": m, "country": land, "what": what, "million_barrels_a_day": f(m, code)}
            elif past: lands.pop((m, land), None)
months = sorted(world); n = lambda m: int(m[:4]) * 12 + int(m[5:7]); newest = max(books); past = [m for m in months if world[m]["kind"] == "past"]
assert months[0] == "2010-01-01" and all(n(b) - n(a) == 1 for a, b in zip(months, months[1:])) and past[-1] < newest and n(newest) - n(past[-1]) == 1, "a month missing"
if live: assert -5 <= (datetime.date.today() - datetime.date.fromisoformat(newest)).days <= 50, ("source has stopped", newest)
for m in months:
    r = world[m]; p, c = float(r["production"]), float(r["consumption"])
    assert 60 < p < 140 and 60 < c < 140 and abs(p - c) < 25 and 2000 < float(r["stocks_rich_countries"]) < 4500 and all(r[k] for k in ("spare_capacity_opec", "consumption_us", "consumption_china", "consumption_india", "consumption_rich_countries")), ("implausible", r)
    if r["kind"] == "past" and m >= "2011-01-01": assert r["outages"] and 0 <= float(r["outages"]) < 40, ("outages missing", r)
for m in past: want = {l for (_, l), (c, _) in LAND.items() if c not in LATE or m >= "2022"}; have = {l for l in want if (m, l) in lands}; assert have == want, ("country missing", m, want - have)
for m, r in old.items() if live else ():   # a month that was already past may be revised, within reason
    if r["kind"] == "past":
        for k, most in (("production", 4), ("consumption", 5), ("outages", 5), ("stocks_rich_countries", 150)): assert not r[k] or abs(float(r[k]) - float(world[m][k])) <= most, ("past month rewritten", m, k, r[k], world[m][k])
write(WORLD, [world[m] for m in months]); write(LANDS, [lands[k] for k in sorted(lands)])
print("outlook of", newest, "|", len(months), "months to", world[past[-1]], "|", len(lands), "country rows")
