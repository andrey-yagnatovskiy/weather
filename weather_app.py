import os

import requests
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("API_KEY")


def get_current_weather(
    city: str | None = None,
    latitude: float | None = None,
    longitude: float | None = None,
) -> dict | None:
    if city:
        coordinates = get_coordinates(city)
        if coordinates is None:
            return None
        latitude, longitude = coordinates

    if latitude is not None and longitude is not None:
        return get_weather_by_coordinates(latitude, longitude)
    return None


def _get_openweather_data(path: str, params: dict) -> dict | list | None:
    if not API_KEY or API_KEY == "...":
        print("Укажи ключ OpenWeather в API_KEY в файле .env.")
        return None

    url = f"https://api.openweathermap.org/{path}"
    try:
        response = requests.get(url, params={**params, "appid": API_KEY}, timeout=10)
    except requests.RequestException:
        print("Не удалось подключиться к OpenWeather. Проверь интернет-соединение.")
        return None

    if response.status_code == 401:
        print("OpenWeather отклонил API-ключ. Проверь, что ключ указан верно и активирован.")
        return None

    if response.status_code != 200:
        print(f"OpenWeather вернул ошибку HTTP {response.status_code}.")
        return None

    try:
        return response.json()
    except requests.exceptions.JSONDecodeError:
        print("OpenWeather вернул некорректный ответ.")
        return None


def get_coordinates(city: str) -> tuple[float, float] | None:
    locations = _get_openweather_data("geo/1.0/direct", {"q": city, "limit": 1, "lang": "ru"})
    if locations is None:
        return None
    if locations == []:
        print(f"Город не найден: {city}")
        return None

    try:
        return locations[0]["lat"], locations[0]["lon"]
    except (KeyError, TypeError):
        print("OpenWeather не вернул координаты города.")
        return None


def get_weather_by_coordinates(lat: float, lon: float) -> dict | None:
    weather = _get_openweather_data(
        "data/2.5/weather", {"lat": lat, "lon": lon, "units": "metric", "lang": "ru"}
    )
    if weather is None or isinstance(weather, dict):
        return weather

    print("OpenWeather вернул данные о погоде в неожиданном формате.")
    return None


def main() -> None:
    try:
        city = input("Введи город: ").strip()
    except (EOFError, KeyboardInterrupt):
        return

    if not city:
        print("Название города не указано.")
        return

    weather = get_current_weather(city=city)
    if weather is None:
        return

    try:
        temperature = weather["main"]["temp"]
        description = weather["weather"][0]["description"]
    except (KeyError, IndexError, TypeError):
        print("OpenWeather не вернул температуру или описание погоды.")
        return

    print(f"Погода в {city}: {temperature}°C, {description}")


if __name__ == "__main__":
    main()
