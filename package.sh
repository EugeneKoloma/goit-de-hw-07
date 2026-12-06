#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 - <<'PY'
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

report = Path("ДЗ7_Kolomiiets_Yevhenii_Mykolaiovych.docx")
expected = 5
with ZipFile(report) as document:
    if sum(name.startswith("word/media/") for name in document.namelist()) < expected:
        raise SystemExit(f"Insert all {expected} screenshots into {report} first.")
sources = [path for path in Path(".").glob("*") if path.is_file()
           and (path.suffix in {".py", ".sh", ".yaml", ".xml", ".md"} or path.name == "Dockerfile")]
for directory in ("dags", "batch"):
    sources.extend(Path(directory).glob("*.py"))
name = "ДЗ7_Kolomiiets_Yevhenii_Mykolaiovych.zip"
with ZipFile(name, "w", ZIP_DEFLATED) as archive:
    for path in sorted(sources + [report]):
        archive.write(path)
print(name)
PY
