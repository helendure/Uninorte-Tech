from decimal import Decimal
from sqlalchemy import text
from app.extensions import db
from app.models import Client, Equipment, Order, Part, InventoryMovement, User, Invoice, OrderPayment
from app.services import STATUSES
from scripts.cargar_catalogo import load_catalog, document_for
from scripts.cargar_situaciones import load_cases
from conftest import login


def test_cases_cover_states_and_preserve_financial_stock_consistency(app):
    with app.app_context():
        load_catalog()
        admin=User.query.filter_by(username='admin').one()
        charger=Part(code='REP-CARG-001',name='Cargador Lenovo',cost_price=100000,selling_price=150000,stock_quantity=3,min_stock_alert=1)
        db.session.add(charger)
        db.session.flush()
        db.session.add(InventoryMovement(part=charger,movement_type='ENTRADA',quantity=3,user_id=admin.id))
        db.session.commit()
        numbers=load_cases()
        assert len(numbers)==9
        assert set(order.current_status for order in Order.query.all())==set(STATUSES)
        completed=Order.query.filter_by(current_status='ENTREGADO').one()
        assert completed.budget.status=='APROBADO'
        assert completed.budget.total_amount==Decimal('200000')
        assert completed.amount_paid==Decimal('200000')
        assert completed.outstanding_amount==0
        assert completed.delivery and completed.quality_control.is_approved
        assert completed.invoice.total==completed.budget.total_amount
        assert all(payment.received_at<completed.delivery_date for payment in completed.payments)
        rejected=Order.query.filter_by(current_status='CANCELADO').one()
        assert rejected.budget.status=='RECHAZADO'
        assert not rejected.payments
        assert not any(item.is_consumed for item in rejected.budget.parts)
        approved=Order.query.filter_by(current_status='PRESUPUESTO_APROBADO').one()
        assert not approved.deposit_satisfied
        for order in Order.query.filter(Order.current_status.in_(['EN_REPARACION','EN_CONTROL_CALIDAD','LISTO_ENTREGA','ENTREGADO'])):
            assert order.deposit_satisfied
            assert all(item.is_consumed for item in order.budget.parts)
            repair=next(event for event in order.history if event.new_status=='EN_REPARACION')
            assert any(payment.received_at<repair.created_at for payment in order.payments)
        for part in Part.query.all():
            assert part.stock_quantity==sum(m.quantity for m in part.movements)
            assert part.stock_quantity>=0
        before=(OrderPayment.query.count(),Invoice.query.count(),InventoryMovement.query.count())
        assert load_cases()==numbers
        assert Order.query.count()==9
        assert before==(OrderPayment.query.count(),Invoice.query.count(),InventoryMovement.query.count())
        assert not db.session.execute(text('PRAGMA foreign_key_check')).all()


def test_legacy_documents_are_replaced_without_duplicating_clients(app):
    with app.app_context():
        load_catalog()
        equipment=Equipment.query.filter_by(serial_number='EQ-26-1001').one()
        original_id=equipment.client_id
        equipment.client.document_number='CLI-1001'
        db.session.commit()
        assert load_catalog()=={'clients':0,'equipment':0,'parts':0}
        assert Client.query.count()==20
        assert db.session.get(Client,original_id).document_number==document_for(1001)
        assert all(client.document_number.isascii() and client.document_number.isdigit() for client in Client.query.all())


def test_client_documents_accept_only_digits(client):
    login(client)
    payload={'first_name':'Nombre','last_name':'Apellido','phone':'000000001'}
    for document in ('CLI-1001','123-4','1.234.567','ABC'):
        assert client.post('/gestion/clientes',data=dict(payload,document_number=document)).status_code==400
    assert client.post('/gestion/clientes',data=dict(payload,document_number='801234567')).status_code==302
