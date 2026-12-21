# Guía operativa completa — UNINORTE TECH

El pedido de servicio se registra como una **orden de trabajo (OT)**. Cada ingreso de un equipo necesita una orden nueva, aunque el cliente o el equipo ya existan.

## 1. Inicio del sistema

Ejecutar `INICIAR_SISTEMA.bat` y abrir la dirección que muestra la consola. La IP se detecta automáticamente en cada red. Si el servidor ya responde, el iniciador lo informa sin crear otra instancia.

Para consultar desde un celular, PC y celular deben estar en la misma red. `INICIAR_RED_LOCAL.bat` también detecta la IP automáticamente. En ambas computadoras se utiliza la dirección mostrada para que los QR tengan el enlace accesible desde el celular.

Las cuentas se administran desde **Administración → Usuarios y permisos**. Las credenciales de la cuenta Admin están en `instance/credenciales.txt`. Mantener ese archivo privado.

## 2. Responsables

| Perfil | Responsabilidad |
|---|---|
| Administración | Usuarios, permisos, catálogo, existencias y supervisión de todo el proceso. Puede operar los tres módulos. |
| Recepción / Comercial | Clientes, equipos, apertura y asignación de órdenes, presupuesto, autorización del cliente, cobros, documento interno y entrega. |
| Técnico asignado | Verificación, diagnóstico, solución propuesta, reparación, consumo de materiales y control de calidad. |
| Cliente | Consulta pública del estado mediante QR. Comunica su decisión sobre el presupuesto a Recepción. |

## Base preparada

La base contiene 24 clientes, 23 equipos, 21 repuestos y nueve órdenes en distintas situaciones, descriptas en `GUIA_CASOS.md`. Los registros anteriores de clientes y equipos se conservaron. Para iniciar el circuito se puede abrir directamente una OT usando un cliente y un equipo existentes. Los números del dashboard cambian con cada nueva operación.

## 3. Secuencia completa

| Paso | Responsable | Operación | Estado de la orden |
|---|---|---|---|
| 1 | Administración | Verificar usuarios activos, repuestos, precios y stock | Todavía no existe |
| 2 | Recepción | Buscar al cliente; registrarlo si es nuevo | Todavía no existe |
| 3 | Recepción | Buscar su equipo; registrarlo si es nuevo | Todavía no existe |
| 4 | Recepción | Crear OT, registrar falla y asignar técnico | RECIBIDO |
| 5 | Recepción | Entregar el enlace o comprobante QR al cliente | RECIBIDO |
| 6 | Técnico | Abrir su orden y comenzar la verificación | EN_DIAGNOSTICO |
| 7 | Técnico | Registrar problema detectado, solución, materiales y herramientas propuestas | EN_DIAGNOSTICO |
| 8 | Recepción | Preparar presupuesto con mano de obra y materiales | EN_DIAGNOSTICO |
| 9 | Técnico | Enviar la orden para la autorización del cliente | PENDIENTE_APROBACION |
| 10 | Recepción | Comunicar presupuesto y registrar decisión del cliente | PRESUPUESTO_APROBADO o CANCELADO |
| 11 | Recepción | Registrar la seña recibida, mínimo 50% | PRESUPUESTO_APROBADO |
| 12 | Técnico | Iniciar reparación | EN_REPARACION |
| 13 | Técnico | Registrar consumo de materiales y trabajo realizado | EN_REPARACION |
| 14 | Técnico | Realizar y registrar control de calidad | EN_CONTROL_CALIDAD |
| 15 | Técnico | Marcar el equipo listo, si el control fue aprobado | LISTO_ENTREGA |
| 16 | Recepción | Preparar documento interno y comprobar importes | LISTO_ENTREGA |
| 17 | Recepción | Cobrar y registrar el saldo restante | LISTO_ENTREGA |
| 18 | Recepción | Imprimir el documento y registrar quién retira | ENTREGADO |
| 19 | Administración | Revisar indicadores, historial, cobros y movimientos | ENTREGADO |

## 4. Administración: preparar el trabajo

1. Ingresar como administrador.
2. Verificar que exista una cuenta **COMERCIAL** para cada persona de Recepción y una **TECNICO** para cada técnico.
3. Confirmar que estén activas. Un técnico inactivo no puede recibir nuevas asignaciones.
4. Abrir **Laboratorio & Repuestos** y revisar códigos, precios, stock actual y mínimos.
5. Registrar las entradas de mercadería desde **Entrada / ajuste de inventario**, indicando el motivo. No modificar stock creando otra vez el mismo repuesto.

Los clientes, equipos y repuestos existentes se pueden consultar desde sus listados. La carga inicial no crea órdenes: el recorrido comienza al abrir una OT.

## 5. Recepción: identificar al cliente

1. Ingresar con la cuenta de Recepción.
2. Abrir **Clientes** y buscar por nombre, apellido, documento o teléfono.
3. Si existe, abrir su ficha y verificar datos de contacto.
4. Si es nuevo, abrir **Registrar cliente**, completar los campos obligatorios y guardar.
5. No registrar nuevamente a una persona con el mismo documento.

La ficha permite consultar sus equipos y atenciones anteriores.

## 6. Recepción: identificar y recibir el equipo

1. Abrir **Equipos** y buscar por tipo, marca, modelo o serie.
2. Verificar que pertenezca al cliente correcto.
3. Si es nuevo, abrir **Registrar equipo** y seleccionar el propietario.
4. Registrar tipo, marca, modelo, serie si se dispone, estado físico, accesorios y observaciones.
5. Guardar. El formulario queda disponible para otro registro.

El estado físico y los accesorios deben describir lo recibido: carcasa, pantalla, cargador, cables y cualquier faltante.

## 7. Recepción: abrir y asignar la orden

1. Abrir **Crear orden**.
2. Seleccionar el cliente y un equipo de su propiedad.
3. Registrar la falla que informa el cliente, sin reemplazarla por un diagnóstico que todavía no se realizó.
4. Elegir prioridad, técnico activo y fecha estimada si corresponde.
5. Agregar las observaciones de recepción.
6. Guardar. Se abre el detalle con número de OT y estado **RECIBIDO**.
7. Revisar el propietario, equipo, falla, técnico e historial inicial.

Una operación posible con los registros cargados es seleccionar a **Ana María González Benítez**, documento `4600000`, con su **Lenovo IdeaPad 3**, serie `EQ-26-1001`, y registrar la falla “No enciende”.

## 8. Recepción: entregar el seguimiento QR

1. Desde la orden abrir **Imprimir QR** o copiar el enlace de seguimiento.
2. Compartirlo con el cliente correspondiente.
3. Si se abrirá desde un celular, comprobar que comience con la IP privada de la PC, no con `127.0.0.1`.

El cliente consulta número de orden, equipo, estado, fechas e historial público. No necesita cuenta. No ve contactos, observaciones internas, cobros ni importes, y no autoriza el presupuesto desde esa página.

## 9. Técnico: comenzar la verificación

1. Ingresar con la cuenta del técnico asignado.
2. Abrir **Mis órdenes asignadas** y seleccionar la OT.
3. En **Actualizar orden**, elegir **EN_DIAGNOSTICO**.
4. Agregar una observación de inicio y guardar.
5. Revisar el equipo y registrar los resultados en **Diagnóstico**.

El diagnóstico permite registrar:

- **Problema detectado y resultado:** hallazgos concretos de la revisión.
- **Solución propuesta:** trabajos necesarios y materiales sugeridos, con código y cantidad cuando sea posible.
- **Observaciones internas:** herramientas necesarias, comprobaciones, precauciones y detalles técnicos.

Para el caso de la notebook, una solución posible es “Reemplazar cargador compatible, revisar alimentación y comprobar encendido y carga”. Indicar el repuesto `REP-CARG-001`, cantidad 1, si la revisión confirma su compatibilidad. Las herramientas pueden anotarse como “multímetro y herramientas de apertura”.

Las herramientas reutilizables se describen en las observaciones; no existe un módulo separado de préstamo de herramientas. Los componentes que se van a consumir se presupuestan y luego se descuentan del inventario.

Revisar antes de pulsar **Registrar diagnóstico**: el modelo conserva un diagnóstico por orden. Información posterior se agrega como observación del historial.

## 10. Recepción: preparar el presupuesto

1. Ingresar como Recepción y abrir la misma OT.
2. Leer el diagnóstico y la solución propuesta por el técnico.
3. En **Presupuesto**, agregar cada trabajo con su descripción e importe.
4. Seleccionar los repuestos por código y nombre, indicar la cantidad y pulsar **Agregar repuesto**.
5. Comprobar disponibilidad, compatibilidad y precio.
6. Revisar subtotales y total. Si un concepto es incorrecto, utilizar **Editar** o **Eliminar** mientras esté pendiente.

Para el caso anterior:

| Concepto | Cantidad | Importe |
|---|---:|---:|
| Cargador para notebook Lenovo, `REP-CARG-001` | 1 | Gs. 150.000 |
| Reemplazo de cargador y comprobaciones de funcionamiento | 1 | Gs. 50.000 |
| **Total** | | **Gs. 200.000** |

Los importes se ingresan sin separadores de miles. Preparar el presupuesto no consume existencias.

## 11. Técnico: enviar a aprobación

1. El técnico asignado abre la OT.
2. Verifica que el presupuesto represente los materiales y trabajos propuestos.
3. En **Actualizar orden**, selecciona **PENDIENTE_APROBACION**.
4. Registra una observación y guarda.

Si se necesita revisar el diagnóstico antes de la decisión, la orden puede volver a **EN_DIAGNOSTICO**. Recepción no realiza las transiciones técnicas.

## 12. Recepción: registrar la decisión del cliente

1. Comunicar los trabajos, importe total y seña requerida al cliente.
2. Abrir el formulario de decisión del presupuesto.
3. Elegir **APROBADO** o **RECHAZADO** según la respuesta recibida.
4. Seleccionar el canal: **Presencial**, **Teléfono** o **Mensaje**.
5. Escribir la constancia de autorización o rechazo.
6. Pulsar **Registrar decisión**.

La aprobación pasa la orden a **PRESUPUESTO_APROBADO**. El rechazo la pasa a **CANCELADO**. Un presupuesto decidido ya no se edita desde el formulario.

Recepción registra la autorización: no decide por el cliente. La fecha, canal y responsable quedan registrados.

## 13. Recepción: recibir la seña del 50%

1. Abrir **Seña y abonos** dentro de la OT.
2. Verificar el total aprobado y la seña mínima calculada.
3. Registrar el importe recibido, medio de pago y referencia si corresponde.
4. Pulsar **Registrar abono recibido**.
5. Comprobar que figure el pago con fecha y responsable y que el requisito de seña esté cubierto.

Con un presupuesto de **Gs. 200.000**, la seña mínima es **Gs. 100.000**. Queda un saldo de **Gs. 100.000**.

Se pueden acumular abonos. El servidor impide iniciar reparación si no se cubre al menos el 50%. El registro es manual: no procesa ni verifica transferencias bancarias automáticamente.

## 14. Técnico: reparar y registrar materiales

1. Abrir la orden y confirmar presupuesto aprobado y seña cubierta.
2. Cambiar a **EN_REPARACION** y guardar.
3. Ejecutar el trabajo autorizado.
4. Pulsar **Registrar consumo de repuestos** cuando los materiales se utilicen en la reparación.
5. Comprobar que los conceptos queden marcados como consumidos.
6. Registrar el trabajo realizado en las observaciones y guardar.

Una unidad utilizada descuenta una unidad de stock y genera un movimiento **SALIDA_REPARACION**. Repetir el mismo consumo no vuelve a descontarlo. Si falta stock, la operación se rechaza sin guardar descuentos parciales.

## 15. Técnico: control de calidad

1. Pasar a **EN_CONTROL_CALIDAD** después de registrar los materiales.
2. En **Control de calidad**, describir las comprobaciones realizadas y su resultado.
3. Elegir **Aprobado** o **Rechazado**, agregar observaciones y guardar.
4. Si falla, volver a **EN_REPARACION**, corregir el problema y realizar un nuevo control.
5. Si está aprobado, pasar a **LISTO_ENTREGA**.

Para el cargador: comprobar encendido, funcionamiento conectado, carga de batería y estabilidad. Volver a reparación invalida la aprobación de calidad anterior. Para marcar listo se necesita una aprobación vigente.

## 16. Recepción: documento interno

1. Abrir la OT lista para entregar.
2. Pulsar **Preparar borrador de factura**.
3. Revisar los conceptos propuestos del presupuesto.
4. Verificar datos del cliente, cantidades, precios, total, abonos y saldo.
5. Guardar el documento.

La numeración se genera al guardar. Los cambios pendientes deben guardarse antes de imprimir. El total del documento no puede ser inferior a lo ya cobrado. El documento está identificado como **sin validez fiscal**.

## 17. Recepción: registrar el saldo

1. Comunicar al cliente que el equipo está disponible para retiro.
2. Revisar **Seña y abonos** y el saldo pendiente.
3. Registrar el importe restante cuando se recibe.
4. Comprobar que el saldo quede en cero.
5. Volver al documento interno y pulsar **Imprimir / Guardar PDF**.

Para el caso de Gs. 200.000: seña de Gs. 100.000 más saldo de Gs. 100.000. El documento muestra el total y los abonos registrados. En este circuito se verifica el saldo antes de entregar; el bloqueo automático implementado corresponde a la seña previa a reparación.

## 18. Recepción: entregar el equipo

1. Mostrar al cliente el funcionamiento y devolver los accesorios recibidos.
2. En **Registrar entrega**, completar persona que retira y documento.
3. Agregar observaciones de entrega.
4. Pulsar **Confirmar entrega**.
5. Comprobar el estado **ENTREGADO**, la fecha, responsable y constancia.
6. Actualizar el seguimiento público y verificar el estado final.

La orden debe estar **LISTO_ENTREGA** y sus materiales consumidos deben estar registrados. No se marca entregada desde un selector de estado sin completar la constancia. Las órdenes entregadas quedan cerradas para edición operativa.

## 19. Administración: cerrar el seguimiento

Revisar dashboard, orden e historial, documento interno, abonos recibidos y movimientos de materiales. Las cifras se actualizan al recargar y provienen de SQLite.

## Incidencias frecuentes

| Situación | Qué corresponde hacer |
|---|---|
| El cliente o equipo ya existe | Utilizar su registro; no duplicarlo. |
| El técnico no ve la OT en su panel | Revisar la asignación y que su cuenta esté activa. |
| Falta un repuesto en el presupuesto | Incorporarlo antes de registrar la decisión del cliente. |
| El presupuesto tiene un importe incorrecto | Editarlo mientras esté pendiente. |
| No permite iniciar reparación | Verificar diagnóstico, presupuesto aprobado y seña del 50%. |
| No permite consumir materiales | Verificar estado EN_REPARACION, seña cubierta y stock. |
| No permite pasar a calidad | Registrar el consumo de los componentes presupuestados. |
| No permite marcar listo | Registrar un control de calidad aprobado. |
| El cliente no aprueba | Registrar rechazo; la orden se cancela. |
| Se cancela con materiales ya utilizados | Revisar inventario y registrar el ajuste que corresponda con su motivo; no duplicar entradas. |
| El QR no abre en el celular | Revisar red, IP del servidor y que el QR no tenga localhost. |
| No permite registrar un cobro | Revisar autorización, importe, saldo y medio de pago. |

La base está en `instance/serviciotecnico.db`. No borrar ese archivo para comenzar otra atención: crear una orden nueva.
