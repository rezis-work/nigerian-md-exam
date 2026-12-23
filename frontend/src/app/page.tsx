"use client";

import React, { useEffect, useState } from "react";
import {
  Brain,
  ClipboardList,
  Database,
  FileEdit,
  GraduationCap,
  Image as ImageIcon,
  Layers,
  LayoutDashboard,
  Loader2,
  LogOut,
  Stethoscope,
  User,
  Users,
} from "lucide-react";
import { api, clearAuthToken, getStoredToken } from "@/lib/api";
import type { AvatarColor, DashboardData, ExamTrack, ModuleId, TrackId, UserProfile } from "@/lib/types";
import { AuthScreen } from "@/components/AuthScreen";
import { DashboardView } from "@/components/DashboardView";
import { MentorsView } from "@/components/MentorsView";
import { RagCopilotView } from "@/components/RagCopilotView";
import { CbtExamView } from "@/components/CbtExamView";
import { SpotterView } from "@/components/SpotterView";
import { OsceVivaView } from "@/components/OsceVivaView";
import { MeqEssayView } from "@/components/MeqEssayView";
import { FlashcardsView } from "@/components/FlashcardsView";
import { ProfileView } from "@/components/ProfileView";

const MODULE_META: Record<ModuleId, { label: string; icon: React.ReactNode }> = {
  dashboard: { label: "Overview", icon: <LayoutDashboard className="h-4 w-4" /> },
  mentors: { label: "My Mentors", icon: <Users className="h-4 w-4" /> },
  cbt: { label: "CBT / MCQs", icon: <ClipboardList className="h-4 w-4" /> },
  spotter: { label: "Picture / Spotters", icon: <ImageIcon className="h-4 w-4" /> },
  osce: { label: "OSCE & Viva", icon: <Stethoscope className="h-4 w-4" /> },
  meq: { label: "MEQ / Essays", icon: <FileEdit className="h-4 w-4" /> },
  copilot: { label: "AI Study Tutor", icon: <Brain className="h-4 w-4" /> },
  flashcards: { label: "Flashcards", icon: <Layers className="h-4 w-4" /> },
  profile: { label: "My Profile", icon: <User className="h-4 w-4" /> },
};

const AVATAR_BG: Record<AvatarColor, string> = {
  emerald: "bg-emerald-700",
  sky: "bg-sky-600",
  indigo: "bg-indigo-600",
  amber: "bg-amber-600",
  rose: "bg-rose-600",
  teal: "bg-teal-600",
};

const TRACK_COLORS: Record<TrackId, { active: string; dot: string }> = {
  mdcn: { active: "bg-emerald-600 text-white shadow-xs", dot: "bg-emerald-500" },
  mbbs: { active: "bg-sky-600 text-white shadow-xs", dot: "bg-sky-500" },
  primaries: { active: "bg-amber-600 text-white shadow-xs", dot: "bg-amber-500" },
};

export default function HomePage() {
  const [tracks, setTracks] = useState<ExamTrack[]>([]);
  const [user, setUser] = useState<UserProfile | null>(null);
  const [activeTrackId, setActiveTrackId] = useState<TrackId>("mdcn");
  const [activeSubTrackId, setActiveSubTrackId] = useState<string>("mdcn_medical");
  const [activeModule, setActiveModule] = useState<ModuleId>("dashboard");
  const [targetSubject, setTargetSubject] = useState<string | undefined>(undefined);
  const [targetPrompt, setTargetPrompt] = useState<string | undefined>(undefined);
  const [dashboard, setDashboard] = useState<DashboardData | null>(null);
  const [aiStatus, setAiStatus] = useState<{
    provider: string;
    live: boolean;
    models?: { sol: string; luna: string; embeddings: string };
  } | null>(null);
  const [booting, setBooting] = useState(true);
  const [bootError, setBootError] = useState<string | null>(null);

  const refreshDashboard = async (trackId: TrackId, subId?: string) => {
    try {
      const data = await api.getDashboard(trackId, subId);
      setDashboard(data);
    } catch {
      // ignore
    }
  };

  useEffect(() => {
    async function boot() {
      try {
        const [healthRes, tracksRes] = await Promise.all([
          api.health(),
          api.getTracks(),
        ]);
        setAiStatus({
          provider: healthRes.ai_provider,
          live: healthRes.live_llm,
          models: healthRes.models,
        });
        setTracks(tracksRes.tracks);

        // Restore existing real student session if a valid token is stored;
        // clear any legacy pre-auth demo token so every user registers or signs in properly.
        const token = getStoredToken();
        if (token) {
          try {
            const me = await api.me();
            if (me.is_demo) {
              clearAuthToken();
              setUser(null);
            } else {
              setUser(me);
              setActiveTrackId(me.active_track);
              setActiveSubTrackId(me.active_sub_track);
              await refreshDashboard(me.active_track, me.active_sub_track);
            }
          } catch {
            clearAuthToken();
            setUser(null);
          }
        }
      } catch (err: unknown) {
        setBootError(err instanceof Error ? err.message : "Could not connect to MedPrep NG backend.");
      } finally {
        setBooting(false);
      }
    }
    boot();
  }, []);

  const handleAuthenticated = async (authedUser: UserProfile) => {
    setUser(authedUser);
    setActiveTrackId(authedUser.active_track);
    setActiveSubTrackId(authedUser.active_sub_track);
    setActiveModule("dashboard");
    setDashboard(null);
    await refreshDashboard(authedUser.active_track, authedUser.active_sub_track);
  };

  const handleSignOut = () => {
    clearAuthToken();
    setUser(null);
    setDashboard(null);
    setActiveModule("dashboard");
  };

  const currentTrack = tracks.find((t) => t.id === activeTrackId) || tracks[0];
  const currentSubTrack =
    currentTrack?.sub_tracks.find((s) => s.id === activeSubTrackId) || currentTrack?.sub_tracks[0];

  const handleSwitchTrack = async (trackId: TrackId) => {
    const target = tracks.find((t) => t.id === trackId);
    if (!target) return;
    const defaultSub = target.sub_tracks[0].id;
    setActiveTrackId(trackId);
    setActiveSubTrackId(defaultSub);
    if (activeModule !== "profile" && !target.enabled_modules.includes(activeModule)) {
      setActiveModule("dashboard");
    }
    try {
      const updated = await api.updateTrack(trackId, defaultSub);
      setUser(updated);
      await refreshDashboard(trackId, defaultSub);
    } catch {
      // ignore
    }
  };

  const handleSwitchSubTrack = async (subId: string) => {
    setActiveSubTrackId(subId);
    try {
      const updated = await api.updateTrack(activeTrackId, subId);
      setUser(updated);
      await refreshDashboard(activeTrackId, subId);
    } catch {
      // ignore
    }
  };

  const handleLaunchTarget = (opts: { module: ModuleId; subject?: string; prompt?: string }) => {
    setTargetSubject(opts.subject && opts.subject !== "all" ? opts.subject : undefined);
    setTargetPrompt(opts.prompt);
    setActiveModule(opts.module);
  };

  if (booting) {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center bg-slate-50 text-slate-600 gap-3">
        <Loader2 className="h-8 w-8 animate-spin text-emerald-600" />
        <div className="text-sm font-medium">Loading MedPrep NG...</div>
      </div>
    );
  }

  if (bootError || !currentTrack || !currentSubTrack) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-slate-50 p-6">
        <div className="max-w-md bg-white rounded-2xl border border-rose-200 p-6 text-center space-y-2">
          <h1 className="font-bold text-rose-700">Backend Connection Needed</h1>
          <p className="text-xs text-slate-600">{bootError || "No exam tracks loaded."}</p>
        </div>
      </div>
    );
  }

  if (!user) {
    return <AuthScreen tracks={tracks} onAuthenticated={handleAuthenticated} />;
  }

  return (
    <div className="min-h-screen flex flex-col bg-slate-50">
      {/* Top Global Header + 3-Track Split Switcher */}
      <header className="lg:sticky lg:top-0 z-30 bg-white/95 backdrop-blur-xs border-b border-slate-200">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 py-3 flex flex-col gap-3 lg:flex-row lg:items-center lg:justify-between">
          {/* Brand */}
          <div className="flex items-center justify-between gap-3">
            <div className="flex items-center gap-2.5">
              <div className="h-9 w-9 rounded-xl bg-emerald-700 text-white flex items-center justify-center shadow-xs">
                <GraduationCap className="h-5 w-5" />
              </div>
              <div>
                <div className="font-extrabold text-slate-900 leading-none tracking-tight">
                  MedPrep <span className="text-emerald-700">NG</span>
                </div>
                <div className="text-[11px] text-slate-500 mt-0.5">
                  Nigerian Medical Exam Preparation
                </div>
              </div>
            </div>
          </div>

          {/* THE 3-TRACK SPLIT SWITCHER */}
          <div className="flex flex-wrap items-center gap-1.5 bg-slate-100 p-1 rounded-xl border border-slate-200">
            {tracks.map((t) => {
              const isActive = t.id === activeTrackId;
              const style = TRACK_COLORS[t.id];
              return (
                <button
                  key={t.id}
                  onClick={() => handleSwitchTrack(t.id)}
                  className={`flex items-center gap-2 rounded-lg px-3.5 py-1.5 text-xs font-bold transition-all ${
                    isActive ? style.active : "text-slate-600 hover:text-slate-900 hover:bg-white/70"
                  }`}
                >
                  <span className={`h-2 w-2 rounded-full ${isActive ? "bg-white" : style.dot}`} />
                  {t.short_name}
                </button>
              );
            })}
          </div>

          {/* Student Account & Sign Out */}
          <div className="flex items-center gap-2 text-xs">
            <span
              className={`hidden xl:inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 font-medium border ${
                aiStatus?.live
                  ? "bg-emerald-50 border-emerald-200 text-emerald-800"
                  : "bg-slate-100 border-slate-200 text-slate-700"
              }`}
            >
              <Database className="h-3.5 w-3.5 text-emerald-600" />
              {aiStatus?.live ? "AI Clinical Tutor • Active" : "Study Library • Active"}
            </span>
            <div
              className={`inline-flex items-center gap-1.5 rounded-xl border px-2 py-1 transition-all ${
                activeModule === "profile"
                  ? "border-emerald-500 bg-emerald-50/70 ring-2 ring-emerald-100"
                  : "border-slate-200 bg-slate-50"
              }`}
            >
              <button
                type="button"
                onClick={() => setActiveModule("profile")}
                className="inline-flex items-center gap-2 rounded-lg px-1 py-0.5 text-left hover:opacity-90 transition-opacity"
                title="Open your Student Profile"
              >
                <div
                  className={`h-6 w-6 rounded-full ${
                    AVATAR_BG[(user.avatar_color as AvatarColor) || "emerald"] || "bg-emerald-700"
                  } text-white text-[10px] font-extrabold flex items-center justify-center shrink-0`}
                >
                  {user.full_name
                    .split(" ")
                    .filter(Boolean)
                    .slice(0, 2)
                    .map((p) => p[0]?.toUpperCase())
                    .join("") || "ST"}
                </div>
                <div className="leading-tight max-w-[140px]">
                  <div className="font-bold text-slate-900 truncate text-[11px]">{user.full_name}</div>
                  <div className="text-[10px] text-emerald-700 font-semibold truncate">
                    View Profile
                  </div>
                </div>
              </button>
              <button
                onClick={handleSignOut}
                className="ml-0.5 inline-flex items-center gap-1 rounded-lg border border-slate-200 bg-white px-2 py-1 text-[11px] font-semibold text-slate-600 hover:text-rose-700 hover:border-rose-200 hover:bg-rose-50 transition-colors"
                title="Sign out"
              >
                <LogOut className="h-3 w-3" />
                <span className="hidden sm:inline">Sign Out</span>
              </button>
            </div>
          </div>
        </div>

        {/* Sub-Track Selector & Track-Specific Module Tabs */}
        <div className="bg-slate-50/90 border-t border-slate-200">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 py-2 flex flex-wrap items-center justify-between gap-3">
            {/* Module Navigation (Dynamically filtered to active track!) */}
            <nav className="flex flex-wrap items-center gap-1">
              {currentTrack.enabled_modules.map((modId) => {
                const meta = MODULE_META[modId];
                const isActive = activeModule === modId;
                return (
                  <button
                    key={modId}
                    onClick={() => {
                      setTargetSubject(undefined);
                      setTargetPrompt(undefined);
                      setActiveModule(modId);
                    }}
                    className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-semibold transition-all ${
                      isActive
                        ? "bg-slate-900 text-white"
                        : "text-slate-600 hover:bg-white hover:text-slate-900"
                    }`}
                  >
                    {meta.icon}
                    {meta.label}
                  </button>
                );
              })}
              <button
                onClick={() => {
                  setTargetSubject(undefined);
                  setTargetPrompt(undefined);
                  setActiveModule("profile");
                }}
                className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-semibold transition-all ${
                  activeModule === "profile"
                    ? "bg-slate-900 text-white"
                    : "text-slate-600 hover:bg-white hover:text-slate-900"
                }`}
              >
                {MODULE_META.profile.icon}
                {MODULE_META.profile.label}
              </button>
            </nav>

            {/* Sub-Track Pill Switcher (e.g., 2nd MB / 3rd MB / Final MB or WACS / WACP / NPMCN) */}
            <div className="flex items-center gap-1.5 text-xs">
              <span className="text-slate-500 font-medium hidden sm:inline">Level / Faculty:</span>
              <select
                value={currentSubTrack.id}
                onChange={(e) => handleSwitchSubTrack(e.target.value)}
                className="rounded-lg border border-slate-300 bg-white px-2.5 py-1 text-xs font-semibold text-slate-800"
              >
                {currentTrack.sub_tracks.map((st) => (
                  <option key={st.id} value={st.id}>
                    {st.name}
                  </option>
                ))}
              </select>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 py-6">
        {activeModule === "dashboard" && (
          <DashboardView
            track={currentTrack}
            subTrack={currentSubTrack}
            dashboard={dashboard}
            onNavigate={(mod) => {
              setTargetSubject(undefined);
              setTargetPrompt(undefined);
              setActiveModule(mod);
            }}
            onLaunchTarget={handleLaunchTarget}
            onPlanUpdated={() => refreshDashboard(activeTrackId, activeSubTrackId)}
          />
        )}
        {activeModule === "mentors" && (
          <MentorsView
            track={currentTrack}
            subTrack={currentSubTrack}
            onLaunchTarget={handleLaunchTarget}
            onDataUpdated={() => refreshDashboard(activeTrackId, activeSubTrackId)}
          />
        )}
        {activeModule === "cbt" && (
          <CbtExamView
            track={currentTrack}
            subTrack={currentSubTrack}
            initialSubject={targetSubject}
            onAttemptComplete={() => refreshDashboard(activeTrackId, activeSubTrackId)}
          />
        )}
        {activeModule === "spotter" && (
          <SpotterView
            track={currentTrack}
            onAttemptComplete={() => refreshDashboard(activeTrackId, activeSubTrackId)}
          />
        )}
        {activeModule === "osce" && (
          <OsceVivaView
            track={currentTrack}
            onAttemptComplete={() => refreshDashboard(activeTrackId, activeSubTrackId)}
          />
        )}
        {activeModule === "meq" && (
          <MeqEssayView
            track={currentTrack}
            subTrack={currentSubTrack}
            onAttemptComplete={() => refreshDashboard(activeTrackId, activeSubTrackId)}
          />
        )}
        {activeModule === "copilot" && (
          <RagCopilotView
            track={currentTrack}
            subTrack={currentSubTrack}
            initialSubject={targetSubject}
            initialPrompt={targetPrompt}
            onInitialPromptConsumed={() => setTargetPrompt(undefined)}
            onDocumentsChanged={() => refreshDashboard(activeTrackId, activeSubTrackId)}
          />
        )}
        {activeModule === "flashcards" && (
          <FlashcardsView
            track={currentTrack}
            subTrack={currentSubTrack}
            onChanged={() => refreshDashboard(activeTrackId, activeSubTrackId)}
          />
        )}
        {activeModule === "profile" && (
          <ProfileView
            tracks={tracks}
            user={user}
            onUserUpdated={(updated) => {
              setUser(updated);
              setActiveTrackId(updated.active_track);
              setActiveSubTrackId(updated.active_sub_track);
              refreshDashboard(updated.active_track, updated.active_sub_track);
            }}
            onLaunchTarget={handleLaunchTarget}
            onSignOut={handleSignOut}
          />
        )}
      </main>
    </div>
  );
}
