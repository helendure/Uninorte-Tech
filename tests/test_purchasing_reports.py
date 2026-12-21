from datetime import datetime, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo
import sqlite3
from flask import template_rendered
from sqlalchemy import inspect
from app import create_app
from app.extensions import db
from app.models import Supplier, SupplierQuote, PartPriceHistory, Part, Order, OrderPart, OrderLabor, InventoryMovement, User
from app.pricing import budget_finances
from conftest import login
from test_budget_editing import prepare_budget


def supplier_data(name='Distribuidora Central', document='800123451'):
    return {'name': name, 'document_number': document, 'contact': 'Compras',
            'phone': '021123456', 'email': 'ventas@example.com', 'address': 'Asunción', 'is_active': '1'}


def purchase_catalog(client, app):
    login(client)
    assert client.post('/proveedores', data=supplier_data()).status_code == 302
    assert client.post('/gestion/repuestos', data={'code':'SSD-01', 'name':'SSD 240 GB', 'cost_price':'80000',
        'selling_price':'120000', 'stock_quantity':'5', 'min_stock_alert':'1'}).status_code == 302
    with app.app_context():
        return Supplier.query.one().id, Part.query.one().id


def quote_data(sid, pid, **overrides):
    data = {'action':'quote', 'supplier_id':sid, 'part_id':pid, 'unit_cost':'80000',
        'quoted_on':datetime.now(ZoneInfo('America/Asuncion')).date().isoformat(), 'delivery_days':'2'}
    data.update(overrides)
    return data


def test_suppliers_create_edit_search_and_duplicate_document(client, app):
    login(client)
    assert client.post('/proveedores', data=supplier_data()).status_code == 302
    with app.app_context():
        sid = Supplier.query.one().id
    assert 'Distribuidora Central' in client.get('/proveedores?q=800123451').text
    assert 'Sin coincidencias' not in client.get(f'/proveedores/{sid}').text
    assert client.post('/proveedores', data=supplier_data()).status_code == 400
    assert client.post('/proveedores', data=supplier_data(document='RUC-123')).status_code == 400
    changed = supplier_data(name='Distribuidora Actualizada')
    changed['is_active'] = '0'
    assert client.post(f'/proveedores/{sid}', data=changed).status_code == 302
    with app.app_context():
        assert Supplier.query.count() == 1
        assert not db.session.get(Supplier, sid).is_active


def test_quote_compare_apply_margin_and_history(client, app):
    sid, pid = purchase_catalog(client, app)
    assert client.post('/precios', data=quote_data(sid,pid)).status_code == 302
    assert client.post('/proveedores', data=supplier_data('Otra Distribuidora','800999991')).status_code == 302
    with app.app_context():
        second = Supplier.query.filter(Supplier.id != sid).one().id
        qid = SupplierQuote.query.one().id
    assert client.post('/precios', data=quote_data(second,pid,unit_cost='100000')).status_code == 302
    assert 'Menor costo vigente' in client.get(f'/precios?part_id={pid}').text
    assert client.post('/precios',data={'action':'apply','quote_id':qid,'sale_mode':'margin','margin':'20'}).status_code == 302
    with app.app_context():
        part = db.session.get(Part,pid)
        assert part.cost_price == Decimal('80000')
        assert part.selling_price == Decimal('100000')
        assert part.stock_quantity == 5
        history = PartPriceHistory.query.order_by(PartPriceHistory.id.desc()).first()
        assert history.old_sale == Decimal('120000') and history.new_sale == Decimal('100000')
        assert history.supplier_id == sid
        assert SupplierQuote.query.count() == 2
    assert client.post('/precios',data={'action':'apply','quote_id':qid,'sale_mode':'margin','margin':'100'}).status_code == 400


def test_expired_inactive_invalid_quotes_and_catalog_audit(client, app):
    sid,pid = purchase_catalog(client,app)
    today = datetime.now(ZoneInfo('America/Asuncion')).date()
    yesterday = (today-timedelta(days=1)).isoformat()
    assert client.post('/precios',data=quote_data(sid,pid,quoted_on=yesterday,valid_until=yesterday)).status_code == 302
    with app.app_context():
        qid = SupplierQuote.query.one().id
    apply = {'action':'apply','quote_id':qid,'sale_mode':'manual','selling_price':'110000'}
    assert client.post('/precios',data=apply).status_code == 400
    for invalid in ('NaN', '-1', '1.001'):
        assert client.post('/precios',data=quote_data(sid,pid,unit_cost=invalid)).status_code == 400
    assert client.post('/precios',data=quote_data(sid,pid)).status_code == 302
    with app.app_context():
        assert SupplierQuote.query.count() == 1
        db.session.get(Supplier,sid).is_active = False
        db.session.commit()
    assert client.post('/precios',data=apply).status_code == 400
    assert client.post('/precios',data=quote_data(sid,pid)).status_code == 400
    assert client.post(f'/gestion/repuestos/{pid}',data={'code':'SSD-01','name':'SSD 240 GB', 'cost_price':'90000',
        'selling_price':'130000','min_stock_alert':'1'}).status_code == 302
    with app.app_context():
        assert PartPriceHistory.query.order_by(PartPriceHistory.id.desc()).first().new_cost == Decimal('90000')


def test_budget_cost_snapshot_and_explicit_pending_price_sync(client, app):
    oid, labor_id, item_id = prepare_budget(client,app)
    with app.app_context():
        item = db.session.get(OrderPart,item_id)
        assert item.unit_cost == Decimal('100000')
        pid = item.part_id
    assert client.post(f'/gestion/repuestos/{pid}',data={'code':'CARGADOR','name':'Cargador', 'cost_price':'120000',
        'selling_price':'180000','min_stock_alert':'1'}).status_code == 302
    with app.app_context():
        item = db.session.get(OrderPart,item_id)
        assert item.unit_cost == Decimal('100000') and item.unit_price == Decimal('150000')
    assert client.post(f'/ordenes/{oid}/presupuesto',data={'action':'sync_catalog'}).status_code == 302
    with app.app_context():
        item = db.session.get(OrderPart,item_id)
        assert item.unit_cost == Decimal('120000') and item.unit_price == Decimal('180000')
        order = db.session.get(Order,oid)
        order.budget.status = 'APROBADO'
        order.current_status = 'PRESUPUESTO_APROBADO'
        db.session.commit()
    assert client.post(f'/ordenes/{oid}/presupuesto',data={'action':'sync_catalog'}).status_code == 400


def test_historical_cost_completion_report_math_and_privacy(client,app):
    oid, labor_id, item_id = prepare_budget(client,app)
    with app.app_context():
        order = db.session.get(Order,oid)
        order.budget.status = 'APROBADO'
        order.current_status = 'PRESUPUESTO_APROBADO'
        token = order.public_token
        labor_ids = [i.id for i in order.budget.labor_items]
        original_total = order.budget.total_amount
        stock = Part.query.one().stock_quantity
        db.session.commit()
        assert budget_finances(order.budget)['profit'] is None
    page = client.get('/reportes/margenes')
    assert page.status_code == 200 and 'Incompleto' in page.text
    data = {f'part_{item_id}':'100000', 'reason':'Factura del proveedor y costo de servicio'}
    data.update({f'labor_{i}':'20000' for i in labor_ids})
    assert client.post(f'/ordenes/{oid}/costos',data=data).status_code == 302
    with app.app_context():
        order = db.session.get(Order,oid)
        f = budget_finances(order.budget)
        assert f['complete'] and f['cost'] == Decimal('140000')
        assert f['profit'] == Decimal('560000') and f['margin'] == Decimal('80')
        assert order.budget.total_amount == original_total and Part.query.one().stock_quantity == stock
        assert any('Costo interno' in (h.observation or '') for h in order.history)
    assert 'Incompleto' not in client.get('/reportes/margenes').text
    assert 'Factura del proveedor' not in client.get(f'/consulta/{token}').text
    data[f'part_{item_id}'] = '-1'
    assert client.post(f'/ordenes/{oid}/costos',data=data).status_code == 400
    with app.app_context():
        assert db.session.get(OrderPart,item_id).unit_cost == Decimal('100000')


def test_report_consumption_counts_movements_not_quotes_or_adjustments(client,app):
    oid, labor_id, item_id = prepare_budget(client,app)
    with app.app_context():
        pid = db.session.get(OrderPart,item_id).part_id
        uid = User.query.filter_by(username='admin').one().id
        for kind,quantity,stamp in [('SALIDA_REPARACION',-2,datetime(2026,12,12,2)),
                                     ('SALIDA_REPARACION',-1,datetime(2026,12,12,12)),
                                     ('AJUSTE_SALIDA',-9,datetime(2026,12,12,12))]:
            db.session.add(InventoryMovement(part_id=pid,user_id=uid,order_id=oid,
                movement_type=kind,quantity=quantity,created_at=stamp))
        db.session.commit()
    contexts = []
    def capture(sender,template,context,**extra):
        contexts.append(context)
    with template_rendered.connected_to(capture,app):
        assert client.get('/reportes/repuestos').status_code == 200
        assert contexts[-1]['ranking'][0].quantity == 3
        assert contexts[-1]['ranking'][0].orders == 1
        assert client.get('/reportes/repuestos?desde=2026-12-12&hasta=2026-12-12').status_code == 200
        assert contexts[-1]['ranking'][0].quantity == 1
    assert client.get('/reportes/repuestos?desde=2026-12-13&hasta=2026-12-12').status_code == 400


def test_role_permissions_for_providers_reports_and_costs(client,app):
    oid,_,_ = prepare_budget(client,app)
    client.post('/logout')
    login(client,'tecnico')
    for path in ('/proveedores','/precios','/reportes/margenes',f'/ordenes/{oid}/costos'):
        assert client.get(path).status_code == 403
        assert client.post(path,data={'action':'apply','quote_id':'1'}).status_code in (403,405)
    assert client.get('/reportes/repuestos').status_code == 200
    client.post('/logout')
    login(client,'comercial')
    for path in ('/proveedores','/precios','/reportes/margenes',f'/ordenes/{oid}/costos'):
        assert client.get(path).status_code == 200


def test_additive_cost_migration_keeps_unknown_history_and_backup(tmp_path):
    database=tmp_path/'legacy.db'
    with sqlite3.connect(database) as conn:
        conn.execute('CREATE TABLE order_parts (id INTEGER PRIMARY KEY, budget_id INTEGER, part_id INTEGER, quantity INTEGER, unit_price NUMERIC, subtotal NUMERIC, is_consumed BOOLEAN, created_at DATETIME)')
        conn.execute('INSERT INTO order_parts (id, quantity, unit_price, subtotal) VALUES (1,2,100,200)')
    class Config:
        TESTING=True
        SECRET_KEY='migration'
        SQLALCHEMY_DATABASE_URI='sqlite:///'+database.as_posix()
        QR_FOLDER=tmp_path/'qr'
        WTF_CSRF_ENABLED=False
    app=create_app(Config)
    with app.app_context():
        item=db.session.get(OrderPart,1)
        assert item.quantity == 2 and item.unit_cost is None
        assert 'suppliers' in inspect(db.engine).get_table_names()
    backups=list(tmp_path.glob('legacy.db.*.bak'))
    assert len(backups)==1
    with sqlite3.connect(backups[0]) as conn:
        assert 'unit_cost' not in {c[1] for c in conn.execute('PRAGMA table_info(order_parts)')}
        assert conn.execute('SELECT subtotal FROM order_parts').fetchone()[0] == 200
    create_app(Config)
    assert len(list(tmp_path.glob('legacy.db.*.bak'))) == 1
