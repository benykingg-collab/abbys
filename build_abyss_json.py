import csv
import io
import json
import os
import re
import urllib.parse
import urllib.request
from datetime import datetime, timezone

ANCHORS = {
    "קומה": "chambers",
    "שם הדמות": "characters",
    "סוג יריב / שאלה": "rotations",
    "דמות (יריב)": "enemies",
    "דמות (ארטיפקט)": "artifacts",
    "דמות (טאלנט)": "talentNotes",
}
STOP_LABELS = set(ANCHORS.keys()) | {"סך כוכבים שנצברו"}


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
        return [10] * max(1, count)
    parts = []
    for item in s.split(","):
        item = item.strip()
        if item.isdigit():
            parts.append(int(item))
    if not parts:
        return [10] * max(1, count)
    while len(parts) < count:
        parts.append(10)
    return parts


def split_character_name(name):
    s = str(name or "").strip()
    idx = s.find("(")
    if idx != -1 and s.endswith(")"):
        display = s[:idx].strip()
        academic = s[idx + 1:-1].strip()
        return display or s, academic
    return s, ""


def get_base_name(name):
    return str(name or "").split("(")[0].strip()


def cell(row, idx):
    return str(row[idx] or "").strip() if idx < len(row) else ""


def fetch_sheet_names(sheet_id):
    html_url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/htmlview"
    req = urllib.request.Request(html_url, headers={"User-Agent": "Mozilla/5.0"})
    names = []
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            html = resp.read().decode("utf-8", errors="ignore")
        for match in re.findall(r'items\.push\(\{name:\s*"((?:[^"\\]|\\.)*)"', html):
            decoded = json.loads(f'"{match}"').strip()
            if decoded and decoded not in names:
                names.append(decoded)
    except Exception:
        pass

    if not names:
        names = ["יסודות המימון א", "מתמטיקה בגרות יא"]
    return names


def fetch_gviz_sheets(sheet_id):
    sheet_names = fetch_sheet_names(sheet_id)
    result = {}
    for name in sheet_names:
        q = urllib.parse.quote(name)
        csv_url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/gviz/tq?tqx=out:csv&headers=0&sheet={q}"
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
    chambers = []
    characters = []
    rotations = []
    enemies_map = {}
    artifacts_map = {}
    talent_notes_map = {}

    found_tables = []
    for r_idx, row in enumerate(rows):
        for c_idx, raw_val in enumerate(row):
            val = str(raw_val or "").strip()
            if val in ANCHORS:
                found_tables.append((r_idx, c_idx, ANCHORS[val]))

    for start_r, start_c, table_type in found_tables:
        for r_idx in range(start_r + 1, len(rows)):
            row = rows[r_idx]
            c0 = cell(row, start_c)
            if c0 in STOP_LABELS:
                break
            if not c0:
                continue

            c1 = cell(row, start_c + 1)
            c2 = cell(row, start_c + 2)
            c3 = cell(row, start_c + 3)

            if table_type == "chambers" and c2:
                chambers.append({
                    "floor": c0,
                    "topic": c1,
                    "chamber": c2,
                    "subtopic": c3,
                    "stars": parse_num(cell(row, start_c + 4)),
                    "status": cell(row, start_c + 5),
                    "notes": cell(row, start_c + 6),
                })
            elif table_type == "characters" and c1:
                display_name, academic_title = split_character_name(c0)
                talents_raw = cell(row, start_c + 4) or "יכולת בסיסית"
                talents_list = [s.strip() for s in talents_raw.split("|") if s.strip()] or ["יכולת בסיסית"]
                talent_levels = parse_talent_levels(c3, len(talents_list))
                computed_level = round(sum(talent_levels) / len(talent_levels)) if talent_levels else 10
                color_val = cell(row, start_c + 6)
                characters.append({
                    "name": c0,
                    "displayName": display_name,
                    "academicTitle": academic_title,
                    "role": c1,
                    "level": computed_level or parse_num(c2) or 10,
                    "talentLevels": talent_levels,
                    "talents": talents_list,
                    "desc": cell(row, start_c + 5),
                    "color": color_val if color_val.startswith("#") else "#fbbf24",
                    "imageUrl": cell(row, start_c + 7),
                    "enemies": [],
                    "artifacts": [],
                    "talentNotes": {},
                })
            elif table_type == "rotations" and c1:
                rotations.append({"enemy": c0, "team": c1, "steps": c2})
            elif table_type == "enemies" and c1:
                key = get_base_name(c0)
                enemies_map.setdefault(key, []).append({"name": c1, "tip": c2})
            elif table_type == "artifacts" and c1:
                key = get_base_name(c0)
                artifacts_map.setdefault(key, []).append({"slot": c1, "title": c2 or c1, "sample": c3})
            elif table_type == "talentNotes" and c1:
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
