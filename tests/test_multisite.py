"""Smoke tests for pyfarm-multisite."""
from __future__ import annotations

import pytest

from pyfarm.multisite import (
    LocationProfile,
    MemorySiteRegistry,
    MultiSiteBehavior,
    SiteRegistry,
)


# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------

def test_location_profile_valid():
    loc = LocationProfile(
        name="Farm A",
        location_id="farm-a",
        coordinates=(40.7128, -74.0060),
        timezone="America/New_York",
        climate_zone="temperate",
    )
    assert loc.name == "Farm A"
    assert loc.location_id == "farm-a"


def test_location_profile_invalid_coordinates():
    with pytest.raises(ValueError, match="Invalid coordinates"):
        LocationProfile(
            name="Bad",
            location_id="bad",
            coordinates=(91.0, 0.0),
            timezone="UTC",
            climate_zone="temperate",
        )


def test_location_profile_empty_location_id():
    with pytest.raises(ValueError, match="location_id cannot be empty"):
        LocationProfile(
            name="Bad",
            location_id="",
            coordinates=(0.0, 0.0),
            timezone="UTC",
            climate_zone="temperate",
        )


# ---------------------------------------------------------------------------
# Protocol conformance
# ---------------------------------------------------------------------------

async def test_memory_registry_is_site_registry():
    reg = MemorySiteRegistry()
    assert isinstance(reg, SiteRegistry)


# ---------------------------------------------------------------------------
# MemorySiteRegistry
# ---------------------------------------------------------------------------

async def test_memory_registry_default_location():
    reg = MemorySiteRegistry()
    default = await reg.get_location("default")
    assert default is not None
    assert default.name == "default"


async def test_memory_registry_create_and_get():
    reg = MemorySiteRegistry()
    loc = LocationProfile(
        name="Farm B",
        location_id="farm-b",
        coordinates=(51.5074, -0.1278),
        timezone="Europe/London",
        climate_zone="temperate",
    )
    await reg.create_location(loc)
    retrieved = await reg.get_location("farm-b")
    assert retrieved is not None
    assert retrieved.name == "Farm B"


async def test_memory_registry_list_locations():
    reg = MemorySiteRegistry()
    locs = await reg.list_locations()
    assert len(locs) >= 1
    assert any(l.location_id == "default" for l in locs)


async def test_memory_registry_update_location():
    reg = MemorySiteRegistry()
    await reg.update_location("default", {"name": "Updated Default"})
    loc = await reg.get_location("default")
    assert loc.name == "Updated Default"


async def test_memory_registry_delete_location():
    reg = MemorySiteRegistry()
    loc = LocationProfile(
        name="Temp",
        location_id="temp-farm",
        coordinates=(0.0, 0.0),
        timezone="UTC",
        climate_zone="tropical",
    )
    await reg.create_location(loc)
    await reg.delete_location("temp-farm")
    retrieved = await reg.get_location("temp-farm")
    assert retrieved is None


async def test_memory_registry_cannot_delete_default():
    reg = MemorySiteRegistry()
    with pytest.raises(ValueError, match="Cannot delete default"):
        await reg.delete_location("default")


# ---------------------------------------------------------------------------
# MultiSiteBehavior
# ---------------------------------------------------------------------------

async def test_behavior_get_location():
    reg = MemorySiteRegistry()
    behavior = MultiSiteBehavior(reg)
    loc = await behavior.get_location("default")
    assert loc.location_id == "default"


async def test_behavior_get_location_not_found():
    reg = MemorySiteRegistry()
    behavior = MultiSiteBehavior(reg)
    with pytest.raises(ValueError, match="not found"):
        await behavior.get_location("nonexistent")


async def test_behavior_list_all_locations():
    reg = MemorySiteRegistry()
    behavior = MultiSiteBehavior(reg)
    locs = await behavior.list_all_locations()
    assert len(locs) >= 1


async def test_behavior_create_site():
    reg = MemorySiteRegistry()
    behavior = MultiSiteBehavior(reg)
    loc = await behavior.create_site(
        name="New Farm",
        location_id="new-farm",
        coordinates=(20.0, 30.0),
        timezone="Asia/Bangkok",
        climate_zone="tropical",
        capacity={"area_m2": 1000},
    )
    assert loc.name == "New Farm"
    retrieved = await reg.get_location("new-farm")
    assert retrieved is not None


async def test_behavior_assign_crop_to_location():
    reg = MemorySiteRegistry()
    behavior = MultiSiteBehavior(reg)
    await behavior.assign_crop_to_location("default", "mushroom")
    loc = await reg.get_location("default")
    assert "mushroom" in loc.metadata.get("crops", [])


async def test_behavior_get_sites_for_crop():
    reg = MemorySiteRegistry()
    behavior = MultiSiteBehavior(reg)
    await behavior.assign_crop_to_location("default", "lettuce")
    sites = await behavior.get_sites_for_crop("lettuce")
    assert any(s.location_id == "default" for s in sites)


async def test_behavior_update_location_capacity():
    reg = MemorySiteRegistry()
    behavior = MultiSiteBehavior(reg)
    await behavior.update_location_capacity("default", {"chambers": 5})
    loc = await reg.get_location("default")
    assert loc.capacity["chambers"] == 5
