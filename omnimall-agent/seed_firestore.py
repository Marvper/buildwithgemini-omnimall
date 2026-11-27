"""Seed script for Omnimall Firestore database with initial products and stores."""

from app.database import PROJECT_ID, get_db

STORES = [
    {
        "id": "zara_01",
        "name": "Zara",
        "floor": 1,
        "category": "Casual/Fast Fashion",
        "section": "North Wing 104",
        "hours": "10:00 - 21:00",
    },
    {
        "id": "sephora_01",
        "name": "Sephora",
        "floor": 0,
        "category": "Beauty/Perfumery",
        "section": "Ground Central 012",
        "hours": "09:30 - 21:30",
    },
    {
        "id": "gucci_01",
        "name": "Gucci",
        "floor": 2,
        "category": "Luxury/Premium",
        "section": "Luxury Gallery 201",
        "hours": "10:30 - 20:30",
    },
    {
        "id": "bistrot_01",
        "name": "Bistrot del Centro",
        "floor": 3,
        "category": "Food & Leisure",
        "section": "Food Court Terrace 305",
        "hours": "11:00 - 23:00",
    },
]

PRODUCTS = [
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
        "description": "Blazer in lana vergine con fodera in seta e bottoni in madreperla.",
    },
    {
        "id": "prod_jeans_01",
        "name": "Jeans Straight Fit Denim",
        "category": "Clothing",
        "store_id": "zara_01",
        "store_name": "Zara",
        "floor": 1,
        "price": 49.95,
        "color": "Denim Medio",
        "shelf_stock": {"S": 4, "M": 5, "L": 3, "XL": 2},
        "online_warehouse_stock": {"S": 20, "M": 35, "L": 15, "XL": 10},
        "description": "Jeans 100% cotone biologico con taglio dritto a cinque tasche.",
    },
    {
        "id": "prod_profumo_01",
        "name": "Acqua di Colonia Esclusiva",
        "category": "Perfumery",
        "store_id": "sephora_01",
        "store_name": "Sephora",
        "floor": 0,
        "price": 125.0,
        "color": "Standard",
        "shelf_stock": {"50ml": 3, "100ml": 4},
        "online_warehouse_stock": {"50ml": 12, "100ml": 15},
        "description": "Fragranza agrumata con note di cuore di bergamotto e legni pregiati.",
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
        "description": "Sneakers in morbida pelle sintetica con suola ammortizzata.",
    },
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
        "description": "Primo piatto dello chef, dessert artigianale e bevanda.",
    },
]


def seed():
    print(f"Connecting to Firestore using project ID: '{PROJECT_ID}'...")
    db = get_db()

    print("Seeding stores...")
    stores_ref = db.collection("mall_stores")
    for s in STORES:
        stores_ref.document(s["id"]).set(s)
        print(f"  ✓ Store: {s['name']} (Floor {s['floor']})")

    print("Seeding products...")
    prods_ref = db.collection("mall_products")
    for p in PRODUCTS:
        prods_ref.document(p["id"]).set(p)
        print(f"  ✓ Product: {p['name']} ({p['store_name']})")

    print("\n✅ Firestore seeding completed successfully!")


if __name__ == "__main__":
    seed()
