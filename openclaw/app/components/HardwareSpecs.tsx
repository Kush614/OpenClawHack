"use client";

import { motion } from "framer-motion";
import { useEffect, useState } from "react";

export const HardwareSpecs = () => {
  const [latency, setLatency] = useState(0.0004);
  const [power, setPower] = useState(1.2);

  useEffect(() => {
    const interval = setInterval(() => {
      setLatency(prev => Math.max(0.0001, prev + (Math.random() - 0.5) * 0.0001));
      setPower(prev => Math.max(0.1, prev + (Math.random() - 0.5) * 0.05));
    }, 2000);
    return () => clearInterval(interval);
  }, []);

  const specs = [
    { label: "Neural core", value: "OC-X9 QUANTUM", status: "ACTIVE" },
    { label: "RESPONSE LATENCY", value: `${latency.toFixed(4)} SEC`, status: "STABLE" },
    { label: "HARDWARE MESH", value: "DECENTRALIZED", status: "SYNCED" },
    { label: "ENCRYPTION", value: "AES-QUAD-512", status: "SECURE" },
    { label: "POWER FLUX", value: `${power.toFixed(2)} GW`, status: power > 1.3 ? "SURGE" : "OPTIMAL" },
    { label: "NODE STATUS", value: "ALPHA-NODE-7", status: "LINKED" },
  ];

  return (
    <section className="py-24 px-8 bg-black">
      <div className="max-w-7xl mx-auto border-y border-zinc-900 py-16">
        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-12">
          {specs.map((spec, i) => (
            <motion.div 
              key={i}
              initial={{ opacity: 0 }}
              whileInView={{ opacity: 1 }}
              transition={{ delay: i * 0.1 }}
              className="space-y-4"
            >
              <div className="flex items-center gap-2">
                <div className="w-1.5 h-1.5 rounded-full bg-white animate-pulse" />
                <span className="text-[10px] font-bold tracking-[0.2em] text-zinc-600 uppercase">
                  {spec.label}
                </span>
              </div>
              <div className="space-y-1">
                <p className="text-sm font-bold tracking-tight">{spec.value}</p>
                <p className={`text-[9px] font-black tracking-widest ${spec.status === "SURGE" ? "text-red-500" : "text-zinc-500"}`}>{spec.status}</p>
              </div>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
};
