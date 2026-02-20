"use client";

import { AnimatePresence, motion } from "framer-motion";
import { MoveRight, Zap } from "lucide-react";
import Link from "next/link";
import { useEffect, useState } from "react";

export const Navbar = () => {
  const [isVisible, setIsVisible] = useState(false);

  useEffect(() => {
    const handleScroll = () => {
      if (window.scrollY > 50) {
        setIsVisible(true);
      } else {
        setIsVisible(false);
      }
    };

    window.addEventListener("scroll", handleScroll);
    return () => window.removeEventListener("scroll", handleScroll);
  }, []);

  return (
    <AnimatePresence>
      {isVisible && (
        <motion.nav 
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          exit={{ opacity: 0, y: -20 }}
          className="fixed top-0 left-0 right-0 z-50 flex items-center justify-between px-8 py-6 backdrop-blur-md bg-black/50 border-b border-zinc-800/50"
        >
          <div className="flex items-center gap-2 group cursor-pointer">
            <div className="p-2 bg-white rounded-lg group-hover:rotate-12 transition-transform duration-300">
              <Zap className="w-5 h-5 text-black fill-black" />
            </div>
            <span className="text-xl font-bold tracking-tighter uppercase">OpenClaw</span>
          </div>

          <div className="hidden md:flex items-center gap-10">
            <Link href="#" className="text-sm font-medium text-zinc-400 hover:text-white transition-colors">Platform</Link>
            <Link href="#" className="text-sm font-medium text-zinc-400 hover:text-white transition-colors">Security</Link>
            <Link href="#" className="text-sm font-medium text-zinc-400 hover:text-white transition-colors">Documentation</Link>
            <Link href="#" className="text-sm font-medium text-zinc-400 hover:text-white transition-colors">Enterprise</Link>
          </div>

          <div>
            <button className="group flex items-center gap-2 px-6 py-2.5 bg-white text-black text-sm font-semibold rounded-full hover:bg-zinc-200 transition-all active:scale-95">
              Waitlist
              <MoveRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
            </button>
          </div>
        </motion.nav>
      )}
    </AnimatePresence>
  );
};
