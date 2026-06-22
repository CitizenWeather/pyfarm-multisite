"""Models for multi-site farm management."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol, runtime_checkable


@dataclass
class LocationProfile:
    """Single farm location configuration."""

    name: str
    location_id: str
    coordinates: tuple[float, float]
    timezone: str
    climate_zone: str
    capacity: dict[str, Any] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.location_id:
            raise ValueError("location_id cannot be empty")
        lat, lon = self.coordinates
        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            raise ValueError(f"Invalid coordinates: ({lat}, {lon})")
        if not self.timezone:
            raise ValueError("timezone cannot be empty")


@runtime_checkable
class SiteRegistry(Protocol):
    """Async protocol for location persistence and retrieval."""

    async def get_location(self, location_id: str) -> LocationProfile | None:
        """Retrieve a single location by ID."""
        ...

    async def list_locations(self) -> list[LocationProfile]:
        """List all locations."""
        ...

    async def create_location(self, profile: LocationProfile) -> None:
        """Create a new location."""
        ...

    async def update_location(self, location_id: str, updates: dict[str, Any]) -> None:
        """Update location fields."""
        ...

    async def delete_location(self, location_id: str) -> None:
        """Delete a location."""
        ...

    async def get_locations_by_crop(self, crop_type: str) -> list[LocationProfile]:
        """Query locations capable of growing a crop type."""
        ...
