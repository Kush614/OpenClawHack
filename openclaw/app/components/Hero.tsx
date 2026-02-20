"use client";

import { AnimatePresence, motion, useScroll, useTransform } from "framer-motion";
import { ChevronDown, Volume2, VolumeX } from "lucide-react";
import { useRef, useState } from "react";

export const Hero = () => {
  const containerRef = useRef<HTMLDivElement>(null);
  const videoRef = useRef<HTMLVideoElement>(null);
  const [isMuted, setIsMuted] = useState(true);
  const [hasInteracted, setHasInteracted] = useState(false);

  const { scrollYProgress } = useScroll({
    target: containerRef,
    offset: ["start start", "end start"],
  });

  // Start at 1.1 scale (full screen) and go to 0.8 (contained)
  const videoScale = useTransform(scrollYProgress, [0, 0.5], [1, 0.85]);
  const videoRadius = useTransform(scrollYProgress, [0, 0.2], [0, 48]);
  const videoPadding = useTransform(scrollYProgress, [0, 0.2], [0, 48]);
  const containerOpacity = useTransform(scrollYProgress, [0, 0.8], [1, 0]);
  
  // Title content fades IN as you scroll start, then OUT as you scroll deep
  const textOpacity = useTransform(scrollYProgress, [0, 0.1, 0.4, 0.6], [0, 1, 1, 0]);
  const textY = useTransform(scrollYProgress, [0, 0.4], [50, -50]);

  const toggleMute = () => {
    if (videoRef.current) {
      videoRef.current.muted = !videoRef.current.muted;
      setIsMuted(videoRef.current.muted);
      setHasInteracted(true);
    }
  };

  return (
    <section ref={containerRef} className="relative h-[200vh] w-full bg-black">
      <div className="sticky top-0 h-screen w-full flex flex-col items-center justify-center overflow-hidden">
        
        {/* Full Screen Video Wrapper */}
        <motion.div 
          style={{ padding: videoPadding, opacity: containerOpacity }}
          className="absolute inset-0 z-0 flex items-center justify-center"
        >
          <motion.div 
            style={{ 
              scale: videoScale, 
              borderRadius: videoRadius 
            }}
            className="relative w-full h-full overflow-hidden border border-zinc-900/50 shadow-2xl transition-all duration-700 ease-out"
          >
            <video
              ref={videoRef}
              autoPlay
              loop
              muted={isMuted}
              playsInline
              className="w-full h-full object-cover grayscale-[0.1] contrast-[1.05]"
            >
              <source src="/openclaw_ad.mp4" type="video/mp4" />
            </video>

            {/* Audio Overlay (mockup style) */}
            <AnimatePresence>
              {isMuted && (
                <motion.div 
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  exit={{ opacity: 0 }}
                  className="absolute inset-0 z-30 flex items-center justify-center bg-black/40 backdrop-blur-[1px]"
                >
                  <button 
                    onClick={toggleMute}
                    className="group flex flex-col items-center gap-6"
                  >
                    <div className="p-8 bg-white text-black rounded-full shadow-[0_0_50px_rgba(255,255,255,0.3)] group-hover:scale-110 transition-transform animate-pulse">
                      <VolumeX className="w-10 h-10" />
                    </div>
                    <div className="space-y-4 text-center px-6">
                      <h2 className="text-white text-4xl md:text-6xl font-black italic uppercase tracking-tighter">CLICK TO UNMUTE EXPERIENCE</h2>
                      <p className="text-zinc-400 text-xs font-bold tracking-[0.6em] uppercase">Audio synchronized for full immersion</p>
                    </div>
                  </button>
                </motion.div>
              )}
            </AnimatePresence>

            {/* Hud elements (only visible when unmuted or scrolled) */}
            <motion.div 
              style={{ opacity: useTransform(scrollYProgress, [0.1, 0.2], [0, 1]) }}
              className="absolute inset-0 pointer-events-none z-10"
            >
              <div className="absolute top-12 left-12 border-l border-t border-white/10 w-24 h-24" />
              <div className="absolute top-12 right-12 border-r border-t border-white/10 w-24 h-24" />
              <div className="absolute bottom-12 left-12 border-l border-b border-white/10 w-24 h-24" />
              <div className="absolute bottom-12 right-12 border-r border-b border-white/10 w-24 h-24" />
            </motion.div>

            {/* Subtle Sound Toggle (bottom right) */}
            {!isMuted && (
              <button 
                onClick={toggleMute}
                className="absolute bottom-12 right-12 z-40 p-5 bg-black/50 backdrop-blur-3xl border border-white/10 rounded-full text-white hover:bg-white hover:text-black transition-all"
              >
                <Volume2 className="w-6 h-6" />
              </button>
            )}

            <div className="absolute inset-0 bg-gradient-to-t from-black via-transparent to-black opacity-60 pointer-events-none" />
          </motion.div>
        </motion.div>

        {/* Hero Content Overlaid */}
        <motion.div 
          style={{ opacity: textOpacity, y: textY }}
          className="relative z-10 text-center px-6 pointer-events-none"
        >
          <div className="inline-flex items-center gap-2 px-4 py-1.5 bg-zinc-950 border border-zinc-800 rounded-full mb-10">
            <div className="w-1.5 h-1.5 bg-white rounded-full animate-ping" />
            <span className="text-[10px] font-bold tracking-[0.3em] text-zinc-400 uppercase">System Core Active</span>
          </div>
          <h1 className="text-6xl md:text-[12rem] font-black italic uppercase tracking-tighter outline-text mb-4">
            OPENCLAW
          </h1>
          <p className="text-lg md:text-xl text-zinc-500 font-bold tracking-[0.2em] max-w-2xl mx-auto uppercase">
            Neural Hardware Orchestration
          </p>
        </motion.div>

        {/* Continuous Scroll Prompt */}
        <motion.div 
          style={{ opacity: useTransform(scrollYProgress, [0, 0.05], [1, 0]) }}
          className="absolute bottom-10 flex flex-col items-center gap-4 text-zinc-600"
        >
          <span className="text-[9px] font-bold tracking-[1em] uppercase whitespace-nowrap">Scroll to Interface</span>
          <motion.div 
            animate={{ y: [0, 10, 0] }}
            transition={{ repeat: Infinity, duration: 2 }}
          >
            <ChevronDown className="w-4 h-4" />
          </motion.div>
        </motion.div>

      </div>
    </section>
  );
};
