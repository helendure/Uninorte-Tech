from pathlib import Path
import json
import sqlite3
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
DATABASE = ROOT / 'instance' / 'serviciotecnico.db'


def snapshot():
    with sqlite3.connect(DATABASE.resolve().as_uri() + '?mode=ro', uri=True) as connection:
        tables = [row[0] for row in connection.execute("SELECT name FROM sqlite_master WHERE type='table'")]
        counts = {name: connection.execute('SELECT COUNT(*) FROM "' + name.replace('"', '""') + '"').fetchone()[0] for name in tables}
        return {'tables': counts, 'integrity': connection.execute('PRAGMA integrity_check').fetchone()[0],
                'foreign_keys': list(connection.execute('PRAGMA foreign_key_check'))}


def main():
    before = snapshot()
    from app import create_app
    from app.extensions import db
    from app.models import User, Role
    app = create_app()
    with app.app_context():
        admin = User.query.join(Role).filter(Role.name == 'ADMIN', User.is_active.is_(True)).first()
        if not admin:
            raise RuntimeError('No hay administrador activo para verificar las vistas.')
        admin_id = str(admin.id)
    client = app.test_client()
    with client.session_transaction() as session:
        session['_user_id'] = admin_id
        session['_fresh'] = True
    routes = ['/', '/proveedores', '/precios', '/reportes/repuestos', '/reportes/margenes']
    responses = {route: client.get(route).status_code for route in routes}
    assert all(code == 200 for code in responses.values()), responses
    after = snapshot()
    assert all(after['tables'][table] == count for table, count in before['tables'].items())
    assert after['integrity'] == 'ok' and not after['foreign_keys'], after
    backups = sorted(DATABASE.parent.glob(DATABASE.name + '.*.bak'))
    report = {'before': before, 'after': after, 'routes': responses,
              'backup': str(backups[-1].relative_to(ROOT)) if backups else None}
    target = ROOT / 'instance' / 'verificacion' / 'actualizacion-proveedores.json'
    target.parent.mkdir(exist_ok=True)
    target.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding='utf-8')
    with app.app_context():
        db.session.remove()
        db.engine.dispose()
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
