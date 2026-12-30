import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# prod/api_backend_source/run_full_e2e_test.py
import sys, os, io, time
from PIL import Image, ImageDraw
from fastapi.testclient import TestClient

print("1. Загрузка веб-сервера...")
from api.web_server import app

client = TestClient(app)

print("2. Создание тестового изображения...")
img = Image.new('RGB', (300, 300), color=(255, 255, 255))
d = ImageDraw.Draw(img)
d.rectangle([20, 20, 280, 280], outline=(0, 0, 0), width=2)
d.text((50, 140), "Деталь Фланец D100", fill=(0, 0, 0))

buf = io.BytesIO()
img.save(buf, format='PNG')
buf.seek(0)

print("3. Отправка сетевого POST запроса на /api/analyze...")
t0 = time.time()
response = client.post(
    "/api/analyze",
    files={"file": ("flange.png", buf, "image/png")},
    data={"user_clarifications": "Материал Сталь 45"}
)
dt = time.time() - t0

print(f"4. Время выполнения: {dt:.2f} сек")
print(f"   Статус HTTP ответа: {response.status_code}")
data = response.json()
print("   Ответ:", {k: v for k, v in data.items() if k != "preview_png_base64"})

if response.status_code == 200 and data.get("ok"):
    print("\n--- ВСЕ ТЕСТЫ ПРОЙДЕНЫ [PASSED] ---")
    sys.exit(0)
else:
    print("\n--- ТЕСТ СБОЙ [FAILED] ---")
    sys.exit(1)
