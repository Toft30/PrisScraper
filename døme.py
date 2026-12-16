import json, sqlite3, time
from datetime import datetime
import requests
from bs4 import BeautifulSoup

HEADERS = {"User-Agent": "Mozilla/5.0 (privat prisovervaking)"}

def hent_pris(url):
    html = requests.get(url, headers=HEADERS, timeout=15).text
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(tag.string)
        except (TypeError, json.JSONDecodeError):
            continue
        for item in data if isinstance(data, list) else [data]:
            if item.get("@type") == "Product":
                offer = item.get("offers", {})
                offer = offer[0] if isinstance(offer, list) else offer
                return item.get("name"), float(offer.get("price"))
    return None, None

db = sqlite3.connect("prisar.db")
db.execute("CREATE TABLE IF NOT EXISTS pris (url TEXT, namn TEXT, pris REAL, tid TEXT)")

for url in ["https://www.komplett.no/product/..."]:  # legg inn dine produkt
    namn, pris = hent_pris(url)
    if pris:
        db.execute("INSERT INTO pris VALUES (?,?,?,?)",
                   (url, namn, pris, datetime.now().isoformat()))
        print(f"{namn}: {pris} kr")
    time.sleep(3)
db.commit() 