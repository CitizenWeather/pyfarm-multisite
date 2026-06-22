"""In-memory SiteRegistry implementation for testing."""
from __future__ import annotations

from typing import Any

from pyfarm.multisite.models import LocationProfile, SiteRegistry


class MemorySiteRegistry:
    """In-memory location storage (testing / single-location fallback)."""

    def __init__(self) -> None:
        self._locations: dict[str, LocationProfile] = {}
        # Add default single-location fallback
        default = LocationProfile(
            name="default",
            location_id="default",
            coordinates=(0.0, 0.0),
            timezone="UTC",
            climate_zone="temperate",
            capacity={},
        )
        self._locations["default"] = default

    async def get_location(self, location_id: str) -> LocationProfile | None:
        return self._locations.get(location_id)

    async def list_locations(self) -> list[LocationProfile]:
        return list(self._locations.values())

    async def create_location(self, profile: LocationProfile) -> None:
        if profile.location_id in self._locations:
            raise ValueError(f"Location {profile.location_id} already exists")
        self._locations[profile.location_id] = profile

    async def update_location(self, location_id: str, updates: dict[str, Any]) -> None:
        if location_id not in self._locations:
            raise ValueError(f"Location {location_id} not found")
        profile = self._locations[location_id]
        for key, value in updates.items():
            if hasattr(profile, key):
                setattr(profile, key, value)

    async def delete_location(self, location_id: str) -> None:
        if location_id == "default":
            raise ValueError("Cannot delete default location")
        if location_id in self._locations:
            del self._locations[location_id]

    async def get_locations_by_crop(self, crop_type: str) -> list[LocationProfile]:
        return [
            loc
            for loc in self._locations.values()
            if crop_type in loc.metadata.get("crops", [])
        ]
