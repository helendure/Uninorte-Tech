from app.models import Client, Equipment, Part, InventoryMovement, Order
from scripts.cargar_catalogo import load_catalog


def test_catalog_is_complete_and_does_not_duplicate_or_create_orders(app):
    with app.app_context():
        created=load_catalog()
        assert created=={'clients':20,'equipment':20,'parts':20}
        assert Client.query.count()==20
        assert Equipment.query.count()==20
        assert Part.query.count()==20
        assert InventoryMovement.query.count()==20
        assert Order.query.count()==0
        assert all(part.stock_quantity>=0 for part in Part.query.all())
        assert all(equipment.client is not None for equipment in Equipment.query.all())
        assert load_catalog()=={'clients':0,'equipment':0,'parts':0}
        assert InventoryMovement.query.count()==20
