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
        element = data if isinstance(data, list) else [data]
        # Nokre sider (t.d. Power) legg alt inni ei "@graph"-liste
        if isinstance(data, dict) and "@graph" in data:
            element = data["@graph"]
        for item in element:
            if item.get("@type") == "Product":
                offer = item.get("offers", {})
                offer = offer[0] if isinstance(offer, list) else offer
                return item.get("name"), float(offer.get("price"))
    return None, None

db = sqlite3.connect("prisar.db")
db.execute("CREATE TABLE IF NOT EXISTS pris (url TEXT, namn TEXT, pris REAL, tid TEXT)")

produkt = {
    "AirPods Pro 3": [
        "https://www.elkjop.no/product/tv-lyd-og-smarte-hjem/hodetelefoner-og-tilbehor/hodetelefoner/apple-airpods-pro-gen-3-2025-helt-tradlose-hodetelefoner/982641",
        "https://www.power.no/tv-og-lyd/hodetelefoner/true-wireless-hodetelefoner/apple-airpods-pro-3/p-4157161/store/",
    ],
    "Sony WH-1000XM5": [
        "https://www.elkjop.no/product/tv-lyd-og-smarte-hjem/hodetelefoner-og-tilbehor/hodetelefoner/sony-wh-1000xm5-tradlose-around-ear-hodetelefoner-sorthardcase/459129",
        "https://www.power.no/sony-wh-1000xm5-traadloes-stoeyreduserende-hodetelefoner-svart/p-1478246/?q=sony%20wh-100",
    ],
}

for produktnamn, urlar in produkt.items():
    print(f"\n{produktnamn}")
    for url in urlar:
        try:
            namn, pris = hent_pris(url)
        except requests.RequestException as feil:
            print(f"  Klarte ikkje hente sida ({type(feil).__name__})  –  {url}")
            continue
        if pris:
            db.execute("INSERT INTO pris VALUES (?,?,?,?)",
                       (url, produktnamn, pris, datetime.now().isoformat()))
            print(f"  {pris} kr  –  {url}")
        else:
            print(f"  Fann ikkje pris  –  {url}")
        time.sleep(3)
db.commit()