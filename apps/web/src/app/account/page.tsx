"use client";

import { FormEvent, useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { ArrowLeft, GraduationCap, LockKeyhole, UserRound } from "lucide-react";
import { saveTokens, getAccessToken } from "@/lib/auth";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

type Mode = "login" | "register";

export default function AccountPage() {
  const router = useRouter();
  const [mode, setMode] = useState<Mode>("login");
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [campus, setCampus] = useState("");
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (getAccessToken()) setMessage("You already have a saved sign-in on this device.");
  }, []);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setMessage("");
    try {
      if (mode === "register") {
        const registration = await fetch(`${API_URL}/api/games/register/`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ username: username.trim(), email: email.trim(), password, campus_name: campus.trim() }),
        });
        const data = await registration.json();
        if (!registration.ok) throw new Error(Object.values(data).flat().join(" "));
      }

      const login = await fetch(`${API_URL}/api/auth/token/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username: username.trim(), password }),
      });
      const tokens = await login.json();
      if (!login.ok) throw new Error(tokens.detail ?? "Sign in failed. Check your username and password.");
      saveTokens(tokens.access, tokens.refresh);
      router.push("/");
    } catch (error) {
      setMessage(error instanceof Error ? error.message : "Something went wrong. Please try again.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="min-h-screen px-4 py-8 sm:px-6">
      <div className="mx-auto max-w-md">
        <Link href="/" className="inline-flex items-center gap-2 text-sm font-semibold text-slate-400 hover:text-white"><ArrowLeft size={17}/> Back to Campus Wars</Link>
        <section className="mt-8 rounded-3xl border border-white/10 bg-[#111522] p-6 shadow-2xl sm:p-8">
          <div className="mx-auto grid h-14 w-14 place-items-center rounded-2xl bg-violet-400/10 text-violet-200"><GraduationCap size={29}/></div>
          <h1 className="mt-5 text-center text-2xl font-black">{mode === "login" ? "Welcome back" : "Join Campus Wars"}</h1>
          <p className="mt-2 text-center text-sm text-slate-400">{mode === "login" ? "Sign in to save your scores and represent your campus." : "Create your player account and start building your campus record."}</p>
          <div className="mt-6 grid grid-cols-2 rounded-xl bg-black/20 p-1">
            <button type="button" onClick={() => {setMode("login");setMessage("");}} className={`rounded-lg py-2.5 text-sm font-bold ${mode === "login" ? "bg-violet-600 text-white" : "text-slate-400"}`}>Sign in</button>
            <button type="button" onClick={() => {setMode("register");setMessage("");}} className={`rounded-lg py-2.5 text-sm font-bold ${mode === "register" ? "bg-violet-600 text-white" : "text-slate-400"}`}>Create account</button>
          </div>
          <form onSubmit={submit} className="mt-6 space-y-4">
            <label className="block text-sm font-semibold text-slate-300">Username
              <span className="mt-2 flex items-center gap-2 rounded-xl border border-white/10 bg-black/20 px-3"><UserRound size={17} className="text-slate-500"/><input required autoComplete="username" value={username} onChange={e=>setUsername(e.target.value)} className="w-full bg-transparent py-3 outline-none" placeholder="Your username"/></span>
            </label>
            {mode === "register" && <>
              <label className="block text-sm font-semibold text-slate-300">Email address<input required type="email" autoComplete="email" value={email} onChange={e=>setEmail(e.target.value)} className="mt-2 w-full rounded-xl border border-white/10 bg-black/20 px-3 py-3 outline-none focus:border-violet-400" placeholder="you@example.com"/></label>
              <label className="block text-sm font-semibold text-slate-300">University / campus <span className="font-normal text-slate-500">(optional)</span>
                <span className="mt-2 flex items-center gap-2 rounded-xl border border-white/10 bg-black/20 px-3"><GraduationCap size={17} className="text-slate-500"/><input value={campus} onChange={e=>setCampus(e.target.value)} className="w-full bg-transparent py-3 outline-none" placeholder="e.g. Makerere University"/></span>
              </label>
            </>}
            <label className="block text-sm font-semibold text-slate-300">Password
              <span className="mt-2 flex items-center gap-2 rounded-xl border border-white/10 bg-black/20 px-3"><LockKeyhole size={17} className="text-slate-500"/><input required type="password" minLength={8} autoComplete={mode === "login" ? "current-password" : "new-password"} value={password} onChange={e=>setPassword(e.target.value)} className="w-full bg-transparent py-3 outline-none" placeholder="Your password"/></span>
            </label>
            {message && <p role="status" className="rounded-xl border border-rose-300/20 bg-rose-400/10 p-3 text-sm text-rose-200">{message}</p>}
            <button disabled={busy} className="w-full rounded-xl bg-gradient-to-r from-violet-600 to-fuchsia-600 px-5 py-3.5 font-black transition hover:brightness-110 disabled:opacity-50">{busy ? "Please wait…" : mode === "login" ? "Sign in" : "Create account"}</button>
          </form>
          <p className="mt-5 text-center text-xs leading-5 text-slate-500">Your account is used to save game results and build player and campus rankings.</p>
        </section>
      </div>
    </main>
  );
}
