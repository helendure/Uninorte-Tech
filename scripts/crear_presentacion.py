from pathlib import Path
import json
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'instance'/'presentacion'/'capturas'
OUT=ROOT/'presentacion'
DATA=json.loads((ROOT/'instance'/'presentacion'/'datos.json').read_text(encoding='utf-8'))
NAVY='12263D'
BLUE='235EAA'
TEAL='148E83'
AMBER='D99A43'
INK='20344C'
MUTED='68788D'
BG='F4F6F9'
WHITE='FFFFFF'
LINE='DCE3EC'
FONT='Segoe UI'

prs=Presentation()
prs.slide_width=Inches(13.333333)
prs.slide_height=Inches(7.5)
prs.core_properties.title='UNINORTE TECH — Gestión y trazabilidad de servicio técnico'
prs.core_properties.subject='Proyectos informáticos · Décimo semestre'
prs.core_properties.author='Helen Dure; Guillermo Martins; Gabriela Vasso; Mariza Valdez'
prs.core_properties.last_modified_by='Equipo UNINORTE TECH'
prs.core_properties.keywords='UNINORTE, servicio técnico, Flask, SQLite, trazabilidad, QR'
SPEAKERS=[]


def color(value):
    return RGBColor.from_string(value)


def box(slide,x,y,w,h,fill=WHITE,line=None,radius=False):
    shape=slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
                                Inches(x),Inches(y),Inches(w),Inches(h))
    if radius:
        shape.adjustments[0]=.10
    shape.fill.solid()
    shape.fill.fore_color.rgb=color(fill)
    if line:
        shape.line.color.rgb=color(line)
        shape.line.width=Pt(.8)
    else:
        shape.line.fill.background()
    return shape


def text(slide,value,x,y,w,h,size=22,fill=INK,bold=False,align=None):
    shape=slide.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h))
    tf=shape.text_frame
    tf.clear()
    tf.word_wrap=True
    tf.margin_left=tf.margin_right=0
    tf.margin_top=tf.margin_bottom=0
    for i,line in enumerate(value.split('\n')):
        paragraph=tf.paragraphs[0] if i==0 else tf.add_paragraph()
        paragraph.space_before=Pt(0)
        paragraph.space_after=Pt(4)
        if align is not None:
            paragraph.alignment=align
        run=paragraph.add_run()
        run.text=line
        run.font.name=FONT
        run.font.size=Pt(size)
        run.font.bold=bold
        run.font.color.rgb=color(fill)
        run._r.get_or_add_rPr().set('lang','es-PY')
    return shape


def pic(slide,name,x,y,w,h,cover=False,frame=True):
    if frame:
        box(slide,x-.05,y-.05,w+.10,h+.10,WHITE,LINE,True)
    path=ASSETS/(name+'.png')
    iw,ih=Image.open(path).size
    source=iw/ih
    target=w/h
    if cover:
        image=slide.shapes.add_picture(str(path),Inches(x),Inches(y),Inches(w),Inches(h))
        if source<target:
            image.crop_bottom=1-source/target
        else:
            image.crop_left=image.crop_right=(1-target/source)/2
        return image
    scale=min(w/iw,h/ih)
    dw,dh=iw*scale,ih*scale
    return slide.shapes.add_picture(str(path),Inches(x+(w-dw)/2),Inches(y+(h-dh)/2),Inches(dw),Inches(dh))


def note(slide,speaker,seconds,script):
    slide.notes_slide.notes_text_frame.text=f'Expone: {speaker}\nTiempo orientativo: {seconds} segundos\n\n{script}'
    SPEAKERS.append((len(prs.slides),speaker,seconds,script))


def base(section,title,subtitle=None,dark=False):
    slide=prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb=color(NAVY if dark else BG)
    foreground=WHITE if dark else INK
    text(slide,section.upper(),.62,.38,11,.25,11,TEAL if not dark else '6CD0C5',True)
    text(slide,title,.62,.86,12.05,.78,33,foreground,True)
    if subtitle:
        text(slide,subtitle,.65,1.63,12,.4,15,'B5C5D7' if dark else MUTED)
    box(slide,.62,7.02,12.05,.012,'34506D' if dark else LINE)
    text(slide,'UNINORTE TECH  /  PROYECTOS INFORMÁTICOS',.65,7.14,10,.20,9,'A9BDD1' if dark else MUTED)
    text(slide,f'{len(prs.slides):02d} / 14',11.75,7.12,.9,.25,10,'A9BDD1' if dark else MUTED,align=PP_ALIGN.RIGHT)
    return slide


def pill(slide,label,x,y,w,fill=TEAL):
    box(slide,x,y,w,.35,fill,radius=True)
    text(slide,label,x+.08,y+.045,w-.16,.23,10,WHITE,True,PP_ALIGN.CENTER)


def marker(slide,number,title,description,x,y,w=3.5,accent=BLUE):
    box(slide,x,y,.42,.42,accent,radius=True)
    text(slide,str(number),x,y+.03,.42,.30,16,WHITE,True,PP_ALIGN.CENTER)
    text(slide,title,x+.60,y-.01,w-.60,.40,20,INK,True)
    text(slide,description,x+.60,y+.47,w-.60,.85,16,MUTED)


slide=prs.slides.add_slide(prs.slide_layouts[6])
slide.background.fill.solid()
slide.background.fill.fore_color.rgb=color(NAVY)
box(slide,8.15,0,5.18,7.5,'1B3653')
box(slide,.65,.48,.46,.46,TEAL,radius=True)
text(slide,'U',.65,.50,.46,.35,22,WHITE,True,PP_ALIGN.CENTER)
text(slide,'UNIVERSIDAD DEL NORTE',1.26,.56,6,.3,12,'CCDBE9',True)
text(slide,'PROYECTOS INFORMÁTICOS  ·  DÉCIMO SEMESTRE',.66,1.20,7.2,.30,12,'6CD0C5',True)
text(slide,'UNINORTE\nTECH',.59,1.83,7.2,2.16,58,WHITE,True)
text(slide,'Gestión y trazabilidad\ndel servicio técnico.',.66,4.08,6.8,.95,26,'D4DFEC')
box(slide,.66,5.24,.7,.045,TEAL)
text(slide,'INTEGRANTES',.66,5.46,7,.25,10,'A9BDD1',True)
text(slide,'Helen Dure',.66,5.94,3.4,.40,19,WHITE)
text(slide,'Guillermo Martins',4.03,5.94,3.8,.40,19,WHITE)
text(slide,'Gabriela Vasso',.66,6.48,3.4,.40,19,WHITE)
text(slide,'Mariza Valdez',4.03,6.48,3.8,.40,19,WHITE)
box(slide,9.62,.99,2.90,5.93,'0A1523',radius=True)
pic(slide,'movil',9.77,1.17,2.60,5.55,frame=False)
box(slide,8.48,4.82,1.80,1.83,WHITE,radius=True)
pic(slide,'qr',8.61,4.93,1.54,1.54,frame=False)
text(slide,'SEGUIMIENTO POR QR',8.45,6.88,4.2,.25,10,'CCDBE9',True,PP_ALIGN.CENTER)
note(slide,'Helen Dure',25,'Buenos días. Somos Helen Dure, Guillermo Martins, Gabriela Vasso y Mariza Valdez. Presentamos UNINORTE TECH para la materia Proyectos informáticos del décimo semestre. El proyecto organiza la recepción, reparación y entrega de equipos, y permite consultar su avance mediante un código QR.')

slide=base('01 / El problema','¿Qué problema resolvemos?','Cuando la información está dispersa, seguir una reparación lleva más tiempo.')
for i,(title,body) in enumerate([
    ('Datos repartidos','Clientes, equipos y trabajos\nen anotaciones separadas.'),
    ('Avance poco visible','Cuesta saber quién atiende\ny en qué etapa está el equipo.'),
    ('Consultas repetidas','El cliente necesita preguntar\npara conocer el estado.')]):
    x=.65+i*4.15
    box(slide,x,2.30,3.88,2.55,WHITE,LINE)
    text(slide,f'0{i+1}',x+.23,2.53,3,.55,31,TEAL,True)
    text(slide,title,x+.23,3.22,3.4,.38,21,INK,True)
    text(slide,body,x+.23,3.86,3.42,.7,17,MUTED)
box(slide,.65,5.36,12.02,1.06,NAVY)
text(slide,'Una orden reúne al cliente, al equipo y al trabajo realizado.',.98,5.66,11.4,.50,25,WHITE,True)
note(slide,'Helen Dure',30,'El problema es la dispersión de información en un taller: datos de clientes por un lado, equipos por otro y avances en mensajes o papeles. Esto dificulta reconocer responsables y responder consultas. La propuesta central es reunir cada atención en una orden de trabajo, con sus datos, responsables y cambios de estado.')

slide=base('02 / La propuesta','Un proceso, de punta a punta.','Objetivo: organizar cada atención y dejar un registro de sus etapas.')
stages=[('Recepción','Cliente y equipo','Recepción'),('Diagnóstico','Hallazgos y solución','Técnico'),('Autorización','Presupuesto y seña','Recepción'),('Reparación','Materiales y calidad','Técnico'),('Entrega','Cobro y constancia','Recepción')]
for i,(title,desc,role) in enumerate(stages):
    x=.65+i*2.45
    box(slide,x,2.60,2.18,2.28,WHITE,LINE)
    text(slide,f'{i+1:02d}',x+.18,2.83,1.8,.48,28,TEAL,True)
    text(slide,title,x+.18,3.54,1.88,.40,19,INK,True)
    text(slide,desc,x+.18,4.15,1.88,.40,12,MUTED)
    if i<4:
        arrow=slide.shapes.add_shape(MSO_SHAPE.CHEVRON,Inches(x+2.23),Inches(3.56),Inches(.16),Inches(.28))
        arrow.fill.solid();arrow.fill.fore_color.rgb=color(TEAL);arrow.line.fill.background()
    pill(slide,role,x,5.18,2.18,BLUE if role=='Recepción' else TEAL)
text(slide,'Cada cambio conserva fecha, responsable y observación.',.68,6.12,12,.45,23,INK,True)
note(slide,'Helen Dure',35,'El flujo comienza con la recepción del cliente y su equipo. El técnico verifica la falla y propone la solución. Recepción prepara y comunica el presupuesto, registra la autorización y la seña. Después se repara, se controlan los resultados y se registra la entrega. El historial conserva quién realizó cada cambio y cuándo.')

slide=base('03 / Personas y permisos','Cada persona, un espacio de trabajo.','Una cuenta individual y funciones definidas según el rol.')
roles=[('Administración',BLUE,['Usuarios y permisos','Supervisión e indicadores','Acceso a los tres módulos']),('Recepción / Comercial',TEAL,['Clientes, equipos y órdenes','Presupuestos y cobros','Documentos y entregas']),('Técnico',AMBER,['Órdenes asignadas','Diagnóstico y reparación','Materiales y calidad'])]
for i,(title,accent,lines) in enumerate(roles):
    x=.65+i*4.15
    box(slide,x,2.32,3.88,3.62,WHITE,LINE)
    box(slide,x,2.32,3.88,.07,accent)
    text(slide,title,x+.24,2.75,3.36,.6,22,INK,True)
    for j,line in enumerate(lines):
        box(slide,x+.26,3.77+j*.57,.07,.07,accent)
        text(slide,line,x+.47,3.64+j*.57,3.03,.39,17,INK)
text(slide,'Los permisos también se verifican en el servidor.',.68,6.28,12,.4,22,MUTED)
note(slide,'Guillermo Martins',30,'Hay tres perfiles. El administrador gestiona usuarios y supervisa todo el sistema. Recepción registra la atención, prepara presupuestos y lleva cobros y entregas. El técnico trabaja sobre sus órdenes asignadas y registra diagnóstico, materiales y calidad. Las restricciones se comprueban en el servidor, además de adaptar la navegación.')

slide=base('04 / Dashboard','El taller, de un vistazo.','Indicadores calculados desde SQLite y órdenes recientes para acceder al trabajo.')
for i,(key,label) in enumerate([('clientes','Clientes'),('equipos','Equipos'),('ordenes','Órdenes'),('repuestos','Repuestos')]):
    y=2.16+i*1.07
    text(slide,str(DATA['metrics'][key]),.72,y,2.0,.62,39,TEAL if i<2 else BLUE,True)
    text(slide,label,.75,y+.65,2,.3,15,MUTED)
pic(slide,'dashboard',3.08,2.16,9.48,4.47,cover=True)
note(slide,'Guillermo Martins',30,'El dashboard ofrece una vista rápida de clientes, equipos, órdenes y alertas de inventario. Las barras muestran la distribución por estado y las órdenes recientes permiten abrir el detalle. Los números que vemos corresponden a la base cargada. Se actualizan cuando guardamos operaciones y recargamos la página.')

slide=base('05 / Recepción','Del cliente al ingreso del equipo.','Propiedad del equipo, falla informada, accesorios y responsable de la atención.')
marker(slide,1,'Identificar','Buscar o registrar al cliente\ny su equipo.',.7,2.36,3.30)
marker(slide,2,'Recibir','Documentar la falla, el estado\nfísico y los accesorios.',.7,3.90,3.30)
marker(slide,3,'Asignar','Crear la OT y designar\nal técnico responsable.',.7,5.44,3.30)
pic(slide,'recepcion',4.15,2.18,8.42,4.52,cover=True)
note(slide,'Guillermo Martins',30,'Recepción busca primero al cliente y verifica el propietario del equipo. Registra el estado físico y los accesorios recibidos, además de la falla que informa el cliente. Al guardar la orden se asigna un número y un técnico. El sistema impide combinar un equipo con un cliente que no sea su propietario.')

slide=base('06 / Taller técnico','Diagnóstico, materiales y calidad.','El técnico documenta lo que encuentra, lo que propone y lo que verifica.')
marker(slide,1,'Detectar','Registrar el problema\ny sus resultados.',.7,2.33,3.30,TEAL)
marker(slide,2,'Proponer','Definir trabajos, materiales\ny herramientas necesarias.',.7,3.91,3.30,TEAL)
marker(slide,3,'Verificar','Comprobar el resultado\nantes de marcar listo.',.7,5.49,3.30,TEAL)
pic(slide,'diagnostico',4.18,2.19,8.36,2.78)
pic(slide,'calidad',4.18,5.18,8.36,1.40)
note(slide,'Guillermo Martins',35,'El técnico inicia el diagnóstico y registra los hallazgos y la solución propuesta. También indica materiales y herramientas para que Recepción prepare el presupuesto. Una vez autorizado el trabajo registra la reparación y sus observaciones. Al final, el control de calidad debe aprobarse para que el equipo pueda marcarse listo para entrega.')

slide=base('07 / Presupuesto y seña','Autorización y seña antes de reparar.','Recepción registra la decisión del cliente y el importe recibido.')
text(slide,'50%',.65,2.16,3.25,1.35,81,TEAL,True)
text(slide,'SEÑA MÍNIMA',.73,3.58,3.15,.35,15,INK,True)
text(slide,'Presupuesto aprobado',.73,4.25,3.15,.36,16,MUTED)
text(slide,'Gs. 260.000',.73,4.72,3.15,.52,26,INK,True)
text(slide,'Seña requerida',.73,5.46,3.15,.36,16,MUTED)
text(slide,'Gs. 130.000',.73,5.93,3.15,.55,26,TEAL,True)
pic(slide,'sena',4.18,2.18,8.36,3.92)
pill(slide,'VALIDACIÓN EN EL SERVIDOR',4.22,6.35,3.45,BLUE)
text(slide,'La reparación se habilita al cubrir la seña.',7.90,6.35,4.6,.45,14,MUTED)
note(slide,'Gabriela Vasso',40,'El presupuesto suma repuestos y mano de obra. Recepción comunica el importe y registra la aprobación o rechazo del cliente, con su canal de autorización. La condición solicitada es recibir al menos el cincuenta por ciento antes de empezar la reparación. En este caso, un presupuesto de doscientos sesenta mil guaraníes requiere ciento treinta mil de seña. El servidor bloquea el inicio si falta ese importe.')

slide=base('08 / Seguimiento público','El cliente sigue su equipo desde el QR.','Consulta del estado sin crear una cuenta.')
pic(slide,'qr',.85,2.32,2.30,2.30,frame=True)
text(slide,'Escanear y consultar',3.55,2.52,4.45,.55,27,INK,True)
text(slide,'Número de orden y equipo\nEstado y fechas\nHistorial de avances',3.58,3.42,4.2,1.65,22,INK)
text(slide,'La consulta se actualiza\nautomáticamente cada minuto.',.86,5.30,6.6,.9,21,MUTED)
text(slide,'Acceso local mediante la misma red Wi-Fi.',.86,6.42,7,.35,14,MUTED)
box(slide,9.31,1.96,2.62,4.95,NAVY,radius=True)
pic(slide,'movil',9.44,2.08,2.36,4.69,frame=False)
note(slide,'Gabriela Vasso',35,'Cada orden tiene un enlace público mediante token y un código QR. El cliente puede consultar equipo, estado, fechas e historial, sin iniciar sesión. Las observaciones técnicas y los datos económicos permanecen dentro del sistema. Para abrirlo en un teléfono utilizamos la misma red y la dirección privada de la computadora. La página se actualiza cada minuto.')

slide=base('09 / Inventario','Los materiales también dejan un registro.','El consumo se vincula a la orden y conserva su responsable.')
text(slide,'1',.78,2.24,1.25,1.25,65,TEAL,True)
text(slide,'unidad utilizada',2.03,2.61,1.86,.7,21,INK,True)
text(slide,'Una salida registrada\nen inventario.',.82,3.75,3.1,1.10,21,INK)
text(slide,'Existencias disponibles\nAlertas de stock mínimo\nConsumo único por concepto',.82,5.35,3.1,1.15,16,MUTED)
pic(slide,'inventario',4.18,2.18,8.36,4.5,cover=True)
note(slide,'Gabriela Vasso',30,'El catálogo guarda costos, precios, stock y mínimos. Preparar un presupuesto no descuenta materiales: el técnico registra su consumo durante la reparación. La operación genera una salida vinculada a la orden. Se controla que haya existencias y que el mismo concepto no se descuente dos veces. Las entradas y ajustes también conservan responsable y motivo.')

slide=base('10 / Documento y entrega','El cierre deja constancia.','Importes revisados, abonos registrados y entrega identificada.')
text(slide,'Gs. 200.000',.75,2.25,5.6,.75,38,BLUE,True)
text(slide,'Total del servicio finalizado',.80,3.05,5.4,.4,18,MUTED)
for i,(label,value) in enumerate([('Abonos registrados','Gs. 200.000'),('Saldo pendiente','Gs. 0')]):
    y=3.88+i*.85
    text(slide,label,.80,y,3.05,.35,17,MUTED)
    text(slide,value,3.75,y,2.15,.4,19,INK,True,PP_ALIGN.RIGHT)
box(slide,.80,5.75,5.05,.012,LINE)
text(slide,'Calidad aprobada + persona que retira\n+ fecha y responsable de entrega.',.80,5.98,5.30,.65,18,INK)
pic(slide,'factura',6.60,2.10,5.80,4.72)
text(slide,'Documento interno · sin validez fiscal',6.67,6.82,5.65,.20,10,MUTED,align=PP_ALIGN.CENTER)
note(slide,'Mariza Valdez',35,'Recepción prepara el documento interno con los conceptos del servicio. El total y los abonos se calculan desde los registros, y se muestra el saldo pendiente. Puede imprimirse o guardarse como PDF, con la indicación de que no tiene validez fiscal. La entrega exige una orden lista y registra quién retira el equipo, su documento, la fecha y el usuario que entrega.')

slide=base('11 / Situaciones operativas','Una vista de cada etapa.','Nueve órdenes cargadas permiten revisar el circuito completo.')
labels={1:('Entregada',TEAL),2:('Presupuesto rechazado','A96238'),3:('Pendiente de aprobación',AMBER),
        4:('En diagnóstico',BLUE),5:('Recibida',MUTED),6:('Aprobada · falta seña',AMBER),
        7:('En reparación',BLUE),8:('En control de calidad',TEAL),9:('Lista para entregar',TEAL)}
for i,case in enumerate(DATA['cases'][:9]):
    x=.65+(i%3)*4.15
    y=2.16+(i//3)*1.48
    label,accent=labels.get(case['id'],(case['status'].replace('_',' '),BLUE))
    shape=box(slide,x,y,3.88,1.26,WHITE,LINE)
    shape.click_action.hyperlink.address=DATA['base']+f"/ordenes/{case['id']}"
    box(slide,x,y,.055,1.26,accent)
    text(slide,case['number'],x+.24,y+.19,3.38,.32,14,MUTED,True)
    text(slide,label,x+.24,y+.65,3.38,.38,19,accent,True)
note(slide,'Mariza Valdez',30,'Tenemos una orden por cada estado del proceso. Podemos revisar una atención finalizada, un presupuesto rechazado, una aprobación pendiente, una reparación en curso y los demás estados. Esto permite recorrer diferentes situaciones y comprobar los controles de cada una, como el bloqueo por falta de seña o el requisito de calidad antes de entregar.')

slide=base('12 / Tecnología','Una aplicación web con persistencia local.','Python y Flask coordinan las operaciones; SQLite conserva los registros.')
for i,(title,body,accent) in enumerate([
    ('Navegador','HTML · CSS · Bootstrap\nFormularios y pantallas',BLUE),
    ('Aplicación','Python · Flask · SQLAlchemy\nReglas, permisos y transacciones',TEAL),
    ('Base de datos','SQLite\nClientes, órdenes e inventario',BLUE)]):
    x=.65+i*4.15
    box(slide,x,2.46,3.88,2.53,WHITE,LINE)
    text(slide,title,x+.25,2.85,3.38,.50,24,accent,True)
    text(slide,body,x+.25,3.72,3.38,.9,17,INK)
text(slide,'Seguridad',.72,5.52,2.4,.43,21,TEAL,True)
text(slide,'Roles en servidor · contraseñas con hash · formularios protegidos',3.02,5.56,9.4,.40,18,INK)
text(slide,'Verificación',.72,6.20,2.4,.43,21,TEAL,True)
text(slide,'Permisos, importes, inventario, QR y persistencia comprobados',3.02,6.24,9.4,.40,18,INK)
note(slide,'Mariza Valdez',35,'La interfaz utiliza HTML, CSS y Bootstrap. Python con Flask recibe las operaciones y SQLAlchemy trabaja con los modelos de datos. SQLite guarda la información en un archivo que se conserva al reiniciar. Las contraseñas se almacenan mediante hash y los formularios usan protección CSRF. Se ejecutaron verificaciones automatizadas y recorridos de navegador para comprobar los flujos principales.')

slide=base('13 / Cierre','Del ingreso a la entrega.',dark=True)
text(slide,'Cada reparación,\nbajo control.',.69,2.08,10.8,1.82,53,WHITE,True)
box(slide,.73,4.40,.8,.05,TEAL)
text(slide,'Organización  ·  Responsabilidad  ·  Trazabilidad',.73,4.92,11.7,.50,25,'C9D8E7')
button=box(slide,.73,5.90,4.25,.65,TEAL,radius=True)
button.click_action.hyperlink.address=DATA['base']
text(slide,'Abrimos UNINORTE TECH',.90,6.06,3.92,.35,19,WHITE,True,PP_ALIGN.CENTER).click_action.hyperlink.address=DATA['base']
text(slide,'¿Consultas?',10.0,6.10,2.4,.4,23,'C9D8E7',align=PP_ALIGN.RIGHT)
note(slide,'Mariza Valdez',20,'El aporte del sistema es conectar las etapas de una atención y dejar un registro consultable tanto para el taller como para el cliente. A continuación podemos abrir una orden y mostrar su recorrido en la aplicación. Muchas gracias; quedamos atentos a sus consultas.')

OUT.mkdir(exist_ok=True)
target=OUT/'UNINORTE_TECH.pptx'
prs.save(target)
reopened=Presentation(target)
assert len(reopened.slides)==14
for slide in reopened.slides:
    for shape in slide.shapes:
        assert shape.left>=0 and shape.top>=0
        assert shape.left+shape.width<=reopened.slide_width+Inches(.02)
        assert shape.top+shape.height<=reopened.slide_height+Inches(.02)
notes=['# Guion de exposición — UNINORTE TECH','',
       'Duración orientativa: 7–8 minutos. Las notas también están dentro del PowerPoint.',
       'Las capturas corresponden al sistema local. No incluyen contraseñas.',
       'Para escanear el QR, la computadora y el teléfono deben tener acceso a la misma red y al servidor activo.','']
for index,speaker,seconds,script in SPEAKERS:
    notes.extend([f'## Diapositiva {index} · {speaker} · {seconds} s','',script,''])
(OUT/'GUION_EXPOSICION.md').write_text('\n'.join(notes),encoding='utf-8')
print('Presentación creada:',target)
print('Diapositivas:',len(prs.slides))
print('Tiempo orientativo:',sum(seconds for _,_,seconds,_ in SPEAKERS),'segundos')
