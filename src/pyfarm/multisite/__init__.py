"""pyfarm-multisite — multi-location farm federation.

Provides:
  LocationProfile      — location configuration (name, coordinates, timezone, capacity)
  SiteRegistry         — @runtime_checkable async protocol for location persistence
  MemorySiteRegistry   — in-memory implementation (testing)
  MultiSiteBehavior    — async operations for location management
"""
from __future__ import annotations

from pyfarm.multisite.models import LocationProfile, SiteRegistry
from pyfarm.multisite.registry import MemorySiteRegistry
from pyfarm.multisite.behavior import MultiSiteBehavior

__all__ = ["LocationProfile", "SiteRegistry", "MemorySiteRegistry", "MultiSiteBehavior"]
__version__ = "0.1.0"
