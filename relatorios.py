from selenium import webdriver
from pathlib import Path
import time
from dotenv import load_model, load_dotenv

driver = webdriver.Firefox()

input("Faça login manualmente e pressione ENTER")

Path("relatorios").mkdir(exist_ok=True)

load_dotenv()

# Recupera a URL base do .env (e define um valor padrão caso o .env não seja encontrado)
BASE_URL = os.getenv("replicado_relatorios_url")

for i in range(1, 10000):
    url = f"{BASE_URL}/RWRe{i}.htm"

    driver.get(url)
    time.sleep(1)

    html = driver.page_source

    if "Unauthorized" in html:
        print("fim")
        break

    with open(f"relatorios/RWRe{i}.htm", "w", encoding="utf-8") as f:
        f.write(html)

    print(i)