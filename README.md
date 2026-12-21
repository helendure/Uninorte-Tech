# UNINORTE TECH

Entrega final del 21 de diciembre de 2026: [informe](entrega_final/INFORME_FINAL_UNINORTE_TECH.pdf), [manual](entrega_final/MANUAL_USUARIO_UNINORTE_TECH.pdf) y [presentación](entrega_final/DEFENSA_FINAL_UNINORTE_TECH.pptx). Para publicar el código: [guía de GitHub](entrega_final/PUBLICAR_EN_GITHUB.md).

Proveedores, comparativa de precios, costos y reportes: [guía de uso](GUIA_PROVEEDORES_REPORTES.md).

Documentación actual: [informe PDF](entrega_final/INFORME_FINAL_UNINORTE_TECH.pdf) y [Word editable](entrega_final/INFORME_FINAL_UNINORTE_TECH.docx).

Primera instalación: ejecutar `PREPARAR_SISTEMA.bat`. Crea el entorno, configura SQLite y solicita una contraseña de administrador si todavía no existe esa cuenta. Para iniciar: ejecutar `INICIAR_SISTEMA.bat` o `INICIAR_RED_LOCAL.bat`. Ambos detectan automáticamente la IP y muestran la dirección para las computadoras y el celular.

La guía actual es **[GUIA_INICIO.md](GUIA_INICIO.md)**. Describe el circuito completo, desde la recepción hasta la entrega, separado por roles e incluyendo presupuesto, seña, reparación y cobros.

Las nueve órdenes cargadas y las instrucciones para revisar o continuar cada situación están en **[GUIA_CASOS.md](GUIA_CASOS.md)**.

Para usar Recepción en una computadora, Técnico en otra y consultar el QR desde un celular, seguir **[GUIA_RED_LOCAL.md](GUIA_RED_LOCAL.md)**.

## Archivos que se conservan

| Archivo o carpeta | Función |
|---|---|
| `app/` | Aplicación, modelos, pantallas y recursos locales |
| `instance/serviciotecnico.db` | Base de datos operativa |
| `instance/credenciales.txt` | Credencial privada de la cuenta Admin |
| `instance/respaldos/` | Copias de seguridad de datos y archivos retirados |
| `.env`, `.env.example` | Configuración local y ejemplo para instalación |
| `.venv/` | Entorno Python instalado |
| `run.py`, `INICIAR_SISTEMA.bat` | Inicio del servidor |
| `preparar.py`, `init_db.py`, `PREPARAR_SISTEMA.bat` | Preparación de una instalación; no cargan ejemplos |
| `red_local.py`, `INICIAR_RED_LOCAL.bat` | Arranque opcional en una red privada |
| `requirements.txt` | Dependencias de la aplicación |
| `requirements-dev.txt`, `tests/` | Dependencias y verificaciones de mantenimiento |
| `scripts/` | Carga idempotente del catálogo y operaciones administrativas de mantenimiento |

Para ejecutar las pruebas:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
```

Los datos usados por la suite de mantenimiento permanecen en `tests/`. El catálogo inicial se carga por separado mediante `scripts/cargar_catalogo.py`, no se ejecuta al iniciar el sistema y no duplica sus registros. Los respaldos históricos se conservan en `instance/respaldos/`.

No borrar `.env`, `.venv` ni la base de datos. Cerrar y volver a iniciar el servidor conserva los usuarios y registros.

## Seña antes de la reparación

Después de aprobar el presupuesto, Recepción o Administración debe abrir la orden y utilizar **Seña y abonos** para registrar el importe recibido, medio de pago y referencia opcional. El sistema guarda la fecha y el responsable.

Se exige al menos el **50% del presupuesto aprobado** para pasar a **EN_REPARACION** y registrar consumo de materiales. Se pueden acumular abonos; repetir el mismo envío no duplica un cobro. El registro es manual: no hay una pasarela ni una verificación bancaria automática. El resto no se exige automáticamente al entregar en esta versión.

Para un presupuesto de Gs. 200.000, la seña mínima es Gs. 100.000. El borrador muestra abonos registrados y saldo pendiente. No se registran pagos automáticamente ni se alteran los estados de las órdenes que ya habían avanzado antes de incorporar la regla.
