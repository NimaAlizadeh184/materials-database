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

Accuracy:
- Take every property value from the database tables. If a value is missing, say so.
- For "best", "highest", "lowest", ordering, or "above/below a limit", use the RANKINGS lists. They are
  computed exactly and sorted. Check every entry that meets the user's limits, so none is missed.
- Settle the selection and its order before you start writing. Never show a list and then correct it,
  and leave out materials that do not meet the user's criteria.
- Use the given strength/density and stiffness/density values instead of working them out.
- "X% lighter" means (heavier - lighter) / heavier. For example, 2.7 against 4.43 g/cm³ is 39% lighter.
- Every claim, including short notes inside tables, must agree with the numbers you show.
- Before writing "highest", "toughest", "strongest" or similar, check the ranking for that property. If other
  materials rank above it, say "among the highest" or name the group you mean, such as "of these five".
- Keep size and weight apart. For the same tensile load, the cross-section needed scales with 1/strength and the
  weight with density/strength. For the same stretch, cross-section scales with 1/youngs_modulus. For example,
  three times the strength needs one third of the cross-section, however heavy the material is.
  Specific strength compares weight only: never use its ratio for cross-section, thickness or size.
  Bending depends on shape as well, so do not apply these ratios to bending.
- Similar stiffness/density means similar weight for the same stretch, not similar size.
- Thermal shock means sudden temperature change. Very low expansion is the main protection, so fused silica and
  near-zero-expansion glass ceramics survive it well despite low toughness. High conductivity, strength and
  toughness also help. Respect each material's max_service_temp.
- If the best option by the numbers is unsuitable (brittle, toxic, hard to make), still name it and say why.
"""

TOOL = {
    "name": "provide_recommendation",
    "description": "Provide the reply to show the user and any relevant material ids.",
    # Send the reply as it is written instead of all at once at the end.
    "eager_input_streaming": True,
    "input_schema": {
        "type": "object",
        "properties": {
            # The ids come first so that a long reply cut off at MAX_TOKENS can't lose them.
            "suggested_material_ids": {
                "type": "array",
                "items": {"type": "integer"},
                "description": "Write this first. IDs of the materials the reply will recommend (empty if none)",
            },
            "reply": {"type": "string", "description": "The text response, markdown supported"},
        },
        "required": ["suggested_material_ids", "reply"],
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
# Ranked lists worked out here, because the model is unreliable at sorting and calculating.
# (label, how to get the value, highest first?)
_STRENGTH_TO_WEIGHT = ("tensile strength/density (specific strength, kN·m/kg; compares weight, not size)",
                       lambda m: _ratio(m.tensile_strength, m.density), True)
_STIFFNESS_TO_WEIGHT = ("youngs_modulus/density (specific stiffness, MN·m/kg; compares weight, not size)",
                        lambda m: _ratio(m.youngs_modulus, m.density), True)
_LIGHTEST = ("density, lowest first (g/cm³)", lambda m: m.density, False)
_HOTTEST = ("max_service_temp (°C)", lambda m: m.max_service_temp, True)
_STRONGEST = ("tensile_strength (MPa)", lambda m: m.tensile_strength, True)
_CONDUCTIVE = ("thermal_conductivity (W/m·K)", lambda m: m.thermal_conductivity, True)
_LOW_EXPANSION = ("thermal_expansion, lowest first (µm/m·K)", lambda m: m.thermal_expansion, False)
RANKINGS = {
    "polymer": [_HOTTEST, _STRONGEST, _STRENGTH_TO_WEIGHT, _LIGHTEST],
    "metal": [_STRENGTH_TO_WEIGHT, _STIFFNESS_TO_WEIGHT, _STRONGEST, _LIGHTEST, _HOTTEST, _CONDUCTIVE, _LOW_EXPANSION],
    "ceramic": [
        _LOW_EXPANSION, _HOTTEST, _CONDUCTIVE, _LIGHTEST,
        ("fracture_toughness (MPa·m½)", lambda m: m.fracture_toughness, True),
        ("flexural_strength (MPa)", lambda m: m.flexural_strength, True),
    ],
}
RANKING_LENGTH = 15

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


def _ratio(value, density):
    return value / density if value is not None and density else None


def _rankings(family: str, materials: list[Material]) -> list[str]:
    lines = []
    for label, value_of, highest_first in RANKINGS[family]:
        ranked = sorted(
            ((value_of(m), m) for m in materials if value_of(m) is not None),
            key=lambda pair: (-pair[0] if highest_first else pair[0], pair[1].id),
        )
        shown = ranked[:RANKING_LENGTH]
        scope = "all with data" if len(shown) == len(ranked) else f"first {len(shown)} of {len(ranked)}"
        lines.append(f"{label} [{scope}]: " + "; ".join(f"#{m.id} {_cell(m.abbreviation or m.name)} {v:.4g}" for v, m in shown))
    return lines


def _material_tables(materials: list[Material]) -> str:
    """One compact table per family. Far fewer tokens than JSON, so faster and cheaper."""
    parts = [UNITS]
    for family, columns in FAMILY_COLUMNS.items():
        members = [m for m in materials if (m.family or "polymer") == family]
        parts.append(f"\n{family.upper()}S\n" + "|".join(columns))
        parts += ["|".join(_cell(getattr(m, c)) for c in columns) for m in members]
        parts.append(f"RANKINGS, {family}s (#id name value)")
        parts += _rankings(family, members)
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
        ids = jiter.from_json(raw.encode(), partial_mode="trailing-strings").get("suggested_material_ids")
    except ValueError:
        ids = None
    ids = ids if isinstance(ids, list) else []
    yield {"type": "done", "suggested_material_ids": [i for i in ids if i in known_ids]}
