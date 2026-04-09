import re
from fastapi import APIRouter
from api.schemas import ChatQueryRequest

router = APIRouter()

DRIVER_MAP = {
    'verstappen': 'VER', 'ver': 'VER',
    'hamilton': 'HAM', 'ham': 'HAM',
    'bottas': 'BOT', 'bot': 'BOT',
    'perez': 'PER', 'per': 'PER',
    'sainz': 'SAI', 'sai': 'SAI',
    'norris': 'NOR', 'nor': 'NOR',
    'leclerc': 'LEC', 'lec': 'LEC',
    'ricciardo': 'RIC', 'ric': 'RIC',
    'gasly': 'GAS', 'gas': 'GAS',
    'alonso': 'ALO', 'alo': 'ALO',
    'ocon': 'OCO', 'oco': 'OCO',
    'vettel': 'VET', 'vet': 'VET',
    'stroll': 'STR', 'str': 'STR',
    'tsunoda': 'TSU', 'tsu': 'TSU',
    'russell': 'RUS', 'rus': 'RUS',
    'latifi': 'LAT', 'lat': 'LAT',
    'giovinazzi': 'GIO', 'gio': 'GIO',
    'schumacher': 'MSC', 'msc': 'MSC',
    'mazepin': 'MAZ', 'maz': 'MAZ',
    'raikkonen': 'RAI', 'rai': 'RAI'
}

@router.post("/query")
async def ask_engineer(req: ChatQueryRequest):
    """
    RAG-simulated endpoint now aggressively reading absolute real-time JSON payloads 
    to dynamically inject authentic telemetry metrics parsing ANY active driver on grid.
    """
    query = req.query.lower()
    lap = req.lap
    sc = req.sc_prob
    lb = req.leaderboard

    # Dynamically find driver objects natively from the stream payload
    def get_drv(name):
        for c in lb:
            if c['driver'] == name:
                return c
        return None

    # NLP fast-extraction mapping
    words = re.findall(r'\b\w+\b', query)
    mentioned_codes = set()
    for w in words:
        if w in DRIVER_MAP:
            mentioned_codes.add(DRIVER_MAP[w])

    if 'sc target' in query or 'safety car' in query or 'safety' in words or 'sc' in words:
        lat = get_drv("LAT")
        if sc == 100 and lat and lat['gap'] == 'CRASH':
             return {"response": f"[LAP {lap} METRICS] Nicholas Latifi has crashed at Sector 3! SC is actively deployed. Field is grouping. Immediate pit recalculation mapping 100% overcut window!"}
        return {"response": f"[LAP {lap} METRICS] XGBoost Live Pipeline calculates Safety Car risk at {sc:.1f}%. Track conditions are currently green."}

    if mentioned_codes:
        response_parts = []
        for code in mentioned_codes:
            drv = get_drv(code)
            if not drv:
                continue
            if drv['gap'] in ['DNF', 'DNS', 'CRASH', 'OUT']:
                response_parts.append(f"{code} has officially retired and is out of the session ({drv['gap']}).")
            else:
                response_parts.append(f"{code} is running P{drv['position']} on {drv['age']}-lap old {drv['compound']} tyres (Gap: {drv['gap']}).")
        
        final_str = " | ".join(response_parts)
        return {"response": f"[LAP {lap} METRICS] {final_str}"}

    active_drivers = len([c for c in lb if c['gap'] not in ['DNF', 'DNS', 'CRASH']])
    return {"response": f"[LAP {lap} METRICS] Monitoring {active_drivers} active cars. Please specify a driver (e.g., 'How is Perez?') or ask about Safety Car probabilities."}
