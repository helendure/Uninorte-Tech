"""Inicialización aditiva y respaldo consistente antes de ampliar un esquema."""
import sqlite3
from datetime import datetime
from pathlib import Path
from sqlalchemy import inspect, text
from app.extensions import db

def initialize():
    inspector = inspect(db.engine)
    existing = set(inspector.get_table_names())
    missing = set(db.metadata.tables) - existing
    additions = {'equipment': {'notes': 'TEXT'},
                 'order_parts': {'unit_cost': 'NUMERIC(12,2)'}, 'order_labor': {'internal_cost': 'NUMERIC(12,2)'}}
    pending = []
    for table, columns in additions.items():
        if table in existing:
            present = {c['name'] for c in inspector.get_columns(table)}
            pending.extend((table, name, kind) for name, kind in columns.items() if name not in present)
    if existing and (missing or pending):
        source = Path(db.engine.url.database)
        backup = source.with_name(source.name + '.' + datetime.now().strftime('%Y%m%d-%H%M%S-%f') + '.bak')
        with sqlite3.connect(source) as origin, sqlite3.connect(backup) as target:
            origin.backup(target)
    db.create_all()
    if pending:
        for table, name, kind in pending:
            db.session.execute(text(f'ALTER TABLE {table} ADD COLUMN {name} {kind}'))
        db.session.commit()
