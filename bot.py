import os
import requests
from flask import Flask, request, jsonify
from datetime import datetime

app = Flask(__name__)

# Токен бота (вставим позже)
BOT_TOKEN = os.environ.get("BOT_TOKEN", "")

# API погоды (бесплатный, без ключа)
WEATHER_API = "https://api.open-meteo.com/v1/forecast"

# Города и их координаты
CITIES = {
    "москва": (55.7558, 37.6173),
    "санкт-петербург": (59.9343, 30.3351),
    "питер": (59.9343, 30.3351),
    "екатеринбург": (56.8389, 60.6057),
    "новосибирск": (55.0084, 82.9357),
    "казань": (55.7887, 49.1221),
    "краснодар": (45.0355, 38.9753),
    "владивосток": (43.1198, 131.8869),
    "нижний новгород": (56.2965, 43.9361),
    "самара": (53.2001, 50.1500),
}

def get_weather(city: str) -> dict:
    """Получить погоду для города"""
    city_lower = city.lower().strip()
    
    if city_lower not in CITIES:
        return {"error": f"Город '{city}' не найден. Доступные: {', '.join(CITIES.keys())}"}
    
    lat, lon = CITIES[city_lower]
    
    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": "temperature_2m,precipitation,precipitation_probability,weathercode,wind_speed_10m,relative_humidity_2m,uv_index",
        "timezone": "auto",
        "forecast_days": 1,
    }
    
    try:
        response = requests.get(WEATHER_API, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        hourly = data["hourly"]
        temps = hourly["temperature_2m"]
        
        return {
            "city": city.title(),
            "temp_min": round(min(temps), 1),
            "temp_max": round(max(temps), 1),
            "precipitation": round(sum(hourly["precipitation"]), 1),
            "wind": round(sum(hourly["wind_speed_10m"]) / len(hourly["wind_speed_10m"]), 1),
            "humidity": round(sum(hourly["relative_humidity_2m"]) / len(hourly["relative_humidity_2m"])),
            "uv": max(hourly["uv_index"]),
        }
    except Exception as e:
        return {"error": f"Ошибка получения погоды: {str(e)}"}

def analyze_weather(weather: dict) -> str:
    """Анализировать погоду и дать рекомендации"""
    if "error" in weather:
        return weather["error"]
    
    temp_min = weather["temp_min"]
    temp_max = weather["temp_max"]
    precip = weather["precipitation"]
    wind = weather["wind"]
    humidity = weather["humidity"]
    uv = weather["uv"]
    
    # Определяем статус
    if temp_min < -25:
        status = "⚠️️ ОПАСНЫЙ МОРОЗ"
    elif temp_min < -20:
        status = "️ ЭКСТРЕМАЛЬНЫЙ МОРОЗ"
    elif temp_min < -15:
        status = "ОЧЕНЬ СИЛЬНЫЙ МОРОЗ"
    elif temp_min < -10:
        status = "СИЛЬНЫЙ МОРОЗ"
    elif temp_min < -5:
        status = "МОРОЗ"
    elif temp_min < 0:
        status = "ЛЁГКИЙ МОРОЗ"
    elif temp_max > 30:
        status = "СИЛЬНАЯ ЖАРА"
    elif temp_max > 25:
        status = "ЖАРКО"
    elif temp_max > 20:
        status = "ТЕПЛО"
    elif temp_max > 10:
        status = "УМЕРЕННО"
    else:
        status = "ПРОХЛАДНО"
    
    # Рекомендации для мужчины
    if temp_min < -20:
        man_clothes = "Термобелье + флис + длинный пуховик/шуба"
        man_shoes = "Зимние сапоги на меху (на 1 размер больше)"
        man_acc = "Меховая шапка, шарф (лицо закрыть), варежки, крем от обморожения"
        man_advice = "️ На улице не более 15-20 минут!"
    elif temp_min < -10:
        man_clothes = "Пуховик/шуба, термобелье, 2-3 слоя"
        man_shoes = "Зимние ботинки на меху, тёплые носки"
        man_acc = "Шапка, шарф, перчатки"
        man_advice = "Термобелье обязательно"
    elif temp_min < 0:
        man_clothes = "Зимняя куртка/пальто"
        man_shoes = "Зимние ботинки"
        man_acc = "Шапка, шарф, перчатки"
        man_advice = "Можно без термобелья"
    elif temp_min < 10:
        man_clothes = "Куртка/ветровка + свитер"
        man_shoes = "Кроссовки/ботинки"
        man_acc = "Лёгкая шапка по желанию"
        man_advice = "Возьмите кофту — может быть прохладно"
    elif temp_min < 20:
        man_clothes = "Джинсовка/ветровка + футболка/рубашка"
        man_shoes = "Кроссовки/мокасины"
        man_acc = "Солнцезащитные очки при солнце"
        man_advice = "Одевайтесь слоями"
    elif temp_min < 25:
        man_clothes = "Футболка/рубашка + лёгкие брюки"
        man_shoes = "Кроссовки/сандалии"
        man_acc = "Солнцезащитные очки, кепка"
        man_advice = "Лёгкая одежда из натуральных тканей"
    else:
        man_clothes = "Шорты + футболка/майка"
        man_shoes = "Сандалии/лёгкие кроссовки"
        man_acc = "Кепка, солнцезащитные очки, крем SPF"
        man_advice = "Пейте больше воды! Избегайте солнца 12:00-16:00"
    
    # Рекомендации для женщины
    if temp_min < -20:
        woman_clothes = "Длинная шуба/пуховик (до щиколоток), термобелье, колготки 120+ den"
        woman_shoes = "Сапоги на меху (на размер больше), шерстяные носки"
        woman_acc = "Шапка+шарф (лицо закрыть), варежки, крем от обморожения"
        woman_advice = "️ Минимум времени на улице! НИКАКИХ каблуков!"
    elif temp_min < -10:
        woman_clothes = "Длинный пуховик/шуба, термобелье, колготки 100+ den"
        woman_shoes = "Сапоги на меху, тёплые носки"
        woman_acc = "Шапка, шарф, тёплые перчатки"
        woman_advice = "Термобелье обязательно. Откажитесь от каблуков"
    elif temp_min < 0:
        woman_clothes = "Утеплённое пальто/пуховик"
        woman_shoes = "Сапоги/ботинки на меху"
        woman_acc = "Шапка, шарф, перчатки"
        woman_advice = "Колготки 60+ den"
    elif temp_min < 10:
        woman_clothes = "Пальто/куртка + свитер"
        woman_shoes = "Ботильоны/сапоги"
        woman_acc = "Лёгкий шарф, перчатки"
        woman_advice = "Можно колготки 40 den"
    elif temp_min < 20:
        woman_clothes = "Тренч/джинсовка + блузка/кофта"
        woman_shoes = "Балетки/кроссовки/лоферы"
        woman_acc = "Шарф лёгкий, очки"
        woman_advice = "Одевайтесь слоями"
    elif temp_min < 25:
        woman_clothes = "Платье/юбка + лёгкая кофта ИЛИ джинсы + блузка"
        woman_shoes = "Балетки/сандалии/кроссовки"
        woman_acc = "Солнцезащитные очки, шляпа от солнца"
        woman_advice = "Натуральные ткани"
    else:
        woman_clothes = "Сарафан/шорты + топ/майка"
        woman_shoes = "Сандалии/босоножки"
        woman_acc = "Шляпа с полями, очки, крем SPF 30+"
        woman_advice = "Светлая одежда из льна/хлопка"
    
    # Корректировки для женщины
    if wind > 7:
        woman_advice += " Избегайте широких юбок/платьев"
    if precip > 0:
        woman_acc += ", зонт"
        woman_shoes = "Непромокаемая обувь"
    
    # Рекомендации для ребёнка
    if temp_min < -20:
        child_clothes = "⚠️ По возможности остаться дома! Термобелье + флис + комбинезон до -30°C"
        child_shoes = "Валенки/унты, 2 пары шерстяных носков"
        child_acc = "Шапка+шлем, шарф-снуд, варежки, крем на лицо"
        child_advice = "⚠️ Прогулка не более 15-20 минут! Грелки в обувь"
    elif temp_min < -10:
        child_clothes = "Термобелье + флисовый комбинезон + пуховик"
        child_shoes = "Зимние сапоги на меху, шерстяные носки"
        child_acc = "Шапка (уши закрыты), шарф, варежки, крем от обветривания"
        child_advice = "Прогулка не более 30-40 минут"
    elif temp_min < 0:
        child_clothes = "Тёплый комбинезон/пуховик, 2 слоя одежды"
        child_shoes = "Зимние ботинки на меху"
        child_acc = "Шапка, шарф, варежки"
        child_advice = "Термобелье обязательно"
    elif temp_min < 10:
        child_clothes = "Утеплённая куртка + кофта, лёгкие брюки"
        child_shoes = "Кроссовки/ботинки"
        child_acc = "Лёгкая шапка, перчатки"
        child_advice = "Возьмите кофту с собой"
    elif temp_min < 20:
        child_clothes = "Ветровка/джинсовка + футболка/кофта"
        child_shoes = "Кроссовки"
        child_acc = "Кепка/панама при солнце"
        child_advice = "Одевайтесь слоями"
    elif temp_min < 25:
        child_clothes = "Футболка + лёгкие брюки/шорты"
        child_shoes = "Кроссовки/сандалии"
        child_acc = "Панама/кепка, очки детские"
        child_advice = "Головной убор обязателен на солнце"
    else:
        child_clothes = "Шорты + футболка/майка"
        child_shoes = "Сандалии"
        child_acc = "Панама, очки, крем SPF 50"
        child_advice = "⚠️ Избегать солнца 12:00-16:00! Пить воду"
    
    # Корректировки для ребёнка
    if precip > 5:
        child_clothes = "Непромокаемый комбинезон/дождевик поверх, " + child_clothes
        child_shoes = "Резиновые сапоги + тёплые носки"
        child_acc += ", зонт"
        child_advice = "️ НЕ БЕГАТЬ! Только шагом"
    elif precip > 0:
        child_acc += ", зонт"
    
    # Предупреждения
    warnings = []
    if temp_min < -25:
        warnings.append("ОПАСНЫЙ МОРОЗ! Риск обморожения за 10-15 минут")
    elif temp_min < -20:
        warnings.append("ЭКСТРЕМАЛЬНЫЙ МОРОЗ! Ограничьте время на улице")
    
    if wind > 15:
        warnings.append(f"ШТОРМОВОЙ ВЕТЕР {wind} м/с!")
    elif wind > 10 and temp_min < -10:
        warnings.append("ВЕТРО-ХОЛОДОВОЙ ИНДЕКС ОПАСНЫЙ — ощущается на 5-10°C холоднее")
    
    if uv >= 8:
        warnings.append("ОПАСНОЕ СОЛНЦЕ — избегайте пребывания на улице 12:00-16:00")
    elif uv >= 6:
        warnings.append("Высокий УФ — обязателен крем SPF 30+ и очки")
    
    # Формируем ответ
    response = f"""📍 {weather['city']}, {datetime.now().strftime('%d %B %Y')}
️ {weather['temp_min']}°C ... {weather['temp_max']}°C | 💧 {weather['humidity']}% | 💨 {weather['wind']} м/с | ☔ {weather['precipitation']} мм
⚠️ {status}

👨 МУЖЧИНА:
 {man_clothes}
👟 {man_shoes}
🎒 {man_acc}
💡 {man_advice}

 ЖЕНЩИНА:
🧥 {woman_clothes}
👟 {woman_shoes}
🎒 {woman_acc}
💡 {woman_advice}

👶 РЕБЁНОК:
🧥 {child_clothes}
👟 {child_shoes}
🎒 {child_acc}
 {child_advice}"""
    
    if warnings:
        response += f"\n\n🚨 {' | '.join(warnings)}"
    
    return response

@app.route('/webhook', methods=['POST'])
def webhook():
    """Обработка сообщений от Telegram"""
    try:
        data = request.json
        
        # Проверяем, есть ли сообщение
        if 'message' not in data:
            return jsonify({"ok": True})
        
        message = data['message']
        chat_id = message['chat']['id']
        text = message.get('text', '').strip()
        
        # Обработка команды /start
        if text == '/start':
            response_text = """Привет! Я бот «Погода для 7Я» 🌤️

Напиши мне название города, и я расскажу, как одеться всей семье!

Например:
• Москва
• Санкт-Петербург
• Екатеринбург

Доступные города: Москва, Санкт-Петербург, Екатеринбург, Новосибирск, Казань, Краснодар, Владивосток, Нижний Новгород, Самара"""
            
        else:
            # Пытаемся найти город
            city = text.lower()
            weather = get_weather(city)
            response_text = analyze_weather(weather)
        
        # Отправляем ответ в Telegram
        url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
        payload = {
            "chat_id": chat_id,
            "text": response_text,
            "parse_mode": "HTML"
        }
        requests.post(url, json=payload, timeout=10)
        
        return jsonify({"ok": True})
    
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"ok": True})

@app.route('/', methods=['GET'])
def index():
    """Проверка работоспособности"""
    return "Бот работает!"

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)