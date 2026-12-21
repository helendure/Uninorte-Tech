# Proveedores, precios y margen

## 1. Registrar proveedores

Ingresar como Administrador o Recepción / Comercial y abrir **Proveedores**. Cargar nombre o razón social, RUC numérico, contacto, teléfono, correo y dirección. Guardar. El listado permite buscar y editar; un proveedor inactivo conserva sus antecedentes pero no puede utilizarse para nuevas cotizaciones.

## 2. Comparar precios

Abrir **Comparativa de precios** y seleccionar el repuesto. Registrar una cotización por proveedor, con costo final unitario en guaraníes, fecha, vencimiento opcional y plazo de entrega. Incluir en el costo los cargos de compra que correspondan para comparar importes equivalentes.

La tabla destaca el menor costo vigente y muestra cuánto se diferencia cada opción. Actualizar la cotización del mismo proveedor y repuesto reemplaza su oferta vigente. No genera una compra ni una entrada de inventario.

## 3. Unificar el precio del catálogo

En la cotización elegida, pulsar **Definir venta**. Se puede ingresar la venta manualmente o calcularla con un margen objetivo sobre venta. Pulsar **Aplicar costo y venta**.

Con costo de Gs. 80.000 y margen objetivo del 20%, la venta será Gs. 100.000:

`Venta = costo / (1 - margen / 100)`

El margen sobre venta no equivale al recargo sobre costo. Agregar 20% a Gs. 80.000 da Gs. 96.000, cuyo margen sobre venta es 16,67%.

El catálogo es la referencia para los repuestos que se agregan a nuevos presupuestos. La aplicación guarda quién cambió costo y venta, cuándo y desde qué proveedor. Los presupuestos existentes conservan sus importes. En un presupuesto pendiente, **Actualizar precios desde catálogo** actualiza sus repuestos expresamente; no está permitido en un presupuesto aprobado o con materiales consumidos.

## 4. Registrar costos de una reparación

Al agregar mano de obra, ingresar el precio al cliente y su costo directo interno. Un costo cero significa que se registró sin costo directo adicional. Al agregar un repuesto se guardan el costo y la venta del catálogo de ese momento.

Desde **Costos y margen del presupuesto** o **Costos y márgenes → Revisar costos**, completar costos faltantes o corregir los documentados e indicar su motivo. Esta operación conserva el precio acordado, los pagos y las existencias y agrega una constancia al historial interno.

No se inventaron costos históricos. Las órdenes anteriores sin ese dato figuran como incompletas hasta que se registren. El costo actual del catálogo no se toma automáticamente como costo de una reparación anterior.

## 5. Consultar margen

Abrir **Costos y márgenes**, seleccionar pendientes, aprobados o entregados y filtrar las fechas. Para pendientes y aprobados se utiliza la fecha de creación del presupuesto; para entregados, la fecha de entrega.

- Margen bruto estimado en Gs. = presupuesto menos costos directos registrados.
- Margen porcentual = margen bruto / presupuesto × 100.
- Los costos incluyen materiales y costos internos de los trabajos.
- Los totales excluyen presupuestos con costos incompletos y órdenes canceladas.
- Las cifras representan importes presupuestados y costos registrados; no equivalen a cobros ni a ganancia neta. No incluyen alquiler, impuestos ni gastos generales.

## 6. Consultar componentes más utilizados

Abrir **Repuestos más utilizados**. El reporte ordena los componentes según unidades efectivamente consumidas en reparaciones y muestra el número de órdenes relacionadas. El período corresponde a la fecha del consumo en horario de Paraguay.

No cuenta stock inicial, ajustes de inventario ni materiales que solamente se presupuestaron. Las devoluciones no borran el consumo histórico. Administrador, Recepción y Técnico pueden consultar este reporte; proveedores, comparativas y márgenes están reservados a Administración y Recepción.

## 7. Aplicar la actualización

Detener el servidor con Ctrl+C y volver a ejecutar `INICIAR_SISTEMA.bat`. La aplicación respalda SQLite antes de agregar las tablas y columnas nuevas. No borrar ni reinicializar la base. Los proveedores y cotizaciones se cargan con los datos que el taller utilice; no se cargan automáticamente precios de mercado.
