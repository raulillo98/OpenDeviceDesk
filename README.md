# OpenDeviceDesk

Administrador gratuito y de código abierto para iPhone y iPad desde Windows.

OpenDeviceDesk ofrece una interfaz de escritorio para operaciones comunes de mantenimiento. Usa las utilidades abiertas de [libimobiledevice](https://github.com/libimobiledevice/libimobiledevice) y no requiere jailbreak.

> Proyecto independiente. No está afiliado, patrocinado ni aprobado por Apple.

## Funciones de esta versión

- Detectar dispositivos conectados por USB y mostrar nombre, modelo, versión de iOS/iPadOS y número de serie.
- Crear y restaurar copias de seguridad locales.
- Instalar archivos `.ipa` compatibles.
- Reiniciar el dispositivo.
- Exportar un informe de información del dispositivo a JSON.
- Ejecutarse como una aplicación de Windows con interfaz gráfica.

La compatibilidad depende de la versión de iOS/iPadOS, del emparejamiento del dispositivo y de las herramientas instaladas. Algunas funciones necesitan que el dispositivo esté desbloqueado y que se acepte **Confiar en este ordenador**.

## Requisitos

1. Windows 10 u 11 de 64 bits.
2. Apple Devices o iTunes instalado para disponer del controlador y servicio USB de Apple.
3. Las herramientas de Windows de `libimobiledevice` en el `PATH`, o una carpeta con estos ejecutables seleccionada desde la aplicación:
   - `idevice_id.exe`
   - `ideviceinfo.exe`
   - `idevicebackup2.exe`
   - `ideviceinstaller.exe`
   - `idevicediagnostics.exe`

La [guía del proyecto libimobiledevice para Windows](https://libimobiledevice.org/) explica cómo compilar sus herramientas con MSYS2. En Windows, `usbmuxd` no está totalmente soportado y se necesita Apple Mobile Device Support, que se instala con iTunes/Apple Devices.

## Descargar

Los ejecutables de Windows se publican en [Releases](https://github.com/raulillo98/OpenDeviceDesk/releases). Descarga `OpenDeviceDesk.exe`, instala Apple Devices o iTunes, conecta y desbloquea el dispositivo, y pulsa **Buscar dispositivos**.

## Ejecutar desde el código

Se requiere Python 3.11 o posterior con Tkinter. Desde la raíz del proyecto:

```powershell
python run.py
```

Para empaquetar localmente en un `.exe`:

```powershell
python -m pip install -r requirements-build.txt
python -m PyInstaller --noconfirm --clean --windowed --onefile --name OpenDeviceDesk run.py
```

El archivo resultante queda en `dist/OpenDeviceDesk.exe`. GitHub Actions lo genera y adjunta automáticamente a una Release al publicar una etiqueta `v*`.

## Alcance

OpenDeviceDesk cubre una selección de operaciones locales habituales. No sustituye todas las capacidades de Apple Configurator para Mac. El enrolamiento en Apple Business Manager/Apple School Manager, la supervisión corporativa completa, los blueprints, la activación sin conexión y la recuperación/revivificación de firmware dependen de servicios y flujos de Apple que no están implementados aquí.

Las copias de seguridad se guardan en la carpeta que elijas. OpenDeviceDesk no las sube a ningún servidor. Esta versión no ofrece un campo propio para contraseñas de copias cifradas, así que algunos respaldos protegidos pueden requerir una configuración adicional de la herramienta.

## Seguridad y privacidad

- Los datos de dispositivo solo se leen cuando eliges una acción.
- Los respaldos se escriben en la ruta local seleccionada.
- No se envían telemetría ni datos a OpenDeviceDesk.
- Una restauración reemplaza datos del dispositivo y requiere confirmación explícita.
- No se intenta quitar Activation Lock, omitir códigos ni eludir controles de administración.

Consulta [SECURITY.md](SECURITY.md) para reportar una vulnerabilidad.

## Contribuir

Las contribuciones son bienvenidas. Consulta [CONTRIBUTING.md](CONTRIBUTING.md). Para reportes de compatibilidad, indica el modelo de dispositivo, la versión del sistema y la versión de libimobiledevice; no publiques números de serie, identificadores UDID ni copias de respaldo.

## Licencia

OpenDeviceDesk se distribuye bajo la licencia MIT. Las herramientas de libimobiledevice y otras dependencias conservan sus propias licencias.
