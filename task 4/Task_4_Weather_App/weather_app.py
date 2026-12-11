"""SkyCast desktop weather dashboard powered by Open-Meteo."""

from __future__ import annotations

import queue
import threading
from datetime import datetime
import math
from typing import Any
import tkinter as tk
from tkinter import ttk

import requests


GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
REQUEST_TIMEOUT = (5, 12)

COLORS = {
    "background": "#071426",
    "surface": "#10223A",
    "surface_light": "#172D49",
    "border": "#243B59",
    "text": "#F2F7FC",
    "muted": "#9DB0C6",
    "accent": "#55D6BE",
    "accent_dark": "#173E49",
    "error": "#FF8D93",
}

WEATHER_CODES: dict[int, tuple[str, str, str]] = {
    0: ("Clear sky", "☀️", "🌙"),
    1: ("Mainly clear", "🌤️", "🌙"),
    2: ("Partly cloudy", "⛅", "☁️"),
    3: ("Overcast", "☁️", "☁️"),
    45: ("Fog", "🌫️", "🌫️"),
    48: ("Depositing rime fog", "🌫️", "🌫️"),
    51: ("Light drizzle", "🌦️", "🌧️"),
    53: ("Moderate drizzle", "🌦️", "🌧️"),
    55: ("Dense drizzle", "🌧️", "🌧️"),
    56: ("Light freezing drizzle", "🌧️", "🌧️"),
    57: ("Dense freezing drizzle", "🌧️", "🌧️"),
    61: ("Slight rain", "🌦️", "🌧️"),
    63: ("Moderate rain", "🌧️", "🌧️"),
    65: ("Heavy rain", "🌧️", "🌧️"),
    66: ("Light freezing rain", "🌧️", "🌧️"),
    67: ("Heavy freezing rain", "🌧️", "🌧️"),
    71: ("Slight snow", "🌨️", "🌨️"),
    73: ("Moderate snow", "🌨️", "🌨️"),
    75: ("Heavy snow", "❄️", "❄️"),
    77: ("Snow grains", "🌨️", "🌨️"),
    80: ("Slight rain showers", "🌦️", "🌧️"),
    81: ("Moderate rain showers", "🌧️", "🌧️"),
    82: ("Violent rain showers", "🌧️", "🌧️"),
    85: ("Slight snow showers", "🌨️", "🌨️"),
    86: ("Heavy snow showers", "❄️", "❄️"),
    95: ("Thunderstorm", "⛈️", "⛈️"),
    96: ("Thunderstorm with slight hail", "⛈️", "⛈️"),
    99: ("Thunderstorm with heavy hail", "⛈️", "⛈️"),
}


class WeatherAPIError(Exception):
    """An expected, user-displayable error from the weather service."""


class WeatherService:
    """Fetch location and current-weather data from Open-Meteo."""

    @staticmethod
    def _get_json(url: str, params: dict[str, Any]) -> dict[str, Any]:
        try:
            response = requests.get(url, params=params, timeout=REQUEST_TIMEOUT)
            response.raise_for_status()
        except requests.Timeout as exc:
            raise WeatherAPIError(
                "The weather service took too long to respond. Please try again."
            ) from exc
        except requests.ConnectionError as exc:
            raise WeatherAPIError(
                "Could not connect to Open-Meteo. Check your internet connection."
            ) from exc
        except requests.HTTPError as exc:
            status = exc.response.status_code if exc.response is not None else "unknown"
            raise WeatherAPIError(
                f"The weather service returned an error (HTTP {status}). Please try again."
            ) from exc
        except requests.RequestException as exc:
            raise WeatherAPIError(
                "A network error interrupted the request. Please try again."
            ) from exc

        try:
            data = response.json()
        except requests.exceptions.JSONDecodeError as exc:
            raise WeatherAPIError(
                "The weather service returned an unreadable response."
            ) from exc
        except ValueError as exc:
            raise WeatherAPIError(
                "The weather service returned an unreadable response."
            ) from exc

        if not isinstance(data, dict):
            raise WeatherAPIError("The weather service returned an unexpected response.")
        return data

    def find_city(self, city_name: str) -> dict[str, Any]:
        data = self._get_json(
            GEOCODING_URL,
            {"name": city_name, "count": 1, "language": "en", "format": "json"},
        )
        results = data.get("results")
        if results is None:
            if "error" in data:
                raise WeatherAPIError(str(data.get("reason", "City search failed.")))
            results = []
        if not isinstance(results, list):
            raise WeatherAPIError("The location service returned unexpected city data.")
        if not results:
            raise WeatherAPIError(
                f'No city found for "{city_name}". Check the spelling and try again.'
            )

        city = results[0]
        if not isinstance(city, dict):
            raise WeatherAPIError("The location service returned unexpected city data.")
        try:
            latitude = float(city["latitude"])
            longitude = float(city["longitude"])
            name = str(city["name"]).strip()
        except (KeyError, TypeError, ValueError) as exc:
            raise WeatherAPIError(
                "The location service returned incomplete city details."
            ) from exc
        if not name or not (-90 <= latitude <= 90) or not (-180 <= longitude <= 180):
            raise WeatherAPIError("The location service returned invalid city details.")

        return {
            "name": name,
            "country": str(city.get("country", "")).strip(),
            "admin1": str(city.get("admin1", "")).strip(),
            "latitude": latitude,
            "longitude": longitude,
            "timezone": str(city.get("timezone", "")).strip(),
        }

    def get_current_weather(self, location: dict[str, Any]) -> dict[str, Any]:
        data = self._get_json(
            FORECAST_URL,
            {
                "latitude": location["latitude"],
                "longitude": location["longitude"],
                "current": (
                    "temperature_2m,relative_humidity_2m,apparent_temperature,"
                    "is_day,weather_code,wind_speed_10m,wind_direction_10m"
                ),
                "timezone": "auto",
            },
        )
        current = data.get("current")
        if not isinstance(current, dict):
            raise WeatherAPIError("Current weather data is missing from the response.")

        required_fields = (
            "temperature_2m",
            "relative_humidity_2m",
            "apparent_temperature",
            "is_day",
            "weather_code",
            "wind_speed_10m",
            "wind_direction_10m",
            "time",
        )
        missing = [field for field in required_fields if field not in current]
        if missing:
            raise WeatherAPIError(
                "The weather response is incomplete. Missing: "
                + ", ".join(missing)
                + "."
            )

        try:
            weather = {
                "temperature": float(current["temperature_2m"]),
                "humidity": int(current["relative_humidity_2m"]),
                "feels_like": float(current["apparent_temperature"]),
                "is_day": bool(current["is_day"]),
                "code": int(current["weather_code"]),
                "wind_speed": float(current["wind_speed_10m"]),
                "wind_direction": int(current["wind_direction_10m"]) % 360,
                "time": str(current["time"]),
                "timezone": str(data.get("timezone", location.get("timezone", ""))),
            }
        except (TypeError, ValueError) as exc:
            raise WeatherAPIError(
                "The weather service returned invalid measurement values."
            ) from exc

        if not all(
            math.isfinite(weather[field])
            for field in ("temperature", "feels_like", "wind_speed")
        ):
            raise WeatherAPIError("The weather service returned invalid measurement values.")
        if not 0 <= weather["humidity"] <= 100:
            raise WeatherAPIError("The weather service returned an invalid humidity value.")
        if weather["wind_speed"] < 0 or current["is_day"] not in (0, 1, False, True):
            raise WeatherAPIError("The weather service returned invalid current conditions.")
        if weather["code"] not in WEATHER_CODES:
            weather["description"] = "Unknown weather conditions"
            weather["day_icon"] = "🌡️"
            weather["night_icon"] = "🌡️"
        else:
            description, day_icon, night_icon = WEATHER_CODES[weather["code"]]
            weather["description"] = description
            weather["day_icon"] = day_icon
            weather["night_icon"] = night_icon
        return weather


class SkyCastApp:
    """Tkinter dashboard; network work runs off the UI thread."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.service = WeatherService()
        self.results: queue.Queue[tuple[str, Any]] = queue.Queue()
        self.current_location: dict[str, Any] | None = None
        self.loading = False

        root.title("SKYCAST – WEATHER DASHBOARD")
        root.geometry("1000x760")
        root.minsize(820, 650)
        root.configure(bg=COLORS["background"])
        root.option_add("*Font", ("Segoe UI", 10))

        self._configure_styles()
        self._build_interface()
        self._poll_results()

    def _configure_styles(self) -> None:
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure(
            "Sky.Horizontal.TProgressbar",
            troughcolor=COLORS["surface_light"],
            background=COLORS["accent"],
            bordercolor=COLORS["surface_light"],
            lightcolor=COLORS["accent"],
            darkcolor=COLORS["accent"],
        )

    def _build_interface(self) -> None:
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        page = tk.Frame(self.root, bg=COLORS["background"], padx=34, pady=26)
        page.grid(row=0, column=0, sticky="nsew")
        page.columnconfigure(0, weight=1)
        page.rowconfigure(4, weight=1)

        header = tk.Frame(page, bg=COLORS["background"])
        header.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        header.columnconfigure(0, weight=1)

        brand = tk.Frame(header, bg=COLORS["background"])
        brand.grid(row=0, column=0, sticky="w")
        tk.Label(
            brand,
            text="SKYCAST",
            bg=COLORS["background"],
            fg=COLORS["text"],
            font=("Segoe UI", 22, "bold"),
        ).pack(anchor="w")
        tk.Label(
            brand,
            text="Real-Time Weather Information at Your Fingertips",
            bg=COLORS["background"],
            fg=COLORS["muted"],
            font=("Segoe UI", 10),
        ).pack(anchor="w", pady=(2, 0))
        tk.Label(
            header,
            text="LIVE  •  OPEN-METEO",
            bg=COLORS["accent_dark"],
            fg=COLORS["accent"],
            font=("Segoe UI", 9, "bold"),
            padx=13,
            pady=8,
        ).grid(row=0, column=1, sticky="e")

        search = tk.Frame(
            page,
            bg=COLORS["surface"],
            highlightbackground=COLORS["border"],
            highlightthickness=1,
            padx=16,
            pady=14,
        )
        search.grid(row=1, column=0, sticky="ew", pady=(0, 15))
        search.columnconfigure(0, weight=1)
        tk.Label(
            search,
            text="CITY SEARCH",
            bg=COLORS["surface"],
            fg=COLORS["muted"],
            font=("Segoe UI", 8, "bold"),
        ).grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 8))

        self.city_entry = tk.Entry(
            search,
            bg=COLORS["surface_light"],
            fg=COLORS["text"],
            insertbackground=COLORS["text"],
            relief="flat",
            font=("Segoe UI", 12),
            highlightthickness=1,
            highlightbackground=COLORS["border"],
            highlightcolor=COLORS["accent"],
        )
        self.city_entry.grid(row=1, column=0, sticky="ew", ipady=10, padx=(0, 10))
        self.city_entry.bind("<Return>", self._on_search)

        self.search_button = tk.Button(
            search,
            text="Search city",
            command=self._on_search,
            bg=COLORS["accent"],
            fg=COLORS["background"],
            activebackground="#76E5D1",
            activeforeground=COLORS["background"],
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=20,
            pady=10,
            cursor="hand2",
        )
        self.search_button.grid(row=1, column=1, padx=(0, 8))
        self.refresh_button = tk.Button(
            search,
            text="↻  Refresh weather",
            command=self._on_refresh,
            bg=COLORS["surface_light"],
            fg=COLORS["text"],
            activebackground=COLORS["border"],
            activeforeground=COLORS["text"],
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=16,
            pady=10,
            cursor="hand2",
        )
        self.refresh_button.grid(row=1, column=2)

        status_area = tk.Frame(page, bg=COLORS["background"], height=34)
        status_area.grid(row=2, column=0, sticky="ew", pady=(0, 12))
        status_area.columnconfigure(0, weight=1)
        self.status_label = tk.Label(
            status_area,
            text="Search for a city to see current conditions.",
            anchor="w",
            bg=COLORS["background"],
            fg=COLORS["muted"],
            font=("Segoe UI", 9),
        )
        self.status_label.grid(row=0, column=0, sticky="ew")
        self.progress = ttk.Progressbar(
            status_area,
            mode="indeterminate",
            length=120,
            style="Sky.Horizontal.TProgressbar",
        )
        self.progress.grid(row=0, column=1, sticky="e")

        self.hero = tk.Frame(
            page,
            bg=COLORS["surface"],
            highlightbackground=COLORS["border"],
            highlightthickness=1,
            padx=26,
            pady=20,
        )
        self.hero.grid(row=3, column=0, sticky="ew", pady=(0, 14))
        self.hero.columnconfigure(0, weight=1)
        self.hero.columnconfigure(1, weight=0)

        self.location_label = tk.Label(
            self.hero,
            text="WELCOME TO SKYCAST",
            bg=COLORS["surface"],
            fg=COLORS["text"],
            font=("Segoe UI", 18, "bold"),
            anchor="w",
        )
        self.location_label.grid(row=0, column=0, sticky="w")
        self.location_detail = tk.Label(
            self.hero,
            text="Your city’s latest weather, beautifully at a glance.",
            bg=COLORS["surface"],
            fg=COLORS["muted"],
            font=("Segoe UI", 10),
            anchor="w",
        )
        self.location_detail.grid(row=1, column=0, sticky="w", pady=(3, 0))
        self.temp_label = tk.Label(
            self.hero,
            text="—°C",
            bg=COLORS["surface"],
            fg=COLORS["text"],
            font=("Segoe UI Light", 62),
            anchor="e",
        )
        self.temp_label.grid(row=0, column=1, rowspan=2, sticky="e", padx=(15, 0))
        self.condition_label = tk.Label(
            self.hero,
            text="🌍  Current weather",
            bg=COLORS["surface"],
            fg=COLORS["accent"],
            font=("Segoe UI", 12, "bold"),
            anchor="w",
        )
        self.condition_label.grid(row=2, column=0, sticky="w", pady=(16, 0))
        self.feels_label = tk.Label(
            self.hero,
            text="Feels like  —°",
            bg=COLORS["surface"],
            fg=COLORS["muted"],
            font=("Segoe UI", 10),
            anchor="e",
        )
        self.feels_label.grid(row=2, column=1, sticky="e", pady=(16, 0))

        cards = tk.Frame(page, bg=COLORS["background"])
        cards.grid(row=4, column=0, sticky="nsew")
        for column in range(4):
            cards.columnconfigure(column, weight=1, uniform="weather_card")
        cards.rowconfigure(0, weight=1)

        self.card_values: dict[str, tk.Label] = {}
        card_specs = (
            ("humidity", "HUMIDITY", "—", "%", "💧"),
            ("wind", "WIND SPEED", "—", "km/h", "🌬️"),
            ("direction", "WIND DIRECTION", "—", "", "🧭"),
            ("observed", "OBSERVED AT", "—", "", "🕒"),
        )
        for column, (key, title, initial, unit, icon) in enumerate(card_specs):
            card = tk.Frame(
                cards,
                bg=COLORS["surface"],
                highlightbackground=COLORS["border"],
                highlightthickness=1,
                padx=14,
                pady=15,
            )
            card.grid(row=0, column=column, sticky="nsew", padx=(0 if column == 0 else 8, 0))
            tk.Label(
                card,
                text=f"{icon}  {title}",
                bg=COLORS["surface"],
                fg=COLORS["muted"],
                font=("Segoe UI", 8, "bold"),
                anchor="w",
            ).pack(anchor="w")
            value = tk.Label(
                card,
                text=initial,
                bg=COLORS["surface"],
                fg=COLORS["text"],
                font=("Segoe UI", 20, "bold"),
                anchor="w",
                wraplength=175,
                justify="left",
            )
            value.pack(anchor="w", pady=(12, 0))
            if unit:
                tk.Label(
                    card,
                    text=unit,
                    bg=COLORS["surface"],
                    fg=COLORS["muted"],
                    font=("Segoe UI", 9),
                    anchor="w",
                ).pack(anchor="w", pady=(2, 0))
            self.card_values[key] = value

        footer = tk.Frame(page, bg=COLORS["background"])
        footer.grid(row=5, column=0, sticky="ew", pady=(15, 0))
        footer.columnconfigure(0, weight=1)
        self.updated_label = tk.Label(
            footer,
            text="Last updated: —",
            bg=COLORS["background"],
            fg=COLORS["muted"],
            font=("Segoe UI", 9),
            anchor="w",
        )
        self.updated_label.grid(row=0, column=0, sticky="w")
        tk.Label(
            footer,
            text="Weather data by Open-Meteo",
            bg=COLORS["background"],
            fg=COLORS["muted"],
            font=("Segoe UI", 9),
            anchor="e",
        ).grid(row=0, column=1, sticky="e")

    def _on_search(self, _event: tk.Event | None = None) -> None:
        city_name = self.city_entry.get().strip()
        if not city_name:
            self._set_status("Enter a city name to search.", error=True)
            self.city_entry.focus_set()
            return
        self._start_request("search", city_name)

    def _on_refresh(self) -> None:
        if self.current_location is None:
            self._set_status("Search for a city before refreshing weather.", error=True)
            return
        self._start_request("refresh", self.current_location.copy())

    def _start_request(self, operation: str, payload: Any) -> None:
        if self.loading:
            return
        self.loading = True
        self.search_button.configure(state="disabled")
        self.refresh_button.configure(state="disabled")
        self._set_status("Finding your city…" if operation == "search" else "Updating current weather…")
        self.progress.start(12)
        threading.Thread(
            target=self._request_worker,
            args=(operation, payload),
            daemon=True,
        ).start()

    def _request_worker(self, operation: str, payload: Any) -> None:
        try:
            location = payload if operation == "refresh" else self.service.find_city(payload)
            weather = self.service.get_current_weather(location)
            self.results.put(("success", (location, weather)))
        except WeatherAPIError as exc:
            self.results.put(("error", str(exc)))
        except Exception as exc:
            self.results.put(
                ("error", f"Unexpected error while retrieving weather: {exc}")
            )

    def _poll_results(self) -> None:
        try:
            while True:
                result_type, payload = self.results.get_nowait()
                self.loading = False
                self.progress.stop()
                self.search_button.configure(state="normal")
                self.refresh_button.configure(state="normal")
                if result_type == "success":
                    location, weather = payload
                    self._show_weather(location, weather)
                else:
                    self._set_status(payload, error=True)
        except queue.Empty:
            pass
        self.root.after(100, self._poll_results)

    def _show_weather(self, location: dict[str, Any], weather: dict[str, Any]) -> None:
        self.current_location = location
        location_name = location["name"]
        country = location.get("country") or "Country unavailable"
        region = location.get("admin1")
        self.location_label.configure(text=f"{location_name}, {country}")
        details = [part for part in (region, f'{location["latitude"]:.2f}°, {location["longitude"]:.2f}°') if part]
        self.location_detail.configure(text="  •  ".join(details))
        self.temp_label.configure(text=f'{weather["temperature"]:.0f}°C')
        icon = weather["day_icon"] if weather["is_day"] else weather["night_icon"]
        self.condition_label.configure(text=f'{icon}  {weather["description"]}')
        self.feels_label.configure(text=f'Feels like {weather["feels_like"]:.0f}°C')
        self.card_values["humidity"].configure(text=str(weather["humidity"]))
        self.card_values["wind"].configure(text=f'{weather["wind_speed"]:.1f}')
        self.card_values["direction"].configure(
            text=f'{weather["wind_direction"]}° {self._compass_direction(weather["wind_direction"])}'
        )
        self.card_values["observed"].configure(
            text=self._format_observation_time(weather["time"])
        )
        self.updated_label.configure(
            text="Last updated: " + datetime.now().astimezone().strftime("%b %d, %Y  •  %I:%M %p %Z")
        )
        self._set_status("Current conditions received from Open-Meteo.")

    @staticmethod
    def _compass_direction(degrees: int) -> str:
        directions = ("N", "NE", "E", "SE", "S", "SW", "W", "NW")
        return directions[int((degrees + 22.5) / 45) % 8]

    @staticmethod
    def _format_observation_time(value: str) -> str:
        try:
            observed = datetime.fromisoformat(value)
            return observed.strftime("%I:%M %p").lstrip("0")
        except ValueError:
            return value

    def _set_status(self, message: str, error: bool = False) -> None:
        self.status_label.configure(
            text=message,
            fg=COLORS["error"] if error else COLORS["muted"],
        )


def main() -> None:
    root = tk.Tk()
    SkyCastApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
