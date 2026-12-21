from datetime import timedelta
from decimal import Decimal
import uuid
from app.extensions import db
from app.timeutils import utcnow, to_local
from app.models import (Order, User, Role, Equipment, Part, Diagnostic, Budget, OrderPart,
                        OrderLabor, OrderStatusHistory, OrderPayment, InventoryMovement,
                        QualityControl, Delivery, Invoice, InvoiceItem)

CASES = [
    dict(device=1001,status='ENTREGADO',days=5,failure='No enciende al conectar el cargador.',
         findings='Cargador sin salida de alimentación; con alimentación externa el equipo inicia correctamente.',
         solution='Reemplazar cargador y comprobar encendido y carga de batería.',
         parts=[('REP-CARG-001',1)],labor='Reemplazo de cargador y verificación de funcionamiento',price=50000),
    dict(device=1002,status='CANCELADO',days=4,failure='Varias teclas no responden.',
         findings='Teclado con filas sin respuesta; placa y conexión verificadas.',
         solution='Sustituir teclado y verificar todas las teclas.',
         parts=[('TEC-HP-15',1)],labor='Sustitución y verificación de teclado',price=80000),
    dict(device=1003,status='PENDIENTE_APROBACION',days=3,failure='El sistema no termina de iniciar.',
         findings='Unidad de almacenamiento con errores de lectura y sectores inestables.',
         solution='Reemplazar almacenamiento e instalar el sistema conservando los archivos recuperables.',
         parts=[('SSD-SATA-480',1)],labor='Instalación de almacenamiento y configuración del sistema',price=120000),
    dict(device=1004,status='EN_DIAGNOSTICO',days=2,failure='La carga se interrumpe al mover el cable.'),
    dict(device=1005,status='RECIBIDO',days=0,failure='No toma papel de la bandeja.'),
    dict(device=1006,status='PRESUPUESTO_APROBADO',days=2,failure='Se apaga después de varios minutos de uso.',
         findings='Temperatura elevada y ventilador con giro irregular.',
         solution='Reemplazar ventilador, renovar pasta térmica y verificar temperatura.',
         parts=[('VEN-NB-01',1),('PAS-TERM-4',1)],labor='Servicio del sistema de refrigeración',price=90000),
    dict(device=1007,status='EN_REPARACION',days=1,failure='Funcionamiento lento y bloqueos al abrir aplicaciones.',
         findings='Almacenamiento con rendimiento degradado; memoria y placa verificadas.',
         solution='Instalar SSD NVMe y configurar el sistema y controladores.',
         parts=[('SSD-NVME-500',1)],labor='Instalación de SSD y configuración de sistema',price=100000),
    dict(device=1008,status='EN_CONTROL_CALIDAD',days=1,failure='Reinicios frecuentes después de una actualización.',
         findings='Configuración del sistema dañada; alimentación y batería estables.',
         solution='Restablecer sistema y verificar estabilidad y funciones del equipo.',
         parts=[],labor='Restablecimiento y configuración del sistema',price=120000),
    dict(device=1009,status='LISTO_ENTREGA',days=1,failure='No enciende y no muestra indicadores.',
         findings='Fuente de alimentación sin tensiones de salida; placa verificada con alimentación externa.',
         solution='Reemplazar fuente ATX y verificar encendido y estabilidad.',
         parts=[('FUE-ATX-500',1)],labor='Reemplazo de fuente y verificación del equipo',price=75000),
]

PATH=['RECIBIDO','EN_DIAGNOSTICO','PENDIENTE_APROBACION','PRESUPUESTO_APROBADO',
      'EN_REPARACION','EN_CONTROL_CALIDAD','LISTO_ENTREGA','ENTREGADO']
MINUTES={'RECIBIDO':0,'EN_DIAGNOSTICO':20,'PENDIENTE_APROBACION':60,
         'PRESUPUESTO_APROBADO':80,'EN_REPARACION':100,'EN_CONTROL_CALIDAD':120,
         'LISTO_ENTREGA':140,'ENTREGADO':160,'CANCELADO':80}
OBSERVATIONS={
    'RECIBIDO':'Equipo y accesorios recibidos; orden asignada al área técnica.',
    'EN_DIAGNOSTICO':'Verificación técnica iniciada.',
    'PENDIENTE_APROBACION':'Presupuesto preparado y comunicado para autorización.',
    'PRESUPUESTO_APROBADO':'Cliente autoriza el presupuesto por teléfono.',
    'EN_REPARACION':'Se inicia el trabajo autorizado con la seña cubierta.',
    'EN_CONTROL_CALIDAD':'Trabajo realizado; equipo enviado a verificación funcional.',
    'LISTO_ENTREGA':'Control funcional aprobado; equipo disponible para retiro.',
    'ENTREGADO':'Equipo y accesorios entregados al titular.',
    'CANCELADO':'Cliente no autoriza el presupuesto; no se realizan reparaciones.'}


def load_cases():
    reception=User.query.join(Role).filter(Role.name=='COMERCIAL',User.is_active.is_(True)).first()
    technician=User.query.join(Role).filter(Role.name=='TECNICO',User.is_active.is_(True)).first()
    if not reception or not technician:
        raise ValueError('Se necesitan cuentas activas de Recepción y Técnico.')
    now=utcnow()
    result=[]
    for case in CASES:
        equipment=Equipment.query.filter_by(serial_number=f"EQ-26-{case['device']}").first()
        if not equipment:
            raise ValueError('Falta un equipo del catálogo inicial.')
        existing=Order.query.filter_by(equipment_id=equipment.id,reported_failure=case['failure']).first()
        if existing:
            result.append(existing.order_number)
            continue
        status=case['status']
        start=now-timedelta(days=case['days']) if case['days'] else now-timedelta(hours=2)
        moment=lambda minutes:start+timedelta(minutes=minutes)
        order=Order(order_number='OT-'+uuid.uuid4().hex[:16].upper(),client=equipment.client,equipment=equipment,
                    created_by_user_id=reception.id,assigned_tech_id=technician.id,reported_failure=case['failure'],
                    current_status=status,priority='NORMAL',entry_date=start,
                    estimated_delivery_date=to_local(start+timedelta(days=7)).date(),created_at=start,
                    updated_at=moment(MINUTES[status]))
        db.session.add(order)
        db.session.flush()
        order.order_number=f'OT-{to_local(start).year}-{order.id:05d}'
        path=PATH[:PATH.index(status)+1] if status!='CANCELADO' else PATH[:3]+['CANCELADO']
        for index,state in enumerate(path):
            actor=reception if state in ('RECIBIDO','PRESUPUESTO_APROBADO','ENTREGADO','CANCELADO') else technician
            db.session.add(OrderStatusHistory(order=order,previous_status=path[index-1] if index else None,
                new_status=state,changed_by_user_id=actor.id,changed_by_role=actor.role.name,
                observation=OBSERVATIONS[state],created_at=moment(MINUTES[state])))
        if 'findings' in case:
            order.diagnostic=Diagnostic(technician_id=technician.id,findings=case['findings'],
                proposed_solution=case['solution'],technical_notes='Verificación de compatibilidad y alimentación antes del montaje.',
                diagnostic_date=moment(40))
            approved=status not in ('PENDIENTE_APROBACION','CANCELADO')
            budget=Budget(order=order,diagnostic=order.diagnostic,
                status='APROBADO' if approved else ('RECHAZADO' if status=='CANCELADO' else 'PENDIENTE'),
                decision_date=moment(80) if status!='PENDIENTE_APROBACION' else None,
                decision_channel='TELEFONICO' if status!='PENDIENTE_APROBACION' else None,
                client_notes='Autorización recibida por teléfono.' if approved else ('Cliente decide no realizar el trabajo.' if status=='CANCELADO' else None),
                created_at=moment(50),updated_at=moment(80) if approved else moment(50))
            db.session.add(budget)
            budget.labor_items.append(OrderLabor(description=case['labor'],price=Decimal(case['price']),created_at=moment(50)))
            consumed=status in ('EN_REPARACION','EN_CONTROL_CALIDAD','LISTO_ENTREGA','ENTREGADO')
            for code,quantity in case['parts']:
                part=Part.query.filter_by(code=code,is_active=True).first()
                if not part:
                    raise ValueError('Repuesto no disponible: '+code)
                budget.parts.append(OrderPart(part=part,quantity=quantity,unit_price=part.selling_price,
                    subtotal=part.selling_price*quantity,is_consumed=consumed,created_at=moment(50)))
                if consumed:
                    if part.stock_quantity<quantity:
                        raise ValueError('Stock insuficiente: '+code)
                    part.stock_quantity-=quantity
                    db.session.add(InventoryMovement(part=part,order=order,user_id=technician.id,
                        movement_type='SALIDA_REPARACION',quantity=-quantity,notes='Componente utilizado en la reparación.',created_at=moment(110)))
            budget.recalculate_totals()
            if consumed:
                order.payments.append(OrderPayment(amount=order.minimum_deposit,received_by_id=reception.id,
                    method='EFECTIVO',reference=f'S-{order.id:06d}',request_token=str(uuid.uuid4()),received_at=moment(90)))
                db.session.add(OrderStatusHistory(order=order,previous_status='PRESUPUESTO_APROBADO',new_status='PRESUPUESTO_APROBADO',
                    changed_by_user_id=reception.id,changed_by_role='COMERCIAL',observation=f'Seña recibida en efectivo: Gs. {order.minimum_deposit}.',created_at=moment(90)))
            if status in ('LISTO_ENTREGA','ENTREGADO'):
                order.quality_control=QualityControl(technician_id=technician.id,
                    tests_performed='Encendido, alimentación, estabilidad y funcionamiento del equipo.',
                    is_approved=True,observations='Funcionamiento estable.',check_date=moment(130))
                order.completion_date=moment(140)
                db.session.add(OrderStatusHistory(order=order,previous_status='EN_CONTROL_CALIDAD',new_status='EN_CONTROL_CALIDAD',
                    changed_by_user_id=technician.id,changed_by_role='TECNICO',observation='Control de calidad aprobado.',created_at=moment(130)))
                invoice=Invoice(order=order,created_by_id=reception.id,customer_name=order.client.full_name,
                    notes='Servicio realizado conforme al presupuesto autorizado.',created_at=moment(145))
                invoice.items=[InvoiceItem(description=item.part.name,quantity=item.quantity,unit_price=item.unit_price) for item in budget.parts]
                invoice.items.extend(InvoiceItem(description=item.description,quantity=1,unit_price=item.price) for item in budget.labor_items)
                db.session.add(invoice)
            if status=='ENTREGADO':
                order.payments.append(OrderPayment(amount=budget.total_amount-order.minimum_deposit,
                    received_by_id=reception.id,method='TRANSFERENCIA',reference=f'C-{order.id:06d}',
                    request_token=str(uuid.uuid4()),received_at=moment(150)))
                order.delivery=Delivery(delivered_by_user_id=reception.id,receiver_name=order.client.full_name,
                    receiver_document=order.client.document_number,delivery_notes='Equipo y accesorios entregados; funcionamiento explicado al titular.',
                    delivered_at=moment(160))
                order.delivery_date=moment(160)
                db.session.add(OrderStatusHistory(order=order,previous_status='LISTO_ENTREGA',new_status='LISTO_ENTREGA',
                    changed_by_user_id=reception.id,changed_by_role='COMERCIAL',observation='Saldo recibido por transferencia; cuenta cancelada.',created_at=moment(150)))
        result.append(order.order_number)
    db.session.commit()
    return result
