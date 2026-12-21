import os
from flask import Flask
from app.config import Config
from app.extensions import db, login_manager, csrf

def create_app(config_class=Config):
    flask_app = Flask(__name__)
    flask_app.config.from_object(config_class)
    from app.timeutils import format_local
    flask_app.add_template_filter(format_local, 'fecha_local')
    from app.formatting import guaranies
    flask_app.add_template_filter(guaranies, 'gs')
    if not flask_app.config.get('SECRET_KEY'):
        raise RuntimeError('Falta SECRET_KEY. Ejecute preparar.py primero.')

    os.makedirs(flask_app.config['QR_FOLDER'], exist_ok=True)
    os.makedirs(flask_app.instance_path, exist_ok=True)

    db.init_app(flask_app)
    login_manager.init_app(flask_app)
    csrf.init_app(flask_app)

    from app import models  # noqa: F401

    from app.modules.auth.routes import auth_bp
    from app.modules.dashboard.routes import dashboard_bp
    from app.modules.clients.routes import clients_bp
    from app.modules.equipment.routes import equipment_bp
    from app.modules.orders.routes import orders_bp
    from app.modules.workshop.routes import workshop_bp
    from app.modules.portal.routes import portal_bp

    flask_app.register_blueprint(auth_bp)
    flask_app.register_blueprint(dashboard_bp)
    flask_app.register_blueprint(clients_bp, url_prefix='/clientes')
    flask_app.register_blueprint(equipment_bp, url_prefix='/equipos')
    flask_app.register_blueprint(orders_bp, url_prefix='/ordenes')
    flask_app.register_blueprint(workshop_bp, url_prefix='/taller')
    flask_app.register_blueprint(portal_bp)

    from app.modules.management import management_bp
    flask_app.register_blueprint(management_bp)
    from app.modules.workspaces import workspaces_bp
    flask_app.register_blueprint(workspaces_bp)
    from app.modules.purchasing import purchasing_bp
    flask_app.register_blueprint(purchasing_bp)
    from sqlalchemy import event
    with flask_app.app_context():
        @event.listens_for(db.engine, 'connect')
        def configure_sqlite(connection, record):
            connection.execute('PRAGMA foreign_keys=ON')
        from app.database import initialize
        initialize()

    @flask_app.before_request
    def active_account():
        from flask_login import current_user, logout_user
        from flask import abort
        if not current_user.is_anonymous and not current_user.is_active:
            logout_user()
            abort(403)

    @flask_app.errorhandler(ValueError)
    def validation_error(error):
        from flask import render_template
        db.session.rollback()
        return render_template('error.html', message=str(error)), 400

    from sqlalchemy.exc import IntegrityError
    @flask_app.errorhandler(IntegrityError)
    def duplicate(error):
        from flask import render_template
        db.session.rollback()
        return render_template('error.html', message='Registro duplicado o relación inválida. Revise documento, código, usuario y correo.'), 400

    @flask_app.after_request
    def security_headers(response):
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['X-Frame-Options'] = 'SAMEORIGIN'
        response.headers['Referrer-Policy'] = 'no-referrer'
        if response.mimetype == 'text/html':
            response.headers['Cache-Control'] = 'no-store'
        return response

    return flask_app
