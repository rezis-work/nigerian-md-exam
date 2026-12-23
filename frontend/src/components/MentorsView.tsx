"use client";

import React, { useEffect, useRef, useState } from "react";
import {
  ArrowRight,
  Bell,
  Brain,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Clock,
  HeartHandshake,
  LayoutList,
  Loader2,
  MessageCircle,
  Pin,
  RefreshCw,
  Send,
  Settings,
  ShieldAlert,
  Sparkles,
  Square,
  Trash2,
  Users,
  Zap,
} from "lucide-react";
import { api } from "@/lib/api";
import type {
  ExamTrack,
  MentorBoardPostItem,
  MentorDirectChatMsg,
  MentorId,
  MentorsOverviewData,
  ModuleId,
  SubTrack,
} from "@/lib/types";
import { MarkdownRenderer } from "@/components/MarkdownRenderer";

interface Props {
  track: ExamTrack;
  subTrack: SubTrack;
  onLaunchTarget: (opts: { module: ModuleId; subject?: string; prompt?: string }) => void;
  onDataUpdated?: () => void;
}

type MentorSubTab = "briefings" | "board" | "direct_chat";

const MENTOR_STYLES: Record<
  MentorId | "student",
  { avatarBg: string; border: string; badge: string; initials: string; displayName: string }
> = {
  ada: {
    avatarBg: "bg-emerald-600 text-white",
    border: "border-emerald-200",
    badge: "bg-emerald-50 text-emerald-800 border-emerald-200",
    initials: "DA",
    displayName: "Dr. Ada (Lead Mentor)",
  },
  emeka: {
    avatarBg: "bg-rose-600 text-white",
    border: "border-rose-200",
    badge: "bg-rose-50 text-rose-800 border-rose-200",
    initials: "PE",
    displayName: "Prof. Emeka (Clinical Auditor)",
  },
  tunde: {
    avatarBg: "bg-sky-600 text-white",
    border: "border-sky-200",
    badge: "bg-sky-50 text-sky-800 border-sky-200",
    initials: "TU",
    displayName: "Tunde (Study Coach)",
  },
  student: {
    avatarBg: "bg-slate-900 text-white",
    border: "border-slate-300",
    badge: "bg-slate-100 text-slate-800 border-slate-200",
    initials: "ME",
    displayName: "You (Student Note)",
  },
};

const TAG_LABELS: Record<string, { label: string; cls: string }> = {
  win: { label: "Win", cls: "bg-emerald-100 text-emerald-800" },
  clinical_gap: { label: "Clinical Focus", cls: "bg-amber-100 text-amber-900" },
  safety_alert: { label: "Safety Alert", cls: "bg-rose-100 text-rose-800" },
  study_habit: { label: "Study Rhythm", cls: "bg-sky-100 text-sky-800" },
  strategy: { label: "Strategy", cls: "bg-indigo-100 text-indigo-800" },
  student_request: { label: "Student Request", cls: "bg-slate-200 text-slate-800" },
};

function formatTime(iso?: string | null): string {
  if (!iso) return "Not yet run";
  try {
    const d = new Date(iso);
    return d.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }) + " • " + d.toLocaleDateString([], { month: "short", day: "numeric" });
  } catch {
    return "";
  }
}

export function MentorsView({ track, subTrack, onLaunchTarget, onDataUpdated }: Props) {
  const [subTab, setSubTab] = useState<MentorSubTab>("briefings");
  const [overview, setOverview] = useState<MentorsOverviewData | null>(null);
  const [loading, setLoading] = useState(true);

  // Action loading flags
  const [runningAgent, setRunningAgent] = useState<MentorId | null>(null);
  const [runningCouncil, setRunningCouncil] = useState(false);
  const [expandedThreads, setExpandedThreads] = useState<Record<string, boolean>>({});

  // Schedule editor
  const [showSchedule, setShowSchedule] = useState(false);
  const [autoEnabled, setAutoEnabled] = useState(true);
  const [morningTime, setMorningTime] = useState("08:00");
  const [eveningTime, setEveningTime] = useState("20:00");
  const [savingSchedule, setSavingSchedule] = useState(false);

  // Shared Board state
  const [boardFilter, setBoardFilter] = useState<string>("all");
  const [studentNote, setStudentNote] = useState("");
  const [postingNote, setPostingNote] = useState(false);

  // 1-on-1 Direct Mentor Chat state
  const [activeAgent, setActiveAgent] = useState<MentorId>("ada");
  const [directMsgs, setDirectMsgs] = useState<MentorDirectChatMsg[]>([]);
  const [loadingChat, setLoadingChat] = useState(false);
  const [chatInput, setChatInput] = useState("");
  const [streamingChat, setStreamingChat] = useState(false);
  const chatScrollRef = useRef<HTMLDivElement>(null);
  const abortRef = useRef<AbortController | null>(null);

  const loadOverview = async () => {
    try {
      const data = await api.getMentorsOverview(track.id);
      setOverview(data);
      setAutoEnabled(data.schedule.auto_enabled);
      setMorningTime(data.schedule.morning_time);
      setEveningTime(data.schedule.evening_time);
    } finally {
      setLoading(false);
    }
  };

  const loadDirectChat = async (agentId: MentorId) => {
    setLoadingChat(true);
    try {
      const res = await api.getMentorDirectChat(agentId, track.id);
      setDirectMsgs(res.messages);
    } finally {
      setLoadingChat(false);
    }
  };

  useEffect(() => {
    setLoading(true);
    loadOverview();
  }, [track.id]);

  useEffect(() => {
    if (subTab === "direct_chat") {
      loadDirectChat(activeAgent);
    }
  }, [subTab, activeAgent, track.id]);

  useEffect(() => {
    const el = chatScrollRef.current;
    if (el) el.scrollTop = el.scrollHeight;
  }, [directMsgs]);

  const handleCheckin = async (agentId: MentorId) => {
    setRunningAgent(agentId);
    try {
      await api.triggerMentorCheckin(agentId, track.id);
      await loadOverview();
      onDataUpdated?.();
    } finally {
      setRunningAgent(null);
    }
  };

  const handleRunCouncil = async () => {
    setRunningCouncil(true);
    try {
      await api.runMentorCouncil(track.id, "Mentor Council Briefing");
      await loadOverview();
      onDataUpdated?.();
    } finally {
      setRunningCouncil(false);
    }
  };

  const handleSaveSchedule = async (e: React.FormEvent) => {
    e.preventDefault();
    setSavingSchedule(true);
    try {
      await api.updateMentorSchedule({
        auto_enabled: autoEnabled,
        morning_time: morningTime,
        evening_time: eveningTime,
      });
      await loadOverview();
      setShowSchedule(false);
    } finally {
      setSavingSchedule(false);
    }
  };

  const handlePostBoardNote = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!studentNote.trim() || postingNote) return;
    setPostingNote(true);
    try {
      await api.postBoardNote(track.id, studentNote.trim());
      setStudentNote("");
      await loadOverview();
    } finally {
      setPostingNote(false);
    }
  };

  const openChatWithMentor = (agentId: MentorId) => {
    setActiveAgent(agentId);
    setSubTab("direct_chat");
  };

  const stopDirectStream = () => {
    abortRef.current?.abort();
    abortRef.current = null;
    setStreamingChat(false);
    setDirectMsgs((prev) =>
      prev.map((m) => (m.streaming ? { ...m, streaming: false, statusText: undefined } : m))
    );
  };

  const sendDirectMessage = async (customText?: string) => {
    const text = (customText ?? chatInput).trim();
    if (!text || streamingChat) return;
    if (!customText) setChatInput("");

    const uId = crypto.randomUUID();
    const aId = crypto.randomUUID();
    const personaName = MENTOR_STYLES[activeAgent].displayName.split(" (")[0];

    setDirectMsgs((prev) => [
      ...prev,
      { id: uId, role: "user", content: text },
      {
        id: aId,
        role: "assistant",
        content: "",
        streaming: true,
        statusText: `${personaName} is reviewing your progress...`,
      },
    ]);

    const controller = new AbortController();
    abortRef.current = controller;
    setStreamingChat(true);

    try {
      await api.streamMentorDirectChat(
        activeAgent,
        { exam_track: track.id, message: text },
        (evt) => {
          const type = String(evt.type || "");
          if (type === "status") {
            setDirectMsgs((prev) =>
              prev.map((m) => (m.id === aId ? { ...m, statusText: String(evt.stage || "") } : m))
            );
          } else if (type === "token") {
            const tok = String(evt.content || "");
            setDirectMsgs((prev) =>
              prev.map((m) =>
                m.id === aId ? { ...m, statusText: undefined, content: m.content + tok } : m
              )
            );
          } else if (type === "done") {
            const synced = Boolean(evt.synced_to_board);
            setDirectMsgs((prev) =>
              prev.map((m) =>
                m.id === aId
                  ? { ...m, streaming: false, statusText: undefined, synced_to_board: synced }
                  : m
              )
            );
            if (synced) {
              loadOverview();
            }
          }
        },
        controller.signal
      );
    } catch (err: unknown) {
      if ((err as Error)?.name !== "AbortError") {
        setDirectMsgs((prev) =>
          prev.map((m) =>
            m.id === aId
              ? {
                  ...m,
                  streaming: false,
                  statusText: undefined,
                  content: m.content || "Sorry, there was a brief connection snag. Please try again.",
                }
              : m
          )
        );
      }
    } finally {
      abortRef.current = null;
      setStreamingChat(false);
    }
  };

  const handleClearDirectChat = async () => {
    await api.clearMentorDirectChat(activeAgent, track.id);
    setDirectMsgs([]);
  };

  if (loading && !overview) {
    return (
      <div className="bg-white rounded-2xl border border-slate-200 p-12 text-center text-sm text-slate-500">
        <Loader2 className="h-6 w-6 animate-spin mx-auto mb-2 text-emerald-600" />
        Loading your Personal Medical Mentors...
      </div>
    );
  }

  const mentors = overview?.mentors || [];
  const memory = overview?.memory_profile;
  const briefings = overview?.briefings || [];
  const allBoardPosts = overview?.board_posts || [];
  const activePersona = mentors.find((m) => m.id === activeAgent) || mentors[0];

  const filteredBoardPosts = allBoardPosts.filter((p) => {
    if (boardFilter === "all") return true;
    if (boardFilter === "council") return p.post_type === "council_turn" || p.post_type === "council_verdict";
    if (boardFilter === "clinical") return p.tag === "clinical_gap" || p.tag === "safety_alert";
    if (boardFilter === "wins") return p.tag === "win" || p.tag === "study_habit";
    if (boardFilter === "student") return p.author_id === "student" || p.post_type === "chat_insight";
    return true;
  });

  // Helper to get roundtable posts belonging to a specific briefing's thread_id
  const getThreadPosts = (threadId?: string): MentorBoardPostItem[] => {
    if (!threadId) return [];
    return allBoardPosts
      .filter((p) => p.thread_id === threadId)
      .slice()
      .reverse();
  };

  return (
    <div className="space-y-5">
      {/* TOP HEADER: YOUR 3 DEDICATED MENTORS */}
      <div className="bg-white rounded-2xl border border-slate-200 p-5 space-y-4 shadow-2xs">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h1 className="text-xl font-extrabold text-slate-900 flex items-center gap-2">
              <Users className="h-5 w-5 text-emerald-600" />
              Your Personal Medical Mentorship Council
            </h1>
            <p className="text-xs text-slate-500 mt-0.5">
              3 persistent-memory mentors tracking your <strong>{track.short_name}</strong> ({subTrack.name}) growth—checking in every <strong>1h, 3h & 5h</strong> and convening <strong>2× daily</strong>.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <button
              onClick={() => setShowSchedule((v) => !v)}
              className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50"
            >
              <Settings className="h-3.5 w-3.5" />
              Schedule ({overview?.schedule.morning_time} & {overview?.schedule.evening_time})
            </button>
            <button
              onClick={handleRunCouncil}
              disabled={runningCouncil}
              className="inline-flex items-center gap-2 rounded-xl bg-emerald-600 px-4 py-2 text-xs font-bold text-white hover:bg-emerald-700 disabled:opacity-60 shadow-2xs"
            >
              {runningCouncil ? (
                <>
                  <Loader2 className="h-3.5 w-3.5 animate-spin" />
                  Mentors Discussing...
                </>
              ) : (
                <>
                  <Sparkles className="h-3.5 w-3.5" />
                  Convene Council Now
                </>
              )}
            </button>
          </div>
        </div>

        {/* Optional Collapsible Schedule Settings */}
        {showSchedule && (
          <form
            onSubmit={handleSaveSchedule}
            className="rounded-xl bg-slate-50 border border-slate-200 p-4 flex flex-wrap items-end gap-4 text-xs"
          >
            <label className="inline-flex items-center gap-2 font-semibold text-slate-700 cursor-pointer pb-1.5">
              <input
                type="checkbox"
                checked={autoEnabled}
                onChange={(e) => setAutoEnabled(e.target.checked)}
                className="rounded border-slate-300 text-emerald-600"
              />
              Automatic 1h / 3h / 5h Check-Ins & 2× Daily Briefings
            </label>
            <div>
              <label className="block text-[11px] font-semibold text-slate-600 mb-1">Morning Briefing</label>
              <input
                type="time"
                value={morningTime}
                onChange={(e) => setMorningTime(e.target.value)}
                className="rounded-lg border border-slate-300 bg-white px-2.5 py-1.5 text-xs"
              />
            </div>
            <div>
              <label className="block text-[11px] font-semibold text-slate-600 mb-1">Evening Review</label>
              <input
                type="time"
                value={eveningTime}
                onChange={(e) => setEveningTime(e.target.value)}
                className="rounded-lg border border-slate-300 bg-white px-2.5 py-1.5 text-xs"
              />
            </div>
            <button
              type="submit"
              disabled={savingSchedule}
              className="rounded-xl bg-slate-900 px-4 py-2 text-xs font-bold text-white hover:bg-slate-800"
            >
              {savingSchedule ? "Saving..." : "Save Schedule"}
            </button>
          </form>
        )}

        {/* 3 MENTOR PERSONA CARDS */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-3.5">
          {mentors.map((m) => {
            const st = MENTOR_STYLES[m.id];
            const isBusy = runningAgent === m.id;
            return (
              <div
                key={m.id}
                className={`rounded-2xl border ${st.border} bg-slate-50/50 p-4 flex flex-col justify-between gap-3`}
              >
                <div className="space-y-2">
                  <div className="flex items-start justify-between gap-2">
                    <div className="flex items-center gap-2.5">
                      <div
                        className={`h-10 w-10 rounded-xl ${st.avatarBg} font-extrabold text-xs flex items-center justify-center shadow-2xs shrink-0`}
                      >
                        {st.initials}
                      </div>
                      <div>
                        <div className="font-bold text-sm text-slate-900">{m.name}</div>
                        <div className="text-[11px] font-medium text-slate-500">{m.title}</div>
                      </div>
                    </div>
                    <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full border ${st.badge} shrink-0`}>
                      {m.cadence_label}
                    </span>
                  </div>
                  <p className="text-xs text-slate-600 leading-relaxed">{m.short_bio}</p>
                  {m.latest_note && (
                    <div className="rounded-xl bg-white border border-slate-200/80 p-2.5 text-[11px] text-slate-700">
                      <p className="line-clamp-2 leading-relaxed">
                        <span className="font-bold text-slate-900">Latest note: </span>
                        {m.latest_note.replace(/\*\*/g, "")}
                      </p>
                    </div>
                  )}
                </div>

                <div className="flex items-center justify-between gap-2 pt-1">
                  <button
                    onClick={() => openChatWithMentor(m.id)}
                    className="flex-1 inline-flex items-center justify-center gap-1.5 rounded-xl bg-slate-900 px-3 py-2 text-xs font-semibold text-white hover:bg-emerald-700 transition-colors"
                  >
                    <MessageCircle className="h-3.5 w-3.5" />
                    Chat 1-on-1
                  </button>
                  <button
                    onClick={() => handleCheckin(m.id)}
                    disabled={isBusy}
                    className="inline-flex items-center gap-1 rounded-xl border border-slate-200 bg-white px-3 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-100 disabled:opacity-50"
                    title={`Run ${m.name}'s check-in now`}
                  >
                    {isBusy ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <RefreshCw className="h-3.5 w-3.5" />}
                    Check-In
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* SUB-NAVIGATION TABS: BRIEFINGS | SHARED BOARD | 1-ON-1 CHAT */}
      <div className="flex flex-wrap items-center gap-2 bg-white rounded-2xl border border-slate-200 p-1.5 w-fit shadow-2xs">
        <button
          onClick={() => setSubTab("briefings")}
          className={`inline-flex items-center gap-2 rounded-xl px-4 py-2 text-xs font-bold transition-all ${
            subTab === "briefings"
              ? "bg-emerald-600 text-white shadow-2xs"
              : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
          }`}
        >
          <Bell className="h-3.5 w-3.5" />
          Dr. Ada&apos;s Briefings & Memory ({briefings.length})
        </button>
        <button
          onClick={() => setSubTab("board")}
          className={`inline-flex items-center gap-2 rounded-xl px-4 py-2 text-xs font-bold transition-all ${
            subTab === "board"
              ? "bg-slate-900 text-white shadow-2xs"
              : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
          }`}
        >
          <LayoutList className="h-3.5 w-3.5" />
          Shared Mentor Board ({allBoardPosts.length})
        </button>
        <button
          onClick={() => setSubTab("direct_chat")}
          className={`inline-flex items-center gap-2 rounded-xl px-4 py-2 text-xs font-bold transition-all ${
            subTab === "direct_chat"
              ? "bg-indigo-600 text-white shadow-2xs"
              : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
          }`}
        >
          <MessageCircle className="h-3.5 w-3.5" />
          1-on-1 Mentor Chat
        </button>
      </div>

      {/* TAB 1: DR. ADA'S BRIEFINGS & PERSISTENT MEMORY */}
      {subTab === "briefings" && (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
          {/* Briefings Feed (8 cols) */}
          <div className="lg:col-span-8 space-y-4">
            {briefings.length === 0 ? (
              <div className="bg-white rounded-2xl border border-dashed border-slate-300 p-10 text-center space-y-3">
                <HeartHandshake className="h-9 w-9 text-emerald-600 mx-auto" />
                <h3 className="font-bold text-slate-900">No Council Briefings Yet in {track.short_name}</h3>
                <p className="text-xs text-slate-500 max-w-md mx-auto">
                  Click below to convene Tunde, Prof. Emeka, and Dr. Ada for your first roundtable. They will review your current level, discuss what you&apos;re doing right and what to fix, and deliver your personalized growth briefing.
                </p>
                <button
                  onClick={handleRunCouncil}
                  disabled={runningCouncil}
                  className="inline-flex items-center gap-2 rounded-xl bg-emerald-600 px-5 py-2.5 text-xs font-bold text-white hover:bg-emerald-700 disabled:opacity-60"
                >
                  {runningCouncil ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4" />}
                  Convene First Mentor Council
                </button>
              </div>
            ) : (
              briefings.map((b) => {
                const threadPosts = getThreadPosts(b.thread_id);
                const isOpen = Boolean(expandedThreads[b.id]);
                return (
                  <div key={b.id} className="bg-white rounded-2xl border border-slate-200 p-5 space-y-4 shadow-2xs">
                    <div className="flex flex-wrap items-start justify-between gap-2">
                      <div className="flex items-center gap-2.5">
                        <div className="h-9 w-9 rounded-xl bg-emerald-600 text-white font-extrabold text-xs flex items-center justify-center shrink-0">
                          DA
                        </div>
                        <div>
                          <div className="flex items-center gap-2">
                            <span className="text-[11px] font-bold px-2.5 py-0.5 rounded-full bg-emerald-50 text-emerald-800 border border-emerald-200">
                              {b.session_label}
                            </span>
                            <span className="text-[11px] text-slate-400">{formatTime(b.created_at)}</span>
                          </div>
                          <h3 className="font-extrabold text-base text-slate-900 mt-1">{b.headline}</h3>
                        </div>
                      </div>
                    </div>

                    <p className="text-sm text-slate-700 leading-relaxed">{b.summary}</p>

                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
                      <div className="rounded-xl bg-emerald-50/70 border border-emerald-200/80 p-3.5 space-y-1.5">
                        <div className="font-bold text-emerald-900 flex items-center gap-1.5">
                          <CheckCircle2 className="h-3.5 w-3.5 text-emerald-600" />
                          What You&apos;re Doing Right
                        </div>
                        <ul className="list-disc pl-4 space-y-1 text-emerald-950/90">
                          {b.what_went_well.map((w, i) => (
                            <li key={i}>{w}</li>
                          ))}
                        </ul>
                      </div>
                      <div className="rounded-xl bg-amber-50/80 border border-amber-200/80 p-3.5 space-y-1.5">
                        <div className="font-bold text-amber-900 flex items-center gap-1.5">
                          <ShieldAlert className="h-3.5 w-3.5 text-amber-700" />
                          What to Sharpen Next
                        </div>
                        <ul className="list-disc pl-4 space-y-1 text-amber-950/90">
                          {b.what_to_fix.map((w, i) => (
                            <li key={i}>{w}</li>
                          ))}
                        </ul>
                      </div>
                    </div>

                    {/* Direct Action Buttons */}
                    {b.recommended_actions && b.recommended_actions.length > 0 && (
                      <div className="flex flex-wrap gap-2">
                        {b.recommended_actions.map((act, idx) => (
                          <button
                            key={idx}
                            onClick={() =>
                              onLaunchTarget({
                                module: act.module,
                                subject: act.subject,
                                prompt: act.prompt,
                              })
                            }
                            className="inline-flex items-center gap-1.5 rounded-xl bg-slate-900 px-3.5 py-2 text-xs font-bold text-white hover:bg-emerald-700 transition-colors"
                          >
                            {act.label}
                            <ArrowRight className="h-3.5 w-3.5" />
                          </button>
                        ))}
                      </div>
                    )}

                    {/* Expandable Roundtable Discussion Transcript */}
                    {threadPosts.length > 0 && (
                      <div className="pt-2 border-t border-slate-100">
                        <button
                          onClick={() =>
                            setExpandedThreads((prev) => ({ ...prev, [b.id]: !prev[b.id] }))
                          }
                          className="inline-flex items-center gap-1.5 text-xs font-semibold text-indigo-700 hover:text-indigo-900"
                        >
                          {isOpen ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />}
                          {isOpen
                            ? "Hide the 3 Mentors' Discussion"
                            : `Read the 3 Mentors' Roundtable Discussion (${threadPosts.length} turns)`}
                        </button>

                        {isOpen && (
                          <div className="mt-3 space-y-2.5 pl-3 border-l-2 border-indigo-200">
                            {threadPosts.map((tp) => {
                              const st = MENTOR_STYLES[tp.author_id] || MENTOR_STYLES.ada;
                              return (
                                <div key={tp.id} className="rounded-xl bg-slate-50 border border-slate-200/80 p-3 text-xs space-y-1">
                                  <div className="font-bold text-slate-900">{st.displayName}</div>
                                  <MarkdownRenderer content={tp.content} className="text-xs" />
                                </div>
                              );
                            })}
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                );
              })
            )}
          </div>

          {/* Persistent Memory Profile Sidebar (4 cols) */}
          <div className="lg:col-span-4 space-y-4">
            <div className="bg-white rounded-2xl border border-slate-200 p-5 space-y-4 shadow-2xs">
              <div className="flex items-center gap-2">
                <Brain className="h-4 w-4 text-emerald-600" />
                <div>
                  <h3 className="font-bold text-sm text-slate-900">What Your Mentors Remember</h3>
                  <p className="text-[11px] text-slate-500">Consistent shared memory across all 3 mentors</p>
                </div>
              </div>

              {/* Pinned Goals */}
              <div className="space-y-1.5">
                <div className="text-[11px] font-bold uppercase tracking-wider text-indigo-700 flex items-center gap-1">
                  <Pin className="h-3 w-3" /> Pinned Growth Goals
                </div>
                <div className="space-y-1.5">
                  {(memory?.pinned_goals || []).map((g, i) => (
                    <div
                      key={i}
                      className="rounded-xl bg-indigo-50/70 border border-indigo-200/80 px-3 py-2 text-xs font-medium text-indigo-950"
                    >
                      {g}
                    </div>
                  ))}
                </div>
              </div>

              {/* Strengths */}
              <div className="space-y-1.5">
                <div className="text-[11px] font-bold uppercase tracking-wider text-emerald-700">
                  Observed Strengths
                </div>
                {memory?.strengths && memory.strengths.length > 0 ? (
                  <ul className="space-y-1 text-xs text-slate-700">
                    {memory.strengths.map((s, i) => (
                      <li key={i} className="flex items-start gap-1.5">
                        <CheckCircle2 className="h-3.5 w-3.5 text-emerald-600 mt-0.5 shrink-0" />
                        <span>{s}</span>
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p className="text-xs text-slate-400">Complete drills or chat with your mentors to build your strengths profile.</p>
                )}
              </div>

              {/* Active Clinical Traps */}
              <div className="space-y-1.5">
                <div className="text-[11px] font-bold uppercase tracking-wider text-rose-700">
                  Clinical Traps & Gaps to Watch
                </div>
                {memory?.weaknesses_and_traps && memory.weaknesses_and_traps.length > 0 ? (
                  <ul className="space-y-1 text-xs text-slate-700">
                    {memory.weaknesses_and_traps.map((w, i) => (
                      <li key={i} className="flex items-start gap-1.5">
                        <ShieldAlert className="h-3.5 w-3.5 text-rose-500 mt-0.5 shrink-0" />
                        <span>{w}</span>
                      </li>
                    ))}
                  </ul>
                ) : (
                  <p className="text-xs text-slate-400">No recurring clinical traps logged yet.</p>
                )}
              </div>

              {/* Student Notes Shared */}
              {memory?.student_notes && memory.student_notes.length > 0 && (
                <div className="space-y-1.5 pt-2 border-t border-slate-100">
                  <div className="text-[11px] font-bold uppercase tracking-wider text-slate-500">
                    Notes You Shared with the Team
                  </div>
                  <div className="space-y-1.5">
                    {memory.student_notes.map((n, i) => (
                      <div key={i} className="rounded-lg bg-slate-50 border border-slate-200 px-2.5 py-1.5 text-xs text-slate-700">
                        &ldquo;{n}&rdquo;
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          </div>
        </div>
      )}

      {/* TAB 2: SHARED MENTOR DISCUSSION BOARD */}
      {subTab === "board" && (
        <div className="space-y-4">
          {/* Pinned Goals + Student Direct Note Composer */}
          <div className="bg-white rounded-2xl border border-slate-200 p-5 space-y-4 shadow-2xs">
            {memory?.pinned_goals && memory.pinned_goals.length > 0 && (
              <div className="rounded-xl bg-indigo-50/70 border border-indigo-200 px-4 py-3 flex flex-wrap items-center gap-2">
                <span className="inline-flex items-center gap-1 text-xs font-bold text-indigo-900">
                  <Pin className="h-3.5 w-3.5" />
                  Pinned Team Goals:
                </span>
                {memory.pinned_goals.map((g, i) => (
                  <span
                    key={i}
                    className="text-xs font-medium bg-white border border-indigo-200 text-indigo-950 rounded-full px-3 py-0.5"
                  >
                    {g}
                  </span>
                ))}
              </div>
            )}

            <form onSubmit={handlePostBoardNote} className="flex flex-col sm:flex-row gap-2.5">
              <input
                type="text"
                value={studentNote}
                onChange={(e) => setStudentNote(e.target.value)}
                placeholder="Post a note to all 3 mentors on the Shared Board (e.g., 'My O&G ward round is on Friday — help me focus on eclampsia & partograph!')"
                className="flex-1 rounded-xl border border-slate-300 px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
              />
              <button
                type="submit"
                disabled={postingNote || !studentNote.trim()}
                className="inline-flex items-center justify-center gap-2 rounded-xl bg-slate-900 px-5 py-2.5 text-xs font-bold text-white hover:bg-emerald-700 disabled:opacity-50"
              >
                {postingNote ? <Loader2 className="h-4 w-4 animate-spin" /> : <Send className="h-4 w-4" />}
                Post to Board
              </button>
            </form>

            {/* Filter Pills */}
            <div className="flex flex-wrap items-center gap-1.5">
              {[
                { id: "all", label: "All Board Posts" },
                { id: "council", label: "Council Discussions" },
                { id: "clinical", label: "Clinical Gaps & Safety" },
                { id: "wins", label: "Wins & Study Habits" },
                { id: "student", label: "My Notes & Chat Insights" },
              ].map((f) => (
                <button
                  key={f.id}
                  onClick={() => setBoardFilter(f.id)}
                  className={`rounded-full px-3 py-1 text-xs font-semibold border transition-colors ${
                    boardFilter === f.id
                      ? "bg-slate-900 border-slate-900 text-white"
                      : "bg-slate-50 border-slate-200 text-slate-600 hover:bg-slate-100"
                  }`}
                >
                  {f.label}
                </button>
              ))}
            </div>
          </div>

          {/* Live Board Stream */}
          {filteredBoardPosts.length === 0 ? (
            <div className="bg-white rounded-2xl border border-dashed border-slate-300 p-10 text-center text-sm text-slate-500">
              No posts on the Shared Board yet. Click <strong>Check-In</strong> on any mentor above or{" "}
              <strong>Convene Council Now</strong> to watch your 3 mentors collaborate!
            </div>
          ) : (
            <div className="space-y-3">
              {filteredBoardPosts.map((post) => {
                const st = MENTOR_STYLES[post.author_id] || MENTOR_STYLES.ada;
                const tagMeta = TAG_LABELS[post.tag] || { label: post.tag, cls: "bg-slate-100 text-slate-700" };
                return (
                  <div
                    key={post.id}
                    className={`bg-white rounded-2xl border ${st.border} p-4 flex items-start gap-3.5 shadow-2xs`}
                  >
                    <div
                      className={`h-9 w-9 rounded-xl ${st.avatarBg} font-extrabold text-xs flex items-center justify-center shrink-0 mt-0.5`}
                    >
                      {st.initials}
                    </div>
                    <div className="flex-1 min-w-0 space-y-1.5">
                      <div className="flex flex-wrap items-center justify-between gap-2">
                        <div className="flex flex-wrap items-center gap-2">
                          <span className="font-bold text-sm text-slate-900">{st.displayName}</span>
                          <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${tagMeta.cls}`}>
                            {tagMeta.label}
                          </span>
                          {post.post_type === "council_turn" || post.post_type === "council_verdict" ? (
                            <span className="text-[10px] font-semibold px-2 py-0.5 rounded-full bg-indigo-50 text-indigo-700 border border-indigo-200">
                              Council Roundtable
                            </span>
                          ) : post.post_type === "chat_insight" ? (
                            <span className="text-[10px] font-semibold px-2 py-0.5 rounded-full bg-teal-50 text-teal-700 border border-teal-200">
                              Synced from 1-on-1 Chat
                            </span>
                          ) : null}
                        </div>
                        <span className="text-[11px] text-slate-400 inline-flex items-center gap-1">
                          <Clock className="h-3 w-3" />
                          {formatTime(post.created_at)}
                        </span>
                      </div>
                      <MarkdownRenderer content={post.content} className="text-sm" />
                    </div>
                  </div>
                );
              })}
            </div>
          )}
        </div>
      )}

      {/* TAB 3: SEPARATE 1-ON-1 DIRECT MENTOR CHAT UI */}
      {subTab === "direct_chat" && (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-4 h-[calc(100vh-260px)] min-h-[560px]">
          {/* Left Mentor Selector (3 cols) */}
          <div className="lg:col-span-3 bg-white rounded-2xl border border-slate-200 p-3 flex flex-col gap-2 overflow-y-auto">
            <div className="px-2 py-1 text-[10px] font-bold uppercase tracking-wider text-slate-400">
              Choose a Mentor (Private Thread)
            </div>
            {mentors.map((m) => {
              const st = MENTOR_STYLES[m.id];
              const selected = activeAgent === m.id;
              return (
                <button
                  key={m.id}
                  onClick={() => setActiveAgent(m.id)}
                  className={`text-left rounded-xl p-3 border transition-all flex items-start gap-2.5 ${
                    selected
                      ? `${st.border} bg-slate-50 shadow-2xs ring-1 ring-emerald-500/20`
                      : "border-transparent hover:bg-slate-50"
                  }`}
                >
                  <div
                    className={`h-9 w-9 rounded-xl ${st.avatarBg} font-extrabold text-xs flex items-center justify-center shrink-0`}
                  >
                    {st.initials}
                  </div>
                  <div className="min-w-0">
                    <div className="font-bold text-xs text-slate-900">{m.name}</div>
                    <div className="text-[11px] text-slate-500 truncate">{m.title}</div>
                    <div className="text-[10px] text-emerald-700 font-medium mt-0.5">{m.cadence_label}</div>
                  </div>
                </button>
              );
            })}

            <div className="mt-auto rounded-xl bg-emerald-50/70 border border-emerald-200/80 p-3 text-[11px] text-emerald-900 leading-relaxed">
              <strong className="inline-flex items-center gap-1">
                <Zap className="h-3 w-3 text-emerald-600" />
                Shared Memory Active:
              </strong>{" "}
              Any key struggle or exam goal you share 1-on-1 automatically syncs to the Shared Board so all 3 mentors stay aligned!
            </div>
          </div>

          {/* Right Live Streaming 1-on-1 Chat Window (9 cols) */}
          <div className="lg:col-span-9 bg-white rounded-2xl border border-slate-200 flex flex-col overflow-hidden shadow-2xs">
            {/* Mentor Chat Header */}
            <div className="px-5 py-3 border-b border-slate-100 bg-slate-50/70 flex items-center justify-between gap-3">
              <div className="flex items-center gap-3">
                <div
                  className={`h-9 w-9 rounded-xl ${MENTOR_STYLES[activeAgent].avatarBg} font-extrabold text-xs flex items-center justify-center`}
                >
                  {MENTOR_STYLES[activeAgent].initials}
                </div>
                <div>
                  <div className="font-bold text-sm text-slate-900">
                    {activePersona?.name} — {activePersona?.title}
                  </div>
                  <div className="text-[11px] text-slate-500">{activePersona?.role_badge}</div>
                </div>
              </div>
              {directMsgs.length > 0 && (
                <button
                  onClick={handleClearDirectChat}
                  className="inline-flex items-center gap-1 rounded-lg border border-slate-200 bg-white px-2.5 py-1 text-[11px] font-semibold text-slate-500 hover:text-rose-600"
                >
                  <Trash2 className="h-3 w-3" />
                  Clear Thread
                </button>
              )}
            </div>

            {/* Scrollable Chat Messages */}
            <div ref={chatScrollRef} className="flex-1 overflow-y-auto px-5 py-5 space-y-5 bg-slate-50/30">
              {loadingChat ? (
                <div className="h-full flex items-center justify-center text-xs text-slate-500 gap-2">
                  <Loader2 className="h-4 w-4 animate-spin text-emerald-600" />
                  Loading your private conversation with {activePersona?.name}...
                </div>
              ) : directMsgs.length === 0 ? (
                <div className="max-w-2xl mx-auto py-6 space-y-5 text-center">
                  <div
                    className={`h-14 w-14 mx-auto rounded-2xl ${MENTOR_STYLES[activeAgent].avatarBg} font-extrabold text-lg flex items-center justify-center shadow-xs`}
                  >
                    {MENTOR_STYLES[activeAgent].initials}
                  </div>
                  <div>
                    <h3 className="text-lg font-extrabold text-slate-900">
                      Chat 1-on-1 with {activePersona?.name}
                    </h3>
                    <p className="text-xs text-slate-500 mt-1 max-w-md mx-auto">
                      {activePersona?.short_bio}
                    </p>
                  </div>
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5 text-left">
                    {(activePersona?.chat_starters || []).map((stPrompt) => (
                      <button
                        key={stPrompt}
                        onClick={() => sendDirectMessage(stPrompt)}
                        className="rounded-xl border border-slate-200 bg-white p-3.5 text-xs font-medium text-slate-700 hover:border-emerald-400 hover:text-emerald-900 hover:shadow-2xs transition-all"
                      >
                        {stPrompt}
                      </button>
                    ))}
                  </div>
                </div>
              ) : (
                <div className="max-w-3xl mx-auto space-y-5">
                  {directMsgs.map((m) =>
                    m.role === "user" ? (
                      <div key={m.id} className="flex justify-end">
                        <div className="max-w-[82%] rounded-2xl rounded-tr-sm bg-slate-900 text-white px-4 py-3 text-sm leading-relaxed">
                          {m.content}
                        </div>
                      </div>
                    ) : (
                      <div key={m.id} className="flex items-start gap-3">
                        <div
                          className={`h-8 w-8 rounded-xl ${MENTOR_STYLES[activeAgent].avatarBg} font-extrabold text-[11px] flex items-center justify-center shrink-0 mt-0.5`}
                        >
                          {MENTOR_STYLES[activeAgent].initials}
                        </div>
                        <div className="flex-1 min-w-0 space-y-2">
                          {m.statusText && !m.content && (
                            <div className="inline-flex items-center gap-2 rounded-xl bg-slate-100 border border-slate-200 px-3 py-2 text-xs text-slate-600">
                              <Loader2 className="h-3.5 w-3.5 animate-spin text-emerald-600" />
                              {m.statusText}
                            </div>
                          )}
                          {m.content && (
                            <div className="rounded-2xl border border-slate-200/90 bg-white px-5 py-4 shadow-2xs">
                              <div className={m.streaming ? "streaming-cursor" : ""}>
                                <MarkdownRenderer content={m.content} />
                              </div>
                            </div>
                          )}
                          {m.synced_to_board && (
                            <div className="inline-flex items-center gap-1.5 rounded-full bg-teal-50 border border-teal-200 px-2.5 py-0.5 text-[11px] font-semibold text-teal-800">
                              <CheckCircle2 className="h-3 w-3" />
                              Key insight shared to your Mentor Board so all 3 mentors remember it
                            </div>
                          )}
                        </div>
                      </div>
                    )
                  )}
                </div>
              )}
            </div>

            {/* Bottom Composer */}
            <div className="p-3.5 border-t border-slate-200 bg-white">
              <div className="max-w-3xl mx-auto flex items-end gap-2">
                <textarea
                  rows={2}
                  value={chatInput}
                  onChange={(e) => setChatInput(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === "Enter" && !e.shiftKey) {
                      e.preventDefault();
                      sendDirectMessage();
                    }
                  }}
                  placeholder={`Message ${activePersona?.name} directly...`}
                  className="flex-1 resize-none rounded-xl border border-slate-300 px-3.5 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
                />
                {streamingChat ? (
                  <button
                    onClick={stopDirectStream}
                    className="inline-flex items-center gap-1.5 rounded-xl bg-slate-900 px-4 py-2.5 text-xs font-bold text-white hover:bg-slate-800"
                  >
                    <Square className="h-3 w-3 fill-current" />
                    Stop
                  </button>
                ) : (
                  <button
                    onClick={() => sendDirectMessage()}
                    disabled={!chatInput.trim()}
                    className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-600 px-4 py-2.5 text-xs font-bold text-white hover:bg-emerald-700 disabled:opacity-45"
                  >
                    <Send className="h-3.5 w-3.5" />
                    Send
                  </button>
                )}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
