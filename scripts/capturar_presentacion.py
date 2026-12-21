from pathlib import Path
import json
import sqlite3
import urllib.request
import sys
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from network_config import local_ipv4
ASSETS=ROOT/'instance'/'presentacion'/'capturas'


def main():
    ASSETS.mkdir(parents=True,exist_ok=True)
    credentials={}
    for line in (ROOT/'instance'/'credenciales.txt').read_text(encoding='utf-8').splitlines():
        if ' = ' in line:
            name,password=line.split(' = ',1)
            credentials[name]=password
    base=f'http://{local_ipv4()}:5000'
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        assert opener.open(base+'/login',timeout=5).status==200
    except Exception:
        base='http://127.0.0.1:5000'
    with sqlite3.connect(ROOT/'instance'/'serviciotecnico.db') as db:
        metrics={name:db.execute('SELECT COUNT(*) FROM '+table).fetchone()[0]
                 for name,table in [('clientes','clients'),('equipos','equipment'),('repuestos','parts'),('ordenes','orders')]}
        cases=[dict(zip(['id','number','status','token'],row)) for row in db.execute('SELECT id,order_number,current_status,public_token FROM orders ORDER BY id')]
    with sync_playwright() as p:
        browser=p.chromium.launch(channel='msedge',headless=True)
        context=browser.new_context(viewport={'width':1440,'height':1000},device_scale_factor=1.5)
        page=context.new_page()
        page.goto(base+'/login')
        page.locator('[name=username]').fill('Admin')
        page.locator('[name=password]').fill(credentials['Admin'])
        page.locator('button[type=submit]').click()
        page.wait_for_url(base+'/')
        page.locator('.alert').evaluate_all('(els)=>els.forEach(e=>e.remove())')

        def crop(name,selector='main',height=720):
            page.evaluate('window.scrollTo(0,0)')
            box=page.locator(selector).first.bounding_box()
            page.screenshot(path=str(ASSETS/(name+'.png')),clip={'x':box['x'],'y':box['y'],
                'width':box['width'],'height':min(height,box['height'])})

        crop('dashboard',height=790)
        page.goto(base+'/recepcion')
        crop('recepcion',height=780)
        page.goto(base+'/tecnico')
        crop('taller',height=780)
        page.goto(base+'/ordenes/1')
        for name,heading in [('diagnostico','Diagnóstico'),('calidad','Control de calidad'),('presupuesto','Presupuesto')]:
            page.locator('section.card-stat').filter(has=page.get_by_role('heading',name=heading,exact=True)).screenshot(path=str(ASSETS/(name+'.png')))
        page.goto(base+'/ordenes/6')
        page.locator('#orderPayments').screenshot(path=str(ASSETS/'sena.png'))
        page.goto(base+'/taller/')
        crop('inventario',height=740)
        for name,route in [('proveedores','/proveedores'),('comparativa','/precios'),('consumos','/reportes/repuestos'),('margenes','/reportes/margenes')]:
            page.goto(base+route)
            crop(name,height=740)
        page.goto(base+'/ordenes/1/factura')
        page.locator('#invoiceDocument').screenshot(path=str(ASSETS/'factura.png'))
        page.goto(base+'/ordenes/1/qr')
        page.locator('img').screenshot(path=str(ASSETS/'qr.png'))
        mobile=browser.new_context(viewport={'width':390,'height':844},device_scale_factor=2,is_mobile=True,has_touch=True)
        public=mobile.new_page()
        public.goto(base+'/consulta/'+cases[0]['token'])
        public.screenshot(path=str(ASSETS/'movil.png'),full_page=False)
        assert public.locator('h1').inner_text()==cases[0]['number']
        browser.close()
    metadata={'base':base,'metrics':metrics,'cases':[{k:v for k,v in case.items() if k!='token'} for case in cases]}
    (ROOT/'instance'/'presentacion'/'datos.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2),encoding='utf-8')
    print('Capturas actuales:',len(list(ASSETS.glob('*.png'))))
    print('Indicadores:',metrics)
    print('Sin modificaciones a los registros.')


if __name__=='__main__':
    main()
