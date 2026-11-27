"""Function tools for Omnimall Agent interacting with Firestore."""

import datetime
from typing import Any, Dict, List, Optional
from app.database import get_db


def explore_floor(floor: int) -> List[Dict[str, Any]]:
    """Explore stores and categories located on a specific floor of the mall.

    Args:
        floor: The floor number to explore (0: Beauty/Perfumery, 1: Casual/Fashion, 2: Luxury, 3: Food & Leisure).

    Returns:
        A list of stores located on that floor with their category, location, and hours.
    """
    db = get_db()
    docs = db.collection("mall_stores").where("floor", "==", floor).stream()
    stores = []
    for doc in docs:
        stores.append(doc.to_dict())
    return stores


def search_products(
    query: Optional[str] = None,
    category: Optional[str] = None,
    floor: Optional[int] = None,
) -> List[Dict[str, Any]]:
    """Search for products in the mall catalog by keyword, category, or floor.

    Args:
        query: Optional search keyword matching product name or description.
        category: Optional category filter (e.g. 'Clothing', 'Perfumery', 'Footwear', 'Food').
        floor: Optional floor number filter (0, 1, 2, 3).

    Returns:
        A list of matching products with price, store name, floor, and available sizes.
    """
    db = get_db()
    coll = db.collection("mall_products")

    if floor is not None:
        docs = coll.where("floor", "==", floor).stream()
    elif category:
        docs = coll.where("category", "==", category).stream()
    else:
        docs = coll.stream()

    results = []
    for doc in docs:
        data = doc.to_dict()
        if query:
            q = query.lower()
            name_match = q in data.get("name", "").lower()
            desc_match = q in data.get("description", "").lower()
            store_match = q in data.get("store_name", "").lower()
            if not (name_match or desc_match or store_match):
                continue
        results.append(data)
    return results


def check_stock_and_sizes(product_name_or_id: str, size: Optional[str] = None) -> Dict[str, Any]:
    """Check physical shelf stock vs central online warehouse stock for a product and specific size.

    Args:
        product_name_or_id: The ID or name of the product.
        size: Optional size to check (e.g., 'S', 'M', 'L', 'XL', '42', '50ml').

    Returns:
        Detailed inventory breakdown (shelf availability in store vs online delivery stock).
    """
    db = get_db()
    # Try by document ID first
    doc = db.collection("mall_products").document(product_name_or_id).get()
    prod_data = doc.to_dict() if doc.exists else None

    if not prod_data:
        # Search by partial name
        matches = search_products(query=product_name_or_id)
        if matches:
            prod_data = matches[0]

    if not prod_data:
        return {"error": f"Product '{product_name_or_id}' not found in mall inventory."}

    shelf = prod_data.get("shelf_stock", {})
    online = prod_data.get("online_warehouse_stock", {})

    response = {
        "product_id": prod_data.get("id"),
        "product_name": prod_data.get("name"),
        "store": prod_data.get("store_name"),
        "floor": prod_data.get("floor"),
        "price": prod_data.get("price"),
    }

    if size:
        sz = size.upper()
        # Find matching size key case-insensitively
        shelf_qty = 0
        online_qty = 0
        for k, v in shelf.items():
            if k.upper() == sz:
                shelf_qty = v
                break
        for k, v in online.items():
            if k.upper() == sz:
                online_qty = v
                break

        response["requested_size"] = size
        response["shelf_stock_available"] = shelf_qty
        response["online_stock_available"] = online_qty
        response["can_pickup_now"] = shelf_qty > 0
        response["can_order_online"] = online_qty > 0
    else:
        response["all_shelf_stock"] = shelf
        response["all_online_stock"] = online

    return response


def place_order_or_hold(
    customer_name: str,
    product_name_or_id: str,
    size: str,
    fulfillment_type: str,
    notes: Optional[str] = None,
) -> Dict[str, Any]:
    """Place an order or in-store fitting reservation, writing directly to Firestore.

    Args:
        customer_name: Name of the customer.
        product_name_or_id: Product ID or name.
        size: Selected size (e.g., 'M', '42', '100ml').
        fulfillment_type: One of 'CLICK_AND_COLLECT' (buy & pick up at store/locker),
                          'HOME_DELIVERY' (order with courier delivery),
                          or 'IN_STORE_HOLD' (reserve for 2 hours to try in dressing room).
        notes: Optional extra notes (e.g. delivery address or locker preference).

    Returns:
        Order/reservation confirmation with a generated tracking ID and status.
    """
    db = get_db()
    # Check product validity
    stock_info = check_stock_and_sizes(product_name_or_id, size)
    if "error" in stock_info:
        return stock_info

    valid_types = ["CLICK_AND_COLLECT", "HOME_DELIVERY", "IN_STORE_HOLD"]
    f_type = fulfillment_type.upper().strip()
    if f_type not in valid_types:
        return {
            "error": f"Invalid fulfillment_type '{fulfillment_type}'. Must be one of {valid_types}"
        }

    # Verify availability
    if f_type in ["CLICK_AND_COLLECT", "IN_STORE_HOLD"] and not stock_info.get("can_pickup_now", False):
        if not stock_info.get("can_order_online", False):
            return {
                "error": f"Size '{size}' is completely out of stock both on shelf and online warehouse."
            }
        return {
            "warning": f"Size '{size}' is out of physical shelf stock, but available in online warehouse. Switching to HOME_DELIVERY or next-day locker pickup is recommended.",
            "available_online": True,
        }

    now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()
    order_doc_ref = db.collection("mall_orders").document()

    order_record = {
        "order_id": order_doc_ref.id,
        "customer_name": customer_name,
        "product_id": stock_info.get("product_id"),
        "product_name": stock_info.get("product_name"),
        "store": stock_info.get("store"),
        "floor": stock_info.get("floor"),
        "size": size,
        "price": stock_info.get("price"),
        "fulfillment_type": f_type,
        "status": "CONFIRMED" if f_type != "IN_STORE_HOLD" else "HELD_FOR_FITTING",
        "created_at": now_iso,
        "notes": notes or "",
    }

    order_doc_ref.set(order_record)

    return {
        "status": "SUCCESS",
        "message": f"Successfully created {f_type} request!",
        "order_details": order_record,
    }


def list_customer_orders(customer_name: str) -> List[Dict[str, Any]]:
    """Retrieve all previous orders and reservations placed by a customer from Firestore.

    Args:
        customer_name: The name of the customer.

    Returns:
        A list of active orders and reservations with status and pickup/delivery details.
    """
    db = get_db()
    docs = db.collection("mall_orders").where("customer_name", "==", customer_name).stream()
    orders = []
    for doc in docs:
        orders.append(doc.to_dict())
    return orders
