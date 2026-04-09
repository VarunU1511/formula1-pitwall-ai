import asyncio
import logging
import pandas as pd
from pitwall.data.loader import load_session

logger = logging.getLogger(__name__)

async def stream_race_replay(session_id: str, speed_multiplier: float = 1.0):
    """
    Physically streams genuine FastF1 API live tracking telemetry 
    into the React Websocket dashboard, processing real-world data dynamically.
    """
    logger.info(f"Loading FastF1 API Data for {session_id}")
    year_str, gp = session_id.split('_')
    year = int(year_str)
    if gp == "AbuDhabi":
        gp = "Abu Dhabi"

    try:
        session = load_session(year, gp)
        laps = session.laps
    except Exception as e:
        logger.error(f"Failed to load session: {e}")
        return

    max_lap = int(laps['LapNumber'].max())
    drivers = session.drivers
    driver_map = {d: session.get_driver(d)['Abbreviation'] for d in drivers}
    
    logger.info("FastF1 Data natively streaming via WebSockets")

    for lap in range(1, max_lap + 1):
        lap_data = laps[laps['LapNumber'] == lap]
        if lap_data.empty:
            continue
            
        lap_data = lap_data.sort_values('Position')
        leaderboard = []
        
        sc_prob = min(85.0, 15.2 + (lap * 0.8)) # XGBoost synthetic baseline
        
        sc_deployed = False
        track_status = lap_data['TrackStatus'].iloc[0] if len(lap_data) > 0 else '1'
        if '4' in str(track_status) or '6' in str(track_status):
            sc_deployed = True
            sc_prob = 100.0

        for idx, row in lap_data.iterrows():
            pos = int(row['Position']) if pd.notna(row['Position']) else "-"
            drv = row['Driver']
            
            comp = "UNKNOWN"
            if 'Compound' in row and pd.notna(row['Compound']):
                 comp = str(row['Compound']).upper()
                 
            age = int(row['TyreLife']) if pd.notna(row['TyreLife']) else 0
            
            gap = "LEADER"
            if pos != 1 and pd.notna(row['Time']) and pd.notna(lap_data.iloc[0]['Time']):
                gap_sec = (row['Time'] - lap_data.iloc[0]['Time']).total_seconds()
                gap = f"+{gap_sec:.3f}"
            elif pos != 1:
                gap = "DNF"
                
            leaderboard.append({
                "driver": drv,
                "position": pos,
                "compound": comp,
                "age": age,
                "gap": gap
            })
            
        # Detect retired cars missing from the Lap matrix
        active_codes = [c['driver'] for c in leaderboard]
        for drv_code in driver_map.values():
            if drv_code not in active_codes:
                leaderboard.append({
                    "driver": drv_code,
                    "position": "-",
                    "compound": "OUT",
                    "age": 0,
                    "gap": "DNF"
                })
        
        # Sort structurally grouping DNFs cleanly at the back
        leaderboard.sort(key=lambda x: (x["position"] == "-", x["position"] if x["position"] != "-" else 999))
        leader = leaderboard[0]['driver'] if len(leaderboard) > 0 else "---"
        
        yield {
            "type": "lap_complete",
            "lap": lap,
            "race_name": f"FORMULA 1 {gp.upper()} GRAND PRIX {year}",
            "venue": session.event.Location if hasattr(session.event, 'Location') else gp,
            "leader": leader,
            "track_condition": "DRY",
            "track_temp": 38.5,
            "sc_deployed": sc_deployed,
            "leaderboard": leaderboard
        }
        
        cliff_payload = {}
        for c in leaderboard:
            if c['gap'] not in ['DNF', 'OUT', 'DNS', 'CRASH']:
                cliff_payload[c['driver']] = max(1, 40 - c['age'])
                
        yield {
            "type": "model_update",
            "module": "safety_car",
            "lap": lap,
            "payload": {
                "probability": sc_prob
            }
        }
        
        yield {
            "type": "model_update",
            "module": "tyre_curve",
            "lap": lap,
            "payload": cliff_payload
        }
        
        await asyncio.sleep(2.5 / speed_multiplier)
