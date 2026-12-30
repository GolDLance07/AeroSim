
"""Data models for LiDAR perception results."""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class SectorResult:
    """Nearest valid obstacle reading in one direction."""

    nearest_distance_m: Optional[float] = None
    valid_returns: int = 0
    obstacle_detected: bool = False
    critical: bool = False


@dataclass
class ScanResult:
    """Complete result produced from one LiDAR scan."""

    nearest_obstacle_m: Optional[float] = None
    nearest_angle_deg: Optional[float] = None

    obstacle_detected: bool = False
    critical: bool = False

    scan_valid: bool = False
    scan_age_seconds: Optional[float] = None

    valid_returns: int = 0
    total_returns: int = 0

    sectors: dict[str, SectorResult] = field(default_factory=dict)
