# ESP8266 Wi-Fi RSSI Experiment

Experimento educativo de medición de la intensidad de señal Wi-Fi (RSSI) con ESP8266/ESP8285 y un monitor gráfico de escritorio en Python. Proyecto de Carlos Troncoso, desarrollado con asistencia de IA.

## Materiales

- Placa ESP8266 (NodeMCU o equivalente) con conexión USB.
- Red de prueba autorizada de 2,4 GHz.
- Arduino IDE con el core ESP8266 3.1.2.
- Python 3 con Tkinter y PySerial.

## Instalación

1. Abre `RSSI_Experimento/RSSI_Experimento.ino` en Arduino IDE. Selecciona tu placa y puerto serie. Compila y carga el firmware. Esto reemplaza el firmware existente: conserva tu respaldo de forma privada.
2. Instala las dependencias en Python: `python -m pip install -r requirements.txt`. En Linux puede ser necesario instalar Tkinter por separado.
3. En Windows el programa usa COM5 por defecto. Si tu placa tiene otro puerto, ejecuta en PowerShell: `$env:RSSI_PORT="COM3"` (sustituye COM3 por el tuyo). En Linux/macOS, configura RSSI_PORT con el puerto correspondiente.
4. Ejecuta `python Monitor_RSSI.py`. Introduce el SSID de tu red de prueba autorizada y pulsa Iniciar. Mantén las condiciones estables durante 30 lecturas válidas.

## Funcionamiento y límites

El firmware utiliza un escaneo pasivo dirigido al SSID seleccionado y transmite RSSI en dBm y canal por USB a 115200 baudios. No necesita conectarse a la red ni conocer su contraseña. El monitor calcula una línea base robusta con la mediana y la desviación absoluta mediana (MAD). Tres lecturas consecutivas fuera del umbral se muestran como perturbación de RF. El monitor mantiene las últimas 180 lecturas en memoria y permite detener o recalibrar el ensayo.

RSSI varía por propagación, interferencias, obstáculos y cambios del entorno; no demuestra movimiento ni permite identificar personas. En una prueba inicial se verificaron 45 mediciones reales, entre −57 y −41 dBm; no se validó la discriminación de movimiento frente a fluctuaciones normales. No es un sistema de vigilancia ni un detector de presencia validado. Úsalo solo en ensayos controlados, con autorización y participantes informados. No recopila contenido del tráfico Wi-Fi ni publica datos por Internet.

Este repositorio incluye únicamente código y documentación: se excluyen respaldos de firmware, identificadores de redes reales, registros y datos privados. La placa puede requerir volver a cargarse si se usa para otro proyecto.
