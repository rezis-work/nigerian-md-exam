"use client";

import React, { useEffect, useMemo, useState } from "react";
import {
  AlertTriangle,
  ArrowLeft,
  ArrowRight,
  Award,
  BookmarkPlus,
  CheckCircle2,
  Clock,
  Image as ImageIcon,
  Layers,
  Loader2,
  Maximize2,
  Play,
  RotateCcw,
  Search,
  Send,
  ShieldAlert,
  Sparkles,
  Timer,
  X,
  XCircle,
} from "lucide-react";
import { api } from "@/lib/api";
import type {
  ExamTrack,
  SpotterCircuitSubmitResponse,
  SpotterGradeResponse,
  SpotterItem,
  SpotterStatsResponse,
} from "@/lib/types";

interface Props {
  track: ExamTrack;
  onAttemptComplete?: () => void;
}

const MODALITY_LABELS: Record<string, string> = {
  all: "All Categories",
  ecg: "ECGs",
  xray: "X-Rays",
  ct_usg: "CT & Ultrasound",
  partograph: "Partograph",
  instrument: "Instruments",
  pathology: "Pathology & Blood Films",
  microbiology: "Microbiology",
  paeds_clinical: "Paeds & Fundoscopy",
  anatomy_spotter: "Anatomy",
};

const DIFFICULTY_PILLS = [
  { id: "all", label: "All Levels" },
  { id: "foundation", label: "Lvl 1 • Foundation" },
  { id: "clinical", label: "Lvl 2 • Clinical Core" },
  { id: "hard", label: "Lvl 3 • Exam Mastery" },
];

const CIRCUIT_SIZES = [5, 10, 15];

export function SpotterView({ track, onAttemptComplete }: Props) {
  const [viewMode, setViewMode] = useState<"atlas" | "circuit">("atlas");
  const [stats, setStats] = useState<SpotterStatsResponse | null>(null);
  const [spotters, setSpotters] = useState<SpotterItem[]>([]);
  const [loading, setLoading] = useState(true);

  // Filters (Atlas Mode)
  const [modalityFilter, setModalityFilter] = useState("all");
  const [difficultyFilter, setDifficultyFilter] = useState("all");
  const [searchQuery, setSearchQuery] = useState("");

  // Active Station State (Atlas Mode)
  const [selected, setSelected] = useState<SpotterItem | null>(null);
  const [answer, setAnswer] = useState("");
  const [grading, setGrading] = useState(false);
  const [result, setResult] = useState<SpotterGradeResponse | null>(null);
  const [timeLeft, setTimeLeft] = useState(60);
  const [completedMap, setCompletedMap] = useState<Record<string, { passed: boolean; score: number }>>({});
  const [savedCards, setSavedCards] = useState<Record<string, boolean>>({});
  const [zoomedImage, setZoomedImage] = useState<{ url: string; title: string } | null>(null);

  // Timed Exam Circuit State
  const [circuitPhase, setCircuitPhase] = useState<"setup" | "active" | "scorecard">("setup");
  const [circuitSize, setCircuitSize] = useState<number>(10);
  const [circuitModality, setCircuitModality] = useState("all");
  const [circuitDifficulty, setCircuitDifficulty] = useState("all");
  const [circuitStations, setCircuitStations] = useState<SpotterItem[]>([]);
  const [circuitIdx, setCircuitIdx] = useState(0);
  const [circuitAnswers, setCircuitAnswers] = useState<Record<string, string>>({});
  const [circuitTimeLeft, setCircuitTimeLeft] = useState(60);
  const [circuitElapsed, setCircuitElapsed] = useState(0);
  const [startingCircuit, setStartingCircuit] = useState(false);
  const [submittingCircuit, setSubmittingCircuit] = useState(false);
  const [circuitResult, setCircuitResult] = useState<SpotterCircuitSubmitResponse | null>(null);

  // Load stats & full spotter list for the active track
  useEffect(() => {
    setLoading(true);
    setViewMode("atlas");
    setCircuitPhase("setup");
    setModalityFilter("all");
    setDifficultyFilter("all");
    setSearchQuery("");
    Promise.all([
      api.getSpotterStats(track.id),
      api.getSpotters(track.id, { limit: 60 }),
    ])
      .then(([st, list]) => {
        setStats(st);
        setSpotters(list.spotters);
        if (list.spotters.length > 0) {
          setSelected(list.spotters[0]);
          setTimeLeft(list.spotters[0].time_limit_sec || 60);
        } else {
          setSelected(null);
        }
        setResult(null);
        setAnswer("");
      })
      .finally(() => setLoading(false));
  }, [track.id]);

  // Filtered station list for Atlas sidebar
  const filteredSpotters = useMemo(() => {
    return spotters.filter((s) => {
      if (modalityFilter !== "all" && s.modality !== modalityFilter) return false;
      if (difficultyFilter !== "all" && (s.difficulty || "clinical") !== difficultyFilter) return false;
      if (searchQuery.trim()) {
        const q = searchQuery.toLowerCase();
        const hay = `${s.title} ${s.subject} ${s.modality} ${s.clinical_stem}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });
  }, [spotters, modalityFilter, difficultyFilter, searchQuery]);

  // Keep selected item synced if current filter hides it
  useEffect(() => {
    if (viewMode !== "atlas") return;
    if (filteredSpotters.length > 0 && (!selected || !filteredSpotters.some((s) => s.id === selected.id))) {
      setSelected(filteredSpotters[0]);
      setAnswer("");
      setResult(null);
      setTimeLeft(filteredSpotters[0].time_limit_sec || 60);
    }
  }, [filteredSpotters, selected, viewMode]);

  // Atlas single-station timer
  useEffect(() => {
    if (viewMode !== "atlas" || !selected || result) return;
    const t = setInterval(() => {
      setTimeLeft((prev) => (prev > 0 ? prev - 1 : 0));
    }, 1000);
    return () => clearInterval(t);
  }, [viewMode, selected, result]);

  // Timed Circuit per-station timer & elapsed tracker
  useEffect(() => {
    if (viewMode !== "circuit" || circuitPhase !== "active" || circuitStations.length === 0) return;
    const t = setInterval(() => {
      setCircuitElapsed((e) => e + 1);
      setCircuitTimeLeft((prev) => (prev > 0 ? prev - 1 : 0));
    }, 1000);
    return () => clearInterval(t);
  }, [viewMode, circuitPhase, circuitStations.length]);

  const selectSpotter = (s: SpotterItem) => {
    setSelected(s);
    setAnswer("");
    setResult(null);
    setTimeLeft(s.time_limit_sec || 60);
  };

  const handleGrade = async () => {
    if (!selected || !answer.trim()) return;
    setGrading(true);
    try {
      const res = await api.gradeSpotter(selected.id, track.id, answer);
      setResult(res);
      setCompletedMap((prev) => ({
        ...prev,
        [selected.id]: { passed: res.is_correct, score: res.score_percent },
      }));
      onAttemptComplete?.();
    } finally {
      setGrading(false);
    }
  };

  const handleSaveFlashcard = async (item: {
    id: string;
    subject: string;
    title: string;
    stem: string;
    expectedAnswer: string;
    trap?: string;
  }) => {
    await api.createFlashcard({
      exam_track: track.id,
      subject: item.subject,
      front: `[Visual Spotter] ${item.title}\n${item.stem}`,
      back: `${item.expectedAnswer}${item.trap ? `\n\nNigeria Exam Alert: ${item.trap}` : ""}`,
      citation: "MedPrep NG Visual Picture Test Atlas",
    });
    setSavedCards((prev) => ({ ...prev, [item.id]: true }));
    onAttemptComplete?.();
  };

  const startCircuit = async () => {
    setStartingCircuit(true);
    setCircuitResult(null);
    setCircuitAnswers({});
    setCircuitIdx(0);
    setCircuitElapsed(0);
    try {
      const res = await api.getSpotters(track.id, {
        modality: circuitModality,
        difficulty: circuitDifficulty,
        shuffle: true,
        limit: circuitSize,
      });
      if (res.spotters.length > 0) {
        setCircuitStations(res.spotters);
        setCircuitTimeLeft(res.spotters[0].time_limit_sec || 60);
        setCircuitPhase("active");
      }
    } finally {
      setStartingCircuit(false);
    }
  };

  const goToCircuitStation = (nextIdx: number) => {
    if (nextIdx < 0 || nextIdx >= circuitStations.length) return;
    setCircuitIdx(nextIdx);
    setCircuitTimeLeft(circuitStations[nextIdx].time_limit_sec || 60);
  };

  const handleSubmitCircuit = async () => {
    if (circuitStations.length === 0) return;
    setSubmittingCircuit(true);
    try {
      const payloadAnswers: Record<string, string> = {};
      for (const st of circuitStations) {
        payloadAnswers[st.id] = circuitAnswers[st.id] || "";
      }
      const res = await api.submitSpotterCircuit({
        exam_track: track.id,
        duration_seconds: circuitElapsed,
        answers: payloadAnswers,
      });
      setCircuitResult(res);
      setCircuitPhase("scorecard");
      onAttemptComplete?.();
    } finally {
      setSubmittingCircuit(false);
    }
  };

  const formatTime = (sec: number) => {
    const m = Math.floor(Math.max(0, sec) / 60);
    const s = Math.max(0, sec) % 60;
    return `${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
  };

  const availableModalities = useMemo(() => {
    const keys = Object.keys(stats?.by_modality || {});
    return ["all", ...keys];
  }, [stats]);

  if (loading) {
    return (
      <div className="bg-white rounded-2xl border border-slate-200 p-12 text-center text-sm text-slate-500">
        <Loader2 className="h-6 w-6 animate-spin mx-auto mb-2 text-indigo-600" />
        Loading visual exam stations...
      </div>
    );
  }

  return (
    <div className="space-y-5">
      {/* Top Banner: Bank Coverage & Atlas vs Timed Circuit Mode Switcher */}
      <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-2xs flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
        <div className="space-y-1">
          <div className="flex flex-wrap items-center gap-2">
            <span className="inline-flex items-center gap-1.5 rounded-full bg-indigo-50 border border-indigo-200 px-3 py-0.5 text-xs font-bold text-indigo-800">
              <ImageIcon className="h-3.5 w-3.5" />
              {track.id === "mdcn"
                ? "MDCN Picture Test & OSPE Bank"
                : track.id === "mbbs"
                ? "MBBS Steeplechase & Spotting Atlas"
                : "Residency Visual Diagnostics"}
            </span>
            <span className="text-xs text-slate-500">Pass Mark: {track.pass_mark}% • Timed 60s Stations</span>
          </div>
          <h1 className="text-xl font-extrabold text-slate-900">
            {track.id === "mdcn"
              ? `MDCN Picture Test Stations (${stats?.total_available ?? spotters.length})`
              : `Visual Spotters & Clinical Slides (${stats?.total_available ?? spotters.length})`}
          </h1>
          <p className="text-xs text-slate-500">
            Practice ECGs, Chest &amp; Abdominal X-Rays, Head CT, Partographs, Surgical/O&amp;G Instruments, Blood Films, Microbiology &amp; Anatomy with AI External Examiner grading.
          </p>
        </div>

        <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-3 shrink-0">
          {/* Coverage Mini-Cards */}
          <div className="grid grid-cols-4 gap-2 text-center">
            <div className="rounded-xl bg-slate-50 border border-slate-200 px-3 py-1.5">
              <div className="text-base font-extrabold text-slate-900">{stats?.total_available ?? spotters.length}</div>
              <div className="text-[10px] font-semibold text-slate-500">Total</div>
            </div>
            <div className="rounded-xl bg-emerald-50/70 border border-emerald-200 px-3 py-1.5">
              <div className="text-base font-extrabold text-emerald-800">{stats?.by_difficulty.foundation ?? 0}</div>
              <div className="text-[10px] font-semibold text-emerald-700">Lvl 1</div>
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

          {/* Mode Toggle */}
          <div className="inline-flex rounded-xl bg-slate-100 p-1 border border-slate-200">
            <button
              onClick={() => setViewMode("atlas")}
              className={`inline-flex items-center gap-1.5 rounded-lg px-3.5 py-2 text-xs font-bold transition-all ${
                viewMode === "atlas"
                  ? "bg-white text-indigo-800 shadow-2xs"
                  : "text-slate-600 hover:text-slate-900"
              }`}
            >
              <Layers className="h-3.5 w-3.5" />
              Station Atlas
            </button>
            <button
              onClick={() => {
                setViewMode("circuit");
                if (circuitPhase === "scorecard") setCircuitPhase("setup");
              }}
              className={`inline-flex items-center gap-1.5 rounded-lg px-3.5 py-2 text-xs font-bold transition-all ${
                viewMode === "circuit"
                  ? "bg-indigo-600 text-white shadow-2xs"
                  : "text-slate-600 hover:text-slate-900"
              }`}
            >
              <Timer className="h-3.5 w-3.5" />
              Timed Circuit
            </button>
          </div>
        </div>
      </div>

      {/* ===================================================================== */}
      {/* MODE A: VISUAL STATION ATLAS & PRACTICE                               */}
      {/* ===================================================================== */}
      {viewMode === "atlas" && (
        <>
          {/* Filter Bar: Category Pills + Difficulty + Search */}
          <div className="bg-white rounded-2xl border border-slate-200 p-4 space-y-3 shadow-2xs">
            <div className="flex flex-wrap items-center gap-1.5">
              {availableModalities.map((mod) => {
                const count =
                  mod === "all" ? stats?.total_available ?? spotters.length : stats?.by_modality[mod] ?? 0;
                const active = modalityFilter === mod;
                return (
                  <button
                    key={mod}
                    onClick={() => setModalityFilter(mod)}
                    className={`rounded-full px-3 py-1.5 text-xs font-semibold border transition-all ${
                      active
                        ? "bg-indigo-600 border-indigo-600 text-white shadow-2xs"
                        : "bg-slate-50 border-slate-200 text-slate-700 hover:bg-slate-100"
                    }`}
                  >
                    {MODALITY_LABELS[mod] || mod} ({count})
                  </button>
                );
              })}
            </div>

            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2.5 pt-1 border-t border-slate-100">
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

              <div className="relative w-full sm:w-64">
                <Search className="h-3.5 w-3.5 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
                <input
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  placeholder="Search ECG, TB, Partograph, Foley..."
                  className="w-full rounded-xl border border-slate-200 bg-slate-50 pl-8 pr-3 py-1.5 text-xs text-slate-800 focus:bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500"
                />
              </div>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-4 gap-5">
            {/* Left Scrollable Station List */}
            <div className="bg-white rounded-2xl border border-slate-200 p-3.5 space-y-2 h-fit lg:max-h-[760px] lg:overflow-y-auto shadow-2xs">
              <div className="flex items-center justify-between px-1 pb-1 border-b border-slate-100">
                <span className="text-[11px] font-bold uppercase tracking-wider text-slate-500">
                  Stations ({filteredSpotters.length})
                </span>
                <span className="text-[11px] font-semibold text-emerald-700">
                  {Object.keys(completedMap).length} graded
                </span>
              </div>

              {filteredSpotters.map((s, idx) => {
                const active = selected?.id === s.id;
                const done = completedMap[s.id];
                return (
                  <button
                    key={s.id}
                    onClick={() => selectSpotter(s)}
                    className={`w-full text-left rounded-xl p-3 border transition-all ${
                      active
                        ? "border-indigo-500 bg-indigo-50/75 ring-1 ring-indigo-500/40"
                        : "border-slate-100 hover:border-slate-300 bg-slate-50/60"
                    }`}
                  >
                    <div className="flex items-center justify-between gap-1">
                      <span className="text-[10px] font-bold uppercase px-2 py-0.5 rounded bg-white border border-slate-200 text-indigo-700">
                        {MODALITY_LABELS[s.modality] || s.modality}
                      </span>
                      <div className="flex items-center gap-1">
                        {done && (
                          <span
                            className={`text-[10px] font-bold px-1.5 py-0.5 rounded-full ${
                              done.passed ? "bg-emerald-100 text-emerald-800" : "bg-rose-100 text-rose-800"
                            }`}
                          >
                            {done.score}%
                          </span>
                        )}
                        <span className="text-[10px] text-slate-500">{s.subject}</span>
                      </div>
                    </div>
                    <div className="mt-1.5 text-xs font-semibold text-slate-900 leading-snug">
                      {idx + 1}. {s.title}
                    </div>
                  </button>
                );
              })}

              {filteredSpotters.length === 0 && (
                <div className="p-6 text-center text-xs text-slate-500">
                  No stations match this filter. Try clearing search or choosing &ldquo;All Categories&rdquo;.
                </div>
              )}
            </div>

            {/* Right Main Visual Workspace */}
            {selected ? (
              <div className="lg:col-span-3 space-y-4">
                <div className="bg-white rounded-2xl border border-slate-200 p-5 space-y-4 shadow-2xs">
                  <div className="flex flex-wrap items-start justify-between gap-3">
                    <div className="space-y-1">
                      <div className="flex flex-wrap items-center gap-2">
                        <span className="text-[11px] font-bold px-2.5 py-0.5 rounded-full bg-indigo-100 text-indigo-800">
                          {MODALITY_LABELS[selected.modality] || selected.modality}
                        </span>
                        <span className="text-[11px] font-semibold px-2.5 py-0.5 rounded-full bg-slate-100 text-slate-700">
                          {selected.subject}
                        </span>
                        <span
                          className={`text-[11px] font-bold px-2.5 py-0.5 rounded-full border ${
                            selected.difficulty === "hard"
                              ? "bg-amber-50 border-amber-200 text-amber-800"
                              : selected.difficulty === "foundation"
                              ? "bg-emerald-50 border-emerald-200 text-emerald-800"
                              : "bg-sky-50 border-sky-200 text-sky-800"
                          }`}
                        >
                          <Award className="h-3 w-3 inline mr-1" />
                          {selected.difficulty_label || "Level 2 • Clinical Core"}
                        </span>
                      </div>
                      <h2 className="font-extrabold text-base text-slate-900">{selected.title}</h2>
                      <p className="text-xs text-slate-600 leading-relaxed">{selected.clinical_stem}</p>
                    </div>

                    <div className="flex items-center gap-2 shrink-0">
                      <div
                        className={`inline-flex items-center gap-1.5 rounded-xl px-3 py-1.5 text-xs font-mono font-bold border ${
                          timeLeft <= 15
                            ? "bg-rose-50 border-rose-300 text-rose-800 animate-pulse"
                            : "bg-slate-100 border-slate-200 text-slate-800"
                        }`}
                      >
                        <Clock className="h-3.5 w-3.5" />
                        {timeLeft}s left
                      </div>
                      <button
                        onClick={() => {
                          setTimeLeft(selected.time_limit_sec || 60);
                          setResult(null);
                          setAnswer("");
                        }}
                        className="p-2 rounded-xl border border-slate-200 text-slate-500 hover:bg-slate-50 hover:text-slate-800"
                        title="Reset station timer"
                      >
                        <RotateCcw className="h-3.5 w-3.5" />
                      </button>
                    </div>
                  </div>

                  {/* Clinical Visual Plate + Click-to-Zoom Lightbox */}
                  <div className="relative group rounded-2xl border border-slate-200 bg-slate-950/5 p-3 flex items-center justify-center overflow-hidden">
                    <img
                      src={selected.image_url}
                      alt={selected.title}
                      onClick={() => setZoomedImage({ url: selected.image_url, title: selected.title })}
                      className="max-h-[380px] w-auto rounded-lg shadow-xs cursor-zoom-in transition-transform"
                    />
                    <button
                      onClick={() => setZoomedImage({ url: selected.image_url, title: selected.title })}
                      className="absolute bottom-3 right-3 inline-flex items-center gap-1.5 rounded-lg bg-slate-900/80 px-2.5 py-1.5 text-[11px] font-semibold text-white hover:bg-slate-900"
                    >
                      <Maximize2 className="h-3.5 w-3.5" />
                      Zoom Plate
                    </button>
                  </div>

                  {/* Structured Exam Prompts */}
                  <div className="rounded-xl bg-indigo-50/70 border border-indigo-100 p-4 space-y-1.5">
                    <div className="text-[11px] font-bold text-indigo-900 uppercase tracking-wider">
                      MDCN / OSPE Station Questions
                    </div>
                    {selected.prompts.map((p, idx) => (
                      <div key={idx} className="text-xs text-indigo-950 font-semibold leading-relaxed">
                        {p}
                      </div>
                    ))}
                  </div>

                  {/* Candidate Response Box */}
                  <div className="space-y-3">
                    <textarea
                      rows={4}
                      value={answer}
                      onChange={(e) => setAnswer(e.target.value)}
                      placeholder="Answer each numbered prompt clearly (1. Visual finding/diagnosis, 2. Cause/landmark, 3. Immediate Nigerian management & safety rule)..."
                      className="w-full rounded-xl border border-slate-300 p-3.5 text-sm text-slate-900 focus:outline-none focus:ring-2 focus:ring-indigo-500"
                    />
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <button
                        onClick={handleGrade}
                        disabled={grading || !answer.trim()}
                        className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-5 py-2.5 text-xs font-bold text-white hover:bg-indigo-700 disabled:opacity-50 shadow-2xs"
                      >
                        {grading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Send className="h-4 w-4" />}
                        {grading ? "Examiner Grading..." : "Submit to Examiner"}
                      </button>

                      {/* Prev / Next Station Quick Nav */}
                      <div className="flex items-center gap-2">
                        {(() => {
                          const curIdx = filteredSpotters.findIndex((s) => s.id === selected.id);
                          return (
                            <>
                              <button
                                onClick={() => curIdx > 0 && selectSpotter(filteredSpotters[curIdx - 1])}
                                disabled={curIdx <= 0}
                                className="inline-flex items-center gap-1 rounded-xl border border-slate-200 px-3 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50 disabled:opacity-40"
                              >
                                <ArrowLeft className="h-3.5 w-3.5" />
                                Prev
                              </button>
                              <button
                                onClick={() =>
                                  curIdx >= 0 &&
                                  curIdx < filteredSpotters.length - 1 &&
                                  selectSpotter(filteredSpotters[curIdx + 1])
                                }
                                disabled={curIdx < 0 || curIdx >= filteredSpotters.length - 1}
                                className="inline-flex items-center gap-1 rounded-xl bg-slate-900 px-3.5 py-2 text-xs font-bold text-white hover:bg-slate-800 disabled:opacity-40"
                              >
                                Next Station
                                <ArrowRight className="h-3.5 w-3.5" />
                              </button>
                            </>
                          );
                        })()}
                      </div>
                    </div>
                  </div>
                </div>

                {/* Examiner Grading Feedback */}
                {result && (
                  <div className="bg-white rounded-2xl border border-slate-200 p-5 space-y-4 shadow-2xs">
                    <div className="flex flex-wrap items-center justify-between gap-3">
                      <div className="flex items-center gap-2.5">
                        {result.is_correct ? (
                          <CheckCircle2 className="h-6 w-6 text-emerald-600 shrink-0" />
                        ) : (
                          <XCircle className="h-6 w-6 text-rose-600 shrink-0" />
                        )}
                        <div>
                          <div className="font-extrabold text-slate-900">
                            {result.is_correct ? "Station Passed" : "Needs Review"} — {result.score_percent}%
                          </div>
                          {result.examiner_feedback && (
                            <p className="text-xs text-slate-600 mt-0.5">{result.examiner_feedback}</p>
                          )}
                        </div>
                      </div>

                      <button
                        onClick={() =>
                          handleSaveFlashcard({
                            id: selected.id,
                            subject: selected.subject,
                            title: selected.title,
                            stem: selected.clinical_stem,
                            expectedAnswer: result.expected_answer,
                            trap: result.nigeria_exam_trap,
                          })
                        }
                        disabled={savedCards[selected.id]}
                        className="inline-flex items-center gap-1.5 rounded-xl border border-amber-200 bg-amber-50 px-3 py-1.5 text-xs font-bold text-amber-800 hover:bg-amber-100 disabled:opacity-60"
                      >
                        <BookmarkPlus className="h-3.5 w-3.5" />
                        {savedCards[selected.id] ? "Saved to Flashcards!" : "Save Flashcard"}
                      </button>
                    </div>

                    {result.critical_safety_warning && (
                      <div className="rounded-xl bg-rose-50 border border-rose-300 p-3.5 text-xs text-rose-900 flex items-start gap-2.5">
                        <AlertTriangle className="h-4 w-4 text-rose-600 shrink-0 mt-0.5" />
                        <div>
                          <strong className="uppercase tracking-wide">Critical Clinical Safety Warning: </strong>
                          {result.critical_safety_warning}
                        </div>
                      </div>
                    )}

                    {/* Matched & Missed Concept Pills */}
                    <div className="flex flex-wrap gap-1.5">
                      {result.matched_keywords.map((kw, i) => (
                        <span
                          key={`m-${i}`}
                          className="text-[11px] font-semibold px-2.5 py-0.5 rounded-full bg-emerald-50 border border-emerald-200 text-emerald-800"
                        >
                          ✓ {kw}
                        </span>
                      ))}
                      {(result.missed_concepts || []).map((mc, i) => (
                        <span
                          key={`x-${i}`}
                          className="text-[11px] font-semibold px-2.5 py-0.5 rounded-full bg-rose-50 border border-rose-200 text-rose-700"
                        >
                          Missed: {mc}
                        </span>
                      ))}
                    </div>

                    <div className="rounded-xl bg-emerald-50 border border-emerald-200 p-3.5 text-xs text-emerald-950 leading-relaxed">
                      <strong>Model Exam Answer: </strong>
                      {result.expected_answer}
                    </div>

                    {result.nigeria_exam_trap && (
                      <div className="rounded-xl bg-amber-50 border border-amber-200 p-3.5 text-xs text-amber-950 flex items-start gap-2">
                        <ShieldAlert className="h-4 w-4 text-amber-700 shrink-0 mt-0.5" />
                        <span>
                          <strong>Nigeria Exam Trap: </strong>
                          {result.nigeria_exam_trap}
                        </span>
                      </div>
                    )}

                    <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
                      <div className="rounded-xl bg-slate-50 border border-slate-200 p-3.5 space-y-1.5">
                        <div className="font-bold text-slate-800">Key Visual Findings</div>
                        <ul className="list-disc pl-4 space-y-1 text-slate-700">
                          {result.key_findings.map((f, i) => (
                            <li key={i}>{f}</li>
                          ))}
                        </ul>
                      </div>
                      <div className="rounded-xl bg-slate-50 border border-slate-200 p-3.5 space-y-1.5">
                        <div className="font-bold text-slate-800">Management / Exam Significance</div>
                        <p className="text-slate-700 leading-relaxed">{result.management_or_significance}</p>
                        {result.differentials.length > 0 && (
                          <div className="pt-1 text-slate-600">
                            <strong>Differentials:</strong> {result.differentials.join("; ")}
                          </div>
                        )}
                      </div>
                    </div>

                    {result.related_spotters && result.related_spotters.length > 0 && (
                      <div className="flex flex-wrap items-center gap-2 pt-2 border-t border-slate-100">
                        <span className="text-xs font-semibold text-slate-500 inline-flex items-center gap-1">
                          <Sparkles className="h-3.5 w-3.5 text-indigo-600" />
                          Related Practice Stations:
                        </span>
                        {result.related_spotters.map((rs) => (
                          <button
                            key={rs.id}
                            onClick={() => {
                              const found = spotters.find((s) => s.id === rs.id);
                              if (found) {
                                setModalityFilter("all");
                                setDifficultyFilter("all");
                                setSearchQuery("");
                                selectSpotter(found);
                              }
                            }}
                            className="text-xs rounded-full border border-indigo-200 bg-indigo-50 px-3 py-1 text-indigo-800 hover:bg-indigo-100"
                          >
                            {rs.title}
                          </button>
                        ))}
                      </div>
                    )}
                  </div>
                )}
              </div>
            ) : (
              <div className="lg:col-span-3 bg-white rounded-2xl border border-slate-200 p-8 text-center text-sm text-slate-500">
                No visual spotters match this selection.
              </div>
            )}
          </div>
        </>
      )}

      {/* ===================================================================== */}
      {/* MODE B: TIMED MDCN PICTURE TEST / STEEPLECHASE CIRCUIT                */}
      {/* ===================================================================== */}
      {viewMode === "circuit" && circuitPhase === "setup" && (
        <div className="bg-white rounded-2xl border border-slate-200 p-6 space-y-5 shadow-2xs">
          <div>
            <h2 className="text-lg font-extrabold text-slate-900">
              Timed Picture Test Circuit Simulator
            </h2>
            <p className="text-xs text-slate-600 mt-1">
              Rotate through randomized visual stations just like the real MDCN Picture Test / MBBS Steeplechase (60 seconds per station, graded together at the end with an official Pass/Fail scorecard).
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="space-y-2">
              <label className="text-xs font-bold uppercase tracking-wider text-slate-500">
                1. Number of Stations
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
                    {sz} Stations
                  </button>
                ))}
              </div>
            </div>

            <div className="space-y-2">
              <label className="text-xs font-bold uppercase tracking-wider text-slate-500">
                2. Category Focus
              </label>
              <select
                value={circuitModality}
                onChange={(e) => setCircuitModality(e.target.value)}
                className="w-full rounded-xl border border-slate-300 bg-white px-3 py-2.5 text-xs font-semibold text-slate-800"
              >
                {availableModalities.map((m) => (
                  <option key={m} value={m}>
                    {MODALITY_LABELS[m] || m}
                  </option>
                ))}
              </select>
            </div>

            <div className="space-y-2">
              <label className="text-xs font-bold uppercase tracking-wider text-slate-500">
                3. Difficulty Level
              </label>
              <select
                value={circuitDifficulty}
                onChange={(e) => setCircuitDifficulty(e.target.value)}
                className="w-full rounded-xl border border-slate-300 bg-white px-3 py-2.5 text-xs font-semibold text-slate-800"
              >
                {DIFFICULTY_PILLS.map((d) => (
                  <option key={d.id} value={d.id}>
                    {d.label}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div className="pt-3 border-t border-slate-100 flex justify-end">
            <button
              onClick={startCircuit}
              disabled={startingCircuit}
              className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-6 py-2.5 text-xs font-bold text-white hover:bg-indigo-700 disabled:opacity-50 shadow-xs"
            >
              {startingCircuit ? <Loader2 className="h-4 w-4 animate-spin" /> : <Play className="h-4 w-4" />}
              Start {circuitSize}-Station Timed Circuit
            </button>
          </div>
        </div>
      )}

      {viewMode === "circuit" && circuitPhase === "active" && circuitStations[circuitIdx] && (
        <div className="space-y-4">
          {/* Circuit Header Bar */}
          <div className="bg-white rounded-2xl border border-slate-200 p-4 flex flex-wrap items-center justify-between gap-3 shadow-2xs">
            <div className="flex items-center gap-3">
              <button
                onClick={() => setCircuitPhase("setup")}
                className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-2.5 py-1.5 text-xs font-semibold text-slate-600 hover:bg-slate-50"
              >
                <ArrowLeft className="h-3.5 w-3.5" />
                Exit
              </button>
              <div>
                <div className="text-sm font-extrabold text-slate-900">
                  Station {circuitIdx + 1} of {circuitStations.length} — {circuitStations[circuitIdx].title}
                </div>
                <div className="text-[11px] text-slate-500">
                  Answered: {Object.values(circuitAnswers).filter((v) => v.trim()).length}/{circuitStations.length} • Elapsed: {formatTime(circuitElapsed)}
                </div>
              </div>
            </div>

            <div
              className={`inline-flex items-center gap-1.5 rounded-xl px-3.5 py-1.5 text-xs font-mono font-bold border ${
                circuitTimeLeft <= 15
                  ? "bg-rose-50 border-rose-300 text-rose-800 animate-pulse"
                  : "bg-slate-100 border-slate-200 text-slate-800"
              }`}
            >
              <Clock className="h-3.5 w-3.5" />
              Station Timer: {circuitTimeLeft}s
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-4 gap-5">
            <div className="lg:col-span-3 bg-white rounded-2xl border border-slate-200 p-5 space-y-4 shadow-2xs">
              <p className="text-xs font-medium text-slate-700">{circuitStations[circuitIdx].clinical_stem}</p>

              <div className="relative rounded-2xl border border-slate-200 bg-slate-950/5 p-3 flex items-center justify-center">
                <img
                  src={circuitStations[circuitIdx].image_url}
                  alt={circuitStations[circuitIdx].title}
                  onClick={() =>
                    setZoomedImage({
                      url: circuitStations[circuitIdx].image_url,
                      title: circuitStations[circuitIdx].title,
                    })
                  }
                  className="max-h-[340px] w-auto rounded-lg cursor-zoom-in"
                />
                <button
                  onClick={() =>
                    setZoomedImage({
                      url: circuitStations[circuitIdx].image_url,
                      title: circuitStations[circuitIdx].title,
                    })
                  }
                  className="absolute bottom-3 right-3 inline-flex items-center gap-1 rounded-lg bg-slate-900/80 px-2.5 py-1.5 text-[11px] font-semibold text-white"
                >
                  <Maximize2 className="h-3.5 w-3.5" />
                  Zoom
                </button>
              </div>

              <div className="rounded-xl bg-indigo-50/70 border border-indigo-100 p-4 space-y-1">
                <div className="text-[11px] font-bold text-indigo-900 uppercase">Station Prompts</div>
                {circuitStations[circuitIdx].prompts.map((p, i) => (
                  <div key={i} className="text-xs font-semibold text-indigo-950">
                    {p}
                  </div>
                ))}
              </div>

              <textarea
                rows={4}
                value={circuitAnswers[circuitStations[circuitIdx].id] || ""}
                onChange={(e) =>
                  setCircuitAnswers((prev) => ({
                    ...prev,
                    [circuitStations[circuitIdx].id]: e.target.value,
                  }))
                }
                placeholder="Write your numbered answers before the station bell rings..."
                className="w-full rounded-xl border border-slate-300 p-3.5 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
              />

              <div className="flex items-center justify-between pt-2 border-t border-slate-100">
                <button
                  onClick={() => goToCircuitStation(circuitIdx - 1)}
                  disabled={circuitIdx === 0}
                  className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 px-4 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50 disabled:opacity-40"
                >
                  <ArrowLeft className="h-3.5 w-3.5" />
                  Previous Station
                </button>

                {circuitIdx < circuitStations.length - 1 ? (
                  <button
                    onClick={() => goToCircuitStation(circuitIdx + 1)}
                    className="inline-flex items-center gap-1.5 rounded-xl bg-slate-900 px-5 py-2 text-xs font-bold text-white hover:bg-slate-800"
                  >
                    Next Station
                    <ArrowRight className="h-3.5 w-3.5" />
                  </button>
                ) : (
                  <button
                    onClick={handleSubmitCircuit}
                    disabled={submittingCircuit}
                    className="inline-flex items-center gap-2 rounded-xl bg-emerald-600 px-5 py-2 text-xs font-bold text-white hover:bg-emerald-700 disabled:opacity-50"
                  >
                    {submittingCircuit && <Loader2 className="h-3.5 w-3.5 animate-spin" />}
                    {submittingCircuit ? "Grading Full Circuit..." : "Submit Picture Test Circuit"}
                  </button>
                )}
              </div>
            </div>

            {/* Circuit Station Palette */}
            <div className="bg-white rounded-2xl border border-slate-200 p-4 space-y-4 h-fit shadow-2xs">
              <div className="text-xs font-bold uppercase tracking-wider text-slate-500">Circuit Navigator</div>
              <div className="grid grid-cols-5 gap-2">
                {circuitStations.map((st, idx) => {
                  const isCurr = idx === circuitIdx;
                  const hasAns = Boolean((circuitAnswers[st.id] || "").trim());
                  return (
                    <button
                      key={st.id}
                      onClick={() => goToCircuitStation(idx)}
                      className={`h-9 rounded-lg text-xs font-bold border transition-all ${
                        isCurr
                          ? "bg-slate-900 border-slate-900 text-white"
                          : hasAns
                          ? "bg-emerald-100 border-emerald-300 text-emerald-900"
                          : "bg-slate-50 border-slate-200 text-slate-600"
                      }`}
                    >
                      {idx + 1}
                    </button>
                  );
                })}
              </div>
              <button
                onClick={handleSubmitCircuit}
                disabled={submittingCircuit}
                className="w-full rounded-xl bg-emerald-600 py-2.5 text-xs font-bold text-white hover:bg-emerald-700 disabled:opacity-50"
              >
                {submittingCircuit ? "Grading..." : "Finish & Grade Circuit"}
              </button>
            </div>
          </div>
        </div>
      )}

      {viewMode === "circuit" && circuitPhase === "scorecard" && circuitResult && (
        <div className="space-y-5">
          <div
            className={`rounded-2xl border p-6 ${
              circuitResult.passed ? "bg-emerald-50 border-emerald-200" : "bg-rose-50 border-rose-200"
            }`}
          >
            <div className="flex flex-wrap items-center justify-between gap-4">
              <div>
                <div className="text-xs font-bold uppercase tracking-wider text-slate-600">
                  Picture Test Circuit Scorecard ({formatTime(circuitResult.duration_seconds)})
                </div>
                <div className="text-3xl font-extrabold text-slate-900 mt-1">
                  {circuitResult.score_percent}% ({circuitResult.passed_stations}/{circuitResult.total_stations} Stations Passed)
                </div>
                <p className="text-sm font-medium text-slate-800 mt-1">{circuitResult.gate_message}</p>
              </div>
              <button
                onClick={() => setCircuitPhase("setup")}
                className="rounded-xl bg-slate-900 px-5 py-2.5 text-xs font-bold text-white hover:bg-slate-800"
              >
                Start New Circuit
              </button>
            </div>

            {Object.keys(circuitResult.subject_breakdown).length > 0 && (
              <div className="mt-4 pt-4 border-t border-slate-200/70 flex flex-wrap gap-2">
                {Object.entries(circuitResult.subject_breakdown).map(([subj, pct]) => (
                  <div
                    key={subj}
                    className="rounded-xl bg-white/90 border border-slate-200 px-3 py-1.5 text-xs flex items-center gap-2"
                  >
                    <span className="font-semibold text-slate-800">{subj}</span>
                    <span className={`font-bold ${pct >= 65 ? "text-emerald-700" : pct >= 50 ? "text-amber-700" : "text-rose-600"}`}>
                      {pct}%
                    </span>
                  </div>
                ))}
              </div>
            )}
          </div>

          <div className="space-y-4">
            {circuitResult.details.map((d, i) => (
              <div key={d.spotter_id} className="bg-white rounded-2xl border border-slate-200 p-5 space-y-3">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-2">
                    {d.is_correct ? (
                      <CheckCircle2 className="h-5 w-5 text-emerald-600" />
                    ) : (
                      <XCircle className="h-5 w-5 text-rose-600" />
                    )}
                    <span className="font-bold text-sm text-slate-900">
                      Station {i + 1}: {d.title} ({d.score_percent}%)
                    </span>
                  </div>
                  <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-slate-100 text-slate-700">
                    {d.subject}
                  </span>
                </div>

                {d.critical_safety_warning && (
                  <div className="rounded-xl bg-rose-50 border border-rose-300 p-3 text-xs text-rose-900 flex items-start gap-2">
                    <AlertTriangle className="h-4 w-4 text-rose-600 shrink-0 mt-0.5" />
                    <span>
                      <strong>Critical Safety Warning: </strong>
                      {d.critical_safety_warning}
                    </span>
                  </div>
                )}

                {d.examiner_feedback && <p className="text-xs text-slate-700">{d.examiner_feedback}</p>}

                <div className="rounded-xl bg-emerald-50 border border-emerald-200 p-3 text-xs text-emerald-950">
                  <strong>Model Answer: </strong>
                  {d.expected_answer}
                </div>

                {d.nigeria_exam_trap && (
                  <div className="rounded-xl bg-amber-50 border border-amber-200 p-3 text-xs text-amber-950 flex items-start gap-2">
                    <ShieldAlert className="h-4 w-4 text-amber-700 shrink-0 mt-0.5" />
                    <span>
                      <strong>Nigeria Exam Trap: </strong>
                      {d.nigeria_exam_trap}
                    </span>
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Fullscreen Lightbox Modal for High-Precision Plate Inspection */}
      {zoomedImage && (
        <div
          className="fixed inset-0 z-50 bg-slate-950/90 flex items-center justify-center p-4"
          onClick={() => setZoomedImage(null)}
        >
          <div
            className="relative max-w-5xl w-full bg-white rounded-2xl p-4 space-y-3 shadow-2xl"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center justify-between gap-3">
              <div className="font-bold text-sm text-slate-900">{zoomedImage.title}</div>
              <button
                onClick={() => setZoomedImage(null)}
                className="p-1.5 rounded-lg bg-slate-100 hover:bg-slate-200 text-slate-700"
              >
                <X className="h-4 w-4" />
              </button>
            </div>
            <div className="flex items-center justify-center bg-slate-950/5 rounded-xl p-3 max-h-[80vh] overflow-auto">
              <img src={zoomedImage.url} alt={zoomedImage.title} className="max-h-[75vh] w-auto rounded-lg" />
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
