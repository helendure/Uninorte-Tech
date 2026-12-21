import uuid
from decimal import Decimal
from app.extensions import db
from app.models import Order, OrderPayment, User
from conftest import login
from test_workflow import setup_order, state


def approved_order(client,app,total='200000'):
    oid=setup_order(client,app)
    state(client,oid,'EN_DIAGNOSTICO')
    client.post(f'/ordenes/{oid}/diagnostico',data={'findings':'Cargador averiado','proposed_solution':'Reemplazo'})
    client.post(f'/ordenes/{oid}/presupuesto',data={'action':'labor','description':'Servicio aprobado','price':total})
    state(client,oid,'PENDIENTE_APROBACION')
    assert client.post(f'/ordenes/{oid}/presupuesto',data={'action':'decision','status':'APROBADO'}).status_code==302
    return oid


def receive(client,oid,amount,token=None,**extra):
    data={'amount':amount,'method':'EFECTIVO','payment_token':token or str(uuid.uuid4())}
    data.update(extra)
    return client.post(f'/ordenes/{oid}/pagos',data=data)


def test_repair_requires_fifty_percent_and_accumulates_abonos(client,app):
    oid=approved_order(client,app)
    state(client,oid,'EN_REPARACION',400)
    assert receive(client,oid,'49999').status_code==302
    state(client,oid,'EN_REPARACION',400)
    assert receive(client,oid,'50001').status_code==302
    with app.app_context():
        order=db.session.get(Order,oid)
        assert order.minimum_deposit==Decimal('100000')
        assert order.amount_paid==Decimal('100000')
        assert order.outstanding_amount==Decimal('100000')
        assert order.deposit_satisfied
    state(client,oid,'EN_REPARACION')


def test_payments_are_idempotent_and_validate_amounts(client,app):
    oid=approved_order(client,app)
    token=str(uuid.uuid4())
    assert receive(client,oid,'100000',token).status_code==302
    assert receive(client,oid,'100000',token).status_code==302
    assert receive(client,oid,'99999',token).status_code==400
    for invalid in ('0','-1','NaN','Infinity','1.001','100001'):
        assert receive(client,oid,invalid).status_code==400
    with app.app_context():
        assert OrderPayment.query.count()==1
        assert db.session.get(Order,oid).amount_paid==Decimal('100000')
        token_public=db.session.get(Order,oid).public_token
    public=client.get('/consulta/'+token_public)
    assert b'100.000' not in public.data
    assert b'Abono recibido' not in public.data


def test_deposit_permissions_and_received_by(client,app):
    oid=approved_order(client,app)
    client.post('/logout')
    login(client,'tecnico')
    assert receive(client,oid,'100000').status_code==403
    assert b'name="payment_token"' not in client.get(f'/ordenes/{oid}').data
    client.post('/logout')
    login(client,'comercial')
    assert receive(client,oid,'100000',method='TRANSFERENCIA',reference='REF-DEMO').status_code==302
    with app.app_context():
        payment=OrderPayment.query.one()
        assert payment.received_by.username=='comercial'
        assert payment.reference=='REF-DEMO'
        assert payment.received_at
    client.post('/logout')
    login(client,'tecnico')
    state(client,oid,'EN_REPARACION')


def test_invoice_shows_deposit_and_cannot_drop_below_received_amount(client,app):
    oid=approved_order(client,app)
    assert receive(client,oid,'100000').status_code==302
    url=f'/ordenes/{oid}/factura'
    assert client.post(url,data={'description':'Servicio','quantity':'1','unit_price':'200000'}).status_code==302
    response=client.get(url)
    assert b'Abonos registrados' in response.data
    assert b'Saldo pendiente' in response.data
    assert b'100.000' in response.data
    assert client.post(url,data={'description':'Menor que cobrado','quantity':'1','unit_price':'50000'}).status_code==400
    with app.app_context():
        assert db.session.get(Order,oid).invoice.total==Decimal('200000')


def test_payment_requires_approval_and_csrf(client,app):
    oid=setup_order(client,app)
    assert receive(client,oid,'100000').status_code==400
    state(client,oid,'EN_DIAGNOSTICO')
    client.post(f'/ordenes/{oid}/diagnostico',data={'findings':'Falla','proposed_solution':'Reparar'})
    state(client,oid,'EN_REPARACION',400)
    app.config['WTF_CSRF_ENABLED']=True
    assert receive(client,oid,'100000').status_code==400


def test_odd_total_is_not_rounded_below_fifty_percent(client,app):
    oid=approved_order(client,app,total='200000.01')
    assert receive(client,oid,'100000').status_code==302
    state(client,oid,'EN_REPARACION',400)
    assert receive(client,oid,'0.01').status_code==302
    state(client,oid,'EN_REPARACION')


def test_payment_ledger_persists_when_reopening_sqlite(client,app):
    from app import create_app
    oid=approved_order(client,app)
    assert receive(client,oid,'100000',reference='PERSISTENCIA-DEMO').status_code==302
    reopened=create_app(type('ReopenPayments',(),dict(app.config)))
    with reopened.app_context():
        order=db.session.get(Order,oid)
        assert order.amount_paid==Decimal('100000')
        assert order.deposit_satisfied
        assert order.payments[0].reference=='PERSISTENCIA-DEMO'
