from app.timeutils import utcnow
"""Carga ficticia idempotente, separada de la inicializaci?n normal."""
import os
import secrets
import uuid
from pathlib import Path
from datetime import datetime, timedelta
from app.extensions import db
from app.models import *
from app.models.billing import Invoice, InvoiceItem
from init_db import ensure_roles
from app.services import STATUSES

def seed(credentials_path=None):
    ensure_roles()
    credentials=[]
    for username,role,first in [('demo_admin','ADMIN','Admin'),('demo_comercial','COMERCIAL','Recepción'),('demo_tecnico1','TECNICO','Técnico Uno'),('demo_tecnico2','TECNICO','Técnico Dos')]:
        user=User.query.filter_by(username=username).first()
        if user:
            if user.email != username+'@example.invalid' or user.role.name!=role:
                raise ValueError('Conflicto de identificadores demo: '+username)
            continue
        password=os.getenv(username.upper()+'_PASSWORD') or secrets.token_urlsafe(18)
        if len(password)<12:
            raise ValueError('Las contraseñas demo deben tener al menos 12 caracteres.')
        user=User(username=username,role=Role.query.filter_by(name=role).one(),email=username+'@example.invalid',first_name=first,last_name='Demostración')
        user.set_password(password)
        db.session.add(user)
        credentials.append(username+' = '+password)
    db.session.flush()
    admin=User.query.filter_by(username='demo_admin').one()
    techs=[User.query.filter_by(username='demo_tecnico'+str(i)).one() for i in (1,2)]
    for i in range(1,6):
        client=Client.query.filter_by(document_number=str(4500000+i)).first()
        if not client:
            client=Client(document_number=str(4500000+i),first_name=['Ana','Bruno','Carla','Diego','Elena'][i-1],last_name='Ejemplo Ficticio',phone=f'00000000{i}',email=f'cliente{i}@example.invalid',address='Dirección ficticia de exposición',notes='DEMO: datos ficticios')
            db.session.add(client)
            db.session.flush()
        equipment=Equipment.query.filter_by(serial_number=f'DEMO-EQ-{i}').first()
        if not equipment:
            db.session.add(Equipment(client=client,equipment_type='Notebook' if i%2 else 'Celular',brand=['Lenovo','Samsung','HP','Motorola','Dell'][i-1],model=f'Modelo Demo {i}',serial_number=f'DEMO-EQ-{i}',physical_condition='Marcas leves de uso',accessories='Cargador',notes='Equipo ficticio'))
    for i in range(1,6):
        if not Part.query.filter_by(code=f'DEMO-REP-{i}').first():
            part=Part(code=f'DEMO-REP-{i}',name=['SSD 512 GB','RAM 8 GB','Batería','Pantalla','Pasta térmica'][i-1],category='Demostración',cost_price=50000*i,selling_price=75000*i,stock_quantity=1 if i==3 else 10,min_stock_alert=2)
            db.session.add(part)
            db.session.flush()
            db.session.add(InventoryMovement(part=part,movement_type='ENTRADA',quantity=part.stock_quantity,user_id=admin.id,notes='Carga ficticia inicial'))
    db.session.flush()
    for i,status in enumerate(STATUSES+['RECIBIDO'],1):
        number=f'DEMO-OT-{i:03d}'
        if Order.query.filter_by(order_number=number).first():
            continue
        equipment=Equipment.query.filter_by(serial_number=f'DEMO-EQ-{(i-1)%5+1}').one()
        tech=techs[i%2]
        start=utcnow()-timedelta(days=5)
        order=Order(order_number=number,client=equipment.client,equipment=equipment,created_by_user_id=admin.id,assigned_tech_id=tech.id,reported_failure='Falla ficticia: no enciende correctamente.',current_status=status,priority='ALTA' if i%3==0 else 'NORMAL',entry_date=start,estimated_delivery_date=(utcnow()+timedelta(days=3)).date())
        db.session.add(order)
        db.session.flush()
        path=STATUSES[:STATUSES.index(status)+1] if status!='CANCELADO' else ['RECIBIDO','CANCELADO']
        for index,new_status in enumerate(path):
            db.session.add(OrderStatusHistory(order=order,previous_status=path[index-1] if index else None,new_status=new_status,changed_by_user_id=admin.id,changed_by_role='ADMIN',observation='Ejemplo ficticio de avance.',created_at=start+timedelta(hours=index)))
        if status not in ('RECIBIDO','CANCELADO'):
            order.diagnostic=Diagnostic(technician_id=tech.id,findings='Almacenamiento con fallas (demostración).',proposed_solution='Sustitución y pruebas funcionales.',technical_notes='Nota interna ficticia')
        if status in STATUSES[2:8]:
            approved=status!='PENDIENTE_APROBACION'
            order.budget=Budget(diagnostic=order.diagnostic,status='APROBADO' if approved else 'PENDIENTE',decision_date=utcnow() if approved else None,decision_channel='PRESENCIAL' if approved else None)
            order.budget.labor_items.append(OrderLabor(description='Revisión y reparación demo',price=150000))
            order.budget.recalculate_totals()
            if status in ('EN_REPARACION','EN_CONTROL_CALIDAD','LISTO_ENTREGA','ENTREGADO'):
                order.payments.append(OrderPayment(amount=order.minimum_deposit,received_by_id=admin.id,method='EFECTIVO',request_token=str(uuid.uuid4()),notes='Abono ficticio'))
        if status in ('LISTO_ENTREGA','ENTREGADO'):
            order.quality_control=QualityControl(technician_id=tech.id,tests_performed='Encendido, estabilidad y carga (demo)',is_approved=True)
            order.completion_date=utcnow()
        if status=='ENTREGADO':
            order.delivery=Delivery(delivered_by_user_id=admin.id,receiver_name='Persona Ficticia',receiver_document='DEMO-RETIRA',delivery_notes='Entrega ficticia')
            order.delivery_date=utcnow()
            invoice=Invoice(order=order,created_by_id=admin.id,customer_name=order.client.full_name,notes='Borrador de demostración sin validez fiscal')
            invoice.items.append(InvoiceItem(description='Servicio de reparación demo',quantity=1,unit_price=150000))
            db.session.add(invoice)
    if credentials and credentials_path:
        path=Path(credentials_path)
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('a',encoding='utf-8') as output:
            output.write('Credenciales locales ficticias. No compartir ni publicar.\n'+'\n'.join(credentials)+'\n')
    db.session.commit()
    print('Datos demo disponibles, sin duplicar registros. Usuarios: demo_admin, demo_comercial, demo_tecnico1, demo_tecnico2.')
    if credentials_path:
        print('Contraseñas: archivo local privado instance/credenciales_demo.txt (no se muestran en consola).')
