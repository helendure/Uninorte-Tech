from flask import render_template, redirect, url_for
from flask_login import login_required, current_user
from app.modules.dashboard import dashboard_bp
from app.models import Order, Client, Equipment, Part
from app.services import STATUSES

@dashboard_bp.route('/')
@login_required
def index():
    if not current_user.is_admin():
        return redirect(url_for(current_user.home_endpoint))
    counts={s:Order.query.filter_by(current_status=s).count() for s in STATUSES}
    return render_template('dashboard/index.html',counts=counts,total_orders=Order.query.count(),total_clients=Client.query.count(),
        total_equipment=Equipment.query.count(),low_stock_parts=Part.query.filter(Part.stock_quantity<=Part.min_stock_alert).count(),
        recent_orders=Order.query.order_by(Order.entry_date.desc()).limit(8).all())
