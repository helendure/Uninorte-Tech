from pathlib import Path
from pptx import Presentation
from pptx.util import Inches

ROOT = Path(__file__).resolve().parents[1]
namespace = {'__file__':str(ROOT/'scripts'/'crear_presentacion.py')}
source = (ROOT/'scripts'/'crear_presentacion.py').read_text(encoding='utf-8')
exec(source.split("\nslide=base('01 / El problema'")[0], namespace)
prs, base, text, box, pic, note = [namespace[k] for k in ('prs','base','text','box','pic','note')]
NAVY, BLUE, TEAL, WHITE, LINE, MUTED, INK = [namespace[k] for k in ('NAVY','BLUE','TEAL','WHITE','LINE','MUTED','INK')]
for shape in prs.slides[0].shapes:
    if shape.has_text_frame and shape.text == 'Helen Dure':
        shape.text_frame.paragraphs[0].runs[0].text = 'Helen Duré'
text(prs.slides[0],'DEFENSA FINAL · 21 DIC 2026',.66,7.10,7,.20,10,'A9BDD1')
namespace['SPEAKERS'][0]=(1,'Guillermo Martins',20,'Presentamos UNINORTE TECH, un prototipo web que organiza el servicio técnico y permite seguir cada orden por QR. Integramos recepción, diagnóstico, autorización económica, reparación y entrega. El equipo está formado por Guillermo Martins, Gabriela Vasso, Helen Duré y Mariza Valdez.')
prs.slides[0].notes_slide.notes_text_frame.text=namespace['SPEAKERS'][0][3]


def cards(slide, values):
    for i,(title,body) in enumerate(values):
        x=.65+i*4.15
        box(slide,x,2.40,3.88,2.80,WHITE,LINE)
        text(slide,title,x+.25,2.78,3.38,.6,23,TEAL,True)
        text(slide,body,x+.25,3.65,3.38,1.15,18,INK)


s=base('01 / Problema y objetivo','Una reparación necesita continuidad.','Objetivo: centralizar cada atención y conservar sus antecedentes.')
cards(s,[('Información dispersa','Equipos, mensajes y trabajos\nen registros separados.'),('Responsabilidades','Necesidad de conocer quién\natiende y qué falta realizar.'),('Seguimiento','Un estado consultable\npara el taller y el cliente.')])
note(s,'Guillermo Martins',30,'El problema es la dispersión de información entre personas y registros. Nuestro objetivo es reunirla en una orden para conocer el responsable y la etapa, y conservar la relación con materiales y pagos. Los beneficios en tiempos se consideran esperados porque no realizamos una medición de campo.')

s=base('02 / Proceso','Del ingreso a la entrega.','Cada etapa habilita la siguiente con condiciones verificadas.')
for i,(title,body) in enumerate([('Recepción','Cliente · equipo · OT'),('Diagnóstico','Hallazgos · solución'),('Presupuesto','Decisión del cliente'),('Seña','Mínimo 50%'),('Reparación','Trabajo · consumos'),('Cierre','Calidad · entrega')]):
    x=.65+(i%3)*4.15;y=2.2+(i//3)*2.10
    box(s,x,y,3.88,1.70,WHITE,LINE);text(s,title,x+.25,y+.25,3.38,.5,25,TEAL,True);text(s,body,x+.25,y+.95,3.38,.4,18,INK)
note(s,'Gabriela Vasso',35,'Definimos el circuito por responsabilidades y condiciones. El cliente decide sobre el presupuesto; Recepción registra esa respuesta. Se exige seña antes de reparar. El técnico documenta consumos y calidad, y Recepción identifica a quien retira. Si el cliente rechaza, se conserva el antecedente y se cancela la orden.')

s=base('03 / Perfiles','Tres accesos internos.','Permisos comprobados en el servidor.')
cards(s,[('Administración','Usuarios y supervisión.\nAcceso completo.'),('Recepción / Comercial','Clientes, órdenes, presupuesto,\ncobros y entrega.'),('Técnico','Órdenes asignadas, diagnóstico,\nreparación y calidad.')])
text(s,'El cliente utiliza una consulta pública por token, sin cuenta interna.',.75,5.80,11.8,.6,21,BLUE)
note(s,'Gabriela Vasso',30,'El análisis inicial diferenciaba más funciones, pero en este prototipo Recepción y Venta se agrupan en Comercial. La gestión de proveedores se habilita a Administración y Comercial, y el inventario a Administración y Técnico. No existe aún un módulo independiente de órdenes de compra.')

s=base('04 / Arquitectura','Una aplicación web en la red local.','Un servidor; varios navegadores sobre la misma base.')
cards(s,[('Interfaz','HTML · Jinja · Bootstrap\nRecursos locales'),('Aplicación','Python · Flask · Waitress\nReglas y transacciones'),('Persistencia','SQLAlchemy · SQLite\nDatos entre reinicios')])
note(s,'Helen Duré',35,'El navegador envía formularios a Flask. La ruta valida permisos y datos, aplica reglas y confirma los cambios mediante SQLAlchemy. SQLite permanece en el equipo principal. Las otras computadoras usan el navegador y no necesitan copiar la base. Los modelos, rutas, servicios y plantillas están organizados en carpetas separadas.')

s=base('05 / Datos','La orden conecta las entidades.','20 tablas para atención, inventario y administración.')
s.shapes.add_picture(str(ROOT/'instance'/'entrega_final'/'modelo_datos.png'),Inches(3.1),Inches(2.05),width=Inches(7.1),height=Inches(4.75))
note(s,'Helen Duré',30,'La orden relaciona cliente, equipo y técnico con diagnóstico, presupuesto, abonos e historial. El cierre se vincula a calidad, entrega y documento. Los repuestos tienen movimientos y cotizaciones. Las claves y restricciones mantienen las relaciones, y la aplicación verifica además que el equipo corresponda al cliente.')

s=base('06 / Recepción','El ingreso deja una orden identificable.','Propietario, equipo, falla, prioridad y técnico.')
pic(s,'recepcion',.75,2.15,11.8,4.65)
note(s,'Helen Duré',30,'Recepción busca o registra al cliente, identifica el equipo y crea la orden. Se conservan condición física y accesorios. La orden recibe número único y token de seguimiento. Los documentos se ingresan solo con números y se evita duplicar clientes o asociar un equipo de otro propietario.')

s=base('07 / Trabajo técnico','Diagnosticar antes de presupuestar.','Responsable asignado, hallazgos y solución propuesta.')
pic(s,'diagnostico',.8,2.35,11.7,3.55)
text(s,'El historial conserva actuaciones; los estados ordenan el avance.',.8,6.15,11.5,.4,20,BLUE)
note(s,'Helen Duré',30,'El técnico interviene en una orden asignada. Registra hallazgos y solución y documenta el trabajo posterior en el historial. La calidad tiene su verificación específica. Volver a reparación invalida la aprobación de calidad anterior para exigir una nueva revisión.')

s=base('08 / Autorización económica','Presupuesto aprobado + seña del 50%.','Ejemplo de cálculo; el registro de cobros es manual.')
for i,(label,value) in enumerate([('Presupuesto','Gs. 400.000'),('Seña mínima','Gs. 200.000'),('Saldo restante','Gs. 200.000')]):
    x=.7+i*4.15;box(s,x,2.65,3.85,2.15,WHITE,LINE);text(s,label,x+.25,3.0,3.35,.4,21,MUTED);text(s,value,x+.25,3.85,3.35,.6,29,TEAL,True)
text(s,'Sin aprobación y seña suficiente no se habilita la reparación.',.8,5.55,11.8,.7,24,BLUE,True)
note(s,'Helen Duré',40,'La decisión se obtiene del cliente y Recepción la registra. El ejemplo de 400 mil requiere al menos 200 mil de seña. El sistema suma abonos y evita duplicar el mismo envío. No confirma transferencias ni procesa tarjetas. El saldo final debe revisarse antes de entregar; el bloqueo automático corresponde a la seña previa.')

s=base('09 / Proveedores','Comparar antes de fijar el precio.','Listado, cotizaciones y actualización del catálogo.')
pic(s,'proveedores',.75,2.1,11.8,4.65)
note(s,'Gabriela Vasso',35,'La revisión docente pidió proveedores y comparación de precios. Ahora se registra cada proveedor y sus ofertas por repuesto, con fecha y vigencia. Se destaca el menor costo vigente. Aplicar una oferta cambia costo y venta del catálogo y registra el responsable, conservando los presupuestos anteriores. Los datos iniciales son ficticios.')

s=base('10 / Margen','Cuánto queda antes de gastos generales.','Ejemplo: margen bruto estimado; no representa ganancia neta.')
cards(s,[('Venta','Gs. 100.000'),('Costo directo','Gs. 80.000'),('Margen bruto','Gs. 20.000 · 20%')])
text(s,'Venta con margen objetivo = costo ÷ (1 − margen / 100)',.75,5.65,11.9,.65,23,BLUE,True)
note(s,'Helen Duré',35,'El margen se obtiene restando costos directos al presupuesto y dividiendo la diferencia por el total para el porcentaje. En este ejemplo quedan 20 mil sobre una venta de 100 mil. No se incluyen alquiler ni impuestos. Los costos faltantes se señalan y se excluyen de los totales completos; no se inventan costos históricos.')

s=base('11 / Materiales','Medir lo efectivamente utilizado.','El ranking se basa en consumos de reparación.')
pic(s,'consumos',.75,2.10,11.8,4.65)
note(s,'Mariza Valdez',30,'El reporte cuenta unidades que salieron para reparación y cuántas órdenes las utilizaron. No cuenta materiales solo presupuestados, entradas iniciales ni ajustes. La verificación también comprueba disponibilidad y evita que confirmar dos veces descuente de nuevo. Los filtros utilizan la fecha local del movimiento.')

s=base('12 / QR y entrega','El cliente consulta; el taller registra.','Separación entre la vista pública y la información interna.')
pic(s,'movil',.9,2.15,3.4,4.55)
text(s,'Público',5.0,2.55,6.8,.5,29,TEAL,True);text(s,'Orden · equipo · estado · fechas\nHistorial público de cambios',5.0,3.35,6.8,1.2,23,INK)
text(s,'Privado',5.0,5.05,6.8,.5,29,BLUE,True);text(s,'Contacto · diagnóstico · pagos\nObservaciones y responsables internos',5.0,5.85,6.8,.85,20,INK)
note(s,'Mariza Valdez',35,'El QR abre un enlace único desde el teléfono dentro de la misma red. La pantalla pública no expone contacto ni información económica. El equipo queda listo después de aprobar calidad y la entrega registra al receptor. El documento es interno y sin validez fiscal. Si cambia la IP hay que regenerar el QR.')

s=base('13 / Evaluación','Verificación técnica y devolución docente.','Evidencias disponibles y límites de la evaluación.')
cards(s,[('62 pruebas','Permisos, importes, stock,\nórdenes y persistencia.'),('Navegador','Recorrido completo, QR,\nproveedores y reportes.'),('Conformidad','Observaciones docentes.\nEncuesta aún no aplicada.')])
note(s,'Mariza Valdez',35,'La ejecución actual aprobó 62 pruebas y el recorrido de navegador con SQLite temporal. No se modificó la base de exposición. Tenemos la devolución docente, pero no una encuesta sistemática de usuarios ni porcentajes de satisfacción. Dejamos una ficha para recoger esa evidencia. Tampoco declaramos prueba de carga o auditoría de seguridad.')

s=base('14 / Alcance y continuidad','Un prototipo operativo con pasos siguientes.','La documentación distingue lo implementado de las mejoras previstas.')
cards(s,[('Disponible','Circuito completo, proveedores,\nprecios y consulta QR.'),('Límites','Sin pagos en línea, DNIT\nni aprobación remota.'),('Postproyecto','Saldo al entregar, devoluciones,\nevaluación con usuarios.')])
note(s,'Guillermo Martins',25,'La entrega incluye informe, manual, diagramas, cronograma y código compartible. El seguimiento semanal debe registrar avances y demoras desde evidencias. Entre las prioridades están cerrar por saldo, controlar devoluciones y evaluar usuarios antes de ampliar el despliegue.')

s=base('15 / Demostración','Abrimos el sistema.',dark=True)
text(s,'Una orden,\ntodo el recorrido.',.75,2.35,11.7,1.8,48,WHITE,True)
text(s,'Recepción → Técnico → Presupuesto → Seña → Calidad → Entrega',.8,4.85,11.8,.8,23,'C9D8E7')
text(s,'Preguntas y defensa del equipo',.8,6.0,11.8,.6,24,'6CD0C5')
note(s,'Equipo',20,'Para la demostración usamos las cuentas de cada función y el mismo servidor. Mostramos una atención nueva o continuamos una orden del estado adecuado, mientras el teléfono refleja el avance público. Ante una pregunta, abrimos el archivo o registro relacionado y explicamos la operación sin exponer credenciales.')

for i,slide in enumerate(prs.slides,1):
    for shape in slide.shapes:
        if shape.has_text_frame and shape.text.endswith(' / 14'):
            shape.text_frame.paragraphs[0].runs[0].text=f'{i:02d} / {len(prs.slides)}'
prs.core_properties.title='UNINORTE TECH — Defensa final 2026'
target=ROOT/'entrega_final'/'DEFENSA_FINAL_UNINORTE_TECH.pptx'
prs.save(target)
notes=['# Guion de defensa final','',f'Duración orientativa: {sum(n[2] for n in namespace["SPEAKERS"])} segundos, más la demostración.','']
for number,speaker,seconds,script in namespace['SPEAKERS']:
    notes.extend([f'## {number}. {speaker} · {seconds} segundos','',script,''])
(ROOT/'entrega_final'/'GUION_DEFENSA.md').write_text('\n'.join(notes),encoding='utf-8')
print(target)
print('Diapositivas:',len(prs.slides))
