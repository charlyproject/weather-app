import json
import os
import queue
import sys
import threading
import time
from datetime import datetime

import pystray
import requests
from PIL import Image, ImageDraw, ImageFont


class WeatherTrayApp:
    ICON_CODE_MAP = {
        "01d": "day_clear",
        "01n": "night_half_moon_clear",
        "02d": "day_partial_cloud",
        "02n": "night_half_moon_partial_cloud",
        "03d": "cloudy",
        "03n": "cloudy",
        "04d": "overcast",
        "04n": "overcast",
        "09d": "rain",
        "09n": "night_half_moon_rain",
        "10d": "day_rain",
        "10n": "night_half_moon_rain",
        "11d": "day_rain_thunder",
        "11n": "night_half_moon_rain_thunder",
        "13d": "day_snow",
        "13n": "night_half_moon_snow",
        "50d": "mist",
        "50n": "mist",
    }

    TXT = {
        "es": {
            "sin_datos": "Sin datos",
            "nunca": "Nunca",
            "no_data_yet": "Sin datos de clima todavia",
            "last_update": "Ultima actualizacion",
            "feels_like": "Sensacion",
            "humidity": "Humedad",
            "wind": "Viento",
            "pressure": "Presion",
            "refresh": "Actualizar ahora",
            "settings": "Configuracion",
            "quit": "Salir",
            "config_api_key": "Configura tu API key",
            "no_connection": "Sin conexion",
            "updating": "Actualizando clima...",
            "starting": "Iniciando Weather Tray App...",
            "api_key_status": "API key configurada",
            "yes": "Si",
            "no": "No",
            "city_label": "Ciudad",
            "config_howto": "Para obtener una API key gratuita:",
            "config_step1": "1. Visita: https://openweathermap.org/api",
            "config_step2": "2. Crea una cuenta gratuita",
            "config_step3": "3. Genera tu API key",
            "config_current_api": "API Key actual",
            "error_loading_config": "Error cargando configuracion",
            "error_saving_config": "Error guardando configuracion",
            "error_fetch": "Error al obtener datos del clima",
            "error_connection": "Error en la conexion",
            "error_loop": "Error en el bucle de actualizacion",
            "error_icons": "Error iniciando iconos de bandeja",
            "unknown_error": "Error desconocido",
        },
        "en": {
            "sin_datos": "No data",
            "nunca": "Never",
            "no_data_yet": "No weather data yet",
            "last_update": "Last update",
            "feels_like": "Feels like",
            "humidity": "Humidity",
            "wind": "Wind",
            "pressure": "Pressure",
            "refresh": "Refresh now",
            "settings": "Settings",
            "quit": "Quit",
            "config_api_key": "Configure your API key",
            "no_connection": "No connection",
            "updating": "Updating weather...",
            "starting": "Starting Weather Tray App...",
            "api_key_status": "API key configured",
            "yes": "Yes",
            "no": "No",
            "city_label": "City",
            "config_howto": "To get a free API key:",
            "config_step1": "1. Visit: https://openweathermap.org/api",
            "config_step2": "2. Create a free account",
            "config_step3": "3. Generate your API key",
            "config_current_api": "Current API Key",
            "error_loading_config": "Error loading configuration",
            "error_saving_config": "Error saving configuration",
            "error_fetch": "Error fetching weather data",
            "error_connection": "Connection error",
            "error_loop": "Error in update loop",
            "error_icons": "Error starting tray icons",
            "unknown_error": "Unknown error",
        },
    }

    def __init__(self):
        self.api_key = ""
        self.city = "Madrid"
        self.lang = "es"
        self.temperature = "--"
        self.weather_condition = self.t("sin_datos")
        self.weather_icon_code = ""
        self.icon_temp = None
        self.icon_weather = None
        self.running = True
        self.last_update = self.t("nunca")
        self.weather_data = {}
        self.menu_items = []
        self._cmd_queue = queue.Queue()

        self.load_config()
        self.update_icon()
        self.build_menu()

        menu = pystray.Menu(*self.menu_items)
        title = self.get_tray_title()

        self.tray_icon_temp = pystray.Icon(
            "weather_app_temp",
            self.icon_temp,
            title,
            menu,
        )
        self.tray_icon_weather = pystray.Icon(
            "weather_app_icon",
            self.icon_weather,
            title,
            menu,
        )

    def t(self, key):
        return self.TXT.get(self.lang, self.TXT["es"]).get(key, key)

    def get_config_path(self):
        if getattr(sys, "frozen", False):
            application_path = os.path.dirname(sys.executable)
        else:
            application_path = os.path.dirname(os.path.abspath(__file__))
        return os.path.join(application_path, "weather_config.json")

    def get_icons_dir(self):
        if getattr(sys, "frozen", False):
            base_path = sys._MEIPASS
        else:
            base_path = os.path.dirname(os.path.abspath(__file__))
        return os.path.join(base_path, "weather_icons_dovora_interactive", "PNG", "128")

    def load_config(self):
        config_file = self.get_config_path()
        if os.path.exists(config_file):
            try:
                with open(config_file, "r", encoding="utf-8") as f:
                    config = json.load(f)
                self.api_key = config.get("api_key", "")
                self.city = config.get("city", "Madrid")
                self.lang = config.get("language", "es")
                return
            except Exception as e:
                print(f"{self.t('error_loading_config')}: {e}")

        self.api_key = ""
        self.city = "Madrid"
        self.lang = "es"
        self.save_config()

    def save_config(self):
        config = {
            "api_key": self.api_key,
            "city": self.city,
            "language": self.lang,
        }
        try:
            with open(self.get_config_path(), "w", encoding="utf-8") as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"{self.t('error_saving_config')}: {e}")

    def get_tray_title(self):
        return f"{self.temperature}°C - {self.weather_condition}"

    def get_temperature_display(self):
        value = str(self.temperature).replace("°", "").replace("C", "").strip()
        if not value or value.lower() in {"n/a", "sin datos", "no data"}:
            return "--"
        return value

    def get_text_color(self):
        if self.temperature == "Error":
            return (255, 90, 90, 255)
        return (255, 255, 255, 255)

    def get_weather_asset_name(self):
        if self.weather_icon_code in self.ICON_CODE_MAP:
            return self.ICON_CODE_MAP[self.weather_icon_code]

        condition = self.weather_condition.lower()
        if "thunder" in condition:
            return "thunder"
        if "snow" in condition:
            return "snow"
        if "rain" in condition or "drizzle" in condition:
            return "rain"
        if "mist" in condition or "fog" in condition or "haze" in condition:
            return "mist"
        if "cloud" in condition:
            return "cloudy"
        if "clear" in condition:
            return "day_clear"
        if "error" in condition:
            return "angry_clouds"
        return "overcast"

    def load_weather_asset(self):
        icon_name = self.get_weather_asset_name()
        icon_path = os.path.join(self.get_icons_dir(), f"{icon_name}.png")
        fallback_path = os.path.join(self.get_icons_dir(), "overcast.png")

        path_to_use = icon_path if os.path.exists(icon_path) else fallback_path
        return Image.open(path_to_use).convert("RGBA")

    def get_font(self, size):
        candidates = [
            "C:\\Windows\\Fonts\\segoeuib.ttf",
            "C:\\Windows\\Fonts\\segoeui.ttf",
            "C:\\Windows\\Fonts\\arialbd.ttf",
            "C:\\Windows\\Fonts\\arial.ttf",
        ]
        for path in candidates:
            if os.path.exists(path):
                try:
                    return ImageFont.truetype(path, size)
                except OSError:
                    continue
        return ImageFont.load_default()

    def create_temperature_icon(self):
        SIZE = 144
        image = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)

        draw.rounded_rectangle(
            (0, 0, SIZE - 1, SIZE - 1),
            radius=22,
            fill=(28, 32, 42, 230),
        )

        text_color = self.get_text_color()
        temp = self.get_temperature_display()

        if len(temp) <= 1:
            font_num = self.get_font(108)
            font_deg = self.get_font(44)
        elif len(temp) <= 2:
            font_num = self.get_font(96)
            font_deg = self.get_font(40)
        else:
            font_num = self.get_font(72)
            font_deg = self.get_font(32)

        cx = SIZE // 2 - 8
        cy = SIZE // 2

        draw.text((cx + 1, cy + 1), temp, font=font_num, fill=(0, 0, 0, 120), anchor="mm")
        draw.text((cx, cy), temp, font=font_num, fill=text_color, anchor="mm")

        bbox = draw.textbbox((cx, cy), temp, font=font_num, anchor="mm")
        deg_x = bbox[2] + 1
        deg_y = bbox[1] - 6
        draw.text((deg_x + 1, deg_y + 1), "°", font=font_deg, fill=(0, 0, 0, 100))
        draw.text((deg_x, deg_y), "°", font=font_deg, fill=text_color)

        return image

    def create_weather_only_icon(self):
        SIZE = 144
        image = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)

        draw.rounded_rectangle(
            (0, 0, SIZE - 1, SIZE - 1),
            radius=22,
            fill=(28, 32, 42, 230),
        )

        padding = 8
        icon_fit = SIZE - padding * 2

        weather_icon = self.load_weather_asset()
        weather_icon.thumbnail((icon_fit, icon_fit), Image.LANCZOS)

        ix = (SIZE - weather_icon.width) // 2
        iy = (SIZE - weather_icon.height) // 2

        image.alpha_composite(weather_icon, (ix, iy))

        return image

    def fetch_weather_data(self):
        if not self.api_key:
            self.temperature = "--"
            self.weather_condition = self.t("config_api_key")
            self.weather_icon_code = ""
            self.weather_data = {}
            self.last_update = self.t("nunca")
            return None

        try:
            response = requests.get(
                "https://api.openweathermap.org/data/2.5/weather",
                params={
                    "q": self.city,
                    "appid": self.api_key,
                    "units": "metric",
                    "lang": self.lang,
                },
                timeout=15,
            )
            data = response.json()

            if response.status_code != 200:
                message = data.get("message", self.t("unknown_error"))
                print(f"{self.t('error_fetch')}: {message}")
                self.temperature = "Error"
                self.weather_condition = str(message)
                self.weather_icon_code = ""
                self.weather_data = {}
                self.last_update = datetime.now().strftime("%H:%M")
                return None

            self.weather_data = data
            self.temperature = str(int(round(data["main"]["temp"])))
            self.weather_condition = data["weather"][0]["description"].capitalize()
            self.weather_icon_code = data["weather"][0].get("icon", "")
            self.last_update = datetime.now().strftime("%H:%M")
            return data
        except Exception as e:
            print(f"{self.t('error_connection')}: {e}")
            self.temperature = "Error"
            self.weather_condition = self.t("no_connection")
            self.weather_icon_code = ""
            self.weather_data = {}
            self.last_update = datetime.now().strftime("%H:%M")
            return None

    def update_icon(self):
        self.icon_temp = self.create_temperature_icon()
        self.icon_weather = self.create_weather_only_icon()
        title = self.get_tray_title()
        if hasattr(self, "tray_icon_temp") and self.tray_icon_temp:
            self.tray_icon_temp.icon = self.icon_temp
            self.tray_icon_temp.title = title
        if hasattr(self, "tray_icon_weather") and self.tray_icon_weather:
            self.tray_icon_weather.icon = self.icon_weather
            self.tray_icon_weather.title = title

    def get_temperature_item(self):
        return pystray.MenuItem(f"{self.temperature}°C - {self.weather_condition}", lambda: None)

    def get_weather_details(self):
        if not self.weather_data or "main" not in self.weather_data:
            return [
                f"{self.city}",
                "",
                self.t("no_data_yet"),
                f"{self.t('last_update')}: {self.last_update}",
            ]

        main = self.weather_data["main"]
        wind = self.weather_data.get("wind", {})

        return [
            f"{self.city}",
            "",
            f"{round(main.get('temp', 0))}C ({self.t('feels_like')}: {round(main.get('feels_like', 0))}C)",
            f"{self.t('humidity')}: {main.get('humidity', 'N/A')}%",
            f"{self.t('wind')}: {wind.get('speed', 'N/A')} m/s",
            f"{self.t('pressure')}: {main.get('pressure', 'N/A')} hPa",
            "",
            f"{datetime.now().strftime('%d/%m/%Y')}",
            f"{self.t('last_update')}: {self.last_update}",
        ]

    def build_menu(self):
        self.menu_items = [self.get_temperature_item(), pystray.Menu.SEPARATOR]
        for detail in self.get_weather_details():
            self.menu_items.append(pystray.MenuItem(detail, lambda: None))
        self.menu_items.extend(
            [
                pystray.Menu.SEPARATOR,
                pystray.MenuItem(self.t("refresh"), self.force_update),
                pystray.MenuItem(self.t("settings"), self.configure),
                pystray.MenuItem(self.t("quit"), self.quit_app),
            ]
        )

    def update_menu(self):
        self.build_menu()
        menu = pystray.Menu(*self.menu_items)
        if hasattr(self, "tray_icon_temp") and self.tray_icon_temp:
            self.tray_icon_temp.menu = menu
            self.tray_icon_temp.update_menu()
        if hasattr(self, "tray_icon_weather") and self.tray_icon_weather:
            self.tray_icon_weather.menu = menu
            self.tray_icon_weather.update_menu()

    def refresh_weather(self):
        self.fetch_weather_data()
        self.update_icon()
        self.update_menu()

    def force_update(self, icon, item):
        title = self.t("updating")
        if hasattr(self, "tray_icon_temp") and self.tray_icon_temp:
            self.tray_icon_temp.title = title
        if hasattr(self, "tray_icon_weather") and self.tray_icon_weather:
            self.tray_icon_weather.title = title
        threading.Thread(target=self.refresh_weather, daemon=True).start()

    def configure(self, icon, item):
        self._cmd_queue.put("configure")

    def _show_config_dialog(self):
        import tkinter as tk
        from tkinter import ttk

        root = tk.Toplevel()
        root.title(self.t("settings"))
        root.geometry("480x330")
        root.resizable(False, False)
        root.transient()
        root.grab_set()

        api_key_var = tk.StringVar(value=self.api_key)
        city_var = tk.StringVar(value=self.city)
        lang_var = tk.StringVar(value=self.lang)
        show_key_var = tk.BooleanVar(value=False)

        instr = f"{self.t('config_howto')}\n{self.t('config_step1')}\n{self.t('config_step2')}\n{self.t('config_step3')}"
        ttk.Label(root, text=instr, wraplength=440, justify="left").pack(padx=20, pady=(15, 8), anchor="w")

        ttk.Separator(root, orient="horizontal").pack(fill="x", padx=20, pady=4)

        f1 = ttk.Frame(root)
        f1.pack(padx=20, pady=6, fill="x")
        ttk.Label(f1, text=f"{self.t('config_current_api')}:").pack(anchor="w")
        ef = ttk.Entry(f1, textvariable=api_key_var, show="*")
        ef.pack(fill="x", pady=(2, 0))

        def toggle_key():
            ef.config(show="" if show_key_var.get() else "*")

        ttk.Checkbutton(f1, text="Mostrar / Show", variable=show_key_var, command=toggle_key).pack(anchor="w")

        f2 = ttk.Frame(root)
        f2.pack(padx=20, pady=6, fill="x")
        ttk.Label(f2, text=f"{self.t('city_label')}:").pack(anchor="w")
        ttk.Entry(f2, textvariable=city_var).pack(fill="x", pady=(2, 0))

        f3 = ttk.Frame(root)
        f3.pack(padx=20, pady=6, fill="x")
        ttk.Label(f3, text="Language / Idioma:").pack(anchor="w")
        ttk.Combobox(f3, textvariable=lang_var, values=["es", "en"], state="readonly", width=8).pack(anchor="w", pady=(2, 0))

        fb = ttk.Frame(root)
        fb.pack(padx=20, pady=(14, 10), fill="x")

        def save():
            self.api_key = api_key_var.get().strip()
            self.city = city_var.get().strip()
            self.lang = lang_var.get()
            root.destroy()
            self.save_config()
            self.refresh_weather()

        ttk.Button(fb, text="Save / Guardar", command=save).pack(side="right", padx=(6, 0))
        ttk.Button(fb, text="Cancel / Cancelar", command=root.destroy).pack(side="right")

        root.update_idletasks()
        x = (root.winfo_screenwidth() - root.winfo_reqwidth()) // 2
        y = (root.winfo_screenheight() - root.winfo_reqheight()) // 2
        root.geometry(f"+{x}+{y}")
        root.wait_window()

    def quit_app(self, icon, item):
        self.running = False

    def weather_update_loop(self):
        while self.running:
            try:
                self.refresh_weather()
                for _ in range(1800):
                    if not self.running:
                        return
                    time.sleep(1)
            except Exception as e:
                print(f"{self.t('error_loop')}: {e}")
                time.sleep(60)

    def run(self):
        print(self.t("starting"))
        print(f"{self.t('city_label')}: {self.city}")
        print(f"{self.t('api_key_status')}: {self.t('yes') if self.api_key else self.t('no')}")

        threading.Thread(target=self.weather_update_loop, daemon=True).start()

        import tkinter as tk
        self._tk_root = tk.Tk()
        self._tk_root.withdraw()
        self._tk_root.protocol("WM_DELETE_WINDOW", lambda: None)

        def process_queue():
            if not self.running:
                self._tk_root.quit()
                return
            try:
                cmd = self._cmd_queue.get_nowait()
                if cmd == "configure":
                    self._show_config_dialog()
            except queue.Empty:
                pass
            self._tk_root.after(200, process_queue)

        self._tk_root.after(200, process_queue)

        try:
            threading.Thread(target=self.tray_icon_temp.run, daemon=True).start()
            threading.Thread(target=self.tray_icon_weather.run, daemon=True).start()
            self._tk_root.mainloop()
        except Exception as e:
            print(f"{self.t('error_icons')}: {e}")

        if hasattr(self, "tray_icon_temp") and self.tray_icon_temp:
            self.tray_icon_temp.stop()
        if hasattr(self, "tray_icon_weather") and self.tray_icon_weather:
            self.tray_icon_weather.stop()


if __name__ == "__main__":
    try:
        app = WeatherTrayApp()
        app.run()
    except Exception as e:
        print(f"Error: {e}")
        input("Press Enter to exit...")
