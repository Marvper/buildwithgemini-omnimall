# My agent: Omnimall Concierge & Personal Shopper (Phygital & Bidirectional)

One-liner: A conversational bidirectional agent that lets shoppers explore multi-floor virtual storefronts, purchase online with home delivery or in-store pickup (Click & Collect), reserve items for in-store fitting, and physically navigate the mall with real-time size and shelf-stock availability.

Bidirectional Experience Modes:
1. Online-to-Store (Digital-First):
   - Browse virtual floor storefronts from anywhere.
   - Buy online with standard home delivery OR Click & Collect (pay online, pick up at the store/mall locker).
   - Reserve in-store (Hold & Try): reserve an item in your size for 2-4 hours to try it on in person before buying.
2. In-Store Assistant (Physical-First):
   - Shopper is physically at the mall: checks real-time shelf inventory, sizes, and exact store location/aisle directions.
   - If an item/size is out of stock in the physical store, instantly orders it online from the virtual warehouse with home delivery or next-day mall locker pickup.

Tool coverage:
- Memory: Shopper profile (clothing/shoe sizes, preferred brands, favorite stores, home delivery address, in-store locker preference, loyalty points, past reservations/orders).
- Tools: 
  - `explore_floor(floor_name_or_number)`: browse stores and highlights on a specific floor (e.g. Ground Floor: Perfumery/Beauty, Floor 1: Casual/Fast Fashion, Floor 2: Luxury/Premium, Floor 3: Food & Leisure).
  - `check_store_inventory(store_id, product_name, size, color)`: real-time check of product availability (shelf stock vs. online central stock) and pickup readiness.
  - `get_store_location(store_id)`: provides exact floor, section, opening hours, and walking directions within the mall.
  - `place_order_or_reservation(items, fulfillment_type)`: handles both digital & physical fulfillment modes:
    * `HOME_DELIVERY`: standard online e-commerce checkout.
    * `CLICK_AND_COLLECT`: buy online, pick up at store counter or 24/7 mall smart locker.
    * `IN_STORE_HOLD`: reserve item & size for 2 hours for in-person fitting without upfront payment.
- Catalog/UI: Multi-floor directory and store windows rendered as A2UI cards (Store Card, Product Card with size badges/price, Floor Map Table, In-Store Availability Status, Order/Reservation confirmation badge).
- Image gen: Generates visual outfit previews combining items from multiple stores/floors (e.g., Luxury blazer + Casual denim + Perfume bottle) or promotional store window banners.
- Sandbox: Computes total cart value across stores with progressive multi-store bundle discounts, delivery vs. in-store pickup perks, loyalty point deductions, and optimal in-mall walking route timing.

Recommended for every project: memory, storage, tools, image generation, A2UI
Agent-specific / stretch (pick what fits): Code sandbox for multi-store bundle pricing and walking time optimization; potential Cloud Storage/Firestore for store catalogs.
