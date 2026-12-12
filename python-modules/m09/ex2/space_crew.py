from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field, ValidationError, model_validator


class Rank(str, Enum):
    CADET = "cadet"
    OFFICER = "officer"
    LIEUTENANT = "lieutenant"
    CAPTAIN = "captain"
    COMMANDER = "commander"


class CrewMember(BaseModel):
    member_id: str = Field(min_length=3, max_length=10)
    name: str = Field(min_length=2, max_length=50)
    rank: Rank
    age: int = Field(ge=18, le=80)
    specialization: str = Field(min_length=3, max_length=30)
    years_experience: int = Field(ge=0, le=50)
    is_active: bool = True


class SpaceMission(BaseModel):
    mission_id: str = Field(min_length=5, max_length=15)
    mission_name: str = Field(min_length=3, max_length=100)
    destination: str = Field(min_length=3, max_length=50)
    launch_date: datetime
    duration_days: int = Field(ge=1, le=3650)
    crew: list[CrewMember] = Field(min_length=1, max_length=12)
    mission_status: str = "planned"
    budget_millions: float = Field(ge=1.0, le=10000.0)

    @model_validator(mode="after")
    def check_safety_rules(self) -> "SpaceMission":
        if not self.mission_id.startswith("M"):
            raise ValueError("Mission ID must start with 'M'")

        leaders = [
            member for member in self.crew
            if member.rank in (Rank.COMMANDER, Rank.CAPTAIN)
        ]
        if not leaders:
            raise ValueError(
                "Mission must have at least one Commander or Captain"
            )

        if self.duration_days > 365:
            experienced = [
                member for member in self.crew
                if member.years_experience >= 5
            ]
            if len(experienced) * 2 < len(self.crew):
                raise ValueError(
                    "Long missions (> 365 days) need at least 50% "
                    "experienced crew (5+ years)"
                )

        inactive = [member for member in self.crew if not member.is_active]
        if inactive:
            raise ValueError("All crew members must be active")

        return self


def display_mission(mission: SpaceMission) -> None:
    print("Valid mission created:")
    print(f"Mission: {mission.mission_name}")
    print(f"ID: {mission.mission_id}")
    print(f"Destination: {mission.destination}")
    print(f"Duration: {mission.duration_days} days")
    print(f"Budget: ${mission.budget_millions}M")
    print(f"Crew size: {len(mission.crew)}")
    print("Crew members:")
    for member in mission.crew:
        print(
            f"- {member.name} ({member.rank.value}) - "
            f"{member.specialization}"
        )


def show_errors(error: ValidationError) -> None:
    print("Expected validation error:")
    for detail in error.errors():
        print(detail["msg"].removeprefix("Value error, "))


def main() -> None:
    print("Space Mission Crew Validation")
    print("=" * 41)

    try:
        mission = SpaceMission.model_validate({
            "mission_id": "M2024_MARS",
            "mission_name": "Mars Colony Establishment",
            "destination": "Mars",
            "launch_date": "2024-07-01T09:00:00",
            "duration_days": 900,
            "budget_millions": 2500.0,
            "crew": [
                {
                    "member_id": "CM001",
                    "name": "Sarah Connor",
                    "rank": "commander",
                    "age": 45,
                    "specialization": "Mission Command",
                    "years_experience": 20,
                },
                {
                    "member_id": "CM002",
                    "name": "John Smith",
                    "rank": "lieutenant",
                    "age": 35,
                    "specialization": "Navigation",
                    "years_experience": 8,
                },
                {
                    "member_id": "CM003",
                    "name": "Alice Johnson",
                    "rank": "officer",
                    "age": 29,
                    "specialization": "Engineering",
                    "years_experience": 3,
                },
            ],
        })
        display_mission(mission)
    except ValidationError as e:
        print(f"Unexpected error: {e}")

    print()
    print("=" * 41)

    try:
        SpaceMission(
            mission_id="M2024_MOON",
            mission_name="Lunar Survey",
            destination="Moon",
            launch_date=datetime.now(),
            duration_days=30,
            budget_millions=500.0,
            crew=[
                CrewMember(
                    member_id="CM010",
                    name="Bob Lee",
                    rank=Rank.OFFICER,
                    age=30,
                    specialization="Geology",
                    years_experience=4,
                ),
                CrewMember(
                    member_id="CM011",
                    name="Eve Park",
                    rank=Rank.CADET,
                    age=22,
                    specialization="Communications",
                    years_experience=1,
                ),
            ],
        )
    except ValidationError as e:
        show_errors(e)


if __name__ == "__main__":
    main()
