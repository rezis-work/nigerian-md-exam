"use client";

import React, { useEffect, useMemo, useRef, useState } from "react";
import Link from "next/link";
import {
  AlertTriangle,
  ArrowRight,
  Award,
  BookmarkPlus,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Clock,
  Layers,
  Loader2,
  MessageSquare,
  Mic,
  MicOff,
  PhoneCall,
  Play,
  RotateCcw,
  Search,
  Send,
  ShieldAlert,
  Sparkles,
  Square,
  Stethoscope,
  Target,
  Timer,
  Users,
  Volume2,
  VolumeX,
  XCircle,
} from "lucide-react";
import { api } from "@/lib/api";
import type {
  ExamTrack,
  OsceMessage,
  OsceScorecard,
  OsceStation,
  OsceStatsResponse,
  VoiceOsceStartResponse,
} from "@/lib/types";
import { MarkdownRenderer } from "@/components/MarkdownRenderer";
import { OsceCallRoom } from "@/components/OsceCallRoom";

interface Props {
  track: ExamTrack;
  onAttemptComplete?: () => void;
}

const STATION_TYPE_ORDER = [
  "all",
  "History Taking",
  "Counseling & Ethics",
  "Physical Examination",
  "Clinical Procedures",
  "Emergency & Data",
  "External Examiner Viva",
];

const DIFFICULTY_PILLS = [
  { id: "all", label: "All Levels" },
  { id: "foundation", label: "Lvl 1 • Foundation" },
  { id: "clinical", label: "Lvl 2 • Clinical Core" },
  { id: "hard", label: "Lvl 3 • Exam Mastery" },
];

const CIRCUIT_SIZES = [3, 5, 8];

export function OsceVivaView({ track, onAttemptComplete }: Props) {
  const [viewMode, setViewMode] = useState<"directory" | "circuit">("directory");
  const [stats, setStats] = useState<OsceStatsResponse | null>(null);
  const [stations, setStations] = useState<OsceStation[]>([]);
  const [loading, setLoading] = useState(true);

  // Directory filters
  const [typeFilter, setTypeFilter] = useState("all");
  const [subjectFilter, setSubjectFilter] = useState("all");
  const [difficultyFilter, setDifficultyFilter] = useState("all");
  const [searchQuery, setSearchQuery] = useState("");

  // Active Station State
  const [activeStation, setActiveStation] = useState<OsceStation | null>(null);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [startingStationId, setStartingStationId] = useState<string | null>(null);
  const [startingVoiceId, setStartingVoiceId] = useState<string | null>(null);
  const [activeVoiceCall, setActiveVoiceCall] = useState<VoiceOsceStartResponse | null>(null);
  const [voiceCallEnabled, setVoiceCallEnabled] = useState<boolean>(true);
  const [voiceError, setVoiceError] = useState<string | null>(null);
  const [transcript, setTranscript] = useState<OsceMessage[]>([]);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const [finishing, setFinishing] = useState(false);
  const [timeLeft, setTimeLeft] = useState(300);
  const [scorecard, setScorecard] = useState<OsceScorecard | null>(null);
  const [savedCard, setSavedCard] = useState(false);
  const [showTranscriptReview, setShowTranscriptReview] = useState(false);

  // Day-2 Multi-Station Circuit State
  const [circuitSize, setCircuitSize] = useState<number>(5);
  const [circuitDifficulty, setCircuitDifficulty] = useState("all");
  const [circuitMode, setCircuitMode] = useState<"voice" | "text">("voice");
  const [circuitQueue, setCircuitQueue] = useState<OsceStation[]>([]);
  const [circuitIdx, setCircuitIdx] = useState<number>(0);
  const [circuitResults, setCircuitResults] = useState<OsceScorecard[]>([]);
  const [showCircuitSummary, setShowCircuitSummary] = useState(false);
  const [launchingCircuit, setLaunchingCircuit] = useState(false);

  // Voice controls (Browser Web Speech API)
  const [voiceOutput, setVoiceOutput] = useState(false);
  const [listening, setListening] = useState(false);
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const recognitionRef = useRef<any>(null);
  const chatScrollRef = useRef<HTMLDivElement>(null);

  const loadData = async () => {
    setLoading(true);
    try {
      const [stStats, stList, voiceSt] = await Promise.all([
        api.getOsceStats(track.id),
        api.getOsceStations(track.id),
        api.getVoiceOsceStatus().catch(() => ({ enabled: false, realtime_model: "", provider: "" })),
      ]);
      setStats(stStats);
      setStations(stList.stations);
      setVoiceCallEnabled(Boolean(voiceSt.enabled));
      if (!voiceSt.enabled) setCircuitMode("text");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    setSessionId(null);
    setActiveStation(null);
    setActiveVoiceCall(null);
    setScorecard(null);
    setVoiceError(null);
    setCircuitQueue([]);
    setCircuitResults([]);
    setShowCircuitSummary(false);
    setViewMode("directory");
    setTypeFilter("all");
    setSubjectFilter("all");
    setDifficultyFilter("all");
    setSearchQuery("");
    loadData();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [track.id]);

  // Smooth inner-container scroll only (never hijacks outer window)
  useEffect(() => {
    if (chatScrollRef.current) {
      chatScrollRef.current.scrollTop = chatScrollRef.current.scrollHeight;
    }
  }, [transcript]);

  // Live 5-minute station bell countdown
  useEffect(() => {
    if (!sessionId || scorecard) return;
    const t = setInterval(() => {
      setTimeLeft((prev) => (prev > 0 ? prev - 1 : 0));
    }, 1000);
    return () => clearInterval(t);
  }, [sessionId, scorecard]);

  const speak = (text: string) => {
    if (!voiceOutput || typeof window === "undefined" || !("speechSynthesis" in window)) return;
    window.speechSynthesis.cancel();
    const utter = new SpeechSynthesisUtterance(text);
    utter.rate = 1.02;
    window.speechSynthesis.speak(utter);
  };

  const toggleMic = () => {
    if (typeof window === "undefined") return;
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    const SpeechRecognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    if (!SpeechRecognition) {
      alert("Voice input requires Chrome, Edge, or Safari SpeechRecognition support.");
      return;
    }
    if (listening && recognitionRef.current) {
      recognitionRef.current.stop();
      setListening(false);
      return;
    }
    const rec = new SpeechRecognition();
    rec.lang = "en-NG";
    rec.interimResults = false;
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    rec.onresult = (event: any) => {
      const spoken = event.results?.[0]?.[0]?.transcript || "";
      if (spoken) setInput((prev) => (prev ? `${prev} ${spoken}` : spoken));
    };
    rec.onend = () => setListening(false);
    rec.onerror = () => setListening(false);
    recognitionRef.current = rec;
    rec.start();
    setListening(true);
  };

  const startStation = async (station: OsceStation, inCircuit = false) => {
    setStartingStationId(station.id);
    setActiveVoiceCall(null);
    setVoiceError(null);
    setScorecard(null);
    setSavedCard(false);
    setShowTranscriptReview(false);
    setTranscript([]);
    setInput("");
    if (!inCircuit) {
      setCircuitQueue([]);
      setCircuitResults([]);
      setShowCircuitSummary(false);
    }
    try {
      const res = await api.startOsce(station.id, track.id);
      setSessionId(res.session_id);
      setActiveStation(res.station);
      setTranscript(res.transcript);
      setTimeLeft(res.station.time_limit_sec || 300);
      if (res.transcript[0]) speak(res.transcript[0].text);
    } finally {
      setStartingStationId(null);
    }
  };

  const startVoiceStation = async (station: OsceStation, inCircuit = false) => {
    setStartingVoiceId(station.id);
    setVoiceError(null);
    setScorecard(null);
    setSavedCard(false);
    setShowTranscriptReview(false);
    setTranscript([]);
    setInput("");
    if (!inCircuit) {
      setCircuitQueue([]);
      setCircuitResults([]);
      setShowCircuitSummary(false);
    }
    try {
      const res = await api.startVoiceOsce(station.id, track.id);
      setSessionId(res.session_id);
      setActiveStation(res.station);
      setActiveVoiceCall(res);
      setTimeLeft(res.station.time_limit_sec || 300);
    } catch (err: unknown) {
      setVoiceError(err instanceof Error ? err.message : "Could not launch Live Voice OSCE Call.");
    } finally {
      setStartingVoiceId(null);
    }
  };

  const handleVoiceCallCompleted = (sc: OsceScorecard) => {
    setActiveVoiceCall(null);
    setScorecard(sc);
    if (sc.transcript) setTranscript(sc.transcript);
    if (circuitQueue.length > 0) {
      setCircuitResults((prev) => [...prev, sc]);
    }
    api.getOsceStats(track.id).then(setStats).catch(() => {});
    onAttemptComplete?.();
  };

  const launchDay2Circuit = async () => {
    setLaunchingCircuit(true);
    setShowCircuitSummary(false);
    setCircuitResults([]);
    setCircuitIdx(0);
    setVoiceError(null);
    try {
      const res = await api.getOsceStations(track.id, {
        difficulty: circuitDifficulty,
        circuit_size: circuitSize,
      });
      if (res.stations.length > 0) {
        setCircuitQueue(res.stations);
        if (circuitMode === "voice" && voiceCallEnabled) {
          await startVoiceStation(res.stations[0], true);
        } else {
          await startStation(res.stations[0], true);
        }
      }
    } finally {
      setLaunchingCircuit(false);
    }
  };

  const sendMessage = async (overrideMsg?: string) => {
    const msg = (overrideMsg ?? input).trim();
    if (!sessionId || !msg || sending) return;
    if (!overrideMsg) setInput("");
    setSending(true);
    try {
      const res = await api.sendOsceMessage(sessionId, msg);
      setTranscript(res.transcript);
      speak(res.reply.text);
    } finally {
      setSending(false);
    }
  };

  const finishStation = async () => {
    if (!sessionId || finishing) return;
    setFinishing(true);
    try {
      const sc = await api.finishOsce(sessionId);
      setScorecard(sc);
      if (circuitQueue.length > 0) {
        setCircuitResults((prev) => [...prev, sc]);
      }
      api.getOsceStats(track.id).then(setStats).catch(() => {});
      onAttemptComplete?.();
    } finally {
      setFinishing(false);
    }
  };

  const advanceCircuit = async () => {
    const nextIdx = circuitIdx + 1;
    if (nextIdx < circuitQueue.length) {
      setCircuitIdx(nextIdx);
      if (circuitMode === "voice" && voiceCallEnabled) {
        await startVoiceStation(circuitQueue[nextIdx], true);
      } else {
        await startStation(circuitQueue[nextIdx], true);
      }
    } else {
      setSessionId(null);
      setActiveStation(null);
      setScorecard(null);
      setShowCircuitSummary(true);
    }
  };

  const saveScorecardFlashcard = async () => {
    if (!scorecard || !activeStation) return;
    await api.createFlashcard({
      exam_track: track.id,
      subject: activeStation.subject,
      front: `[OSCE Station] ${scorecard.station_title}`,
      back: scorecard.model_summary || scorecard.examiner_feedback,
      citation: "MDCN Day-2 OSCE / MBBS Clinical Blueprint",
    });
    setSavedCard(true);
    onAttemptComplete?.();
  };

  const filteredStations = useMemo(() => {
    return stations.filter((s) => {
      if (typeFilter !== "all" && s.station_type !== typeFilter) return false;
      if (subjectFilter !== "all" && s.subject !== subjectFilter) return false;
      if (difficultyFilter !== "all" && (s.difficulty || "clinical") !== difficultyFilter) return false;
      if (searchQuery.trim()) {
        const q = searchQuery.toLowerCase();
        const hay = `${s.title} ${s.subject} ${s.station_type} ${s.candidate_instructions} ${s.ai_role}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });
  }, [stations, typeFilter, subjectFilter, difficultyFilter, searchQuery]);

  const availableTypes = useMemo(() => {
    const present = Object.keys(stats?.by_type || {});
    return [
      "all",
      ...STATION_TYPE_ORDER.filter((t) => t !== "all" && present.includes(t)),
      ...present.filter((t) => !STATION_TYPE_ORDER.includes(t)),
    ];
  }, [stats]);

  const availableSubjects = useMemo(() => Object.keys(stats?.by_subject || {}).sort(), [stats]);

  const formatTimer = (sec: number) =>
    `${String(Math.floor(sec / 60)).padStart(2, "0")}:${String(sec % 60).padStart(2, "0")}`;

  const isInCircuit = circuitQueue.length > 0;

  if (loading) {
    return (
      <div className="bg-white rounded-2xl border border-slate-200 p-12 text-center text-sm text-slate-500">
        <Loader2 className="h-6 w-6 animate-spin mx-auto mb-2 text-rose-600" />
        Loading OSCE &amp; Viva Stations...
      </div>
    );
  }

  // =========================================================================
  // DAY-2 CIRCUIT AGGREGATE SUMMARY SCORECARD
  // =========================================================================
  if (showCircuitSummary && circuitResults.length > 0) {
    const totalCount = circuitResults.length;
    const passedCount = circuitResults.filter((r) => r.passed).length;
    const safetyFails = circuitResults.filter((r) => r.critical_safety_failed).length;
    const avgPct = Math.round(
      circuitResults.reduce((acc, r) => acc + r.score_percent, 0) / Math.max(totalCount, 1)
    );
    const circuitPassed = avgPct >= track.pass_mark && safetyFails === 0;

    return (
      <div className="space-y-5">
        <div
          className={`rounded-2xl border p-6 ${
            circuitPassed ? "bg-emerald-50 border-emerald-200" : "bg-rose-50 border-rose-200"
          }`}
        >
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <div className="text-xs font-bold uppercase tracking-wider text-slate-600">
                MDCN Day-2 OSCE Circuit Summary ({totalCount} Stations)
              </div>
              <div className="text-3xl font-extrabold text-slate-900 mt-1">
                {avgPct}% Average — {passedCount}/{totalCount} Stations Passed
              </div>
              <p className="text-xs font-medium text-slate-800 mt-1.5">
                {circuitPassed
                  ? "Strong Day-2 OSCE readiness! Zero critical safety violations across the circuit."
                  : safetyFails > 0
                  ? `${safetyFails} station(s) triggered a Critical Safety Fail — review safety traps below before exam day.`
                  : `Overall score below ${track.pass_mark}% pass mark — review missed checklist domains below.`}
              </p>
            </div>
            <button
              onClick={() => {
                setShowCircuitSummary(false);
                setCircuitQueue([]);
                setCircuitResults([]);
                setViewMode("directory");
              }}
              className="rounded-xl bg-slate-900 px-5 py-2.5 text-xs font-bold text-white hover:bg-slate-800"
            >
              Return to OSCE Directory
            </button>
          </div>
        </div>

        <div className="space-y-3">
          {circuitResults.map((sc, idx) => (
            <div key={`${sc.station_id}-${idx}`} className="bg-white rounded-2xl border border-slate-200 p-5 space-y-2">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  {sc.passed ? (
                    <CheckCircle2 className="h-5 w-5 text-emerald-600" />
                  ) : (
                    <XCircle className="h-5 w-5 text-rose-600" />
                  )}
                  <span className="font-bold text-sm text-slate-900">
                    Station {idx + 1}: {sc.station_title}
                  </span>
                </div>
                <div className="flex items-center gap-2">
                  {sc.critical_safety_failed && (
                    <span className="text-[11px] font-bold px-2.5 py-0.5 rounded-full bg-rose-100 text-rose-800">
                      Critical Safety Fail
                    </span>
                  )}
                  <span className="text-xs font-extrabold text-slate-900">{sc.score_percent}%</span>
                </div>
              </div>
              <p className="text-xs text-slate-600">{sc.examiner_feedback}</p>
            </div>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-5">
      {!sessionId ? (
        /* ================================================================= */
        /* LOBBY: DIRECTORY + DAY-2 MULTI-STATION CIRCUIT SETUP              */
        /* ================================================================= */
        <div className="space-y-5">
          {/* Top Coverage Banner & Mode Toggle */}
          <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-2xs flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
            <div className="space-y-1">
              <div className="flex flex-wrap items-center gap-2">
                <span className="inline-flex items-center gap-1.5 rounded-full bg-rose-50 border border-rose-200 px-3 py-0.5 text-xs font-bold text-rose-800">
                  <Stethoscope className="h-3.5 w-3.5" />
                  {track.id === "mdcn"
                    ? "MDCN Day-2 Clinical OSCE"
                    : "MBBS Clinical OSCE & External Viva"}
                </span>
                <span className="text-xs text-slate-500">5-Minute Bell • Nigerian Checklists • Critical Safety Gates</span>
              </div>
              <h1 className="text-xl font-extrabold text-slate-900">
                {track.id === "mdcn"
                  ? `MDCN Day-2 OSCE Station Simulator (${stats?.total_available ?? stations.length} Stations)`
                  : `MBBS OSCE & External Examiner Viva Simulator (${stats?.total_available ?? stations.length} Stations)`}
              </h1>
              <p className="text-xs text-slate-600">
                Full coverage across History Taking, Counseling &amp; Ethics, Physical Examination, Practical Procedures, Emergency Management, Prescriptions &amp; Vivas—via text or voice.
              </p>
            </div>

            <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-3 shrink-0">
              <div className="grid grid-cols-4 gap-2 text-center">
                <div className="rounded-xl bg-slate-50 border border-slate-200 px-3 py-1.5">
                  <div className="text-base font-extrabold text-slate-900">{stats?.total_available ?? stations.length}</div>
                  <div className="text-[10px] font-semibold text-slate-500">Total</div>
                </div>
                <div className="rounded-xl bg-emerald-50/70 border border-emerald-200 px-3 py-1.5">
                  <div className="text-base font-extrabold text-emerald-800">{stats?.passed_station_count ?? 0}</div>
                  <div className="text-[10px] font-semibold text-emerald-700">Passed</div>
                </div>
                <div className="rounded-xl bg-sky-50/70 border border-sky-200 px-3 py-1.5">
                  <div className="text-base font-extrabold text-sky-800">{stats?.by_difficulty.clinical ?? 0}</div>
                  <div className="text-[10px] font-semibold text-sky-700">Lvl 2</div>
                </div>
                <div className="rounded-xl bg-amber-50/70 border border-amber-200 px-3 py-1.5">
                  <div className="text-base font-extrabold text-amber-800">{stats?.by_difficulty.hard ?? 0}</div>
                  <div className="text-[10px] font-semibold text-amber-700">Lvl 3</div>
                </div>
              </div>

              <div className="inline-flex rounded-xl bg-slate-100 p-1 border border-slate-200">
                <button
                  onClick={() => setViewMode("directory")}
                  className={`inline-flex items-center gap-1.5 rounded-lg px-3.5 py-2 text-xs font-bold transition-all ${
                    viewMode === "directory"
                      ? "bg-white text-rose-800 shadow-2xs"
                      : "text-slate-600 hover:text-slate-900"
                  }`}
                >
                  <Layers className="h-3.5 w-3.5" />
                  All Stations
                </button>
                <button
                  onClick={() => setViewMode("circuit")}
                  className={`inline-flex items-center gap-1.5 rounded-lg px-3.5 py-2 text-xs font-bold transition-all ${
                    viewMode === "circuit"
                      ? "bg-rose-600 text-white shadow-2xs"
                      : "text-slate-600 hover:text-slate-900"
                  }`}
                >
                  <Timer className="h-3.5 w-3.5" />
                  Day-2 Circuit
                </button>
              </div>
            </div>
          </div>

          {viewMode === "circuit" ? (
            /* DAY-2 MULTI-STATION CIRCUIT BUILDER */
            <div className="bg-white rounded-2xl border border-slate-200 p-6 space-y-5 shadow-2xs">
              <div>
                <h2 className="text-lg font-extrabold text-slate-900">
                  Full MDCN Day-2 5-Minute OSCE Circuit Simulator
                </h2>
                <p className="text-xs text-slate-600 mt-1">
                  Simulates the real rotating 5-minute bell exam: automatically balances stations across History Taking, Counseling &amp; Ethics, Physical Examination, Practical Procedures, and Emergency Management, then awards a combined Day-2 Circuit Pass/Fail verdict.
                </p>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="space-y-2">
                  <label className="text-xs font-bold uppercase tracking-wider text-slate-500">
                    1. Circuit Length
                  </label>
                  <div className="flex gap-2">
                    {CIRCUIT_SIZES.map((sz) => (
                      <button
                        key={sz}
                        onClick={() => setCircuitSize(sz)}
                        className={`flex-1 rounded-xl py-2.5 text-xs font-bold border transition-all ${
                          circuitSize === sz
                            ? "bg-slate-900 border-slate-900 text-white"
                            : "bg-white border-slate-200 text-slate-700 hover:bg-slate-50"
                        }`}
                      >
                        {sz} Stations ({sz * 5} min)
                      </button>
                    ))}
                  </div>
                </div>

                <div className="space-y-2">
                  <label className="text-xs font-bold uppercase tracking-wider text-slate-500">
                    2. Difficulty Calibration
                  </label>
                  <select
                    value={circuitDifficulty}
                    onChange={(e) => setCircuitDifficulty(e.target.value)}
                    className="w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-xs font-semibold text-slate-800"
                  >
                    {DIFFICULTY_PILLS.map((d) => (
                      <option key={d.id} value={d.id}>
                        {d.label}
                      </option>
                    ))}
                  </select>
                </div>
              </div>

              <div className="pt-3 border-t border-slate-100 flex flex-wrap items-center justify-between gap-3">
                <div className="inline-flex items-center rounded-xl bg-slate-100 p-1 border border-slate-200 text-xs font-bold">
                  <button
                    type="button"
                    disabled={!voiceCallEnabled}
                    onClick={() => setCircuitMode("voice")}
                    className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 transition-all disabled:opacity-50 ${
                      circuitMode === "voice" && voiceCallEnabled
                        ? "bg-emerald-600 text-white shadow-2xs"
                        : "text-slate-600 hover:text-slate-900"
                    }`}
                  >
                    <PhoneCall className="h-3.5 w-3.5" />
                    Live Voice/Video Call
                  </button>
                  <button
                    type="button"
                    onClick={() => setCircuitMode("text")}
                    className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 transition-all ${
                      circuitMode === "text" || !voiceCallEnabled
                        ? "bg-slate-900 text-white shadow-2xs"
                        : "text-slate-600 hover:text-slate-900"
                    }`}
                  >
                    <MessageSquare className="h-3.5 w-3.5" />
                    Text Simulation
                  </button>
                </div>

                <button
                  onClick={launchDay2Circuit}
                  disabled={launchingCircuit}
                  className={`inline-flex items-center gap-2 rounded-xl px-6 py-2.5 text-xs font-bold text-white disabled:opacity-50 shadow-xs ${
                    circuitMode === "voice" && voiceCallEnabled
                      ? "bg-emerald-600 hover:bg-emerald-700"
                      : "bg-rose-600 hover:bg-rose-700"
                  }`}
                >
                  {launchingCircuit ? (
                    <Loader2 className="h-4 w-4 animate-spin" />
                  ) : circuitMode === "voice" && voiceCallEnabled ? (
                    <PhoneCall className="h-4 w-4" />
                  ) : (
                    <Play className="h-4 w-4" />
                  )}
                  Launch {circuitSize}-Station{" "}
                  {circuitMode === "voice" && voiceCallEnabled ? "Live Voice Circuit" : "Day-2 Circuit"}
                </button>
              </div>
            </div>
          ) : (
            /* INDIVIDUAL STATION DIRECTORY WITH FILTERS */
            <>
              <div className="bg-white rounded-2xl border border-slate-200 p-4 space-y-3 shadow-2xs">
                <div className="flex flex-wrap items-center gap-1.5">
                  {availableTypes.map((tp) => {
                    const cnt =
                      tp === "all" ? stats?.total_available ?? stations.length : stats?.by_type[tp] ?? 0;
                    const active = typeFilter === tp;
                    return (
                      <button
                        key={tp}
                        onClick={() => setTypeFilter(tp)}
                        className={`rounded-full px-3 py-1.5 text-xs font-semibold border transition-all ${
                          active
                            ? "bg-rose-600 border-rose-600 text-white shadow-2xs"
                            : "bg-slate-50 border-slate-200 text-slate-700 hover:bg-slate-100"
                        }`}
                      >
                        {tp === "all" ? "All Station Types" : tp} ({cnt})
                      </button>
                    );
                  })}
                </div>

                <div className="flex flex-col md:flex-row md:items-center justify-between gap-2.5 pt-2 border-t border-slate-100">
                  <div className="flex flex-wrap items-center gap-2">
                    <select
                      value={subjectFilter}
                      onChange={(e) => setSubjectFilter(e.target.value)}
                      className="rounded-xl border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs font-semibold text-slate-700"
                    >
                      <option value="all">All Subjects</option>
                      {availableSubjects.map((s) => (
                        <option key={s} value={s}>
                          {s} ({stats?.by_subject[s] ?? 0})
                        </option>
                      ))}
                    </select>

                    <div className="flex flex-wrap gap-1.5">
                      {DIFFICULTY_PILLS.map((dp) => (
                        <button
                          key={dp.id}
                          onClick={() => setDifficultyFilter(dp.id)}
                          className={`rounded-lg px-2.5 py-1 text-[11px] font-bold border transition-all ${
                            difficultyFilter === dp.id
                              ? "bg-slate-900 border-slate-900 text-white"
                              : "bg-white border-slate-200 text-slate-600 hover:bg-slate-50"
                          }`}
                        >
                          {dp.label}
                        </button>
                      ))}
                    </div>
                  </div>

                  <div className="relative w-full md:w-64">
                    <Search className="h-3.5 w-3.5 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
                    <input
                      value={searchQuery}
                      onChange={(e) => setSearchQuery(e.target.value)}
                      placeholder="Search PPH, DKA, SPIKES, Leopold..."
                      className="w-full rounded-xl border border-slate-200 bg-slate-50 pl-8 pr-3 py-1.5 text-xs text-slate-800 focus:bg-white focus:outline-none focus:ring-2 focus:ring-rose-500"
                    />
                  </div>
                </div>
              </div>

              {voiceError && (
                <div className="rounded-xl bg-rose-50 border border-rose-200 px-4 py-3 text-xs font-semibold text-rose-800 flex items-center justify-between gap-2">
                  <span>{voiceError}</span>
                  <button
                    type="button"
                    onClick={() => setVoiceError(null)}
                    className="text-rose-600 hover:underline font-bold"
                  >
                    Dismiss
                  </button>
                </div>
              )}

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {filteredStations.map((st) => {
                  const hist = stats?.completed_stations?.[st.id];
                  const isStarting = startingStationId === st.id;
                  const isStartingVoice = startingVoiceId === st.id;
                  return (
                    <div
                      key={st.id}
                      className="bg-white rounded-2xl border border-slate-200 p-5 flex flex-col justify-between gap-4 hover:border-rose-300 transition-all shadow-2xs"
                    >
                      <div className="space-y-2.5">
                        <div className="flex flex-wrap items-center justify-between gap-1.5">
                          <div className="flex flex-wrap items-center gap-1.5">
                            <span className="text-[11px] font-bold px-2.5 py-0.5 rounded-full bg-rose-100 text-rose-800">
                              {st.station_type}
                            </span>
                            <span className="text-[11px] font-medium px-2.5 py-0.5 rounded-full bg-slate-100 text-slate-700">
                              {st.subject}
                            </span>
                            <span
                              className={`text-[10px] font-bold px-2 py-0.5 rounded-full border ${
                                st.difficulty === "hard"
                                  ? "bg-amber-50 border-amber-200 text-amber-800"
                                  : st.difficulty === "foundation"
                                  ? "bg-emerald-50 border-emerald-200 text-emerald-800"
                                  : "bg-sky-50 border-sky-200 text-sky-800"
                              }`}
                            >
                              <Award className="h-3 w-3 inline mr-0.5" />
                              {st.difficulty_label || "Lvl 2"}
                            </span>
                          </div>

                          {hist && (
                            <span
                              className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${
                                hist.passed
                                  ? "bg-emerald-100 text-emerald-800"
                                  : "bg-rose-100 text-rose-800"
                              }`}
                            >
                              {hist.passed ? `Passed (${hist.best_score}%)` : `Best ${hist.best_score}%`}
                            </span>
                          )}
                        </div>

                        <h3 className="font-bold text-sm text-slate-900 leading-snug">{st.title}</h3>
                        <p className="text-xs text-slate-600 leading-relaxed line-clamp-3">
                          {st.candidate_instructions}
                        </p>

                        <div className="flex flex-wrap items-center gap-3 text-[11px] text-slate-500 pt-1">
                          <span>
                            Role: <strong className="text-slate-700">{st.ai_role}</strong>
                          </span>
                          <span className="inline-flex items-center gap-1">
                            <Clock className="h-3 w-3" /> {Math.round(st.time_limit_sec / 60)} min
                          </span>
                          {(st.safety_flag_count ?? 0) > 0 && (
                            <span className="inline-flex items-center gap-1 text-amber-700 font-semibold">
                              <ShieldAlert className="h-3 w-3" /> {st.safety_flag_count} Safety Gate
                              {(st.safety_flag_count ?? 0) > 1 ? "s" : ""}
                            </span>
                          )}
                        </div>
                      </div>

                      <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                        {voiceCallEnabled && (
                          <button
                            onClick={() => startVoiceStation(st)}
                            disabled={isStartingVoice || isStarting}
                            className="inline-flex items-center justify-center gap-1.5 rounded-xl bg-emerald-600 px-3.5 py-2.5 text-xs font-bold text-white hover:bg-emerald-700 disabled:opacity-60 shadow-2xs"
                          >
                            {isStartingVoice ? (
                              <Loader2 className="h-3.5 w-3.5 animate-spin" />
                            ) : (
                              <PhoneCall className="h-3.5 w-3.5" />
                            )}
                            {isStartingVoice ? "Dialing Room..." : "Start Live Call"}
                          </button>
                        )}
                        <button
                          onClick={() => startStation(st)}
                          disabled={isStarting || isStartingVoice}
                          className={`inline-flex items-center justify-center gap-1.5 rounded-xl px-3.5 py-2.5 text-xs font-bold disabled:opacity-60 ${
                            voiceCallEnabled
                              ? "border border-slate-300 bg-white text-slate-800 hover:bg-slate-50"
                              : "sm:col-span-2 bg-rose-600 text-white hover:bg-rose-700"
                          }`}
                        >
                          {isStarting ? (
                            <Loader2 className="h-3.5 w-3.5 animate-spin" />
                          ) : (
                            <MessageSquare className="h-3.5 w-3.5" />
                          )}
                          {isStarting ? "Entering..." : "Text Station"}
                        </button>
                      </div>
                    </div>
                  );
                })}
              </div>

              {filteredStations.length === 0 && (
                <div className="bg-white rounded-2xl border border-slate-200 p-10 text-center text-xs text-slate-500">
                  No OSCE stations match your current filters. Clear search or switch back to &ldquo;All Station Types&rdquo;.
                </div>
              )}
            </>
          )}
        </div>
      ) : scorecard ? (
        /* ================================================================= */
        /* OSCE RUBRIC & CRITICAL SAFETY SCORECARD                           */
        /* ================================================================= */
        <div className="space-y-5">
          {/* Hero Feedback & Verdict Banner */}
          <div
            className={`rounded-2xl border p-6 ${
              scorecard.passed ? "bg-emerald-50 border-emerald-200" : "bg-rose-50 border-rose-200"
            }`}
          >
            <div className="flex flex-wrap items-start justify-between gap-4">
              <div className="space-y-2">
                <div className="flex flex-wrap items-center gap-2">
                  <span className="text-xs font-bold uppercase tracking-wider text-slate-600">
                    {isInCircuit
                      ? `Day-2 Circuit Station ${circuitIdx + 1} of ${circuitQueue.length} — `
                      : "OSCE / Viva Examiner Scorecard — "}
                    {scorecard.station_title}
                  </span>
                  {scorecard.mode === "voice_call" && (
                    <span className="inline-flex items-center gap-1 rounded-full bg-emerald-700 text-white px-2.5 py-0.5 text-[10px] font-bold">
                      <PhoneCall className="h-3 w-3" />
                      Live Voice Call
                    </span>
                  )}
                  {scorecard.communication_rating && (
                    <span className="inline-flex items-center gap-1 rounded-full bg-white/90 border border-slate-200 px-2.5 py-0.5 text-[10px] font-bold text-slate-800">
                      Communication: {scorecard.communication_rating}
                    </span>
                  )}
                </div>
                <div className="text-3xl font-extrabold text-slate-900">
                  {scorecard.score_percent}% ({scorecard.earned_points}/{scorecard.total_points} pts) —{" "}
                  <span className={scorecard.passed ? "text-emerald-700" : "text-rose-700"}>
                    {scorecard.passed ? "STATION PASS" : "STATION FAIL"}
                  </span>
                </div>
                <p className="text-xs text-slate-700 max-w-2xl leading-relaxed">
                  {scorecard.examiner_feedback}
                </p>
              </div>

              <div className="flex flex-wrap items-center gap-2">
                <button
                  onClick={saveScorecardFlashcard}
                  disabled={savedCard}
                  className="inline-flex items-center gap-1.5 rounded-xl border border-amber-300 bg-amber-50 px-4 py-2.5 text-xs font-bold text-amber-900 hover:bg-amber-100 disabled:opacity-60"
                >
                  <BookmarkPlus className="h-3.5 w-3.5" />
                  {savedCard ? "Saved!" : "Save Summary Card"}
                </button>

                {isInCircuit ? (
                  <button
                    onClick={advanceCircuit}
                    className="inline-flex items-center gap-1.5 rounded-xl bg-rose-600 px-5 py-2.5 text-xs font-bold text-white hover:bg-rose-700"
                  >
                    {circuitIdx + 1 < circuitQueue.length
                      ? `Next Circuit Station (${circuitIdx + 2}/${circuitQueue.length})`
                      : "View Day-2 Circuit Summary"}
                    <ArrowRight className="h-3.5 w-3.5" />
                  </button>
                ) : (
                  <>
                    <button
                      onClick={() =>
                        activeStation &&
                        (scorecard.mode === "voice_call" && voiceCallEnabled
                          ? startVoiceStation(activeStation)
                          : startStation(activeStation))
                      }
                      className="inline-flex items-center gap-1.5 rounded-xl border border-slate-300 bg-white px-4 py-2.5 text-xs font-bold text-slate-700 hover:bg-slate-50"
                    >
                      <RotateCcw className="h-3.5 w-3.5" />
                      {scorecard.mode === "voice_call" ? "Retry Live Call" : "Retry Station"}
                    </button>
                    <button
                      onClick={() => {
                        setSessionId(null);
                        setActiveVoiceCall(null);
                        setScorecard(null);
                      }}
                      className="rounded-xl bg-slate-900 px-4 py-2.5 text-xs font-bold text-white hover:bg-slate-800"
                    >
                      Back to All Stations
                    </button>
                  </>
                )}
              </div>
            </div>

            {/* Automatic Mentor Board Debrief Confirmation Strip */}
            {scorecard.shared_to_mentor_board && (
              <div className="mt-4 pt-4 border-t border-black/10 flex flex-wrap items-center justify-between gap-3">
                <div className="flex items-center gap-2 text-xs text-slate-800">
                  <span className="inline-flex h-7 w-7 items-center justify-center rounded-lg bg-emerald-600 text-white shrink-0">
                    <Users className="h-3.5 w-3.5" />
                  </span>
                  <div>
                    <span className="font-bold text-slate-900">
                      Debrief automatically shared to your Shared Mentor Board
                    </span>
                    <span className="text-slate-600">
                      {" "}
                      — Dr. Ada, Prof. Emeka &amp; Tunde now see your strengths, clinical gaps, and safety results to personalize your coaching.
                    </span>
                  </div>
                </div>
                <Link
                  href="/mentors"
                  className="inline-flex items-center gap-1.5 rounded-xl bg-slate-900 px-3.5 py-2 text-xs font-bold text-white hover:bg-slate-800 shrink-0"
                >
                  Open Mentor Board
                  <ArrowRight className="h-3.5 w-3.5" />
                </Link>
              </div>
            )}
          </div>

          {/* Strengths vs. Priority Clinical Improvements */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
            <div className="bg-white rounded-2xl border border-emerald-200 p-5 space-y-3 shadow-2xs">
              <h3 className="font-bold text-sm text-emerald-950 flex items-center gap-2">
                <Sparkles className="h-4 w-4 text-emerald-600" />
                What You Did Well (Strengths)
              </h3>
              <ul className="space-y-2 text-xs text-slate-700">
                {(scorecard.strengths && scorecard.strengths.length > 0
                  ? scorecard.strengths
                  : scorecard.checklist_results.filter((c) => c.met).map((c) => c.criterion).slice(0, 3)
                ).map((s, idx) => (
                  <li key={idx} className="flex items-start gap-2 rounded-xl bg-emerald-50/70 px-3 py-2">
                    <CheckCircle2 className="h-4 w-4 text-emerald-600 shrink-0 mt-0.5" />
                    <span className="leading-relaxed">{s}</span>
                  </li>
                ))}
              </ul>
            </div>

            <div className="bg-white rounded-2xl border border-amber-200 p-5 space-y-3 shadow-2xs">
              <h3 className="font-bold text-sm text-amber-950 flex items-center gap-2">
                <Target className="h-4 w-4 text-amber-600" />
                Key Improvements &amp; Examiner Coaching
              </h3>
              <ul className="space-y-2 text-xs text-slate-700">
                {(scorecard.top_improvements || []).map((imp, idx) => (
                  <li key={idx} className="flex items-start gap-2.5 rounded-xl bg-amber-50/70 px-3 py-2">
                    <span className="h-5 w-5 rounded-full bg-amber-600 text-white text-[10px] font-bold inline-flex items-center justify-center shrink-0 mt-0.5">
                      {idx + 1}
                    </span>
                    <span className="leading-relaxed">{imp}</span>
                  </li>
                ))}
              </ul>
              {scorecard.next_study_action && (
                <div className="rounded-xl bg-slate-900 text-white px-3.5 py-2.5 text-xs">
                  <span className="font-bold text-emerald-300 uppercase text-[10px] tracking-wider block">
                    Recommended Next Step
                  </span>
                  <span className="mt-0.5 block text-slate-100">{scorecard.next_study_action}</span>
                </div>
              )}
            </div>
          </div>

          {/* Critical Safety Gate Checks */}
          <div className="bg-white rounded-2xl border border-slate-200 p-5 space-y-3">
            <h3 className="font-bold text-sm text-slate-900 flex items-center gap-2">
              <ShieldAlert className="h-4 w-4 text-rose-600" />
              MDCN Critical Safety Checks
            </h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              {scorecard.safety_results.map((sr) => (
                <div
                  key={sr.id}
                  className={`rounded-xl border p-3.5 text-xs flex items-start gap-2.5 ${
                    sr.triggered
                      ? "bg-rose-50 border-rose-300 text-rose-900"
                      : "bg-emerald-50 border-emerald-200 text-emerald-900"
                  }`}
                >
                  {sr.triggered ? (
                    <AlertTriangle className="h-4 w-4 text-rose-600 shrink-0 mt-0.5" />
                  ) : (
                    <CheckCircle2 className="h-4 w-4 text-emerald-600 shrink-0 mt-0.5" />
                  )}
                  <div>
                    <div className="font-bold">{sr.triggered ? "CRITICAL SAFETY FAIL" : "Safety Passed"}</div>
                    <div className="mt-0.5">{sr.description}</div>
                    <div className="text-[11px] opacity-80 mt-0.5">{sr.reason}</div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Checklist Breakdown */}
          <div className="bg-white rounded-2xl border border-slate-200 p-5 space-y-3">
            <h3 className="font-bold text-sm text-slate-900">Examiner Marking Checklist</h3>
            <div className="divide-y divide-slate-100">
              {scorecard.checklist_results.map((item) => (
                <div key={item.id} className="py-2.5 flex items-start justify-between gap-3 text-xs">
                  <div className="flex items-start gap-2.5">
                    {item.met ? (
                      <CheckCircle2 className="h-4 w-4 text-emerald-600 shrink-0 mt-0.5" />
                    ) : (
                      <XCircle className="h-4 w-4 text-rose-500 shrink-0 mt-0.5" />
                    )}
                    <div>
                      <span className="font-semibold text-slate-800">[{item.domain}] </span>
                      <span className="text-slate-700">{item.criterion}</span>
                      <div className="text-[11px] text-slate-500">{item.evidence}</div>
                    </div>
                  </div>
                  <span className="font-bold text-slate-700 shrink-0">
                    {item.met ? item.points : 0}/{item.points}
                  </span>
                </div>
              ))}
            </div>
            {scorecard.model_summary && (
              <div className="mt-3 rounded-xl bg-slate-50 border border-slate-200 p-4 text-xs text-slate-700">
                <div className="font-bold text-slate-900 mb-1">High-Yield Model Approach:</div>
                <MarkdownRenderer content={scorecard.model_summary} className="text-xs" />
              </div>
            )}
          </div>

          {/* Collapsible Consultation Transcript Review */}
          {(scorecard.transcript || transcript).length > 0 && (
            <div className="bg-white rounded-2xl border border-slate-200 overflow-hidden">
              <button
                type="button"
                onClick={() => setShowTranscriptReview((v) => !v)}
                className="w-full px-5 py-3.5 flex items-center justify-between text-xs font-bold text-slate-800 hover:bg-slate-50"
              >
                <span>
                  Review Full Consultation Transcript ({(scorecard.transcript || transcript).length} turns)
                </span>
                {showTranscriptReview ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />}
              </button>
              {showTranscriptReview && (
                <div className="px-5 pb-5 pt-2 border-t border-slate-100 space-y-2.5 max-h-[360px] overflow-y-auto">
                  {(scorecard.transcript || transcript).map((m, idx) => (
                    <div
                      key={idx}
                      className={`rounded-xl px-3.5 py-2.5 text-xs ${
                        m.sender === "candidate"
                          ? "bg-emerald-50 border border-emerald-200 text-slate-900"
                          : "bg-slate-50 border border-slate-200 text-slate-800"
                      }`}
                    >
                      <div className="text-[10px] font-bold uppercase text-slate-500 mb-0.5">
                        {m.sender === "candidate" ? "You (Candidate)" : m.role}
                      </div>
                      <div>{m.text}</div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}
        </div>
      ) : activeVoiceCall ? (
        /* ================================================================= */
        /* LIVE GETSTREAM VIDEO/AUDIO OSCE CALL ROOM                         */
        /* ================================================================= */
        <OsceCallRoom
          callInfo={activeVoiceCall}
          timeLeft={timeLeft}
          circuitBanner={
            isInCircuit ? (
              <div className="bg-rose-50 border border-rose-200 rounded-2xl px-4 py-2.5 flex flex-wrap items-center justify-between gap-2 text-xs">
                <span className="font-bold text-rose-900">
                  MDCN Day-2 Rotating Voice Circuit — Station {circuitIdx + 1} of {circuitQueue.length} ({activeStation?.station_type})
                </span>
                <div className="flex items-center gap-1.5">
                  {circuitQueue.map((st, idx) => (
                    <span
                      key={st.id}
                      className={`h-6 w-6 rounded-full inline-flex items-center justify-center text-[11px] font-bold ${
                        idx < circuitIdx
                          ? "bg-emerald-600 text-white"
                          : idx === circuitIdx
                          ? "bg-rose-600 text-white ring-2 ring-rose-300"
                          : "bg-white border border-rose-200 text-rose-700"
                      }`}
                    >
                      {idx + 1}
                    </span>
                  ))}
                </div>
              </div>
            ) : undefined
          }
          onCompleted={handleVoiceCallCompleted}
          onCancel={() => {
            setActiveVoiceCall(null);
            setSessionId(null);
            setActiveStation(null);
            setCircuitQueue([]);
          }}
        />
      ) : (
        /* ================================================================= */
        /* ACTIVE LIVE 5-MINUTE STATION                                      */
        /* ================================================================= */
        <div className="space-y-4">
          {isInCircuit && (
            <div className="bg-rose-50 border border-rose-200 rounded-2xl px-4 py-2.5 flex flex-wrap items-center justify-between gap-2 text-xs">
              <span className="font-bold text-rose-900">
                MDCN Day-2 Rotating Circuit — Station {circuitIdx + 1} of {circuitQueue.length} ({activeStation?.station_type})
              </span>
              <div className="flex items-center gap-1.5">
                {circuitQueue.map((st, idx) => (
                  <span
                    key={st.id}
                    className={`h-6 w-6 rounded-full inline-flex items-center justify-center text-[11px] font-bold ${
                      idx < circuitIdx
                        ? "bg-emerald-600 text-white"
                        : idx === circuitIdx
                        ? "bg-rose-600 text-white ring-2 ring-rose-300"
                        : "bg-white border border-rose-200 text-rose-700"
                    }`}
                  >
                    {idx + 1}
                  </span>
                ))}
              </div>
            </div>
          )}

          <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
            {/* Candidate Door Instructions & Vitals */}
            <div className="bg-white rounded-2xl border border-slate-200 p-5 space-y-4 h-fit shadow-2xs">
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold uppercase text-rose-700">
                  Door Brief • {activeStation?.station_type}
                </span>
                <span
                  className={`inline-flex items-center gap-1 rounded-lg px-2.5 py-1 text-xs font-mono font-bold ${
                    timeLeft <= 45 ? "bg-rose-100 text-rose-800 animate-pulse" : "bg-slate-100 text-slate-800"
                  }`}
                >
                  <Clock className="h-3.5 w-3.5" />
                  {formatTimer(timeLeft)}
                </span>
              </div>
              <h3 className="font-bold text-slate-900 text-sm">{activeStation?.title}</h3>
              <p className="text-xs text-slate-600 leading-relaxed">{activeStation?.candidate_instructions}</p>

              {activeStation?.vital_signs && Object.keys(activeStation.vital_signs).length > 0 && (
                <div className="rounded-xl bg-slate-50 border border-slate-200 p-3 space-y-1.5">
                  <div className="text-[11px] font-bold uppercase text-slate-500">Vital Signs &amp; Bedside Data</div>
                  <div className="grid grid-cols-2 gap-1.5 text-xs">
                    {Object.entries(activeStation.vital_signs).map(([k, v]) => (
                      <div key={k} className="bg-white rounded px-2 py-1 border border-slate-100">
                        <span className="text-slate-500">{k}: </span>
                        <strong className="text-slate-900">{v}</strong>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              <div className="flex items-center justify-between pt-2 border-t border-slate-100">
                <button
                  onClick={() => setVoiceOutput((v) => !v)}
                  className="inline-flex items-center gap-1.5 text-xs font-medium text-slate-600 hover:text-slate-900"
                >
                  {voiceOutput ? <Volume2 className="h-4 w-4 text-emerald-600" /> : <VolumeX className="h-4 w-4" />}
                  {voiceOutput ? "Voice Replies ON" : "Voice Replies OFF"}
                </button>
                <button
                  onClick={() => {
                    setSessionId(null);
                    setActiveStation(null);
                    setCircuitQueue([]);
                  }}
                  className="text-xs font-semibold text-slate-500 hover:text-rose-600"
                >
                  Exit Station
                </button>
              </div>

              <button
                onClick={finishStation}
                disabled={finishing}
                className="w-full inline-flex items-center justify-center gap-2 rounded-xl bg-slate-900 px-4 py-2.5 text-xs font-bold text-white hover:bg-slate-800 disabled:opacity-50"
              >
                {finishing ? <Loader2 className="h-4 w-4 animate-spin" /> : <Square className="h-3.5 w-3.5" />}
                {finishing ? "Examiner Grading Station..." : "End Station & Grade Rubric"}
              </button>
            </div>

            {/* Interactive Conversation Room */}
            <div className="lg:col-span-2 bg-white rounded-2xl border border-slate-200 flex flex-col h-[580px] overflow-hidden shadow-2xs">
              <div className="px-5 py-3.5 border-b border-slate-100 flex items-center justify-between bg-slate-50/70">
                <div>
                  <div className="font-bold text-sm text-slate-900">{activeStation?.ai_role}</div>
                  <div className="text-[11px] text-slate-500">
                    Respond concisely as you would inside the real 5-minute MDCN / MBBS exam cubicle
                  </div>
                </div>
                <span className="text-[11px] font-semibold px-2.5 py-0.5 rounded-full bg-emerald-100 text-emerald-800">
                  Live Station
                </span>
              </div>

              <div ref={chatScrollRef} className="flex-1 overflow-y-auto p-5 space-y-3.5">
                {transcript.map((m, idx) => (
                  <div
                    key={idx}
                    className={`flex ${m.sender === "candidate" ? "justify-end" : "justify-start"}`}
                  >
                    <div
                      className={`max-w-[85%] rounded-2xl px-4 py-3 text-sm leading-relaxed ${
                        m.sender === "candidate"
                          ? "bg-emerald-600 text-white rounded-br-sm"
                          : "bg-slate-100 text-slate-900 rounded-bl-sm"
                      }`}
                    >
                      <div className="text-[10px] font-bold uppercase tracking-wider opacity-75 mb-1">
                        {m.sender === "candidate" ? "You (Candidate)" : m.role}
                      </div>
                      {m.sender === "candidate" ? (
                        <div className="whitespace-pre-wrap">{m.text}</div>
                      ) : (
                        <MarkdownRenderer content={m.text} className="text-sm" />
                      )}
                    </div>
                  </div>
                ))}
                {sending && (
                  <div className="flex justify-start">
                    <div className="rounded-2xl bg-slate-100 px-4 py-2.5 text-xs text-slate-500 inline-flex items-center gap-2">
                      <Loader2 className="h-3.5 w-3.5 animate-spin text-rose-600" />
                      {activeStation?.ai_role} is responding...
                    </div>
                  </div>
                )}
              </div>

              <div className="p-3.5 border-t border-slate-100 bg-slate-50/50 flex items-center gap-2">
                <button
                  onClick={toggleMic}
                  className={`p-2.5 rounded-xl border transition-all ${
                    listening
                      ? "bg-rose-600 border-rose-600 text-white animate-pulse"
                      : "bg-white border-slate-200 text-slate-600 hover:bg-slate-100"
                  }`}
                  title="Speak response (Voice)"
                >
                  {listening ? <MicOff className="h-4 w-4" /> : <Mic className="h-4 w-4" />}
                </button>
                <input
                  value={input}
                  onChange={(e) => setInput(e.target.value)}
                  onKeyDown={(e) => e.key === "Enter" && !e.shiftKey && sendMessage()}
                  placeholder="Speak or type your clinical question, exam manoeuvre, or management..."
                  className="flex-1 rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-rose-500"
                />
                <button
                  onClick={() => sendMessage()}
                  disabled={sending || !input.trim()}
                  className="inline-flex items-center gap-1.5 rounded-xl bg-rose-600 px-4 py-2.5 text-xs font-bold text-white hover:bg-rose-700 disabled:opacity-50"
                >
                  <Send className="h-3.5 w-3.5" />
                  Send
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
