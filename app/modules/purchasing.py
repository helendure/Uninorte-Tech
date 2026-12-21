from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal, ROUND_HALF_UP
import re
from zoneinfo import ZoneInfo
from email_validator import validate_email, EmailNotValidError
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import current_user
from sqlalchemy import func
from app.extensions import db
from app.models import Supplier, SupplierQuote, PartPriceHistory, Part, Order, Budget, InventoryMovement
from app.pricing import set_catalog_price, budget_finances
from app.services import roles, field, integer, money, audit

purchasing_bp = Blueprint('purchasing', __name__)


@purchasing_bp.route('/proveedores', methods=['GET', 'POST'])
@purchasing_bp.route('/proveedores/<int:supplier_id>', methods=['GET', 'POST'])
@roles('ADMIN', 'COMERCIAL')
def suppliers(supplier_id=None):
    supplier = db.get_or_404(Supplier, supplier_id) if supplier_id else None
    if request.method == 'POST':
        supplier = supplier or Supplier()
        supplier.name = field('name', True, 150)
        document = field('document_number', False, 30)
        if document and not re.fullmatch(r'[0-9]{1,30}', document):
            raise ValueError('El RUC debe contener solamente números.')
        supplier.document_number = document or None
        supplier.contact = field('contact', False, 150)
        supplier.phone = field('phone', False, 30)
        if supplier.phone and not re.fullmatch(r'[+\d ()-]{6,30}', supplier.phone):
            raise ValueError('Teléfono inválido.')
        email = field('email', False, 150)
        try:
            supplier.email = validate_email(email, check_deliverability=False).normalized if email else None
        except EmailNotValidError:
            raise ValueError('Correo electrónico inválido.')
        supplier.address = field('address', False, 250)
        supplier.notes = field('notes', False)
        active = field('is_active')
        if active not in ('1', '0'):
            raise ValueError('Estado de proveedor inválido.')
        supplier.is_active = active == '1'
        db.session.add(supplier)
        db.session.commit()
        flash('Proveedor guardado correctamente.', 'success')
        return redirect(url_for('purchasing.suppliers'))
    query = Supplier.query
    search = request.args.get('q', '').strip()
    if search:
        query = query.filter((Supplier.name.ilike(f'%{search}%')) | (Supplier.document_number.ilike(f'%{search}%')))
    return render_template('purchasing/suppliers.html', supplier=supplier, suppliers=query.order_by(Supplier.name).all())


def eligible_quote(quote, today):
    return quote.supplier.is_active and quote.part.is_active and quote.quoted_on <= today and (not quote.valid_until or quote.valid_until >= today)


@purchasing_bp.route('/precios', methods=['GET', 'POST'])
@roles('ADMIN', 'COMERCIAL')
def prices():
    today = datetime.now(ZoneInfo('America/Asuncion')).date()
    if request.method == 'POST':
        action = field('action')
        if action == 'quote':
            supplier = db.get_or_404(Supplier, integer('supplier_id', 1))
            part = db.get_or_404(Part, integer('part_id', 1))
            if not supplier.is_active or not part.is_active:
                raise ValueError('Seleccione un proveedor y un repuesto activos.')
            quoted_on = date.fromisoformat(field('quoted_on'))
            raw_end = field('valid_until', False)
            valid_until = date.fromisoformat(raw_end) if raw_end else None
            if quoted_on > today or (valid_until and valid_until < quoted_on):
                raise ValueError('Revise las fechas de la cotización.')
            quote = SupplierQuote.query.filter_by(supplier_id=supplier.id, part_id=part.id).first()
            quote = quote or SupplierQuote(supplier_id=supplier.id, part_id=part.id)
            quote.unit_cost = money('unit_cost')
            quote.quoted_on, quote.valid_until = quoted_on, valid_until
            quote.delivery_days = integer('delivery_days', 0)
            quote.notes, quote.updated_by_id = field('notes', False), current_user.id
            db.session.add(quote)
            part_id = part.id
        elif action == 'apply':
            quote = db.get_or_404(SupplierQuote, integer('quote_id', 1))
            if not eligible_quote(quote, today):
                raise ValueError('La cotización no está vigente o el proveedor/repuesto está inactivo.')
            mode = field('sale_mode')
            if mode == 'manual':
                sale = money('selling_price')
            elif mode == 'margin':
                margin = money('margin')
                if margin >= 100:
                    raise ValueError('El margen sobre venta debe ser menor que 100%.')
                sale = (quote.unit_cost / (1 - margin / 100)).quantize(Decimal('.01'), rounding=ROUND_HALF_UP)
                if sale > Decimal('9999999999.99'):
                    raise ValueError('El precio calculado supera el importe permitido.')
            else:
                raise ValueError('Seleccione cómo definir el precio de venta.')
            set_catalog_price(quote.part, quote.unit_cost, sale,
                              'Cotización de proveedor aplicada al catálogo', quote.supplier_id)
            part_id = quote.part_id
        else:
            raise ValueError('Operación inválida.')
        db.session.commit()
        flash('Cotización guardada.' if action == 'quote' else 'Costo y venta actualizados en el catálogo. Los presupuestos existentes se conservan.', 'success')
        return redirect(url_for('purchasing.prices', part_id=part_id))
    raw_part = request.args.get('part_id', '')
    if raw_part and (not raw_part.isascii() or not raw_part.isdigit()):
        raise ValueError('Seleccione un repuesto válido.')
    selected = db.get_or_404(Part, int(raw_part)) if raw_part else None
    query = SupplierQuote.query
    if selected:
        query = query.filter_by(part_id=selected.id)
    quotes = query.order_by(SupplierQuote.part_id, SupplierQuote.unit_cost).all()
    best = {}
    for quote in quotes:
        if eligible_quote(quote, today):
            best[quote.part_id] = min(best.get(quote.part_id, quote.unit_cost), quote.unit_cost)
    history = PartPriceHistory.query
    if selected:
        history = history.filter_by(part_id=selected.id)
    return render_template('purchasing/prices.html', parts=Part.query.filter_by(is_active=True).order_by(Part.name).all(),
        suppliers=Supplier.query.filter_by(is_active=True).order_by(Supplier.name).all(), quotes=quotes,
        selected=selected, best=best, today=today, eligible=eligible_quote,
        history=history.order_by(PartPriceHistory.id.desc()).limit(50).all())


def date_bounds():
    start_raw, end_raw = request.args.get('desde', ''), request.args.get('hasta', '')
    start = date.fromisoformat(start_raw) if start_raw else None
    end = date.fromisoformat(end_raw) if end_raw else None
    if start and end and start > end:
        raise ValueError('La fecha inicial debe ser anterior o igual a la final.')
    zone = ZoneInfo('America/Asuncion')
    def utc(day):
        return datetime.combine(day, time.min, zone).astimezone(timezone.utc).replace(tzinfo=None)
    return utc(start) if start else None, utc(end + timedelta(days=1)) if end else None


def in_period(query, column, bounds):
    start, end = bounds
    if start:
        query = query.filter(column >= start)
    if end:
        query = query.filter(column < end)
    return query


@purchasing_bp.route('/reportes/repuestos')
@roles('ADMIN', 'COMERCIAL', 'TECNICO')
def damages():
    bounds = date_bounds()
    movements = in_period(InventoryMovement.query, InventoryMovement.created_at, bounds).filter(
        InventoryMovement.movement_type == 'SALIDA_REPARACION', InventoryMovement.quantity < 0)
    ranking = movements.join(Part).with_entities(Part.code, Part.name,
        (-func.sum(InventoryMovement.quantity)).label('quantity'),
        func.count(func.distinct(InventoryMovement.order_id)).label('orders')).group_by(Part.id).order_by((-func.sum(InventoryMovement.quantity)).desc()).all()
    return render_template('reports/parts.html', ranking=ranking)


@purchasing_bp.route('/reportes/margenes')
@roles('ADMIN', 'COMERCIAL')
def margins():
    bounds = date_bounds()
    status = request.args.get('estado', 'APROBADO')
    if status not in ('APROBADO', 'PENDIENTE', 'ENTREGADO'):
        raise ValueError('Filtro de presupuesto inválido.')
    query = Budget.query.join(Order).filter(Order.current_status != 'CANCELADO')
    if status == 'ENTREGADO':
        query = query.filter(Order.current_status == 'ENTREGADO', Budget.status == 'APROBADO')
        query = in_period(query, Order.delivery_date, bounds)
    else:
        query = in_period(query.filter(Budget.status == status), Budget.created_at, bounds)
    rows = [(b, budget_finances(b)) for b in query.order_by(Budget.id.desc()).all()]
    complete = [(b, f) for b, f in rows if f['complete']]
    revenue = sum((b.total_amount for b, f in complete), Decimal('0'))
    cost = sum((f['cost'] for b, f in complete), Decimal('0'))
    return render_template('reports/margins.html', rows=rows, status=status, revenue=revenue, cost=cost,
        profit=revenue-cost, margin=(revenue-cost)/revenue*100 if revenue else None,
        incomplete=len(rows)-len(complete))


@purchasing_bp.route('/ordenes/<int:order_id>/costos', methods=['GET', 'POST'])
@roles('ADMIN', 'COMERCIAL')
def costs(order_id):
    order = db.get_or_404(Order, order_id)
    if not order.budget:
        raise ValueError('La orden no tiene presupuesto.')
    if request.method == 'POST':
        reason = field('reason', True, 500)
        for item in order.budget.parts:
            previous = item.unit_cost
            item.unit_cost = money(f'part_{item.id}')
            if previous != item.unit_cost:
                audit(order, f'Costo unitario de {item.part.code}: {previous if previous is not None else "sin registrar"} → {item.unit_cost}. {reason}')
        for item in order.budget.labor_items:
            previous = item.internal_cost
            item.internal_cost = money(f'labor_{item.id}')
            if previous != item.internal_cost:
                audit(order, f'Costo interno de {item.description}: {previous if previous is not None else "sin registrar"} → {item.internal_cost}. {reason}')
        db.session.commit()
        flash('Costos registrados. Los importes acordados, pagos y existencias se conservaron.', 'success')
        return redirect(url_for('purchasing.costs', order_id=order.id))
    return render_template('purchasing/costs.html', order=order, finances=budget_finances(order.budget))


