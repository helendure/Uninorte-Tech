from flask import render_template, request
from flask_login import login_required
from sqlalchemy import or_
from app.modules.equipment import equipment_bp
from app.models import Equipment
from app.extensions import db

@equipment_bp.route('/')
@login_required
def list_equipment():
    q=request.args.get('q','').strip()
    query=Equipment.query
    if q:
        query=query.filter(or_(*[c.ilike(f'%{q}%') for c in (Equipment.equipment_type,Equipment.brand,Equipment.model,Equipment.serial_number)]))
    return render_template('equipment/list.html',equipments=query.order_by(Equipment.created_at.desc()).all())

@equipment_bp.route('/<int:equipment_id>')
@login_required
def detail(equipment_id):
    return render_template('equipment/detail.html',equipment=db.get_or_404(Equipment,equipment_id))
