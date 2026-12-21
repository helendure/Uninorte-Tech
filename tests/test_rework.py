from app.extensions import db
from app.models import Order, Part
from test_workflow import setup_order, state, pay_deposit


def test_repair_reopened_requires_new_quality_approval(client, app):
    oid = setup_order(client, app)
    state(client, oid, 'EN_DIAGNOSTICO')
    client.post(f'/ordenes/{oid}/diagnostico', data={'findings': 'Falla de encendido', 'proposed_solution': 'Reparar circuito'})
    client.post(f'/ordenes/{oid}/presupuesto',data={'action':'labor','description':'Servicio sin cargo','price':'0'})
    state(client,oid,'PENDIENTE_APROBACION')
    client.post(f'/ordenes/{oid}/presupuesto',data={'action':'decision','status':'APROBADO'})
    state(client, oid, 'EN_REPARACION')
    state(client, oid, 'EN_CONTROL_CALIDAD')
    assert client.post(f'/ordenes/{oid}/calidad', data={'tests_performed': 'Encendido estable', 'is_approved': 'SI'}).status_code == 302
    state(client, oid, 'LISTO_ENTREGA')
    state(client, oid, 'EN_REPARACION')
    with app.app_context():
        order = db.session.get(Order, oid)
        assert order.completion_date is None
        assert not order.quality_control.is_approved
    state(client, oid, 'EN_CONTROL_CALIDAD')
    state(client, oid, 'LISTO_ENTREGA', 400)
    assert client.post(f'/ordenes/{oid}/calidad', data={'tests_performed': 'Nueva verificación y carga', 'is_approved': 'SI'}).status_code == 302
    state(client, oid, 'LISTO_ENTREGA')


def test_materials_must_be_consumed_before_quality(client, app):
    oid = setup_order(client, app)
    state(client, oid, 'EN_DIAGNOSTICO')
    client.post(f'/ordenes/{oid}/diagnostico', data={'findings': 'SSD averiado', 'proposed_solution': 'Sustituir SSD'})
    assert client.post('/gestion/repuestos', data={'code': 'CALIDAD-SSD', 'name': 'SSD de prueba', 'cost_price': '100', 'selling_price': '200', 'stock_quantity': '2', 'min_stock_alert': '0'}).status_code == 302
    with app.app_context():
        pid = Part.query.one().id
    client.post(f'/ordenes/{oid}/presupuesto', data={'action': 'part', 'part_id': pid, 'quantity': '1'})
    state(client, oid, 'PENDIENTE_APROBACION')
    client.post(f'/ordenes/{oid}/presupuesto', data={'action': 'decision', 'status': 'APROBADO'})
    pay_deposit(client,app,oid)
    state(client, oid, 'EN_REPARACION')
    state(client, oid, 'EN_CONTROL_CALIDAD', 400)
    assert client.post(f'/ordenes/{oid}/consumir').status_code == 302
    state(client, oid, 'EN_CONTROL_CALIDAD')
