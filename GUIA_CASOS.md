# Guía de órdenes por situación

Abrir **Órdenes de Trabajo** y buscar el número indicado. Los estados y saldos cambiarán si continuás una atención; la carga no se ejecuta al iniciar el sistema.

| Orden | Cliente | Situación | Presupuesto |
|---|---|---|---:|
| OT-2026-00001 | Ana María González Benítez | Aprobada, reparada y entregada | Gs. 200.000 |
| OT-2026-00002 | Carlos Alberto Ferreira López | Presupuesto rechazado; orden cancelada | Gs. 245.000 |
| OT-2026-00003 | María José Benítez Duarte | Pendiente de aprobación | Gs. 350.000 |
| OT-2026-00004 | Juan Carlos López Vera | En diagnóstico | Sin preparar |
| OT-2026-00005 | Laura Patricia Martínez Rojas | Recibida | Sin preparar |
| OT-2026-00006 | Miguel Ángel Vera Acosta | Aprobada, esperando seña | Gs. 260.000 |
| OT-2026-00007 | Gabriela Raquel Fernández Ortiz | En reparación | Gs. 400.000 |
| OT-2026-00008 | Diego Armando Acosta González | En control de calidad | Gs. 120.000 |
| OT-2026-00009 | Natalia Beatriz Duarte Núñez | Lista para entregar | Gs. 300.000 |

## 1. Aprobada y finalizada — OT-2026-00001

**Equipo:** Lenovo IdeaPad 3. **Trabajo:** reemplazo de cargador y verificación de funcionamiento.

Como Recepción o Administración, abrir la orden y comprobar:

- Estado **ENTREGADO** y presupuesto **APROBADO**.
- Cargador por Gs. 150.000 y trabajo por Gs. 50.000.
- Seña de Gs. 100.000 anterior al inicio de reparación.
- Saldo de Gs. 100.000 recibido antes de entregar; saldo pendiente cero.
- Una unidad de cargador consumida y su movimiento de inventario.
- Control de calidad aprobado, finalización, constancia de entrega y responsable.
- Documento interno con total de Gs. 200.000 y abonos de Gs. 200.000.
- Historial completo desde recepción hasta entrega.

Abrir **Preparar borrador de factura** para consultar el documento e imprimirlo. Abrir la consulta QR para comprobar que el cliente ve el estado final y no los cobros ni las notas internas. Esta orden está cerrada para cambios técnicos.

## 2. Rechazada — OT-2026-00002

**Equipo:** HP Pavilion 15. **Problema:** varias teclas no responden.

Comprobar el diagnóstico, presupuesto de Gs. 245.000, decisión **RECHAZADO**, canal telefónico y constancia del cliente. El estado de la orden es **CANCELADO**.

No tiene señas, consumo de materiales, factura ni entrega. El teclado permanece en stock. El importe rechazado no es una deuda del cliente.

## 3. Pendiente de aprobación — OT-2026-00003

**Equipo:** Dell Inspiron 15. **Propuesta:** reemplazar almacenamiento e instalar el sistema.

El presupuesto tiene SSD SATA por Gs. 230.000 y trabajo por Gs. 120.000, total Gs. 350.000. No tiene pagos ni consumo.

Para continuar:

1. Ingresar como Recepción y abrir la orden.
2. Revisar los conceptos; todavía se pueden editar o eliminar.
3. Registrar **APROBADO** o **RECHAZADO**, canal y constancia de la decisión del cliente.
4. Si se aprueba, registrar al menos **Gs. 175.000** en **Seña y abonos**.
5. Ingresar con el técnico asignado, pasar a reparación y continuar el circuito de `GUIA_INICIO.md`.

Si se rechaza, la orden se cancela sin descontar el SSD.

## 4. En diagnóstico — OT-2026-00004

**Equipo:** Samsung Galaxy A32. **Falla informada:** la carga se interrumpe al mover el cable.

Ingresar como técnico asignado. La verificación está iniciada y el formulario de diagnóstico está disponible. Registrar hallazgos, solución propuesta, materiales necesarios y observaciones técnicas.

Después Recepción prepara el presupuesto; el técnico pasa a pendiente de aprobación. No iniciar reparación sin autorización y seña.

## 5. Recibida — OT-2026-00005

**Equipo:** Epson EcoTank L3250. **Falla informada:** no toma papel de la bandeja.

Recepción puede revisar los datos, técnico y fecha estimada. El técnico asignado debe abrirla desde su panel y pasar de **RECIBIDO** a **EN_DIAGNOSTICO** para comenzar la verificación.

Este caso permite recorrer el proceso desde su primera etapa. Todavía no tiene diagnóstico, presupuesto ni pagos.

## 6. Aprobada sin seña — OT-2026-00006

**Equipo:** Acer Aspire 5. **Trabajo aprobado:** ventilador, pasta térmica y servicio de refrigeración.

Total de Gs. 260.000; seña mínima de **Gs. 130.000**. No se registraron abonos ni se consumieron materiales.

Para comprobar el control:

1. Como técnico, intentar pasar a **EN_REPARACION**: debe informar que falta la seña.
2. Como Recepción, registrar el importe recibido en **Seña y abonos**.
3. Con al menos Gs. 130.000 registrados, volver como técnico y guardar el cambio a **EN_REPARACION**.
4. Registrar el consumo de ventilador y pasta térmica cuando se utilicen.

## 7. En reparación — OT-2026-00007

**Equipo:** ASUS VivoBook 15. **Trabajo:** instalar SSD NVMe y configurar el sistema.

Presupuesto de Gs. 400.000, con seña de Gs. 200.000. El SSD ya está consumido y registrado en inventario; saldo pendiente Gs. 200.000.

El técnico puede registrar avances. Repetir **Registrar consumo de repuestos** no debe volver a descontar el SSD. Para continuar, pasar a **EN_CONTROL_CALIDAD**, registrar el resultado y, si se aprueba, marcar **LISTO_ENTREGA**.

## 8. En control de calidad — OT-2026-00008

**Equipo:** Motorola Moto G60. **Trabajo:** restablecimiento y configuración del sistema.

Presupuesto de Gs. 120.000 y seña de Gs. 60.000. No se utilizaron repuestos. La reparación está realizada y falta el control funcional.

El técnico debe registrar encendido, estabilidad, reinicio y funciones del equipo. Si aprueba el control, puede marcar **LISTO_ENTREGA**. Si se rechaza, debe volver a reparación y realizar un nuevo control antes de marcar listo.

## 9. Lista para entregar — OT-2026-00009

**Equipo:** HP ProDesk 400. **Trabajo:** reemplazo de fuente ATX y verificación.

Total de Gs. 300.000, abono de Gs. 150.000 y saldo de **Gs. 150.000**. La fuente ya está consumida, el control está aprobado y existe el documento interno.

Para finalizar como Recepción:

1. Revisar el documento y los abonos.
2. Registrar los Gs. 150.000 restantes cuando se reciban.
3. Comprobar saldo cero y abrir el documento actualizado.
4. Imprimir o guardar como PDF.
5. En **Registrar entrega**, completar persona que retira, documento y observaciones.
6. Confirmar y comprobar **ENTREGADO** en el historial y en el QR.

## Documentos de los clientes

Los documentos se guardan como texto compuesto únicamente por dígitos, para conservar ceros iniciales. Las cédulas y los RUC no llevan puntos, espacios ni guiones en este sistema. Para un RUC, se ingresa también su último dígito.

La validación comprueba el formato numérico y los duplicados; no consulta registros de identidad ni valida la inscripción tributaria.

## Orden sugerido para revisar las pantallas

Primero consultar la 00001 finalizada y la 00002 rechazada. Después revisar la 00003 pendiente y la 00006 con la seña faltante. Por último continuar la 00008 o la 00009 para completar una atención sin tener que cargar todos los pasos desde cero.

La explicación íntegra del circuito por roles está en **GUIA_INICIO.md**.
