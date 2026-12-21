"""Inicialización normal sin datos ficticios ni SQL PostgreSQL."""
import os
import getpass
from app import create_app
from app.extensions import db
from app.models import Role, User

def ensure_roles():
    for name in ('ADMIN','COMERCIAL','TECNICO'):
        if not Role.query.filter_by(name=name).first():
            db.session.add(Role(name=name,description=name))
    db.session.commit()

def initialize_database():
    app=create_app()
    with app.app_context():
        ensure_roles()
        if not User.query.join(Role).filter(Role.name=='ADMIN').first():
            password=os.getenv('ADMIN_PASSWORD') or getpass.getpass('Contraseña para administrador (12 caracteres minimo): ')
            if len(password)<12:
                raise SystemExit('La contrasena debe tener al menos 12 caracteres.')
            admin=User(username='admin',email='admin@example.invalid',first_name='Administrador',last_name='Local',role=Role.query.filter_by(name='ADMIN').one())
            admin.set_password(password)
            db.session.add(admin)
            db.session.commit()
        print('SQLite inicializada sin borrar registros.')

if __name__=='__main__':
    initialize_database()
