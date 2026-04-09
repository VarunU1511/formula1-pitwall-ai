import logging
import fastf1
import pandas as pd
from typing import Optional

logger = logging.getLogger(__name__)

def setup_logging():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")

def load_session(year: int, gp: str, session_type: str = 'R') -> fastf1.core.Session:
    """
    Load a FastF1 session with caching enabled to avoid rate limits.
    
    Args:
        year (int): The championship year (e.g., 2024).
        gp (str): The Grand Prix name or round number.
        session_type (str): The session identifier ('R' for Race, 'Q' for Quali).
        
    Returns:
        fastf1.core.Session: The loaded session containing laps, telemetry, and weather.
    """
    cache_dir = './data/f1_cache'
    try:
        fastf1.Cache.enable_cache(cache_dir)
        logger.info(f"Loading session: {year} {gp} {session_type}")
        session = fastf1.get_session(year, gp, session_type)
        session.load(telemetry=True, laps=True, weather=True)
        return session
    except Exception as e:
        logger.error(f"Failed to load session {year} {gp} {session_type}: {str(e)}")
        raise

def process_laps(session: fastf1.core.Session) -> pd.DataFrame:
    """
    Process laps to filter invalid laps (in/out laps, SC laps, very slow laps).
    
    Args:
        session (fastf1.core.Session): The loaded session object.
        
    Returns:
        pd.DataFrame: A DataFrame containing only valid racing laps.
    """
    # pick_quicklaps removes laps >107% of the fastest lap (default threshold)
    valid_laps = session.laps.pick_quicklaps(threshold=1.07)
    
    # Remove in-laps and out-laps (where PitInTime or PitOutTime are not null)
    # Note: FastF1 might have them as NaT
    valid_laps = valid_laps[pd.isnull(valid_laps['PitOutTime']) & pd.isnull(valid_laps['PitInTime'])]
    
    # Filter for standard racing conditions (TrackStatus '1' typically means clear track)
    # Safety Car is '4', VSC is '6', Yellow is '2'
    valid_laps = valid_laps.pick_track_status('1')
    
    return valid_laps

def engineer_features(laps_df: pd.DataFrame) -> pd.DataFrame:
    """
    Engineer features needed for ML models (e.g., LapDelta, TyreAge).
    
    Args:
        laps_df (pd.DataFrame): Valid laps subset.
        
    Returns:
        pd.DataFrame: Laps with engineered features added.
    """
    df = laps_df.copy()
    
    if 'LapTime' in df.columns:
        # Convert LapTime to total seconds to make math easier
        df['LapTimeSeconds'] = df['LapTime'].dt.total_seconds()
        
    if 'LapTimeSeconds' in df.columns and 'Driver' in df.columns and 'Stint' in df.columns:
        # Identify the fastest lap within each stint for each driver to calculate the LapDelta
        df['StintFastestLap'] = df.groupby(['Driver', 'Stint'])['LapTimeSeconds'].transform('min')
        df['LapDelta'] = df['LapTimeSeconds'] - df['StintFastestLap']
        
    return df
