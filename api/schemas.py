from pydantic import BaseModel
from typing import Optional, List, Dict, Any

class TyrePredictionRequest(BaseModel):
    driver: str
    compound: str
    current_age: int
    circuit: str

class SCProbabilityRequest(BaseModel):
    current_lap: int
    min_gap_s1: float
    min_gap_s2: float
    min_gap_s3: float
    mean_tyre_age: float
    lap_fraction: float

class DriverDNAClusterRequest(BaseModel):
    brake_point_distance_m: float
    min_corner_speed_kph: float
    throttle_application_m: float
    entry_speed_kph: float

class ChatQueryRequest(BaseModel):
    query: str
    lap: int = 0
    sc_prob: float = 0.0
    leaderboard: List[Dict[str, Any]] = []
