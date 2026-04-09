import pandas as pd
from typing import str

def serialize_lap_to_text(lap_row: pd.Series, driver: str) -> str:
    """
    Parses complex numerical telemetry rows directly into natural language 
    English sentences specifically optimized for LLM semantic embedding.
    """
    tyre = lap_row.get('Compound', 'UNKNOWN')
    age = lap_row.get('TyreLife', 0)
    pos = lap_row.get('Position', 0)
    lap_num = lap_row.get('LapNumber', 0)
    
    # Textual density optimized for HuggingFace MiniLM
    descriptor = (
        f"Lap {lap_num}. Driver {driver} on {tyre} compound, tyre age {age} laps. "
        f"Current track position P{pos}."
    )
    return descriptor
