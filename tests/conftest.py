import pytest
from app import create_app
from app.config import Config
from app.extensions import db
from app.models import Role, User

@pytest.fixture
def app(tmp_path):
    class TestConfig(Config):
        TESTING = True
        SECRET_KEY = 'test-only-key'
        SQLALCHEMY_DATABASE_URI = 'sqlite:///' + (tmp_path / 'test.db').as_posix()
        WTF_CSRF_ENABLED = False
    application = create_app(TestConfig)
    with application.app_context():
        for name in ('ADMIN', 'COMERCIAL', 'TECNICO'):
            db.session.add(Role(name=name))
        db.session.flush()
        for username, role in [('admin','ADMIN'),('comercial','COMERCIAL'),('tecnico','TECNICO'),('otro','TECNICO')]:
            user = User(username=username,email=username+'@example.invalid',first_name=username,last_name='Prueba',role=Role.query.filter_by(name=role).one())
            user.set_password('Password-para-prueba-123!')
            db.session.add(user)
        db.session.commit()
    yield application

@pytest.fixture
def client(app):
    return app.test_client()

def login(client, username='admin'):
    return client.post('/login', data={'username':username,'password':'Password-para-prueba-123!'})
