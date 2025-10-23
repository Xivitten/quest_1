import os
import json
import csv
import requests
import statistics
from time import sleep

# Функция чтения из JSON или CSV, смотря какой есть (приоритет - JSON)
def read_cities():
  if os.path.exists('./helpers/ru.json'):
    print("Найден ru.json, читаем из JSON...")
    try:
      # Читаем JSON
      with open('./helpers/ru.json', 'r') as file:
        cities_data = json.load(file)
        return cities_data
    except json.JSONDecodeError:
      print("Ошибка: Не удалось декодировать JSON из файла")
    
  elif os.path.exists('./helpers/ru.csv'):
    print("Найден ru.csv, читаем из CSV...")
    cities_data = []
    with open('./helpers/ru.csv', 'r', encoding='utf-8') as f:
      reader = csv.DictReader(f)
      for row in reader:
        cities_data.append({
          'city': row['city'],
          'lat': row['lat'],
          'lng': row['lng']
        })
      return cities_data
  else:
    print("Файлы ru.json или ru.csv не найдены!")
    return []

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

# Функция сравнительной характеристики
def analyse_weather(weather_data):

  if not weather_data:
    return None
  # Извлекаем данные по каждому параметру
  temperatures = [city['temperature'] for city in weather_data]
  feels_like = [city['feels_like'] for city in weather_data]
  humidities = [city['humidity'] for city in weather_data]
  pressures = [city['pressure'] for city in weather_data]
  wind_speeds = [city['wind_speed'] for city in weather_data]

  # Находим экстремальные значения для температуры
  max_temp = max(temperatures)
  min_temp = min(temperatures)
  max_temp_city = next(city for city in weather_data if city['temperature'] == max_temp)
  min_temp_city = next(city for city in weather_data if city['temperature'] == min_temp)
    
  # Находим экстремальные значения для влажности
  max_humidity = max(humidities)
  min_humidity = min(humidities)
  max_humidity_city = next(city for city in weather_data if city['humidity'] == max_humidity)
  min_humidity_city = next(city for city in weather_data if city['humidity'] == min_humidity)
    
  # Находим экстремальные значения для давления
  max_pressure = max(pressures)
  min_pressure = min(pressures)
  max_pressure_city = next(city for city in weather_data if city['pressure'] == max_pressure)
  min_pressure_city = next(city for city in weather_data if city['pressure'] == min_pressure)
    
  # Находим экстремальные значения для ветра
  max_wind = max(wind_speeds)
  min_wind = min(wind_speeds)
  max_wind_city = next(city for city in weather_data if city['wind_speed'] == max_wind)
  min_wind_city = next(city for city in weather_data if city['wind_speed'] == min_wind)
  
  # Собираем в один словарь
  statistics_result = {
    'general': {
      'total_cities': len(weather_data),
      'avg_temperature': round(statistics.mean(temperatures), 1),
      'avg_feels_like': round(statistics.mean(feels_like), 1),
      'avg_humidity': round(statistics.mean(humidities), 1),
      'avg_pressure': round(statistics.mean(pressures), 1),
      'avg_wind_speed': round(statistics.mean(wind_speeds), 1)
    },
    'temperature': {
        'max': {'value': max_temp, 'city': max_temp_city['city']},
        'min': {'value': min_temp, 'city': min_temp_city['city']}
    },
    'humidity': {
        'max': {'value': max_humidity, 'city': max_humidity_city['city']},
        'min': {'value': min_humidity, 'city': min_humidity_city['city']}
    },
    'pressure': {
        'max': {'value': max_pressure, 'city': max_pressure_city['city']},
        'min': {'value': min_pressure, 'city': min_pressure_city['city']}
    },
    'wind': {
        'max': {'value': max_wind, 'city': max_wind_city['city']},
        'min': {'value': min_wind, 'city': min_wind_city['city']}
    }
  }

  return statistics_result

# Функция вывода статистики в консоль
def print_detailed_statistics(stats):
  print("\n" + "="*70)
  print("   ДЕТАЛЬНАЯ СТАТИСТИКА ПОГОДЫ ПО ГОРОДАМ РОССИИ")
  print("="*70)

  general = stats['general']
  print(f"\n ОБЩАЯ ИНФОРМАЦИЯ:")
  print(f"   • Всего городов: {general['total_cities']}")
    
  print(f"\n ТЕМПЕРАТУРА:")
  print(f"   • Средняя температура: {general['avg_temperature']}°C")
  print(f"   • Средняя ощущаемая: {general['avg_feels_like']}°C")
  print(f"   ↗ Максимальная: {stats['temperature']['max']['value']}°C ({stats['temperature']['max']['city']})")
  print(f"   ↘ Минимальная: {stats['temperature']['min']['value']}°C ({stats['temperature']['min']['city']})")

  print(f"\n ВЛАЖНОСТЬ:")
  print(f"   • Средняя влажность: {general['avg_humidity']}%")
  print(f"   ↗ Максимальная: {stats['humidity']['max']['value']}% ({stats['humidity']['max']['city']})")
  print(f"   ↘ Минимальная: {stats['humidity']['min']['value']}% ({stats['humidity']['min']['city']})")
  
  print(f"\n ДАВЛЕНИЕ:")
  print(f"   • Среднее давление: {general['avg_pressure']} мм рт.ст.")
  print(f"   ↗ Максимальное: {stats['pressure']['max']['value']} мм рт.ст. ({stats['pressure']['max']['city']})")
  print(f"   ↘ Минимальное: {stats['pressure']['min']['value']} мм рт.ст. ({stats['pressure']['min']['city']})")
    
  print(f"\n ВЕТЕР:")
  print(f"   • Средняя скорость: {general['avg_wind_speed']} м/с")
  print(f"   ↗ Максимальная: {stats['wind']['max']['value']} м/с " f"({stats['wind']['max']['city']})")
  print(f"   ↘ Минимальная: {stats['wind']['min']['value']} м/с ({stats['wind']['min']['city']})")

# Функция сохранения в txt файл
def save_to_txt(weather_data, stats, failed_cities, filename='./saved/weather_statistics.txt'):
  with open(filename, 'w', encoding='utf-8') as f:
    f.write("=" * 70 + "\n")
    f.write(" АНАЛИЗ ПОГОДЫ ПО ГОРОДАМ РОССИИ\n")
    f.write("=" * 70 + "\n\n")
        
    # Общая статистика
    f.write("ОБЩАЯ СТАТИСТИКА:\n")
    f.write("-" * 50 + "\n")
    f.write(f"Всего городов обработано: {stats['general']['total_cities']}\n")
        
    # Температура
    f.write("ТЕМПЕРАТУРА:\n")
    f.write("-" * 50 + "\n")
    f.write(f"Средняя температура: {stats['general']['avg_temperature']}°C\n")
    f.write(f"Средняя ощущаемая температура: {stats['general']['avg_feels_like']}°C\n")
    f.write(f"Максимальная температура: {stats['temperature']['max']['value']}°C ({stats['temperature']['max']['city']})\n")
    f.write(f"Минимальная температура: {stats['temperature']['min']['value']}°C ({stats['temperature']['min']['city']})\n")
        
    # Влажность
    f.write("ВЛАЖНОСТЬ:\n")
    f.write("-" * 50 + "\n")
    f.write(f"Средняя влажность: {stats['general']['avg_humidity']}%\n")
    f.write(f"Максимальная влажность: {stats['humidity']['max']['value']}% ({stats['humidity']['max']['city']})\n")
    f.write(f"Минимальная влажность: {stats['humidity']['min']['value']}% ({stats['humidity']['min']['city']})\n\n")
        
    # Давление
    f.write("ДАВЛЕНИЕ:\n")
    f.write("-" * 50 + "\n")
    f.write(f"Среднее давление: {stats['general']['avg_pressure']} мм рт.ст.\n")
    f.write(f"Максимальное давление: {stats['pressure']['max']['value']} мм рт.ст. ({stats['pressure']['max']['city']})\n")
    f.write(f"Минимальное давление: {stats['pressure']['min']['value']} мм рт.ст. ({stats['pressure']['min']['city']})\n\n")
        
    # Ветер
    f.write("ВЕТЕР:\n")
    f.write("-" * 50 + "\n")
    f.write(f"Средняя скорость ветра: {stats['general']['avg_wind_speed']} м/с\n")
    f.write(f"Максимальная скорость ветра: {stats['wind']['max']['value']} м/с ({stats['wind']['max']['city']})\n")
    f.write(f"Минимальная скорость ветра: {stats['wind']['min']['value']} м/с ({stats['wind']['min']['city']})\n\n")

    # Подробные данные по городам
    f.write("ПОДРОБНЫЕ ДАННЫЕ ПО ГОРОДАМ:\n")
    f.write("-" * 70 + "\n")
    for i, city in enumerate(weather_data, 1):
      f.write(f"{i:2d}. {city['city']:20} | "
        f"Темп: {city['temperature']:3}°C | "
        f"Ощущ: {city['feels_like']:3}°C | "
        f"Вл: {city['humidity']:2}% | "
        f"Дав: {city['pressure']:3} мм | "
        f"Вет: {city['wind_speed']:3} м/с | \n")
        
    # Города с ошибками
    if failed_cities:
      f.write("ГОРОДА С ОШИБКАМИ ЗАПРОСА:\n")
      f.write("-" * 50 + "\n")
      for city in failed_cities:
        f.write(f"• {city}\n")
      f.write("\n")
        
    # Время создания отчета
    from datetime import datetime
    f.write(f"Отчет создан: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

# main функция
def main():
  YANDEX_API_KEY = '0c77426d-8fbe-4cdc-9d16-4ca2aaab145c'

  # Чтение из файла
  cities_data = read_cities()

  if not cities_data:
    print("Не найдены данные о городах!")
    return

  weather_results = []
  failed_cities = []
  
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
      print(f"""
          Город: {weather['city']}
          Температура: {weather['temperature']}°C (ощущается как {weather['feels_like']}°C)
          Влажность: {weather['humidity']}%
          Давление: {weather['pressure']} мм рт.ст.
          Ветер: {weather['wind_speed']} м/с
        """)
    else:
      failed_cities.append(city_name)
      print(f"   ✗ Ошибка получения данных")

    sleep(0.5)

  if weather_results:
    # Начинаем анализ
    stats = analyse_weather(weather_results)
    # Выводим анализ
    print_detailed_statistics(stats)
    # Сохраняем результат
    save_to_txt(weather_results, stats, failed_cities, './saved/weather_statistics.txt')
        
    print(f"\n Данные сохранены в weather_statistics.txt")
    
    # Если есть города, по которым не удалось получить информацию
    if failed_cities:
      print(f"\n  Не удалось получить данные для {len(failed_cities)} городов:")
      for city in failed_cities:
        print(f"   • {city}")
  else:
    print("Не удалось получить данные ни для одного города")


if __name__ == "__main__":
  main()