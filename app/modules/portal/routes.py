from flask import Blueprint, render_template, make_response
from app.models import Order
portal_bp=Blueprint('portal',__name__,url_prefix='/consulta')

@portal_bp.route('/<token>')
def view_order(token):
    order=Order.query.filter_by(public_token=token).first_or_404()
    response=make_response(render_template('portal/tracking.html',order=order))
    response.headers['Cache-Control']='no-store'
    response.headers['X-Robots-Tag']='noindex, nofollow'
    response.headers['Referrer-Policy']='no-referrer'
    return response
