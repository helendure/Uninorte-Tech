from decimal import Decimal
from app.extensions import db
from app.models import Order, Part, Budget, OrderLabor, User
from conftest import login
from test_workflow import setup_order, state


def prepare_budget(client, app):
    oid=setup_order(client,app)
    state(client,oid,'EN_DIAGNOSTICO')
    client.post(f'/ordenes/{oid}/diagnostico',data={'findings':'Cargador averiado','proposed_solution':'Reemplazar'})
    client.post('/gestion/repuestos',data={'code':'CARGADOR','name':'Cargador','cost_price':'100000','selling_price':'150000','stock_quantity':'3','min_stock_alert':'1'})
    with app.app_context():
        pid=Part.query.one().id
    url=f'/ordenes/{oid}/presupuesto'
    for description,price in [('Reemplazo y pruebas','50000'),('Mano de obra duplicada','500000')]:
        assert client.post(url,data={'action':'labor','description':description,'price':price}).status_code==302
    assert client.post(url,data={'action':'part','part_id':pid,'quantity':'1'}).status_code==302
    with app.app_context():
        budget=db.session.get(Order,oid).budget
        labor_id=budget.labor_items[-1].id
        part_id=budget.parts[0].id
    return oid,labor_id,part_id


def test_edit_delete_recalculates_without_changing_stock(client, app):
    oid,labor_id,part_id=prepare_budget(client,app)
    url=f'/ordenes/{oid}/presupuesto'
    page=client.get(f'/ordenes/{oid}')
    assert b'edit_labor' in page.data and b'delete_part' in page.data
    assert client.post(url,data={'action':'edit_labor','item_id':labor_id,'description':'Trabajo corregido','price':'50000'}).status_code==302
    with app.app_context():
        assert db.session.get(Order,oid).budget.total_amount==Decimal('250000')
    assert client.post(url,data={'action':'delete_labor','item_id':labor_id}).status_code==302
    with app.app_context():
        budget=db.session.get(Order,oid).budget
        assert budget.total_amount==Decimal('200000')
        assert len(budget.labor_items)==1
    assert client.post(url,data={'action':'edit_part','item_id':part_id,'quantity':'2','unit_price':'100000'}).status_code==302
    with app.app_context():
        assert db.session.get(Order,oid).budget.total_amount==Decimal('250000')
        assert Part.query.one().stock_quantity==3
    assert client.post(url,data={'action':'delete_part','item_id':part_id}).status_code==302
    with app.app_context():
        order=db.session.get(Order,oid)
        assert order.budget.total_amount==Decimal('50000')
        assert not order.budget.parts
        assert Part.query.one().stock_quantity==3
        assert any('corregida' in (event.observation or '') for event in order.history)


def test_budget_edit_rejects_invalid_amount_and_foreign_concept(client, app):
    oid,labor_id,part_id=prepare_budget(client,app)
    url=f'/ordenes/{oid}/presupuesto'
    for invalid in ('NaN','Infinity','-1','1.001','abc'):
        assert client.post(url,data={'action':'edit_labor','item_id':labor_id,'description':'No debe guardarse','price':invalid}).status_code==400
    with app.app_context():
        original=db.session.get(Order,oid)
        assert original.budget.total_amount==Decimal('700000')
        assert db.session.get(OrderLabor,labor_id).description=='Mano de obra duplicada'
        other=Order(order_number='OT-OTRA',client_id=original.client_id,equipment_id=original.equipment_id,created_by_user_id=original.created_by_user_id,reported_failure='Otra falla')
        other.budget=Budget()
        other.budget.labor_items.append(OrderLabor(description='Otra orden',price=600))
        db.session.add(other)
        db.session.commit()
        foreign_id=other.budget.labor_items[0].id
    assert client.post(url,data={'action':'delete_labor','item_id':foreign_id}).status_code==404
    assert client.post(url,data={'action':'edit_part','item_id':part_id,'quantity':'0','unit_price':'100'}).status_code==400
    with app.app_context():
        assert db.session.get(OrderLabor,foreign_id).description=='Otra orden'


def test_only_reception_admin_edit_pending_budget(client, app):
    oid,labor_id,part_id=prepare_budget(client,app)
    url=f'/ordenes/{oid}/presupuesto'
    client.post('/logout')
    login(client,'tecnico')
    assert client.post(url,data={'action':'delete_labor','item_id':labor_id}).status_code==403
    assert b'edit_labor' not in client.get(f'/ordenes/{oid}').data
    client.post('/logout')
    login(client,'comercial')
    assert client.post(url,data={'action':'edit_labor','item_id':labor_id,'description':'Corregido por recepcion','price':'50000'}).status_code==302
    client.post('/logout')
    login(client)
    state(client,oid,'PENDIENTE_APROBACION')
    assert client.post(url,data={'action':'decision','status':'APROBADO'}).status_code==302
    assert client.post(url,data={'action':'delete_labor','item_id':labor_id}).status_code==400
    assert b'edit_labor' not in client.get(f'/ordenes/{oid}').data
