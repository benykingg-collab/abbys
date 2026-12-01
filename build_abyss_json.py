import csv
import io
import json
import os
import re
import urllib.request
from datetime import datetime, timezone

VALID_ROLES = {"Main DPS", "Sub-DPS", "Support", "DPS", "Healer", "Buffer"}


def parse_num(val):
    if val is None:
        return 0
    cleaned = str(val).replace(",", ".").strip()
    try:
        return float(cleaned)
    except ValueError:
        return 0


def parse_talent_levels(val, count):
    s = str(val or "").strip()
    if not s:
        return [1] * max(1, count)
    parts = []
    for item in s.split(","):
        item = item.strip()
        if item.isdigit():
            parts.append(int(item))
    if not parts:
        return [1] * max(1, count)
    while len(parts) < count:
        parts.append(1)
    return parts


def get_base_name(name):
    return str(name or "").split("(")[0].strip()


def fetch_gviz_sheets(sheet_id):
    # קורא גיליונות מהטבלה דרך נקודת הקצה הציבורית של GViz (כשגישת הקישור פתוחה לצפייה)
    meta_url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/gviz/tq?tqx=out:json"
    req = urllib.request.Request(meta_url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        raw = resp.read().decode("utf-8")
    m = re.search(r"google\.visualization\.Query\.setResponse\((.*)\);?\s*$", raw, re.S)
    sheet_names = []
    if m:
        payload = json.loads(m.group(1))
        rows = payload.get("table", {}).get("rows", [])
        for r in rows:
            cells = r.get("c", [])
            if cells and cells[0] and cells[0].get("v"):
                name = str(cells[0]["v"]).strip()
                if name and name not in sheet_names:
                    sheet_names.append(name)

    if not sheet_names:
        sheet_names = ["מתמטיקה בגרות יא", "יסודות המימון א"]

    result = {}
    for name in sheet_names:
        q = urllib.parse.quote(name)
        csv_url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/gviz/tq?tqx=out:csv&sheet={q}"
        try:
            creq = urllib.request.Request(csv_url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(creq, timeout=20) as cresp:
                text = cresp.read().decode("utf-8")
            reader = list(csv.reader(io.StringIO(text)))
            if reader:
                result[name] = reader
        except Exception:
            continue
    return result


def parse_sheet_rows(rows):
    mode = ""
    chambers = []
    characters = []
    rotations = []
    enemies_map = {}
    artifacts_map = {}
    talent_notes_map = {}

    for row in rows:
        padded = list(row) + [""] * max(0, 9 - len(row))
        c0 = str(padded[0] or "").strip()
        c1 = str(padded[1] or "").strip()
        c2 = str(padded[2] or "").strip()
        c3 = str(padded[3] or "").strip()
        c6 = str(padded[6] or "").strip()
        c7 = str(padded[7] or "").strip()

        if not c0 or c0 == "סך כוכבים שנצברו":
            mode = ""
            continue

        if c0 == "קומה":
            mode = "chambers"
            continue
        if c0 == "שם הדמות":
            mode = "characters"
            continue
        if c0 == "סוג יריב / שאלה":
            mode = "rotations"
            continue
        if c0 == "דמות (יריב)":
            mode = "enemies"
            continue
        if c0 == "דמות (ארטיפקט)":
            mode = "artifacts"
            continue
        if c0 == "דמות (טאלנט)":
            mode = "talentNotes"
            continue

        if not mode:
            if c0.startswith("קומה") and c2.startswith("חדר"):
                mode = "chambers"
            elif c1 in VALID_ROLES or c6.startswith("#"):
                mode = "characters"

        if mode == "chambers" and c2:
            chambers.append({
                "floor": c0,
                "topic": c1,
                "chamber": c2,
                "subtopic": c3,
                "stars": parse_num(padded[4]),
                "status": str(padded[5] or "").strip(),
                "notes": c6,
            })
        elif mode == "characters" and c1:
            talents_list = [s.strip() for s in str(padded[4] or "יכולת בסיסית").split("|") if s.strip()] or ["יכולת בסיסית"]
            talent_levels = parse_talent_levels(padded[3], len(talents_list))
            computed_level = sum(talent_levels)
            characters.append({
                "name": c0,
                "role": c1,
                "level": computed_level or parse_num(padded[2]) or 1,
                "talentLevels": talent_levels,
                "talents": talents_list,
                "desc": str(padded[5] or "").strip(),
                "color": c6 if c6.startswith("#") else "#fbbf24",
                "imageUrl": c7,
                "enemies": [],
                "artifacts": [],
                "talentNotes": {},
            })
        elif mode == "rotations" and c1:
            rotations.append({"enemy": c0, "team": c1, "steps": c2})
        elif mode == "enemies" and c1:
            key = get_base_name(c0)
            enemies_map.setdefault(key, []).append({"name": c1, "tip": c2})
        elif mode == "artifacts" and c1:
            key = get_base_name(c0)
            artifacts_map.setdefault(key, []).append({"slot": c1, "title": c2 or c1, "sample": c3})
        elif mode == "talentNotes" and c1:
            key = get_base_name(c0)
            talent_notes_map.setdefault(key, {})[c1] = c2

    for ch in characters:
        key = get_base_name(ch["name"])
        ch["enemies"] = enemies_map.get(key, [])
        ch["artifacts"] = artifacts_map.get(key, [])
        ch["talentNotes"] = talent_notes_map.get(key, {})

    if chambers or characters:
        return {"chambers": chambers, "characters": characters, "rotations": rotations}
    return None


def main():
    sheet_id = os.environ.get("SHEET_ID", "").strip()
    if not sheet_id:
        raise RuntimeError("Missing SHEET_ID environment variable")

    sheets_raw = fetch_gviz_sheets(sheet_id)
    db = {}
    for name, rows in sheets_raw.items():
        parsed = parse_sheet_rows(rows)
        if parsed:
            db[name] = parsed

    os.makedirs("data", exist_ok=True)
    out = {
        "updatedAt": datetime.now(timezone.utc).isoformat(),
        "db": db,
    }
    with open("data/abyss.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
