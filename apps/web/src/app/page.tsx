"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { authenticatedFetch, getAccessToken } from "@/lib/auth";
import {
  Swords, Trophy, Users, Zap, Gamepad2, Laugh, Brain,
  Crown, Flame, ChevronRight, Play, Sparkles, GraduationCap
} from "lucide-react";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
type CampusStanding = { campus_name: string; total_points: number; player_count: number };

const modes = [
  { id: "laugh", title: "Don't Laugh", description: "Keep a straight face. Outlast everyone.", tag: "FEATURED", players: "2–8 players", icon: Laugh, tone: "pink", action: "Enter the arena" },
  { id: "trivia", title: "Brain Battle", description: "Fast questions. Faster minds.", tag: "COMING SOON", players: "1–8 players", icon: Brain, tone: "cyan", action: "Coming soon" },
  { id: "reaction", title: "Quick Reaction", description: "Beat the countdown and your rivals.", tag: "COMING SOON", players: "1–8 players", icon: Zap, tone: "purple", action: "Coming soon" }
];

export default function Home() {
  const router = useRouter();
  const [activeTab, setActiveTab] = useState("For you");
  const [showRoom, setShowRoom] = useState(false);
  const [roomCode, setRoomCode] = useState("");
  const [notice, setNotice] = useState("");
  const [campusStandings, setCampusStandings] = useState<CampusStanding[]>([]);
  const [leaderboardLoading, setLeaderboardLoading] = useState(true);

  useEffect(() => {
    let active = true;
    fetch(`${API_URL}/api/games/campus-leaderboard/`, { cache: "no-store" })
      .then((response) => response.ok ? response.json() as Promise<CampusStanding[]> : [])
      .then((rows) => { if (active) setCampusStandings(rows); })
      .catch(() => { if (active) setCampusStandings([]); })
      .finally(() => { if (active) setLeaderboardLoading(false); });
    return () => { active = false; };
  }, []);

  async function joinRoom() {
    if (!getAccessToken()) { router.push("/account"); return; }
    if (roomCode.trim().length !== 6) { setNotice("Enter the six-character room code."); return; }
    const response = await authenticatedFetch("/api/games/rooms/join/", { method: "POST", body: JSON.stringify({ code: roomCode.trim().toUpperCase() }) });
    const data = await response.json();
    if (!response.ok) { setNotice(data.detail ?? "Unable to join this room."); return; }
    router.push("/rooms/" + data.code);
  }

  async function createRoom() {
    if (!getAccessToken()) { router.push("/account"); return; }
    const response = await authenticatedFetch("/api/games/rooms/", { method: "POST", body: JSON.stringify({ max_players: 8 }) });
    const data = await response.json();
    if (!response.ok) { setNotice(data.detail ?? "Unable to create a room."); return; }
    router.push("/rooms/" + data.code);
  }

  return (
    <main className="min-h-screen">
      <header className="sticky top-0 z-20 border-b border-white/10 bg-[#090b13]/85 backdrop-blur-xl">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-5 py-4 lg:px-8">
          <a href="#" className="flex items-center gap-3">
            <div className="grid h-10 w-10 place-items-center rounded-xl bg-gradient-to-br from-violet-500 to-fuchsia-500 shadow-lg shadow-violet-950/50"><Swords size={21}/></div>
            <div><div className="text-lg font-black tracking-tight">CAMPUS <span className="text-violet-400">WARS</span></div><div className="text-[10px] font-semibold tracking-[.24em] text-slate-500">PLAY. COMPETE. CONQUER.</div></div>
          </a>
          <nav className="hidden items-center gap-7 text-sm text-slate-400 md:flex">
            <a className="text-white" href="#arena">Game arena</a><a href="#campus" className="transition hover:text-white">Campus league</a><a href="#leaderboard" className="transition hover:text-white">Leaderboard</a>
          </nav>
          <button onClick={() => router.push("/account")} className="rounded-full bg-white px-5 py-2.5 text-sm font-bold text-slate-950 transition hover:bg-violet-100">Sign in</button>
        </div>
      </header>

      <section className="mx-auto grid max-w-7xl items-center gap-10 px-5 pb-14 pt-14 lg:grid-cols-[1.05fr_.95fr] lg:px-8 lg:pb-20 lg:pt-20">
        <div>
          <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-violet-400/25 bg-violet-400/10 px-3 py-1.5 text-xs font-bold tracking-wide text-violet-200"><span className="h-2 w-2 animate-pulse rounded-full bg-emerald-400"/> THE CAMPUS GAMING ARENA</div>
          <h1 className="max-w-3xl text-5xl font-black leading-[1.02] tracking-[-.055em] sm:text-6xl lg:text-7xl">Your campus.<br/><span className="bg-gradient-to-r from-violet-400 via-fuchsia-400 to-cyan-300 bg-clip-text text-transparent">Your battlefield.</span></h1>
          <p className="mt-6 max-w-xl text-base leading-7 text-slate-400 sm:text-lg">Challenge your friends, survive ridiculous party games, and put your university at the top of the leaderboard.</p>
          <div className="mt-8 flex flex-wrap gap-3">
            <a href="/games/dont-laugh" className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-violet-600 to-fuchsia-600 px-5 py-3.5 font-bold shadow-xl shadow-violet-950/40 transition hover:-translate-y-0.5"><Play size={17} fill="currentColor"/> Play now</a>
            <button onClick={() => setShowRoom(true)} className="inline-flex items-center gap-2 rounded-xl border border-white/15 bg-white/5 px-5 py-3.5 font-bold transition hover:bg-white/10"><Users size={17}/> Join a room</button>
          </div>
          <div className="mt-10 flex flex-wrap gap-x-8 gap-y-4 text-sm text-slate-400">
            <div className="flex items-center gap-2"><Gamepad2 size={17} className="text-violet-400"/> Solo + multiplayer</div>
            <div className="flex items-center gap-2"><Trophy size={17} className="text-amber-400"/> Campus rankings</div>
            <div className="flex items-center gap-2"><Zap size={17} className="text-cyan-300"/> Quick challenges</div>
          </div>
        </div>
        <div className="relative mx-auto w-full max-w-xl">
          <div className="absolute -inset-8 rounded-full bg-violet-600/20 blur-3xl"/>
          <div className="relative overflow-hidden rounded-[2rem] border border-white/10 bg-gradient-to-br from-[#28204a] via-[#171a31] to-[#101522] p-6 shadow-2xl shadow-black/40 sm:p-8">
            <div className="flex items-center justify-between"><span className="rounded-full border border-fuchsia-300/20 bg-fuchsia-300/10 px-3 py-1 text-[10px] font-black tracking-[.18em] text-fuchsia-200">LIVE CAMPUS SHOWDOWN</span><span className="flex items-center gap-1.5 text-xs text-emerald-300"><span className="h-2 w-2 rounded-full bg-emerald-400"/> Arena preview</span></div>
            <div className="py-10 text-center">
              <div className="mx-auto mb-5 grid h-32 w-32 place-items-center rounded-[2rem] border border-white/15 bg-gradient-to-br from-violet-500/30 to-fuchsia-500/20 shadow-inner shadow-white/10"><Laugh size={66} strokeWidth={1.4} className="text-fuchsia-200"/></div>
              <div className="text-3xl font-black tracking-tight">DON&apos;T LAUGH</div><p className="mt-2 text-sm text-slate-400">One challenge. No straight faces.</p>
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div className="rounded-2xl border border-white/10 bg-black/20 p-4"><div className="text-xs text-slate-500">MATCH FORMAT</div><div className="mt-1 font-bold">Solo / Party</div></div>
              <div className="rounded-2xl border border-white/10 bg-black/20 p-4"><div className="text-xs text-slate-500">PLAYERS</div><div className="mt-1 font-bold">Up to 8</div></div>
            </div>
            <div className="mt-4 flex items-center justify-between rounded-2xl bg-white/5 p-4"><div className="flex items-center gap-2 text-sm text-slate-300"><Flame size={17} className="text-orange-400"/> Campus rivalry starts here</div><Sparkles size={18} className="text-violet-300"/></div>
          </div>
        </div>
      </section>

      <section id="arena" className="mx-auto max-w-7xl px-5 py-12 lg:px-8">
        <div className="mb-7 flex flex-wrap items-end justify-between gap-4"><div><div className="text-xs font-black tracking-[.2em] text-violet-300">CHOOSE YOUR CHALLENGE</div><h2 className="mt-2 text-3xl font-black tracking-tight sm:text-4xl">Enter the arena</h2><p className="mt-2 text-sm text-slate-400">Play solo to sharpen your skills or bring your crew.</p></div><div className="flex rounded-xl border border-white/10 bg-white/5 p-1">{["For you","All games"].map(tab => <button key={tab} onClick={() => setActiveTab(tab)} className={`rounded-lg px-4 py-2 text-xs font-bold transition ${activeTab === tab ? "bg-white text-slate-950" : "text-slate-400 hover:text-white"}`}>{tab}</button>)}</div></div>
        <div className="grid gap-4 md:grid-cols-3">
          {modes.filter(m => activeTab === "All games" || m.id === "laugh").map(mode => { const Icon = mode.icon; return <article key={mode.id} className="group rounded-3xl border border-white/10 bg-[#111522]/90 p-5 transition hover:-translate-y-1 hover:border-violet-400/40 hover:bg-[#171d2d]"><div className="flex items-start justify-between"><div className={`grid h-14 w-14 place-items-center rounded-2xl ${mode.tone === "pink" ? "bg-pink-400/15 text-pink-300" : mode.tone === "cyan" ? "bg-cyan-400/15 text-cyan-300" : "bg-violet-400/15 text-violet-300"}`}><Icon size={27}/></div><span className="rounded-full border border-white/10 px-2.5 py-1 text-[9px] font-black tracking-wider text-slate-400">{mode.tag}</span></div><h3 className="mt-6 text-xl font-extrabold">{mode.title}</h3><p className="mt-2 min-h-10 text-sm leading-6 text-slate-400">{mode.description}</p><div className="mt-5 flex items-center justify-between border-t border-white/10 pt-4"><span className="text-xs text-slate-500">{mode.players}</span><button disabled={mode.id !== "laugh"} onClick={() => { router.push("/games/dont-laugh"); }} className="inline-flex items-center gap-1 text-sm font-bold text-violet-300 transition hover:text-white disabled:cursor-not-allowed disabled:text-slate-600">{mode.id === "laugh" ? mode.action : mode.action}<ChevronRight size={16}/></button></div></article>})}
        </div>
      </section>

      <section id="campus" className="mx-auto max-w-7xl px-5 py-12 lg:px-8">
        <div className="overflow-hidden rounded-3xl border border-violet-400/20 bg-gradient-to-br from-violet-950/70 via-[#17162d] to-[#111522] p-7 sm:p-10">
          <div className="grid items-center gap-8 md:grid-cols-[1fr_auto]"><div><div className="flex items-center gap-2 text-xs font-black tracking-[.2em] text-violet-300"><GraduationCap size={17}/> CAMPUS LEAGUE</div><h2 className="mt-3 max-w-2xl text-3xl font-black leading-tight sm:text-4xl">Your university deserves the crown.</h2><p className="mt-3 max-w-xl text-sm leading-6 text-slate-400">Every match can move your campus up the table. Rally your friends, represent your university, and climb the rankings.</p><button onClick={() => setNotice("Campus registration will open when accounts and campus verification are implemented.")} className="mt-6 inline-flex items-center gap-2 rounded-xl bg-white px-5 py-3 text-sm font-extrabold text-slate-950 transition hover:bg-violet-100">Explore campus league <ChevronRight size={16}/></button></div><div className="mx-auto grid h-36 w-36 place-items-center rounded-full border border-violet-300/20 bg-violet-400/10 sm:h-44 sm:w-44"><div className="grid h-24 w-24 place-items-center rounded-full bg-gradient-to-br from-amber-300 to-orange-500 text-slate-950 shadow-xl shadow-orange-950/40 sm:h-28 sm:w-28"><Crown size={52}/></div></div></div>
        </div>
      </section>

      <section id="leaderboard" className="mx-auto max-w-7xl px-5 py-12 lg:px-8">
        <div className="mb-6 flex items-center gap-3"><div className="grid h-11 w-11 place-items-center rounded-xl bg-amber-400/10 text-amber-300"><Trophy size={22}/></div><div><h2 className="text-2xl font-black">Campus leaderboard</h2><p className="text-sm text-slate-500">Live campus rankings based on saved player results.</p></div></div>
<div className="overflow-hidden rounded-2xl border border-white/10 bg-[#111522]">
          {leaderboardLoading ? <p className="px-5 py-8 text-center text-sm text-slate-500">Loading live campus standings…</p> : campusStandings.length ? campusStandings.map((row,i) => <div key={row.campus_name} className="flex items-center gap-4 border-b border-white/5 px-5 py-4 last:border-0"><div className={i === 0 ? "w-7 text-center text-sm font-black text-amber-300" : "w-7 text-center text-sm font-black text-slate-500"}>{String(i+1).padStart(2,"0")}</div><div className={i === 0 ? "grid h-10 w-10 place-items-center rounded-xl bg-amber-400/15 text-xs font-black text-amber-300" : "grid h-10 w-10 place-items-center rounded-xl bg-white/5 text-xs font-black text-slate-300"}>{row.campus_name.split(/\s+/).slice(0,2).map(word=>word[0]).join("").toUpperCase()}</div><div className="flex-1"><div className="text-sm font-bold">{row.campus_name}</div><div className="mt-0.5 text-[10px] text-slate-500">{row.player_count} player{row.player_count === 1 ? "" : "s"}</div></div><div className="text-sm font-black tabular-nums text-violet-300">{row.total_points.toLocaleString()} <span className="text-[10px] font-medium text-slate-500">PTS</span></div></div>) : <p className="px-5 py-8 text-center text-sm text-slate-500">No campus scores yet. Create an account, add your university and start playing.</p>}
        </div>
      </section>

      <footer className="mt-12 border-t border-white/10 px-5 py-8 text-center text-xs text-slate-600">© {new Date().getFullYear()} Campus Wars. Built for the competitive spirit.</footer>

      {notice && <div role="status" className="fixed bottom-5 left-1/2 z-40 w-[calc(100%-2rem)] max-w-lg -translate-x-1/2 rounded-2xl border border-violet-300/20 bg-[#1a1d2d] p-4 text-sm text-slate-200 shadow-2xl"><div className="flex items-start justify-between gap-4"><p>{notice}</p><button aria-label="Dismiss" onClick={() => setNotice("")} className="text-slate-400 hover:text-white">✕</button></div></div>}

      {showRoom && <div className="fixed inset-0 z-50 grid place-items-center bg-black/70 p-4 backdrop-blur-sm"><div className="w-full max-w-md rounded-3xl border border-white/10 bg-[#151a29] p-6 shadow-2xl"><div className="flex items-center justify-between"><h3 className="text-xl font-black">Join a party room</h3><button onClick={() => {setShowRoom(false);setNotice("");}} className="text-slate-400 hover:text-white">✕</button></div><p className="mt-2 text-sm text-slate-400">Enter the room code shared by your friend.</p><input value={roomCode} onChange={e => setRoomCode(e.target.value)} placeholder="e.g. W4RS24" maxLength={6} className="mt-5 w-full rounded-xl border border-white/10 bg-black/20 px-4 py-3 font-mono text-lg uppercase tracking-[.2em] outline-none focus:border-violet-400"/><button onClick={() => void joinRoom()} className="mt-3 w-full rounded-xl bg-violet-600 px-4 py-3 font-bold transition hover:bg-violet-500">Join room</button><button onClick={() => void createRoom()} className="mt-2 w-full rounded-xl border border-white/10 bg-white/5 px-4 py-3 font-bold transition hover:bg-white/10">Create a new room</button></div></div>}
    </main>
  );
}
