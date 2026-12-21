from datetime import datetime
from pathlib import Path
import sqlite3
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app import create_app
from app.extensions import db
from app.models import Supplier


SUPPLIERS = [
    ('Nexo Componentes S.R.L.', 'Rodrigo Benítez', 'Asunción', 'Componentes de computadoras y almacenamiento.'),
    ('Órbita Insumos Informáticos', 'Lucía Ferreira', 'San Lorenzo', 'Memorias, discos y periféricos.'),
    ('Circuito Sur Distribuciones', 'Andrés Villalba', 'Lambaré', 'Fuentes, placas y componentes electrónicos.'),
    ('Punto Digital Mayorista', 'Carolina Acosta', 'Fernando de la Mora', 'Accesorios y conectividad.'),
    ('Enlace Técnico S.A.', 'Javier Cabrera', 'Luque', 'Repuestos para notebooks y cargadores.'),
    ('Nova Repuestos Electrónicos', 'Patricia Duarte', 'Capiatá', 'Pantallas y repuestos para dispositivos móviles.'),
    ('Vector Equipamientos', 'Sergio Martínez', 'Mariano Roque Alonso', 'Gabinetes, fuentes y refrigeración.'),
    ('Arista Soluciones Informáticas', 'Daniela Rojas', 'Ñemby', 'Equipamiento y accesorios de computación.'),
    ('Prisma Impresión e Insumos', 'Marcos Vera', 'Asunción', 'Repuestos y consumibles de impresoras.'),
    ('Conecta Distribución Tecnológica', 'Valeria López', 'San Lorenzo', 'Redes, cables y adaptadores.'),
]


def load_suppliers():
    additions = []
    for index, (name, contact, city, notes) in enumerate(SUPPLIERS, 1):
        document = str(879410000 + index)
        if Supplier.query.filter((Supplier.document_number == document) | (Supplier.name == name)).first():
            continue
        additions.append(Supplier(name=name, document_number=document, contact=contact,
            phone=f'000000{index:04d}', email=f'proveedor{index:02d}@example.com',
            address=city, notes=notes, is_active=True))
    if additions:
        source = Path(db.engine.url.database)
        folder = ROOT / 'instance' / 'respaldos'
        folder.mkdir(exist_ok=True)
        target = folder / f'antes_proveedores_{datetime.now():%Y%m%d_%H%M%S_%f}.db'
        with sqlite3.connect(source) as origin, sqlite3.connect(target) as backup:
            origin.backup(backup)
        db.session.add_all(additions)
        db.session.commit()
    return len(additions)


if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        count = load_suppliers()
        print(f'Proveedores agregados: {count}. Total registrado: {Supplier.query.count()}.')
