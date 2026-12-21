r"""Prueba opcional con Edge instalado; usa las cuentas ficticias locales sin imprimir claves.
Ejecutar: .venv\Scripts\python.exe -X utf8 tests/browser_smoke.py
Requiere requirements-dev.txt y servidor iniciado.
"""
from pathlib import Path
from urllib.parse import urlsplit
import json
import sqlite3
import sys
from PIL import Image
import zxingcpp
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from network_config import local_ipv4
OUTPUT = ROOT / 'instance' / 'verificacion'
OUTPUT.mkdir(parents=True, exist_ok=True)
credentials = {}
for line in (ROOT / 'instance' / 'credenciales.txt').read_text(encoding='utf-8').splitlines():
    if ' = ' in line:
        name, password = line.split(' = ', 1)
        credentials[name] = password
base = f'http://{local_ipv4()}:5000'
with sqlite3.connect(ROOT / 'instance' / 'serviciotecnico.db') as connection:
    sample = connection.execute("SELECT id, public_token FROM orders ORDER BY id LIMIT 1").fetchone()
    oid, token = sample if sample else (None, None)
    invoice_sample = connection.execute("SELECT order_id FROM invoices ORDER BY id LIMIT 1").fetchone()
    invoice_order = invoice_sample[0] if invoice_sample else None

with sync_playwright() as p:
    browser = p.chromium.launch(channel='msedge', headless=True)
    context = browser.new_context(viewport={'width':1440, 'height':1000})
    page = context.new_page()
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    external = []
    page.on('request', lambda request: external.append(request.url) if urlsplit(request.url).hostname not in (urlsplit(base).hostname,'127.0.0.1',None) else None)
    page.goto(base + '/login')
    page.locator('[name=username]').fill('Admin')
    page.locator('[name=password]').fill(credentials['Admin'])
    page.locator('button[type=submit]').click()
    page.wait_for_url(base + '/')
    assert page.get_by_text('El taller, en un solo lugar').is_visible()
    page.screenshot(path=str(OUTPUT/'dashboard.png'), full_page=True)
    routes = ['/', '/clientes/', '/equipos/', '/ordenes/', '/taller/', '/facturas/']
    routes += ['/gestion/'+s for s in ('clientes','equipos','ordenes','repuestos','usuarios')]
    routes += ['/administracion','/recepcion','/tecnico','/administracion/usuarios']
    if oid:
        routes += [f'/ordenes/{oid}', f'/ordenes/{oid}/qr']
    if invoice_order:
        routes += [f'/ordenes/{invoice_order}/factura']
    checked = set()
    for route in routes:
        response = page.goto(base+route)
        assert response.status == 200, (route,response.status)
        for link in page.locator('a[href]').evaluate_all('(links)=>links.map(a=>a.href)'):
            if link.startswith(base) and link not in checked:
                result=context.request.get(link)
                assert result.status==200, (link,result.status)
                checked.add(link)
    if oid:
        page.goto(base+f'/ordenes/{oid}/qr')
        page.locator('img').screenshot(path=str(OUTPUT/'qr.png'))
        decoded=zxingcpp.read_barcode(Image.open(OUTPUT/'qr.png'))
        assert decoded is not None
        assert decoded.text==base+'/consulta/'+token
        page.pdf(path=str(OUTPUT/'qr-imprimible.pdf'),format='A4')
        mobile=browser.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
        public=mobile.new_page()
        assert public.goto(decoded.text).status==200
        assert public.evaluate('document.documentElement.scrollWidth<=window.innerWidth')
        public.screenshot(path=str(OUTPUT/'consulta-movil.png'),full_page=True)
        for value in ('DEMO-000','@example.invalid','Nota interna','Persona Ficticia'):
            assert value not in public.content()
    if invoice_order:
        page.goto(base+f'/ordenes/{invoice_order}/factura')
        page.pdf(path=str(OUTPUT/'borrador-interno.pdf'),format='A4')
    assert not errors, errors
    assert not external, external
    for role_user in [name for name in ('demo_comercial', 'demo_tecnico1') if name in credentials]:
        role_context = browser.new_context()
        role_page = role_context.new_page()
        role_page.goto(base+'/login')
        role_page.locator('[name=username]').fill(role_user)
        role_page.locator('[name=password]').fill(credentials[role_user])
        role_page.locator('button[type=submit]').click()
        role_page.wait_for_url(base+('/recepcion' if role_user=='demo_comercial' else '/tecnico'))
        role_routes = ['/', '/clientes/', '/equipos/', '/ordenes/', '/taller/']
        if oid:
            role_routes += [f'/ordenes/{oid}']
        for route in role_routes:
            assert role_page.goto(base+route).status == 200
            for link in role_page.locator('a[href]').evaluate_all('(links)=>links.map(a=>a.href)'):
                if link.startswith(base):
                    assert role_context.request.get(link).status == 200, (role_user,link)
        role_context.close()
    auth_mobile = browser.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,storage_state=context.storage_state())
    auth_page=auth_mobile.new_page()
    auth_page.goto(base+'/')
    assert auth_page.evaluate('document.documentElement.scrollWidth<=window.innerWidth')
    auth_page.locator('#sidebarToggleBtn').click()
    assert 'show' in auth_page.locator('#sidebar').get_attribute('class')
    auth_mobile.close()
    browser.close()
    report={'paginas_principales_admin':len(routes),'enlaces_admin_verificados':len(checked),'roles_adicionales_comprobados':[name for name in ('demo_comercial','demo_tecnico1') if name in credentials],'qr_decodificado':bool(oid),'consulta_movil':bool(oid),'dashboard_movil':True,'pdf_qr':bool(oid),'pdf_borrador':bool(invoice_order),'errores_javascript':errors,'solicitudes_externas':external}
    (OUTPUT/'navegador.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2))
