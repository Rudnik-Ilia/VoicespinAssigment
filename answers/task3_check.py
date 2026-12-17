import sqlite3
import sys
from pathlib import Path

SQL_FILE = Path(__file__).with_name("task3.sql")
EXPECTED = {
    "Q1": [(101, "ev-7", 2)],
    "Q2": [(102,)],
}


def split_statements(script: str) -> list[str]:
    statements, buffer = [], ""
    for line in script.splitlines(keepends=True):
        buffer += line
        if sqlite3.complete_statement(buffer):
            statements.append(buffer.strip())
            buffer = ""
    if buffer.strip():
        raise ValueError(f"Incomplete SQL statement at end of {SQL_FILE.name}: {buffer.strip()[:80]}")
    return statements


def main() -> int:
    statements = split_statements(SQL_FILE.read_text(encoding="utf-8"))
    queries = [s for s in statements if s.upper().startswith("SELECT")]
    setup = [s for s in statements if not s.upper().startswith("SELECT")]
    if len(queries) != len(EXPECTED):
        print(f"FAIL: expected {len(EXPECTED)} SELECT queries in {SQL_FILE.name}, found {len(queries)}")
        return 1

    connection = sqlite3.connect(":memory:")
    try:
        connection.executescript("\n".join(setup))
        failed = False
        for (name, expected), query in zip(EXPECTED.items(), queries):
            actual = connection.execute(query).fetchall()
            verdict = "OK" if actual == expected else "FAIL"
            failed = failed or actual != expected
            print(f"{name}: {actual} expected {expected} -> {verdict}")
    finally:
        connection.close()
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
