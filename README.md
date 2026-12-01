# Spiral Abyss — GitHub Live Sync

מבנה מוכן להעלאה ל-GitHub (כולל GitHub Pages + GitHub Actions) להחלפה שוטפת של נתוני האביס מהגיליון.

## קבצים בחבילה
- `index.html` — הממשק החי של האביס (מתארח ב-GitHub Pages ומושך נתונים אוטומטית מ-`./data/abyss.json`).
- `scripts/build_abyss_json.py` — סקריפט Python שמייצר את `data/abyss.json` מהגיליון.
- `.github/workflows/sync-abyss.yml` — Workflow של GitHub Actions לסנכרון אוטומטי שוטף ועדכון `data/abyss.json`.
- `apps-script/compiler_and_github_sync.gs` — קומפיילר אוניברסלי ל-Apps Script + פונקציית `pushAbyssJsonToGitHub()` לדחיפה ישירה ל-GitHub בשינוי תא.

## הפעלה ב-GitHub
1. העלה את הקבצים למאגר חדש ב-GitHub.
2. ב-**Settings > Secrets and variables > Actions** הוסף Secret בשם `SHEET_ID` עם מזהה הגיליון.
3. ב-**Settings > Pages** הגדר **Source** ל-`Deploy from a branch` (ענף `main`, תיקייה `/ (root)`).
