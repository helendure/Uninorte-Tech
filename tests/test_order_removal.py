from sqlalchemy import text
from app.extensions import db
from app.models import Order, Part, User, OrderPayment, InventoryMovement, Invoice
from scripts.operaciones import remove_order
from test_workflow import setup_order, state, pay_deposit


def test_remove_order_preserves_clients_and_restores_materials_once(client,app):
    oid=setup_order(client,app)
    state(client,oid,'EN_DIAGNOSTICO')
    client.post(f'/ordenes/{oid}/diagnostico',data={'findings':'Falla','proposed_solution':'Sustituir cargador'})
    client.post('/gestion/repuestos',data={'code':'CARGADOR','name':'Cargador','cost_price':'100','selling_price':'150','stock_quantity':'3','min_stock_alert':'1'})
    with app.app_context():
        part_id=Part.query.one().id
        admin_id=User.query.filter_by(username='admin').one().id
    client.post(f'/ordenes/{oid}/presupuesto',data={'action':'part','part_id':part_id,'quantity':'1'})
    state(client,oid,'PENDIENTE_APROBACION')
    client.post(f'/ordenes/{oid}/presupuesto',data={'action':'decision','status':'APROBADO','decision_channel':'TELEFONICO'})
    with app.app_context():
        assert db.session.get(Order,oid).budget.decision_channel=='TELEFONICO'
    pay_deposit(client,app,oid)
    state(client,oid,'EN_REPARACION')
    client.post(f'/ordenes/{oid}/consumir')
    client.post(f'/ordenes/{oid}/factura',data={'description':'Cargador','quantity':'1','unit_price':'150'})
    with app.app_context():
        original=db.session.get(Order,oid)
        other=Order(order_number='OT-CONSERVAR',client_id=original.client_id,equipment_id=original.equipment_id,
                    created_by_user_id=admin_id,reported_failure='No inicia')
        db.session.add(other)
        db.session.commit()
        other_id=other.id
        assert Part.query.one().stock_quantity==2
        assert remove_order(oid,admin_id)
        assert not remove_order(oid,admin_id)
        db.session.expire_all()
        assert Order.query.count()==1
        assert db.session.get(Order,other_id) is not None
        assert Part.query.one().stock_quantity==3
        assert not OrderPayment.query.all()
        assert not Invoice.query.all()
        assert sum(m.quantity for m in InventoryMovement.query.all())==3
        assert not db.session.execute(text('PRAGMA foreign_key_check')).all()
