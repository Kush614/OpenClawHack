"use client";

import { AnimatePresence, motion } from "framer-motion";
import { Cpu, Network, ShieldAlert, Terminal as TerminalIcon } from "lucide-react";
import React, { useEffect, useRef, useState } from "react";

const INITIAL_MESSAGES = [
  { role: "system", content: "Initializing OpenClaw Neural Core v4.2.0..." },
  { role: "system", content: "Local mesh synchronization: SUCCESS" },
  { role: "bot", content: "Console active. Awaiting hardware instruction." },
];

export const ChatSection = () => {
  const [messages, setMessages] = useState(INITIAL_MESSAGES);
  const [input, setInput] = useState("");
  const [status, setStatus] = useState({ cpu: 98, security: 5, latency: 0.4 });
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages]);

  useEffect(() => {
    const interval = setInterval(() => {
      setStatus(prev => ({
        cpu: Math.max(85, Math.min(100, prev.cpu + (Math.random() - 0.5) * 2)),
        security: prev.security, // Keep security stable
        latency: Math.max(0.2, Math.min(1.2, prev.latency + (Math.random() - 0.5) * 0.1))
      }));
    }, 1500);
    return () => clearInterval(interval);
  }, []);

  const handleSend = (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim()) return;

    setMessages(prev => [...prev, { role: "user", content: input.toUpperCase() }]);
    const currentInput = input;
    setInput("");

    setTimeout(() => {
      setMessages(prev => [...prev, { 
        role: "bot", 
        content: `EXECUTION_SUCCESS: "${currentInput.toUpperCase()}" | LATENCY: ${status.latency.toFixed(2)}ms | NODE: ALPHA-9` 
      }]);
    }, 800);
  };

  return (
    <section className="py-32 px-6 md:px-8 bg-black">
      <div className="max-w-6xl mx-auto border border-zinc-900 rounded-[2rem] overflow-hidden bg-black shadow-2xl shadow-zinc-900/20">
        <div className="grid grid-cols-1 lg:grid-cols-12">
          
          {/* Hardware Status Sidebar */}
          <div className="lg:col-span-4 bg-zinc-950 p-8 border-r border-zinc-900 space-y-8">
            <div className="space-y-2">
              <h3 className="text-xs font-bold uppercase tracking-widest text-zinc-500">System Command</h3>
              <p className="text-xl font-bold italic">Neural Console</p>
            </div>

            <div className="space-y-4">
              {[
                { icon: <Cpu className="w-4 h-4" />, label: "CPU CORE", value: `${status.cpu.toFixed(1)}% Stable`, color: status.cpu < 90 ? "text-yellow-500" : "text-green-500" },
                { icon: <ShieldAlert className="w-4 h-4" />, label: "SECURITY", value: `Level ${status.security}`, color: "text-white" },
                { icon: <Network className="w-4 h-4" />, label: "LATENCY", value: `${status.latency.toFixed(2)}ms`, color: status.latency > 0.8 ? "text-yellow-500" : "text-green-500" }
              ].map((item, i) => (
                <div key={i} className="flex items-center justify-between p-4 bg-zinc-900 rounded-xl">
                  <div className="flex items-center gap-3 text-zinc-400">
                    {item.icon}
                    <span className="text-[10px] font-bold uppercase tracking-tighter">{item.label}</span>
                  </div>
                  <span className={`text-[10px] font-bold ${item.color}`}>{item.value}</span>
                </div>
              ))}
            </div>

            <div className="pt-8 border-t border-zinc-900">
              <div className="p-4 bg-zinc-900/50 rounded-xl border border-zinc-800/50">
                <p className="text-[10px] text-zinc-500 font-medium leading-relaxed uppercase">
                  OpenClaw command protocols are encrypted. All hardware operations are logged to the decentralized ledger.
                </p>
              </div>
            </div>
          </div>

          {/* Console Area */}
          <div className="lg:col-span-8 flex flex-col h-[600px] bg-black">
            <div 
              ref={scrollRef}
              className="flex-1 overflow-y-auto p-8 space-y-4 font-mono"
            >
              <AnimatePresence>
                {messages.map((msg, i) => (
                  <motion.div
                    key={i}
                    initial={{ opacity: 0, x: -5 }}
                    animate={{ opacity: 1, x: 0 }}
                    className="flex items-start gap-4"
                  >
                    <span className={`text-[10px] font-bold mt-1 ${
                      msg.role === 'user' ? 'text-white' : 
                      msg.role === 'system' ? 'text-zinc-600' : 'text-zinc-400'
                    }`}>
                      {msg.role === 'user' ? '[USR]' : 
                       msg.role === 'system' ? '[SYS]' : '[BOT]'}
                    </span>
                    <p className={`text-sm tracking-tight ${
                      msg.role === 'user' ? 'text-white font-bold' : 
                      msg.role === 'system' ? 'text-zinc-600' : 'text-zinc-300'
                    }`}>
                      {msg.content}
                    </p>
                  </motion.div>
                ))}
              </AnimatePresence>
            </div>

            <form onSubmit={handleSend} className="p-6 bg-zinc-950 border-t border-zinc-900">
              <div className="relative flex items-center gap-4">
                <TerminalIcon className="absolute left-6 w-4 h-4 text-zinc-600" />
                <input
                  type="text"
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  placeholder="ENTER COMMAND..."
                  className="w-full bg-black border border-zinc-800 rounded-lg py-4 pl-14 pr-20 text-white font-mono text-sm focus:outline-none focus:border-zinc-500 uppercase"
                />
                <button 
                  type="submit"
                  className="absolute right-3 px-6 py-2 bg-zinc-800 text-white text-[10px] font-bold uppercase rounded hover:bg-white hover:text-black transition-all"
                >
                  Exec
                </button>
              </div>
            </form>
          </div>

        </div>
      </div>
    </section>
  );
};
