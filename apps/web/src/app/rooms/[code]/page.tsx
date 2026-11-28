"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { getAccessToken } from "@/lib/auth";
import { ArrowLeft, Check, Copy, Crown, Users } from "lucide-react";
import { authenticatedFetch } from "@/lib/auth";

type Room = {
  code: string;
  status: "waiting" | "playing" | "completed";
  max_players: number;
  host_username: string;
  players: string[];
  player_count: number;
  ready_players: string[];
  current_username: string | null;
};

export default function RoomPage() {
  const params = useParams<{ code: string }>();
  const router = useRouter();
  const code = params.code.toUpperCase();
  const [room, setRoom] = useState<Room | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [copied, setCopied] = useState(false);
  const [socketConnected, setSocketConnected] = useState(false);

  const loadRoom = useCallback(async () => {
    try {
      const response = await authenticatedFetch("/api/games/rooms/" + code + "/");
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail ?? "This room is unavailable.");
      setRoom(data as Room);
      setError("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unable to load this room.");
    } finally {
      setLoading(false);
    }
  }, [code]);

  useEffect(() => {
    const initial = window.setTimeout(() => void loadRoom(), 0);
    const interval = window.setInterval(() => void loadRoom(), 5000);
    const token = getAccessToken();
    if (!token) {
      setError("Sign in to connect to this room.");
      return () => { window.clearTimeout(initial); window.clearInterval(interval); };
    }
    const socketUrl = process.env.NEXT_PUBLIC_API_URL?.replace(/^http/, "ws") ?? "ws://localhost:8000";
    const socket = new WebSocket(socketUrl + "/ws/rooms/" + code + "/");
    socket.onopen = () => {
      setSocketConnected(true);
      socket.send(JSON.stringify({ type: "auth", token }));
    };
    socket.onmessage = (event) => {
      const data = JSON.parse(event.data) as Partial<Room> & { type?: string; message?: string };
      if (data.type === "room.state") {
        setRoom((current) => current ? { ...current, ...data } as Room : current);
      } else if (data.type === "auth.error" || data.type === "room.error") {
        setError(data.message ?? "Room connection failed.");
      }
    };
    socket.onclose = () => setSocketConnected(false);
    socket.onerror = () => setSocketConnected(false);
    const closeSocket = () => socket.close();
    window.addEventListener("beforeunload", closeSocket);
    return () => {
      window.clearTimeout(initial);
      window.clearInterval(interval);
      window.removeEventListener("beforeunload", closeSocket);
      socket.close();
    };
  }, [loadRoom, code]);

  function sendRoomEvent(type: "player.ready" | "game.start", ready?: boolean) {
    const token = getAccessToken();
    if (!token) { router.push("/account"); return; }
    // The room socket authenticates with the current access token on connection.
    const socketUrl = process.env.NEXT_PUBLIC_API_URL?.replace(/^http/, "ws") ?? "ws://localhost:8000";
    const socket = new WebSocket(socketUrl + "/ws/rooms/" + code + "/");
    socket.onopen = () => {
      socket.send(JSON.stringify({ type: "auth", token }));
      window.setTimeout(() => {
        if (type === "player.ready") socket.send(JSON.stringify({ type, ready }));
        else socket.send(JSON.stringify({ type }));
        window.setTimeout(() => socket.close(), 500);
      }, 150);
    };
  }

  async function copyInvite() {
    try {
      await navigator.clipboard.writeText(window.location.origin + "/rooms/" + code);
      setCopied(true);
      window.setTimeout(() => setCopied(false), 1800);
    } catch {
      setError("Copy is unavailable on this browser. Share the room code: " + code);
    }
  }

  return (
    <main className="min-h-screen px-4 py-8 sm:px-6">
      <div className="mx-auto max-w-2xl">
        <Link href="/" className="inline-flex items-center gap-2 text-sm font-semibold text-slate-400 hover:text-white"><ArrowLeft size={17}/> Back to lobby</Link>
        <section className="mt-8 overflow-hidden rounded-3xl border border-white/10 bg-[#111522] shadow-2xl">
          <div className="bg-gradient-to-r from-violet-950/80 to-fuchsia-950/40 px-6 py-8 sm:px-9">
            <p className="text-xs font-black tracking-[.2em] text-fuchsia-300">CAMPUS WARS · PARTY ROOM</p>
            <h1 className="mt-2 text-3xl font-black">Your room is ready</h1>
            <p className="mt-2 text-sm text-slate-400">Invite your friends to join the showdown.</p>
            <div className="mt-6 flex flex-wrap items-center gap-3">
              <div className="rounded-xl border border-white/10 bg-black/20 px-5 py-3 font-mono text-2xl font-black tracking-[.3em]">{code}</div>
              <button onClick={() => void copyInvite()} className="inline-flex items-center gap-2 rounded-xl bg-white px-4 py-3 text-sm font-bold text-slate-950">{copied ? <Check size={17}/> : <Copy size={17}/>} {copied ? "Copied" : "Copy invite"}</button>
            </div>
          </div>
          <div className="p-6 sm:p-9">
            {loading && <p className="py-8 text-center text-sm text-slate-400">Loading room…</p>}
            {error && <div role="alert" className="rounded-xl border border-rose-300/20 bg-rose-400/10 p-4 text-sm text-rose-200">{error}<button onClick={() => router.push("/")} className="ml-2 underline">Return to lobby</button></div>}
            {room && <>
              <div className="flex items-center justify-between gap-3">
                <div className="flex items-center gap-2 text-sm font-bold"><Users size={18} className="text-violet-300"/> Players in room</div>
                <span className="rounded-full bg-emerald-400/10 px-3 py-1 text-xs font-bold text-emerald-300">{room.player_count} / {room.max_players} joined</span>
              </div>
              <div className="mt-4 space-y-2">
                {room.players.map((player) => <div key={player} className="flex items-center gap-3 rounded-xl border border-white/5 bg-white/[.03] px-4 py-3"><div className="grid h-9 w-9 place-items-center rounded-full bg-violet-400/15 text-sm font-black text-violet-200">{player.slice(0,1).toUpperCase()}</div><span className="flex-1 text-sm font-bold">{player}</span>{room.ready_players.includes(player) && <span className="text-[10px] font-black tracking-wider text-emerald-300">READY</span>}{player === room.host_username && <span className="inline-flex items-center gap-1 text-[10px] font-black tracking-wider text-amber-300"><Crown size={13}/> HOST</span>}</div>)}
              </div>
              <div className="mt-6 rounded-2xl border border-violet-300/10 bg-violet-300/5 p-4">
                <p className="text-sm font-bold">{room.status === "waiting" ? "Waiting for your crew" : room.status === "playing" ? "Match in progress" : "Match completed"}</p>
                <p className="mt-1 text-xs leading-5 text-slate-400">{socketConnected ? "Live room connection active. Player readiness updates instantly." : "Connecting to the live room service…"} The host can start when at least two players have joined and everyone is ready.</p>
                {room.status === "waiting" && <div className="mt-4 flex flex-wrap gap-3"><button disabled={!socketConnected} onClick={() => sendRoomEvent("player.ready", !room.ready_players.includes(room.current_username ?? ""))} className="rounded-xl border border-emerald-300/20 bg-emerald-400/10 px-4 py-3 text-sm font-bold text-emerald-200 disabled:opacity-40">{room.ready_players.includes(room.current_username ?? "") ? "Cancel ready" : "I am ready"}</button>{room.current_username === room.host_username && <button disabled={!socketConnected || room.player_count < 2 || room.ready_players.length !== room.player_count} onClick={() => sendRoomEvent("game.start")} className="rounded-xl bg-violet-600 px-4 py-3 text-sm font-black disabled:opacity-40">Start match</button>}</div>}
                {room.status === "playing" && <p className="mt-4 rounded-xl bg-violet-400/10 p-3 text-sm font-bold text-violet-200">Match started. The synchronized game round screen is coming next.</p>}
              </div>
            </>}
          </div>
        </section>
      </div>
    </main>
  );
}
