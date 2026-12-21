import sqlite3
from flask import template_rendered
from app import create_app
from app.extensions import db
from app.models import Order, Equipment, User
from conftest import login
from test_workflow import setup_order, state

def test_existing_schema_is_backed_up_and_extended(tmp_path):
    database=tmp_path/'old.db'
    with sqlite3.connect(database) as connection:
        connection.execute('CREATE TABLE equipment (id INTEGER PRIMARY KEY, client_id INTEGER NOT NULL, equipment_type VARCHAR(50) NOT NULL, brand VARCHAR(60) NOT NULL, model VARCHAR(80) NOT NULL, serial_number VARCHAR(100), physical_condition TEXT, accessories TEXT, created_at DATETIME, updated_at DATETIME)')
        connection.execute("INSERT INTO equipment(id,client_id,equipment_type,brand,model,serial_number) VALUES(1,1,'PC','Marca','Modelo','CONSERVAR')")
    class Existing:
        TESTING=True
        SECRET_KEY='migration-test'
        SQLALCHEMY_DATABASE_URI='sqlite:///'+database.as_posix()
        QR_FOLDER=tmp_path/'qr'
        WTF_CSRF_ENABLED=False
    application=create_app(Existing)
    with application.app_context():
        equipment=db.session.get(Equipment,1)
        assert equipment.serial_number=='CONSERVAR'
        assert equipment.notes is None
    backups=list(tmp_path.glob('old.db.*.bak'))
    assert len(backups)==1
    with sqlite3.connect(backups[0]) as backup:
        assert backup.execute('SELECT serial_number FROM equipment').fetchone()[0]=='CONSERVAR'
        assert 'notes' not in [c[1] for c in backup.execute('PRAGMA table_info(equipment)')]
    create_app(Existing)
    assert len(list(tmp_path.glob('old.db.*.bak')))==1

def test_dashboard_counts_follow_saved_changes(client,app):
    oid=setup_order(client,app)
    contexts=[]
    def capture(sender,template,context,**extra):
        contexts.append(context)
    with template_rendered.connected_to(capture,app):
        assert client.get('/').status_code==200
        assert contexts[-1]['total_orders']==1
        assert contexts[-1]['total_clients']==1
        assert contexts[-1]['total_equipment']==1
        assert contexts[-1]['counts']['RECIBIDO']==1
        state(client,oid,'EN_DIAGNOSTICO')
        assert client.get('/').status_code==200
        assert contexts[-1]['counts']['RECIBIDO']==0
        assert contexts[-1]['counts']['EN_DIAGNOSTICO']==1

def test_assignment_rejection_and_closed_order(client,app):
    oid=setup_order(client,app)
    with app.app_context():
        admin=User.query.filter_by(username='admin').one().id
    assert client.post(f'/ordenes/{oid}/editar',data={'assigned_tech_id':admin}).status_code==400
    assert client.post(f'/ordenes/{oid}/editar',data={'assigned_tech_id':''}).status_code==302
    state(client,oid,'EN_DIAGNOSTICO',400)
    with app.app_context():
        tech=User.query.filter_by(username='tecnico').one().id
    assert client.post(f'/ordenes/{oid}/editar',data={'assigned_tech_id':tech}).status_code==302
    state(client,oid,'EN_DIAGNOSTICO')
    client.post(f'/ordenes/{oid}/diagnostico',data={'findings':'Falla','proposed_solution':'Reparar'})
    client.post(f'/ordenes/{oid}/presupuesto',data={'action':'labor','description':'Reparar','price':'100'})
    state(client,oid,'PENDIENTE_APROBACION')
    assert client.post(f'/ordenes/{oid}/presupuesto',data={'action':'decision','status':'RECHAZADO','client_notes':'No acepta'}).status_code==302
    state(client,oid,'EN_REPARACION',400)
    with app.app_context():
        order=db.session.get(Order,oid)
        assert order.current_status=='CANCELADO'
        assert order.budget.status=='RECHAZADO'
        assert order.budget.decision_date
        assert order.delivery_date is None
    assert client.get(f'/ordenes/{oid}/qr').status_code==200
