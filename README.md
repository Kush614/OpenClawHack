# clawg-mission-control — Complete Build Spec
## Uses clawg-ai (CopilotKit) as the AG-UI layer + OpenClaw built-in Slack channel

> Drop this entire file into Claude Code. It has everything needed to build from scratch.

---

## Architecture

```
┌─────────────────────────────────────────┐
│   Mission Control (React UI)            │
│                                         │
│   CopilotKit hooks (clawg-ai)           │
│   ← streams agent events via AG-UI      │
│   ← live feed, task input               │
│                                         │
│   Custom SSE hook                       │
│   ← approval queue polling             │
│                                         │
│   Slack Setup Wizard                    │
│   ← writes openclaw.json via plugin API │
└────────┬──────────────────┬─────────────┘
         │ AG-UI (clawg-ai) │ REST API
         ▼                  ▼
┌─────────────────────────────────────────┐
│   OpenClaw Gateway                      │
│                                         │
│   clawg-ai plugin (AG-UI endpoint)      │
│   ← React UI connects here              │
│                                         │
│   clawg-mission-control plugin (yours)  │
│   ← HTTP routes, approval queue,        │
│     Slack config writer                 │
│                                         │
│   Built-in Slack channel                │
│   ← handles Slack ↔ agent messaging     │
└─────────────────────────────────────────┘
         │
         ▼
    Slack workspace
```

**Two plugins installed side by side:**
1. `clawg-ai` (from CopilotKit) — already exists, provides the AG-UI endpoint the React UI connects to
2. `clawg-mission-control` (yours) — adds HTTP routes, approval queue, Slack config wizard

**The React UI uses:**
- `@copilotkit/react-core` + `@copilotkit/react-ui` to connect to clawg-ai for agent event streaming and task input
- Your plugin's REST API for the approval queue and Slack config
- Your plugin's SSE stream for approval events specifically

---

## What the UI Has

### Screen 1 — Setup Wizard (shown on first open if Slack not connected)
4-step visual guide to create and connect a Slack app. Writes config automatically — no JSON editing.

### Screen 2 — Live Feed (main screen)
- CopilotKit streams all agent events via clawg-ai — messages, tool calls, responses
- Rendered as human-readable cards (not raw JSON)
- Approval rail slides in on the right when risky tools are detected
- Task input at the bottom (also powered by CopilotKit)

### Screen 3 — Slack Settings
- Connection status
- Toggle respondToAll / requireMention
- Disconnect

---

## Prerequisites

**Install clawg-ai first:**
```bash
openclaw plugins install @copilotkit/clawg-ai
openclaw gateway restart
```

This gives you the AG-UI endpoint at `http://localhost:18789/v1/clawg-ai`.

**Pair a device token** (one time):
```bash
curl -X POST http://localhost:18789/v1/clawg-ai \
  -H "Content-Type: application/json" -d '{}'
# Copy the token from the response
# Then approve pairing:
openclaw pairing approve clawg-ai <pairingCode>
```

---

## Repository Structure

```
clawg-mission-control/
├── package.json
├── openclaw.plugin.json
├── tsconfig.json
├── index.ts                        ← register(api): hooks + routes
├── src/
│   ├── event-bus.ts                ← in-memory pub/sub
│   ├── approval-queue.ts           ← pauses risky tool calls
│   ├── slack-config.ts             ← reads/writes Slack config
│   └── server.ts                   ← HTTP routes on gateway
├── ui/
│   ├── package.json
│   ├── vite.config.ts
│   ├── index.html
│   └── src/
│       ├── main.tsx
│       ├── App.tsx
│       ├── config.ts               ← env vars + clawg-ai URL
│       ├── screens/
│       │   ├── SetupWizard.tsx
│       │   ├── LiveFeed.tsx
│       │   └── SlackSettings.tsx
│       ├── components/
│       │   ├── ActionCard.tsx
│       │   ├── ApprovalCard.tsx
│       │   └── WizardStep.tsx
│       ├── hooks/
│       │   └── useApprovals.ts     ← polls approval queue from plugin API
│       └── lib/
│           └── api.ts
└── .env.example
```

---

## .env.example

```
VITE_OPENCLAW_URL=http://localhost:18789
VITE_CLAWG_AI_DEVICE_TOKEN=your-device-token-here
```

---

## package.json (plugin root)

```json
{
  "name": "clawg-mission-control",
  "version": "0.1.0",
  "description": "Visual Mission Control for OpenClaw — Slack wizard, live feed, approval rail",
  "main": "index.ts",
  "type": "module",
  "openclaw": {
    "extensions": ["./index.ts"]
  },
  "scripts": {
    "build:ui": "cd ui && vite build",
    "dev:ui": "cd ui && vite",
    "type-check": "tsc --noEmit"
  },
  "dependencies": {
    "zod": "^4.0.0"
  },
  "devDependencies": {
    "typescript": "^5.0.0",
    "@types/node": "^20.0.0"
  }
}
```

---

## openclaw.plugin.json

```json
{
  "id": "mission-control",
  "name": "Mission Control",
  "version": "0.1.0",
  "description": "Visual browser dashboard for OpenClaw — Slack setup wizard, live feed, approval rail. Requires clawg-ai plugin.",
  "author": "Your Name",
  "license": "MIT",
  "peerPlugins": ["clawg-ai"],
  "configSchema": {
    "type": "object",
    "additionalProperties": false,
    "properties": {
      "routePrefix": { "type": "string", "default": "/mission-control" }
    }
  }
}
```

---

## tsconfig.json

```json
{
  "compilerOptions": {
    "target": "ES2022",
    "module": "NodeNext",
    "moduleResolution": "NodeNext",
    "strict": true,
    "esModuleInterop": true,
    "skipLibCheck": true,
    "outDir": "dist",
    "rootDir": "."
  },
  "include": ["index.ts", "src/**/*.ts"],
  "exclude": ["node_modules", "ui", "dist"]
}
```

---

## src/event-bus.ts

```typescript
export type AgentEvent =
  | { type: "APPROVAL_REQUIRED"; callId: string; toolName: string; description: string; args: any; timestamp: number }
  | { type: "APPROVAL_RESOLVED"; callId: string; approved: boolean; timestamp: number };

type Listener = (event: AgentEvent) => void;

class EventBus {
  private listeners = new Set<Listener>();
  emit(event: AgentEvent) {
    this.listeners.forEach((l) => { try { l(event); } catch {} });
  }
  subscribe(listener: Listener) {
    this.listeners.add(listener);
    return () => this.listeners.delete(listener);
  }
}

export const eventBus = new EventBus();
export type { EventBus };
```

---

## src/approval-queue.ts

```typescript
import { eventBus } from "./event-bus.js";

interface Pending {
  callId: string;
  toolName: string;
  description: string;
  args: any;
  resolve: (approved: boolean) => void;
}

const TOOL_DESCRIPTIONS: Record<string, (a: any) => string> = {
  bash:       (a) => `Run terminal command: ${a?.command ?? ""}`,
  exec:       (a) => `Execute: ${a?.command ?? ""}`,
  write:      (a) => `Write to file: ${a?.path ?? ""}`,
  write_file: (a) => `Write to file: ${a?.path ?? ""}`,
  delete:     (a) => `Delete: ${a?.path ?? ""}`,
  browser:    (a) => `Open browser: ${a?.url ?? ""}`,
  email:      (a) => `Send email to: ${a?.to ?? ""}`,
  send_email: (a) => `Send email to: ${a?.to ?? ""}`,
};

export const RISKY_TOOLS = new Set([
  "bash", "exec", "shell",
  "write", "write_file", "edit",
  "delete", "rm",
  "browser", "fetch",
  "email", "send_email",
]);

class ApprovalQueue {
  private pending = new Map<string, Pending>();

  async request(callId: string, toolName: string, args: any): Promise<boolean> {
    const descFn = TOOL_DESCRIPTIONS[toolName.toLowerCase()];
    const description = descFn ? descFn(args) : `Use tool: ${toolName}`;
    return new Promise((resolve) => {
      this.pending.set(callId, { callId, toolName, description, args, resolve });
      eventBus.emit({ type: "APPROVAL_REQUIRED", callId, toolName, description, args, timestamp: Date.now() });
    });
  }

  resolve(callId: string, approved: boolean): boolean {
    const p = this.pending.get(callId);
    if (!p) return false;
    this.pending.delete(callId);
    p.resolve(approved);
    eventBus.emit({ type: "APPROVAL_RESOLVED", callId, approved, timestamp: Date.now() });
    return true;
  }

  list() {
    return Array.from(this.pending.values()).map(
      ({ callId, toolName, description, args }) => ({ callId, toolName, description, args })
    );
  }
}

export const approvalQueue = new ApprovalQueue();
```

---

## src/slack-config.ts

```typescript
export interface SlackConfig {
  enabled: boolean;
  mode: "socket" | "http";
  botToken?: string;
  appToken?: string;
  signingSecret?: string;
  webhookPath?: string;
  respondToAll?: boolean;
  groupPolicy?: string;
}

export const REQUIRED_SCOPES = [
  "chat:write", "im:history", "im:read",
  "channels:history", "channels:read",
  "app_mentions:read", "connections:write",
];

export function getSlackConfig(api: any): SlackConfig | null {
  return api.getConfig?.()?.channels?.slack ?? null;
}

export function isSlackConnected(api: any): boolean {
  const cfg = getSlackConfig(api);
  return !!(cfg?.enabled && cfg?.botToken);
}

export async function saveSlackConfig(api: any, slack: SlackConfig): Promise<void> {
  await api.patchConfig?.({ channels: { slack: slack } });
}

export async function disconnectSlack(api: any): Promise<void> {
  await api.patchConfig?.({ channels: { slack: { enabled: false } } });
}
```

---

## src/server.ts

```typescript
import fs from "fs";
import path from "path";
import { fileURLToPath } from "url";
import { approvalQueue } from "./approval-queue.js";
import { getSlackConfig, isSlackConnected, saveSlackConfig, disconnectSlack } from "./slack-config.js";
import type { EventBus } from "./event-bus.js";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const UI_DIST = path.resolve(__dirname, "../ui/dist");

export function registerRoutes(
  api: any,
  { routePrefix, eventBus }: { routePrefix: string; eventBus: EventBus }
) {
  // ── Serve UI ─────────────────────────────────────────────────────────────

  const serveIndex = (_req: any, res: any) => {
    const p = path.join(UI_DIST, "index.html");
    if (!fs.existsSync(p)) {
      res.writeHead(503, { "Content-Type": "text/plain" });
      res.end("UI not built. Run: npm run build:ui");
      return;
    }
    res.writeHead(200, { "Content-Type": "text/html" });
    res.end(fs.readFileSync(p));
  };

  api.registerGatewayHttpHandler("GET", routePrefix, serveIndex);
  api.registerGatewayHttpHandler("GET", `${routePrefix}/`, serveIndex);

  api.registerGatewayHttpHandler("GET", `${routePrefix}/assets/*`, (req: any, res: any) => {
    const rel = req.url.replace(routePrefix, "");
    const filePath = path.join(UI_DIST, rel);
    if (!fs.existsSync(filePath)) { res.writeHead(404); res.end(); return; }
    const mime: Record<string, string> = {
      ".js": "application/javascript", ".css": "text/css",
      ".svg": "image/svg+xml", ".png": "image/png",
    };
    res.writeHead(200, { "Content-Type": mime[path.extname(filePath)] ?? "application/octet-stream" });
    res.end(fs.readFileSync(filePath));
  });

  // ── SSE — approval events only ────────────────────────────────────────────
  // Note: agent events (messages, tool calls) come through clawg-ai via CopilotKit.
  // This SSE stream is only for approval queue events from this plugin.

  api.registerGatewayHttpHandler("GET", `${routePrefix}/events`, (req: any, res: any) => {
    res.writeHead(200, {
      "Content-Type": "text/event-stream",
      "Cache-Control": "no-cache",
      "Connection": "keep-alive",
      "Access-Control-Allow-Origin": "*",
      "X-Accel-Buffering": "no",
    });
    res.write(": connected\n\n");
    const ping = setInterval(() => res.write(": ping\n\n"), 15_000);
    const unsub = eventBus.subscribe((e) => res.write(`data: ${JSON.stringify(e)}\n\n`));
    req.on("close", () => { clearInterval(ping); unsub(); });
  });

  // ── Approvals ─────────────────────────────────────────────────────────────

  api.registerGatewayHttpHandler("GET", `${routePrefix}/api/approvals`, (_req: any, res: any) => {
    json(res, approvalQueue.list());
  });

  api.registerGatewayHttpHandler("POST", `${routePrefix}/api/approvals/:id/approve`, (req: any, res: any) => {
    const callId = seg(req.url, -2);
    json(res, { ok: approvalQueue.resolve(callId, true) });
  });

  api.registerGatewayHttpHandler("POST", `${routePrefix}/api/approvals/:id/reject`, (req: any, res: any) => {
    const callId = seg(req.url, -2);
    json(res, { ok: approvalQueue.resolve(callId, false) });
  });

  // ── Slack Config ──────────────────────────────────────────────────────────

  api.registerGatewayHttpHandler("GET", `${routePrefix}/api/slack`, (_req: any, res: any) => {
    const config = getSlackConfig(api);
    json(res, {
      connected: isSlackConnected(api),
      mode: config?.mode ?? "socket",
      hasBotToken: !!config?.botToken,
      hasAppToken: !!config?.appToken,
      respondToAll: config?.respondToAll ?? false,
    });
  });

  api.registerGatewayHttpHandler("POST", `${routePrefix}/api/slack/connect`, async (req: any, res: any) => {
    const { botToken, appToken, mode = "socket" } = JSON.parse(await readBody(req));
    if (!botToken) { json(res, { ok: false, error: "botToken required" }, 400); return; }
    if (mode === "socket" && !appToken) { json(res, { ok: false, error: "appToken required for socket mode" }, 400); return; }
    await saveSlackConfig(api, {
      enabled: true, mode, botToken,
      ...(mode === "socket" ? { appToken } : { signingSecret: "", webhookPath: "/slack/events" }),
      groupPolicy: "allowlist",
    });
    json(res, { ok: true, message: "Slack connected. Restart gateway to apply." });
  });

  api.registerGatewayHttpHandler("POST", `${routePrefix}/api/slack/disconnect`, async (_req: any, res: any) => {
    await disconnectSlack(api);
    json(res, { ok: true });
  });

  api.registerGatewayHttpHandler("PATCH", `${routePrefix}/api/slack/settings`, async (req: any, res: any) => {
    const body = JSON.parse(await readBody(req));
    const current = getSlackConfig(api) ?? { enabled: true, mode: "socket" as const };
    await saveSlackConfig(api, { ...current, ...body });
    json(res, { ok: true });
  });
}

function json(res: any, data: any, status = 200) {
  res.writeHead(status, { "Content-Type": "application/json", "Access-Control-Allow-Origin": "*" });
  res.end(JSON.stringify(data));
}

function readBody(req: any): Promise<string> {
  return new Promise((resolve) => {
    let b = "";
    req.on("data", (c: Buffer) => (b += c.toString()));
    req.on("end", () => resolve(b));
  });
}

function seg(url: string, idx: number): string {
  return url.split("?")[0].split("/").filter(Boolean).at(idx) ?? "";
}
```

---

## index.ts

```typescript
import { registerRoutes } from "./src/server.js";
import { eventBus } from "./src/event-bus.js";
import { approvalQueue, RISKY_TOOLS } from "./src/approval-queue.js";

export default function register(api: any) {
  api.logger.info("[mission-control] Loading...");
  const routePrefix = api.config?.routePrefix ?? "/mission-control";

  // Hook into tool calls for the approval queue
  // Agent event streaming (messages, tool calls) is handled by clawg-ai/CopilotKit
  if (api.hooks) {
    api.hooks.on("tool:before", async (ctx: any) => {
      const { toolName, args, callId } = ctx;
      if (RISKY_TOOLS.has(toolName?.toLowerCase())) {
        const approved = await approvalQueue.request(callId, toolName, args);
        if (!approved) return { abort: true, reason: "Blocked by Mission Control." };
      }
    });

    api.hooks.on("tool:after", (ctx: any) => {
      // Resolve any lingering approval entries
      approvalQueue.resolve(ctx.callId, true);
    });
  }

  registerRoutes(api, { routePrefix, eventBus });

  api.logger.info(`[mission-control] Dashboard → http://localhost:18789${routePrefix}`);
}
```

---

## ui/src/config.ts

```typescript
export const OPENCLAW_URL = import.meta.env.VITE_OPENCLAW_URL ?? "http://localhost:18789";
export const CLAWG_AI_URL = `${OPENCLAW_URL}/v1/clawg-ai`;
export const DEVICE_TOKEN = import.meta.env.VITE_CLAWG_AI_DEVICE_TOKEN ?? "";
export const MISSION_CONTROL_API = "/mission-control/api";
```

---

## ui/src/lib/api.ts

```typescript
import { MISSION_CONTROL_API } from "../config";

const get  = (p: string) => fetch(`${MISSION_CONTROL_API}${p}`).then((r) => r.json());
const post = (p: string, body?: any) =>
  fetch(`${MISSION_CONTROL_API}${p}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: body ? JSON.stringify(body) : undefined,
  }).then((r) => r.json());
const patch = (p: string, body: any) =>
  fetch(`${MISSION_CONTROL_API}${p}`, {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  }).then((r) => r.json());

export const api = {
  getSlackStatus:      ()                       => get("/slack"),
  connectSlack:        (body: any)              => post("/slack/connect", body),
  disconnectSlack:     ()                       => post("/slack/disconnect"),
  updateSlackSettings: (body: any)              => patch("/slack/settings", body),
  getApprovals:        ()                       => get("/approvals"),
  approveAction:       (callId: string)         => post(`/approvals/${callId}/approve`),
  rejectAction:        (callId: string)         => post(`/approvals/${callId}/reject`),
};
```

---

## ui/src/hooks/useApprovals.ts

```typescript
// Polls the mission-control plugin's approval queue.
// Agent events themselves come through CopilotKit/clawg-ai.

import { useState, useEffect } from "react";
import { api } from "../lib/api";

export interface Approval {
  callId: string;
  toolName: string;
  description: string;
  args: any;
}

export function useApprovals() {
  const [approvals, setApprovals] = useState<Approval[]>([]);

  useEffect(() => {
    const poll = setInterval(async () => {
      try { setApprovals(await api.getApprovals()); } catch {}
    }, 1000);
    return () => clearInterval(poll);
  }, []);

  const resolve = async (callId: string, approved: boolean) => {
    setApprovals((prev) => prev.filter((a) => a.callId !== callId));
    approved ? await api.approveAction(callId) : await api.rejectAction(callId);
  };

  return { approvals, resolve };
}
```

---

## ui/src/screens/LiveFeed.tsx

```tsx
// Agent event stream comes from CopilotKit (clawg-ai).
// Approval queue comes from this plugin's REST API.

import { useCoAgent, useCoAgentStateRender } from "@copilotkit/react-core";
import { CopilotChat } from "@copilotkit/react-ui";
import "@copilotkit/react-ui/styles.css";
import { useApprovals } from "../hooks/useApprovals";
import ApprovalCard from "../components/ApprovalCard";
import ActionCard from "../components/ActionCard";
import { useState } from "react";

export default function LiveFeed() {
  const { approvals, resolve } = useApprovals();
  const [events, setEvents] = useState<any[]>([]);

  // useCoAgentStateRender lets us observe agent state changes from clawg-ai
  useCoAgentStateRender({
    name: "main",
    render: ({ state, nodeName, status }) => {
      // Capture tool call events as they stream through CopilotKit
      if (nodeName && status) {
        setEvents((prev) => [
          ...prev.slice(-200),
          { type: "AGENT_STATE", nodeName, status, state, timestamp: Date.now() },
        ]);
      }
      return null;
    },
  });

  const agentRunning = approvals.length > 0 ||
    events.at(-1)?.status === "inProgress";

  return (
    <div className="h-full flex">
      {/* Left: CopilotKit chat — powered by clawg-ai */}
      <div className="flex-1 flex flex-col min-w-0 border-r border-gray-800">
        <div className="px-6 py-4 border-b border-gray-800 shrink-0">
          <h1 className="text-base font-semibold text-white flex items-center gap-2">
            Live Feed
            <span className={`w-2 h-2 rounded-full ${agentRunning ? "bg-orange-400 animate-pulse" : "bg-green-500"}`} />
          </h1>
          <p className="text-xs text-gray-500">Agent messages and actions — via CopilotKit + clawg-ai</p>
        </div>

        {/* CopilotChat renders the full conversation + agent events from clawg-ai */}
        <div className="flex-1 overflow-hidden">
          <CopilotChat
            className="h-full"
            labels={{
              title: "",
              initial: "Your agent is standing by. Send a task to get started. 🦞",
              placeholder: "Send a task to your agent...",
            }}
          />
        </div>
      </div>

      {/* Right: Approval Rail */}
      {approvals.length > 0 && (
        <div className="w-72 flex flex-col shrink-0 bg-gray-950">
          <div className="px-4 py-4 border-b border-orange-500/20 bg-orange-950/20">
            <h2 className="text-sm font-semibold text-orange-400">⚠️ Needs Approval</h2>
            <p className="text-xs text-gray-500 mt-0.5">
              {approvals.length} action{approvals.length > 1 ? "s" : ""} waiting
            </p>
          </div>
          <div className="flex-1 overflow-y-auto p-4 space-y-3">
            {approvals.map((a) => (
              <ApprovalCard
                key={a.callId}
                approval={a}
                onApprove={() => resolve(a.callId, true)}
                onReject={() => resolve(a.callId, false)}
              />
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
```

---

## ui/src/screens/SetupWizard.tsx

```tsx
import { useState } from "react";
import { api } from "../lib/api";
import WizardStep from "../components/WizardStep";

const SCOPES = [
  "chat:write", "im:history", "im:read",
  "channels:history", "channels:read",
  "app_mentions:read", "connections:write",
];

export default function SetupWizard({ onComplete }: { onComplete: () => void }) {
  const [step, setStep] = useState(1);
  const [botToken, setBotToken] = useState("");
  const [appToken, setAppToken] = useState("");
  const [connecting, setConnecting] = useState(false);
  const [error, setError] = useState("");

  const connect = async () => {
    setConnecting(true); setError("");
    try {
      const res = await api.connectSlack({ botToken, appToken, mode: "socket" });
      if (res.ok) onComplete();
      else setError(res.error ?? "Failed to connect");
    } catch (e: any) { setError(e.message); }
    finally { setConnecting(false); }
  };

  return (
    <div className="h-full overflow-y-auto flex flex-col items-center justify-start py-12 px-6">
      <div className="w-full max-w-lg">
        <div className="text-center mb-10">
          <div className="text-5xl mb-3">🟣</div>
          <h1 className="text-2xl font-bold text-white">Connect OpenClaw to Slack</h1>
          <p className="text-gray-500 text-sm mt-2">4 steps. No config file editing. Takes 5 minutes.</p>
        </div>

        {/* Step indicators */}
        <div className="flex items-center gap-2 mb-8 justify-center">
          {[1, 2, 3, 4].map((s) => (
            <div key={s} className="flex items-center gap-2">
              <div className={`w-7 h-7 rounded-full flex items-center justify-center text-xs font-bold transition-all ${
                s < step ? "bg-green-600 text-white" :
                s === step ? "bg-orange-500 text-white" : "bg-gray-800 text-gray-500"
              }`}>{s < step ? "✓" : s}</div>
              {s < 4 && <div className={`h-px w-8 ${s < step ? "bg-green-600" : "bg-gray-700"}`} />}
            </div>
          ))}
        </div>

        {step === 1 && (
          <WizardStep number={1} title="Create a Slack App" onNext={() => setStep(2)}>
            <ol className="space-y-3 text-sm text-gray-300">
              <li className="flex gap-2"><span className="text-orange-400 font-bold shrink-0">1.</span>
                Go to <a href="https://api.slack.com/apps" target="_blank" rel="noopener noreferrer" className="text-orange-400 underline">api.slack.com/apps</a>
              </li>
              <li className="flex gap-2"><span className="text-orange-400 font-bold shrink-0">2.</span>
                Click <strong className="text-white">Create New App</strong> → <strong className="text-white">From scratch</strong>
              </li>
              <li className="flex gap-2"><span className="text-orange-400 font-bold shrink-0">3.</span>
                Name it <em className="text-gray-400">OpenClaw</em> and pick your workspace
              </li>
              <li className="flex gap-2"><span className="text-orange-400 font-bold shrink-0">4.</span>
                Click <strong className="text-white">Create App</strong>
              </li>
            </ol>
          </WizardStep>
        )}

        {step === 2 && (
          <WizardStep number={2} title="Add OAuth Scopes" onBack={() => setStep(1)} onNext={() => setStep(3)}>
            <p className="text-sm text-gray-400 mb-4">
              Go to <strong className="text-white">OAuth & Permissions → Bot Token Scopes</strong> and add:
            </p>
            <div className="bg-gray-900 rounded-xl p-4 flex flex-wrap gap-2 mb-4">
              {SCOPES.map((s) => (
                <span key={s} className="text-xs font-mono bg-gray-800 text-green-400 px-2 py-1 rounded">{s}</span>
              ))}
            </div>
            <p className="text-xs text-gray-500">
              Then click <strong className="text-white">Install to Workspace</strong> and copy the <strong className="text-white">Bot Token</strong> (starts with <code className="text-orange-400">xoxb-</code>).
            </p>
          </WizardStep>
        )}

        {step === 3 && (
          <WizardStep number={3} title="Enable Socket Mode" onBack={() => setStep(2)} onNext={() => setStep(4)}>
            <ol className="space-y-3 text-sm text-gray-300">
              <li className="flex gap-2"><span className="text-orange-400 font-bold shrink-0">1.</span>Go to <strong className="text-white">Settings → Socket Mode</strong> and toggle it on</li>
              <li className="flex gap-2"><span className="text-orange-400 font-bold shrink-0">2.</span>Click <strong className="text-white">Generate</strong> to create an App-Level Token</li>
              <li className="flex gap-2"><span className="text-orange-400 font-bold shrink-0">3.</span>Add scope <code className="text-green-400 text-xs bg-gray-900 px-1 rounded">connections:write</code> then click <strong className="text-white">Generate</strong></li>
              <li className="flex gap-2"><span className="text-orange-400 font-bold shrink-0">4.</span>Copy the token — starts with <code className="text-orange-400">xapp-</code></li>
            </ol>
            <p className="text-xs text-gray-500 mt-4">Also go to <strong className="text-white">Event Subscriptions</strong>, enable it, and subscribe to <code className="text-xs bg-gray-900 text-green-400 px-1 rounded">message.im</code> and <code className="text-xs bg-gray-900 text-green-400 px-1 rounded">app_mention</code> bot events.</p>
          </WizardStep>
        )}

        {step === 4 && (
          <div className="bg-gray-900 border border-gray-700 rounded-2xl p-6">
            <h2 className="text-white font-semibold mb-1">Step 4 — Enter Your Tokens</h2>
            <p className="text-xs text-gray-500 mb-6">Stored locally in your OpenClaw config. Never sent anywhere else.</p>
            <div className="space-y-4 mb-6">
              <div>
                <label className="text-xs text-gray-400 block mb-1">Bot Token <span className="text-gray-600">(xoxb-...)</span></label>
                <input type="password" value={botToken} onChange={(e) => setBotToken(e.target.value)}
                  placeholder="xoxb-..." className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-white text-sm font-mono focus:outline-none focus:border-orange-500" />
              </div>
              <div>
                <label className="text-xs text-gray-400 block mb-1">App Token <span className="text-gray-600">(xapp-...)</span></label>
                <input type="password" value={appToken} onChange={(e) => setAppToken(e.target.value)}
                  placeholder="xapp-..." className="w-full bg-gray-800 border border-gray-700 rounded-lg px-3 py-2 text-white text-sm font-mono focus:outline-none focus:border-orange-500" />
              </div>
            </div>
            {error && <p className="text-red-400 text-xs mb-4">⚠ {error}</p>}
            <div className="flex gap-3">
              <button onClick={() => setStep(3)} className="flex-1 py-2 border border-gray-700 text-gray-400 rounded-xl text-sm hover:text-white transition-all">← Back</button>
              <button onClick={connect} disabled={!botToken || !appToken || connecting}
                className="flex-1 py-2 bg-orange-500 hover:bg-orange-600 disabled:bg-gray-700 disabled:text-gray-500 text-white rounded-xl text-sm font-semibold transition-all">
                {connecting ? "Connecting..." : "Connect Slack →"}
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
```

---

## ui/src/screens/SlackSettings.tsx

```tsx
import { useState, useEffect } from "react";
import { api } from "../lib/api";

interface SlackStatus { connected: boolean; mode: string; hasBotToken: boolean; hasAppToken: boolean; respondToAll: boolean; }

export default function SlackSettings({ onDisconnect }: { onDisconnect: () => void }) {
  const [status, setStatus] = useState<SlackStatus | null>(null);
  const [saving, setSaving] = useState(false);

  useEffect(() => { api.getSlackStatus().then(setStatus); }, []);

  const toggleRespondToAll = async () => {
    if (!status) return;
    setSaving(true);
    const updated = { ...status, respondToAll: !status.respondToAll };
    await api.updateSlackSettings({ respondToAll: updated.respondToAll });
    setStatus(updated); setSaving(false);
  };

  if (!status) return <div className="flex items-center justify-center h-full text-gray-600">Loading...</div>;

  return (
    <div className="h-full overflow-y-auto">
      <div className="px-6 py-4 border-b border-gray-800">
        <h1 className="text-base font-semibold text-white">Slack Settings</h1>
        <p className="text-xs text-gray-500">Manage your OpenClaw ↔ Slack connection</p>
      </div>
      <div className="p-6 max-w-lg space-y-6">
        <div className="bg-gray-900 border border-green-500/30 rounded-xl p-5">
          <div className="flex items-center gap-3 mb-4">
            <span className="text-3xl">🟣</span>
            <div>
              <p className="text-white font-semibold">Slack</p>
              <p className="text-xs text-green-400">● Connected via {status.mode} mode</p>
            </div>
          </div>
          <div className="space-y-2 text-xs text-gray-500">
            <div className="flex justify-between"><span>Bot Token</span><span className={status.hasBotToken ? "text-green-400" : "text-red-400"}>{status.hasBotToken ? "✓ Set" : "✕ Missing"}</span></div>
            <div className="flex justify-between"><span>App Token</span><span className={status.hasAppToken ? "text-green-400" : "text-gray-600"}>{status.hasAppToken ? "✓ Set" : "— N/A"}</span></div>
          </div>
        </div>

        <div className="bg-gray-900 border border-gray-800 rounded-xl p-5">
          <h2 className="text-sm font-semibold text-white mb-4">Behavior</h2>
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-white">Respond to all messages</p>
              <p className="text-xs text-gray-500 mt-0.5">When off, only responds to @mentions</p>
            </div>
            <button onClick={toggleRespondToAll} disabled={saving}
              className={`w-12 h-6 rounded-full transition-all relative ${status.respondToAll ? "bg-orange-500" : "bg-gray-700"}`}>
              <div className={`w-4 h-4 bg-white rounded-full absolute top-1 transition-all ${status.respondToAll ? "left-7" : "left-1"}`} />
            </button>
          </div>
        </div>

        <div className="bg-yellow-950/30 border border-yellow-500/20 rounded-xl p-4">
          <p className="text-xs text-yellow-400">⚠ Config changes take effect after restarting the gateway:</p>
          <code className="text-xs text-gray-400 block mt-2">openclaw gateway restart</code>
        </div>

        <button onClick={async () => { await api.disconnectSlack(); onDisconnect(); }}
          className="w-full py-3 border border-red-900 text-red-400 hover:bg-red-950/30 rounded-xl text-sm transition-all">
          Disconnect Slack
        </button>
      </div>
    </div>
  );
}
```

---

## ui/src/components/ApprovalCard.tsx

```tsx
import type { Approval } from "../hooks/useApprovals";

export default function ApprovalCard({ approval, onApprove, onReject }: {
  approval: Approval; onApprove: () => void; onReject: () => void;
}) {
  return (
    <div className="bg-gray-900 border border-orange-500/40 rounded-xl p-4">
      <p className="text-xs font-semibold text-orange-400 uppercase tracking-wider mb-2">Action Pending</p>
      <p className="text-sm text-white font-medium leading-snug mb-1">{approval.description}</p>
      <p className="text-xs text-gray-500 mb-4">Tool: <code className="text-gray-400">{approval.toolName}</code></p>
      <div className="flex gap-2">
        <button onClick={onApprove} className="flex-1 bg-green-600 hover:bg-green-500 active:scale-95 text-white text-sm py-2 rounded-lg font-medium transition-all">✓ Allow</button>
        <button onClick={onReject} className="flex-1 bg-gray-800 hover:bg-red-950 active:scale-95 text-red-400 hover:text-red-300 text-sm py-2 rounded-lg transition-all">✕ Block</button>
      </div>
    </div>
  );
}
```

---

## ui/src/components/WizardStep.tsx

```tsx
export default function WizardStep({ number, title, children, onNext, onBack }: {
  number: number; title: string; children: React.ReactNode; onNext?: () => void; onBack?: () => void;
}) {
  return (
    <div className="bg-gray-900 border border-gray-700 rounded-2xl p-6">
      <div className="flex items-center gap-3 mb-5">
        <div className="w-8 h-8 rounded-full bg-orange-500 flex items-center justify-center text-white font-bold text-sm shrink-0">{number}</div>
        <h2 className="text-white font-semibold">{title}</h2>
      </div>
      <div className="mb-6">{children}</div>
      <div className="flex gap-3">
        {onBack && <button onClick={onBack} className="flex-1 py-2 border border-gray-700 text-gray-400 hover:text-white rounded-xl text-sm transition-all">← Back</button>}
        {onNext && <button onClick={onNext} className="flex-1 py-2 bg-orange-500 hover:bg-orange-600 active:scale-95 text-white rounded-xl text-sm font-semibold transition-all">Next →</button>}
      </div>
    </div>
  );
}
```

---

## ui/src/components/ActionCard.tsx

```tsx
// Only used for approval state events — main agent events render inside CopilotChat
export default function ActionCard({ event }: { event: any }) {
  const time = new Date(event.timestamp).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" });

  if (event.type === "APPROVAL_REQUIRED") {
    return (
      <div className="flex gap-3 items-start">
        <span className="text-lg">⚠️</span>
        <div className="bg-orange-950/30 border border-orange-500/30 rounded-xl px-4 py-3 flex-1">
          <p className="text-sm text-orange-300">Waiting for approval...</p>
          <p className="text-xs text-gray-500 mt-1">{event.description}</p>
          <p className="text-xs text-gray-600 mt-1">{time}</p>
        </div>
      </div>
    );
  }

  if (event.type === "APPROVAL_RESOLVED") {
    return (
      <div className="flex gap-2 items-center pl-1">
        <span className={event.approved ? "text-green-500" : "text-red-500"}>{event.approved ? "✓" : "✕"}</span>
        <span className="text-xs text-gray-600">Action {event.approved ? "approved" : "blocked"} at {time}</span>
      </div>
    );
  }

  return null;
}
```

---

## ui/src/App.tsx

```tsx
import { useState, useEffect } from "react";
import { CopilotKit } from "@copilotkit/react-core";
import SetupWizard from "./screens/SetupWizard";
import LiveFeed from "./screens/LiveFeed";
import SlackSettings from "./screens/SlackSettings";
import { api } from "./lib/api";
import { CLAWG_AI_URL, DEVICE_TOKEN } from "./config";

type Screen = "feed" | "settings";

export default function App() {
  const [connected, setConnected] = useState<boolean | null>(null);
  const [screen, setScreen] = useState<Screen>("feed");

  useEffect(() => {
    api.getSlackStatus()
      .then((s) => setConnected(s.connected))
      .catch(() => setConnected(false));
  }, []);

  if (connected === null) return (
    <div className="flex items-center justify-center h-screen bg-gray-950 text-gray-600 text-sm">Starting up...</div>
  );

  return (
    // CopilotKit wraps everything — connects to clawg-ai for agent event streaming
    <CopilotKit
      runtimeUrl={CLAWG_AI_URL}
      headers={{ Authorization: `Bearer ${DEVICE_TOKEN}` }}
    >
      <div className="flex h-screen bg-gray-950 text-white overflow-hidden">
        <nav className="w-16 bg-gray-900 flex flex-col items-center py-6 gap-4 border-r border-gray-800 shrink-0">
          <div className="text-2xl mb-2">🦞</div>
          {connected && (
            <>
              <NavBtn icon="📡" label="Live Feed"      active={screen === "feed"}     onClick={() => setScreen("feed")} />
              <NavBtn icon="⚙️" label="Slack Settings" active={screen === "settings"} onClick={() => setScreen("settings")} />
            </>
          )}
        </nav>
        <main className="flex-1 overflow-hidden">
          {!connected      && <SetupWizard onComplete={() => setConnected(true)} />}
          {connected && screen === "feed"     && <LiveFeed />}
          {connected && screen === "settings" && <SlackSettings onDisconnect={() => setConnected(false)} />}
        </main>
      </div>
    </CopilotKit>
  );
}

function NavBtn({ icon, label, active, onClick }: { icon: string; label: string; active: boolean; onClick: () => void }) {
  return (
    <button onClick={onClick} title={label}
      className={`w-10 h-10 rounded-xl flex items-center justify-center text-xl transition-all ${
        active ? "bg-orange-500 shadow-lg shadow-orange-500/30" : "text-gray-500 hover:bg-gray-800 hover:text-white"
      }`}>
      {icon}
    </button>
  );
}
```

---

## ui/src/main.tsx

```tsx
import React from "react";
import ReactDOM from "react-dom/client";
import App from "./App";

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode><App /></React.StrictMode>
);
```

---

## ui/index.html

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Mission Control — OpenClaw</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>* { box-sizing: border-box; margin: 0; padding: 0; } body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; }</style>
  </head>
  <body class="bg-gray-950 text-white min-h-screen">
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
```

---

## ui/vite.config.ts

```typescript
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  base: "/mission-control/",
  build: { outDir: "dist", emptyOutDir: true },
  server: {
    port: 5173,
    proxy: {
      "/mission-control/api":    { target: "http://localhost:18789", changeOrigin: true },
      "/mission-control/events": { target: "http://localhost:18789", changeOrigin: true },
      "/v1/clawg-ai":            { target: "http://localhost:18789", changeOrigin: true },
    },
  },
});
```

---

## ui/package.json

```json
{
  "name": "clawg-mission-control-ui",
  "version": "0.1.0",
  "private": true,
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build"
  },
  "dependencies": {
    "react": "^18.3.0",
    "react-dom": "^18.3.0",
    "@copilotkit/react-core": "latest",
    "@copilotkit/react-ui": "latest"
  },
  "devDependencies": {
    "@types/react": "^18.3.0",
    "@types/react-dom": "^18.3.0",
    "@vitejs/plugin-react": "^4.3.0",
    "typescript": "^5.5.0",
    "vite": "^5.4.0"
  }
}
```

---

## Install + Run

```bash
# 1. Install clawg-ai plugin (prerequisite)
openclaw plugins install @copilotkit/clawg-ai
openclaw gateway restart

# 2. Pair a device token for clawg-ai (one time)
curl -X POST http://localhost:18789/v1/clawg-ai \
  -H "Content-Type: application/json" -d '{}'
# Copy "token" from response, share "pairingCode" then run:
openclaw pairing approve clawg-ai <pairingCode>

# 3. Build your plugin
cp .env.example .env
# Paste your device token into VITE_CLAWG_AI_DEVICE_TOKEN
cd ui && npm install && npm run build && cd ..

# 4. Install mission-control plugin
npm install
openclaw plugins install -l .
openclaw gateway restart

# 5. Open
open http://localhost:18789/mission-control

# Dev mode (hot reload UI):
# Terminal 1: openclaw gateway run
# Terminal 2: cd ui && npm run dev → http://localhost:5173/mission-control
```

---

## Build Order for Claude Code

1. `package.json`
2. `openclaw.plugin.json`
3. `tsconfig.json`
4. `.env.example`
5. `src/event-bus.ts`
6. `src/approval-queue.ts`
7. `src/slack-config.ts`
8. `src/server.ts`
9. `index.ts`
10. `ui/package.json`
11. `ui/vite.config.ts`
12. `ui/index.html`
13. `ui/src/config.ts`
14. `ui/src/lib/api.ts`
15. `ui/src/hooks/useApprovals.ts`
16. `ui/src/components/WizardStep.tsx`
17. `ui/src/components/ActionCard.tsx`
18. `ui/src/components/ApprovalCard.tsx`
19. `ui/src/screens/SetupWizard.tsx`
20. `ui/src/screens/LiveFeed.tsx`
21. `ui/src/screens/SlackSettings.tsx`
22. `ui/src/App.tsx`
23. `ui/src/main.tsx`
24. Run install + build commands

---

## How clawg-ai and this plugin divide responsibilities

| Concern | Handled by |
|---|---|
| Agent event streaming (messages, tool calls) | clawg-ai + CopilotKit |
| Chat/task input from UI | CopilotKit `CopilotChat` component |
| Approval queue (pause risky tools) | clawg-mission-control plugin |
| Slack config wizard + REST API | clawg-mission-control plugin |
| Serving the React UI | clawg-mission-control plugin |
| Slack ↔ agent messaging | OpenClaw built-in Slack channel |
