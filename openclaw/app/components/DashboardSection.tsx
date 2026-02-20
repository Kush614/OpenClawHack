"use client";

import { motion } from "framer-motion";
import { Activity, Cpu, MousePointer2, Radio, Thermometer, Zap } from "lucide-react";
import { useEffect, useState } from "react";

export const DashboardSection = () => {
  const [data, setData] = useState({
    processorLoad: 24,
    coreTemp: 42,
    energyFlux: 8.4,
    signalLatency: 0.8
  });

  useEffect(() => {
    const interval = setInterval(() => {
      setData(prev => ({
        processorLoad: Math.max(10, Math.min(95, prev.processorLoad + (Math.random() - 0.5) * 4)),
        coreTemp: Math.max(30, Math.min(85, prev.coreTemp + (Math.random() - 0.5) * 2)),
        energyFlux: Math.max(1, Math.min(20, prev.energyFlux + (Math.random() - 0.5) * 0.5)),
        signalLatency: Math.max(0.1, Math.min(2.5, prev.signalLatency + (Math.random() - 0.5) * 0.1))
      }));
    }, 1000);

    return () => clearInterval(interval);
  }, []);

  const metrics = [
    { icon: <Cpu />, label: "Processor Load", value: `${data.processorLoad.toFixed(0)}%`, color: "text-blue-400" },
    { icon: <Thermometer />, label: "Core Temp", value: `${data.coreTemp.toFixed(1)}°C`, color: "text-orange-400" },
    { icon: <Zap />, label: "Energy Flux", value: `${data.energyFlux.toFixed(1)} kW`, color: "text-yellow-400" },
    { icon: <Radio />, label: "Signal Latency", value: `${data.signalLatency.toFixed(2)}ms`, color: "text-green-400" },
  ];

  return (
    <section className="py-24 px-6 md:px-8 bg-black">
      <div className="max-w-7xl mx-auto">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-12 items-center">
          
          {/* Left Column: Visuals */}
          <div className="lg:col-span-7 relative h-[500px] md:h-[600px] w-full bg-zinc-900/50 rounded-[3rem] border border-zinc-800 p-8 overflow-hidden group">
            <div className="absolute inset-0 bg-[radial-gradient(circle_at_50%_120%,rgba(255,255,255,0.05),transparent)]" />
            
            {/* Animated Grid Background */}
            <div className="absolute inset-0 opacity-20" style={{ 
              backgroundImage: "radial-gradient(circle, #333 1px, transparent 1px)",
              backgroundSize: "30px 30px"
            }} />

            <div className="relative z-10 h-full flex flex-col justify-between">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 bg-white rounded-xl flex items-center justify-center text-black">
                    <Activity className="w-6 h-6" />
                  </div>
                  <h3 className="text-xl font-bold tracking-tight">Active Telemetry</h3>
                </div>
                <div className="flex gap-2">
                  <div className="px-3 py-1 bg-zinc-800 rounded-md text-[10px] uppercase font-bold tracking-widest text-zinc-400 border border-zinc-700">Real-time</div>
                  <div className="px-3 py-1 bg-white rounded-md text-[10px] uppercase font-bold tracking-widest text-black">Live</div>
                </div>
              </div>

              {/* Big Animated Centerpiece */}
              <div className="flex-1 flex items-center justify-center">
                <motion.div 
                  animate={{ rotate: 360 }}
                  transition={{ duration: 20, repeat: Infinity, ease: "linear" }}
                  className="relative w-48 h-48 md:w-64 md:h-64"
                >
                  <div className="absolute inset-0 rounded-full border-4 border-dashed border-zinc-700/50" />
                  <div className="absolute inset-4 rounded-full border-2 border-white/10" />
                  <div className="absolute inset-0 flex items-center justify-center">
                    <Cpu className="w-16 h-16 text-white animate-pulse" />
                  </div>
                  
                  {/* Orbiting particles */}
                  {[0, 90, 180, 270].map((rot) => (
                    <div 
                      key={rot}
                      className="absolute top-1/2 left-1/2 w-4 h-4 bg-white rounded-full -translate-x-1/2 -translate-y-1/2"
                      style={{ transform: `rotate(${rot}deg) translateX(120px)` }}
                    />
                  ))}
                </motion.div>
              </div>

              {/* Metric Row */}
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                {metrics.map((m, i) => (
                  <div key={i} className="p-4 bg-black/40 border border-zinc-800 rounded-2xl">
                    <div className={`mb-2 ${m.color}`}>{m.icon}</div>
                    <div className="text-[10px] uppercase font-bold text-zinc-500 mb-1">{m.label}</div>
                    <div className="text-lg font-bold">{m.value}</div>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Right Column: Content */}
          <div className="lg:col-span-5 space-y-8">
            <h2 className="text-4xl md:text-6xl font-bold tracking-tight leading-tight italic">
              Unprecedented <br /> <span className="text-zinc-500">Visibility.</span>
            </h2>
            <p className="text-zinc-400 text-lg leading-relaxed font-medium">
              Monitor complex hardware arrays with granular precision. Our telemetry engine processes millions of data points every second, giving you a crystal-clear window into your machine's soul.
            </p>
            <ul className="space-y-4">
              {["Low-latency data streaming", "Automated anomaly detection", "Customizable dashboard widgets"].map((item, i) => (
                <li key={i} className="flex items-center gap-3 text-zinc-300 font-medium">
                  <div className="w-1.5 h-1.5 bg-white rounded-full" />
                  {item}
                </li>
              ))}
            </ul>
            <button className="group flex items-center gap-3 px-8 py-4 bg-zinc-900 border border-zinc-800 rounded-full font-bold hover:bg-white hover:text-black transition-all duration-300">
              Explore Dashboard
              <MousePointer2 className="w-5 h-5 group-hover:-translate-y-1 group-hover:translate-x-1 transition-transform" />
            </button>
          </div>

        </div>
      </div>
    </section>
  );
};
