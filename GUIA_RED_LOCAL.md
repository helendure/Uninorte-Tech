# Recepción, técnico y cliente en dispositivos distintos

## Cómo se conectan

| Dispositivo | Qué se ejecuta | Cómo se utiliza |
|---|---|---|
| Computadora principal | Servidor y base SQLite; también un navegador | Ingresar como Recepción y cargar clientes, equipos y órdenes. |
| Segunda computadora | Navegador | Abrir la dirección de la computadora principal e ingresar como técnico. |
| Celular | Cámara y navegador | Escanear el QR y consultar el estado sin iniciar sesión. |

Todos trabajan sobre la misma aplicación y la misma base de datos, ubicada en la computadora principal. La segunda computadora no necesita Python ni una copia de la base.

## 1. Conectar los dispositivos

Conectar ambas computadoras y el celular a la misma red Wi-Fi. La computadora principal también puede estar conectada por cable al mismo router. Si se utiliza una zona Wi-Fi del celular, conectar ambas computadoras a esa zona y verificar que permita comunicación entre dispositivos.

## 2. Consultar la IP de la computadora principal

En PowerShell ejecutar:

```powershell
ipconfig
```

Buscar **Dirección IPv4** del adaptador conectado. No usar la puerta de enlace ni la IP de la segunda computadora.

En la revisión actual, la IP es **10.10.225.198**. La dirección del sistema es:

**http://10.10.225.198:5000**

La IP puede cambiar cuando cambia la red. En ese caso repetir este paso y utilizar la nueva dirección en los demás dispositivos.

## 3. Iniciar el servidor en la computadora principal

Si la dirección ya responde, utilizar la instancia existente. Para iniciarlo en otra ocasión:

1. Abrir `INICIAR_RED_LOCAL.bat` dentro del proyecto.
2. El archivo detecta automáticamente la IPv4 activa y muestra la dirección del sistema; no pide escribir la IP.
3. Mantener esa consola abierta.

Alternativa desde PowerShell en la carpeta del proyecto:

```powershell
.\.venv\Scripts\python.exe -X utf8 run.py
```

Ambos archivos `.bat` y `run.py` detectan la red actual y configuran los QR para esa ejecución. Si ya responde una instancia del sistema en esa dirección, muestran su URL y no crean otra. **No hace falta editar `.env`, `run.py` ni `app/config.py`.**

Para consultar la dirección sin iniciar otro servidor:

```powershell
.\.venv\Scripts\python.exe -X utf8 red_local.py --direccion
```

Si hay varias conexiones activas y necesitás elegir una en particular, podés indicarla manualmente:

```powershell
.\.venv\Scripts\python.exe -X utf8 red_local.py 10.10.225.198
```

El modo exclusivo para esta computadora sigue disponible con `python run.py --local`, usando el intérprete del entorno virtual.

Para detener el servidor iniciado en esa consola, presionar Ctrl+C. Conservar la computadora encendida, conectada a la red y sin suspensión durante la presentación.

## 4. Abrir Recepción en la computadora principal

1. Abrir **http://10.10.225.198:5000** en el navegador.
2. Ingresar con la cuenta de Recepción.
3. Registrar el cliente, su equipo y la OT.
4. Asignar la OT a la cuenta del técnico que se utilizará en el segundo equipo.

También en la computadora principal se utiliza la dirección de red para que el QR generado tenga el enlace correcto.

## 5. Abrir el técnico en la segunda computadora

1. Abrir el navegador y escribir **http://10.10.225.198:5000**.
2. Ingresar con la cuenta del técnico asignado.
3. Abrir **Mis órdenes asignadas**.
4. Abrir la OT y actualizarla según el proceso de `GUIA_INICIO.md`.

Cada computadora mantiene su propia sesión. Recepción y Técnico pueden permanecer ingresados al mismo tiempo, cada uno con su cuenta.

## 6. Abrir el seguimiento desde el celular

1. En la computadora principal, abrir el detalle de la OT.
2. Revisar el enlace debajo del QR. Debe empezar con **`http://10.10.225.198:5000/consulta/`**.
3. Escanear ese QR con la cámara del celular.
4. Abrir el enlace: debe aparecer el estado sin pedir usuario ni contraseña.
5. Cuando el técnico guarde un cambio, pulsar **Actualizar consulta** en el celular. También se recarga automáticamente cada 60 segundos.

Los QR impresos o incorporados en una presentación conservan la dirección que tenían al generarse. Si cambió la IP, abrir de nuevo el comprobante en el sistema y generar el QR actualizado; una imagen anterior no cambia por sí sola.

## 7. Si otro dispositivo no puede abrir la dirección

Primero comprobar que el servidor responda desde la computadora principal usando la dirección de red. Después comprobar el navegador de la segunda computadora y finalmente el celular.

| Situación | Revisión |
|---|---|
| No abre en la propia computadora | Revisar la consola del servidor, la IPv4 actual y el puerto 5000. |
| Abre en la principal, pero no en la segunda | Revisar red compartida y permiso de entrada de Windows para Python. |
| Windows pregunta por acceso de red | En una red de confianza, permitir Python en redes privadas. |
| La red está identificada como pública | Si es una red propia de confianza, revisar su perfil en Configuración de Windows → Red e Internet → propiedades de la conexión. |
| Red de invitados o institucional | Puede tener aislamiento entre dispositivos; usar una red de confianza que permita comunicación local. |
| El QR pide login | Comprobar que se escaneó el enlace `/consulta/…` del QR, no la dirección interna `/ordenes/…`. |
| El QR tiene la IP anterior o localhost | Abrir la aplicación desde la IP actual y volver a obtener el QR. |
| El técnico no ve la orden | Verificar que esté asignada a su cuenta. |

No desactivar el firewall. Si hace falta una regla de entrada, limitar TCP 5000 al perfil privado y a la subred local. No se necesita configurar puertos en el router ni publicar el sistema en Internet.

## Secuencia para la exposición

**Recepción en PC 1 crea la OT → Técnico en PC 2 la abre y actualiza → Celular actualiza el seguimiento QR.**

Después continuar el presupuesto, la autorización, la seña del 50%, la reparación, calidad y entrega según `GUIA_INICIO.md`.
