"""Transactional schema initialization; version 1 adopts validated legacy tables."""
def migrate(db, ddl, additions=()):
    import sqlite3
    db.execute("BEGIN IMMEDIATE")
    try:
        version = db.execute("PRAGMA user_version").fetchone()[0]
        if version not in (0, 1):
            raise RuntimeError(f"Unsupported schema version: {version}")
        expected = sqlite3.connect(":memory:")
        try:
            for sql in ddl: expected.execute(sql)
            tables = [r[0] for r in expected.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")]
            existing = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")}
            if existing and existing != set(tables):
                raise RuntimeError("Unexpected legacy tables")
            if version == 1 and not existing:
                raise RuntimeError("Missing versioned tables")
            for table in tables:
                def signature(conn):
                    return {r[1]: tuple(r[2:]) for r in conn.execute(f"PRAGMA table_info({table})")}
                want = signature(expected)
                if existing:
                    actual = signature(db)
                    if any(actual.get(k) != v for k,v in want.items()):
                        raise RuntimeError(f"Incompatible schema: {table}")
            for sql in ddl: db.execute(sql)
            for table, name, kind in additions:
                cols = {r[1]:r[2] for r in db.execute(f"PRAGMA table_info({table})")}
                if name not in cols:
                    if version == 1: raise RuntimeError(f"Missing column {name}")
                    db.execute(f"ALTER TABLE {table} ADD COLUMN {name} {kind}")
                elif cols[name].upper() != kind: raise RuntimeError(f"Invalid column {name}")
            db.execute("PRAGMA user_version=1")
            db.commit()
        finally: expected.close()
    except BaseException:
        db.rollback()
        raise
