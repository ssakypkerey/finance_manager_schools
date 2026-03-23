import json
import os
from pathlib import Path
from typing import List, Dict, Any, Optional
from pydantic_settings import BaseSettings

from app.models import SchoolConfig


class Settings(BaseSettings):
    """Application settings"""
    app_name: str = "School Finance Dashboard"
    debug: bool = False

    class Config:
        env_file = ".env"


settings = Settings()

# Default school configuration
DEFAULT_SCHOOL = SchoolConfig(
    id="auezov",
    name="Auezov School",
    spreadsheet_id="1NXZDe1Sb3ScofJUncnWLd-kYXmpm9bMSr_W9BeQy7Vo",
    plan_gid=503847709,
    fact_gid=9587694,
    extract_gid=1166879238,
)

# Schools storage path
SCHOOLS_FILE = Path(__file__).parent.parent / "schools.json"


def load_schools() -> List[SchoolConfig]:
    """Load schools from JSON file, return default if not found"""
    if SCHOOLS_FILE.exists():
        try:
            with open(SCHOOLS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                return [SchoolConfig(**school) for school in data.get("schools", [])]
        except Exception as e:
            print(f"Error loading schools: {e}")
            return [DEFAULT_SCHOOL]
    return [DEFAULT_SCHOOL]


def save_schools(schools: List[SchoolConfig]) -> None:
    """Save schools to JSON file"""
    try:
        with open(SCHOOLS_FILE, "w", encoding="utf-8") as f:
            json.dump(
                {"schools": [school.model_dump() for school in schools]},
                f,
                ensure_ascii=False,
                indent=2,
            )
    except Exception as e:
        print(f"Error saving schools: {e}")


def get_school_by_id(school_id: str) -> Optional[SchoolConfig]:
    """Get school configuration by ID"""
    schools = load_schools()
    return next((s for s in schools if s.id == school_id), None)


def add_school(school: SchoolConfig) -> None:
    """Add new school configuration"""
    schools = load_schools()
    # Remove if exists
    schools = [s for s in schools if s.id != school.id]
    schools.append(school)
    save_schools(schools)


def get_all_schools() -> List[SchoolConfig]:
    """Get all configured schools"""
    return load_schools()
