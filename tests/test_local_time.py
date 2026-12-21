from datetime import date, datetime, timezone
from app.timeutils import format_local
from app.extensions import db
from app.models import Order
from test_workflow import setup_order


def test_local_conversion_preserves_utc_and_handles_midnight():
    stored=datetime(2026,11,2,15,11)
    assert format_local(stored)=='02/11/2026 12:11'
    assert stored==datetime(2026,11,2,15,11)
    assert format_local(stored.replace(tzinfo=timezone.utc))=='02/11/2026 12:11'
    assert format_local(datetime(2026,11,2,1,15))=='01/11/2026 22:15'
    assert format_local(date(2026,11,6),'%d/%m/%Y')=='06/11/2026'
    assert format_local(None)=='Pendiente'


def test_order_and_public_history_show_local_time(client,app):
    oid=setup_order(client,app)
    with app.app_context():
        order=db.session.get(Order,oid)
        order.entry_date=datetime(2026,11,2,15,11)
        order.history[0].created_at=datetime(2026,11,2,15,11)
        token=order.public_token
        db.session.commit()
    for path in (f'/ordenes/{oid}','/ordenes/','/consulta/'+token):
        response=client.get(path)
        assert response.status_code==200
        assert b'02/11/2026 12:11' in response.data
        assert b'15:11 UTC' not in response.data
    with app.app_context():
        assert db.session.get(Order,oid).entry_date==datetime(2026,11,2,15,11)
