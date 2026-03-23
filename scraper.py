import requests
from bs4 import BeautifulSoup
import json, os, time, urllib.request

BASE_URL = "https://ffpdelivery.ro/wp-admin/admin-ajax.php"
NONCE = "92bd92f7c5"

COOKIES = {
    "sbjs_migrations": "1418474375998%3D1",
    "sbjs_first_add": "fd%3D2026-03-22%2019%3A11%3A48%7C%7C%7Cep%3Dhttps%3A%2F%2Fffpdelivery.ro%2F%7C%7C%7Crf%3Dhttps%3A%2F%2Fwww.google.com%2F",
    "sbjs_current": "typ%3Dorganic%7C%7C%7Csrc%3Dgoogle%7C%7C%7Cmdm%3Dorganic%7C%7C%7Ccmp%3D%28none%29%7C%7C%7Ccnt%3D%28none%29%7C%7C%7Ctrm%3D%28none%29%7C%7C%7Cid%3D%28none%29",
    "sbjs_first": "typ%3Dorganic%7C%7C%7Csrc%3Dgoogle%7C%7C%7Cmdm%3Dorganic%7C%7C%7Ccmp%3D%28none%29%7C%7C%7Ccnt%3D%28none%29%7C%7C%7Ctrm%3D%28none%29%7C%7C%7Cid%3D%28none%29",
    "_ga": "GA1.1.114464852.1774206709",
    "sbjs_udata": "vst%3D2%7C%7C%7Cuip%3D%28none%29%7C%7C%7Cuag%3DMozilla%2F5.0%20%28Windows%20NT%2010.0%3B%20Win64%3B%20x64%29",
    "_ga_NC8NKZVWX0": "GS2.1.s1774241755$o2$g1$t1774243595$j60$l0$h0",
    "sbjs_current_add": "fd%3D2026-03-23%2005%3A26%3A36%7C%7C%7Cep%3Dhttps%3A%2F%2Fffpdelivery.ro%2F%7C%7C%7Crf%3Dhttps%3A%2F%2Fwww.google.com%2F",
    "sbjs_session": "pgs%3D3%7C%7C%7Ccpg%3Dhttps%3A%2F%2Fffpdelivery.ro%2F",
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36",
    "Referer": "https://ffpdelivery.ro/",
    "X-Requested-With": "XMLHttpRequest",
    "Accept": "*/*",
    "Accept-Language": "ru-UA,ru;q=0.9,en-CA;q=0.8",
    "Content-Type": "application/json; charset=utf-8",
}

PRODUCT_IDS = [
    '4796','4794','4792','4790','4788','1575','1569','1568','1567',
    '4341','1449','1447','1444','1443','5498','4373','4371','4369',
    '4367','4365','4363','4361','1472','4784','1563','1562','1561',
    '1560','1559','1558','1557','1556','1555','1554','1553','1552',
    '1551','4768','4359','4357','4354','4352','1565','1564',
    '1471','1470','1468','1467','1466','4390','4388','4386','4384',
    '4382','4380','4377','4375','1542','4786','4782','4780','4778',
    '4601','4599','4597','4397','4395','4393','1494','1493','4608',
    '4605','4603','4336','4334','4332','4330','4328','4326','4324',
    '4614','4612','4610','4558','4556','5427','5439','5429','5432',
    '5595','1498','1499','1500','1501','1502'
]

os.makedirs("images", exist_ok=True)
menu = []
errors = []

print(f"Начинаем парсинг {len(PRODUCT_IDS)} товаров...\n")

for i, pid in enumerate(PRODUCT_IDS):
    try:
        # ✅ GET запрос с параметрами в URL — как делает браузер
        r = requests.get(BASE_URL, params={
            "action": "get_quick_view_contents",
            "product_id": pid,
            "nonce": NONCE
        }, headers=HEADERS, cookies=COOKIES, timeout=10)

        data = r.json()

        if not data.get("success"):
            print(f"[{i+1}/{len(PRODUCT_IDS)}] ПРОПУЩЕН product_id={pid} | Ответ: {str(r.text)[:80]}")
            errors.append(pid)
            continue

        soup = BeautifulSoup(data["data"], "html.parser")

        name_el = soup.select_one("h1.product_title")
        name = name_el.text.strip() if name_el else f"product_{pid}"

        price_el = soup.select_one(".woocommerce-Price-amount")
        price = price_el.text.strip() if price_el else ""

        desc_el = soup.select_one(".woocommerce-product-details__short-description p")
        description = desc_el.text.strip() if desc_el else ""

        img_el = soup.select_one(".woocommerce-product-gallery__image a")
        img_url = img_el["href"] if img_el and img_el.get("href") else ""

        img_path = ""
        if img_url:
            img_path = f"images/product_{pid}.jpg"
            try:
                urllib.request.urlretrieve(img_url, img_path)
            except:
                img_path = ""

        menu.append({
            "id": pid,
            "name": name,
            "description": description,
            "price": price,
            "image_path": img_path,
            "image_url": img_url
        })

        print(f"[{i+1}/{len(PRODUCT_IDS)}] OK: {name} — {price}")
        time.sleep(0.5)

    except Exception as e:
        print(f"[{i+1}] Ошибка {pid}: {e}")
        errors.append(pid)

with open("menu.json", "w", encoding="utf-8") as f:
    json.dump(menu, f, ensure_ascii=False, indent=2)

print(f"\n{'='*50}")
print(f"Готово! Сохранено: {len(menu)} блюд")
print(f"Ошибок: {len(errors)}")
if errors:
    print(f"Проблемные ID: {errors}")