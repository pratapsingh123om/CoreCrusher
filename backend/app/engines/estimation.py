from __future__ import annotations

from dataclasses import asdict, dataclass

from app.schemas import ProjectInput


@dataclass(frozen=True)
class QuantityItem:
    code: str
    component: str
    unit: str
    quantity: float
    formula: str
    assumption: str


def quantity_takeoff(project: ProjectInput) -> dict:
    """Parametric preliminary takeoff; this is not a structural design check."""
    floors = project.floors
    length, width = project.floor_length_m, project.floor_width_m
    floor_area = length * width
    columns_per_floor = 20
    floor_height = 3.1
    footing_count = columns_per_floor
    beam_length_floor = 4 * length + 5 * width

    excavation = footing_count * 2.2 * 2.2 * 1.6
    pcc = footing_count * 2.0 * 2.0 * 0.10
    footings = footing_count * 1.8 * 1.8 * 0.50
    columns = columns_per_floor * 0.35 * 0.35 * floor_height * floors
    beams = beam_length_floor * 0.30 * 0.45 * floors
    slabs = floor_area * 0.15 * floors
    staircases = 2 * 1.2 * 4.5 * 0.16 * floors
    concrete_total = pcc + footings + columns + beams + slabs + staircases

    reinforcement = (
        footings * 90 + columns * 160 + beams * 180 + slabs * 100 + staircases * 130
    ) / 1000
    perimeter = 2 * (length + width)
    wall_volume = (perimeter * floor_height * 0.23 + floor_area * 0.18 * 0.115) * floors * 0.82
    plaster = (perimeter * floor_height * 2 + floor_area * 0.18 * 2) * floors * 0.88
    flooring = floor_area * floors
    painting = plaster + floor_area * floors * 0.92
    formwork = (
        columns_per_floor * (4 * 0.35 * floor_height) * floors
        + beam_length_floor * (2 * 0.45 + 0.30) * floors
        + floor_area * floors
        + footing_count * (4 * 1.8 * 0.50)
    )

    items = [
        QuantityItem("Q01", "Excavation", "m³", excavation, "N × L × W × D", "20 pits, 2.2 × 2.2 × 1.6 m"),
        QuantityItem("Q02", "PCC below footings", "m³", pcc, "N × L × W × t", "100 mm levelling course"),
        QuantityItem("Q03", "RCC isolated footings", "m³", footings, "N × L × W × D", "20 preliminary 1.8 × 1.8 × 0.5 m footings"),
        QuantityItem("Q04", "RCC columns", "m³", columns, "N × b × d × h × floors", "350 × 350 mm preliminary section"),
        QuantityItem("Q05", "RCC beams", "m³", beams, "total length × b × d × floors", "300 × 450 mm preliminary section"),
        QuantityItem("Q06", "RCC slabs", "m³", slabs, "floor area × thickness × floors", "150 mm slab"),
        QuantityItem("Q07", "RCC staircases", "m³", staircases, "flights × width × slope length × waist × floors", "160 mm waist; two flights/floor"),
        QuantityItem("Q08", "Reinforcement steel", "t", reinforcement, "Σ(RCC volume × steel intensity)", "90–180 kg/m³ preliminary intensities; not structural design"),
        QuantityItem("Q09", "Brick/block masonry", "m³", wall_volume, "(external + internal walls) × 0.82", "18% deduction for openings"),
        QuantityItem("Q10", "Internal/external plaster", "m²", plaster, "gross wall faces × 0.88", "12% opening deduction"),
        QuantityItem("Q11", "Flooring", "m²", flooring, "floor area × floors", "All occupied floor plates"),
        QuantityItem("Q12", "Painting", "m²", painting, "plastered walls + 92% ceilings", "Two-coat acrylic system"),
        QuantityItem("Q13", "Formwork", "m²", formwork, "actual RCC contact surfaces", "Beam soffits/sides, slab soffits, columns and footings"),
    ]
    data = [{**asdict(item), "quantity": round(item.quantity, 2)} for item in items]
    return {
        "items": data,
        "summary": {
            "built_up_area_m2": round(project.built_up_area_m2, 2),
            "concrete_m3": round(concrete_total, 2),
            "reinforcement_t": round(reinforcement, 2),
            "masonry_m3": round(wall_volume, 2),
            "formwork_m2": round(formwork, 2),
        },
        "disclaimer": "Preliminary parametric quantity estimate only; it does not establish structural safety or code compliance.",
    }

