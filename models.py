from dataclasses import dataclass
from typing import Optional, Dict, Any


@dataclass
class Sport:
    id: str
    name: str


@dataclass
class League:
    id: int
    name: str
    area: str
    type: str


@dataclass
class Match:
    id: int
    competition: str
    utc_date: str
    status: str
    home_team: str
    away_team: str
    score: Dict[str, Any]
    venue: Optional[str] = None
    raw: Optional[Dict[str, Any]] = None


@dataclass
class Recommendation:
    title: str
    summary: str
    value: bool = False
    details: Optional[str] = None
