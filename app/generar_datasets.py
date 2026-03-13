import csv
import random
from datetime import datetime, timedelta
from collections import defaultdict

# =========================
# Configuración
# =========================

NUM_PRODUCTS = 2000
NUM_USERS = 50000
NUM_PURCHASES = 5_000_000      # Cambia a 100_000, 1_000_000 o 5_000_000
NUM_CATEGORIES = 12
START_DATE = datetime(2026, 3, 1, 0, 0, 0)
NUM_DAYS = 7

PRODUCTS_FILE = "/data/products.csv"
PURCHASES_FILE = "/data/purchases.csv"

random.seed(42)

# =========================
# Catálogo de categorías
# =========================

categories = [
    "electronics",
    "fashion",
    "books",
    "home",
    "sports",
    "beauty",
    "toys",
    "automotive",
    "groceries",
    "health",
    "pet_supplies",
    "office"
]

# =========================
# Generar products.csv
# =========================

products = []
product_prices = {}

for product_id in range(1, NUM_PRODUCTS + 1):
    category = random.choice(categories[:NUM_CATEGORIES])
    products.append((product_id, category))

    # Precio base según categoría
    if category == "electronics":
        price = round(random.uniform(80, 1200), 2)
    elif category == "fashion":
        price = round(random.uniform(10, 150), 2)
    elif category == "books":
        price = round(random.uniform(5, 40), 2)
    elif category == "groceries":
        price = round(random.uniform(1, 20), 2)
    else:
        price = round(random.uniform(5, 300), 2)

    product_prices[product_id] = price

with open(PRODUCTS_FILE, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    for row in products:
        writer.writerow(row)

print(f"Archivo generado: {PRODUCTS_FILE} con {len(products)} productos")

# =========================
# Seleccionar productos virales
# =========================

# Elegimos algunos productos que tendrán picos fuertes de compras
viral_product_ids = random.sample(range(1, NUM_PRODUCTS + 1), 80)

# Para cada producto viral definimos una o dos horas "explosivas"
viral_schedule = defaultdict(list)
total_hours = NUM_DAYS * 24

for pid in viral_product_ids:
    num_spikes = random.choice([1, 1, 2])   # la mayoría 1 spike, algunos 2
    spike_hours = random.sample(range(1, total_hours - 1), num_spikes)
    viral_schedule[pid] = spike_hours

# =========================
# Distribución de popularidad de productos
# =========================

# Algunos productos venden más que otros
product_weights = {}
for product_id in range(1, NUM_PRODUCTS + 1):
    product_weights[product_id] = random.expovariate(1 / 3)

# Los productos virales tienen algo más de probabilidad base
for pid in viral_product_ids:
    product_weights[pid] *= 1.5

product_ids = list(product_weights.keys())
weights = [product_weights[pid] for pid in product_ids]

# =========================
# Generar purchases.csv
# =========================

with open(PURCHASES_FILE, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)

    for i in range(NUM_PURCHASES):
        user_id = random.randint(1, NUM_USERS)

        # Selección base de producto
        product_id = random.choices(product_ids, weights=weights, k=1)[0]

        # Elegimos una hora dentro del rango
        hour_offset = random.randint(0, total_hours - 1)

        # Si el producto es viral, reforzamos la probabilidad de caer en su spike
        if product_id in viral_schedule:
            spike_hours = viral_schedule[product_id]
            if random.random() < 0.35:  # 35% de las veces lo empujamos al spike
                hour_offset = random.choice(spike_hours)

        current_hour = START_DATE + timedelta(hours=hour_offset)

        # Minuto y segundo aleatorio dentro de esa hora
        ts = current_hour + timedelta(
            minutes=random.randint(0, 59),
            seconds=random.randint(0, 59)
        )

        # Precio con pequeña variación
        base_price = product_prices[product_id]
        price = round(base_price * random.uniform(0.95, 1.05), 2)

        writer.writerow([user_id, product_id, ts.strftime("%Y-%m-%d %H:%M:%S"), price])

        if (i + 1) % 100000 == 0:
            print(f"{i + 1} compras generadas...")

print(f"Archivo generado: {PURCHASES_FILE} con {NUM_PURCHASES} compras")
print(f"Productos virales simulados: {len(viral_product_ids)}")