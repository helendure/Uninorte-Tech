from flask import render_template, request
from flask_login import login_required
from sqlalchemy import or_
from app.modules.clients import clients_bp
from app.models import Client
from app.extensions import db

@clients_bp.route('/')
@login_required
def list_clients():
    q=request.args.get('q','').strip()
    query=Client.query
    if q:
        query=query.filter(or_(*[c.ilike(f'%{q}%') for c in (Client.first_name,Client.last_name,Client.document_number,Client.phone)]))
    return render_template('clients/list.html',clients=query.order_by(Client.created_at.desc()).all())

@clients_bp.route('/<int:client_id>')
@login_required
def detail(client_id):
    return render_template('clients/detail.html',client=db.get_or_404(Client,client_id))
