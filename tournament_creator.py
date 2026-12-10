import os
import requests
import time
from datetime import datetime, timedelta, timezone # Добавлен timezone

# Токен берется из переменных окружения GitHub Actions
TOKEN = os.environ.get("TWINK_TOKEN")
TEAM_ID = "zipfile_chess_bot"
BASE_URL = "https://lichess.org/api"

# Конфигурация: (Название, Контроль, Вариант)
TOURNAMENTS_CONFIG = [
    ("Bullet 1+0 PvP", "1+0", "standard"),
    ("Antichess PvP", "5+0", "antichess"),
    ("Blitz 5+0 PvP", "5+0", "standard"),
    ("Atomic PvP", "5+0", "atomic"),
    ("Rapid 10+0 PvP", "10+0", "standard"),
    ("Crazyhouse PvP", "5+0", "crazyhouse"),
    ("Bullet 1+0 PvP", "1+0", "standard"),
    ("Horde PvP", "5+0", "horde"),
    ("Blitz 5+0 PvP", "5+0", "standard"),
    ("King of the Hill PvP", "5+0", "kingOfTheHill"),
    ("Rapid 10+0 PvP", "10+0", "standard"),
    ("Racing Kings PvP", "5+0", "racingKings"),
]

def create_tournaments():
    if not TOKEN:
        print("❌ Ошибка: TWINK_TOKEN не найден!")
        return

    headers = {"Authorization": f"Bearer {TOKEN}"}
    # Исправлено на timezone.utc
    now = datetime.now(timezone.utc) 
    start_time = now.replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)
    
    created_tournaments = []

    for i, (name, clock, variant) in enumerate(TOURNAMENTS_CONFIG):
        scheduled_start = start_time + timedelta(hours=2 * i)
        start_date_ms = int(scheduled_start.timestamp() * 1000)
        clock_time, clock_increment = map(int, clock.split("+"))
        
        # 🔥 ИСПРАВЛЕННЫЙ PAYLOAD: 
        # Используем плоскую структуру (dot notation) для условий и строки "true" для булевых значений
        payload = {
            "name": name,
            "clockTime": clock_time,
            "clockIncrement": clock_increment,
            "minutes": 120,
            "startDate": start_date_ms,
            "variant": variant,
            "rated": "true",
            "conditions.teamMember.teamId": TEAM_ID,
            "conditions.bots": "true"
        }
        
        try:
            response = requests.post(f"{BASE_URL}/tournament", headers=headers, data=payload, timeout=30)
            if response.status_code == 200:
                data = response.json()
                created_tournaments.append({
                    "id": data["id"], 
                    "name": name, 
                    "start": scheduled_start.strftime('%H:%M UTC')
                })
                print(f"✅ Создан: {name} (ID: {data['id']})")
            else:
                print(f"❌ Ошибка {name}: {response.text}")
        except Exception as e:
            print(f"❌ Сеть: {e}")
        time.sleep(2)

    if created_tournaments:
        send_club_notification(created_tournaments, headers)

def send_club_notification(tournaments, headers):
    message_lines = ["📢 **Созданы турниры на ближайшие 24 часа:**", ""]
    for t in tournaments:
        url = f"https://lichess.org/tournament/{t['id']}"
        message_lines.append(f"• **{t['name']}** (старт: {t['start']}) -> [Присоединиться]({url})")
    
    full_message = "\n".join(message_lines)
    try:
        response = requests.post(f"{BASE_URL}/team/{TEAM_ID}/pm-all", headers=headers, data={"message": full_message}, timeout=30)
        if response.status_code == 200:
            print("📣 Уведомление отправлено участникам клуба!")
        else:
            print(f"❌ Ошибка уведомления: {response.text}")
    except Exception as e:
        print(f"❌ Сеть: {e}")

if __name__ == "__main__":
    create_tournaments()
