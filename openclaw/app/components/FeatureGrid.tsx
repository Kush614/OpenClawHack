"use client";

import { motion } from "framer-motion";
import { Activity, ChevronRight, Cpu, Globe, Layers, Monitor, Shield } from "lucide-react";

const features = [
  {
    icon: <Cpu className="w-6 h-6" />,
    title: "Neural Core",
    description: "Integrated AI processing for low-latency decision making and real-time adaptability.",
  },
  {
    icon: <Shield className="w-6 h-6" />,
    title: "Secure Mesh",
    description: "End-to-end encrypted control protocols ensuring your hardware stays under your command.",
  },
  {
    icon: <Globe className="w-6 h-6" />,
    title: "Remote Sync",
    description: "Operate your hardware from anywhere in the world with sub-millisecond lag.",
  },
  {
    icon: <Activity className="w-6 h-6" />,
    title: "High Precision",
    description: "Advanced kinematic algorithms providing sub-millimeter accuracy for complex tasks.",
  },
  {
    icon: <Layers className="w-6 h-6" />,
    title: "Modular API",
    description: "Simple yet powerful SDK to integrate OpenClaw into your existing tech stack.",
  },
  {
    icon: <Monitor className="w-6 h-6" />,
    title: "Real-time Telemetry",
    description: "Comprehensive data visualization for hardware health and performance metrics.",
  },
];

export const FeatureGrid = () => {
  return (
    <section className="py-24 px-8 max-w-7xl mx-auto bg-black">
      <div className="mb-20">
        <h2 className="text-3xl md:text-5xl font-bold mb-6 tracking-tight italic">
          Built for the Future.
        </h2>
        <p className="text-zinc-500 text-lg max-w-2xl font-medium">
          OpenClaw provides the infrastructure needed to bridge the gap between software intelligence and physical execution.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
        {features.map((feature, index) => (
          <motion.div
            key={index}
            initial={{ opacity: 0, y: 20 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true }}
            transition={{ delay: index * 0.1 }}
            className="group p-8 rounded-2xl bg-zinc-900/40 border border-zinc-800 hover:border-zinc-700 transition-all cursor-default"
          >
            <div className="mb-6 p-3 bg-zinc-800 rounded-xl w-fit group-hover:scale-110 transition-transform duration-500 group-hover:bg-white group-hover:text-black">
              {feature.icon}
            </div>
            <h3 className="text-xl font-bold mb-3">{feature.title}</h3>
            <p className="text-zinc-500 text-sm leading-relaxed mb-6 group-hover:text-zinc-300 transition-colors">
              {feature.description}
            </p>
            <button className="flex items-center gap-2 text-xs font-bold uppercase tracking-widest text-zinc-400 group-hover:text-white transition-colors">
              Read More <ChevronRight className="w-4 h-4" />
            </button>
          </motion.div>
        ))}
      </div>
    </section>
  );
};
