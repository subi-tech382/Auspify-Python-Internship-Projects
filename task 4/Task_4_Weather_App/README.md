# SkyCast – Smart Weather Dashboard

SkyCast is a Windows-friendly desktop weather application built with Python and Tkinter. Search for a city to view its current conditions, then refresh the dashboard whenever you need the latest observation. Weather data is retrieved live from Open-Meteo; no API key or GPS permission is required.

## Features

- Dark, responsive dashboard with a large temperature display and weather icons.
- City search using Open-Meteo Geocoding, with country, region, and coordinates.
- Current temperature, apparent temperature, humidity, weather condition, wind speed, and wind direction.
- Local observation time, last successful update time, and one-click refresh.
- Background API requests keep the Tkinter interface responsive and display a loading indicator.
- Clear feedback for blank or unknown city names, connection failures, timeouts, HTTP errors, malformed responses, and missing weather data.
- Supports searching for different cities; refresh uses the currently selected city's coordinates.

## Technologies

- Python 3
- Tkinter (included with most standard Python Windows installations)
- Requests
- JSON over REST APIs

## API information

SkyCast uses the public Open-Meteo APIs without a paid API key:

- Geocoding API: <https://geocoding-api.open-meteo.com/v1/search>
- Forecast API: <https://api.open-meteo.com/v1/forecast>
- Geocoding documentation: <https://open-meteo.com/en/docs/geocoding-api>
- Weather forecast documentation: <https://open-meteo.com/en/docs>

The application requests current temperature, relative humidity, apparent temperature, day/night status, WMO weather code, wind speed, wind direction, and observation time. WMO codes are translated into readable conditions and suitable emoji icons.

## Installation

1. Install Python 3 for Windows from <https://www.python.org/downloads/> and enable **Add Python to PATH** during setup.
2. Open PowerShell or Command Prompt in the `Task_4_Weather_App` folder.
3. Install the external dependency:

   ```powershell
   py -m pip install -r requirements.txt
   ```

Tkinter is normally included with the standard Windows Python installer. If your Python distribution omits it, install a Windows distribution that includes Tcl/Tk.

## Run the application

From the project directory:

```powershell
py weather_app.py
```

The main window opens to a welcome screen. No weather values are shown until a live API response is received.

## Search for a city

Type a city name in **City Search** and press **Search city** (or Enter). SkyCast looks up the city with Open-Meteo Geocoding, requests its current weather, and displays the selected location and measurements. If the name is blank or no city can be found, a helpful message appears below the search controls.

## Refresh weather

Select **↻ Refresh weather** to request updated conditions for the current city. The loading bar indicates an in-progress request; the dashboard records the time of the latest successful update.

## Error handling

Requests have connect and read timeouts and run on a worker thread. Connection problems, timeouts, HTTP failures, invalid JSON, unexpected API responses, unknown cities, missing fields, and invalid measurements are handled with visible status messages rather than freezing the window. Search and refresh remain available to retry after an error.
