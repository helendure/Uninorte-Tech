from pathlib import Path
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'documentacion'
CAP = ROOT / 'instance' / 'presentacion' / 'capturas'
NAVY = '172B4D'
TEAL = '087F8C'
doc = Document()
section = doc.sections[0]
section.page_height, section.page_width = Cm(29.7), Cm(21)
section.top_margin, section.bottom_margin = Cm(2), Cm(1.9)
section.left_margin, section.right_margin = Cm(2.2), Cm(2.2)
section.header_distance, section.footer_distance = Cm(.8), Cm(.8)
styles = doc.styles
styles['Normal'].font.name = 'Calibri'
styles['Normal'].font.size = Pt(11)
styles['Normal'].paragraph_format.space_after = Pt(7)
styles['Normal'].paragraph_format.line_spacing = 1.1
for name, size, color in [('Title', 34, NAVY), ('Heading 1', 22, NAVY), ('Heading 2', 13, TEAL)]:
    styles[name].font.name = 'Calibri'
    styles[name].font.size = Pt(size)
    styles[name].font.color.rgb = RGBColor.from_string(color)
    styles[name].paragraph_format.space_after = Pt(10)
styles['Heading 1'].paragraph_format.space_before = Pt(0)
styles['Caption'].font.size = Pt(9)
styles['Caption'].font.color.rgb = RGBColor.from_string('526174')
section.different_first_page_header_footer = True
header = section.header.paragraphs[0]
header.text = 'UNINORTE TECH    /    SISTEMA DE GESTIÓN Y TRAZABILIDAD'
header.style = 'Caption'
footer = section.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
footer.add_run('Proyectos informáticos   ·   ')
field = OxmlElement('w:fldSimple')
field.set(qn('w:instr'), 'PAGE')
footer._p.append(field)
for run in footer.runs:
    run.font.size = Pt(9)


def p(text, style=None):
    return doc.add_paragraph(text, style)


def h(text):
    doc.add_heading(text, 2)


def page(title):
    doc.add_page_break()
    doc.add_heading(title, 1)


def table(headers, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = 'Light Shading Accent 1'
    t.autofit = False
    for i, value in enumerate(headers):
        t.rows[0].cells[i].text = value
    for values in rows:
        cells = t.add_row().cells
        for i, value in enumerate(values):
            cells[i].text = str(value)
    for ri, row in enumerate(t.rows):
        pr = row._tr.get_or_add_trPr()
        avoid = OxmlElement('w:cantSplit')
        pr.append(avoid)
        if ri == 0:
            repeat = OxmlElement('w:tblHeader')
            pr.append(repeat)
        for ci, cell in enumerate(row.cells):
            if widths:
                cell.width = Cm(widths[ci])
            for para in cell.paragraphs:
                para.paragraph_format.space_after = Pt(4)
                para.paragraph_format.space_before = Pt(3)
                para.paragraph_format.line_spacing = 1.0
                for run in para.runs:
                    run.font.size = Pt(9.5)
                    if ri == 0:
                        run.bold = True
                        run.font.color.rgb = RGBColor(255, 255, 255)
            if ri == 0:
                shade = OxmlElement('w:shd')
                shade.set(qn('w:fill'), NAVY)
                cell._tc.get_or_add_tcPr().append(shade)
    p('')
    return t


def image(name, caption, width=15):
    path = CAP / name
    if path.exists():
        para = doc.add_paragraph()
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        para.add_run().add_picture(str(path), width=Cm(width))
        p(caption, 'Caption')


def steps(items):
    for i, item in enumerate(items, 1):
        p(f'{i}. {item}')


def code(lines):
    for line in lines:
        para = p(line)
        para.paragraph_format.space_after = Pt(3)
        for run in para.runs:
            run.font.name = 'Consolas'
            run.font.size = Pt(9)


p('UNIVERSIDAD DEL NORTE', 'Subtitle')
p('UNINORTE', 'Subtitle')
p('\n')
doc.add_heading('UNINORTE\nTECH', 0)
p('Sistema de Gestión y Trazabilidad\nde Servicio Técnico', 'Subtitle')
p('Documentación del proyecto', 'Heading 2')
p('\n')
table(['Integrantes'], [[x] for x in ['Helen Dure', 'Guillermo Martins', 'Gabriela Vasso', 'Mariza Valdez']])
p('Materia: Proyectos informáticos')
p('Semestre: Décimo')
p('Noviembre de 2026')

page('Contenido')
p('El documento presenta el funcionamiento del sistema, sus reglas de operación, la estructura técnica y los procedimientos de instalación y verificación.')
toc = OxmlElement('w:fldSimple')
toc.set(qn('w:instr'), 'TOC \\o "1-1" \\h \\z \\u')
doc.add_paragraph()._p.append(toc)

page('1. Presentación del proyecto')
p('UNINORTE TECH es una aplicación web destinada a organizar la recepción, evaluación, reparación y entrega de equipos electrónicos. Cada ingreso se representa mediante una orden de trabajo que reúne al cliente, el equipo, la falla informada y las actuaciones del taller.')
h('Problema identificado')
p('Cuando la atención se administra con anotaciones, planillas y mensajes separados, resulta difícil conocer qué equipos están pendientes, quién tiene asignada una reparación o qué importe fue autorizado. También pueden producirse descuentos de stock sin registro, presupuestos sin seguimiento y consultas repetidas sobre el avance del servicio.')
h('Objetivo general')
p('Centralizar la gestión del servicio técnico y conservar la trazabilidad de cada reparación, desde la recepción hasta la entrega del equipo.')
h('Objetivos específicos')
steps(['Registrar clientes y equipos y mantener su relación de propiedad.', 'Organizar órdenes por estado, prioridad y técnico responsable.', 'Relacionar diagnóstico, presupuesto, autorización, seña y trabajo realizado.', 'Controlar repuestos, existencias y movimientos de inventario.', 'Ofrecer al cliente una consulta de estado mediante un código QR.', 'Facilitar el control administrativo con indicadores, cobros y documentos internos.'])
h('Alcance')
p('La aplicación está preparada para funcionar en Windows con SQLite y para compartirse dentro de una red local. Comprende tres roles internos y un portal público de seguimiento. La emisión de documentos se limita a facturación interna sin validez fiscal; no incluye integración con DNIT ni servicios bancarios.')

page('2. Requisitos y alcance funcional')
table(['Código', 'Requisito implementado'], [
('RF01', 'Autenticar usuarios activos y aplicar permisos según su rol.'),
('RF02', 'Crear y administrar cuentas desde el módulo de Administración.'),
('RF03', 'Registrar, buscar y editar clientes y equipos.'),
('RF04', 'Crear órdenes, asignar técnicos y conservar el historial.'),
('RF05', 'Registrar diagnóstico, solución propuesta y observaciones.'),
('RF06', 'Preparar presupuestos y registrar la decisión comunicada por el cliente.'),
('RF07', 'Registrar abonos y exigir una seña mínima del 50% antes de reparar.'),
('RF08', 'Administrar repuestos y registrar su consumo sin duplicar descuentos.'),
('RF09', 'Registrar control de calidad y entrega.'),
('RF10', 'Preparar documentos internos editables e imprimibles.'),
('RF11', 'Generar QR y consultar el estado sin iniciar sesión.'),
('RF12', 'Mostrar indicadores calculados con los registros de SQLite.')], [1.6, 15])
h('Requisitos de operación')
p('La persistencia debe mantenerse entre reinicios. Las validaciones se ejecutan en el servidor y los importes se calculan con aritmética decimal. La interfaz utiliza recursos locales, se adapta a pantallas móviles y distingue los estados mediante etiquetas visuales.')
p('La instalación no necesita un servidor externo de base de datos. El trabajo simultáneo previsto corresponde a un taller pequeño en una red de confianza; no se ha realizado una evaluación de capacidad para grandes volúmenes de usuarios.')

page('3. Usuarios, roles y permisos')
p('Cada persona utiliza una cuenta individual. La asignación de funciones se realiza mediante los roles ADMIN, COMERCIAL y TECNICO. Recepción corresponde al rol COMERCIAL en el modelo de datos.')
table(['Operación', 'Admin.', 'Recepción', 'Técnico'], [
('Dashboard general y gestión de usuarios', 'Sí', 'No', 'No'),
('Consultar clientes, equipos y órdenes', 'Sí', 'Sí', 'Sí'),
('Crear o editar clientes y equipos', 'Sí', 'Sí', 'No'),
('Crear órdenes y asignar técnicos', 'Sí', 'Sí', 'No'),
('Diagnosticar y avanzar etapas técnicas', 'Sí', 'No', 'Asignadas'),
('Preparar presupuesto y registrar decisión', 'Sí', 'Sí', 'No'),
('Registrar seña y abonos', 'Sí', 'Sí', 'No'),
('Administrar repuestos y movimientos', 'Sí', 'Consulta', 'Sí'),
('Registrar control de calidad', 'Sí', 'No', 'Asignadas'),
('Facturación interna y entrega', 'Sí', 'Sí', 'No')], [7.4, 2.3, 3.2, 3.7])
h('Espacios de trabajo')
p('Administración reúne la gestión de cuentas y los accesos generales. Recepción muestra las órdenes que requieren atención comercial o entrega. El módulo Técnico concentra las órdenes asignadas y los indicadores de diagnóstico, reparación y calidad.')
p('El técnico puede consultar los listados y detalles generales, pero solo puede intervenir técnicamente en sus órdenes asignadas. Esta restricción se aplica en las rutas del servidor. El administrador puede operar en todos los módulos.')
h('Alta de personas usuarias')
p('Desde Administración se registran nombre, apellido, usuario, correo, contraseña y rol. La cuenta puede desactivarse cuando deja de utilizarse. Las nuevas contraseñas requieren entre 12 y 200 caracteres y se almacenan mediante hash. No existe registro público de cuentas.')

page('4. Circuito completo de atención')
table(['Etapa', 'Responsable', 'Acción y resultado'], [
('1. Recepción', 'Recepción', 'Identifica al cliente, registra el equipo y crea la OT.'),
('2. Asignación', 'Recepción / Admin.', 'Selecciona un técnico activo y una fecha estimada.'),
('3. Evaluación', 'Técnico', 'Inicia diagnóstico, registra hallazgos y propone la solución.'),
('4. Presupuesto', 'Recepción', 'Carga repuestos y mano de obra y comunica el total.'),
('5. Decisión', 'Cliente / Recepción', 'El cliente decide; Recepción registra la respuesta y su canal.'),
('6. Seña', 'Recepción', 'Registra el abono. Debe cubrir al menos el 50% aprobado.'),
('7. Reparación', 'Técnico', 'Inicia el trabajo y registra los repuestos efectivamente utilizados.'),
('8. Calidad', 'Técnico', 'Registra las verificaciones y aprueba o devuelve a reparación.'),
('9. Preparación', 'Recepción', 'Revisa abonos, prepara el documento interno y coordina el retiro.'),
('10. Entrega', 'Recepción', 'Registra a quien retira y cierra la orden como entregada.')], [2.5, 3.5, 10.6])
h('Orden de las operaciones')
p('La aprobación del presupuesto no inicia automáticamente la reparación. Primero se registra la seña y luego el técnico cambia el estado. Agregar un repuesto al presupuesto tampoco descuenta stock: la salida se produce cuando se confirma su consumo durante la reparación.')
h('Comunicación con el cliente')
p('El cliente consulta el avance con el QR y comunica su decisión por el medio acordado con Recepción. La pantalla pública no permite aprobar presupuestos ni registrar pagos. El historial interno identifica las intervenciones del personal.')

page('5. Registro de clientes y equipos')
h('Clientes')
p('Recepción registra documento, nombre, apellido, teléfono, correo, dirección y observaciones. El documento es único y se ingresa únicamente con dígitos, sin puntos, espacios ni guiones. Para un RUC se incluye también el último dígito, sin separador. Se almacena como texto para conservar posibles ceros iniciales.')
p('La validación controla el formato y evita duplicados, pero no consulta un registro oficial ni verifica la autenticidad del documento. El buscador permite localizar clientes por nombre, apellido, documento o teléfono. Desde el detalle se accede a sus equipos y órdenes.')
h('Equipos')
p('Cada equipo pertenece a un cliente existente. Se registran tipo, marca, modelo, número de serie, estado físico de ingreso, accesorios recibidos y observaciones. La búsqueda admite tipo, marca, modelo o serie. El detalle permite revisar las reparaciones anteriores.')
h('Procedimiento de carga')
steps(['Buscar al cliente para evitar registrarlo dos veces.', 'Si no existe, completar el formulario y guardar.', 'Registrar el equipo seleccionando a su propietario.', 'Describir el estado físico y los accesorios que acompañan al equipo.', 'Comprobar la información y continuar con la creación de la orden.'])
h('Validaciones de relación')
p('No se permite crear una orden con un equipo que pertenece a otro cliente. Si el equipo ya tiene órdenes, su propietario no puede cambiarse desde la edición habitual. Después de un alta exitosa, los formularios de registro vuelven vacíos para permitir la siguiente carga; los errores conservan los datos para corregirlos.')

page('6. Órdenes de trabajo y estados')
p('La orden tiene un identificador interno y un número legible con el formato OT-año-correlativo. Contiene cliente, equipo, falla reportada, prioridad, técnico asignado, fechas y un token único para seguimiento. Las prioridades disponibles son baja, normal, alta y urgente.')
table(['Estado', 'Significado operativo'], [
('RECIBIDO', 'Equipo ingresado al taller.'),
('EN_DIAGNOSTICO', 'Evaluación a cargo del técnico asignado.'),
('PENDIENTE_APROBACION', 'Presupuesto preparado y a la espera de respuesta.'),
('PRESUPUESTO_APROBADO', 'Aceptación registrada; debe revisarse la seña.'),
('EN_REPARACION', 'Trabajo habilitado y en ejecución.'),
('EN_CONTROL_CALIDAD', 'Verificación del resultado de la reparación.'),
('LISTO_ENTREGA', 'Control aprobado; equipo disponible para retiro.'),
('ENTREGADO', 'Retiro registrado y orden finalizada.'),
('CANCELADO', 'Atención cerrada sin completar el circuito normal.')], [5.7, 10.9])
h('Historial y fechas')
p('Los cambios de estado conservan estado anterior, estado nuevo, fecha, usuario, rol y observación. Las modificaciones relevantes también pueden agregar entradas al historial. No se trata de una auditoría inalterable de toda la base, sino del registro operativo de la orden.')
p('Recepción y entrega se registran al realizar la operación. La finalización se establece al quedar lista para entregar. Las marcas de tiempo se guardan en UTC y se muestran en la zona America/Asuncion; la fecha estimada es un dato de calendario sin conversión horaria.')

page('7. Reglas de transición')
table(['Desde', 'Destinos admitidos'], [
('RECIBIDO', 'EN_DIAGNOSTICO o CANCELADO'),
('EN_DIAGNOSTICO', 'PENDIENTE_APROBACION, EN_REPARACION o CANCELADO'),
('PENDIENTE_APROBACION', 'PRESUPUESTO_APROBADO, EN_DIAGNOSTICO o CANCELADO'),
('PRESUPUESTO_APROBADO', 'EN_REPARACION o CANCELADO'),
('EN_REPARACION', 'EN_CONTROL_CALIDAD o CANCELADO'),
('EN_CONTROL_CALIDAD', 'EN_REPARACION, LISTO_ENTREGA o CANCELADO'),
('LISTO_ENTREGA', 'EN_REPARACION o ENTREGADO'),
('ENTREGADO / CANCELADO', 'Sin cambios posteriores por el flujo habitual')], [5.7, 10.9])
h('Condiciones que acompañan al cambio')
p('Para iniciar el diagnóstico se requiere un técnico asignado. Para pasar a pendiente de aprobación se necesitan diagnóstico y presupuesto. El ingreso a reparación exige diagnóstico, presupuesto aprobado y abonos acumulados suficientes para cubrir la seña del 50%, incluso cuando el destino figura entre las transiciones permitidas.')
p('Antes del control de calidad deben registrarse los consumos de los repuestos presupuestados. La orden solo queda lista para entregar con un control aprobado. El estado ENTREGADO se alcanza mediante el formulario de entrega, que identifica al receptor.')
h('Trabajo adicional y correcciones')
p('Si el equipo vuelve de control de calidad o de listo para entrega a reparación, se elimina la fecha de finalización y se invalida la aprobación anterior de calidad. Debe realizarse una nueva verificación antes de volver a marcarlo como listo.')
p('Recepción no realiza los avances técnicos de estado. Puede registrar las operaciones comerciales habilitadas y cancelar una atención cuando la transición y las condiciones lo permiten.')

page('8. Diagnóstico y trabajo técnico')
p('El técnico ingresa con su cuenta y abre una orden asignada. Durante EN_DIAGNOSTICO registra el problema encontrado, la solución propuesta y las observaciones técnicas. La fecha y el responsable quedan asociados al diagnóstico.')
image('diagnostico.png', 'Figura 1. Registro de evaluación técnica desde el detalle de una orden.', 15.5)
h('Procedimiento')
steps(['Revisar la falla informada y las condiciones de recepción.', 'Pasar la orden a EN_DIAGNOSTICO.', 'Registrar hallazgos, solución propuesta y observaciones.', 'Informar a Recepción los trabajos y materiales requeridos.', 'Tras la aprobación y la seña, iniciar reparación y documentar el trabajo realizado.'])
p('Se conserva un diagnóstico por orden. Los trabajos o hallazgos posteriores se agregan como observaciones del historial. Las herramientas necesarias pueden describirse en las observaciones; no existe un inventario independiente de instrumentos o herramientas reutilizables.')

page('9. Presupuesto y decisión del cliente')
p('Recepción prepara el presupuesto a partir de la evaluación técnica. Puede agregar materiales del catálogo y conceptos de mano de obra. Mientras está pendiente, los conceptos se pueden editar o eliminar. Cada orden admite un presupuesto.')
image('presupuesto.png', 'Figura 2. Desglose del presupuesto en repuestos y trabajos.', 15.5)
h('Cálculo del importe')
p('Subtotal de repuesto = cantidad × precio unitario. Total del presupuesto = suma de repuestos + suma de mano de obra. El cálculo se realiza en el servidor con valores decimales y se presenta en guaraníes. Un precio acordado en el presupuesto no modifica el precio general del catálogo.')
h('Aprobación o rechazo')
p('Con la orden pendiente de aprobación, Recepción registra la respuesta comunicada por el cliente, la fecha, el canal y las observaciones. Una aprobación lleva la orden a PRESUPUESTO_APROBADO; un rechazo registra el presupuesto como rechazado y cancela la orden. La respuesta del cliente se obtiene por atención presencial, teléfono o mensaje, fuera de la consulta QR.')

page('10. Seña y registro de abonos')
p('Antes de empezar el trabajo se exige una seña mínima equivalente al 50% del presupuesto aprobado. Recepción o Administración registra cada abono, su medio de pago, la referencia cuando corresponde y las observaciones. El sistema conserva fecha y responsable.')
table(['Concepto', 'Ejemplo en guaraníes'], [('Presupuesto aprobado', 'Gs. 400.000'), ('Seña mínima: 50%', 'Gs. 200.000'), ('Primer abono recibido', 'Gs. 100.000'), ('Importe adicional para habilitar reparación', 'Gs. 100.000'), ('Saldo después de cubrir la seña', 'Gs. 200.000')], [10, 6.6])
h('Controles aplicados')
p('Se admiten varios abonos hasta completar la seña o el total. El importe debe ser positivo y no puede superar el saldo permitido. Los medios disponibles son efectivo, transferencia y tarjeta. Reenviar la misma operación no duplica el cobro porque cada envío lleva una clave única.')
p('La reparación, el paso a control y el consumo de materiales verifican la condición de seña. El presupuesto debe estar aprobado y la suma recibida debe alcanzar el mínimo calculado. No basta con escribir una observación indicando que el cliente pagó.')
h('Alcance del registro')
p('Se trata de un registro manual de importes recibidos: la aplicación no comprueba transferencias ni procesa tarjetas. El documento interno muestra abonos y saldo. El cobro del remanente antes de entregar forma parte del procedimiento de Recepción; en esta versión no existe un bloqueo automático de entrega por saldo pendiente ni un módulo para anular pagos o registrar devoluciones.')

page('11. Repuestos e inventario')
p('El catálogo contiene código único, nombre, categoría, descripción, costo, precio de venta, stock y stock mínimo. Los repuestos cuyo stock es menor o igual al mínimo se incluyen en las alertas. Administración y Técnico pueden gestionar existencias; Recepción puede consultar disponibilidad.')
image('inventario.png', 'Figura 3. Catálogo de repuestos y control de existencias.', 15.5)
h('Movimientos')
p('El stock inicial produce una entrada. Las reposiciones se registran como ENTRADA y las bajas administrativas como AJUSTE_SALIDA, indicando un motivo. La salida por reparación queda vinculada a la orden, al repuesto, a la cantidad, al usuario y a la fecha.')
h('Consumo durante la reparación')
p('Agregar un material al presupuesto no reserva ni descuenta existencias. Durante EN_REPARACION, con presupuesto aprobado y seña cubierta, se confirma el consumo. El sistema verifica disponibilidad y descuenta en una transacción. Un concepto ya consumido no puede descontarse otra vez ni modificarse como si continuara pendiente.')
p('Si el stock resulta insuficiente, la operación se revierte y no deja salidas parciales. La cancelación de una reparación no devuelve automáticamente materiales utilizados: una devolución física requiere el movimiento correspondiente.')

page('12. Control de calidad y entrega')
h('Verificación del trabajo')
p('Terminada la reparación y registrado el consumo de materiales, el técnico lleva la orden a EN_CONTROL_CALIDAD. Completa las pruebas realizadas, el resultado y las observaciones. La aprobación permite marcar LISTO_ENTREGA y genera la fecha de finalización.')
image('calidad.png', 'Figura 4. Verificación técnica previa a la entrega.', 15.5)
h('Cuando el resultado no es satisfactorio')
p('El equipo vuelve a EN_REPARACION. La aprobación de calidad anterior queda invalidada, de modo que un trabajo adicional requiere una nueva verificación. El historial conserva el cambio de etapa y las observaciones registradas.')
h('Retiro del equipo')
p('Recepción revisa el documento interno, los pagos y el saldo. Después identifica a quien retira e ingresa nombre, documento y observaciones de entrega. El sistema registra al usuario que entrega y la fecha, y cambia la orden a ENTREGADO. No se admite marcar la entrega desde un selector de estado sin esta constancia.')
p('La entrega exige que la orden esté lista y que los materiales presupuestados tengan su consumo registrado. Las órdenes entregadas y canceladas quedan cerradas para las modificaciones habituales del circuito.')

page('13. Facturación interna')
p('Administración y Recepción pueden preparar un documento interno asociado a la orden. Incluye identificación del documento, cliente, detalle de conceptos, cantidades, precios, total, abonos y saldo. El diseño permite imprimirlo en tamaño A4 o guardarlo como PDF mediante el navegador.')
image('factura.png', 'Figura 5. Presentación del documento interno de servicio.', 10.5)
h('Edición y cálculo')
p('Los conceptos se revisan antes de imprimir. Los subtotales y el total se calculan en el servidor; se rechazan importes negativos o no válidos y cantidades incorrectas. El total no puede reducirse por debajo de los importes ya recibidos. Los cambios deben guardarse antes de habilitar nuevamente la impresión.')
h('Identificación del documento')
p('La numeración visible utiliza el prefijo INT y el año. El documento se identifica como factura interna y SIN VALIDEZ FISCAL. No posee timbrado, no calcula una liquidación tributaria y no constituye una factura electrónica ni un comprobante autorizado por DNIT.')

page('14. Seguimiento mediante QR')
p('Cada orden dispone de un token UUID único. Desde el detalle se genera un QR en formato SVG y se ofrece una vista imprimible. El código contiene la dirección del portal público correspondiente a esa orden.')
image('movil.png', 'Figura 6. Consulta pública del estado desde un teléfono.', 5.5)
h('Información disponible')
p('La consulta muestra número de orden, tipo, marca y modelo del equipo, estado actual y fechas disponibles. El historial público presenta cambios de estado, sin las observaciones internas ni la identidad del personal. La página se actualiza cada 60 segundos y también permite recargar manualmente.')
p('No se muestran documento, teléfono, dirección o correo del cliente; tampoco diagnósticos internos, presupuestos, pagos ni información privada del técnico. No se requiere iniciar sesión. El enlace debe conservarse con cuidado: quien lo posee puede consultar ese estado.')
h('Condición de acceso')
p('En la red local, el servidor y el teléfono deben estar conectados a la misma red y el QR debe utilizar la dirección de la computadora principal. La dirección 127.0.0.1 solo sirve para consultar desde esa misma computadora.')

page('15. Dashboard y navegación')
p('El dashboard de Administración resume los registros existentes en SQLite. Presenta totales de clientes, equipos y órdenes, distribución por estados, órdenes recientes y alertas de stock bajo. Los valores se consultan al cargar la página; no son cifras fijas de la interfaz.')
image('dashboard.png', 'Figura 7. Panel de indicadores de Administración.', 15.5)
h('Uso del panel')
p('La distribución por estados permite reconocer acumulaciones en diagnóstico, aprobación, reparación o entrega. Las órdenes recientes facilitan el acceso a la atención actual y los avisos de inventario ayudan a identificar materiales que requieren reposición.')
h('Navegación por función')
p('El menú lateral agrupa módulos y accesos. Después del ingreso, Administración llega al panel general, Recepción a su espacio operativo y Técnico a las órdenes asignadas. Las tablas admiten búsqueda y las etiquetas permiten reconocer el estado de cada atención.')
p('Las pantallas adaptan su disposición al ancho disponible. En formularios se muestran confirmaciones y errores de validación. La interfaz utiliza Bootstrap, iconos y archivos estáticos locales para evitar que la presentación dependa de una conexión a servicios externos.')

page('16. Arquitectura y tecnologías')
p('La aplicación utiliza una arquitectura por módulos sobre Flask. El navegador envía solicitudes HTTP; las rutas verifican sesión y permisos, validan la operación y consultan los modelos. Las plantillas generan la respuesta HTML y SQLAlchemy gestiona la persistencia en SQLite.')
table(['Capa', 'Responsabilidad'], [('Presentación', 'Plantillas Jinja, HTML, CSS, Bootstrap e interacciones JavaScript.'), ('Aplicación', 'Rutas Flask, formularios y espacios de trabajo por rol.'), ('Reglas de negocio', 'Transiciones, permisos, importes, seña y validaciones compartidas.'), ('Persistencia', 'Modelos SQLAlchemy, relaciones y transacciones.'), ('Ejecución', 'Waitress, configuración local y detección de dirección de red.')], [4, 12.6])
table(['Tecnología', 'Uso en el proyecto'], [('Python 3.13', 'Lenguaje de implementación.'), ('Flask 3.1.0', 'Aplicación web y organización de rutas.'), ('SQLAlchemy 2.0.38 / Flask-SQLAlchemy 3.1.1', 'Modelado y acceso a datos.'), ('SQLite', 'Base relacional contenida en un archivo local.'), ('Flask-Login / Flask-WTF', 'Sesiones, autenticación y protección CSRF.'), ('qrcode / Pillow', 'Generación y apoyo al tratamiento de códigos QR.'), ('Waitress 3.0.2', 'Servidor de la aplicación en Windows.'), ('python-dotenv / tzdata', 'Configuración de entorno y zona horaria.')], [7.3, 9.3])
p('La función create_app centraliza la creación de la aplicación y el registro de módulos. Los recursos de interfaz se sirven desde app/static; las vistas se organizan en app/templates. El proyecto mantiene separadas las operaciones normales y los scripts administrativos.')

page('17. Modelo de datos: estructura central')
p('El esquema actual comprende 17 tablas. Los modelos SQLAlchemy son la fuente del esquema y las conexiones SQLite habilitan la verificación de claves foráneas.')
table(['Tabla', 'Datos principales', 'Relaciones'], [
('roles', 'Identificador, nombre y descripción.', 'Un rol tiene varios usuarios.'),
('users', 'Usuario, correo, hash, nombre, apellido, rol y actividad.', 'Crea órdenes y registra operaciones.'),
('clients', 'Documento único, identidad y datos de contacto.', 'Un cliente tiene equipos y órdenes.'),
('equipment', 'Tipo, marca, modelo, serie, condición, accesorios y notas.', 'Pertenece a un cliente; admite varias órdenes.'),
('orders', 'Número y token únicos, falla, prioridad, estado y fechas.', 'Relaciona cliente, equipo, creador y técnico.'),
('order_status_history', 'Estado anterior/nuevo, observación, fecha, usuario y rol.', 'Varias entradas por orden.'),
('parts', 'Código, nombre, categoría, costo, venta y existencias.', 'Se utiliza en presupuestos y movimientos.'),
('inventory_movements', 'Tipo, cantidad, motivo, fecha y responsable.', 'Repuesto y orden cuando corresponde.')], [3.7, 6.7, 6.2])
h('Cardinalidades principales')
p('Rol 1:N Usuario. Cliente 1:N Equipo. Cliente 1:N Orden. Equipo 1:N Orden. Usuario 1:N Órdenes creadas y 1:N Órdenes asignadas. Orden 1:N Historial. Repuesto 1:N Movimientos.')
h('Integridad')
p('Las claves primarias identifican los registros y las claves foráneas sostienen sus vínculos. Se utilizan restricciones de unicidad para usuario, correo, documento, número de orden, token y código de repuesto. Las validaciones de aplicación complementan el esquema, por ejemplo al comprobar que el equipo pertenece al cliente elegido.')

page('18. Modelo de datos: taller y administración')
table(['Tabla', 'Contenido y relación'], [
('diagnostics', 'Hallazgos, solución, notas, técnico y fecha. Un diagnóstico por orden.'),
('budgets', 'Totales, estado, decisión, canal y notas. Un presupuesto por orden; asociado al diagnóstico.'),
('order_parts', 'Repuesto, cantidad, precio, subtotal y marca de consumo. Varios conceptos por presupuesto.'),
('order_labor', 'Descripción e importe del trabajo. Varios conceptos por presupuesto.'),
('quality_controls', 'Pruebas, aprobación, observaciones, técnico y fecha. Un registro vigente por orden.'),
('deliveries', 'Receptor, documento, observaciones, usuario y fecha. Una entrega por orden.'),
('invoices', 'Número interno, cliente, notas, creador y fecha. Un documento por orden.'),
('invoice_items', 'Descripción, cantidad y precio unitario. Varios conceptos por documento.'),
('order_payments', 'Importe, medio, referencia, responsable, fecha y clave única del envío. Varios pagos por orden.')], [4.2, 12.4])
h('Relación del circuito de servicio')
p('La orden es el eje del modelo. Su diagnóstico fundamenta el presupuesto; este reúne materiales y mano de obra. Los abonos se relacionan con la orden y habilitan el inicio del trabajo. Los consumos vinculan presupuesto e inventario. El control y la entrega completan el recorrido técnico y administrativo.')
h('Importes y fechas')
p('Los importes utilizan columnas Numeric con dos decimales y cálculos Decimal en Python. Los totales se obtienen a partir de los conceptos guardados, sin confiar en el total enviado por el navegador. Las fechas de operaciones son generadas en el servidor; las estimaciones se ingresan como fecha de calendario.')
p('Las relaciones de uno a uno se respaldan con claves únicas sobre la orden. Las reglas de borrado del modelo combinan restricciones y dependencias; la interfaz habitual conserva las órdenes cerradas para su consulta.')

page('19. Seguridad y protección de información')
h('Autenticación y autorización')
p('El inicio de sesión valida credenciales y actividad de la cuenta. Las contraseñas se transforman mediante las funciones de hash de Werkzeug; no se almacenan en texto visible. Los permisos se comprueban en el servidor y una solicitud directa a una función no autorizada se rechaza aunque se conozca su dirección.')
p('La intervención técnica exige que la orden esté asignada al usuario, salvo Administración. Las acciones comerciales y financieras se reservan a ADMIN y COMERCIAL. La administración de cuentas pertenece a ADMIN. La desactivación impide continuar utilizando las rutas protegidas.')
h('Protección de formularios y respuestas')
p('Los formularios incorporan protección CSRF. Se validan campos, cantidades e importes y se limita el tamaño de las solicitudes. Las cookies de sesión utilizan HttpOnly y SameSite=Lax. Las respuestas incluyen medidas para evitar interpretación incorrecta de contenido y marcos externos.')
h('Separación entre vista pública e interna')
p('El portal QR consulta una orden por token y selecciona únicamente los datos autorizados. Se envían cabeceras para no almacenar la consulta en caché y para desalentar la indexación. El token funciona como un enlace de acceso: no equivale a una autenticación adicional del propietario.')
h('Uso previsto')
p('El arranque local utiliza Waitress sin depurador y admite direcciones privadas asignadas a la computadora. Para un uso fuera de la red de confianza serían necesarios HTTPS, gestión de acceso y una revisión de seguridad específica. No se han implementado segundo factor, recuperación de contraseña por correo ni revocación de enlaces QR desde la interfaz.')

page('20. Instalación y puesta en marcha')
h('Requisitos del equipo principal')
p('Windows, Python 3.13, espacio para el proyecto y su base de datos, y un navegador actualizado. La primera instalación necesita acceso a las dependencias de Python; el uso normal funciona con los recursos locales del proyecto.')
h('Preparación inicial')
steps(['Abrir la carpeta del proyecto y ejecutar PREPARAR_SISTEMA.bat.', 'El procedimiento crea el entorno virtual si no existe e instala requirements.txt.', 'preparar.py crea .env desde .env.example solamente si no existe y genera una clave aleatoria.', 'init_db.py crea las tablas y los tres roles; si no hay administrador solicita una contraseña inicial.', 'Iniciar el sistema y crear las cuentas de Recepción y Técnico desde Administración.'])
h('Ejecución habitual')
p('Ejecutar INICIAR_SISTEMA.bat o INICIAR_RED_LOCAL.bat y mantener abierta la consola. Ambos detectan la dirección de red y muestran la URL para ingresar. La base no se reinicializa al arrancar. Para detener el servidor se utiliza Ctrl+C.')
h('Comandos equivalentes en PowerShell')
code(['python -m venv .venv', '.\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt', '.\\.venv\\Scripts\\python.exe preparar.py', '.\\.venv\\Scripts\\python.exe init_db.py', '.\\.venv\\Scripts\\python.exe run.py'])
p('Para uso exclusivo en la computadora principal:')
code(['.\\.venv\\Scripts\\python.exe red_local.py --local'])
p('En ese modo se accede mediante http://127.0.0.1:5000 y el QR no sirve para otro dispositivo. No se deben distribuir .env ni archivos de credenciales junto con la documentación.')

page('21. Operación desde varios dispositivos')
p('Una sola computadora ejecuta el servidor y conserva SQLite. Los demás equipos utilizan el navegador para acceder a esa misma aplicación. No se necesita instalar Python ni copiar la base de datos en la computadora del técnico o en el teléfono.')
table(['Dispositivo', 'Función durante la presentación'], [('Computadora principal', 'Ejecuta el servidor y abre una sesión de Recepción o Administración.'), ('Segunda computadora', 'Abre la URL del servidor e ingresa con la cuenta del Técnico.'), ('Teléfono', 'Escanea el QR y consulta el estado público sin iniciar sesión.')], [5.2, 11.4])
h('Preparación de la red')
steps(['Conectar las dos computadoras y el teléfono a la misma red Wi-Fi o red local.', 'Ejecutar INICIAR_RED_LOCAL.bat en la computadora principal.', 'Copiar la dirección que aparece en la consola, con formato http://IP_PRIVADA:5000.', 'Abrir esa dirección en la segunda computadora y verificar el inicio de sesión.', 'Crear o abrir la orden en la dirección de red y mostrar su QR.', 'Escanear desde el teléfono y comprobar que aparece el estado del equipo.'])
h('Cambios de dirección')
p('La IP puede cambiar al pasar de la casa a la universidad. El arranque vuelve a detectarla y actualiza la dirección usada para generar los QR durante esa ejecución. Se deben recargar las pantallas y volver a generar o imprimir el código cuando cambie la dirección; un QR ya impreso conserva su enlace anterior.')
h('Si otro dispositivo no conecta')
p('Comprobar que el servidor siga encendido, que todos usen la misma dirección y que la red no aísle a sus clientes. Si Windows solicita acceso, habilitar únicamente la red privada. Cuando sea necesario, la regla de firewall debe limitar TCP 5000 a la subred local. No se requiere abrir puertos del router ni publicar el sistema en Internet.')

page('22. Verificación y pruebas')
p('La suite automatizada se ejecutó en el entorno virtual del proyecto el 2 de noviembre de 2026 mediante pytest. Resultado: 54 pruebas aprobadas en 52,29 segundos. Las pruebas utilizan bases temporales y no requieren vaciar los registros operativos.')
code(['.\\.venv\\Scripts\\python.exe -m pip install -r requirements-dev.txt', '.\\.venv\\Scripts\\python.exe -m pytest -q'])
table(['Área', 'Verificaciones incluidas'], [('Acceso', 'Autenticación, roles, módulos y restricciones del técnico.'), ('Registros', 'Clientes, documentos numéricos, equipos, propiedad y limpieza de formularios.'), ('Órdenes', 'Estados, historial, diagnóstico y condiciones para avanzar.'), ('Presupuesto', 'Edición de conceptos, cálculo, aprobación y rechazo.'), ('Seña', 'Mínimo del 50%, abonos parciales, validaciones y no duplicación del envío.'), ('Inventario', 'Consumo único, disponibilidad, reversión e integridad del stock.'), ('Cierre', 'Calidad, retorno a reparación, entrega y documento interno.'), ('Datos y red', 'Persistencia, migración aditiva, zona horaria y configuración de IP.'), ('Consulta pública', 'Generación QR y separación de datos privados.')], [3.3, 13.3])
h('Comprobaciones de interfaz')
p('El proyecto incluye recorridos de navegador para el circuito completo y una revisión de enlaces, consulta móvil e impresión. Las capturas de este documento proceden de las pantallas del sistema. La suite automatizada no representa una certificación de seguridad ni una prueba de carga masiva.')
h('Criterio de aceptación')
p('Una atención completa debe poder iniciarse en Recepción, continuar con el técnico asignado, exigir aprobación y seña, descontar materiales una sola vez, aprobar calidad y registrar la entrega. El teléfono debe reflejar los cambios públicos sin acceder a datos internos.')

page('23. Casos de uso para la presentación')
p('El catálogo y las situaciones precargadas permiten revisar distintos puntos del circuito. Los datos de carga inicial son ilustrativos y no representan un padrón verificado de clientes. También es posible crear una atención nueva y completar el proceso con las cuentas de cada rol.')
table(['Situación', 'Qué permite comprobar'], [('Recibida', 'Cliente, equipo, falla, asignación y QR desde el ingreso.'), ('En diagnóstico', 'Responsabilidad técnica y registro de hallazgos.'), ('Pendiente de aprobación', 'Presupuesto terminado a la espera de decisión.'), ('Rechazada y cancelada', 'Registro de rechazo y cierre sin reparación.'), ('Aprobada sin seña', 'Bloqueo del inicio del trabajo hasta cubrir el 50%.'), ('En reparación', 'Abonos suficientes y consumo de materiales.'), ('En control de calidad', 'Pruebas y resultado previo a la finalización.'), ('Lista para entrega', 'Equipo terminado, documento interno y saldo.'), ('Entregada', 'Historial completo y constancia de retiro.')], [5.6, 11])
h('Secuencia recomendada')
p('Comenzar con Recepción registrando cliente, equipo y orden. Continuar en la segunda computadora con el diagnóstico del Técnico. Volver a Recepción para presupuesto, aprobación y seña. Regresar al Técnico para reparar, consumir materiales y aprobar calidad. Cerrar en Recepción mostrando el documento y la entrega. Durante el recorrido, actualizar la consulta QR en el teléfono.')
p('GUIA_INICIO.md contiene el procedimiento por rol y GUIA_CASOS.md detalla cómo revisar cada situación. El catálogo y los casos se cargan con scripts separados e idempotentes; no vuelven a cargarse automáticamente con cada arranque.')

page('24. Mantenimiento, límites y conclusiones')
h('Persistencia y respaldo')
p('La base operativa se encuentra en instance/serviciotecnico.db. Usuarios, clientes, equipos, órdenes y operaciones permanecen allí después de reiniciar. Para una copia manual consistente se debe detener el servidor antes de copiar el archivo. La recuperación se realiza con el servidor detenido y conservando previamente la base que se reemplazará.')
p('La inicialización crea tablas faltantes sin borrar registros. Los cambios aditivos de esquema previstos por app/database.py crean una copia con la API de respaldo de SQLite antes de modificar la estructura. Los respaldos deben protegerse porque contienen información y hashes de cuentas.')
h('Límites actuales y mejoras posibles')
p('La solución está orientada a una instalación local. No incorpora pagos en línea, facturación fiscal, aprobación remota del presupuesto, notificaciones automáticas, devolución de abonos ni un inventario de herramientas. El cobro total antes de entregar sigue siendo una comprobación operativa de Recepción. Tampoco existe un historial de versiones del diagnóstico o del presupuesto aprobado.')
p('Las mejoras prioritarias serían reforzar el cierre por saldo, incorporar devoluciones autorizadas, notificaciones y aprobación autenticada del cliente, implementar migraciones versionadas y evaluar otra base de datos si aumenta la concurrencia. La publicación externa requeriría infraestructura y controles adicionales.')
h('Conclusiones')
p('UNINORTE TECH reúne en una misma atención la identificación del equipo, la evaluación técnica, la autorización económica y el trabajo realizado. La separación de funciones permite que Recepción y Técnico participen en el mismo proceso sin compartir credenciales. El historial, el control de stock y la consulta QR aportan continuidad y visibilidad al servicio.')
h('Referencias del proyecto')
p('Documentacion_proyecto_UNINORTE.pdf, edición del 1 de noviembre de 2026: documento de referencia funcional. Código y pruebas de PROYECTOS_INFORMATICOS: versión local revisada el 2 de noviembre de 2026. Guías de operación: README.md, GUIA_INICIO.md, GUIA_CASOS.md y GUIA_RED_LOCAL.md.')

page('Anexo. Organización técnica y rutas')
table(['Archivo o carpeta', 'Responsabilidad'], [('app/__init__.py', 'Creación de la aplicación y registro de módulos.'), ('app/config.py · app/database.py', 'Configuración SQLite e inicialización segura del esquema.'), ('app/models/', 'Entidades, relaciones y cálculos vinculados a datos.'), ('app/services.py · app/timeutils.py', 'Permisos, estados, validaciones y tratamiento de fechas.'), ('app/modules/', 'Autenticación, gestión, órdenes, taller, portal y espacios de trabajo.'), ('app/templates/ · app/static/', 'Pantallas, estilos, iconos y recursos locales.'), ('run.py · red_local.py · network_config.py', 'Arranque, servidor Waitress y dirección de red.'), ('preparar.py · init_db.py', 'Configuración inicial, tablas, roles y cuenta administradora.'), ('tests/ · scripts/', 'Verificación y operaciones de mantenimiento separadas.')], [7.1, 9.5])
table(['Ruta principal', 'Función'], [('/login', 'Ingreso de usuarios.'), ('/ · /administracion', 'Dashboard y administración.'), ('/administracion/usuarios', 'Administración de cuentas.'), ('/recepcion · /tecnico', 'Espacios de trabajo por función.'), ('/clientes/ · /equipos/ · /ordenes/', 'Listados y acceso a detalles.'), ('/gestion/<seccion>', 'Altas y edición de entidades autorizadas.'), ('/ordenes/<id>', 'Detalle y acciones de la atención.'), ('/ordenes/<id>/factura', 'Documento interno editable e imprimible.'), ('/ordenes/<id>/qr', 'Comprobante de seguimiento imprimible.'), ('/consulta/<token>', 'Consulta pública por enlace único.')], [8, 8.6])
p('Las acciones de diagnóstico, presupuesto, pagos, consumo, calidad y entrega se procesan mediante rutas POST específicas de la orden. Las plantillas contienen enlaces y formularios hacia esas operaciones; el portal público se limita a la consulta.')

OUT.mkdir(exist_ok=True)
doc.core_properties.title = 'UNINORTE TECH — Documentación del proyecto'
doc.core_properties.subject = 'Sistema de Gestión y Trazabilidad de Servicio Técnico'
doc.core_properties.author = 'Helen Dure; Guillermo Martins; Gabriela Vasso; Mariza Valdez'
doc.core_properties.keywords = 'UNINORTE, servicio técnico, trazabilidad, Flask, SQLite'
doc.core_properties.comments = ''
headings = [para.text for para in doc.paragraphs if para.style.name == 'Heading 1'][1:]
toc_para = next(para for para in doc.paragraphs if para._p.xpath('.//w:fldSimple'))
for number, title in enumerate(headings, 3):
    item = toc_para.insert_paragraph_before(f'{title}\t{number}')
    item.paragraph_format.tab_stops.add_tab_stop(Cm(16), WD_ALIGN_PARAGRAPH.RIGHT)
    item.paragraph_format.space_after = Pt(5)
    item.paragraph_format.line_spacing = 1
    for run in item.runs:
        run.font.size = Pt(10)
toc_para._p.getparent().remove(toc_para._p)
doc.save(OUT / 'UNINORTE_TECH_Documentacion.docx')
print(OUT / 'UNINORTE_TECH_Documentacion.docx')
