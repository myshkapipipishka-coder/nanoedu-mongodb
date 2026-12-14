"""Подготовить документы MongoDB из трёх справочников SQLite."""
import hashlib
import json
import sqlite3
import sys
from pathlib import Path
from urllib.request import urlopen

URL = ("https://raw.githubusercontent.com/junaart/ForStudents/"
       "ef9f7e6732fac95843a3b1e28c2fd68f7ac772cb/nanoedu.db")
SHA256 = "2a42ac2b11865d9f3ee55878383da7b6c0684a2f9e32822bf017f465acaf2ba4"

SQL = """
SELECT c.id AS _id, c.name AS city, r.id AS region_id, r.name AS region,
       f.id AS fo_id, f.name AS fo
FROM sp_fo AS f
JOIN sp_region AS r ON r.sp_fo_id = f.id
JOIN sp_city AS c ON c.sp_region_id = r.id
ORDER BY c.id
"""


def main():
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("nanoedu.db")
    if not source.exists() and len(sys.argv) == 1:
        with urlopen(URL, timeout=60) as response:
            data = response.read()
        if hashlib.sha256(data).hexdigest() != SHA256:
            raise ValueError("Контрольная сумма исходного файла не совпала")
        source.write_bytes(data)

    con = sqlite3.connect(source.resolve().as_uri() + "?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    try:
        docs = [dict(row) for row in con.execute(SQL)]
        expected = tuple(con.execute("SELECT count(*) FROM " + t).fetchone()[0]
                         for t in ("sp_fo", "sp_region", "sp_city"))
        actual = tuple(len({row[k] for row in docs})
                       for k in ("fo_id", "region_id", "_id"))
        if not docs or actual != expected or len(docs) != expected[2]:
            raise ValueError(f"Потеря связей при JOIN: {actual}, ожидалось {expected}")
    finally:
        con.close()

    Path("mytable.json").write_text(
        "[\n" + ",\n".join(json.dumps(d, ensure_ascii=False) for d in docs) + "\n]\n",
        encoding="utf-8")
    print(f"SQLite: округов {actual[0]}, регионов {actual[1]}, городов {actual[2]}")


if __name__ == "__main__":
    main()
