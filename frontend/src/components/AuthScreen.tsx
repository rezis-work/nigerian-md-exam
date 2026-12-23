"use client";

import React, { useState } from "react";
import {
  ArrowRight,
  Brain,
  CheckCircle2,
  ClipboardList,
  GraduationCap,
  Image as ImageIcon,
  Layers,
  Loader2,
  Lock,
  Mail,
  School,
  Stethoscope,
  User,
  Users,
} from "lucide-react";
import { api } from "@/lib/api";
import type { ExamTrack, TrackId, UserProfile } from "@/lib/types";

interface Props {
  tracks: ExamTrack[];
  onAuthenticated: (user: UserProfile) => void;
}

const HIGHLIGHTS = [
  {
    icon: <Users className="h-4 w-4 text-emerald-600" />,
    title: "Your Personal 3-Agent Mentorship Council",
    desc: "Dr. Ada, Prof. Emeka & Tunde remember your mistakes, debate your weak topics, and coach you 1-on-1.",
  },
  {
    icon: <ClipboardList className="h-4 w-4 text-sky-600" />,
    title: "Adaptive CBT Bank + Fresh AI Drills",
    desc: "Level 1–3 SBA MCQs across MDCN, MBBS & Primaries that adapt continuously to your missed questions.",
  },
  {
    icon: <ImageIcon className="h-4 w-4 text-indigo-600" />,
    title: "30 MDCN Picture Test & 24 OSCE Stations",
    desc: "Full 5-minute rotating circuits with Nigerian checklists, ECG/X-ray zoom plates & critical safety gates.",
  },
  {
    icon: <Layers className="h-4 w-4 text-amber-600" />,
    title: "Private PDF Library & Spaced Flashcards",
    desc: "Upload your own ward handouts privately, chat with the AI Study Tutor, and build your personal deck.",
  },
];

export function AuthScreen({ tracks, onAuthenticated }: Props) {
  const [mode, setMode] = useState<"register" | "login">("register");
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [school, setSchool] = useState("");
  const [trackId, setTrackId] = useState<TrackId>("mdcn");
  const [subTrackId, setSubTrackId] = useState<string>("mdcn_medical");

  const [submitting, setSubmitting] = useState(false);
  const [demoLoading, setDemoLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const selectedTrack = tracks.find((t) => t.id === trackId) || tracks[0];

  const handleTrackChange = (nextTrack: TrackId) => {
    setTrackId(nextTrack);
    const found = tracks.find((t) => t.id === nextTrack);
    if (found && found.sub_tracks.length > 0) {
      setSubTrackId(found.sub_tracks[0].id);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      if (mode === "register") {
        const res = await api.register({
          full_name: fullName.trim(),
          email: email.trim(),
          password,
          active_track: trackId,
          active_sub_track: subTrackId,
          school_or_country: school.trim(),
        });
        onAuthenticated(res.user);
      } else {
        const res = await api.login(email.trim(), password);
        onAuthenticated(res.user);
      }
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Authentication failed. Please try again.");
    } finally {
      setSubmitting(false);
    }
  };

  const handleDemo = async () => {
    setError(null);
    setDemoLoading(true);
    try {
      const res = await api.demoLogin();
      onAuthenticated(res.user);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Could not load demo account.");
    } finally {
      setDemoLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 via-emerald-50/40 to-sky-50/40 flex items-center justify-center p-4 sm:p-6">
      <div className="max-w-5xl w-full grid grid-cols-1 lg:grid-cols-12 gap-6 items-stretch">
        {/* Left Clinical Value Proposition */}
        <div className="lg:col-span-6 bg-slate-900 text-white rounded-3xl p-7 sm:p-9 flex flex-col justify-between gap-6 shadow-xl">
          <div className="space-y-5">
            <div className="flex items-center gap-3">
              <div className="h-11 w-11 rounded-2xl bg-emerald-500 text-white flex items-center justify-center shadow-sm">
                <GraduationCap className="h-6 w-6" />
              </div>
              <div>
                <div className="text-xl font-extrabold tracking-tight">
                  MedPrep <span className="text-emerald-400">NG</span>
                </div>
                <div className="text-xs text-slate-400">Nigerian Medical Exam AI Preparation Platform</div>
              </div>
            </div>

            <div className="space-y-2.5">
              <span className="inline-flex items-center gap-1.5 rounded-full bg-emerald-500/15 border border-emerald-400/30 px-3 py-1 text-[11px] font-bold text-emerald-300">
                <Stethoscope className="h-3.5 w-3.5" />
                MDCN Licensing • MBBS (2nd/3rd/Final) • Residency Primaries
              </span>
              <h1 className="text-2xl sm:text-3xl font-extrabold leading-tight tracking-tight">
                Your Personal AI Medical Study Workspace — Built for Nigeria.
              </h1>
              <p className="text-xs sm:text-sm text-slate-300 leading-relaxed">
                Every student gets a private, dedicated profile starting from Level 0—with persistent memory mentors, personalized tests, private PDF uploads, and real exam simulations grounded in Nigerian FMOH &amp; NCDC guidelines.
              </p>
            </div>

            <div className="space-y-3 pt-1">
              {HIGHLIGHTS.map((h, i) => (
                <div key={i} className="flex items-start gap-3 rounded-2xl bg-white/5 border border-white/10 p-3.5">
                  <div className="p-2 rounded-xl bg-white/10 shrink-0">{h.icon}</div>
                  <div>
                    <div className="text-xs font-bold text-white">{h.title}</div>
                    <p className="text-[11px] text-slate-300 mt-0.5 leading-relaxed">{h.desc}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="flex items-center gap-2 text-[11px] text-slate-400 pt-2 border-t border-white/10">
            <CheckCircle2 className="h-3.5 w-3.5 text-emerald-400 shrink-0" />
            100% isolated per-student progress, mentor memory, flashcards &amp; uploaded study PDFs
          </div>
        </div>

        {/* Right Student Sign Up / Sign In Card */}
        <div className="lg:col-span-6 bg-white rounded-3xl border border-slate-200 p-7 sm:p-9 shadow-sm flex flex-col justify-between gap-6">
          <div className="space-y-5">
            {/* Mode Switcher */}
            <div className="grid grid-cols-2 rounded-2xl bg-slate-100 p-1 border border-slate-200">
              <button
                type="button"
                onClick={() => {
                  setMode("register");
                  setError(null);
                }}
                className={`rounded-xl py-2.5 text-xs font-bold transition-all ${
                  mode === "register"
                    ? "bg-white text-slate-900 shadow-2xs"
                    : "text-slate-600 hover:text-slate-900"
                }`}
              >
                Create Student Account
              </button>
              <button
                type="button"
                onClick={() => {
                  setMode("login");
                  setError(null);
                }}
                className={`rounded-xl py-2.5 text-xs font-bold transition-all ${
                  mode === "login"
                    ? "bg-white text-slate-900 shadow-2xs"
                    : "text-slate-600 hover:text-slate-900"
                }`}
              >
                Sign In
              </button>
            </div>

            <div>
              <h2 className="text-xl font-extrabold text-slate-900">
                {mode === "register" ? "Start Your Personalized Study Plan" : "Welcome Back, Doctor"}
              </h2>
              <p className="text-xs text-slate-500 mt-1">
                {mode === "register"
                  ? "Create your student account to unlock your personal Mentors, Adaptive CBT, Picture Test, OSCE & Flashcards."
                  : "Sign in to continue your saved progress, mentor briefings, and flashcards."}
              </p>
            </div>

            {error && (
              <div className="rounded-xl bg-rose-50 border border-rose-200 px-3.5 py-2.5 text-xs font-semibold text-rose-800">
                {error}
              </div>
            )}

            <form onSubmit={handleSubmit} className="space-y-3.5">
              {mode === "register" && (
                <div>
                  <label className="block text-xs font-bold text-slate-700 mb-1">Full Name</label>
                  <div className="relative">
                    <User className="h-4 w-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
                    <input
                      type="text"
                      required
                      value={fullName}
                      onChange={(e) => setFullName(e.target.value)}
                      placeholder="e.g., Dr. Amina Abdullahi"
                      className="w-full rounded-xl border border-slate-300 pl-9 pr-3.5 py-2.5 text-sm text-slate-900 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                    />
                  </div>
                </div>
              )}

              <div>
                <label className="block text-xs font-bold text-slate-700 mb-1">Email Address</label>
                <div className="relative">
                  <Mail className="h-4 w-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
                  <input
                    type="email"
                    required
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    placeholder="you@example.com"
                    className="w-full rounded-xl border border-slate-300 pl-9 pr-3.5 py-2.5 text-sm text-slate-900 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                  />
                </div>
              </div>

              <div>
                <label className="block text-xs font-bold text-slate-700 mb-1">Password</label>
                <div className="relative">
                  <Lock className="h-4 w-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
                  <input
                    type="password"
                    required
                    minLength={6}
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    placeholder={mode === "register" ? "At least 6 characters" : "Enter your password"}
                    className="w-full rounded-xl border border-slate-300 pl-9 pr-3.5 py-2.5 text-sm text-slate-900 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                  />
                </div>
              </div>

              {mode === "register" && (
                <>
                  <div>
                    <label className="block text-xs font-bold text-slate-700 mb-1">
                      Medical School / Training Country <span className="font-normal text-slate-400">(optional)</span>
                    </label>
                    <div className="relative">
                      <School className="h-4 w-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
                      <input
                        type="text"
                        value={school}
                        onChange={(e) => setSchool(e.target.value)}
                        placeholder="e.g., UNILAG, UCH Ibadan, Foreign Medical Graduate (Ukraine/Sudan)"
                        className="w-full rounded-xl border border-slate-300 pl-9 pr-3.5 py-2.5 text-sm text-slate-900 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                      />
                    </div>
                  </div>

                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                    <div>
                      <label className="block text-xs font-bold text-slate-700 mb-1">Primary Exam Track</label>
                      <select
                        value={trackId}
                        onChange={(e) => handleTrackChange(e.target.value as TrackId)}
                        className="w-full rounded-xl border border-slate-300 bg-white px-3 py-2.5 text-xs font-semibold text-slate-800"
                      >
                        {tracks.map((t) => (
                          <option key={t.id} value={t.id}>
                            {t.short_name}
                          </option>
                        ))}
                      </select>
                    </div>
                    <div>
                      <label className="block text-xs font-bold text-slate-700 mb-1">Level / Faculty</label>
                      <select
                        value={subTrackId}
                        onChange={(e) => setSubTrackId(e.target.value)}
                        className="w-full rounded-xl border border-slate-300 bg-white px-3 py-2.5 text-xs font-semibold text-slate-800"
                      >
                        {(selectedTrack?.sub_tracks || []).map((st) => (
                          <option key={st.id} value={st.id}>
                            {st.name}
                          </option>
                        ))}
                      </select>
                    </div>
                  </div>
                </>
              )}

              <button
                type="submit"
                disabled={submitting}
                className="w-full mt-2 inline-flex items-center justify-center gap-2 rounded-xl bg-emerald-600 px-5 py-3 text-sm font-bold text-white hover:bg-emerald-700 disabled:opacity-60 shadow-xs transition-all"
              >
                {submitting ? (
                  <Loader2 className="h-4 w-4 animate-spin" />
                ) : (
                  <ArrowRight className="h-4 w-4" />
                )}
                {mode === "register" ? "Create My Student Workspace" : "Sign In to My Workspace"}
              </button>
            </form>
          </div>

          {/* Optional 1-Click Demo Option */}
          <div className="pt-4 border-t border-slate-100 space-y-2.5">
            <div className="text-center text-[11px] font-medium text-slate-400">
              Just exploring first?
            </div>
            <button
              type="button"
              onClick={handleDemo}
              disabled={demoLoading}
              className="w-full inline-flex items-center justify-center gap-2 rounded-xl border border-slate-200 bg-slate-50 px-4 py-2.5 text-xs font-bold text-slate-700 hover:bg-slate-100 disabled:opacity-50"
            >
              {demoLoading ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <Brain className="h-3.5 w-3.5 text-emerald-600" />}
              Continue with Demo Student Account
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
