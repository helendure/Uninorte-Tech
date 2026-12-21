from flask import Blueprint, render_template
from flask_login import current_user
from app.models import Order, User, Role, Client, Equipment, Part
from app.services import roles

workspaces_bp = Blueprint('workspaces', __name__)


@workspaces_bp.route('/administracion/usuarios', methods=['GET', 'POST'])
@workspaces_bp.route('/administracion/usuarios/<int:record_id>', methods=['GET', 'POST'])
@roles('ADMIN')
def users(record_id=None):
    from app.modules.management import manage
    return manage('usuarios', record_id)


@workspaces_bp.route('/administracion')
@roles('ADMIN')
def administration():
    return render_template('workspaces/administration.html',
        active_users=User.query.filter_by(is_active=True).count(),
        role_counts={name: User.query.join(Role).filter(Role.name == name).count()
                     for name in ('ADMIN', 'COMERCIAL', 'TECNICO')})


@workspaces_bp.route('/recepcion')
@roles('ADMIN', 'COMERCIAL')
def reception():
    pending=Order.query.filter_by(current_status='PENDIENTE_APROBACION')
    ready=Order.query.filter_by(current_status='LISTO_ENTREGA')
    return render_template('workspaces/operations.html', technical=False,
        metrics=[('Clientes', Client.query.count()), ('Equipos', Equipment.query.count()),
                 ('Pendientes de aprobación', pending.count()), ('Listas para entregar', ready.count())],
        orders=Order.query.filter(Order.current_status.in_(['RECIBIDO', 'PENDIENTE_APROBACION', 'PRESUPUESTO_APROBADO', 'LISTO_ENTREGA']))
            .order_by(Order.entry_date.desc()).all())


@workspaces_bp.route('/tecnico')
@roles('ADMIN', 'TECNICO')
def technical():
    query=Order.query if current_user.is_admin() else Order.query.filter_by(assigned_tech_id=current_user.id)
    return render_template('workspaces/operations.html', technical=True,
        metrics=[('Órdenes asignadas' if not current_user.is_admin() else 'Órdenes del taller', query.count()),
                 ('En diagnóstico', query.filter_by(current_status='EN_DIAGNOSTICO').count()),
                 ('En reparación', query.filter_by(current_status='EN_REPARACION').count()),
                 ('En control de calidad', query.filter_by(current_status='EN_CONTROL_CALIDAD').count())],
        orders=query.filter(Order.current_status.notin_(['ENTREGADO', 'CANCELADO']))
            .order_by(Order.entry_date.desc()).all(),
        low_stock=Part.query.filter(Part.stock_quantity <= Part.min_stock_alert).count())
