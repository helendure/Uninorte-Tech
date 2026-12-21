from flask import render_template, request, redirect, url_for
from flask_login import login_required, current_user
from sqlalchemy import update
from app.modules.workshop import workshop_bp
from app.models import Part, InventoryMovement
from app.extensions import db
from app.services import roles, integer, field

@workshop_bp.route('/')
@login_required
def index():
    q=request.args.get('q','').strip()
    query=Part.query
    if q:
        query=query.filter((Part.name.ilike(f'%{q}%')) | (Part.code.ilike(f'%{q}%')))
    return render_template('workshop/index.html',parts=query.order_by(Part.name).all(),movements=InventoryMovement.query.order_by(InventoryMovement.created_at.desc()).limit(50).all())

@workshop_bp.route('/movimiento',methods=['POST'])
@roles('ADMIN','TECNICO')
def movement():
    part=db.get_or_404(Part,integer('part_id',1))
    quantity=integer('quantity',1)
    direction=field('direction')
    if direction not in ('ENTRADA','AJUSTE_SALIDA'):
        raise ValueError('Movimiento inválido.')
    delta=quantity if direction=='ENTRADA' else -quantity
    notes=field('notes')
    result=db.session.execute(update(Part).where(Part.id==part.id,Part.stock_quantity+delta>=0).values(stock_quantity=Part.stock_quantity+delta).execution_options(synchronize_session=False))
    if not result.rowcount:
        raise ValueError('Stock insuficiente.')
    db.session.add(InventoryMovement(part_id=part.id,quantity=delta,movement_type=direction,user_id=current_user.id,notes=notes))
    db.session.commit()
    return redirect(url_for('workshop.index'))
