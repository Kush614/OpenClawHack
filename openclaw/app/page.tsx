"use client";

import { motion } from "framer-motion";
import { ChatSection } from "./components/ChatSection";
import { DashboardSection } from "./components/DashboardSection";
import { FeatureGrid } from "./components/FeatureGrid";
import { Footer } from "./components/Footer";
import { HardwareSpecs } from "./components/HardwareSpecs";
import { Hero } from "./components/Hero";
import { Navbar } from "./components/Navbar";

export default function Home() {
  return (
    <main className="min-h-screen bg-black text-white selection:bg-white selection:text-black scroll-smooth">
      <Navbar />
      
      <Hero />
      
      {/* Structural Divider */}
      <div className="relative h-px w-full bg-gradient-to-r from-transparent via-zinc-800 to-transparent" />

      <HardwareSpecs />
      
      <FeatureGrid />

      <DashboardSection />
      
      {/* Decorative Console Divider */}
      <div className="max-w-7xl mx-auto px-8 py-12 flex justify-between items-center text-[10px] font-bold text-zinc-800 tracking-[0.8em] uppercase select-none">
        <span>--- SYSTEM_CONSOLE_LINK_ESTABLISHED ---</span>
        <span className="hidden md:block">0x00FF92 - STABLE</span>
      </div>

      <ChatSection />

      {/* High-End Bottom CTA */}
      <section className="py-48 px-8 bg-black relative overflow-hidden">
        {/* Abstract Background Element */}
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[800px] h-[300px] bg-zinc-400/5 blur-[120px] rounded-full pointer-events-none" />
        
        <div className="max-w-4xl mx-auto text-center relative z-10">
          <motion.div
             initial={{ opacity: 0, y: 20 }}
             whileInView={{ opacity: 1, y: 0 }}
             viewport={{ once: true }}
             className="space-y-12"
          >
            <h2 className="text-5xl md:text-8xl font-black tracking-tighter leading-none italic uppercase">
              Join the <span className="text-zinc-600">vanguard.</span>
            </h2>
            <p className="text-zinc-500 text-lg md:text-xl max-w-xl mx-auto font-medium">
              Hardware automation is no longer a software problem. 
              It's a reality. Secure your terminal access today.
            </p>
            
            <div className="flex flex-col sm:flex-row gap-6 justify-center max-w-lg mx-auto">
              <input 
                type="email" 
                placeholder="REGISTRATION_ID@CORE.SYS" 
                className="bg-black border border-zinc-900 px-8 py-5 rounded-full text-white font-mono text-sm focus:outline-none focus:border-white transition-all w-full"
              />
              <button className="bg-white text-black px-10 py-5 rounded-full font-black text-xs uppercase tracking-widest hover:bg-zinc-200 transition-all active:scale-95 whitespace-nowrap">
                Access Core
              </button>
            </div>
          </motion.div>
        </div>
      </section>

      <Footer />
    </main>
  );
}
