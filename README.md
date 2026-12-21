# UNINORTE TECH

Sistema web de gestión y trazabilidad de servicio técnico desarrollado con Python, Flask, SQLAlchemy y SQLite. Incluye clientes, equipos, órdenes, diagnósticos, presupuestos, abonos, inventario, proveedores, reportes y seguimiento mediante QR.

## Iniciar desde la terminal y utilizar varios dispositivos

### 1. Conectar los equipos

Conectar la computadora principal, la segunda computadora y el celular a la misma red local. Una sola computadora ejecuta el servidor y conserva la base de datos; los demás dispositivos acceden desde el navegador.

### 2. Iniciar el servidor en la computadora principal

Abrir PowerShell en la carpeta del proyecto. Si ya está preparado, ejecutar:

```powershell
.\.venv\Scripts\python.exe run.py
```

El programa detecta la IP privada y muestra la dirección que deben usar todos los dispositivos. Por ejemplo:

```text
UNINORTE TECH: http://192.168.1.20:5000
```

La dirección del ejemplo debe reemplazarse por la que aparezca en la consola. No es necesario activar el entorno virtual ni modificar `.env` para cada red. Mantener la terminal abierta y la computadora encendida. Para detener el servidor, presionar **Ctrl+C**.

Para consultar la dirección sin iniciar el servidor:

```powershell
.\.venv\Scripts\python.exe red_local.py --direccion
```

También se puede iniciar con `INICIAR_SISTEMA.bat` o `INICIAR_RED_LOCAL.bat`.

### 3. Ingresar desde la segunda computadora

Abrir en el navegador la dirección mostrada en la computadora principal e ingresar con el usuario Técnico u otro perfil habilitado. No ejecutar otro servidor ni copiar SQLite a ese equipo.

### 4. Consultar el estado desde el celular

1. En la computadora, abrir el sistema utilizando la dirección de red mostrada en la consola.
2. Abrir el detalle de una orden y mostrar su código QR.
3. Desde el celular conectado a la misma red, escanear el QR con la cámara y abrir el enlace.
4. Consultar el estado sin iniciar sesión. La página permite actualizar y se recarga periódicamente.

El QR debe apuntar a la IP de la computadora principal. **127.0.0.1 y localhost no sirven para acceder desde otro dispositivo.** Si se cambia de red o de IP, detener y volver a iniciar el servidor, recargar el detalle y utilizar el QR nuevo. Un QR ya impreso conserva su enlace anterior.

### Si no abre desde otro dispositivo

Comprobar que la consola siga abierta, que se haya escrito la URL completa con `http://` y `:5000`, y que todos los dispositivos compartan la misma red. Si Windows solicita acceso al servidor, permitirlo en la red privada de confianza. La red no debe aislar a sus dispositivos. No se necesita abrir puertos del router ni activar modo debug.

### Uso exclusivo en una computadora

```powershell
.\.venv\Scripts\python.exe red_local.py --local
```

En este modo se accede desde `http://127.0.0.1:5000` y no se habilita el acceso desde el celular o la otra computadora.

## Primera instalación

Ejecutar `PREPARAR_SISTEMA.bat`. Crea el entorno virtual, instala dependencias, prepara `.env` e inicializa SQLite. Si todavía no existe un administrador, solicita su contraseña inicial. Luego crear las cuentas de Recepción y Técnico desde Administración. Una instalación nueva no incluye los registros de la computadora original.

## Documentación

Documentos de entrega: [informe](entrega_final/INFORME_FINAL_UNINORTE_TECH.pdf), [manual](entrega_final/MANUAL_USUARIO_UNINORTE_TECH.pdf), [presentación PowerPoint](entrega_final/DEFENSA_FINAL_UNINORTE_TECH.pptx) y [presentación PDF](entrega_final/DEFENSA_FINAL_UNINORTE_TECH.pdf).

Proveedores, comparativa de precios, costos y reportes: [guía de uso](GUIA_PROVEEDORES_REPORTES.md).

La guía actual es **[GUIA_INICIO.md](GUIA_INICIO.md)**. Describe el circuito completo, desde la recepción hasta la entrega, separado por roles e incluyendo presupuesto, seña, reparación y cobros.

Las instrucciones para revisar las situaciones de atención están en **[GUIA_CASOS.md](GUIA_CASOS.md)**. Los registros disponibles dependen de la base local.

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
