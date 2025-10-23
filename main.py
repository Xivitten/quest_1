import json
import requests
from time import sleep


# Функция получения погоды
def get_yandex_weather(api_key, lat, lon, city_name):
  url = "https://api.weather.yandex.ru/v2/forecast"

  headers = {
    'X-Yandex-Weather-Key': api_key
  }

  params = {
    'lat': lat,
    'lon': lon,
    'lang': 'ru_RU',
    'limit': 1,
    'hours': False,
    'extra': False
  }

  try:
    response = requests.get(url, headers=headers, params=params, timeout=10)

    # КОД 200 = OK
    if response.status_code == 200:
      data = response.json()

      # Данные получены, извлекаем погоду
      fact = data['fact']

      weather_info = {
        'city': city_name,
        'temperature': fact['temp'],
        'feels_like': fact['feels_like'],
        'humidity': fact['humidity'],
        'pressure': fact['pressure_mm'],
        'wind_speed': fact['wind_speed']
      }

      return weather_info
    elif response.status_code == 403:
      print(f"Ошибка: Неверный API ключ для города {city_name}")
      return None
    else:
      print(f"Ошибка HTTP {response.status_code} для города {city_name}")
      return None
  except requests.exceptions.RequestException as e:
    print(f"Ошибка соединения для города {city_name}: {e}")
    return None
  except KeyError as e:
    print(f"Ошибка парсинга данных для города {city_name}: {e}")
    return None
  except Exception as e:
    print(f"Неизвестная ошибка для города {city_name}: {e}")
    return None

# main функция
def main():
  YANDEX_API_KEY = '0c77426d-8fbe-4cdc-9d16-4ca2aaab145c'

  try:
    # Читаем JSON
    with open('./helpers/ru.json', 'r') as file:
      cities_data = json.load(file)
  except FileNotFoundError:
    print("Ошибка: Файл 'ru.json' не найден")
  except json.JSONDecodeError:
    print("Ошибка: Не удалось декодировать JSON из файла")

  weather_results = []

  # Возьмем для теста первые 10 городов, извлечем из них необходимые для работы с Яндекс.Погода данные (широта и долгота)
  for i, city_data in enumerate(cities_data[:10]):
    city_name = city_data['city']
    lat = city_data['lat']
    lon = city_data['lng']

    print(f"({i+1}/{min(10, len(cities_data))}) Запрос погоды для {city_name}...")

    # Отправляем запрос
    weather = get_yandex_weather(YANDEX_API_KEY, lat, lon, city_name)

    # Если получен ответ
    if weather:
      weather_results.append(weather)
      print(f"   ✓ Успешно: {weather['temperature']}°C")
    else:
      print(f"   ✗ Ошибка получения данных")

    sleep(0.5)

if __name__ == "__main__":
  main()