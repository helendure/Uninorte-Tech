from app.timeutils import utcnow
from datetime import date, datetime
from decimal import Decimal
from io import BytesIO
import uuid
from flask import render_template, request, redirect, url_for, abort, send_file, current_app, flash
from flask_login import login_required, current_user
import qrcode
from qrcode.image.svg import SvgPathImage
from sqlalchemy import update
from app.modules.orders import orders_bp
from app.extensions import db
from app.models import Order, Diagnostic, Budget, OrderPart, OrderLabor, Part, InventoryMovement, QualityControl, Delivery, Invoice, InvoiceItem, User, Role
from app.models import OrderPayment
from app.services import roles, field, integer, money, technician, can_work, audit, change_status, TRANSITIONS
from app.pricing import budget_finances

@orders_bp.route('/')
@login_required
def list_orders():
    query = Order.query
    q = request.args.get('q','').strip()
    if q:
        query = query.filter(Order.order_number.ilike(f'%{q}%'))
    if request.args.get('asignadas'):
        query = query.filter_by(assigned_tech_id=current_user.id)
    if request.args.get('estado'):
        query = query.filter_by(current_status=request.args['estado'])
    return render_template('orders/list.html',orders=query.order_by(Order.entry_date.desc()).all())

@orders_bp.route('/<int:order_id>')
@login_required
def detail(order_id):
    order = db.get_or_404(Order,order_id)
    return render_template('orders/detail.html',order=order,can_work=can_work(order),
        transitions=[s for s in TRANSITIONS.get(order.current_status,[]) if s!='ENTREGADO'],
        techs=User.query.join(Role).filter(Role.name=='TECNICO',User.is_active.is_(True)).all(),
        parts=Part.query.filter_by(is_active=True).all(),public_url=tracking_url(order),payment_token=str(uuid.uuid4()),
        finances=budget_finances(order.budget) if order.budget else None)

@orders_bp.route('/<int:order_id>/pagos',methods=['POST'])
@roles('ADMIN','COMERCIAL')
def payment(order_id):
    order=db.get_or_404(Order,order_id)
    if not order.budget or order.budget.status!='APROBADO' or order.current_status=='CANCELADO':
        raise ValueError('Los pagos requieren un presupuesto aprobado y una orden no cancelada.')
    amount=money('amount')
    if amount<=0:
        raise ValueError('El importe recibido debe ser mayor que cero.')
    method=field('method',True,30)
    if method not in ('EFECTIVO','TRANSFERENCIA','TARJETA'):
        raise ValueError('Seleccione un medio de pago válido.')
    try:
        token=str(uuid.UUID(field('payment_token',True,36)))
    except ValueError:
        raise ValueError('Recargue la orden antes de registrar el pago.')
    reference=field('reference',False,150)
    notes=field('notes',False)
    db.session.execute(update(Order).where(Order.id==order.id).values(updated_at=utcnow()))
    previous=OrderPayment.query.filter_by(request_token=token).first()
    if previous:
        if previous.order_id!=order.id or previous.amount!=amount or previous.method!=method or (previous.reference or '')!=reference:
            raise ValueError('Esta operación ya fue utilizada. Recargue la orden.')
        db.session.rollback()
        flash('Este pago ya estaba registrado. No se duplicó el importe.', 'info')
        return redirect(url_for('orders.detail',order_id=order.id))
    db.session.expire(order,['payments'])
    if amount>order.outstanding_amount:
        raise ValueError('El importe supera el saldo pendiente del presupuesto.')
    if order.invoice and order.amount_paid+amount>order.invoice.total:
        raise ValueError('El importe supera el saldo del borrador. Revise sus conceptos.')
    db.session.add(OrderPayment(order=order,received_by_id=current_user.id,amount=amount,method=method,
                                reference=reference,notes=notes,request_token=token))
    audit(order,f'Abono recibido: Gs. {amount}, medio {method}. Registrado por {current_user.username}.')
    db.session.commit()
    flash('Abono registrado correctamente. La reparación se habilita al cubrir el 50%.','success')
    return redirect(url_for('orders.detail',order_id=order.id))

@orders_bp.route('/<int:order_id>/editar',methods=['GET','POST'])
@roles('ADMIN','COMERCIAL','TECNICO')
def edit(order_id):
    order = db.get_or_404(Order,order_id)
    if not (can_work(order) or current_user.role.name=='COMERCIAL'):
        abort(403)
    if request.method=='GET':
        return redirect(url_for('orders.detail',order_id=order.id))
    if order.current_status in ('ENTREGADO','CANCELADO'):
        raise ValueError('La orden está cerrada.')
    observation = field('observation',False)
    if current_user.role.name in ('ADMIN','COMERCIAL'):
        if 'assigned_tech_id' in request.form:
            new_tech = technician(field('assigned_tech_id',False))
            if new_tech != order.assigned_tech_id:
                order.assigned_tech_id = new_tech
                audit(order,'Asignación de técnico actualizada.')
        if 'reported_failure' in request.form:
            failure = field('reported_failure',True,10000)
            if failure != order.reported_failure:
                order.reported_failure = failure
                audit(order,'Falla reportada actualizada.')
    if 'priority' in request.form:
        priority = field('priority')
        if priority not in ('BAJA','NORMAL','ALTA','URGENTE'):
            raise ValueError('Prioridad inválida.')
        if priority != order.priority:
            order.priority = priority
            audit(order,'Prioridad actualizada: '+priority)
    if 'estimated_delivery_date' in request.form:
        raw = field('estimated_delivery_date',False)
        estimated = date.fromisoformat(raw) if raw else None
        if estimated and estimated < order.entry_date.date():
            raise ValueError('Fecha estimada anterior a la recepción.')
        if estimated != order.estimated_delivery_date:
            order.estimated_delivery_date = estimated
            audit(order,'Fecha estimada actualizada.')
    target = request.form.get('current_status',order.current_status)
    if current_user.role.name=='COMERCIAL' and target != order.current_status and target != 'CANCELADO':
        abort(403)
    change_status(order,target,observation)
    db.session.commit()
    flash('Orden actualizada.','success')
    return redirect(url_for('orders.detail',order_id=order.id))

def tracking_url(order):
    return current_app.config['PUBLIC_BASE_URL'] + url_for('portal.view_order',token=order.public_token)

@orders_bp.route('/<int:order_id>/qr')
@login_required
def qr_print(order_id):
    order = db.get_or_404(Order, order_id)
    return render_template('orders/qr.html', order=order, public_url=tracking_url(order))

@orders_bp.route('/<int:order_id>/qr.svg')
@login_required
def qr(order_id):
    order = db.get_or_404(Order,order_id)
    image = qrcode.make(tracking_url(order), image_factory=SvgPathImage, box_size=8, border=4)
    stream = BytesIO()
    image.save(stream)
    stream.seek(0)
    response = send_file(stream,mimetype='image/svg+xml',download_name=order.order_number+'.svg')
    response.headers['Cache-Control']='no-store'
    return response

@orders_bp.route('/<int:order_id>/diagnostico',methods=['POST'])
@roles('ADMIN','TECNICO')
def diagnostic(order_id):
    order = db.get_or_404(Order,order_id)
    if not can_work(order):
        abort(403)
    if order.current_status != 'EN_DIAGNOSTICO':
        raise ValueError('El diagnóstico se registra durante EN_DIAGNOSTICO.')
    if order.diagnostic:
        raise ValueError('Ya existe diagnóstico. Registre el trabajo adicional como observación del historial.')
    order.diagnostic = Diagnostic(technician_id=order.assigned_tech_id or current_user.id,
        findings=field('findings'),proposed_solution=field('proposed_solution'),technical_notes=field('technical_notes',False))
    audit(order,'Diagnóstico registrado.')
    db.session.commit()
    return redirect(url_for('orders.detail',order_id=order.id))

@orders_bp.route('/<int:order_id>/presupuesto',methods=['POST'])
@roles('ADMIN','COMERCIAL')
def budget(order_id):
    order = db.get_or_404(Order,order_id)
    if order.current_status not in ('EN_DIAGNOSTICO','PENDIENTE_APROBACION') or not order.diagnostic:
        raise ValueError('Se requiere un diagnóstico y una orden en diagnóstico o pendiente de aprobación.')
    budget = order.budget
    if budget and budget.status != 'PENDIENTE':
        raise ValueError('El presupuesto ya tiene una decisión registrada.')
    if not budget:
        budget = Budget(order=order,diagnostic=order.diagnostic)
        db.session.add(budget)
    action = field('action')
    if action=='labor':
        budget.labor_items.append(OrderLabor(description=field('description',True,200),price=money('price'),
            internal_cost=money('internal_cost') if 'internal_cost' in request.form else None))
    elif action=='part':
        part = db.get_or_404(Part,integer('part_id',1))
        quantity = integer('quantity',1)
        if not part.is_active or part.selling_price * quantity > Decimal('9999999999.99'):
            raise ValueError('Repuesto inactivo o subtotal fuera de rango.')
        budget.parts.append(OrderPart(part=part,quantity=quantity,unit_price=part.selling_price,unit_cost=part.cost_price,subtotal=part.selling_price*quantity))
    elif action == 'sync_catalog':
        if any(item.is_consumed for item in budget.parts):
            raise ValueError('No se puede actualizar un presupuesto con repuestos consumidos.')
        for item in budget.parts:
            if not item.part.is_active or item.part.selling_price * item.quantity > Decimal('9999999999.99'):
                raise ValueError('Revise los repuestos y sus importes.')
            item.unit_price, item.unit_cost = item.part.selling_price, item.part.cost_price
            item.subtotal = item.unit_price * item.quantity
        audit(order, 'Precios y costos del presupuesto pendiente actualizados desde catálogo.')
    elif action in ('edit_labor', 'delete_labor', 'edit_part', 'delete_part'):
        if not budget.id:
            raise ValueError('No existe un presupuesto para modificar.')
        is_part=action.endswith('_part')
        model=OrderPart if is_part else OrderLabor
        item=model.query.filter_by(id=integer('item_id',1),budget_id=budget.id).first_or_404()
        if is_part and item.is_consumed:
            raise ValueError('No puede modificar un repuesto que ya fue consumido.')
        if action.startswith('delete_'):
            description=item.part.name if is_part else item.description
            (budget.parts if is_part else budget.labor_items).remove(item)
            audit(order,'Concepto eliminado del presupuesto: '+description)
        elif is_part:
            previous=f'{item.quantity} x {item.unit_price}'
            quantity=integer('quantity',1)
            price=money('unit_price')
            if quantity*price>Decimal('9999999999.99'):
                raise ValueError('El subtotal del repuesto supera el importe permitido.')
            item.quantity=quantity
            item.unit_price=price
            item.subtotal=quantity*price
            audit(order,f'Repuesto corregido: {item.part.name}; antes {previous}; ahora {quantity} x {price}.')
        else:
            previous=f'{item.description}: {item.price}'
            item.description=field('description',True,200)
            item.price=money('price')
            if 'internal_cost' in request.form:
                item.internal_cost=money('internal_cost')
            audit(order,f'Mano de obra corregida; antes {previous}; ahora {item.description}: {item.price}.')
    elif action=='decision':
        status = field('status')
        if status not in ('APROBADO','RECHAZADO') or not (budget.parts or budget.labor_items):
            raise ValueError('Decisión inválida o presupuesto vacío.')
        if order.current_status != 'PENDIENTE_APROBACION':
            raise ValueError('Pase primero a PENDIENTE_APROBACION.')
        budget.status=status
        budget.decision_date=utcnow()
        channel=field('decision_channel',False,50) or 'PRESENCIAL'
        if channel not in ('PRESENCIAL','TELEFONICO','MENSAJE'):
            raise ValueError('Canal de autorización inválido.')
        budget.decision_channel=channel
        budget.client_notes=field('client_notes',False)
        audit(order,'Decisión del presupuesto: '+status)
        change_status(order,'PRESUPUESTO_APROBADO' if status=='APROBADO' else 'CANCELADO','Decisión registrada por recepción.')
    else:
        raise ValueError('Acción de presupuesto inválida.')
    budget.recalculate_totals()
    audit(order,'Presupuesto actualizado por '+current_user.username)
    db.session.commit()
    flash('Presupuesto actualizado correctamente.', 'success')
    return redirect(url_for('orders.detail',order_id=order.id))

@orders_bp.route('/<int:order_id>/consumir',methods=['POST'])
@roles('ADMIN','TECNICO')
def consume(order_id):
    order = db.get_or_404(Order,order_id)
    if not can_work(order):
        abort(403)
    if order.current_status!='EN_REPARACION' or not order.deposit_satisfied:
        raise ValueError('Consumo disponible en reparación con presupuesto aprobado y seña del 50% cubierta.')
    for item in order.budget.parts:
        claimed = db.session.execute(update(OrderPart).where(OrderPart.id==item.id,OrderPart.is_consumed.is_(False)).values(is_consumed=True).execution_options(synchronize_session=False))
        if not claimed.rowcount:
            continue
        result = db.session.execute(update(Part).where(Part.id==item.part_id,Part.stock_quantity>=item.quantity).values(stock_quantity=Part.stock_quantity-item.quantity).execution_options(synchronize_session=False))
        if not result.rowcount:
            raise ValueError('Stock insuficiente. Ningún consumo de esta operación fue guardado.')
        db.session.add(InventoryMovement(part_id=item.part_id,quantity=-item.quantity,movement_type='SALIDA_REPARACION',order_id=order.id,user_id=current_user.id))
    audit(order,'Consumo de repuestos comprobado y registrado.')
    db.session.commit()
    return redirect(url_for('orders.detail',order_id=order.id))

@orders_bp.route('/<int:order_id>/calidad',methods=['POST'])
@roles('ADMIN','TECNICO')
def quality(order_id):
    order = db.get_or_404(Order,order_id)
    if not can_work(order):
        abort(403)
    if order.current_status!='EN_CONTROL_CALIDAD':
        raise ValueError('El control requiere EN_CONTROL_CALIDAD.')
    control = order.quality_control or QualityControl(order=order,technician_id=current_user.id)
    control.technician_id=current_user.id
    control.tests_performed=field('tests_performed')
    approval = field('is_approved')
    if approval not in ('SI', 'NO'):
        raise ValueError('Seleccione aprobación o rechazo del control.')
    control.is_approved=approval=='SI'
    control.observations=field('observations',False)
    control.check_date=utcnow()
    db.session.add(control)
    audit(order,'Control de calidad: '+('aprobado' if control.is_approved else 'rechazado')+'; '+control.tests_performed)
    db.session.commit()
    return redirect(url_for('orders.detail',order_id=order.id))

@orders_bp.route('/<int:order_id>/entrega',methods=['POST'])
@roles('ADMIN','COMERCIAL')
def delivery(order_id):
    order = db.get_or_404(Order,order_id)
    if order.current_status!='LISTO_ENTREGA' or order.delivery:
        raise ValueError('Solo puede entregar una orden lista para entrega y aún no entregada.')
    if order.budget and any(not p.is_consumed for p in order.budget.parts):
        raise ValueError('Registre el consumo de los repuestos presupuestados antes de entregar.')
    order.delivery=Delivery(delivered_by_user_id=current_user.id,receiver_name=field('receiver_name',True,120),
        receiver_document=field('receiver_document',True,30),delivery_notes=field('delivery_notes',False))
    change_status(order,'ENTREGADO','Entrega registrada.')
    db.session.commit()
    return redirect(url_for('orders.detail',order_id=order.id))

@orders_bp.route('/<int:order_id>/factura',methods=['GET','POST'])
@roles('ADMIN','COMERCIAL')
def invoice(order_id):
    order = db.get_or_404(Order,order_id)
    invoice = order.invoice
    if request.method=='POST':
        descriptions=request.form.getlist('description')
        quantities=request.form.getlist('quantity')
        prices=request.form.getlist('unit_price')
        if not 1<=len(descriptions)<=100 or len(quantities)!=len(descriptions) or len(prices)!=len(descriptions):
            raise ValueError('Incluya entre 1 y 100 conceptos completos.')
        items=[]
        for description,quantity,price in zip(descriptions,quantities,prices):
            try:
                qty=int(quantity)
                amount=Decimal(price)
                if not description.strip() or len(description)>200 or not 1<=qty<=100000 or not amount.is_finite() or amount<0 or amount>Decimal('99999999.99') or amount!=amount.quantize(Decimal('.01')):
                    raise ValueError()
            except (ValueError, ArithmeticError):
                raise ValueError('Concepto, cantidad o importe inválido.')
            items.append(InvoiceItem(description=description.strip(),quantity=qty,unit_price=amount))
        if sum(item.quantity*item.unit_price for item in items)<order.amount_paid:
            raise ValueError('El total del borrador no puede ser menor que los abonos ya registrados.')
        invoice=invoice or Invoice(order=order,created_by_id=current_user.id,customer_name=order.client.full_name)
        invoice.items=items
        invoice.notes=field('notes',False)
        db.session.add(invoice)
        db.session.commit()
        flash('Borrador interno guardado. No es un comprobante fiscal.','success')
        return redirect(url_for('orders.invoice',order_id=order.id))
    proposed=[]
    if not invoice and order.budget:
        proposed=[dict(description=p.part.name,quantity=p.quantity,unit_price=p.unit_price) for p in order.budget.parts]
        proposed += [dict(description=l.description,quantity=1,unit_price=l.price) for l in order.budget.labor_items]
    items=invoice.items if invoice else proposed
    if not items:
        items=[dict(description='Servicio técnico',quantity=1,unit_price=Decimal('0'))]
    preview_total=sum(item.quantity*item.unit_price for item in items) if invoice else sum(item['quantity']*item['unit_price'] for item in items)
    issuer=db.session.get(User,invoice.created_by_id) if invoice else current_user
    return render_template('orders/invoice.html',order=order,invoice=invoice,items=items,
                           preview_total=preview_total,issuer=issuer,preview_date=invoice.created_at if invoice else utcnow(),
                           paid_amount=order.amount_paid,balance_due=preview_total-order.amount_paid)
