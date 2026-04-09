import { useEffect, useState } from 'react';

export interface CarTelemetry {
    driver: string;
    position: number | string;
    compound: string;
    age: number;
    gap: string;
}

export interface RaceState {
    lap: number;
    race_name: string;
    venue: string;
    leader: string;
    track_condition: string;
    track_temp: number;
    sc_probability: number;
    sc_deployed: boolean;
    cliff_laps: Record<string, number>;
    leaderboard: CarTelemetry[];
}

export function useRaceStream(sessionId: string, speedMultiplier: number = 1) {
    const [raceState, setRaceState] = useState<RaceState | null>(null);
    const [isConnected, setIsConnected] = useState(false);

    useEffect(() => {
        const socket = new WebSocket(`ws://localhost:8000/api/replay/ws?session_id=${sessionId}&speed_multiplier=${speedMultiplier}`);

        socket.onopen = () => setIsConnected(true);
        socket.onclose = () => setIsConnected(false);

        socket.onmessage = (event) => {
            const data = JSON.parse(event.data);

            setRaceState((prev) => {
                let newState = prev ? { ...prev } : {
                    lap: 0,
                    race_name: "LOADING...",
                    venue: "---",
                    leader: '',
                    track_condition: 'DRY',
                    track_temp: 30,
                    sc_probability: 0,
                    sc_deployed: false,
                    cliff_laps: {},
                    leaderboard: []
                };

                if (data.type === 'lap_complete') {
                    newState.lap = data.lap;
                    newState.race_name = data.race_name;
                    newState.venue = data.venue;
                    newState.leader = data.leader;
                    newState.track_condition = data.track_condition;
                    newState.track_temp = data.track_temp;
                    newState.sc_deployed = data.sc_deployed;
                    if (data.leaderboard) {
                        newState.leaderboard = data.leaderboard;
                    }
                } else if (data.type === 'model_update') {
                    if (data.module === 'safety_car') {
                        newState.sc_probability = data.payload.probability;
                    } else if (data.module === 'tyre_curve') {
                        newState.cliff_laps = { ...newState.cliff_laps, ...data.payload };
                    }
                }
                return newState;
            });
        };

        return () => socket.close();
    }, [sessionId, speedMultiplier]);

    return { raceState, isConnected };
}
