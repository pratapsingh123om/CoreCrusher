from datetime import date
from typing import Literal

from pydantic import BaseModel, Field, model_validator


class ProjectInput(BaseModel):
    name: str = Field(default="BuildOpt G+4 Demonstration", min_length=3, max_length=120)
    building_type: str = "G+4 RCC residential building"
    location: str = "New Delhi, India (demonstration)"
    floors: int = Field(default=5, ge=1, le=30)
    floor_length_m: float = Field(default=30.0, gt=5, le=200)
    floor_width_m: float = Field(default=18.0, gt=5, le=200)
    structural_system: str = "RCC moment-resisting frame"
    methodology: str = "Cast-in-situ RCC with masonry infill"
    start_date: date = date(2026, 1, 5)
    target_days: int = Field(default=300, ge=30, le=3000)
    budget_inr: float = Field(default=96_000_000, gt=0)
    workday_hours: float = Field(default=8.0, ge=4, le=16)
    working_days_per_week: int = Field(default=6, ge=1, le=7)
    labour_capacity: int = Field(default=55, ge=5, le=500)
    equipment_capacity: int = Field(default=4, ge=1, le=50)
    contingency_pct: float = Field(default=7.5, ge=0, le=30)
    currency: Literal["INR"] = "INR"

    @property
    def built_up_area_m2(self) -> float:
        return self.floor_length_m * self.floor_width_m * self.floors

    @model_validator(mode="after")
    def validate_geometry(self):
        if self.floor_length_m * self.floor_width_m < 100:
            raise ValueError("Floor plate must be at least 100 m² for this RCC template")
        return self


class RiskRequest(BaseModel):
    project: ProjectInput = ProjectInput()
    iterations: Literal[1000, 5000, 10000] = 1000
    seed: int = 42


class ScenarioRequest(BaseModel):
    project: ProjectInput = ProjectInput()
    material_price_change_pct: float = Field(default=0, ge=-30, le=100)
    labour_availability_change_pct: float = Field(default=0, ge=-80, le=100)
    productivity_change_pct: float = Field(default=0, ge=-50, le=100)
    procurement_delay_days: int = Field(default=0, ge=0, le=180)

