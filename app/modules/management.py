"""Altas y edición conservando los modelos y módulos originales."""
from datetime import date
import re
import uuid
from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import current_user
from email_validator import validate_email, EmailNotValidError
from app.extensions import db
from app.models import Client, Equipment, Order, User, Role, Part, InventoryMovement, OrderStatusHistory
from app.services import roles, field, integer, money, technician
from app.pricing import set_catalog_price

management_bp = Blueprint('management', __name__)

@management_bp.route('/facturas/')
@roles('ADMIN','COMERCIAL')
def invoices():
    return render_template('orders/invoices.html', orders=Order.query.order_by(Order.entry_date.desc()).all())

MODELS = {'clientes': Client, 'equipos': Equipment, 'ordenes': Order, 'repuestos': Part, 'usuarios': User}
FIELDS = {
    'clientes': [('document_number','Documento / RUC','text',True),('first_name','Nombre','text',True),('last_name','Apellido','text',True),('phone','Teléfono','tel',True),('email','Correo','email',False),('address','Dirección','text',False),('notes','Observaciones internas','textarea',False)],
    'equipos': [('client_id','Cliente propietario','select',True),('equipment_type','Tipo','text',True),('brand','Marca','text',True),('model','Modelo','text',True),('serial_number','Número de serie','text',False),('physical_condition','Estado físico','textarea',False),('accessories','Accesorios','text',False),('notes','Observaciones','textarea',False)],
    'ordenes': [('client_id','Cliente','select',True),('equipment_id','Equipo (debe pertenecer al cliente)','select',True),('reported_failure','Falla reportada','textarea',True),('priority','Prioridad','select',True),('assigned_tech_id','Técnico','select',False),('estimated_delivery_date','Fecha estimada','date',False),('observation','Observación interna','textarea',False)],
    'repuestos': [('code','Código único','text',True),('name','Nombre','text',True),('category','Categoría','text',False),('description','Descripción','textarea',False),('cost_price','Costo (Gs.)','number',True),('selling_price','Venta (Gs.)','number',True),('stock_quantity','Stock inicial','number',True),('min_stock_alert','Stock mínimo','number',True)],
    'usuarios': [('username','Usuario','text',True),('email','Correo','email',True),('first_name','Nombre','text',True),('last_name','Apellido','text',True),('role_id','Rol','select',True),('password','Contraseña (12 caracteres mínimo; vacía conserva la actual)','password',False),('is_active','Cuenta activa','select',True)]}

def options():
    return {'client_id': [(c.id,c.full_name) for c in Client.query.order_by(Client.first_name)],
        'equipment_id': [(e.id,f'{e.client.full_name} — {e.display_name}') for e in Equipment.query.all()],
        'assigned_tech_id': [('', 'Sin asignar')] + [(u.id,u.full_name) for u in User.query.join(Role).filter(Role.name=='TECNICO', User.is_active.is_(True))],
        'priority': [(s,s) for s in ('BAJA','NORMAL','ALTA','URGENTE')],
        'role_id': [(r.id,r.name) for r in Role.query.all()], 'is_active': [('True','Sí'),('False','No')]}

@management_bp.route('/gestion/<section>', methods=['GET','POST'])
@management_bp.route('/gestion/<section>/<int:record_id>', methods=['GET','POST'])
@roles('ADMIN','COMERCIAL','TECNICO')
def manage(section, record_id=None):
    original_role_id = current_user.role_id
    if section not in MODELS:
        abort(404)
    allowed = {'usuarios': ['ADMIN'], 'repuestos': ['ADMIN','TECNICO']}.get(section, ['ADMIN','COMERCIAL'])
    if current_user.role.name not in allowed:
        abort(403)
    if section == 'ordenes' and record_id:
        return redirect(url_for('orders.edit', order_id=record_id))
    obj = db.get_or_404(MODELS[section], record_id) if record_id else None
    fields = [f for f in FIELDS[section] if not (obj and section == 'repuestos' and f[0]=='stock_quantity')]
    if request.method == 'POST':
        creating = obj is None
        obj = obj or MODELS[section]()
        old_prices = (obj.cost_price or 0, obj.selling_price or 0) if section == 'repuestos' else None
        for name, label, kind, required in fields:
            if name in ('password','observation'):
                continue
            value = field(name, required, 5000 if kind=='textarea' else 200)
            if name=='document_number' and not re.fullmatch(r'[0-9]{1,30}',value):
                raise ValueError('El documento o RUC debe contener solo números, sin puntos ni guiones.')
            column = MODELS[section].__table__.columns.get(name)
            if column is not None and getattr(column.type, 'length', None) and len(value) > column.type.length:
                raise ValueError(f'{label}: máximo {column.type.length} caracteres.')
            if name in ('client_id','equipment_id','role_id','stock_quantity','min_stock_alert'):
                value = integer(name, 1 if name.endswith('_id') else 0)
            elif name == 'assigned_tech_id':
                value = technician(value)
            elif name in ('cost_price','selling_price'):
                value = money(name)
            elif name == 'estimated_delivery_date':
                value = date.fromisoformat(value) if value else None
                if value and value < date.today():
                    raise ValueError('La fecha estimada no puede ser anterior a hoy.')
            elif name == 'is_active':
                if value not in ('True','False'):
                    raise ValueError('Estado de cuenta inválido.')
                value = value == 'True'
            if name == 'email' and value:
                try:
                    reserved_email = value.lower().endswith('@example.invalid')
                    candidate = value[:-len('@example.invalid')] + '@example.com' if reserved_email else value
                    value = validate_email(candidate, check_deliverability=False).normalized
                    if reserved_email:
                        value = value[:-len('@example.com')] + '@example.invalid'
                except EmailNotValidError:
                    raise ValueError('Correo electrónico inválido.')
            if name == 'phone' and not re.fullmatch(r'[+\d ()-]{6,30}', value):
                raise ValueError('Teléfono inválido.')
            setattr(obj, name, value)
        if section == 'usuarios':
            if not db.session.get(Role,obj.role_id):
                raise ValueError('Rol inválido.')
            password = request.form.get('password','')
            if creating or password:
                if len(password) < 12 or len(password) > 200:
                    raise ValueError('La contraseña debe tener entre 12 y 200 caracteres.')
                obj.set_password(password)
            if obj.id == current_user.id and (not obj.is_active or obj.role_id != original_role_id):
                raise ValueError('No puede desactivar ni cambiar el rol de su propia cuenta.')
        if section == 'equipos':
            if not db.session.get(Client,obj.client_id):
                raise ValueError('Cliente inexistente.')
            if not creating and any(o.client_id != obj.client_id for o in obj.orders):
                raise ValueError('El equipo tiene órdenes: no se puede cambiar su propietario.')
        if section == 'ordenes':
            equipment = db.session.get(Equipment,obj.equipment_id)
            if not equipment or equipment.client_id != obj.client_id:
                raise ValueError('El equipo no pertenece al cliente seleccionado.')
            if obj.priority not in ('BAJA','NORMAL','ALTA','URGENTE'):
                raise ValueError('Prioridad inválida.')
            obj.order_number = 'OT-' + uuid.uuid4().hex[:16].upper()
            obj.created_by_user_id = current_user.id
            obj.current_status = 'RECIBIDO'
        db.session.add(obj)
        db.session.flush()
        if section == 'repuestos':
            cost, sale = obj.cost_price, obj.selling_price
            obj.cost_price, obj.selling_price = old_prices
            set_catalog_price(obj, cost, sale, 'Alta de catálogo' if creating else 'Edición de catálogo')
        if section == 'ordenes':
            obj.order_number = f'OT-{date.today().year}-{obj.id:05d}'
            db.session.add(OrderStatusHistory(order=obj, new_status='RECIBIDO', changed_by_user_id=current_user.id,
                changed_by_role=current_user.role.name, observation=field('observation',False)))
        if section == 'repuestos' and creating and obj.stock_quantity:
            db.session.add(InventoryMovement(part=obj, movement_type='ENTRADA', quantity=obj.stock_quantity,user_id=current_user.id,notes='Stock inicial'))
        db.session.commit()
        if creating and section != 'ordenes':
            label={'clientes':'Cliente', 'equipos':'Equipo', 'usuarios':'Usuario', 'repuestos':'Repuesto'}[section]
            flash(f'{label} registrado correctamente. El formulario está listo para un nuevo registro.', 'success')
            if section == 'usuarios':
                return redirect(url_for('workspaces.users', rol=request.args.get('rol')))
            return redirect(url_for('management.manage', section=section))
        flash('Registro guardado correctamente.','success')
        if section == 'ordenes':
            return redirect(url_for('orders.detail',order_id=obj.id))
        if section == 'usuarios':
            return redirect(url_for('workspaces.users', record_id=obj.id))
        return redirect(url_for('management.manage',section=section,record_id=obj.id))
    users=[]
    if section == 'usuarios':
        query=User.query.join(Role)
        selected_role=request.args.get('rol', '')
        if selected_role in ('ADMIN', 'COMERCIAL', 'TECNICO'):
            query=query.filter(Role.name == selected_role)
        search=request.args.get('q', '').strip()
        if search:
            query=query.filter((User.username.ilike(f'%{search}%')) | (User.first_name.ilike(f'%{search}%')) | (User.last_name.ilike(f'%{search}%')))
        users=query.order_by(User.first_name, User.last_name).all()
    default_role=Role.query.filter_by(name=request.args.get('rol')).first() if section == 'usuarios' else None
    return render_template('management/form.html',section=section,fields=fields,obj=obj,options=options(),users=users,default_role=default_role)
