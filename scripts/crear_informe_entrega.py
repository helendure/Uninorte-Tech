from pathlib import Path
import base64
import html
import re
from playwright.sync_api import sync_playwright
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'documentacion'
REVIEW = ROOT / 'instance' / 'informe_entrega'
OUT.mkdir(exist_ok=True)
REVIEW.mkdir(exist_ok=True)


def p(text):
    return '<p>' + html.escape(text) + '</p>'


def h(text):
    return '<h2>' + html.escape(text) + '</h2>'


def table(headers, rows):
    return '<table><thead><tr>' + ''.join('<th>' + html.escape(x) + '</th>' for x in headers) + '</tr></thead><tbody>' + ''.join('<tr>' + ''.join('<td>' + html.escape(x) + '</td>' for x in row) + '</tr>' for row in rows) + '</tbody></table>'


def shot(name, caption, width='100%'):
    data = base64.b64encode((ROOT / 'instance/presentacion/capturas' / name).read_bytes()).decode()
    return f'<figure><img style="width:{width}" src="data:image/png;base64,{data}"><figcaption>{html.escape(caption)}</figcaption></figure>'


titles = ['Presentaci?n e introducci?n', 'Objetivos principales y secundarios', 'Alcance del proyecto: actualidad y futuro', 'Justificaci?n y visi?n del grupo', 'Lenguaje de programaci?n, base de datos y tecnolog?as', 'Primeras pantallas: gesti?n y recepci?n', 'Primeras pantallas: taller y seguimiento']
pages = []
pages.append('<div class="institution">UNIVERSIDAD DEL NORTE<br><span>Facultad de Ingeniería · Ingeniería Informática</span></div><div class="brand">UNINORTE<br>TECH</div><div class="subtitle">Sistema web de gestión y trazabilidad de órdenes de trabajo mediante códigos QR para servicios técnicos</div><div class="label">PRESENTACIÓN DEL PROYECTO</div>' + table(['Integrante', 'Función en el equipo'], [('Guillermo Martins', 'Líder de proyecto'), ('Gabriela Vasso', 'Análisis y documentación'), ('Helen Duré', 'Desarrollo Full Stack'), ('Mariza Valdez', 'UI/UX y QA')]) + '<div class="course"><p><b>Materia:</b> Proyectos informáticos</p><p><b>Profesora:</b> Ing. Cinthia Colmán</p><p><b>Semestre:</b> Décimo</p><p>Noviembre de 2026</p></div>')
pages.append('<h1>Índice de contenido</h1>' + ''.join(f'<div class="index"><span>{i}. {title}</span><b>{i+2}</b></div>' for i, title in enumerate(titles, 1)))

pages.append('<h1>1. Introducción y presentación</h1>' + p('UNINORTE TECH es una aplicación web que organiza la atención de un servicio técnico desde el ingreso del equipo hasta su entrega. El proyecto reúne en una orden de trabajo la información del cliente, el dispositivo recibido, la falla reportada y las actuaciones realizadas por el taller.') + p('La propuesta surge de la necesidad de mantener un seguimiento continuo de las reparaciones. Cuando los datos se distribuyen entre planillas, mensajes y anotaciones, resulta difícil identificar al responsable de una atención, conocer su avance o revisar qué trabajos e importes fueron autorizados.') + h('Descripción de la solución') + p('El sistema conecta las actividades de Recepción, Administración y Técnico. Permite registrar clientes y equipos, asignar órdenes, documentar diagnósticos, preparar presupuestos, registrar abonos y controlar materiales. El circuito incorpora una seña mínima del 50% antes de iniciar la reparación, control de calidad y constancia de entrega.') + p('Cada orden cuenta con un código QR que dirige a una consulta pública de estado. De esta manera, el cliente puede revisar el avance desde su teléfono sin recibir acceso a información privada del taller.') + h('Modalidad de funcionamiento') + p('La aplicación funciona en una computadora principal y puede utilizarse desde otros dispositivos conectados a la misma red local. Los usuarios internos ingresan con cuentas individuales y permisos según su función. El cliente no necesita una cuenta para consultar el seguimiento de su orden.'))


pages.append('<h1>2. Objetivos principales y secundarios</h1>' + h('Objetivo principal') + p('Desarrollar un sistema web que mejore la organización y el seguimiento de las órdenes de trabajo de un servicio técnico, desde la recepción del equipo hasta su entrega al cliente.') + h('Objetivos secundarios') + '<ol><li>Centralizar los datos de clientes y equipos y mantener su relación de propiedad.</li><li>Registrar órdenes con número único, prioridad, técnico responsable y fechas de atención.</li><li>Documentar el diagnóstico y los trabajos propuestos para cada reparación.</li><li>Preparar presupuestos y conservar la decisión comunicada por el cliente.</li><li>Registrar abonos y exigir una seña mínima del 50% antes de comenzar el trabajo.</li><li>Controlar existencias y registrar el consumo de repuestos sin duplicar descuentos.</li><li>Verificar el resultado de la reparación mediante un control de calidad.</li><li>Registrar la entrega e identificar al responsable y a quien retira el equipo.</li><li>Facilitar el seguimiento del cliente mediante un código QR.</li><li>Ofrecer indicadores y documentos internos para apoyar la gestión administrativa.</li></ol>' + h('Resultado esperado') + p('Disponer de una atención trazable, en la que cada etapa conserve información suficiente para continuar el trabajo y consultar sus antecedentes.'))

pages.append('<h1>4. Justificación y situación actual</h1>' + h('Por qué se desarrolla el proyecto') + p('Un servicio técnico necesita coordinar tareas administrativas y técnicas sobre un mismo equipo. El registro inicial, la evaluación, el presupuesto, los materiales y la entrega dependen unos de otros. Si esas actividades no comparten información, pueden aparecer demoras, errores de comunicación y dificultades para justificar lo realizado.') + p('El proyecto propone un punto de consulta común para el personal. La orden de trabajo permite reconocer la etapa actual, el responsable y el historial. Las reglas de avance ayudan a evitar que se inicie una reparación sin autorización y sin el pago inicial requerido.') + h('Actualidad según la visión del grupo') + p('El uso cotidiano de teléfonos y navegadores hace viable que un taller comparta información sin instalar una aplicación en cada dispositivo. Un enlace QR permite acercar el seguimiento al cliente, mientras el personal continúa trabajando sobre los mismos registros desde distintas computadoras.') + p('Para el grupo, la incorporación de tecnología tiene sentido cuando mejora una tarea concreta: localizar una atención, conocer su estado, verificar disponibilidad o revisar los abonos. Por ese motivo se priorizó el circuito de servicio completo y una interfaz organizada por funciones.') + h('Aporte de la propuesta') + p('La solución vincula el trabajo técnico con la autorización económica y el control de materiales. La consulta pública reduce la dependencia de comunicaciones manuales para informar el estado, sin revelar datos personales ni observaciones internas.'))

pages.append('<h1>5. Alcance actual y proyección</h1>' + h('Funcionalidades disponibles') + table(['Área', 'Alcance actual'], [('Usuarios', 'Ingreso, cuentas activas y permisos por perfil.'), ('Clientes y equipos', 'Registro, búsqueda, edición y consulta de relaciones.'), ('Órdenes', 'Asignación, prioridades, estados, fechas e historial.'), ('Diagnóstico y presupuesto', 'Hallazgos, solución, conceptos y decisión del cliente.'), ('Pagos', 'Registro manual de abonos y validación de seña mínima del 50%.'), ('Inventario', 'Catálogo, alertas, movimientos y consumo por reparación.'), ('Cierre', 'Control de calidad, entrega y documento interno imprimible.'), ('Seguimiento', 'Consulta pública mediante token y QR.'), ('Administración', 'Dashboard con indicadores obtenidos de SQLite.')]) + h('Límites de la versión actual') + p('La facturación es interna y no tiene validez fiscal. No se procesan pagos en línea ni se verifican transferencias automáticamente. El cliente comunica la aprobación a Recepción; no aprueba desde el QR. El saldo final debe revisarse antes de entregar, aunque todavía no existe un bloqueo automático por deuda pendiente.') + h('Proyección futura') + p('Se prevén notificaciones automáticas, aprobación autenticada del presupuesto, gestión de devoluciones, compras a proveedores y mayor control del cierre financiero. Una publicación en Internet requeriría HTTPS, infraestructura y una revisión de seguridad. La aplicación móvil nativa y la integración contable o tributaria quedan fuera del alcance actual.'))

pages.append('<h1>6. Tecnologías y base de datos</h1>' + table(['Tecnología', 'Aplicación en el proyecto'], [('Python', 'Lenguaje principal de la lógica del sistema.'), ('Flask', 'Recepción de solicitudes, rutas y organización de módulos.'), ('SQLAlchemy', 'Modelos, relaciones, consultas y transacciones.'), ('SQLite', 'Persistencia relacional en un archivo local.'), ('HTML y Jinja', 'Estructura y contenido de las pantallas.'), ('CSS y Bootstrap', 'Diseño visual, componentes y adaptación a dispositivos.'), ('JavaScript', 'Interacciones de interfaz y actualización de la consulta.'), ('Flask-Login y Flask-WTF', 'Sesiones de usuarios y protección de formularios.'), ('qrcode y Waitress', 'Generación del QR y ejecución del servidor en Windows.')]) + h('Organización del código') + p('app/models define las entidades y relaciones. app/modules contiene las rutas de cada área. app/services.py reúne permisos, validaciones y reglas de transición. app/templates y app/static contienen las pantallas y recursos visuales. run.py y red_local.py permiten iniciar la aplicación.') + h('Estructura de la base de datos') + p('La base se guarda en instance/serviciotecnico.db y contiene 17 tablas. La orden es el centro de las relaciones: vincula cliente, equipo y técnico con diagnóstico, presupuesto, historial, abonos, calidad, entrega y documento interno. Los repuestos se relacionan con los conceptos presupuestados y los movimientos de stock.') + p('Los datos permanecen después de reiniciar. Las claves foráneas y las validaciones del servidor controlan la coherencia de las relaciones. Los cálculos monetarios utilizan valores decimales y las contraseñas se almacenan mediante hash.'))

pages.append('<h1>7. Proceso de atención</h1>' + table(['Paso', 'Responsable', 'Actividad'], [('1', 'Recepción', 'Busca o registra al cliente, identifica el equipo y crea la orden.'), ('2', 'Recepción / Administración', 'Asigna un técnico y establece la prioridad y fecha estimada.'), ('3', 'Técnico', 'Revisa el equipo, registra el diagnóstico y propone la solución.'), ('4', 'Recepción', 'Prepara el presupuesto con repuestos y mano de obra.'), ('5', 'Cliente / Recepción', 'El cliente decide y Recepción registra la respuesta. Si rechaza, se cancela la orden.'), ('6', 'Recepción', 'Registra el pago inicial hasta cubrir al menos el 50% aprobado.'), ('7', 'Técnico', 'Inicia la reparación y confirma los repuestos utilizados.'), ('8', 'Técnico', 'Realiza el control de calidad y deja el equipo listo para entregar.'), ('9', 'Recepción', 'Revisa pagos y saldo y prepara el documento interno.'), ('10', 'Recepción', 'Registra a quien retira y finaliza la orden como entregada.')]) + h('Reglas que sostienen el circuito') + p('El equipo seleccionado debe pertenecer al cliente de la orden. El trabajo técnico corresponde al usuario asignado. La reparación exige presupuesto aprobado y seña suficiente. El consumo verifica stock y no puede descontar dos veces el mismo concepto. La entrega requiere que el equipo esté listo y que se complete la constancia de retiro.') + p('El historial registra los cambios de estado y las observaciones. El QR permite al cliente seguir las etapas públicas del proceso desde el ingreso hasta la entrega.'))

pages.append('<h1>8. Primeras pantallas: gestión y recepción</h1>' + h('Panel de Administración') + p('Resume clientes, equipos, órdenes y distribución de estados. Los indicadores se obtienen de los registros guardados.') + shot('dashboard.png', 'Figura 1. Dashboard de Administración.', '70%') + h('Espacio de Recepción') + p('Reúne las tareas comerciales y las órdenes pendientes de atención, aprobación o entrega.') + shot('recepcion.png', 'Figura 2. Módulo de Recepción.', '70%'))

pages.append('<h1>7. Primeras pantallas: taller y seguimiento</h1>' + h('Trabajo del Técnico') + p('El espacio técnico concentra las órdenes asignadas y permite continuar con diagnóstico, reparación y calidad.') + shot('taller.png', 'Figura 3. Espacio de trabajo técnico.', '70%') + '<div class="tracking"><div><h2>Consulta del cliente</h2>' + p('El cliente escanea el código QR y accede al estado del equipo sin iniciar sesión. La vista se adapta al teléfono y muestra únicamente la información pública de la orden.') + p('No incluye documento, teléfono, dirección, diagnóstico interno, presupuesto ni pagos. La consulta se actualiza periódicamente para reflejar los cambios registrados por el taller.') + '</div>' + shot('movil.png', 'Figura 4. Seguimiento público.', '100%') + '</div>')


titles = ['Presentación e introducción', 'Objetivos principales y secundarios', 'Alcance del proyecto: actualidad y futuro', 'Justificación y visión del grupo', 'Lenguaje de programación, base de datos y tecnologías', 'Primeras pantallas: gestión y recepción', 'Primeras pantallas: taller y seguimiento']
pages = [content for content in pages if not content.startswith('<h1>7. Proceso')]
pages[4], pages[5] = pages[5], pages[4]
pages[1] = '<h1>Índice de contenido</h1>' + ''.join(f'<div class="index"><span>{i}. {title}</span><b>{i+2}</b></div>' for i, title in enumerate(titles, 1))
for i, title in enumerate(titles, 1):
    pages[i+1] = re.sub(r'<h1>.*?</h1>', f'<h1>{i}. {title}</h1>', pages[i+1], count=1)

css = '''
@page {size:A4; margin:20mm 22mm}
*{box-sizing:border-box} body{margin:0;color:#243247;font:11pt/1.3 Calibri,Arial,sans-serif}
.sheet{height:256mm;position:relative;break-after:page;padding:10mm 0 9mm}.sheet:last-child{break-after:auto}
header{position:absolute;top:0;color:#607087;font-size:8pt;letter-spacing:.4pt}footer{position:absolute;bottom:0;right:0;font-size:9pt;color:#607087}
h1{font-size:22pt;color:#172b4d;line-height:1.15;margin:0 0 16pt}h2{font-size:13pt;color:#087f8c;margin:14pt 0 7pt}p{margin:0 0 9pt}
table{width:100%;border-collapse:collapse;margin:10pt 0;font-size:10pt;line-height:1.22}th{background:#172b4d;color:white;text-align:left}td,th{padding:8pt;vertical-align:top;border-bottom:1px solid #d9e2ea}tr:nth-child(even) td{background:#f1f5f8}
li{margin-bottom:10pt}ol{padding-left:20pt}
.cover{padding-top:4mm}.institution{font-size:18pt;color:#172b4d;font-weight:bold}.institution span{font-size:11pt;font-weight:normal;color:#607087}
.brand{font-size:46pt;font-weight:700;color:#172b4d;line-height:1.04;margin:20mm 0 7mm}.subtitle{font-size:17pt;line-height:1.3;color:#344960;max-width:95%}.label{color:#087f8c;font-weight:bold;letter-spacing:1pt;font-size:10pt;margin:10mm 0 6mm}.course{margin-top:10mm}.course p{margin-bottom:5pt}
.index{display:flex;justify-content:space-between;border-bottom:1px dotted #b9c6d3;padding:12pt 0;gap:12pt}
figure{margin:8pt 0 12pt;text-align:center}img{max-width:100%;height:auto;border:1px solid #e0e6ee}figcaption{font-size:9pt;color:#607087;text-align:left;margin-top:5pt}
.tracking{display:grid;grid-template-columns:1fr 43mm;gap:10mm;margin-top:5mm}.tracking figure{margin-top:0}
'''
sections = []
for i, content in enumerate(pages, 1):
    header = '' if i == 1 else '<header>UNINORTE TECH / PROYECTOS INFORMÁTICOS</header>'
    footer = '' if i == 1 else f'<footer>{i}</footer>'
    sections.append(f'<section class="sheet {"cover" if i==1 else ""}">{header}<main>{content}</main>{footer}</section>')
source = REVIEW / 'informe_entrega.html'
source.write_text('<!doctype html><html lang="es"><meta charset="utf-8"><title>UNINORTE TECH — Presentación del proyecto</title><style>' + css + '</style>' + ''.join(sections) + '</html>', encoding='utf-8')
target = OUT / 'UNINORTE_TECH_Informe_Entrega.pdf'
with sync_playwright() as pw:
    browser = pw.chromium.launch(channel='msedge', headless=True)
    page = browser.new_page(viewport={'width':627,'height':1100})
    page.goto(source.as_uri())
    page.evaluate('document.fonts.ready')
    measures = page.locator('.sheet').evaluate_all('items=>items.map((x,i)=>({page:i+1,content:x.querySelector("main").getBoundingClientRect().height, available:x.clientHeight-74}))')
    for item in measures:
        if item['content'] > item['available']:
            raise RuntimeError(f'Contenido fuera de página: {item}')
    page.pdf(path=str(target), print_background=True, prefer_css_page_size=True)
    for n in [1,8,9]:
        page.locator('.sheet').nth(n-1).screenshot(path=str(REVIEW / f'pagina_{n}.png'))
    browser.close()
reader = PdfReader(target)
assert len(reader.pages) == len(pages)
assert all(len(page.extract_text() or '') > 100 for page in reader.pages)
print(f'{target}: {len(reader.pages)} páginas verificadas.')
