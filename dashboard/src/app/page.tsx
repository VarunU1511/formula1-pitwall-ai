"use client";

import { useRaceStream } from "../hooks/useRaceStream";
import { useState, useRef, useEffect } from "react";

export default function PitWallDashboard() {
  const { raceState, isConnected } = useRaceStream("2021_AbuDhabi", 0.5);
  const [chatPrompt, setChatPrompt] = useState("");
  const [chatLog, setChatLog] = useState<{ role: string, text: string }[]>([
    { role: "AI Strategist", text: "PitWall data streams mapped. Tracking Yas Marina all 20 active cars. Awaiting telemetry requests." }
  ]);
  const chatEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [chatLog]);

  const handleAskStrategy = async (prompt: string) => {
    setChatLog([...chatLog, { role: "You", text: prompt }]);
    try {
      const res = await fetch("http://localhost:8000/api/chat/query", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          query: prompt,
          lap: raceState?.lap || 0,
          sc_prob: raceState?.sc_probability || 0,
          leaderboard: raceState?.leaderboard || []
        })
      });
      const data = await res.json();
      setChatLog(prev => [...prev, { role: "AI Strategist", text: data.response }]);
    } catch (e) {
      setChatLog(prev => [...prev, { role: "AI Strategist", text: "ERROR: Secure LangChain API link offline." }]);
    }
  };

  const getTyreColor = (compound: string) => {
    if (compound === "SOFT") return "bg-red-600 text-white";
    if (compound === "MEDIUM") return "bg-yellow-500 text-black";
    if (compound === "HARD") return "bg-white text-black";
    if (compound === "OUT") return "bg-gray-800 text-gray-500 border border-gray-600";
    return "bg-green-500 text-black";
  }

  const getDriverBg = (gap: string) => {
    if (gap === "CRASH") return "bg-red-900/30 border border-red-900";
    if (gap === "DNF" || gap === "DNS") return "bg-[#050505] opacity-60";
    return "bg-[#111] hover:bg-[#151515] hover:border-[#E10600] border border-transparent";
  }

  return (
    <div className="h-screen bg-[#000000] text-gray-200 font-sans flex flex-col p-4 md:p-6 overflow-hidden">

      {/* Header Panel */}
      <div className="flex justify-between items-center bg-[#0a0a0a] p-4 border-l-[6px] border-[#E10600] rounded mb-6 shrink-0">
        <div>
          <h1 className="text-3xl font-black tracking-tighter text-[#E10600]">PIT<span className="text-white">WALL</span><span className="text-gray-600 px-2 font-normal">|</span><span className="text-xl">TELEMETRY</span></h1>
          <div className="flex items-center mt-1">
            <p className="text-xs text-gray-400 font-bold uppercase tracking-widest">{raceState?.race_name || "INITIALIZING..."}</p>
            <span className="mx-2 text-gray-700">•</span>
            <p className="text-xs text-gray-500 font-mono tracking-wider">{raceState?.venue || "---"}</p>
          </div>
        </div>
        <div className="flex flex-col items-end">
          <div className="flex items-center space-x-3 bg-black px-4 py-2 border border-gray-800 rounded">
            <div className={`w-2.5 h-2.5 rounded-full ${isConnected ? 'bg-green-500 animate-pulse shadow-[0_0_8px_#22c55e]' : 'bg-red-600'}`}></div>
            <span className="text-[10px] font-bold tracking-widest text-gray-400">{isConnected ? "DATA LINK LIVE" : "DATA LINK OFFLINE"}</span>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-12 gap-6 flex-1 min-h-0">

        {/* Core Race Operations Module */}
        <div className="col-span-12 lg:col-span-3 flex flex-col gap-6">
          {raceState?.sc_deployed && (
            <div className="bg-yellow-500 animate-pulse text-black font-black text-center py-4 rounded shadow-[0_0_20px_#eab308] border-2 border-yellow-300">
              <h1 className="text-3xl tracking-tighter uppercase">SAFETY CAR DEPLOYED</h1>
            </div>
          )}
          <div className="bg-[#0a0a0a] border-t-2 border-[#222222] p-5">
            <h2 className="text-white text-[10px] font-black tracking-[0.2em] mb-4 opacity-50">ENVIRONMENTALS</h2>
            <div className="grid grid-cols-2 gap-2">
              <div className="bg-[#111111] p-3 border border-gray-900 flex flex-col items-center">
                <span className="text-[9px] text-gray-500 uppercase tracking-widest">Lap</span>
                <span className="text-3xl font-mono text-white">{raceState?.lap || 0}<span className="text-sm text-gray-600">/58</span></span>
              </div>
              <div className="bg-[#111111] p-3 border border-gray-900 flex flex-col items-center">
                <span className="text-[9px] text-gray-500 uppercase tracking-widest">Track Temp</span>
                <span className="text-3xl font-mono text-orange-500">{raceState?.track_temp?.toFixed(1) || 0}°</span>
              </div>
            </div>
          </div>

          <div className="bg-[#0a0a0a] border-t-2 border-[#222222] p-5 flex flex-col justify-center min-h-[160px] relative">
            <h2 className="absolute top-5 left-5 text-white text-[10px] font-black tracking-[0.2em] mb-4 opacity-50">XGBOOST SC PREDICTOR</h2>
            <div className="flex items-center justify-center pt-8">
              <div className="text-center relative">
                <div className={`text-7xl font-black tabular-nums tracking-tighter ${raceState?.sc_probability === 100 ? 'text-yellow-500 animate-pulse' : 'text-white'}`}>
                  {Math.round(raceState?.sc_probability || 0)}
                </div>
                <span className="absolute -right-4 top-2 text-gray-600 text-xl font-bold">%</span>
                <p className="text-[9px] text-gray-500 mt-2 uppercase tracking-widest leading-loose">Deployment Probability<br />(Rolling Window)</p>
              </div>
            </div>
          </div>

          {/* TRACK LAYOUT */}
          <div className="bg-[#0a0a0a] border-t-2 border-[#222222] p-5 relative min-h-[220px] flex items-center justify-center overflow-hidden flex-1">
            <h2 className="absolute top-5 left-5 text-white text-[10px] font-black tracking-[0.2em] opacity-50 z-10">CIRCUIT TOPOLOGY</h2>
            <div className="absolute inset-x-4 inset-y-8 flex items-center justify-center">
              <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 600" className="w-full h-full opacity-60 drop-shadow-[0_0_20px_rgba(225,6,0,0.4)]">
                <path d="M150 150 L200 120 L280 130 C300 130 320 150 340 180 C360 210 350 250 400 280 C440 300 480 290 520 270 L580 200 C600 180 640 160 680 180 C700 190 700 220 680 250 L640 320 C620 350 580 380 500 420 L450 450 C400 470 340 480 280 470 L200 420 C180 400 150 350 140 280 C130 220 120 180 150 150 Z"
                  fill="none" stroke="#E10600" strokeWidth="8" strokeLinecap="round" strokeLinejoin="round" />
                <polygon points="150,135 165,150 150,165" fill="white" />
                <text x="125" y="155" fontSize="26" fill="white" textAnchor="middle" fontWeight="bold">S/F</text>
              </svg>
            </div>
          </div>
        </div>

        {/* Live Leaderboard Matrix (Scrollable) */}
        <div className="col-span-12 lg:col-span-5 bg-[#0a0a0a] border-t-2 border-[#222222] p-5 flex flex-col h-full overflow-hidden">
          <div className="flex justify-between items-center mb-2 shrink-0">
            <h2 className="text-white text-[10px] font-black tracking-[0.2em] opacity-50">GPR TYRE DEGRADATION & LIVE GRID (20 CARS)</h2>
          </div>

          <div className="flex text-[9px] text-gray-500 uppercase tracking-widest font-bold border-b border-gray-800 pb-2 mb-2 shrink-0 pr-2">
            <span className="w-8 text-center">POS</span>
            <span className="w-14">NAME</span>
            <span className="w-20">TYRE</span>
            <span className="w-14 text-center">AGE</span>
            <span className="w-24 text-right">GAP</span>
            <span className="flex-1 text-right">GPR LIMIT</span>
          </div>

          <div className="flex-1 overflow-y-auto pr-2 space-y-1 pb-4 custom-scrollbar">
            {raceState?.leaderboard.map((car, index) => (
              <div key={car.driver} className={`flex flex-row items-center py-2.5 px-1 rounded transition ${getDriverBg(car.gap)}`}>
                <span className={`w-8 text-center text-xs font-bold ${car.position === '-' ? 'text-gray-700' : 'text-gray-400'}`}>{car.position}</span>
                <span className={`w-14 text-lg font-black tracking-tighter ${car.gap === 'CRASH' || car.gap === 'DNF' ? 'text-red-600' : 'text-white'}`}>{car.driver}</span>
                <span className="w-20">
                  <span className={`text-[9px] font-black uppercase px-2 py-0.5 rounded-sm tracking-widest ${getTyreColor(car.compound)}`}>
                    {car.compound}
                  </span>
                </span>
                <span className="w-14 text-center text-xs font-mono text-gray-300">{car.age > 0 ? car.age : '--'}</span>
                <span className="w-24 text-right text-xs font-mono font-bold text-gray-200">
                  {car.gap === 'CRASH' || car.gap === 'DNF' || car.gap === 'DNS' ? <span className="text-red-500 tracking-widest">{car.gap}</span> : car.gap}
                </span>
                <span className="flex-1 text-right flex items-center justify-end gap-2 pl-2">
                  {car.gap !== 'CRASH' && car.gap !== 'DNF' && car.gap !== 'DNS' ? (
                    <>
                      <div className="flex-1 h-1 bg-gray-900 rounded overflow-hidden max-w-[60px]">
                        <div className="bg-red-600 h-full" style={{ width: `${Math.min(((raceState?.cliff_laps?.[car.driver] || 45) / 58) * 100, 100)}%` }}></div>
                      </div>
                      <span className="text-sm font-black text-[#E10600] tabular-nums w-4">{raceState?.cliff_laps?.[car.driver] || "-"}</span>
                    </>
                  ) : <span className="text-gray-700 text-sm font-black">---</span>}
                </span>
              </div>
            ))}
          </div>
        </div>

        {/* Dynamic RAG Chat Engine */}
        <div className="col-span-12 lg:col-span-4 bg-[#0a0a0a] border-t-2 border-[#222222] p-5 flex flex-col h-full overflow-hidden">
          <div className="flex justify-between items-center mb-4 shrink-0">
            <h2 className="text-white text-[10px] font-black tracking-[0.2em] opacity-50">LLM STRATEGY COMMAND (DYNAMIC)</h2>
          </div>

          <div className="bg-[#111111] border border-gray-800 flex-1 p-4 overflow-y-auto space-y-4 shadow-inner relative rounded custom-scrollbar mb-4">
            <div className="absolute top-0 right-0 p-2 opacity-20">
              <span className="font-mono text-[9px]">Llama-3.1 API</span>
            </div>
            {chatLog.map((chat, idx) => (
              <div key={idx} className={`w-full flex ${chat.role === 'You' ? 'justify-end' : 'justify-start'}`}>
                <div className={`p-3 max-w-[85%] text-xs rounded shadow-lg ${chat.role === 'You' ? 'bg-[#222] text-gray-300' : 'bg-[#1a0a0a] border border-[#E10600]/30 text-gray-100 font-mono shadow-[0_0_10px_rgba(225,6,0,0.05)]'}`}>
                  <span className={`block text-[9px] font-bold tracking-widest mb-1 uppercase ${chat.role === 'You' ? 'text-gray-500' : 'text-[#E10600]'}`}>{chat.role}</span>
                  {chat.text}
                </div>
              </div>
            ))}
            <div ref={chatEndRef} />
          </div>

          {/* Input Engine */}
          <div className="flex flex-col gap-3 shrink-0">
            <div className="flex gap-2">
              <input
                type="text"
                value={chatPrompt}
                onChange={(e) => setChatPrompt(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === 'Enter' && chatPrompt) {
                    handleAskStrategy(chatPrompt);
                    setChatPrompt("");
                  }
                }}
                placeholder="Define telemetry query parameters..."
                className="flex-1 bg-[#111111] text-white text-[11px] font-mono tracking-widest px-4 py-3 border border-gray-800 rounded outline-none focus:border-[#E10600] transition"
              />
              <button
                onClick={() => {
                  if (chatPrompt) {
                    handleAskStrategy(chatPrompt);
                    setChatPrompt("");
                  }
                }}
                className="bg-[#E10600] text-white px-5 font-bold text-[10px] tracking-widest uppercase rounded hover:bg-red-700 transition"
              >
                Send
              </button>
            </div>

            <div className="flex flex-wrap gap-2">
              {[
                "How is Verstappen's pace?",
                "Hamilton Tyre Degradation",
                "SC Target Probability?",
              ].map(pill => (
                <button
                  key={pill}
                  onClick={() => handleAskStrategy(pill)}
                  className="bg-[#111] hover:bg-[#222] border border-gray-800 hover:border-gray-500 rounded text-gray-400 hover:text-white text-[9px] font-black tracking-wider uppercase px-3 py-1.5 transition-all outline-none"
                >
                  {pill}
                </button>
              ))}
            </div>
          </div>
        </div>

      </div>

    </div>
  );
}
