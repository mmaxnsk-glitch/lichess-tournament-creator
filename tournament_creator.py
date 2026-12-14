import os
import requests
import time
import json
from datetime import datetime, timedelta, timezone

TOKEN = os.environ.get("TWINK_TOKEN")
TEAM_ID = "this-team-is-for-botss"
BASE_URL = "https://lichess.org/api"

TOURNAMENTS_CONFIG = [
    ("Classic 30+0 PvP", "30+0", "standard"),
    ("Antichess PvP", "5+0", "antichess"),
    ("Blitz 5+0 PvP", "5+0", "standard"),
    ("Atomic PvP", "5+0", "atomic"),
    ("Rapid 10+0 PvP", "10+0", "standard"),
    ("Crazyhouse PvP", "5+0", "crazyhouse"),
    ("Classic 30+0 PvP", "30+0", "standard"),
    ("Horde PvP", "5+0", "horde"),
    ("Blitz 5+0 PvP", "5+0", "standard"),
    ("King of the Hill PvP", "5+0", "kingOfTheHill"),
    ("Rapid 10+0 PvP", "10+0", "standard"),
    ("Racing Kings PvP", "5+0", "racingKings"),
]

def check_existing_tournaments(headers):
    """Проверяет, есть ли уже созданные турниры на ближайшее время"""
    url = f"{BASE_URL}/team/{TEAM_ID}/arena"
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        now = datetime.now(timezone.utc)
        for line in response.text.splitlines():
            if line.strip():
                tour = json.loads(line)
                starts_at = tour.get("startsAt")
                if starts_at:
                    if isinstance(starts_at, int):
                        start_time = datetime.fromtimestamp(starts_at / 1000, tz=timezone.utc)
                    else:
                        start_time = datetime.fromisoformat(starts_at.replace("Z", "+00:00"))
                    
                    # Если есть турнир, который начнется в ближайшие 23 часа — значит, мы уже всё создали
                    if start_time > now and start_time < now + timedelta(hours=23):
                        print(f"Турниры уже созданы (ближайший старт: {start_time.strftime('%H:%M UTC')}). Ждем.")
                        return True
    except Exception as e:
        print(f"Ошибка проверки существующих турниров: {e}")
    return False

def create_tournaments():
    if not TOKEN:
        print("❌ Ошибка: TWINK_TOKEN не найден!")
        return

    headers = {"Authorization": f"Bearer {TOKEN}"}
    
    # 🔥 ПРОВЕРКА: Если турниры уже есть, выходим и ждем следующего часа
    if check_existing_tournaments(headers):
        return

    now = datetime.now(timezone.utc) 
    start_time = now.replace(minute=0, second=0, microsecond=0) + timedelta(hours=1)
    success_count = 0

    for i, (name, clock, variant) in enumerate(TOURNAMENTS_CONFIG):
        scheduled_start = start_time + timedelta(hours=2 * i)
        start_date_ms = int(scheduled_start.timestamp() * 1000)
        clock_time, clock_increment = map(int, clock.split("+"))
        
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
                print(f"✅ Создан: {name} (ID: {data['id']})")
                success_count += 1
            else:
                print(f"❌ Ошибка {name}: {response.text}")
        except Exception as e:
            print(f"❌ Сеть: {e}")
        time.sleep(2)

    print(f"Готово. Создано турниров: {success_count}/{len(TOURNAMENTS_CONFIG)}")

if __name__ == "__main__":
    create_tournaments()
