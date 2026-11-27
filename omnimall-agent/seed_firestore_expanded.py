"""Expanded seed script for Omnimall Firestore database.
Includes 5 levels (Parking -1, Ground 0, Floor 1, Floor 2, Floor 3), stores, products, and smart parking slots.
"""

from app.database import PROJECT_ID, get_db

STORES = [
    # Floor 0: Beauty, Cosmetics & Accessories
    {
        "id": "sephora_01",
        "name": "Sephora",
        "floor": 0,
        "category": "Beauty/Perfumery",
        "section": "Ground Central 012",
        "hours": "09:30 - 21:30",
    },
    {
        "id": "kiko_01",
        "name": "Kiko Milano",
        "floor": 0,
        "category": "Beauty/Cosmetics",
        "section": "Ground West 018",
        "hours": "09:30 - 21:00",
    },
    {
        "id": "pandora_01",
        "name": "Pandora",
        "floor": 0,
        "category": "Jewelry/Accessories",
        "section": "Ground East 005",
        "hours": "10:00 - 21:00",
    },

    # Floor 1: Casual & Sportswear
    {
        "id": "zara_01",
        "name": "Zara",
        "floor": 1,
        "category": "Casual/Fast Fashion",
        "section": "North Wing 104",
        "hours": "10:00 - 21:00",
    },
    {
        "id": "nike_01",
        "name": "Nike Store",
        "floor": 1,
        "category": "Sportswear/Sneakers",
        "section": "South Wing 120",
        "hours": "10:00 - 21:00",
    },
    {
        "id": "hm_01",
        "name": "H&M",
        "floor": 1,
        "category": "Casual/Fashion",
        "section": "North Wing 110",
        "hours": "10:00 - 21:00",
    },

    # Floor 2: Luxury, Premium & Tech
    {
        "id": "gucci_01",
        "name": "Gucci",
        "floor": 2,
        "category": "Luxury/Premium",
        "section": "Luxury Gallery 201",
        "hours": "10:30 - 20:30",
    },
    {
        "id": "prada_01",
        "name": "Prada",
        "floor": 2,
        "category": "Luxury/Premium",
        "section": "Luxury Gallery 205",
        "hours": "10:30 - 20:30",
    },
    {
        "id": "apple_01",
        "name": "Apple Store",
        "floor": 2,
        "category": "Technology/Gadgets",
        "section": "Tech Plaza 215",
        "hours": "10:00 - 21:00",
    },

    # Floor 3: Food & Leisure
    {
        "id": "bistrot_01",
        "name": "Bistrot del Centro",
        "floor": 3,
        "category": "Food/Restaurant",
        "section": "Food Court Terrace 305",
        "hours": "11:00 - 23:00",
    },
    {
        "id": "starbucks_01",
        "name": "Starbucks Coffee",
        "floor": 3,
        "category": "Food/Cafe",
        "section": "Food Court Lounge 301",
        "hours": "08:30 - 22:00",
    },
    {
        "id": "feltrinelli_01",
        "name": "La Feltrinelli Libri & Musica",
        "floor": 3,
        "category": "Books & Entertainment",
        "section": "Culture Hub 320",
        "hours": "10:00 - 21:30",
    },
]

PRODUCTS = [
    # Floor 0: Beauty & Accessories
    {
        "id": "prod_profumo_01",
        "name": "Acqua di Colonia Esclusiva",
        "category": "Perfumery",
        "store_id": "sephora_01",
        "store_name": "Sephora",
        "floor": 0,
        "price": 125.0,
        "color": "Ambra Chiaro",
        "shelf_stock": {"50ml": 3, "100ml": 4},
        "online_warehouse_stock": {"50ml": 12, "100ml": 15},
        "tags": ["fragranza", "bergamotto", "agrumi", "estate", "profumo"],
        "description": "Fragranza fresca e agrumata con note di cuore di bergamotto e legni nobili.",
    },
    {
        "id": "prod_lipstick_01",
        "name": "Rossetto Matte Velvet Red",
        "category": "Cosmetics",
        "store_id": "kiko_01",
        "store_name": "Kiko Milano",
        "floor": 0,
        "price": 14.90,
        "color": "Rosso Rubino",
        "shelf_stock": {"Standard": 15},
        "online_warehouse_stock": {"Standard": 50},
        "tags": ["trucco", "labbra", "rosso", "matte", "makeup"],
        "description": "Rossetto a lunga tenuta finish vellutato opaco idratante.",
    },
    {
        "id": "prod_bracciale_01",
        "name": "Bracciale Moments Maglia Snake",
        "category": "Jewelry",
        "store_id": "pandora_01",
        "store_name": "Pandora",
        "floor": 0,
        "price": 69.0,
        "color": "Argento",
        "shelf_stock": {"17cm": 4, "19cm": 3, "21cm": 2},
        "online_warehouse_stock": {"17cm": 10, "19cm": 8, "21cm": 6},
        "tags": ["gioiello", "argento", "bracciale", "charms"],
        "description": "Bracciale classico in argento sterling 925 con chiusura a scomparsa.",
    },

    # Floor 1: Casual & Sportswear
    {
        "id": "prod_jeans_01",
        "name": "Jeans Straight Fit Denim",
        "category": "Clothing",
        "store_id": "zara_01",
        "store_name": "Zara",
        "floor": 1,
        "price": 49.95,
        "color": "Denim Blu",
        "shelf_stock": {"S": 4, "M": 5, "L": 3, "XL": 2},
        "online_warehouse_stock": {"S": 20, "M": 35, "L": 15, "XL": 10},
        "tags": ["pantaloni", "denim", "blu", "casual", "jeans"],
        "description": "Jeans 100% cotone biologico con taglio dritto a cinque tasche.",
    },
    {
        "id": "prod_sneakers_01",
        "name": "Sneakers Leather Urban",
        "category": "Footwear",
        "store_id": "zara_01",
        "store_name": "Zara",
        "floor": 1,
        "price": 69.95,
        "color": "Bianco",
        "shelf_stock": {"40": 2, "41": 0, "42": 3, "43": 2, "44": 1},
        "online_warehouse_stock": {"40": 5, "41": 10, "42": 8, "43": 6, "44": 4},
        "tags": ["scarpe", "sneakers", "bianco", "casual", "pelle"],
        "description": "Sneakers in morbida pelle sintetica bianca con suola ammortizzata.",
    },
    {
        "id": "prod_nike_hoodie_01",
        "name": "Felpa con Cappuccio Tech Fleece",
        "category": "Sportswear",
        "store_id": "nike_01",
        "store_name": "Nike Store",
        "floor": 1,
        "price": 119.99,
        "color": "Grigio Melange",
        "shelf_stock": {"S": 3, "M": 4, "L": 2, "XL": 0},
        "online_warehouse_stock": {"S": 8, "M": 12, "L": 10, "XL": 5},
        "tags": ["sport", "felpa", "cappuccio", "grigio", "fleece", "nike"],
        "description": "Felpa termica leggera Tech Fleece con tasca con zip sul braccio.",
    },
    {
        "id": "prod_nike_airmax_01",
        "name": "Nike Air Max 270",
        "category": "Footwear",
        "store_id": "nike_01",
        "store_name": "Nike Store",
        "floor": 1,
        "price": 159.99,
        "color": "Nero / Bianco",
        "shelf_stock": {"40": 1, "41": 3, "42": 2, "43": 4, "44": 2},
        "online_warehouse_stock": {"40": 6, "41": 8, "42": 15, "43": 10, "44": 5},
        "tags": ["scarpe", "sneakers", "corsa", "sport", "nero", "airmax"],
        "description": "Scarpe sportive con unità Air Max visibile sul tallone per massimo comfort.",
    },
    {
        "id": "prod_hm_tshirt_01",
        "name": "T-Shirt Regular Fit Cotone Pima",
        "category": "Clothing",
        "store_id": "hm_01",
        "store_name": "H&M",
        "floor": 1,
        "price": 19.99,
        "color": "Verde Salvia",
        "shelf_stock": {"S": 8, "M": 10, "L": 6, "XL": 4},
        "online_warehouse_stock": {"S": 30, "M": 40, "L": 25, "XL": 20},
        "tags": ["maglietta", "tshirt", "cotone", "verde", "basica"],
        "description": "T-shirt girocollo in morbidissimo cotone Pima a fibra lunga.",
    },

    # Floor 2: Luxury & Tech
    {
        "id": "prod_blazer_01",
        "name": "Blazer Sartoriale Slim Fit",
        "category": "Clothing",
        "store_id": "gucci_01",
        "store_name": "Gucci",
        "floor": 2,
        "price": 890.0,
        "color": "Blu Navy",
        "shelf_stock": {"S": 1, "M": 2, "L": 0, "XL": 1},
        "online_warehouse_stock": {"S": 5, "M": 8, "L": 6, "XL": 4},
        "tags": ["giacca", "blazer", "elegante", "lana", "blu", "luxury"],
        "description": "Blazer sartoriale monopetto in lana pettinata blu scuro con bottoni dorati.",
    },
    {
        "id": "prod_prada_bag_01",
        "name": "Borsa Re-Edition in Re-Nylon",
        "category": "Leather Goods",
        "store_id": "prada_01",
        "store_name": "Prada",
        "floor": 2,
        "price": 1250.0,
        "color": "Nero",
        "shelf_stock": {"Unica": 1},
        "online_warehouse_stock": {"Unica": 3},
        "tags": ["borsa", "tracolla", "nylon", "nero", "lusso", "donna"],
        "description": "Iconica borsa a spalla in Re-Nylon nero con dettagli in pelle Saffiano.",
    },
    {
        "id": "prod_airpods_01",
        "name": "Apple AirPods Pro 2",
        "category": "Technology",
        "store_id": "apple_01",
        "store_name": "Apple Store",
        "floor": 2,
        "price": 279.0,
        "color": "Bianco",
        "shelf_stock": {"Unica": 8},
        "online_warehouse_stock": {"Unica": 25},
        "tags": ["auricolari", "bluetooth", "noise cancelling", "audio", "apple"],
        "description": "Auricolari wireless con cancellazione attiva del rumore e audio spaziale.",
    },

    # Floor 3: Food & Leisure
    {
        "id": "prod_caffe_menu_01",
        "name": "Menu Degustazione Gourmet",
        "category": "Food",
        "store_id": "bistrot_01",
        "store_name": "Bistrot del Centro",
        "floor": 3,
        "price": 28.0,
        "color": "Standard",
        "shelf_stock": {"Standard": 50},
        "online_warehouse_stock": {"Standard": 50},
        "tags": ["ristorante", "pranzo", "cena", "pasta", "dessert"],
        "description": "Primo piatto gourmet, secondo a scelta, dessert e calice di vino.",
    },
    {
        "id": "prod_starbucks_frappuccino_01",
        "name": "Caramel Frappuccino Venti",
        "category": "Food",
        "store_id": "starbucks_01",
        "store_name": "Starbucks Coffee",
        "floor": 3,
        "price": 6.80,
        "color": "Caramello",
        "shelf_stock": {"Standard": 100},
        "online_warehouse_stock": {"Standard": 100},
        "tags": ["caffe", "caramello", "frappuccino", "bevanda"],
        "description": "Bevanda fredda al caffè frullata con ghiaccio, salsa al caramello e panna.",
    },
    {
        "id": "prod_bestseller_libro_01",
        "name": "Romanzo Bestseller dell'Anno",
        "category": "Books",
        "store_id": "feltrinelli_01",
        "store_name": "La Feltrinelli Libri & Musica",
        "floor": 3,
        "price": 18.50,
        "color": "Standard",
        "shelf_stock": {"Copertina Rigida": 12},
        "online_warehouse_stock": {"Copertina Rigida": 40},
        "tags": ["libro", "romanzo", "lettura", "bestseller"],
        "description": "L'avvincente thriller dell'anno con copertina rigida ed edizione speciale.",
    },
]

PARKING_SLOTS = [
    {
        "slot_id": "SLOT-A01",
        "floor": -1,
        "zone": "Area Rossa (Vicino Ascensore Fashion/Zara)",
        "is_occupied": False,
        "has_ev_charging": True,
        "reserved_until": None,
        "reserved_by": None,
    },
    {
        "slot_id": "SLOT-A02",
        "floor": -1,
        "zone": "Area Rossa (Vicino Ascensore Fashion/Zara)",
        "is_occupied": False,
        "has_ev_charging": False,
        "reserved_until": None,
        "reserved_by": None,
    },
    {
        "slot_id": "SLOT-B10",
        "floor": -1,
        "zone": "Area Blu (Vicino Ascensore Luxury & Tech)",
        "is_occupied": False,
        "has_ev_charging": True,
        "reserved_until": None,
        "reserved_by": None,
    },
    {
        "slot_id": "SLOT-B11",
        "floor": -1,
        "zone": "Area Blu (Vicino Ascensore Luxury & Tech)",
        "is_occupied": False,
        "has_ev_charging": False,
        "reserved_until": None,
        "reserved_by": None,
    },
    {
        "slot_id": "SLOT-C05",
        "floor": -1,
        "zone": "Area Verde (Vicino Ascensore Food Court/Cinema)",
        "is_occupied": False,
        "has_ev_charging": False,
        "reserved_until": None,
        "reserved_by": None,
    },
]


def seed_expanded():
    print(f"Connecting to Firestore using project ID: '{PROJECT_ID}'...")
    db = get_db()

    print("Seeding stores across all floors (0, 1, 2, 3)...")
    stores_ref = db.collection("mall_stores")
    for s in STORES:
        stores_ref.document(s["id"]).set(s)
        print(f"  ✓ Store: {s['name']} (Floor {s['floor']} - {s['category']})")

    print("\nSeeding expanded products with search tags...")
    prods_ref = db.collection("mall_products")
    for p in PRODUCTS:
        prods_ref.document(p["id"]).set(p)
        print(f"  ✓ Product: {p['name']} ({p['store_name']})")

    print("\nSeeding smart parking slots at Floor -1...")
    parking_ref = db.collection("mall_parking")
    for slot in PARKING_SLOTS:
        parking_ref.document(slot["slot_id"]).set(slot)
        print(f"  ✓ Parking: {slot['slot_id']} ({slot['zone']}) EV={slot['has_ev_charging']}")

    print("\n✅ Expanded Firestore seeding completed successfully!")


if __name__ == "__main__":
    seed_expanded()
