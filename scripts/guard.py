#!/usr/bin/env python3
"""Compare freshly built CSVs with the published ones (git HEAD); stop the update if something looks wrong.

python3 scripts/guard.py FILE KEY[,KEY] DATECOL MAXAGEDAYS ABS REL MAXCHANGED   (seven values per file, repeatable)
ABS may set a limit of its own for a column: 30000,price=1.5
Stops when a published row or value has gone, the newest date is not at least as late as before or is older than
MAXAGEDAYS, more than MAXCHANGED values differ, or one differs by more than ABS and by more than the share REL.
Stops too when a new row moves further from the row before it than twice the largest step (or 1.5 times the largest ratio)
ever published in that column,
or when a column that was filled at the newest date before is empty at the newest date now.
"""
import csv, datetime, io, subprocess, sys
def table(text, keys): 
    out = {}
    for r in csv.DictReader(io.StringIO(text)):
        k = tuple(r[x] for x in keys); assert k not in out, ('repeated row', k); out[k] = r
    return out
a = sys.argv[1:]; assert a and len(a) % 7 == 0, __doc__
for f, keys, dcol, age, ab, rel, limit in zip(*[iter(a)] * 7):
    keys = keys.split(','); old = table(subprocess.run(['git', 'show', f'HEAD:{f}'], capture_output=True, text=True, check=True).stdout, keys); new = table(open(f, newline='').read(), keys)
    assert not set(old) - set(new), (f, 'published rows gone', sorted(set(old) - set(new))[:3])
    last = lambda t: max(r[dcol] for r in t.values())
    assert last(new) >= last(old), (f, 'newest date went back')
    d = last(new) + {4: '-12-31', 7: '-01'}.get(len(last(new)), '')   # year, month or day
    assert (datetime.date.today() - datetime.date.fromisoformat(d)).days <= int(age), (f, 'source has stopped', d)
    assert len(new) - len(old) <= max(60, .05 * len(old)), (f, 'too many new rows', len(new) - len(old))
    changed = 0
    for k, o in old.items():
        assert list(o) == list(new[k]), (f, 'columns changed')
        for c, v in o.items():
            w = new[k][c]
            if v == w: continue
            assert w != '', (f, 'published value now blank', k, c)
            if v == '': continue
            changed += 1
            try: x, y = float(v), float(w)
            except ValueError: continue
            lim = dict(p.split('=') for p in ab.split(',')[1:]).get(c, ab.split(',')[0])
            assert abs(x - y) <= float(lim) or abs(x - y) <= float(rel) * abs(x), (f, 'value rewritten', k, c, v, w)
    assert changed <= int(limit), (f, 'history rewritten', changed)
    group = lambda k: tuple(x for x, n in zip(k, keys) if n != dcol)
    def steps(t):   # size of each step from one row to the next, by group and column
        prev = {}
        for k in sorted(t, key=lambda k: t[k][dcol]):
            for c, v in t[k].items():
                try: v = float(v) if c not in keys else None
                except ValueError: v = None
                if v is None: continue
                if (group(k), c) in prev: p = prev[group(k), c]; yield k, c, abs(v - p), max(v, p) / min(v, p) if min(v, p) > 0 else 1
                prev[group(k), c] = v
    top = {}
    for k, c, s, q in steps(old): a, b = top.get(c, (0, 1)); top[c] = max(a, s), max(b, q)
    for k, c, s, q in steps(new): assert k in old or (s <= 2 * top[c][0] and (q <= 1.5 * top[c][1] or s <= .5 * top[c][0])), (f, 'jump', k, c, new[k][c])
    def filled(t, d): return {c for r in t.values() if r[dcol] == d for c, v in r.items() if v != ''}
    assert (a := filled(old, last(old))) <= (b := filled(new, last(new))), (f, 'column empty at the newest date', a - b)
    print(f, len(new), 'rows, newest', last(new), '| new', len(new) - len(old), '| revised', changed)
