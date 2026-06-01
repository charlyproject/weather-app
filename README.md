# Weather Tray App

> **🌡️ Bilingual weather app for Windows system tray** | *Aplicación bilingüe de clima para la bandeja del sistema de Windows*

[![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Icons: CC BY-SA 4.0](https://img.shields.io/badge/Icons-CC%20BY--SA%204.0-lightgrey)](weather_icons_dovora_interactive/License.txt)

---

## Screenshots

| Tray Icons | Settings |
|:---:|:---:|
| ![Tray icons](screenshots/icon_tray.png) | ![Settings dialog](screenshots/config.png) |

![Tray preview](screenshots/tray_preview.png)

---

## EN / English

A lightweight Python app that displays the current temperature and weather conditions directly in your Windows system tray using **two separate icons**: one with a large temperature reading and another with the matching weather icon (sun, clouds, rain, snow, etc.).

### Features

- 🌡️ **Dual system tray icons** — temperature (large font) + weather condition icon
- ☀️ **Dynamic weather icons** — sunny, cloudy, rainy, snowy, thunderstorms, fog, day/night variants
- 🌙 **Day/night detection** — different moon phases and sun icons based on time of day
- 🔄 **Auto-updates** every 30 minutes via OpenWeatherMap API
- 🌍 **Bilingual** — Spanish and English supported
- 🖱️ **Context menu** with weather details, manual refresh, configuration
- ⚙️ **Persistent configuration** stored in `weather_config.json`
- 📦 **Buildable EXE** — no Python installation required (see below)

### Quick Start

1. **Get a free API key** at [openweathermap.org/api](https://openweathermap.org/api)

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the app:**
   ```bash
   python weather_tray_app.py
   ```

4. **Configure:** right-click any tray icon → *Settings* → enter your API key and city

### Building the EXE

```bash
pip install pyinstaller
pyinstaller weather_app.spec
```

The executable will be created at `dist/WeatherTrayApp.exe`.

### Language

Change the language by opening `weather_config.json` and setting `"language": "es"` (Spanish) or `"language": "en"` (English). The app defaults to Spanish.

---

## ES / Español

Una aplicación ligera en Python que muestra la temperatura actual y las condiciones climáticas directamente en la bandeja del sistema de Windows usando **dos iconos separados**: uno con la temperatura en grande y otro con el icono del clima (sol, nubes, lluvia, nieve, etc.).

### Características

- 🌡️ **Dos iconos en la bandeja** — temperatura (fuente grande) + icono del clima
- ☀️ **Iconos dinámicos** — soleado, nublado, lluvia, nieve, tormentas, niebla, variantes día/noche
- 🌙 **Detección día/noche** — diferentes fases lunares e iconos de sol según la hora
- 🔄 **Actualización automática** cada 30 minutos vía OpenWeatherMap
- 🌍 **Bilingüe** — soporte para español e inglés
- 🖱️ **Menú contextual** con detalles del clima, actualización manual y configuración
- ⚙️ **Configuración persistente** guardada en `weather_config.json`
- 📦 **EXE compilable** — no requiere instalar Python (ver más abajo)

### Inicio Rápido

1. **Obtén una API key gratuita** en [openweathermap.org/api](https://openweathermap.org/api)

2. **Instala las dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Ejecuta la aplicación:**
   ```bash
   python weather_tray_app.py
   ```

4. **Configura:** clic derecho en cualquier icono → *Configuración* → ingresa tu API key y ciudad

### Compilar el EXE

```bash
pip install pyinstaller
pyinstaller weather_app.spec
```

El ejecutable se creará en `dist/WeatherTrayApp.exe`.

### Idioma

Cambia el idioma abriendo `weather_config.json` y asignando `"language": "es"` (español) o `"language": "en"` (inglés). La aplicación usa español por defecto.

---

## Configuration / Configuración

| Key / Clave | Description / Descripción                          | Default  |
|-------------|----------------------------------------------------|----------|
| `api_key`   | OpenWeatherMap API key / API key de OpenWeatherMap | `""`     |
| `city`      | City name / Nombre de la ciudad                    | `"Madrid"` |
| `language`  | App language / Idioma de la app (`es` or `en`)     | `"es"`   |

Copy `weather_config.example.json` to `weather_config.json` and edit, or configure via the app's menu.

## How It Works / Cómo Funciona

The app runs in the background and creates two system tray icons:

| Icon / Icono | Shows / Muestra                                           |
|--------------|-----------------------------------------------------------|
| 🥇 (Left)   | Temperature in large font / Temperatura en fuente grande  |
| 🥈 (Right)  | Weather condition icon / Icono del clima                  |

Right-click either icon to see detailed weather info, refresh, or change settings.

## License / Licencia

- **Code / Código:** [MIT](LICENSE)
- **Weather Icons / Iconos del Clima:** [CC BY-SA 4.0](weather_icons_dovora_interactive/License.txt) — Weather Icons Dovora Interactive

---

*Built with [pystray](https://github.com/moses-palmer/pystray), [Pillow](https://python-pillow.org/), and [OpenWeatherMap API](https://openweathermap.org/api).*
