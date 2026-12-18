import json, sys, datetime
START = datetime.date(2026, 12, 18)
FULL = datetime.date(2026, 12, 28)
TRAVEL = [(datetime.date(2026, 12, 24) + datetime.timedelta(days=i)).isoformat() for i in range(4)]

def num(s):
    s = (s or "").strip().replace("%", "").replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None

def iso(s):
    d, m, y = s.split("/")
    return f"{y}-{int(m):02d}-{int(d):02d}"

def cell(r, i):
    return r[i].strip() if i < len(r) else ""

def build(resumen_path, checklist_path, out_path):
    res = json.load(open(resumen_path))["values"]
    chk = json.load(open(checklist_path))["values"]
    weeks = []
    for r in res:
        if not cell(r, 1):
            continue
        p = num(cell(r, 8))
        weeks.append({
            "n": int(cell(r, 0)), "from": iso(cell(r, 1)), "to": iso(cell(r, 2)),
            "score": None if p is None else p / 100,
            "cumplidos": int(num(cell(r, 9)) or 0), "sinCargar": int(num(cell(r, 10)) or 0),
            "estado": cell(r, 11), "racha": int(num(cell(r, 12)) or 0),
            "horas": num(cell(r, 6)) or 0, "paginas": int(num(cell(r, 7)) or 0),
        })
    days = []
    for r in chk:
        if not cell(r, 0):
            continue
        d = iso(cell(r, 0))
        if datetime.date.fromisoformat(d) < START:
            continue
        g, p = num(cell(r, 18)), num(cell(r, 19))
        days.append({
            "date": d, "dow": cell(r, 1),
            "pasantia": cell(r, 4), "objetivo": num(cell(r, 5)) or 0, "horas": num(cell(r, 6)),
            "gym": cell(r, 7), "dormi": cell(r, 8), "desperto": cell(r, 9), "reels": cell(r, 10),
            "lectura": num(cell(r, 14)), "proyecto": cell(r, 16),
            "pct": None if (g is None or not p) else g / p, "estado": cell(r, 21),
        })
    now = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-3)))
    data = {"updated": now.isoformat(timespec="minutes"), "start": START.isoformat(), "full": FULL.isoformat(), "viaje": TRAVEL, "weeks": weeks, "days": days}
    json.dump(data, open(out_path, "w"), ensure_ascii=False, separators=(",", ":"))
    return data

if __name__ == "__main__":
    d = build(*sys.argv[1:4])
    print(len(d["weeks"]), "semanas,", len(d["days"]), "días")
