from app.timeutils import utcnow
from datetime import datetime
from decimal import Decimal, InvalidOperation
from functools import wraps
from flask import abort, request
from flask_login import current_user, login_required
from app.extensions import db
from app.models import OrderStatusHistory, User

STATUSES = ['RECIBIDO', 'EN_DIAGNOSTICO', 'PENDIENTE_APROBACION', 'PRESUPUESTO_APROBADO', 'EN_REPARACION', 'EN_CONTROL_CALIDAD', 'LISTO_ENTREGA', 'ENTREGADO', 'CANCELADO']
TRANSITIONS = {
    'RECIBIDO': ['EN_DIAGNOSTICO', 'CANCELADO'],
    'EN_DIAGNOSTICO': ['PENDIENTE_APROBACION', 'EN_REPARACION', 'CANCELADO'],
    'PENDIENTE_APROBACION': ['PRESUPUESTO_APROBADO', 'EN_DIAGNOSTICO', 'CANCELADO'],
    'PRESUPUESTO_APROBADO': ['EN_REPARACION', 'CANCELADO'],
    'EN_REPARACION': ['EN_CONTROL_CALIDAD', 'CANCELADO'],
    'EN_CONTROL_CALIDAD': ['EN_REPARACION', 'LISTO_ENTREGA', 'CANCELADO'],
    'LISTO_ENTREGA': ['EN_REPARACION', 'ENTREGADO'],
    'ENTREGADO': [], 'CANCELADO': []}

def roles(*allowed):
    def decorate(func):
        @wraps(func)
        @login_required
        def wrapped(*args, **kwargs):
            if not current_user.is_active or not current_user.role or current_user.role.name not in allowed:
                abort(403)
            return func(*args, **kwargs)
        return wrapped
    return decorate

def field(name, required=True, limit=5000):
    value = request.form.get(name, '').strip()
    if (required and not value) or len(value) > limit:
        raise ValueError(f'Complete correctamente {name} (máximo {limit} caracteres).')
    return value

def integer(name, minimum=0):
    try:
        value = int(field(name))
    except ValueError:
        raise ValueError(f'{name}: ingrese un número entero.')
    if value < minimum or value > 10000000:
        raise ValueError(f'{name}: cantidad fuera de rango.')
    return value

def money(name):
    try:
        value = Decimal(field(name))
        if not value.is_finite() or value < 0 or value > Decimal('9999999999.99') or value != value.quantize(Decimal('.01')):
            raise ValueError()
        return value
    except (InvalidOperation, ValueError):
        raise ValueError(f'{name}: importe inválido; use hasta dos decimales y sin separadores de miles.')

def technician(value):
    if not value:
        return None
    user = db.session.get(User, int(value))
    if not user or not user.is_active or not user.is_technician():
        raise ValueError('Seleccione un técnico activo.')
    return user.id

def can_work(order):
    return current_user.is_admin() or (current_user.is_technician() and order.assigned_tech_id == current_user.id)

def audit(order, observation, previous=None):
    db.session.add(OrderStatusHistory(order=order, previous_status=previous or order.current_status,
        new_status=order.current_status, changed_by_user_id=current_user.id,
        changed_by_role=current_user.role.name, observation=observation))

def change_status(order, target, observation=''):
    previous = order.current_status
    if target == previous:
        if observation:
            audit(order, observation)
        return
    if target not in TRANSITIONS.get(previous, []):
        raise ValueError('Transición de estado no permitida.')
    if target == 'EN_DIAGNOSTICO' and not order.assigned_tech_id:
        raise ValueError('Asigne un técnico antes de iniciar el diagnóstico.')
    if target in ('PENDIENTE_APROBACION', 'EN_REPARACION') and not order.diagnostic:
        raise ValueError('Registre un diagnóstico antes de avanzar.')
    if target == 'PENDIENTE_APROBACION' and not order.budget:
        raise ValueError('Prepare el presupuesto antes de solicitar aprobación.')
    if target in ('PRESUPUESTO_APROBADO', 'EN_REPARACION') and order.budget and order.budget.status != 'APROBADO':
        raise ValueError('El presupuesto debe estar aprobado.')
    if target == 'PRESUPUESTO_APROBADO' and not order.budget:
        raise ValueError('Falta el presupuesto aprobado.')
    if target in ('EN_REPARACION', 'EN_CONTROL_CALIDAD') and not order.deposit_satisfied:
        raise ValueError('Antes de empezar la reparación se requiere presupuesto aprobado y seña registrada de al menos el 50%.')
    if target == 'LISTO_ENTREGA' and not (order.quality_control and order.quality_control.is_approved):
        raise ValueError('Registre un control de calidad aprobado.')
    if target == 'EN_CONTROL_CALIDAD' and order.budget and any(not item.is_consumed for item in order.budget.parts):
        raise ValueError('Registre el consumo de repuestos antes del control de calidad.')
    if target == 'ENTREGADO' and not order.delivery:
        raise ValueError('Utilice el formulario de entrega con los datos del retiro.')
    if target == 'LISTO_ENTREGA':
        order.completion_date = utcnow()
    if target == 'ENTREGADO':
        order.delivery_date = utcnow()
    if target == 'EN_REPARACION':
        order.completion_date = None
        if order.quality_control:
            order.quality_control.is_approved = False
    order.current_status = target
    audit(order, observation, previous)
