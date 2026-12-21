from decimal import Decimal
from app.formatting import guaranies
from app.extensions import db
from app.models import Order
from test_workflow import setup_order


def test_invoice_layout_and_saved_amounts(client,app):
    oid=setup_order(client,app)
    url=f'/ordenes/{oid}/factura'
    preview=client.get(url)
    assert preview.status_code==200
    assert b'PENDIENTE DE NUMERACI' in preview.data and b'SIN VALIDEZ FISCAL' in preview.data
    assert b'id="printInvoice" disabled' in preview.data
    response=client.post(url,data={'description':['Cargador Lenovo','Reemplazo y pruebas'],
                                  'quantity':['1','1'],'unit_price':['150000','50000'],
                                  'notes':'Documento de prueba'})
    assert response.status_code==302
    page=client.get(url)
    assert page.status_code==200
    for text in ('FACTURA INTERNA','SIN VALIDEZ FISCAL','200.000','150.000','50.000','Cargador Lenovo','Reemplazo y pruebas','Documento / RUC:','Atendido por:','Documento de prueba'):
        assert text.encode() in page.data
    assert b'class="invoice-paper"' in page.data
    assert b'id="invoiceDocument"' in page.data
    assert b'id="printInvoice" disabled' not in page.data
    assert b'FALLA INTERNA PRIVADA' not in page.data
    with app.app_context():
        assert db.session.get(Order,oid).invoice.total==Decimal('200000')


def test_guaranies_separators_and_precision():
    assert guaranies(Decimal('200000.00'))=='200.000'
    assert guaranies(Decimal('200000.50'))=='200.000,50'
    assert guaranies(0)=='0'
