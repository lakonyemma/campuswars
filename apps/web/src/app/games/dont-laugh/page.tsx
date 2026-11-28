"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { authenticatedFetch, getAccessToken } from "@/lib/auth";
import Link from "next/link";
import { ArrowLeft, Clock3, Laugh, RotateCcw, ShieldCheck, Sparkles, Trophy, X } from "lucide-react";

type Challenge = {
  id: number;
  title: string;
  prompt: string;
  category: string;
  difficulty: "easy" | "medium" | "hard";
  time_limit_seconds: number;
};

type Phase = "loading" | "ready" | "playing" | "round-result" | "complete" | "error";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
const ROUNDS_PER_GAME = 5;

const categoryLabels: Record<string, string> = {
  one_liner: "ONE-LINER",
  riddle: "RIDDLE",
  scenario: "FUNNY SCENARIO",
  campus: "CAMPUS LIFE",
};

export default function DontLaughPage() {
  const [challenges, setChallenges] = useState<Challenge[]>([]);
  const [rounds, setRounds] = useState<Challenge[]>([]);
  const [phase, setPhase] = useState<Phase>("loading");
  const [roundIndex, setRoundIndex] = useState(0);
  const [secondsLeft, setSecondsLeft] = useState(15);
  const [score, setScore] = useState(0);
  const [survived, setSurvived] = useState(0);
  const [lastSurvived, setLastSurvived] = useState<boolean | null>(null);
  const [error, setError] = useState("");
  const [saveMessage, setSaveMessage] = useState("");
  const saveStarted = useRef(false);

  const loadChallenges = useCallback(async (): Promise<Challenge[]> => {
    const response = await fetch(`${API_URL}/api/games/challenges/`, { cache: "no-store" });
    if (!response.ok) throw new Error("The challenge service could not be reached.");
    const data: Challenge[] = await response.json();
    if (data.length < ROUNDS_PER_GAME) {
      throw new Error("The challenge deck needs at least five active prompts. Run the seed_challenges command on the API.");
    }
    return data;
  }, []);

  const showLoadError = useCallback(() => {
    setError("We couldn't load the challenge deck. Make sure the Django API is running and the starter challenges have been seeded.");
    setPhase("error");
  }, []);

  const retryChallenges = async () => {
    setPhase("loading");
    try {
      const data = await loadChallenges();
      setChallenges(data);
      setPhase("ready");
    } catch {
      showLoadError();
    }
  };

  useEffect(() => {
    let active = true;
    loadChallenges()
      .then((data) => {
        if (active) {
          setChallenges(data);
          setPhase("ready");
        }
      })
      .catch(() => {
        if (active) showLoadError();
      });
    return () => {
      active = false;
    };
  }, [loadChallenges, showLoadError]);

  useEffect(() => {
    if (phase !== "playing") return;
    const timer = window.setTimeout(() => {
      if (secondsLeft <= 1) {
        setLastSurvived(true);
        setSurvived((value) => value + 1);
        setScore((value) => value + 100);
        setPhase("round-result");
      } else {
        setSecondsLeft((value) => value - 1);
      }
    }, 1000);
    return () => window.clearTimeout(timer);
  }, [phase, secondsLeft]);

  const startGame = () => {
    const selected = [...challenges].sort(() => Math.random() - 0.5).slice(0, ROUNDS_PER_GAME);
    setRounds(selected);
    setRoundIndex(0);
    setScore(0);
    setSurvived(0);
    setLastSurvived(null);
    setSaveMessage("");
    saveStarted.current = false;
    setSecondsLeft(selected[0].time_limit_seconds);
    setPhase("playing");
  };

  const submitRound = (didSurvive: boolean) => {
    if (phase !== "playing") return;
    setLastSurvived(didSurvive);
    if (didSurvive) {
      setSurvived((value) => value + 1);
      setScore((value) => value + 100);
    }
    setPhase("round-result");
  };

  const continueGame = () => {
    if (roundIndex + 1 >= rounds.length) {
      setPhase("complete");
      if (!saveStarted.current) {
        saveStarted.current = true;
        if (!getAccessToken()) {
          setSaveMessage("Sign in to save this result to your player profile and campus leaderboard.");
        } else {
          void authenticatedFetch("/api/games/results/", {
            method: "POST",
            body: JSON.stringify({ game_code: "dont_laugh", rounds_played: rounds.length, rounds_survived: survived }),
          }).then((response) => {
            if (!response.ok) throw new Error("Your score could not be saved.");
            setSaveMessage("Your score has been saved to your player record.");
          }).catch(() => setSaveMessage("We couldn't save your score. Sign in again and try another match."));
        }
      }
      return;
    }
    const nextIndex = roundIndex + 1;
    setRoundIndex(nextIndex);
    setSecondsLeft(rounds[nextIndex].time_limit_seconds);
    setLastSurvived(null);
    setPhase("playing");
  };

  const current = rounds[roundIndex];
  const progress = phase === "complete" ? 100 : rounds.length ? (roundIndex / rounds.length) * 100 : 0;

  return (
    <main className="min-h-screen px-4 py-6 sm:px-6 sm:py-10">
      <div className="mx-auto max-w-3xl">
        <header className="mb-8 flex items-center justify-between">
          <Link href="/" className="inline-flex items-center gap-2 text-sm font-semibold text-slate-400 transition hover:text-white">
            <ArrowLeft size={17} /> Back to Campus Wars
          </Link>
          <div className="flex items-center gap-2 rounded-full border border-fuchsia-300/20 bg-fuchsia-300/10 px-3 py-1.5 text-xs font-black tracking-wider text-fuchsia-200">
            <Laugh size={15} /> SOLO ARENA
          </div>
        </header>

        <section className="overflow-hidden rounded-[2rem] border border-white/10 bg-[#111522] shadow-2xl shadow-black/30">
          <div className="border-b border-white/10 bg-gradient-to-r from-violet-950/80 via-fuchsia-950/40 to-[#111522] px-6 py-7 sm:px-9">
            <div className="flex items-center justify-between gap-4">
              <div>
                <p className="text-xs font-black tracking-[.22em] text-fuchsia-300">CAMPUS WARS · GAME 001</p>
                <h1 className="mt-2 text-3xl font-black tracking-tight sm:text-4xl">Don&apos;t Laugh</h1>
                <p className="mt-2 text-sm text-slate-400">Five rounds. Keep your face straight. Earn your points.</p>
              </div>
              <div className="hidden h-16 w-16 place-items-center rounded-2xl border border-white/10 bg-white/5 text-fuchsia-200 sm:grid">
                <Laugh size={34} />
              </div>
            </div>
            {rounds.length > 0 && (
              <div className="mt-7">
                <div className="mb-2 flex justify-between text-xs font-semibold text-slate-400">
                  <span>{phase === "complete" ? "GAME COMPLETE" : `ROUND ${Math.min(roundIndex + 1, rounds.length)} OF ${rounds.length}`}</span>
                  <span>{score} PTS</span>
                </div>
                <div className="h-2 overflow-hidden rounded-full bg-black/30">
                  <div className="h-full rounded-full bg-gradient-to-r from-violet-400 to-fuchsia-400 transition-all" style={{ width: `${progress}%` }} />
                </div>
              </div>
            )}
          </div>

          <div className="px-6 py-8 sm:px-9 sm:py-10">
            {phase === "loading" && <div className="py-16 text-center text-slate-400">Loading the challenge deck…</div>}

            {phase === "error" && (
              <div className="py-10 text-center">
                <div className="mx-auto grid h-14 w-14 place-items-center rounded-2xl bg-rose-400/10 text-rose-300"><X size={26} /></div>
                <h2 className="mt-5 text-xl font-black">Arena unavailable</h2>
                <p className="mx-auto mt-2 max-w-md text-sm leading-6 text-slate-400">{error}</p>
                <button onClick={() => void retryChallenges()} className="mt-6 rounded-xl bg-violet-600 px-5 py-3 text-sm font-bold transition hover:bg-violet-500">Try again</button>
              </div>
            )}

            {phase === "ready" && (
              <div className="py-8 text-center">
                <div className="mx-auto grid h-20 w-20 place-items-center rounded-3xl bg-fuchsia-400/10 text-fuchsia-200"><Laugh size={42} /></div>
                <h2 className="mt-6 text-2xl font-black">Think you can keep a straight face?</h2>
                <p className="mx-auto mt-3 max-w-md text-sm leading-6 text-slate-400">You&apos;ll face five random prompts. Each round gives you a short window to hold your laugh. Be honest: your score is your survival streak.</p>
                <div className="mx-auto mt-7 grid max-w-sm grid-cols-3 gap-3">
                  <div className="rounded-2xl bg-white/5 p-3"><Sparkles className="mx-auto text-violet-300" size={19}/><p className="mt-2 text-lg font-black">5</p><p className="text-[10px] text-slate-500">ROUNDS</p></div>
                  <div className="rounded-2xl bg-white/5 p-3"><Clock3 className="mx-auto text-cyan-300" size={19}/><p className="mt-2 text-lg font-black">15s</p><p className="text-[10px] text-slate-500">PER ROUND</p></div>
                  <div className="rounded-2xl bg-white/5 p-3"><Trophy className="mx-auto text-amber-300" size={19}/><p className="mt-2 text-lg font-black">500</p><p className="text-[10px] text-slate-500">MAX POINTS</p></div>
                </div>
                <button onClick={startGame} className="mt-8 inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-violet-600 to-fuchsia-600 px-7 py-4 font-black shadow-lg shadow-violet-950/40 transition hover:-translate-y-0.5"><Laugh size={19}/> Start solo game</button>
              </div>
            )}

            {phase === "playing" && current && (
              <div className="text-center">
                <div className="mx-auto flex max-w-xs items-center justify-between">
                  <span className="rounded-full border border-violet-300/20 bg-violet-300/10 px-3 py-1.5 text-[10px] font-black tracking-wider text-violet-200">{categoryLabels[current.category] ?? current.category.toUpperCase()}</span>
                  <span className={`inline-flex items-center gap-2 rounded-full px-3 py-1.5 font-mono text-sm font-black ${secondsLeft <= 5 ? "bg-rose-400/10 text-rose-300" : "bg-white/5 text-slate-200"}`}><Clock3 size={15}/>{secondsLeft}s</span>
                </div>
                <p className="mt-10 text-xs font-black tracking-[.2em] text-slate-500">{current.title}</p>
                <div className="mx-auto mt-4 flex min-h-48 max-w-xl items-center justify-center rounded-3xl border border-white/10 bg-gradient-to-br from-violet-500/10 to-fuchsia-500/10 p-7 sm:p-10">
                  <p className="text-xl font-bold leading-relaxed sm:text-2xl">{current.prompt}</p>
                </div>
                <p className="mt-6 text-sm text-slate-400">Be honest. Did you manage to keep a straight face?</p>
                <div className="mt-5 grid gap-3 sm:grid-cols-2">
                  <button onClick={() => submitRound(true)} className="rounded-xl border border-emerald-300/20 bg-emerald-400/10 px-5 py-4 font-extrabold text-emerald-200 transition hover:bg-emerald-400/20"><ShieldCheck className="mr-2 inline" size={19}/> I survived (+100)</button>
                  <button onClick={() => submitRound(false)} className="rounded-xl border border-rose-300/20 bg-rose-400/10 px-5 py-4 font-extrabold text-rose-200 transition hover:bg-rose-400/20"><Laugh className="mr-2 inline" size={19}/> I laughed (0)</button>
                </div>
              </div>
            )}

            {phase === "round-result" && current && (
              <div className="py-8 text-center">
                <div className={`mx-auto grid h-20 w-20 place-items-center rounded-3xl ${lastSurvived ? "bg-emerald-400/10 text-emerald-300" : "bg-rose-400/10 text-rose-300"}`}>{lastSurvived ? <ShieldCheck size={42}/> : <Laugh size={42}/>}</div>
                <h2 className="mt-6 text-2xl font-black">{lastSurvived ? "Stone-cold focus!" : "The laugh got you!"}</h2>
                <p className="mt-2 text-sm text-slate-400">{lastSurvived ? "You kept your composure. 100 points earned." : "No points this round. Reset and come back stronger."}</p>
                <button onClick={continueGame} className="mt-8 rounded-xl bg-violet-600 px-7 py-3.5 font-bold transition hover:bg-violet-500">{roundIndex + 1 === rounds.length ? "See my results" : "Next round"}</button>
              </div>
            )}

            {phase === "complete" && (
              <div className="py-8 text-center">
                <div className="mx-auto grid h-20 w-20 place-items-center rounded-3xl bg-amber-400/10 text-amber-300"><Trophy size={42}/></div>
                <p className="mt-6 text-xs font-black tracking-[.22em] text-amber-300">SOLO ARENA COMPLETE</p>
                <h2 className="mt-2 text-5xl font-black tracking-tight">{score}<span className="ml-2 text-lg text-slate-500">PTS</span></h2>
                <p className="mt-3 text-slate-300">You survived {survived} out of {rounds.length} rounds.</p>
                {saveMessage && <p role="status" className="mx-auto mt-4 max-w-md text-sm text-violet-200">{saveMessage} {!getAccessToken() && <Link href="/account" className="font-bold underline underline-offset-4">Sign in / create account</Link>}</p>}
                {getAccessToken() && <p className="mt-2 text-xs text-slate-500">Your result is submitted to your account.</p>}
                <p className="mt-2 text-sm text-slate-500">{score === 500 ? "Unshakeable! The campus champion has arrived." : score >= 300 ? "Impressive composure. You're climbing the ranks." : "Practice makes perfect. Challenge yourself again."}</p>
                <div className="mt-8 flex flex-wrap justify-center gap-3">
                  <button onClick={startGame} className="inline-flex items-center gap-2 rounded-xl bg-violet-600 px-5 py-3.5 font-bold transition hover:bg-violet-500"><RotateCcw size={17}/> Play again</button>
                  <Link href="/" className="rounded-xl border border-white/10 bg-white/5 px-5 py-3.5 font-bold text-slate-200 transition hover:bg-white/10">Return to lobby</Link>
                </div>
              </div>
            )}
          </div>
        </section>
        <p className="mt-5 text-center text-xs leading-5 text-slate-600">Solo Arena · Sign in to save results and appear on the player leaderboard.</p>
      </div>
    </main>
  );
}
