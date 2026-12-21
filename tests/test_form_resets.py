from html.parser import HTMLParser
import pytest
from app.extensions import db
from app.models import Client, Equipment, User, Role, Part
from conftest import login


class FormValues(HTMLParser):
    def __init__(self):
        super().__init__()
        self.inputs={}
        self.areas={}
        self.active_area=None

    def handle_starttag(self, tag, attrs):
        attrs=dict(attrs)
        if tag=='input' and attrs.get('name'):
            self.inputs[attrs['name']]=attrs.get('value','')
        if tag=='textarea':
            self.active_area=attrs.get('name')
            self.areas[self.active_area]=''

    def handle_data(self, data):
        if self.active_area:
            self.areas[self.active_area]+=data

    def handle_endtag(self, tag):
        if tag=='textarea':
            self.active_area=None


@pytest.mark.parametrize('section', ['clientes','equipos','usuarios','repuestos'])
def test_creating_resets_form_and_editing_keeps_data(client,app,section):
    login(client)
    with app.app_context():
        owner=Client(document_number='4200001',first_name='Persona',last_name='Prueba',phone='000000000')
        db.session.add(owner)
        db.session.commit()
        owner_id=owner.id
        role_id=Role.query.filter_by(name='TECNICO').one().id
    definitions={
        'clientes':(Client,{'document_number':'4300001','first_name':'Nombre','last_name':'Apellido','phone':'000000001','notes':'Nota privada'},'document_number'),
        'equipos':(Equipment,{'client_id':owner_id,'equipment_type':'Notebook','brand':'Marca','model':'Modelo','serial_number':'RESET-EQ','physical_condition':'Marcas','accessories':'Cargador','notes':'Nota equipo'},'serial_number'),
        'usuarios':(User,{'username':'reset_user','email':'reset@example.invalid','first_name':'Nombre','last_name':'Persona','role_id':role_id,'password':'Password-prueba-1234','is_active':'True'},'username'),
        'repuestos':(Part,{'code':'RESET-PART','name':'Repuesto','description':'Detalle','cost_price':'100','selling_price':'200','stock_quantity':'3','min_stock_alert':'1'},'code')}
    model,payload,key=definitions[section]
    target='/administracion/usuarios' if section=='usuarios' else '/gestion/'+section
    response=client.post(target,data=payload)
    assert response.status_code==302
    assert response.headers['Location'].endswith(target)
    blank=FormValues()
    blank.feed(client.get(response.headers['Location']).data.decode())
    for name,value in blank.inputs.items():
        if name!='csrf_token':
            assert value==('0' if name in ('cost_price','selling_price','stock_quantity','min_stock_alert') else '')
    assert all(value=='' for value in blank.areas.values())
    with app.app_context():
        saved=model.query.filter_by(**{key:payload[key]}).one()
        record_id=saved.id
    edit=client.get(target+'/'+str(record_id))
    assert edit.status_code==200
    values=FormValues()
    values.feed(edit.data.decode())
    assert values.inputs[key]==payload[key]
    if section=='repuestos':
        payload={name:value for name,value in payload.items() if name!='stock_quantity'}
    response=client.post(target+'/'+str(record_id),data=payload)
    assert response.status_code==302
    assert response.headers['Location'].endswith(target+'/'+str(record_id))
