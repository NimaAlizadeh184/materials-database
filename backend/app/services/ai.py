import json
from collections.abc import AsyncIterator

import anthropic
import jiter
from sqlalchemy.orm import Session

from app.config import settings
from app.models.material import Material

MODEL = "claude-sonnet-4-6"
MAX_TOKENS = 1024

SYSTEM_PROMPT = """You are a materials expert assistant for MatBase AI.
You have access to a database of polymers, metals and ceramics (including glasses) and help
engineers and researchers find the right material for their application.

When answering:
- Be specific about material properties
- Suggest concrete materials from the database when relevant
- Consider all material families unless the user asks about one
- Explain trade-offs between materials
- Keep replies focused and reasonably concise; use tables/formatting only when it aids comparison
"""

TOOL = {
    "name": "provide_recommendation",
    "description": "Provide the reply to show the user and any relevant material ids.",
    # Send the reply as it is written instead of all at once at the end.
    "eager_input_streaming": True,
    "input_schema": {
        "type": "object",
        "properties": {
            "reply": {"type": "string", "description": "The text response, markdown supported"},
            "suggested_material_ids": {
                "type": "array",
                "items": {"type": "integer"},
                "description": "IDs of materials from the database that are relevant (empty if none)",
            },
        },
        "required": ["reply", "suggested_material_ids"],
    },
}

# Columns given to the model for each family: only the ones that matter for it.
_COMMON = ["id", "name", "abbreviation", "category", "density", "max_service_temp", "melting_temp"]
FAMILY_COLUMNS = {
    "polymer": _COMMON + [
        "glass_transition_temp", "tensile_strength", "transparency", "chemical_resistance",
        "uv_resistance", "typical_applications",
    ],
    "metal": _COMMON + [
        "tensile_strength", "yield_strength", "elongation_at_break", "youngs_modulus", "hardness_vickers",
        "thermal_conductivity", "thermal_expansion", "chemical_resistance", "description", "typical_applications",
    ],
    "ceramic": _COMMON + [
        "flexural_strength", "compressive_strength", "youngs_modulus", "hardness_vickers", "fracture_toughness",
        "thermal_conductivity", "thermal_expansion", "transparency", "chemical_resistance",
        "description", "typical_applications",
    ],
}
UNITS = (
    "Units: temperatures °C, strengths MPa, youngs_modulus GPa, density g/cm³, hardness HV, "
    "fracture_toughness MPa·m½, thermal_conductivity W/m·K, thermal_expansion µm/m·K, elongation %. "
    "Empty = no data."
)


def _cell(value) -> str:
    if value is None:
        return ""
    if isinstance(value, float):
        return f"{value:g}"
    return str(value).replace("|", "/")


def _material_tables(materials: list[Material]) -> str:
    """One compact table per family. Far fewer tokens than JSON, so faster and cheaper."""
    parts = [UNITS]
    for family, columns in FAMILY_COLUMNS.items():
        parts.append(f"\n{family.upper()}S\n" + "|".join(columns))
        parts += [
            "|".join(_cell(getattr(m, c)) for c in columns)
            for m in materials
            if (m.family or "polymer") == family
        ]
    return "\n".join(parts)


def load_materials(db: Session) -> list[Material]:
    # A fixed order keeps the prompt identical between requests, which prompt caching needs.
    return db.query(Material).order_by(Material.id).all()


def _partial_reply(raw: str) -> str:
    """The reply text so far, read from tool input JSON that is still being written."""
    try:
        data = jiter.from_json(raw.encode(), partial_mode="trailing-strings")
    except ValueError:
        return ""  # cut off mid-character; the next piece completes it
    reply = data.get("reply") if isinstance(data, dict) else None
    return reply if isinstance(reply, str) else ""


async def stream_recommendation(message: str, materials: list[Material]) -> AsyncIterator[dict]:
    """Yield {"type": "text"} events as the reply is written, then one "done" or "error" event."""
    known_ids = {m.id for m in materials}
    raw = ""
    sent = ""
    try:
        async with anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key) as client:
            async with client.messages.stream(
                model=MODEL,
                max_tokens=MAX_TOKENS,
                system=SYSTEM_PROMPT,
                tools=[TOOL],
                tool_choice={"type": "tool", "name": TOOL["name"]},
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": f"Database of available materials:\n{_material_tables(materials)}",
                                "cache_control": {"type": "ephemeral"},
                            },
                            {"type": "text", "text": f"User question: {message}"},
                        ],
                    }
                ],
            ) as stream:
                async for event in stream:
                    if event.type != "input_json":
                        continue
                    raw += event.partial_json
                    reply = _partial_reply(raw)
                    if len(reply) > len(sent) and reply.startswith(sent):
                        yield {"type": "text", "text": reply[len(sent):]}
                        sent = reply
                final = await stream.get_final_message()
    except (anthropic.APIError, ValueError) as e:
        print(f"[ai] request failed: {type(e).__name__}: {e}", flush=True)
        yield {"type": "error"}
        return

    usage = final.usage
    print(
        f"[ai] stop={final.stop_reason} in={usage.input_tokens} cache_write={usage.cache_creation_input_tokens} "
        f"cache_read={usage.cache_read_input_tokens} out={usage.output_tokens}",
        flush=True,
    )
    if not sent:
        yield {"type": "error"}
        return

    try:
        ids = json.loads(raw).get("suggested_material_ids")
    except ValueError:
        ids = None  # reply hit the length limit before the ids were written
    ids = ids if isinstance(ids, list) else []
    yield {"type": "done", "suggested_material_ids": [i for i in ids if i in known_ids]}
