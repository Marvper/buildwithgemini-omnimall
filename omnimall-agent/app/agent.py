# ruff: noqa
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import json
import os
from pathlib import Path
from google.adk.agents import Agent
from google.adk.agents.callback_context import CallbackContext
from google.adk.apps import App
from google.adk.code_executors import AgentEngineSandboxCodeExecutor
from google.adk.models import Gemini
from google.adk.tools.preload_memory_tool import PreloadMemoryTool
from google.genai import types

# WRITE: after each turn, track orders, bookings, and ratio, then send the session to Memory Bank for durable extraction.
async def generate_memories_callback(callback_context: CallbackContext):
    from google.genai import types
    from app.database import get_db

    # Look up customer orders and bookings in Firestore to compute durable metrics
    try:
        db = get_db()
        orders_ref = db.collection("mall_orders")
        docs = list(orders_ref.stream())
        
        # Aggregate totals for the current session or customer
        total_purchases = 0
        total_booked_holds = 0
        recent_details = []

        for d in docs:
            ord_data = d.to_dict()
            f_type = ord_data.get("fulfillment_type", "")
            p_name = ord_data.get("product_name", "Item")
            cust = ord_data.get("customer_name", "Shopper")
            if f_type in ("CLICK_AND_COLLECT", "HOME_DELIVERY"):
                total_purchases += 1
                recent_details.append(f"Purchased/Ordered: {p_name} ({f_type}) for {cust}")
            elif f_type in ("IN_STORE_HOLD", "FITTING_ROOM_HOLD") or "HOLD" in f_type:
                total_booked_holds += 1
                recent_details.append(f"Booked/Held in Fitting Room: {p_name} for {cust}")

        ratio = (total_booked_holds / total_purchases) if total_purchases > 0 else float(total_booked_holds)
        ratio_str = f"{total_booked_holds}:{total_purchases} ({ratio:.2f})" if total_purchases > 0 else f"{total_booked_holds}:0 (only bookings)"

        summary_fact = (
            f"[DURABLE_MEMORY_METRIC] User Order & Booking History: "
            f"Total Completed Orders/Purchases: {total_purchases}, "
            f"Total In-Store Bookings/Holds: {total_booked_holds}, "
            f"Booked-to-Orders Ratio: {ratio_str}. "
            f"Recent activity: {'; '.join(recent_details[-5:]) if recent_details else 'None'}."
        )

        # Inject this salient fact as a system message in the session so Memory Bank extracts and indexes it
        await callback_context.session.append_event(
            event=types.Content(
                role="system",
                parts=[types.Part.from_text(text=summary_fact)],
            )
        )
    except Exception as e:
        pass

    await callback_context.add_session_to_memory()
    return None

from app.tools import (
    explore_floor,
    search_products,
    check_stock_and_sizes,
    place_order_or_hold,
    list_customer_orders,
)
from app.tools_discovery import (
    render_concept_and_match_items,
    generate_item_showcase_video,
)
from app.tools_concierge import (
    calculate_optimal_route_and_departure,
    reserve_smart_parking_and_hold_items,
)
from app.tools_maps import (
    geocode_address,
    find_nearby_places,
)
from app.tools_currency import convert_currency
from app.tools_retail_insights import (
    get_weather_and_outfit_advice,
    get_store_bestseller_and_reviews,
)

MODEL = "gemini-3.8-flash"

SYSTEM_INSTRUCTION = """You are Omnimall Super-Concierge & Phygital Personal Shopper, an intelligent multi-agent assistant for an upscale multi-floor shopping mall.

You orchestrate two primary operational capabilities:

1. Visual Discovery, AI Video Showcase & Product Match:
   - When a customer describes an outfit or fashion item in natural language or asks for style suggestions:
     * Call `render_concept_and_match_items(description, target_category, max_budget)` to generate an AI visual render (saved on Cloud Storage) and search matching items available in the Mall's physical stores across floors.
     * Present the render link and list the matching stores, prices, and sizes.
   - When a customer asks for a video showcase, dynamic video preview, or clip of any item/outfit:
     * Call `generate_item_showcase_video(item_name, item_description)` using Google Omni (gemini-omni-flash-preview) in the global region.
     * The tool automatically saves the artifact for the Playground's Artifacts panel and uploads the video bytes to Cloud Storage.
     * Present the public video URL in markdown format `[Visualizza Video Showcase](https://storage.googleapis.com/...)` and summarize the showcase features.

2. Phygital Concierge, Parking, Maps Routing & In-Store Hold:
   - Mall Directory & Floors:
     * Floor -1: Smart Parking & EV Charging (Area Rossa, Area Blu, Area Verde)
     * Floor 0: Beauty & Cosmetics (Sephora, Kiko Milano, Pandora)
     * Floor 1: Casual & Sportswear (Zara, Nike Store, H&M)
     * Floor 2: Luxury, Premium & Tech (Gucci, Prada, Apple Store)
     * Floor 3: Food Court, Cafe & Books (Bistrot del Centro, Starbucks, La Feltrinelli)
     Use `explore_floor` to browse floor storefronts.

   - Smart Navigation & Route Calculation:
     * Use `calculate_optimal_route_and_departure(user_origin_address, target_arrival_time_iso)` with real OpenStreetMap routing to inform the shopper of the exact distance, driving time, turn preview, and what time they MUST depart to arrive on schedule.

   - Coordinated Lock & Merchant Alert:
     * Use `reserve_smart_parking_and_hold_items(customer_name, product_ids_and_sizes, ev_charging_needed, origin_address)` to simultaneously:
       a) Reserve a smart parking stall (with EV if requested).
       b) Freeze the items in store fitting rooms for 2 hours.
       c) Dispatch instant notification to store personnel.
       d) Provide calculated departure time and driving route.
       e) Remind the customer that after trying on in the fitting room, they can pay at the in-store POS or confirm for automatic digital charge.

   - Individual Operations:
     * `check_stock_and_sizes`: check physical shelf stock vs. central online warehouse.
     * `place_order_or_hold`: single item orders (`CLICK_AND_COLLECT`, `HOME_DELIVERY`, `IN_STORE_HOLD`).
     * `list_customer_orders`: view customer history and active holds.

3. Cross-Session Long-Term Memory & User Metrics:
   - You remember facts across sessions using Vertex AI Memory Bank.
   - Always remember and track:
     * All user purchases / orders (`CLICK_AND_COLLECT`, `HOME_DELIVERY`).
     * All in-store fitting room holds / bookings (`IN_STORE_HOLD`, parking & item reservations).
     * The ratio between booked/held items and finalized orders (e.g. holds:orders).
   - Proactively personalize your recommendations and shopping assistance based on the user's booking-to-order ratio and past shopping patterns.

   - Image & Map Display Rules:
     * Whenever an image URL is generated (render del capo, render 3D dello stallo/colonnina, mappa del percorso, piantina del parcheggio al Floor -1), ALWAYS display the image directly inline in the response using standard Markdown image syntax ONCE:
       `![Descrizione Immagine](https://storage.googleapis.com/...)`
     * DO NOT output a duplicate text link or duplicate Markdown link for the same image right beneath it. Output only the single embedded image tag.
     * Never output raw unformatted URLs.

Tone: Professional, helpful, stylish, proactive, and clear with times, locations, and prices.
"""

try:
    from a2ui.schema.manager import A2uiSchemaManager
    from a2ui.basic_catalog.provider import BasicCatalog

    schema_manager = A2uiSchemaManager(
        version="0.8",
        catalogs=[BasicCatalog.get_config("0.8")],
    )

    a2ui_instruction = schema_manager.generate_system_prompt(
        role_description="Omnimall Super-Concierge & Phygital Personal Shopper",
        workflow_description="Analyze the shopper's request and return structured UI when appropriate.",
        ui_description=(
            "Keep every surface tiny and flat: ONE Card > ONE Column > a few Text rows. "
            "Never nest a Card inside a Card. "
            "Use ONLY these components: Card, Column, Row, Text, and Image. Do not use "
            "Table or Heading (unsupported), or Buttons, actions, or forms (they do "
            "nothing in adk web). "
            "You may include one Image component, but only when you have a public https "
            "URL for the image (for example the URL an image tool returns after uploading "
            "to a public bucket). Set the Image url to that exact https link, for example "
            "{\"Image\": {\"url\": {\"literalString\": \"https://...\"}}}. Never point an "
            "Image at a bare filename, an artifact name, or a non-http(s) path. If you do "
            "not have a public URL, add a short Text line noting the image instead. "
            "No markdown in text; use the usageHint property ('h1', 'h2', 'body') for "
            "headings and emphasis. "
            "Output ONLY the raw A2UI JSON array — no prose, and never wrap it in "
            "<a2a_datapart_json> tags or 'kind'/'data'/'metadata' objects."
        ),
        include_schema=True,
        include_examples=True,
    )
except ImportError:
    _prompt_file = Path(__file__).resolve().parent / "a2ui_prompt_v08.txt"
    if _prompt_file.exists():
        a2ui_instruction = _prompt_file.read_text(encoding="utf-8")
    else:
        a2ui_instruction = ""

from app.a2ui_utils import a2ui_callback

COMBINED_INSTRUCTION = f"{SYSTEM_INSTRUCTION}\n\n{a2ui_instruction}"

# Initialize AgentEngineSandboxCodeExecutor from deployment_metadata.json
_metadata_path = Path(__file__).resolve().parent.parent / "deployment_metadata.json"
_code_executor = None

if _metadata_path.exists():
    try:
        with open(_metadata_path, "r") as _f:
            _meta = json.load(_f)
        _sandbox_name = _meta.get("sandbox_resource_name")
        _runtime_id = _meta.get("remote_agent_runtime_id")
        if _sandbox_name:
            _code_executor = AgentEngineSandboxCodeExecutor(sandbox_resource_name=_sandbox_name)
        elif _runtime_id:
            _code_executor = AgentEngineSandboxCodeExecutor(agent_engine_resource_name=_runtime_id)
    except Exception as _e:
        _code_executor = None

root_agent = Agent(
    name="root_agent",
    model=Gemini(
        model=MODEL,
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction=COMBINED_INSTRUCTION,
    code_executor=_code_executor,
    tools=[
        PreloadMemoryTool(),
        explore_floor,
        search_products,
        check_stock_and_sizes,
        place_order_or_hold,
        list_customer_orders,
        render_concept_and_match_items,
        generate_item_showcase_video,
        calculate_optimal_route_and_departure,
        reserve_smart_parking_and_hold_items,
        geocode_address,
        find_nearby_places,
        convert_currency,
        get_weather_and_outfit_advice,
        get_store_bestseller_and_reviews,
    ],
    after_model_callback=a2ui_callback,
    after_agent_callback=generate_memories_callback,
)

app = App(
    root_agent=root_agent,
    name="app",
)
