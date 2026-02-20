"use client";

import { Github, Linkedin, Twitter, Zap } from "lucide-react";

export const Footer = () => {
  return (
    <footer className="py-20 px-8 border-t border-zinc-900 bg-black">
      <div className="max-w-7xl mx-auto flex flex-col md:flex-row justify-between items-start gap-12">
        <div className="flex flex-col gap-6">
          <div className="flex items-center gap-2">
            <div className="p-1.5 bg-white rounded-md">
              <Zap className="w-4 h-4 text-black fill-black" />
            </div>
            <span className="text-lg font-bold tracking-tighter uppercase">OpenClaw</span>
          </div>
          <p className="text-zinc-500 text-sm max-w-xs leading-relaxed">
            The world's first open-source platform for autonomous hardware interaction and control. 
            Join the revolution.
          </p>
          <div className="flex gap-4">
            <Twitter className="w-5 h-5 text-zinc-500 hover:text-white cursor-pointer transition-colors" />
            <Github className="w-5 h-5 text-zinc-500 hover:text-white cursor-pointer transition-colors" />
            <Linkedin className="w-5 h-5 text-zinc-500 hover:text-white cursor-pointer transition-colors" />
          </div>
        </div>

        <div className="grid grid-cols-2 md:grid-cols-3 gap-16">
          <div className="flex flex-col gap-4">
            <h4 className="text-xs font-bold uppercase tracking-widest text-zinc-100">Product</h4>
            <ul className="flex flex-col gap-2">
              <li className="text-sm text-zinc-500 hover:text-zinc-300 cursor-pointer">Platform</li>
              <li className="text-sm text-zinc-500 hover:text-zinc-300 cursor-pointer">Hardware</li>
              <li className="text-sm text-zinc-500 hover:text-zinc-300 cursor-pointer">SDK</li>
            </ul>
          </div>
          <div className="flex flex-col gap-4">
            <h4 className="text-xs font-bold uppercase tracking-widest text-zinc-100">Resources</h4>
            <ul className="flex flex-col gap-2">
              <li className="text-sm text-zinc-500 hover:text-zinc-300 cursor-pointer">Docs</li>
              <li className="text-sm text-zinc-500 hover:text-zinc-300 cursor-pointer">API Reference</li>
              <li className="text-sm text-zinc-500 hover:text-zinc-300 cursor-pointer">Community</li>
            </ul>
          </div>
          <div className="flex flex-col gap-4">
            <h4 className="text-xs font-bold uppercase tracking-widest text-zinc-100">Company</h4>
            <ul className="flex flex-col gap-2">
              <li className="text-sm text-zinc-500 hover:text-zinc-300 cursor-pointer">About</li>
              <li className="text-sm text-zinc-500 hover:text-zinc-300 cursor-pointer">Contact</li>
              <li className="text-sm text-zinc-500 hover:text-zinc-300 cursor-pointer">Privacy</li>
            </ul>
          </div>
        </div>
      </div>
      <div className="max-w-7xl mx-auto mt-20 pt-8 border-t border-zinc-900 flex justify-between items-center bg-black">
        <p className="text-xs text-zinc-600">© 2026 OpenClaw Inc. All rights reserved.</p>
        <p className="text-xs text-zinc-600">Built with precision.</p>
      </div>
    </footer>
  );
};
