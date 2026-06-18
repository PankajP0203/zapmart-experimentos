"""Load seed data into SQLite. Run once: python -m data.seed"""
import json
import sqlite3
from pathlib import Path

DATA_DIR = Path(__file__).parent
DB_PATH = DATA_DIR.parent / "zapmart.db"


def _conn() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def create_tables(conn: sqlite3.Connection) -> None:
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS personas (
            id   TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            data TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS baselines (
            metric TEXT PRIMARY KEY,
            value  REAL NOT NULL
        );

        CREATE TABLE IF NOT EXISTS experiments (
            experiment_id TEXT PRIMARY KEY,
            scenario      TEXT NOT NULL,
            name          TEXT NOT NULL,
            data          TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS experiment_state (
            experiment_id TEXT PRIMARY KEY,
            scenario_id   TEXT,
            status        TEXT DEFAULT 'pending',
            current_stage TEXT DEFAULT 'signal',
            created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            state_data    TEXT DEFAULT '{}'
        );

        CREATE TABLE IF NOT EXISTS band_messages (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            experiment_id TEXT,
            message_type  TEXT,
            agent         TEXT,
            payload       TEXT,
            created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS integrity_checks (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            experiment_id    TEXT,
            interval_num     INTEGER,
            srm_status       TEXT,
            novelty_status   TEXT,
            guardrail_status TEXT,
            overall_status   TEXT,
            timestamp        TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS human_actions (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            experiment_id    TEXT,
            action_required  TEXT,
            action_taken     TEXT,
            created_at       TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            resolved_at      TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS hypotheses (
            hypothesis_id TEXT PRIMARY KEY,
            signal_type   TEXT,
            intervention  TEXT,
            priority_score REAL,
            statement     TEXT,
            status        TEXT DEFAULT 'pending',
            created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS experiment_results (
            experiment_id TEXT PRIMARY KEY,
            result        TEXT,
            payload       TEXT,
            created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS decisions (
            experiment_id TEXT PRIMARY KEY,
            outcome       TEXT,
            payload       TEXT,
            created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS content_packages (
            experiment_id TEXT PRIMARY KEY,
            decision      TEXT,
            payload       TEXT,
            created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS learning_signals (
            experiment_id TEXT PRIMARY KEY,
            payload       TEXT,
            created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)
    conn.commit()


def seed_personas(conn: sqlite3.Connection) -> None:
    data = json.loads((DATA_DIR / "personas.json").read_text())
    conn.execute("DELETE FROM personas")
    for name, p in data.items():
        conn.execute(
            "INSERT INTO personas (id, name, data) VALUES (?, ?, ?)",
            (p["id"], name, json.dumps(p)),
        )
    conn.commit()
    print(f"  personas: {len(data)} rows")


def seed_baselines(conn: sqlite3.Connection) -> None:
    data = json.loads((DATA_DIR / "baselines.json").read_text())
    conn.execute("DELETE FROM baselines")
    flat: dict[str, float] = {}
    for k, v in data.items():
        if isinstance(v, (int, float)):
            flat[k] = float(v)
        elif isinstance(v, dict):
            for sub_k, sub_v in v.items():
                flat[f"{k}.{sub_k}"] = float(sub_v)
    conn.executemany(
        "INSERT INTO baselines (metric, value) VALUES (?, ?)", flat.items()
    )
    conn.commit()
    print(f"  baselines: {len(flat)} rows")


def seed_experiments(conn: sqlite3.Connection) -> None:
    data = json.loads((DATA_DIR / "experiments.json").read_text())
    conn.execute("DELETE FROM experiments")
    for exp_id, exp in data.items():
        conn.execute(
            "INSERT INTO experiments (experiment_id, scenario, name, data) VALUES (?, ?, ?, ?)",
            (exp_id, str(exp.get("scenario", "")), exp.get("name", ""), json.dumps(exp)),
        )
    conn.commit()
    print(f"  experiments: {len(data)} rows")


def seed_all() -> None:
    print(f"Seeding {DB_PATH} ...")
    conn = _conn()
    create_tables(conn)
    seed_personas(conn)
    seed_baselines(conn)
    seed_experiments(conn)
    conn.close()
    print("Done.")


if __name__ == "__main__":
    seed_all()
