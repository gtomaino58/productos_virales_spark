import csv
from collections import defaultdict, Counter
from datetime import datetime

PRODUCTS_FILE = "/data/products.csv"
PURCHASES_FILE = "/data/purchases.csv"

print("=== 1. Verificando products.csv ===")
categories = Counter()
products = set()

with open(PRODUCTS_FILE, "r", encoding="utf-8") as f:
    reader = csv.reader(f)
    for row in reader:
        product_id = int(row[0])
        category = row[1]
        products.add(product_id)
        categories[category] += 1

print(f"Total productos: {len(products)}")
print("Distribución por categoría:")
for cat, n in categories.most_common():
    print(f"  {cat}: {n}")

print("\n=== 2. Verificando purchases.csv ===")
purchase_count = 0
bad_rows = 0
sample_rows = []

# compras por producto y hora
counts = defaultdict(int)

with open(PURCHASES_FILE, "r", encoding="utf-8") as f:
    reader = csv.reader(f)
    for row in reader:
        try:
            user_id = int(row[0])
            product_id = int(row[1])
            ts = datetime.strptime(row[2], "%Y-%m-%d %H:%M:%S")
            price = float(row[3])

            hour_key = ts.strftime("%Y-%m-%d %H:00:00")
            counts[(product_id, hour_key)] += 1

            purchase_count += 1
            if len(sample_rows) < 5:
                sample_rows.append(row)

        except Exception:
            bad_rows += 1

print(f"Total compras: {purchase_count}")
print(f"Filas con error: {bad_rows}")
print("Muestra de filas:")
for r in sample_rows:
    print(" ", r)

print("\n=== 3. Buscando productos virales ===")
# reorganizar por producto
by_product = defaultdict(list)

for (product_id, hour_str), n in counts.items():
    by_product[product_id].append((hour_str, n))

viral_events = []
viral_products = set()

for product_id, series in by_product.items():
    series.sort(key=lambda x: x[0])

    prev_hour = None
    prev_count = None

    for hour_str, curr_count in series:
        curr_hour = datetime.strptime(hour_str, "%Y-%m-%d %H:%M:%S")

        if prev_hour is not None:
            diff_seconds = (curr_hour - prev_hour).total_seconds()

            if diff_seconds == 3600 and prev_count is not None and prev_count > 0:
                growth = curr_count / prev_count
                if growth > 3:
                    viral_events.append((product_id, hour_str, prev_count, curr_count, growth))
                    viral_products.add(product_id)

        prev_hour = curr_hour
        prev_count = curr_count

print(f"Eventos virales detectados: {len(viral_events)}")
print(f"Productos virales únicos: {len(viral_products)}")

print("\nTop 10 eventos virales por growth_rate:")
viral_events.sort(key=lambda x: x[4], reverse=True)
for event in viral_events[:10]:
    product_id, hour_str, prev_count, curr_count, growth = event
    print(
        f"  product_id={product_id}, hour={hour_str}, "
        f"prev={prev_count}, curr={curr_count}, growth={growth:.2f}"
    )