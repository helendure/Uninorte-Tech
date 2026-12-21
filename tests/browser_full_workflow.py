"""Recorrido completo con Edge y SQLite temporal, sin alterar la base de exposición."""
from pathlib import Path
import json
import os
import secrets
import sys
import tempfile
import threading

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from playwright.sync_api import sync_playwright
from waitress import create_server
from app import create_app
from app.config import Config
from app.models import User, Part, Order, Client, Equipment
from demo_data import seed


def main():
    password = secrets.token_urlsafe(24)
    with tempfile.TemporaryDirectory(prefix='uninorte-navegador-') as temporary:
        class BrowserConfig(Config):
            SECRET_KEY = secrets.token_urlsafe(48)
            SQLALCHEMY_DATABASE_URI = 'sqlite:///' + (Path(temporary) / 'workflow.db').as_posix()
            PUBLIC_BASE_URL = 'http://127.0.0.1'

        app = create_app(BrowserConfig)
        previous = os.environ.get('DEMO_ADMIN_PASSWORD')
        os.environ['DEMO_ADMIN_PASSWORD'] = password
        try:
            with app.app_context():
                seed()
                technician_id = User.query.filter_by(username='demo_tecnico1').one().id
                part_id = Part.query.filter_by(code='DEMO-REP-1').one().id
        finally:
            if previous is None:
                os.environ.pop('DEMO_ADMIN_PASSWORD', None)
            else:
                os.environ['DEMO_ADMIN_PASSWORD'] = previous

        server = create_server(app, host='127.0.0.1', port=0, threads=4)
        base = f'http://127.0.0.1:{server.effective_port}'
        app.config['PUBLIC_BASE_URL'] = base
        thread = threading.Thread(target=server.run, daemon=True)
        thread.start()
        try:
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(channel='msedge', headless=True)
                page = browser.new_page()
                errors = []
                page.on('pageerror', lambda error: errors.append(str(error)))

                def submit(form):
                    with page.expect_navigation() as navigation:
                        form.locator('button[type=submit], button:not([type])').first.click()
                    assert navigation.value.status == 200, page.locator('body').inner_text()

                def state(value):
                    form = page.locator('form[action$="/editar"]')
                    form.locator('[name=current_status]').select_option(value)
                    form.locator('[name=observation]').fill('Avance del recorrido de presentación')
                    submit(form)

                page.goto(base+'/login')
                page.locator('[name=username]').fill('demo_admin')
                page.locator('[name=password]').fill(password)
                submit(page.locator('#loginForm'))
                page.goto(base+'/administracion/usuarios?rol=TECNICO')
                person_password=secrets.token_urlsafe(20)
                for key, value in {'username':'persona_taller','email':'persona.taller@example.invalid','first_name':'Persona','last_name':'Taller','password':person_password}.items():
                    page.locator(f'[name={key}]').fill(value)
                submit(page.locator('main form').first)
                with app.app_context():
                    person=User.query.filter_by(username='persona_taller').one()
                    assert person.role.name=='TECNICO'
                    technician_id=person.id
                technician_context=browser.new_context()
                technician_page=technician_context.new_page()
                technician_page.goto(base+'/login')
                technician_page.locator('[name=username]').fill('persona_taller')
                technician_page.locator('[name=password]').fill(person_password)
                technician_page.locator('button[type=submit]').click()
                technician_page.wait_for_url(base+'/tecnico')
                assert technician_context.request.get(base+'/administracion/usuarios').status==403
                technician_context.close()
                page.goto(base+'/gestion/clientes')
                for key, value in {'document_number':'4400001','first_name':'Persona','last_name':'Exposición','phone':'000000000','email':'exposicion@example.invalid'}.items():
                    page.locator(f'[name={key}]').fill(value)
                submit(page.locator('main form'))
                assert page.url==base+'/gestion/clientes'
                assert page.locator('[name=document_number]').input_value()==''
                assert page.locator('[name=first_name]').input_value()==''
                with app.app_context():
                    client_id=str(Client.query.filter_by(document_number='4400001').one().id)

                page.goto(base+'/gestion/equipos')
                page.locator('[name=client_id]').select_option(client_id)
                for key, value in {'equipment_type':'Notebook','brand':'Demo','model':'Exposición','serial_number':'EXPO-EQ-NAVEGADOR','physical_condition':'Marcas leves','accessories':'Cargador'}.items():
                    page.locator(f'[name={key}]').fill(value)
                submit(page.locator('main form'))
                assert page.url==base+'/gestion/equipos'
                assert page.locator('[name=serial_number]').input_value()==''
                assert page.locator('[name=client_id]').input_value()==''
                with app.app_context():
                    equipment_id=str(Equipment.query.filter_by(serial_number='EXPO-EQ-NAVEGADOR').one().id)

                page.goto(base+'/gestion/ordenes')
                page.locator('[name=client_id]').select_option(client_id)
                page.locator('[name=equipment_id]').select_option(equipment_id)
                page.locator('[name=assigned_tech_id]').select_option(str(technician_id))
                page.locator('[name=reported_failure]').fill('No inicia el sistema operativo')
                page.locator('[name=priority]').select_option('NORMAL')
                submit(page.locator('main form'))
                detail_url = page.url
                oid = int(detail_url.rsplit('/',1)[1])
                state('EN_DIAGNOSTICO')
                diagnostic = page.locator('form[action$="/diagnostico"]')
                diagnostic.locator('[name=findings]').fill('El SSD presenta fallas de lectura')
                diagnostic.locator('[name=proposed_solution]').fill('Reemplazar SSD e instalar el sistema')
                submit(diagnostic)

                labor = page.locator('form:has(input[name=action][value=labor])')
                labor.locator('[name=description]').fill('Instalación y configuración')
                labor.locator('[name=price]').fill('150000')
                submit(labor)
                row=page.get_by_role('row').filter(has_text='Instalación y configuración')
                row.locator('summary').click()
                correction=row.locator('form:has(input[name=action][value=edit_labor])')
                correction.locator('[name=price]').fill('150000')
                submit(correction)
                labor=page.locator('form:has(input[name=action][value=labor])')
                labor.locator('[name=description]').fill('Concepto duplicado de prueba')
                labor.locator('[name=price]').fill('500000')
                submit(labor)
                duplicate=page.get_by_role('row').filter(has_text='Concepto duplicado de prueba')
                page.once('dialog', lambda dialog: dialog.accept())
                submit(duplicate.locator('form:has(input[name=action][value=delete_labor])'))
                assert page.get_by_role('row').filter(has_text='Concepto duplicado de prueba').count()==0
                part = page.locator('form:has(input[name=action][value=part])')
                part.locator('[name=part_id]').select_option(str(part_id))
                part.locator('[name=quantity]').fill('1')
                submit(part)
                state('PENDIENTE_APROBACION')
                decision = page.locator('form:has(input[name=action][value=decision])')
                decision.locator('[name=status]').select_option('APROBADO')
                submit(decision)
                payment_form=page.locator('form[action$="/pagos"]')
                payment_form.locator('[name=amount]').fill('112500')
                payment_form.locator('[name=method]').select_option('EFECTIVO')
                payment_form.locator('[name=reference]').fill('SENA-DEMO')
                submit(payment_form)
                assert '112.500' in page.locator('#orderPayments').inner_text()
                state('EN_REPARACION')
                submit(page.locator('form[action$="/consumir"]'))
                state('EN_CONTROL_CALIDAD')
                quality = page.locator('form[action$="/calidad"]')
                quality.locator('[name=tests_performed]').fill('Arranque, reinicio, lectura y estabilidad')
                quality.locator('[name=is_approved]').select_option('SI')
                submit(quality)
                state('LISTO_ENTREGA')
                tracking_url = page.locator('a', has_text='Abrir consulta pública').get_attribute('href')
                public = browser.new_context().new_page()
                assert public.goto(tracking_url).status == 200
                assert 'Listo para Entrega' in public.locator('body').inner_text()

                page.goto(detail_url+'/factura')
                submit(page.locator('main form'))
                assert '225.000' in page.locator('h3').inner_text()
                assert page.locator('#printInvoice').is_enabled()
                page.locator('[name=notes]').fill('Documento de demostración sin validez fiscal')
                assert page.locator('#printInvoice').is_disabled()
                submit(page.locator('main form'))
                assert page.locator('#printInvoice').is_enabled()
                artifacts=ROOT/'instance'/'verificacion'
                artifacts.mkdir(parents=True,exist_ok=True)
                page.locator('#invoiceDocument').screenshot(path=str(artifacts/'factura-demostracion.png'))
                page.pdf(path=str(artifacts/'factura-demostracion.pdf'),format='A4',print_background=True)
                page.set_viewport_size({'width':390,'height':844})
                assert page.evaluate('document.documentElement.scrollWidth<=window.innerWidth')
                page.set_viewport_size({'width':1280,'height':720})
                page.goto(detail_url)
                delivery = page.locator('form[action$="/entrega"]')
                delivery.locator('[name=receiver_name]').fill('Persona Exposición')
                delivery.locator('[name=receiver_document]').fill('RETIRO-4400001')
                submit(delivery)
                public.reload()
                assert 'Entregado al Cliente' in public.locator('body').inner_text()
                with app.app_context():
                    order = Order.query.filter_by(id=oid).one()
                    assert order.current_status == 'ENTREGADO'
                    assert order.invoice.total == 225000
                    assert order.budget.total_amount == 225000
                    assert order.delivery and order.quality_control.is_approved
                    assert Part.query.filter_by(id=part_id).one().stock_quantity == 9
                page.goto(base+'/proveedores')
                supplier_form = page.locator('main form[method=post]')
                supplier_form.locator('[name=name]').fill('Distribuidora Central')
                supplier_form.locator('[name=document_number]').fill('800123451')
                supplier_form.locator('[name=phone]').fill('021123456')
                submit(supplier_form)
                assert 'Distribuidora Central' in page.locator('table').inner_text()
                page.goto(base+f'/precios?part_id={part_id}')
                quote_form = page.locator('form:has(input[name=action][value=quote])')
                quote_form.locator('[name=supplier_id]').select_option(index=1)
                quote_form.locator('[name=unit_cost]').fill('80000')
                submit(quote_form)
                assert 'Menor costo vigente' in page.locator('main').inner_text()
                page.locator('summary',has_text='Definir venta').click()
                apply_form = page.locator('form:has(input[name=action][value=apply])')
                apply_form.locator('[name=sale_mode]').select_option('margin')
                apply_form.locator('[name=margin]').fill('20')
                submit(apply_form)
                with app.app_context():
                    assert Part.query.filter_by(id=part_id).one().selling_price == 100000
                    assert Order.query.filter_by(id=oid).one().budget.total_amount == 225000
                page.goto(base+f'/ordenes/{oid}/costos')
                cost_form = page.locator('main form')
                for input in cost_form.locator('input[name^=part_]').all():
                    input.fill('70000')
                for input in cost_form.locator('input[name^=labor_]').all():
                    input.fill('10000')
                cost_form.locator('[name=reason]').fill('Costo de compra y costo directo del trabajo')
                submit(cost_form)
                page.goto(base+'/reportes/margenes?estado=ENTREGADO')
                assert 'Margen bruto' in page.locator('main').inner_text()
                assert page.locator(f'a[href="/ordenes/{oid}"]').count() == 1
                page.screenshot(path=str(artifacts/'reporte-margenes.png'),full_page=True)
                page.goto(base+'/reportes/repuestos')
                assert '1' in page.locator('tbody').inner_text()
                page.screenshot(path=str(artifacts/'reporte-repuestos.png'),full_page=True)
                assert not errors, errors
                browser.close()
        finally:
            server.close()
            server.task_dispatcher.shutdown()
            thread.join(timeout=2)
            with app.app_context():
                from app.extensions import db
                db.session.remove()
                db.engine.dispose()
    report = {'flujo_completo_navegador':'APROBADO','cliente_equipo_orden':True,'diagnostico_presupuesto_aprobacion':True,'consumo_calidad_entrega':True,'borrador_total_gs':225000,'consulta_publica_actualizada':True,'proveedores_comparativa_margen':True,'reportes_costos_consumos':True,'base_operativa_modificada':False}
    output = ROOT/'instance'/'verificacion'/'flujo-completo.json'
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2))


if __name__ == '__main__':
    main()
