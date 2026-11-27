"""Discovery & Visual Shopper Tools for Omnimall Agent."""

import inspect
import io
import time
import uuid
from typing import Any, Dict, List, Optional
from google import genai
from google.cloud import storage
from google.adk.tools import ToolContext
from app.database import PROJECT_ID, get_db

BUCKET_NAME = f"omnimall-catalog-{PROJECT_ID}"
MALL_COORDINATES = {"lat": 45.4642, "lng": 9.1900}  # Milano Centro / Galleria


def render_concept_and_match_items(
    description: str,
    target_category: Optional[str] = None,
    max_budget: Optional[float] = None,
) -> Dict[str, Any]:
    """Generates an AI visual render of the requested fashion item or outfit from natural language,
    saves the image publicly to Cloud Storage, and searches for matching physical items in the Mall stores.

    Args:
        description: Natural language description of what the user is looking for (e.g. 'giacca blu navy casual elegante').
        target_category: Optional category filter (e.g. 'Clothing', 'Footwear', 'Beauty', 'Accessories').
        max_budget: Optional maximum price threshold in EUR.

    Returns:
        A dictionary containing the generated concept image URL and a list of matching items found in Mall stores.
    """
    db = get_db()
    public_image_url = None

    # Step 1: Generate Visual Concept via Vertex AI Image Generation (gemini-2.5-flash-image)
    try:
        genai_client = genai.Client(vertexai=True, project=PROJECT_ID, location="us-central1")
        prompt = (
            f"Studio commercial product photography of {description}, high fashion aesthetic, "
            f"clean solid background, professional retail lighting, photorealistic retail catalog image."
        )
        result = genai_client.models.generate_content(
            model="gemini-2.5-flash-image",
            contents=prompt,
        )
        image_bytes = None
        if result.candidates and result.candidates[0].content:
            for part in result.candidates[0].content.parts:
                if part.inline_data and part.inline_data.data:
                    image_bytes = part.inline_data.data
                    break

        if image_bytes:
            storage_client = storage.Client(project=PROJECT_ID)
            bucket = storage_client.bucket(BUCKET_NAME)
            file_name = f"concept_{uuid.uuid4().hex[:8]}.png"
            blob = bucket.blob(file_name)
            blob.upload_from_string(image_bytes, content_type="image/png")
            public_image_url = f"https://storage.googleapis.com/{BUCKET_NAME}/{file_name}"
    except Exception as e:
        public_image_url = None

    # Step 2: Extract search keywords and query Firestore catalog
    keywords = [w.lower().strip(" ,.!?") for w in description.split() if len(w) > 3]

    prods_coll = db.collection("mall_products")
    docs = prods_coll.stream()

    matches = []
    for doc in docs:
        p = doc.to_dict()
        if max_budget and p.get("price", 0) > max_budget:
            continue
        if target_category and target_category.lower() not in p.get("category", "").lower():
            continue

        p_name = p.get("name", "").lower()
        p_desc = p.get("description", "").lower()
        p_color = p.get("color", "").lower()
        p_tags = [t.lower() for t in p.get("tags", [])]

        score = 0
        for kw in keywords:
            if kw in p_name:
                score += 3
            if kw in p_desc:
                score += 1
            if kw in p_color:
                score += 2
            if any(kw in t for t in p_tags):
                score += 2

        if score > 0 or not keywords:
            matches.append({
                "product_id": p.get("id"),
                "product_name": p.get("name"),
                "store": p.get("store_name"),
                "floor": p.get("floor"),
                "price": p.get("price"),
                "color": p.get("color"),
                "shelf_stock": p.get("shelf_stock", {}),
                "online_stock": p.get("online_warehouse_stock", {}),
                "description": p.get("description"),
                "match_score": score,
            })

    # Sort matches by relevance score descending
    matches.sort(key=lambda x: x["match_score"], reverse=True)

    return {
        "status": "SUCCESS",
        "query_interpreted": description,
        "visual_render_url": public_image_url,
        "total_store_matches": len(matches),
        "suggested_store_products": matches[:4],
    }


def generate_item_showcase_video(
    item_name: str,
    item_description: str,
    tool_context: ToolContext = None,
) -> Dict[str, Any]:
    """Generates a short showcase video for a mall item or outfit using Google's Omni model (gemini-omni-flash-preview),
    records the video as an artifact so it shows up in the Playground's Artifacts panel, and uploads the video
    to the public Cloud Storage bucket returning its public HTTPS URL.

    Args:
        item_name: The name of the item or fashion piece (e.g. 'Borsa Re-Edition in Re-Nylon' or 'Blazer Sartoriale').
        item_description: A vivid visual description of the item, colors, textures, and setting.
        tool_context: ADK ToolContext automatically injected by the runtime for artifact saving.

    Returns:
        A dictionary containing the video status, item name, and public HTTPS URL.
    """
    import base64
    from google.genai import types

    # Hardcoded bucket name matching the Firestore project ID as strictly required
    target_bucket = "omnimall-catalog-qwiklabs-gcp-04-76fdf783a911"
    unique_id = uuid.uuid4().hex[:8]
    filename = f"video_{unique_id}.mp4"

    # Step 1: Generate short video with Google Omni model in the global region
    client = genai.Client(
        vertexai=True,
        project="qwiklabs-gcp-04-76fdf783a911",
        location="global",
    )

    prompt = (
        f"Cinematic luxury retail showcase video of {item_name}: {item_description}. "
        f"Smooth slow continuous 360 rotation on a polished marble pedestal, dramatic studio lighting, "
        f"Milan luxury showroom atmosphere, ultra-high fashion aesthetic, crisp detail."
    )

    interaction = client.interactions.create(
        model="gemini-omni-flash-preview",
        store=False,
        input=[{"type": "text", "text": prompt}],
        response_format=[
            {
                "type": "video",
                "delivery": "inline",
                "aspect_ratio": "16:9",
                "resolution": "720p",
                "duration": "3s",
            }
        ],
    )

    video_bytes = None
    if interaction and hasattr(interaction, "output_video") and interaction.output_video:
        raw_data = getattr(interaction.output_video, "data", None)
        if raw_data:
            video_bytes = base64.b64decode(raw_data)

    if not video_bytes and interaction and hasattr(interaction, "steps"):
        for step in getattr(interaction, "steps", []):
            if getattr(step, "type", None) == "model_output":
                for content in getattr(step, "content", []):
                    if getattr(content, "type", None) == "video":
                        d = getattr(content, "data", None)
                        if d:
                            video_bytes = base64.b64decode(d)
                            break

    if not video_bytes:
        return {
            "status": "ERROR",
            "message": "Failed to generate video content from Omni model.",
            "item_name": item_name,
        }

    # Step 2: (1) Save artifact with tool_context.save_artifact so it appears in Playground's Artifacts panel
    artifact_saved = False
    if tool_context and hasattr(tool_context, "save_artifact"):
        try:
            artifact_part = types.Part.from_bytes(data=video_bytes, mime_type="video/mp4")
            res = tool_context.save_artifact(filename=filename, artifact=artifact_part)
            if inspect.isawaitable(res):
                import asyncio
                # If running inside an existing event loop, create task or wait
                try:
                    loop = asyncio.get_running_loop()
                    loop.create_task(res)
                except RuntimeError:
                    asyncio.run(res)
            artifact_saved = True
        except Exception:
            pass

    # Step 3: (2) Upload the video bytes to the public Cloud Storage bucket and return its public https URL
    storage_client = storage.Client(project="qwiklabs-gcp-04-76fdf783a911")
    bucket = storage_client.bucket(target_bucket)
    blob = bucket.blob(filename)
    blob.upload_from_string(video_bytes, content_type="video/mp4")

    public_video_url = f"https://storage.googleapis.com/{target_bucket}/{filename}"

    return {
        "status": "SUCCESS",
        "item_name": item_name,
        "video_url": public_video_url,
        "filename": filename,
        "artifact_saved": artifact_saved,
    }

