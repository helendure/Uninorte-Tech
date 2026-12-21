import pytest
from app.extensions import db
from app.models import User, Role, Order
from conftest import login
from test_workflow import setup_order


@pytest.mark.parametrize('username,target', [('admin','/'),('comercial','/recepcion'),('tecnico','/tecnico')])
def test_login_opens_role_module(client, username, target):
    response=login(client,username)
    assert response.headers['Location'].endswith(target)
    assert client.get(target).status_code==200


def test_role_modules_enforce_permissions(client):
    assert client.get('/administracion').status_code==302
    for username, permitted, denied in [
        ('admin', ['/administracion','/recepcion','/tecnico','/administracion/usuarios'], []),
        ('comercial', ['/recepcion'], ['/administracion','/tecnico','/administracion/usuarios']),
        ('tecnico', ['/tecnico'], ['/administracion','/recepcion','/administracion/usuarios'])]:
        login(client,username)
        for path in permitted:
            assert client.get(path).status_code==200
        for path in denied:
            assert client.get(path).status_code==403
        if username!='admin':
            assert client.post('/administracion/usuarios',data={}).status_code==403
            assert client.get('/').status_code==302
        client.post('/logout')


def test_admin_creates_person_for_each_role(client, app):
    login(client)
    for name in ('ADMIN','COMERCIAL','TECNICO'):
        with app.app_context():
            rid=Role.query.filter_by(name=name).one().id
        prefilled=client.get('/administracion/usuarios?rol='+name)
        assert prefilled.status_code==200
        assert f'<option value="{rid}" selected>'.encode() in prefilled.data
        payload=dict(username='persona_'+name,email='persona_'+name.lower()+'@example.invalid',first_name='Persona',last_name=name,
                     role_id=rid,password='Clave-individual-prueba-123!',is_active='True')
        response=client.post('/administracion/usuarios',data=payload)
        assert response.status_code==302
        assert response.headers['Location'].endswith('/administracion/usuarios')
        with app.app_context():
            user=User.query.filter_by(username='persona_'+name).one()
            assert user.role.name==name
            assert user.check_password(payload['password'])
        other=app.test_client()
        signed=other.post('/login',data={'username':payload['username'],'password':payload['password']})
        assert signed.status_code==302
        assert other.get(signed.headers['Location']).status_code==200


def test_admin_cannot_remove_own_admin_role(client, app):
    login(client)
    with app.app_context():
        uid=User.query.filter_by(username='admin').one().id
        rid=Role.query.filter_by(name='TECNICO').one().id
    assert client.post(f'/administracion/usuarios/{uid}',data=dict(username='admin',email='admin@example.invalid',first_name='Admin',last_name='Prueba',role_id=rid,password='',is_active='True')).status_code==400
    with app.app_context():
        assert db.session.get(User,uid).role.name=='ADMIN'
    assert client.get('/administracion').status_code==200


def test_technical_module_only_shows_assigned_work(client, app):
    oid=setup_order(client,app)
    with app.app_context():
        number=db.session.get(Order,oid).order_number.encode()
    client.post('/logout')
    login(client,'otro')
    assert number not in client.get('/tecnico').data
    client.post('/logout')
    login(client,'tecnico')
    assert number in client.get('/tecnico').data
