"""MultiSiteBehavior — location management operations."""
from __future__ import annotations

from typing import Any

from pyfarm.multisite.models import LocationProfile, SiteRegistry


class MultiSiteBehavior:
    """Async operations for multi-location farm management."""

    def __init__(self, registry: SiteRegistry) -> None:
        self.registry = registry

    async def get_location(self, location_id: str) -> LocationProfile:
        """Retrieve a location; raise if not found."""
        loc = await self.registry.get_location(location_id)
        if not loc:
            raise ValueError(f"Location {location_id} not found")
        return loc

    async def list_all_locations(self) -> list[LocationProfile]:
        """Retrieve all locations."""
        return await self.registry.list_locations()

    async def create_site(
        self,
        name: str,
        location_id: str,
        coordinates: tuple[float, float],
        timezone: str,
        climate_zone: str,
        capacity: dict[str, Any] | None = None,
    ) -> LocationProfile:
        """Create a new farm location."""
        profile = LocationProfile(
            name=name,
            location_id=location_id,
            coordinates=coordinates,
            timezone=timezone,
            climate_zone=climate_zone,
            capacity=capacity or {},
        )
        await self.registry.create_location(profile)
        return profile

    async def assign_crop_to_location(self, location_id: str, crop_type: str) -> None:
        """Register a crop type as viable at a location."""
        loc = await self.get_location(location_id)
        crops = loc.metadata.get("crops", [])
        if crop_type not in crops:
            crops.append(crop_type)
            await self.registry.update_location(location_id, {"metadata": {**loc.metadata, "crops": crops}})

    async def get_sites_for_crop(self, crop_type: str) -> list[LocationProfile]:
        """Find all locations capable of growing a crop type."""
        return await self.registry.get_locations_by_crop(crop_type)

    async def update_location_capacity(
        self,
        location_id: str,
        capacity_update: dict[str, Any],
    ) -> None:
        """Update location capacity settings."""
        loc = await self.get_location(location_id)
        new_capacity = {**loc.capacity, **capacity_update}
        await self.registry.update_location(location_id, {"capacity": new_capacity})
