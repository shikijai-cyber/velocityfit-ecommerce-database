"""
Synthetic Data Generator for VelocityFit E-Commerce Database
=============================================================
Generates realistic data for a fictional DTC sportswear brand.

Libraries used:
  - random (stdlib): weighted distributions for business realism
  - sqlite3 (stdlib): database connection and insertion
  - string (stdlib): data generation helpers

Realism features:
  - Seasonal order patterns (Nov-Dec peak for retail)
  - City-weighted customer distribution (UK population proportional)
  - Review dates always after associated order date
  - Reviews only from delivered orders
  - Promotions applied only within valid date ranges
  - Price snapshots stored per order item
  - J-curve review rating distribution
  - Gender-specific product variants
  - Proximity-based warehouse assignment
  - Time-dependent order status (recent = Pending, older = Delivered)

Seeds: random.seed(42) for reproducibility.

AI Usage Declaration:
  Claude (Anthropic) assisted with structuring the data generation
  pipeline, ensuring referential integrity, and designing weighted
  distributions. All outputs were reviewed and validated by the team.
"""

import sqlite3
import random
import os
from datetime import datetime, timedelta, date

random.seed(42)

DB_PATH = os.environ.get('DB_PATH', 'data/ecommerce.db')
SCHEMA_PATH = os.environ.get('SCHEMA_PATH', 'src/schema.sql')

if os.path.exists(DB_PATH):
    os.remove(DB_PATH)

conn = sqlite3.connect(DB_PATH)
conn.execute("PRAGMA foreign_keys = ON")
cursor = conn.cursor()

with open(SCHEMA_PATH, 'r') as f:
    cursor.executescript(f.read())
print("Schema created successfully.\n")

# ============================================================
# Helper: date generation without Faker
# ============================================================
def random_date(start, end):
    delta = (end - start).days
    if delta <= 0:
        return start
    return start + timedelta(days=random.randint(0, delta))

TODAY = date(2026, 3, 6)

# ============================================================
# Helper: UK-localised name generation
# ============================================================
UK_FIRST_NAMES_M = [
    'Oliver','George','Harry','Jack','Jacob','Noah','Charlie','Muhammad','Thomas','Oscar',
    'William','James','Leo','Alfie','Henry','Joshua','Freddie','Archie','Ethan','Isaac',
    'Alexander','Joseph','Edward','Samuel','Max','Daniel','Lucas','Sebastian','Arthur','Adam',
    'Ryan','Liam','Ben','Nathan','Callum','Connor','Dylan','Matthew','Luke','Aaron',
    'Aidan','Cameron','Declan','Finn','Kieran','Owen','Patrick','Rory','Sean','Stuart',
]
UK_FIRST_NAMES_F = [
    'Amelia','Olivia','Isla','Emily','Poppy','Ava','Isabella','Jessica','Lily','Sophie',
    'Grace','Sophia','Mia','Evie','Ruby','Ella','Scarlett','Chloe','Daisy','Freya',
    'Alice','Charlotte','Sienna','Florence','Matilda','Phoebe','Eva','Lucy','Millie','Holly',
    'Emma','Hannah','Katie','Laura','Megan','Niamh','Rachel','Sarah','Victoria','Zoe',
    'Abigail','Bethany','Clare','Eleanor','Fiona','Georgia','Harriet','Imogen','Julia','Kate',
]
UK_LAST_NAMES = [
    'Smith','Jones','Williams','Taylor','Brown','Davies','Evans','Wilson','Thomas','Roberts',
    'Johnson','Walker','Wright','Thompson','Robinson','White','Hall','Green','Harris','Martin',
    'Jackson','Clarke','Wood','Turner','Hill','Scott','Cooper','Morris','Ward','Moore',
    'King','Baker','Price','Watson','Bennett','Gray','Hughes','Morgan','Young','Lee',
    'Allen','Mitchell','Carter','Phillips','Campbell','Parker','Edwards','Collins','Stewart','Murphy',
]
EMAIL_DOMAINS = ['gmail.com','yahoo.co.uk','hotmail.co.uk','outlook.com','icloud.com','btinternet.com','sky.com','live.co.uk']
UK_PHONE_PREFIXES = ['07700','07711','07722','07733','07744','07755','07766','07777','07788','07799',
                     '07800','07811','07822','07833','07844','07855','07866','07877','07888','07899']

def gen_phone():
    return random.choice(UK_PHONE_PREFIXES) + ' ' + ''.join([str(random.randint(0,9)) for _ in range(6)])

def gen_dob():
    return random_date(date(1961, 1, 1), date(2008, 1, 1))

# ============================================================
# Categories (6)
# ============================================================
categories = [
    ('Footwear', 'Running shoes, trainers, and athletic footwear'),
    ('Tops', 'T-shirts, hoodies, jackets, and upper body apparel'),
    ('Bottoms', 'Shorts, joggers, leggings, and trousers'),
    ('Accessories', 'Bags, hats, socks, and other accessories'),
    ('Outerwear', 'Windbreakers, puffer jackets, and rain gear'),
    ('Equipment', 'Yoga mats, resistance bands, and training gear'),
]
cursor.executemany(
    "INSERT INTO Categories (category_name, description) VALUES (?, ?)", categories)
print(f"Categories: {len(categories)} records")

# ============================================================
# Products (multiple SKUs per template x gender x colour x size)
# ============================================================
product_templates = {
    1: [
        ('AeroRun Pro', 'Lightweight running shoe with carbon plate', (120, 180), ['7','8','9','10','11','12']),
        ('StreetFlex Trainer', 'Versatile gym and street trainer', (90, 130), ['6','7','8','9','10','11']),
        ('TrailBlazer X', 'Off-road trail running shoe', (130, 170), ['7','8','9','10','11']),
        ('CloudStep Casual', 'Everyday comfort sneaker', (70, 100), ['6','7','8','9','10','11','12']),
        ('SprintElite Racer', 'Competition sprint shoe', (150, 200), ['7','8','9','10','11']),
        ('GlidePath Walker', 'Cushioned walking shoe for all-day comfort', (65, 95), ['6','7','8','9','10','11','12']),
        ('BounceTech Court', 'Indoor court shoe with lateral support', (85, 125), ['7','8','9','10','11']),
    ],
    2: [
        ('DryFit Performance Tee', 'Moisture-wicking training t-shirt', (25, 40), ['XS','S','M','L','XL']),
        ('TechFleece Hoodie', 'Warm fleece hoodie for recovery', (55, 80), ['S','M','L','XL']),
        ('AeroVent Tank', 'Breathable tank top for HIIT', (20, 35), ['XS','S','M','L','XL']),
        ('ZipUp Training Jacket', 'Lightweight zip-up for warm-ups', (50, 75), ['S','M','L','XL']),
        ('Compression Long Sleeve', 'Tight-fit performance top', (35, 50), ['XS','S','M','L','XL']),
        ('MeshBreeze Crop Top', 'Cropped mesh training top', (22, 36), ['XS','S','M','L','XL']),
        ('HeatRetain Base Layer', 'Thermal base layer for cold conditions', (30, 48), ['XS','S','M','L','XL']),
    ],
    3: [
        ('FlexMove Joggers', 'Tapered joggers with stretch fabric', (40, 60), ['XS','S','M','L','XL']),
        ('ProFit Shorts 7"', 'Training shorts with built-in liner', (28, 42), ['XS','S','M','L','XL']),
        ('PowerStretch Leggings', 'High-waist compression leggings', (35, 55), ['XS','S','M','L','XL']),
        ('CoolBreeze Running Shorts', 'Ultra-light 5-inch running shorts', (25, 38), ['XS','S','M','L','XL']),
        ('AllDay Cargo Joggers', 'Casual cargo-style joggers', (45, 65), ['S','M','L','XL']),
        ('ThermoFlex Tights', 'Fleece-lined winter running tights', (38, 56), ['XS','S','M','L','XL']),
        ('QuickDry Board Shorts', 'Swim-to-gym crossover shorts', (30, 44), ['S','M','L','XL']),
    ],
    4: [
        ('GripMax Gym Bag', 'Spacious duffel with shoe compartment', (35, 55), ['One Size']),
        ('SnapBack Training Cap', 'Adjustable performance cap', (18, 28), ['One Size']),
        ('CushionPro Socks 3-Pack', 'Ankle socks with arch support', (12, 18), ['S','M','L']),
        ('SweatBand Set', 'Wristband and headband combo', (8, 15), ['One Size']),
        ('HydroFlask Bottle 750ml', 'Insulated stainless steel water bottle', (22, 32), ['One Size']),
        ('RunBelt Waist Pack', 'Slim running belt with phone pocket', (15, 25), ['S/M','L/XL']),
        ('CompressGrip Knee Sleeve', 'Neoprene knee support sleeve', (16, 26), ['S','M','L','XL']),
        ('QuickWrap Wrist Straps', 'Weightlifting wrist support pair', (10, 18), ['One Size']),
    ],
    5: [
        ('StormShield Rain Jacket', 'Waterproof breathable shell', (80, 120), ['S','M','L','XL']),
        ('ThermoLite Puffer', 'Lightweight insulated puffer jacket', (90, 140), ['S','M','L','XL']),
        ('WindRunner Jacket', 'Wind-resistant running jacket', (60, 90), ['XS','S','M','L','XL']),
        ('ReflectRun Vest', 'High-visibility reflective running vest', (40, 60), ['S','M','L','XL']),
        ('ArcticShell Parka', 'Heavy-duty winter training parka', (110, 160), ['S','M','L','XL']),
        ('BreatheLite Gilet', 'Packable insulated gilet for layering', (50, 75), ['XS','S','M','L','XL']),
    ],
    6: [
        ('ProGrip Yoga Mat', 'Non-slip 6mm yoga mat', (25, 40), ['One Size']),
        ('PowerBand Resistance Set', '5-piece resistance band set', (18, 30), ['One Size']),
        ('FoamRoll Recovery Roller', 'High-density foam roller', (20, 35), ['One Size']),
        ('JumpRope Speed Pro', 'Weighted speed jump rope', (12, 22), ['One Size']),
        ('KettleGrip Adjustable', 'Adjustable kettlebell 8-24kg', (45, 70), ['One Size']),
        ('BalanceBoard Core', 'Wooden balance board for stability training', (28, 42), ['One Size']),
        ('PullUp Assist Band Set', '3-piece pull-up assistance band set', (14, 24), ['One Size']),
    ],
}

colours = ['Black', 'White', 'Navy', 'Grey', 'Red', 'Blue', 'Green', 'Orange', 'Teal', 'Pink']

gender_weights = {
    1: ['Unisex']*7 + ['Men']*2 + ['Women']*1,
    2: ['Men']*4 + ['Women']*4 + ['Unisex']*2,
    3: ['Men']*4 + ['Women']*4 + ['Unisex']*2,
    4: ['Unisex']*9 + ['Men']*1,
    5: ['Men']*4 + ['Women']*3 + ['Unisex']*3,
    6: ['Unisex']*10,
}

products = []
for cat_id, templates in product_templates.items():
    for name, desc, price_range, sizes in templates:
        num_colours = random.randint(3, 5)
        selected_colours = random.sample(colours, num_colours)
        for colour in selected_colours:
            gender = random.choice(gender_weights[cat_id])
            for size in sizes:
                base_price = random.uniform(price_range[0], price_range[1])
                size_idx = sizes.index(size)
                price = round(base_price + size_idx * 0.5, 2)
                products.append((cat_id, name, desc, price, gender, size, colour))

cursor.executemany(
    "INSERT INTO Products (category_id, product_name, description, price, gender, size, colour) VALUES (?,?,?,?,?,?,?)",
    products)
print(f"Products: {len(products)} records")

# ============================================================
# Customers (800, city-weighted by UK population)
# ============================================================
NUM_CUSTOMERS = 800

uk_cities_weighted = [
    ('London', 25), ('Manchester', 10), ('Birmingham', 10), ('Leeds', 6),
    ('Liverpool', 5), ('Bristol', 5), ('Edinburgh', 5), ('Glasgow', 5),
    ('Sheffield', 4), ('Newcastle', 4), ('Nottingham', 4), ('Cardiff', 3),
    ('Belfast', 3), ('Southampton', 3), ('Brighton', 3), ('Oxford', 2),
    ('Cambridge', 2), ('York', 2), ('Bath', 1), ('Coventry', 3),
]
city_names = [c[0] for c in uk_cities_weighted]
city_weights = [c[1] for c in uk_cities_weighted]

customers = []
used_emails = set()
for _ in range(NUM_CUSTOMERS):
    gender_pick = random.choice(['M','F'])
    first = random.choice(UK_FIRST_NAMES_M if gender_pick == 'M' else UK_FIRST_NAMES_F)
    last = random.choice(UK_LAST_NAMES)
    email = f"{first.lower()}.{last.lower()}@{random.choice(EMAIL_DOMAINS)}"
    counter = 1
    while email in used_emails:
        email = f"{first.lower()}.{last.lower()}{counter}@{random.choice(EMAIL_DOMAINS)}"
        counter += 1
    used_emails.add(email)
    phone = gen_phone()
    dob = gen_dob().isoformat()
    period = random.choices(['recent','mid','old'], weights=[50,30,20])[0]
    if period == 'recent':
        reg_date = random_date(TODAY - timedelta(days=365), TODAY - timedelta(days=7))
    elif period == 'mid':
        reg_date = random_date(TODAY - timedelta(days=730), TODAY - timedelta(days=365))
    else:
        reg_date = random_date(TODAY - timedelta(days=1095), TODAY - timedelta(days=730))
    city = random.choices(city_names, weights=city_weights)[0]
    customers.append((first, last, email, phone, dob, reg_date.isoformat(), city, 'United Kingdom'))

cursor.executemany(
    "INSERT INTO Customers (first_name, last_name, email, phone, date_of_birth, registration_date, city, country) VALUES (?,?,?,?,?,?,?,?)",
    customers)
print(f"Customers: {NUM_CUSTOMERS} records")

# ============================================================
# Warehouses (5 UK fulfilment centres)
# ============================================================
warehouses = [
    ('London Hub', 'London', 'United Kingdom', 50000),
    ('Manchester Central', 'Manchester', 'United Kingdom', 35000),
    ('Birmingham Depot', 'Birmingham', 'United Kingdom', 30000),
    ('Edinburgh North', 'Edinburgh', 'United Kingdom', 20000),
    ('Cardiff West', 'Cardiff', 'United Kingdom', 15000),
]
cursor.executemany(
    "INSERT INTO Warehouses (warehouse_name, city, country, capacity) VALUES (?,?,?,?)", warehouses)
print(f"Warehouses: {len(warehouses)} records")

# ============================================================
# Inventory (probability-based stocking per warehouse)
# ============================================================
product_ids = [r[0] for r in cursor.execute("SELECT product_id FROM Products").fetchall()]
warehouse_ids = [r[0] for r in cursor.execute("SELECT warehouse_id FROM Warehouses").fetchall()]

wh_stock_prob = {1: 0.95, 2: 0.80, 3: 0.75, 4: 0.60, 5: 0.55}
inventory = []
for pid in product_ids:
    for wid in warehouse_ids:
        if random.random() < wh_stock_prob[wid]:
            if wid == 1: qty = random.randint(20, 300)
            elif wid in (2,3): qty = random.randint(10, 200)
            else: qty = random.randint(5, 100)
            inventory.append((pid, wid, qty))

cursor.executemany(
    "INSERT INTO Inventory (product_id, warehouse_id, quantity) VALUES (?,?,?)", inventory)
print(f"Inventory: {len(inventory)} records")

# ============================================================
# Promotions (20 campaigns)
# ============================================================
promo_configs = [
    ('SUMMER10',10,15,0), ('WINTER15',15,21,30), ('BLACKFRI25',25,4,50),
    ('NEWYEAR20',20,14,0), ('FLASH10',10,3,0), ('SPRING15',15,14,20),
    ('AUTUMN10',10,10,0), ('LOYALTY20',20,30,75), ('WELCOME15',15,30,0),
    ('VIP25',25,14,100), ('BOXINGDAY30',30,5,0), ('BANKHOLIDAY10',10,4,0),
    ('FITFEST20',20,7,30), ('MARATHON15',15,7,50), ('BACKTOSCHOOL10',10,14,0),
    ('EASTER15',15,10,20), ('HALFTERM10',10,7,0), ('CYBER20',20,3,40),
    ('MEMBERSONLY15',15,21,50), ('CLEARANCE30',30,14,0),
]
promotions = []
for code, discount, duration, min_order in promo_configs:
    start = random_date(TODAY - timedelta(days=730), TODAY - timedelta(days=30))
    end = start + timedelta(days=duration)
    promotions.append((code, discount, start.isoformat(), end.isoformat(), min_order))

cursor.executemany(
    "INSERT INTO Promotions (promotion_code, discount_percentage, start_date, end_date, minimum_order_value) VALUES (?,?,?,?,?)",
    promotions)
print(f"Promotions: {len(promotions)} records")

# ============================================================
# Orders (2,500 with seasonal + proximity + time-dependent status)
# ============================================================
NUM_ORDERS = 2500

customer_data = cursor.execute("SELECT customer_id, city, registration_date FROM Customers").fetchall()
promotion_rows = cursor.execute("SELECT promotion_id, start_date, end_date, minimum_order_value FROM Promotions").fetchall()
product_price_map = {r[0]: r[1] for r in cursor.execute("SELECT product_id, price FROM Products").fetchall()}

city_wh_weights = {
    'London': {1:60,2:10,3:15,4:5,5:10}, 'Manchester': {1:10,2:60,3:15,4:10,5:5},
    'Birmingham': {1:15,2:15,3:50,4:5,5:15}, 'Edinburgh': {1:5,2:10,3:5,4:70,5:10},
    'Glasgow': {1:5,2:10,3:5,4:70,5:10}, 'Cardiff': {1:10,2:5,3:15,4:5,5:65},
    'Belfast': {1:10,2:10,3:10,4:30,5:40},
}
default_wh = {1:30, 2:20, 3:20, 4:15, 5:15}

def get_wh(city):
    w = city_wh_weights.get(city, default_wh)
    return random.choices(list(w.keys()), weights=list(w.values()))[0]

month_weights = {1:1.3, 2:0.8, 3:0.9, 4:0.85, 5:1.0, 6:0.8,
                 7:0.7, 8:0.75, 9:1.0, 10:1.05, 11:1.5, 12:1.8}

def weighted_date(reg_str):
    reg = datetime.strptime(reg_str, '%Y-%m-%d').date()
    if reg >= TODAY:
        reg = TODAY - timedelta(days=7)
    start = reg + timedelta(days=1)
    if start >= TODAY:
        return reg
    for _ in range(100):
        d = random_date(start, TODAY)
        if random.random() < month_weights.get(d.month, 1.0) / 1.8:
            return d
    return random_date(start, TODAY)

orders = []
order_items_all = []
oid = 1

for _ in range(NUM_ORDERS):
    cid, ccity, creg = random.choice(customer_data)
    wid = get_wh(ccity)
    odate = weighted_date(creg)
    odate_str = odate.isoformat()
    
    promo_id = None
    if random.random() < 0.20:
        valid = [p for p in promotion_rows if p[1] <= odate_str <= p[2]]
        if valid: promo_id = random.choice(valid)[0]
    
    n_items = random.choices([1,2,3,4,5], weights=[30,35,20,10,5])[0]
    sel_prods = random.sample(product_ids, min(n_items, len(product_ids)))
    
    total = 0.0
    items = []
    for pid in sel_prods:
        qty = random.choices([1,2,3], weights=[70,25,5])[0]
        up = product_price_map[pid]
        sub = round(up * qty, 2)
        total += sub
        items.append((oid, pid, qty, up, sub))
    
    if promo_id:
        pr = cursor.execute("SELECT discount_percentage, minimum_order_value FROM Promotions WHERE promotion_id=?", (promo_id,)).fetchone()
        if pr and total >= pr[1]:
            total = round(total * (1 - pr[0]/100), 2)
        else:
            promo_id = None
    
    total = round(total, 2)
    
    days_ago = (TODAY - odate).days
    if days_ago < 14:
        status = random.choices(['Pending','Shipped','Delivered','Cancelled'], weights=[40,35,10,15])[0]
    elif days_ago < 60:
        status = random.choices(['Shipped','Delivered','Cancelled','Returned'], weights=[20,55,15,10])[0]
    else:
        status = random.choices(['Delivered','Cancelled','Returned'], weights=[80,12,8])[0]
    
    orders.append((cid, promo_id, wid, odate_str, total, status))
    order_items_all.extend(items)
    oid += 1

cursor.executemany(
    "INSERT INTO Orders (customer_id, promotion_id, warehouse_id, order_date, total_amount, status) VALUES (?,?,?,?,?,?)", orders)
print(f"Orders: {NUM_ORDERS} records")

cursor.executemany(
    "INSERT INTO OrderItems (order_id, product_id, quantity, unit_price, subtotal) VALUES (?,?,?,?,?)", order_items_all)
print(f"OrderItems: {len(order_items_all)} records")

# ============================================================
# Reviews (1,500 — only from delivered orders, date after order)
# ============================================================
NUM_REVIEWS = 1500

delivered = cursor.execute("""
    SELECT o.order_id, o.customer_id, oi.product_id, o.order_date
    FROM Orders o JOIN OrderItems oi ON o.order_id = oi.order_id
    WHERE o.status = 'Delivered'
""").fetchall()

pool = random.sample(delivered, min(NUM_REVIEWS, len(delivered)))

pos = ["Great quality, very comfortable to wear.", "Fits perfectly, love the colour.",
       "Excellent value for money, would buy again.", "Been wearing this every day, highly recommend.",
       "Superb material quality, feels premium.", "Fast delivery and the product exceeded expectations.",
       "Best purchase I have made this year.", "Really happy with the fit and overall feel.",
       "Exceeded my expectations in every way.", "Perfect for my training sessions, very durable.",
       "Brilliant product, exactly as described.", "Very impressed with the build quality.",
       "Comfortable from the first wear, no break-in needed.", "My go-to brand now, will be ordering more.",
       "Looks even better in person than online."]
neu = ["Decent product, nothing particularly special.", "Good but the sizing runs a bit large.",
       "OK quality for the price point.", "Does the job, but could be better.",
       "Average product, expected a bit more.", "Fine for casual use but not for intense training.",
       "Reasonable quality, not blown away though.", "It is alright, would not rush to buy again.",
       "Acceptable for the price, nothing remarkable."]
neg = ["Disappointed with the overall quality.", "Started showing wear after just a week.",
       "Not worth the price at all.", "Colour faded significantly after the first wash.",
       "Poor stitching, had to arrange a return.", "Became uncomfortable during longer wear.",
       "Material feels much cheaper than expected.", "Sizing was completely off from the guide.",
       "Would not recommend, very underwhelming."]

reviews = []
seen = set()
for _, cid, pid, odate_str in pool:
    pair = (cid, pid)
    if pair in seen: continue
    seen.add(pair)
    rating = random.choices([1,2,3,4,5], weights=[5,7,14,34,40])[0]
    if rating >= 4: text = random.choice(pos)
    elif rating == 3: text = random.choice(neu)
    else: text = random.choice(neg)
    odate = datetime.strptime(odate_str, '%Y-%m-%d').date()
    rdate = min(odate + timedelta(days=random.randint(1, 90)), TODAY)
    reviews.append((cid, pid, rating, text, rdate.isoformat()))

cursor.executemany(
    "INSERT INTO Reviews (customer_id, product_id, rating, review_text, review_date) VALUES (?,?,?,?,?)", reviews)
print(f"Reviews: {len(reviews)} records")

# ============================================================
# Summary and Validation
# ============================================================
conn.commit()
print("\n" + "="*55)
print("  DATABASE SUMMARY")
print("="*55)
for t in ['Categories','Products','Customers','Warehouses','Inventory','Promotions','Orders','OrderItems','Reviews']:
    c = cursor.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    print(f"    {t:15s}: {c:>6,} records")

print("\n" + "-"*55)
print("  INTEGRITY CHECKS")
print("-"*55)
fk_checks = [
    ("OrderItems -> Orders", "SELECT COUNT(*) FROM OrderItems WHERE order_id NOT IN (SELECT order_id FROM Orders)"),
    ("OrderItems -> Products", "SELECT COUNT(*) FROM OrderItems WHERE product_id NOT IN (SELECT product_id FROM Products)"),
    ("Orders -> Customers", "SELECT COUNT(*) FROM Orders WHERE customer_id NOT IN (SELECT customer_id FROM Customers)"),
    ("Orders -> Warehouses", "SELECT COUNT(*) FROM Orders WHERE warehouse_id NOT IN (SELECT warehouse_id FROM Warehouses)"),
    ("Reviews -> Customers", "SELECT COUNT(*) FROM Reviews WHERE customer_id NOT IN (SELECT customer_id FROM Customers)"),
    ("Reviews -> Products", "SELECT COUNT(*) FROM Reviews WHERE product_id NOT IN (SELECT product_id FROM Products)"),
    ("Inventory -> Products", "SELECT COUNT(*) FROM Inventory WHERE product_id NOT IN (SELECT product_id FROM Products)"),
    ("Inventory -> Warehouses", "SELECT COUNT(*) FROM Inventory WHERE warehouse_id NOT IN (SELECT warehouse_id FROM Warehouses)"),
]
ok = True
for name, sql in fk_checks:
    r = cursor.execute(sql).fetchone()[0]
    s = "PASS" if r == 0 else f"FAIL ({r})"
    if r != 0: ok = False
    print(f"    {name:30s}: {s}")
print("\n  " + ("All checks passed." if ok else "WARNING: Some checks failed."))

conn.close()
print(f"\n  Database saved to: {DB_PATH}")
