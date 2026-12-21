import re
from decimal import Decimal
from sqlalchemy import text
from app import create_app
from app.extensions import db
from app.models import Client, Equipment, Order, User, Part, InventoryMovement, OrderPart, Invoice, Role
from conftest import login
import uuid


def pay_deposit(client,app,oid,amount=None):
    with app.app_context():
        required=db.session.get(Order,oid).minimum_deposit
    amount=required if amount is None else amount
    if amount:
        response=client.post(f'/ordenes/{oid}/pagos',data={'amount':str(amount),'method':'EFECTIVO','payment_token':str(uuid.uuid4())})
        assert response.status_code==302, response.data.decode()

def setup_order(client, app):
    login(client)
    assert client.post('/gestion/clientes',data=dict(document_number='4100001',first_name='Ana',last_name='Ejemplo',phone='000000001',email='ana@example.invalid')).status_code == 302
    with app.app_context():
        cid=Client.query.one().id
        tech=User.query.filter_by(username='tecnico').one().id
    assert client.post('/gestion/equipos',data=dict(client_id=cid,equipment_type='Notebook',brand='Demo',model='M1',serial_number='SERIE-PRIVADA',physical_condition='Usado',notes='Nota de equipo')).status_code == 302
    with app.app_context():
        eid=Equipment.query.one().id
    response=client.post('/gestion/ordenes',data=dict(client_id=cid,equipment_id=eid,reported_failure='FALLA INTERNA PRIVADA',priority='NORMAL',assigned_tech_id=tech,observation='OBSERVACION PRIVADA'))
    assert response.status_code == 302
    with app.app_context():
        oid=Order.query.one().id
    return oid

def state(client, oid, target, expected=302):
    response=client.post(f'/ordenes/{oid}/editar',data=dict(current_status=target,observation='Cambio probado'))
    assert response.status_code==expected, response.data.decode()

def test_login_active_and_csrf(client, app):
    assert client.get('/').status_code==302
    assert client.post('/login',data=dict(username='admin',password='incorrecta')).status_code==200
    assert login(client).status_code==302
    assert client.get('/').status_code==200
    assert client.get('/logout').status_code==405
    client.post('/logout')
    app.config['WTF_CSRF_ENABLED']=True
    assert client.post('/login',data=dict(username='admin',password='x')).status_code==400
    page=client.get('/login')
    token=re.search(rb'name="csrf_token" value="([^"]+)"',page.data).group(1).decode()
    assert client.post('/login',data=dict(username='admin',password='Password-para-prueba-123!',csrf_token=token)).status_code==302
    assert client.post('/gestion/clientes',data={}).status_code==400

def test_roles_on_server_and_assignment(client, app):
    oid=setup_order(client,app)
    client.post('/logout')
    login(client,'comercial')
    for section in ('usuarios','repuestos'):
        assert client.get('/gestion/'+section).status_code==403
        assert client.post('/gestion/'+section,data={}).status_code==403
    state(client,oid,'EN_DIAGNOSTICO',403)
    client.post('/logout')
    login(client,'otro')
    assert client.get(f'/ordenes/{oid}').status_code==200
    state(client,oid,'EN_DIAGNOSTICO',403)
    assert client.post(f'/ordenes/{oid}/diagnostico',data={}).status_code==403
    for section in ('clientes','equipos','ordenes','usuarios'):
        assert client.post('/gestion/'+section,data={}).status_code==403
    assert client.get(f'/ordenes/{oid}/factura').status_code==403
    client.post('/logout')
    login(client,'tecnico')
    state(client,oid,'EN_DIAGNOSTICO')
    with app.app_context():
        user=User.query.filter_by(username='tecnico').one()
        user.is_active=False
        db.session.commit()
    assert client.get('/ordenes/').status_code==403

def test_crud_search_duplicate_ownership(client,app):
    oid=setup_order(client,app)
    assert client.post('/gestion/clientes',data=dict(document_number='4100001',first_name='Duplicado',last_name='X',phone='000000002')).status_code==400
    assert client.post('/gestion/clientes',data=dict(document_number='4100002',first_name='Otro',last_name='Cliente',phone='000000002',email='mal-correo')).status_code==400
    created=client.post('/gestion/clientes',data=dict(document_number='4100002',first_name='Otro',last_name='Cliente',phone='000000002'))
    assert created.status_code==302
    assert created.headers['Location'].endswith('/gestion/clientes')
    from html.parser import HTMLParser
    class Inputs(HTMLParser):
        def __init__(self):
            super().__init__()
            self.values={}
        def handle_starttag(self, tag, attrs):
            attrs=dict(attrs)
            if tag=='input' and attrs.get('name'):
                self.values[attrs['name']]=attrs.get('value','')
    empty=Inputs()
    empty.feed(client.get(created.headers['Location']).data.decode())
    for name in ('document_number','first_name','last_name','phone','email'):
        assert empty.values[name]==''
    with app.app_context():
        original=Client.query.filter_by(document_number='4100001').one().id
        other=Client.query.filter_by(document_number='4100002').one().id
        eid=Equipment.query.one().id
    assert client.post('/gestion/ordenes',data=dict(client_id=other,equipment_id=eid,reported_failure='x',priority='NORMAL')).status_code==400
    assert client.post('/gestion/ordenes',data=dict(client_id=original,equipment_id=eid,reported_failure='x',priority='INVALIDA')).status_code==400
    assert client.post(f'/gestion/equipos/{eid}',data=dict(client_id=other,equipment_type='PC',brand='Demo',model='M1')).status_code==400
    edited=client.post(f'/gestion/clientes/{original}',data=dict(document_number='4100001',first_name='Ana Editada',last_name='Ejemplo',phone='000000003'))
    assert edited.status_code==302
    assert edited.headers['Location'].endswith(f'/clientes/{original}')
    assert b'Ana Editada' in client.get('/clientes/?q=Editada').data
    assert b'Demo' in client.get('/equipos/?q=Demo').data
    assert b'Historial' in client.get(f'/equipos/{eid}').data
    assert client.get(f'/clientes/{original}').status_code==200
    with app.app_context():
        assert Order.query.count()==1
        assert Equipment.query.one().client_id==original
        assert db.session.execute(text('PRAGMA foreign_keys')).scalar()==1
        assert db.session.execute(text('PRAGMA foreign_key_check')).all()==[]

def test_full_workflow_budget_stock_quality_delivery_invoice(client,app):
    oid=setup_order(client,app)
    state(client,oid,'ENTREGADO',400)
    state(client,oid,'EN_DIAGNOSTICO')
    state(client,oid,'EN_REPARACION',400)
    assert client.post(f'/ordenes/{oid}/diagnostico',data=dict(findings='SSD averiado',proposed_solution='Reemplazar',technical_notes='SECRETO TECNICO')).status_code==302
    assert client.post('/gestion/repuestos',data=dict(code='SSD',name='Disco',category='Almacenamiento',cost_price='100',selling_price='200',stock_quantity='3',min_stock_alert='1')).status_code==302
    with app.app_context():
        pid=Part.query.one().id
    base=f'/ordenes/{oid}'
    assert client.post(base+'/presupuesto',data=dict(action='labor',description='Instalación',price='1000')).status_code==302
    assert client.post(base+'/presupuesto',data=dict(action='part',part_id=pid,quantity='2')).status_code==302
    with app.app_context():
        assert Order.query.one().budget.total_amount==Decimal('1400')
    state(client,oid,'PENDIENTE_APROBACION')
    assert client.post(base+'/presupuesto',data=dict(action='decision',status='APROBADO')).status_code==302
    pay_deposit(client,app,oid)
    state(client,oid,'EN_REPARACION')
    assert client.post(base+'/consumir').status_code==302
    assert client.post(base+'/consumir').status_code==302
    with app.app_context():
        assert Part.query.one().stock_quantity==1
        assert InventoryMovement.query.filter_by(movement_type='SALIDA_REPARACION').count()==1
        assert OrderPart.query.one().is_consumed
    state(client,oid,'EN_CONTROL_CALIDAD')
    state(client,oid,'LISTO_ENTREGA',400)
    assert client.post(base+'/calidad',data=dict(tests_performed='Encendido y estabilidad',is_approved='SI')).status_code==302
    state(client,oid,'LISTO_ENTREGA')
    state(client,oid,'ENTREGADO',400)
    assert client.post(base+'/entrega',data=dict(receiver_name='Persona Ficticia',receiver_document='DEMO-RET')).status_code==302
    assert client.post(base+'/entrega',data=dict(receiver_name='Persona Ficticia',receiver_document='DEMO-RET')).status_code==400
    assert client.get(base+'/factura').status_code==200
    assert client.post(base+'/factura',data={'description':['Reparación','Disco'],'quantity':['1','2'],'unit_price':['1000','200']}).status_code==302
    with app.app_context():
        order=Order.query.one()
        assert order.current_status=='ENTREGADO'
        assert order.completion_date and order.delivery_date and order.delivery
        assert len(order.history)>=10
        assert order.invoice.total==Decimal('1400')
    assert client.post(base+'/factura',data={'description':'Nuevo','quantity':'1','unit_price':'1500'}).status_code==302
    for bad in ('NaN','Infinity','-1','1.001','abc'):
        assert client.post(base+'/factura',data={'description':'x','quantity':'1','unit_price':bad}).status_code==400
    assert client.get('/facturas/').status_code==200
    with app.app_context():
        assert Invoice.query.count()==1
        assert Invoice.query.one().total==1500

def test_public_privacy_qr_and_dashboard(client,app):
    oid=setup_order(client,app)
    state(client,oid,'EN_DIAGNOSTICO')
    assert client.get(f'/ordenes/{oid}/qr.svg').status_code==200
    assert b'<svg' in client.get(f'/ordenes/{oid}/qr.svg').data
    assert client.get('/').status_code==200
    with app.app_context():
        order=Order.query.one()
        token=order.public_token
        number=order.order_number
    client.post('/logout')
    assert client.get(f'/ordenes/{oid}/qr.svg').status_code==302
    response=client.get('/consulta/'+token)
    assert response.status_code==200
    for private in ('4100001','000000001','ana@example.invalid','FALLA INTERNA PRIVADA','OBSERVACION PRIVADA','SERIE-PRIVADA','Password','admin','tecnico'):
        assert private.encode() not in response.data
    assert number.encode() in response.data
    assert b'EN DIAGNOSTICO' in response.data
    assert b'content="60"' in response.data
    assert response.headers['Cache-Control']=='no-store'
    assert response.headers['X-Robots-Tag']=='noindex, nofollow'
    assert client.get('/consulta/token-inexistente').status_code==404
    assert client.post('/consulta/'+token).status_code==405

def test_inventory_insufficient_and_invalid_money(client,app):
    oid=setup_order(client,app)
    for invalid in ('-1','NaN','Infinity','0.001'):
        assert client.post('/gestion/repuestos',data=dict(code='BAD',name='x',cost_price=invalid,selling_price='1',stock_quantity='1',min_stock_alert='0')).status_code==400
    assert client.post('/gestion/repuestos',data=dict(code='PART',name='Pieza',cost_price='1',selling_price='2',stock_quantity='1',min_stock_alert='1')).status_code==302
    with app.app_context():
        pid=Part.query.one().id
    assert client.post('/taller/movimiento',data=dict(part_id=pid,direction='AJUSTE_SALIDA',quantity='2',notes='Ajuste')).status_code==400
    assert client.post('/taller/movimiento',data=dict(part_id=pid,direction='ENTRADA',quantity='3',notes='Reposición')).status_code==302
    with app.app_context():
        assert Part.query.one().stock_quantity==4
        assert InventoryMovement.query.count()==2
    state(client,oid,'EN_DIAGNOSTICO')
    client.post(f'/ordenes/{oid}/diagnostico',data=dict(findings='Falla',proposed_solution='Cambiar'))
    client.post(f'/ordenes/{oid}/presupuesto',data=dict(action='part',part_id=pid,quantity='5'))
    state(client,oid,'PENDIENTE_APROBACION')
    client.post(f'/ordenes/{oid}/presupuesto',data=dict(action='decision',status='APROBADO'))
    pay_deposit(client,app,oid)
    state(client,oid,'EN_REPARACION')
    assert client.post(f'/ordenes/{oid}/consumir').status_code==400
    with app.app_context():
        assert Part.query.one().stock_quantity==4
        assert not OrderPart.query.one().is_consumed

def test_demo_idempotence_and_persistence(app,tmp_path):
    from demo_data import seed
    credentials=tmp_path/'credentials.txt'
    with app.app_context():
        seed(credentials)
        first={m.__tablename__:m.query.count() for m in (User,Client,Equipment,Order,Part,Invoice,InventoryMovement)}
        seed(credentials)
        second={m.__tablename__:m.query.count() for m in (User,Client,Equipment,Order,Part,Invoice,InventoryMovement)}
        assert first==second
        assert Order.query.count()==10
        assert Client.query.count()==5
        assert Invoice.query.count()==1
        uri=app.config['SQLALCHEMY_DATABASE_URI']
        db.session.remove()
        db.engine.dispose()
    class Reopen:
        SECRET_KEY='test-reopen'
        TESTING=True
        SQLALCHEMY_DATABASE_URI=uri
        QR_FOLDER=tmp_path/'qr'
        SQLALCHEMY_TRACK_MODIFICATIONS=False
        WTF_CSRF_ENABLED=False
    reopened=create_app(Reopen)
    with reopened.app_context():
        assert Order.query.count()==10
        assert Client.query.count()==5
        assert db.session.execute(text('PRAGMA foreign_key_check')).all()==[]

def test_user_administration_and_validation(client,app):
    login(client)
    with app.app_context():
        role=Role.query.filter_by(name='TECNICO').one().id
    payload=dict(username='nuevo',email='nuevo@example.invalid',first_name='Nuevo',last_name='Técnico',role_id=role,password='Otra-clave-larga-123',is_active='True')
    assert client.post('/gestion/usuarios',data=payload).status_code==302
    assert client.post('/gestion/usuarios',data=payload).status_code==400
    with app.app_context():
        user=User.query.filter_by(username='nuevo').one()
        assert user.password_hash!=payload['password']
        assert user.check_password(payload['password'])
        uid=user.id
    payload.update(password='',is_active='False')
    assert client.post(f'/gestion/usuarios/{uid}',data=payload).status_code==302
    client.post('/logout')
    assert client.post('/login',data=dict(username='nuevo',password='Otra-clave-larga-123')).status_code==200
    assert client.get('/').status_code==302
