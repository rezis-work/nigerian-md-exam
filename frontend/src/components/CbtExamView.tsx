"use client";

import React, { useEffect, useState } from "react";
import {
  ArrowLeft,
  ArrowRight,
  Award,
  BookmarkPlus,
  CheckCircle2,
  ClipboardList,
  Clock,
  Flag,
  Flame,
  Gauge,
  Loader2,
  Play,
  RotateCcw,
  ShieldAlert,
  Sparkles,
  Strikethrough,
  Target,
  XCircle,
} from "lucide-react";
import { api } from "@/lib/api";
import type {
  CbtCheckSingleResponse,
  CbtDifficulty,
  CbtMode,
  CbtQuestion,
  CbtStatsResponse,
  CbtSubmitResponse,
  ExamTrack,
  SubTrack,
} from "@/lib/types";
import { MarkdownRenderer } from "@/components/MarkdownRenderer";

interface Props {
  track: ExamTrack;
  subTrack: SubTrack;
  initialSubject?: string;
  onAttemptComplete?: () => void;
}

const LETTERS = ["A", "B", "C", "D", "E"];
const QUESTION_COUNTS = [5, 10, 20, 30, 50];

const MODE_OPTIONS: {
  id: CbtMode;
  title: string;
  desc: string;
  badge: string;
  icon: React.ReactNode;
}[] = [
  {
    id: "practice",
    title: "Practice / Tutor Mode",
    desc: "Check each question immediately with Nigerian guideline explanations as you go.",
    badge: "Instant Feedback",
    icon: <Target className="h-4 w-4 text-emerald-600" />,
  },
  {
    id: "timed",
    title: "Timed Exam Simulation",
    desc: "Real countdown clock (~45s/Q), no hints until submit, official 50% pass-gate verdict.",
    badge: "Exam Pacing",
    icon: <Clock className="h-4 w-4 text-rose-600" />,
  },
  {
    id: "adaptive",
    title: "Adaptive Weakness Crusher",
    desc: "Targets your lowest-scoring subjects and prior missed clinical traps automatically.",
    badge: "Personalized",
    icon: <Flame className="h-4 w-4 text-amber-600" />,
  },
  {
    id: "mock",
    title: "Full Mixed Mock",
    desc: "Broad exam block pulling randomly across all core subjects in your syllabus.",
    badge: "Full Coverage",
    icon: <Gauge className="h-4 w-4 text-indigo-600" />,
  },
];

const DIFFICULTY_OPTIONS: { id: CbtDifficulty; label: string; sub: string; cls: string }[] = [
  { id: "all", label: "All Levels", sub: "Adaptive mix", cls: "border-slate-300 bg-slate-50 text-slate-800" },
  { id: "foundation", label: "Level 1 • Foundation", sub: "Core concepts & first-line", cls: "border-emerald-300 bg-emerald-50 text-emerald-900" },
  { id: "clinical", label: "Level 2 • Clinical Core", sub: "Hospital vignettes & dosing", cls: "border-sky-300 bg-sky-50 text-sky-900" },
  { id: "hard", label: "Level 3 • Exam Mastery", sub: "Hard traps & calculations", cls: "border-amber-300 bg-amber-50 text-amber-900" },
];

export function CbtExamView({ track, subTrack, initialSubject, onAttemptComplete }: Props) {
  // Lobby Configuration State
  const [phase, setPhase] = useState<"lobby" | "exam" | "result">("lobby");
  const [stats, setStats] = useState<CbtStatsResponse | null>(null);
  const [loadingStats, setLoadingStats] = useState(true);

  const [mode, setMode] = useState<CbtMode>("practice");
  const [difficulty, setDifficulty] = useState<CbtDifficulty>("all");
  const [subjectFilter, setSubjectFilter] = useState(initialSubject || "all");
  const [questionCount, setQuestionCount] = useState<number>(10);
  const [autoGenerate, setAutoGenerate] = useState<boolean>(true);

  // Active Exam State
  const [questions, setQuestions] = useState<CbtQuestion[]>([]);
  const [newlyGenNotice, setNewlyGenNotice] = useState<number>(0);
  const [startingExam, setStartingExam] = useState(false);
  const [generatingFresh, setGeneratingFresh] = useState(false);
  const [currentIdx, setCurrentIdx] = useState(0);
  const [answers, setAnswers] = useState<Record<string, number>>({});
  const [flagged, setFlagged] = useState<Record<string, boolean>>({});
  const [struckOut, setStruckOut] = useState<Record<string, Record<number, boolean>>>({});
  const [checkedSingle, setCheckedSingle] = useState<Record<string, CbtCheckSingleResponse>>({});
  const [checkingSingle, setCheckingSingle] = useState(false);

  const [elapsedSec, setElapsedSec] = useState(0);
  const [countdownLimitSec, setCountdownLimitSec] = useState<number | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [result, setResult] = useState<CbtSubmitResponse | null>(null);

  // Post-exam & explanation state
  const [ragExplain, setRagExplain] = useState<
    Record<string, { explanation: string; citations: { index: number; title: string; authority_label: string }[] }>
  >({});
  const [explainingId, setExplainingId] = useState<string | null>(null);
  const [savedCards, setSavedCards] = useState<Record<string, boolean>>({});

  const loadStats = async () => {
    setLoadingStats(true);
    try {
      const s = await api.getCbtStats(track.id, subTrack.id);
      setStats(s);
    } finally {
      setLoadingStats(false);
    }
  };

  useEffect(() => {
    setSubjectFilter(initialSubject || "all");
    setPhase("lobby");
    setResult(null);
    loadStats();
  }, [track.id, subTrack.id, initialSubject]);

  // Timer (counts up in Practice, counts down in Timed/Mock)
  useEffect(() => {
    if (phase !== "exam" || questions.length === 0) return;
    const t = setInterval(() => {
      setElapsedSec((prev) => {
        const next = prev + 1;
        if (countdownLimitSec && next >= countdownLimitSec) {
          clearInterval(t);
        }
        return next;
      });
    }, 1000);
    return () => clearInterval(t);
  }, [phase, questions.length, countdownLimitSec]);

  // Keyboard shortcuts during active exam (A-E select, Left/Right nav, F flag)
  useEffect(() => {
    if (phase !== "exam" || !questions[currentIdx]) return;
    const q = questions[currentIdx];
    const onKey = (e: KeyboardEvent) => {
      if (e.target instanceof HTMLInputElement || e.target instanceof HTMLTextAreaElement) return;
      const key = e.key.toUpperCase();
      const letterIdx = LETTERS.indexOf(key);
      if (letterIdx >= 0 && letterIdx < q.options.length && !checkedSingle[q.id]) {
        setAnswers((prev) => ({ ...prev, [q.id]: letterIdx }));
      } else if (e.key === "ArrowRight") {
        setCurrentIdx((i) => Math.min(questions.length - 1, i + 1));
      } else if (e.key === "ArrowLeft") {
        setCurrentIdx((i) => Math.max(0, i - 1));
      } else if (key === "F") {
        setFlagged((prev) => ({ ...prev, [q.id]: !prev[q.id] }));
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [phase, currentIdx, questions, checkedSingle]);

  const startExamSession = async () => {
    setStartingExam(true);
    setResult(null);
    setAnswers({});
    setFlagged({});
    setStruckOut({});
    setCheckedSingle({});
    setCurrentIdx(0);
    setElapsedSec(0);
    try {
      const res = await api.getCbtQuestions(track.id, {
        sub_track: subTrack.id,
        subject: subjectFilter,
        difficulty,
        mode,
        limit: questionCount,
        auto_generate: autoGenerate,
      });
      setQuestions(res.questions);
      setNewlyGenNotice(res.newly_generated || 0);
      setCountdownLimitSec(mode === "timed" || mode === "mock" ? res.questions.length * 45 : null);
      setPhase("exam");
      if (res.newly_generated > 0) loadStats();
    } finally {
      setStartingExam(false);
    }
  };

  const handleGenerateFreshSet = async () => {
    setGeneratingFresh(true);
    setResult(null);
    setAnswers({});
    setFlagged({});
    setStruckOut({});
    setCheckedSingle({});
    setCurrentIdx(0);
    setElapsedSec(0);
    try {
      const targetDiff: "foundation" | "clinical" | "hard" =
        difficulty === "all" ? "clinical" : difficulty;
      const res = await api.generateCbtSet({
        exam_track: track.id,
        sub_track: subTrack.id,
        subject: subjectFilter,
        difficulty: targetDiff,
        count: Math.min(questionCount, 10),
        use_weaknesses: true,
        include_personal_notes: true,
      });
      if (res.questions.length > 0) {
        setQuestions(res.questions);
        setNewlyGenNotice(res.generated_count);
        setCountdownLimitSec(mode === "timed" || mode === "mock" ? res.questions.length * 45 : null);
        setPhase("exam");
        loadStats();
      }
    } finally {
      setGeneratingFresh(false);
    }
  };

  const handleCheckSingle = async (q: CbtQuestion) => {
    const chosen = answers[q.id];
    if (chosen === undefined || checkingSingle) return;
    setCheckingSingle(true);
    try {
      const res = await api.checkSingleCbt(q.id, chosen);
      setCheckedSingle((prev) => ({ ...prev, [q.id]: res }));
    } finally {
      setCheckingSingle(false);
    }
  };

  const handleSubmit = async () => {
    if (Object.keys(answers).length === 0) return;
    setSubmitting(true);
    try {
      const res = await api.submitCbt({
        exam_track: track.id,
        sub_track: subTrack.id,
        duration_seconds: elapsedSec,
        answers,
      });
      setResult(res);
      setPhase("result");
      loadStats();
      onAttemptComplete?.();
    } finally {
      setSubmitting(false);
    }
  };

  const fetchDeepExplanation = async (qid: string, chosenIdx?: number) => {
    setExplainingId(qid);
    try {
      const res = await api.explainCbt(qid, chosenIdx);
      setRagExplain((prev) => ({ ...prev, [qid]: res }));
    } finally {
      setExplainingId(null);
    }
  };

  const saveToFlashcard = async (item: {
    id: string;
    subject: string;
    stem: string;
    correctText: string;
    explanation: string;
    citation: string;
  }) => {
    await api.createFlashcard({
      exam_track: track.id,
      subject: item.subject,
      front: item.stem,
      back: `Answer: ${item.correctText}\n\n${item.explanation}`,
      citation: item.citation,
    });
    setSavedCards((prev) => ({ ...prev, [item.id]: true }));
    onAttemptComplete?.();
  };

  const toggleStrike = (qid: string, idx: number, e: React.MouseEvent) => {
    e.stopPropagation();
    setStruckOut((prev) => ({
      ...prev,
      [qid]: { ...(prev[qid] || {}), [idx]: !prev[qid]?.[idx] },
    }));
  };

  const formatTime = (sec: number) => {
    const clamped = Math.max(0, sec);
    const m = Math.floor(clamped / 60);
    const s = clamped % 60;
    return `${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
  };

  const displaySeconds = countdownLimitSec !== null ? Math.max(0, countdownLimitSec - elapsedSec) : elapsedSec;
  const isTimeLow = countdownLimitSec !== null && displaySeconds <= 60;
  const currentQ = questions[currentIdx];

  // =========================================================================
  // PHASE 1: EXAM CONFIGURATION LOBBY
  // =========================================================================
  if (phase === "lobby") {
    return (
      <div className="space-y-5">
        {/* Top Coverage Summary Banner */}
        <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-2xs flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
          <div className="space-y-1">
            <div className="flex flex-wrap items-center gap-2">
              <span className="inline-flex items-center gap-1.5 rounded-full bg-emerald-50 border border-emerald-200 px-3 py-0.5 text-xs font-bold text-emerald-800">
                <ClipboardList className="h-3.5 w-3.5" />
                {track.short_name} • {subTrack.name}
              </span>
              <span className="text-xs text-slate-500">Single Best Answer (A–E) • Pass Mark: {track.pass_mark}%</span>
            </div>
            <h1 className="text-xl font-extrabold text-slate-900">
              {track.id === "mdcn"
                ? "MDCN CBT Exam Simulator"
                : track.id === "primaries"
                ? `Residency Primary CBT — ${subTrack.name}`
                : `MBBS Professional MCQ Simulator — ${subTrack.name}`}
            </h1>
            <p className="text-xs text-slate-500">
              Choose your exam mode, difficulty level, subject focus, and question count—or let our AI Exam Author build fresh questions tailored to your weaknesses.
            </p>
          </div>

          <div className="grid grid-cols-4 gap-2 shrink-0 text-center">
            <div className="rounded-xl bg-slate-50 border border-slate-200 px-3 py-2">
              <div className="text-lg font-extrabold text-slate-900">
                {loadingStats ? "…" : stats?.total_available ?? 0}
              </div>
              <div className="text-[10px] font-semibold text-slate-500">Total Qs</div>
            </div>
            <div className="rounded-xl bg-emerald-50/70 border border-emerald-200 px-3 py-2">
              <div className="text-lg font-extrabold text-emerald-800">
                {loadingStats ? "…" : stats?.by_difficulty.foundation ?? 0}
              </div>
              <div className="text-[10px] font-semibold text-emerald-700">Lvl 1</div>
            </div>
            <div className="rounded-xl bg-sky-50/70 border border-sky-200 px-3 py-2">
              <div className="text-lg font-extrabold text-sky-800">
                {loadingStats ? "…" : stats?.by_difficulty.clinical ?? 0}
              </div>
              <div className="text-[10px] font-semibold text-sky-700">Lvl 2</div>
            </div>
            <div className="rounded-xl bg-amber-50/70 border border-amber-200 px-3 py-2">
              <div className="text-lg font-extrabold text-amber-800">
                {loadingStats ? "…" : stats?.by_difficulty.hard ?? 0}
              </div>
              <div className="text-[10px] font-semibold text-amber-700">Lvl 3</div>
            </div>
          </div>
        </div>

        {/* Step 1: Test Mode Selection */}
        <div className="bg-white rounded-2xl border border-slate-200 p-5 space-y-4 shadow-2xs">
          <div className="text-xs font-bold uppercase tracking-wider text-slate-500">
            1. Select Exam Mode
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
            {MODE_OPTIONS.map((m) => {
              const active = mode === m.id;
              return (
                <button
                  key={m.id}
                  onClick={() => setMode(m.id)}
                  className={`text-left rounded-2xl border p-4 transition-all ${
                    active
                      ? "border-emerald-500 bg-emerald-50/60 ring-1 ring-emerald-500 shadow-2xs"
                      : "border-slate-200 bg-slate-50/40 hover:bg-white hover:border-slate-300"
                  }`}
                >
                  <div className="flex items-center justify-between mb-2">
                    <div className="p-2 rounded-xl bg-white border border-slate-200">{m.icon}</div>
                    <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-white border border-slate-200 text-slate-700">
                      {m.badge}
                    </span>
                  </div>
                  <div className="font-bold text-sm text-slate-900">{m.title}</div>
                  <p className="text-[11px] text-slate-600 mt-1 leading-relaxed">{m.desc}</p>
                </button>
              );
            })}
          </div>

          {/* Step 2: Difficulty Level */}
          <div className="pt-2 space-y-2.5">
            <div className="text-xs font-bold uppercase tracking-wider text-slate-500">
              2. Difficulty Level
            </div>
            <div className="grid grid-cols-2 lg:grid-cols-4 gap-2.5">
              {DIFFICULTY_OPTIONS.map((d) => {
                const active = difficulty === d.id;
                return (
                  <button
                    key={d.id}
                    onClick={() => setDifficulty(d.id)}
                    className={`text-left rounded-xl border px-3.5 py-2.5 transition-all ${
                      active
                        ? `${d.cls} ring-2 ring-slate-900/15 font-bold`
                        : "border-slate-200 bg-white hover:bg-slate-50 text-slate-700"
                    }`}
                  >
                    <div className="text-xs font-bold">{d.label}</div>
                    <div className="text-[11px] opacity-80">{d.sub}</div>
                  </button>
                );
              })}
            </div>
          </div>

          {/* Step 3: Subject Focus & Question Count */}
          <div className="pt-2 grid grid-cols-1 lg:grid-cols-2 gap-4">
            <div className="space-y-2">
              <label className="block text-xs font-bold uppercase tracking-wider text-slate-500">
                3. Subject Coverage
              </label>
              <select
                value={subjectFilter}
                onChange={(e) => setSubjectFilter(e.target.value)}
                className="w-full rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm font-semibold text-slate-800"
              >
                <option value="all">
                  All {subTrack.name} Subjects ({stats?.total_available ?? 0} available)
                </option>
                {subTrack.subjects.map((s) => (
                  <option key={s} value={s}>
                    {s} ({stats?.by_subject?.[s] ?? 0} in bank)
                  </option>
                ))}
              </select>
            </div>

            <div className="space-y-2">
              <label className="block text-xs font-bold uppercase tracking-wider text-slate-500">
                4. Number of Questions
              </label>
              <div className="flex flex-wrap gap-2">
                {QUESTION_COUNTS.map((cnt) => (
                  <button
                    key={cnt}
                    onClick={() => setQuestionCount(cnt)}
                    className={`rounded-xl px-4 py-2 text-xs font-bold border transition-all ${
                      questionCount === cnt
                        ? "bg-slate-900 border-slate-900 text-white shadow-2xs"
                        : "bg-white border-slate-200 text-slate-700 hover:bg-slate-50"
                    }`}
                  >
                    {cnt} Qs
                  </button>
                ))}
              </div>
            </div>
          </div>

          {/* Auto-Expand Toggle & Launch CTAs */}
          <div className="pt-3 border-t border-slate-100 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
            <label className="inline-flex items-center gap-2 text-xs font-medium text-slate-700 cursor-pointer">
              <input
                type="checkbox"
                checked={autoGenerate}
                onChange={(e) => setAutoGenerate(e.target.checked)}
                className="rounded border-slate-300 text-emerald-600"
              />
              Automatically create fresh tailored questions if needed to fill your chosen test count
            </label>

            <div className="flex flex-wrap items-center gap-2.5">
              <button
                onClick={handleGenerateFreshSet}
                disabled={generatingFresh || startingExam}
                className="inline-flex items-center gap-2 rounded-xl border border-indigo-200 bg-indigo-50 px-4 py-2.5 text-xs font-bold text-indigo-800 hover:bg-indigo-100 disabled:opacity-50"
              >
                {generatingFresh ? (
                  <>
                    <Loader2 className="h-4 w-4 animate-spin" />
                    Building Fresh Questions...
                  </>
                ) : (
                  <>
                    <Sparkles className="h-4 w-4" />
                    Build Fresh AI Practice Set
                  </>
                )}
              </button>

              <button
                onClick={startExamSession}
                disabled={startingExam || generatingFresh}
                className="inline-flex items-center gap-2 rounded-xl bg-emerald-600 px-6 py-2.5 text-xs font-bold text-white hover:bg-emerald-700 disabled:opacity-50 shadow-xs"
              >
                {startingExam ? (
                  <>
                    <Loader2 className="h-4 w-4 animate-spin" />
                    Preparing Exam...
                  </>
                ) : (
                  <>
                    <Play className="h-4 w-4" />
                    Start {questionCount}-Question Test
                  </>
                )}
              </button>
            </div>
          </div>
        </div>
      </div>
    );
  }

  // =========================================================================
  // PHASE 3: POST-EXAM SCORECARD & REVIEW
  // =========================================================================
  if (phase === "result" && result) {
    return (
      <div className="space-y-5">
        <div
          className={`rounded-2xl border p-6 ${
            result.passed ? "bg-emerald-50 border-emerald-200" : "bg-rose-50 border-rose-200"
          }`}
        >
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <div className="text-xs font-bold uppercase tracking-wider text-slate-600">
                {track.name} — CBT Scorecard ({formatTime(elapsedSec)})
              </div>
              <div className="text-3xl font-extrabold text-slate-900 mt-1">
                {result.score_percent}% ({result.correct_count}/{result.total_questions})
              </div>
              <p className="text-sm font-medium mt-1 text-slate-800">{result.gate_message}</p>
            </div>
            <div className="flex flex-wrap gap-2">
              <button
                onClick={() => setPhase("lobby")}
                className="rounded-xl bg-slate-900 px-4 py-2.5 text-xs font-bold text-white hover:bg-slate-800"
              >
                Configure Another Test
              </button>
              <button
                onClick={handleGenerateFreshSet}
                disabled={generatingFresh}
                className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-600 px-4 py-2.5 text-xs font-bold text-white hover:bg-emerald-700 disabled:opacity-50"
              >
                {generatingFresh ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <Sparkles className="h-3.5 w-3.5" />}
                Generate Fresh Drill on Mistakes
              </button>
            </div>
          </div>

          {/* Subject Breakdown Pills */}
          {result.subject_breakdown && Object.keys(result.subject_breakdown).length > 0 && (
            <div className="mt-4 pt-4 border-t border-slate-200/70 flex flex-wrap gap-2">
              {Object.entries(result.subject_breakdown).map(([subj, pct]) => (
                <div
                  key={subj}
                  className="rounded-xl bg-white/90 border border-slate-200 px-3 py-1.5 text-xs flex items-center gap-2"
                >
                  <span className="font-semibold text-slate-800">{subj}</span>
                  <span
                    className={`font-bold ${
                      pct >= 65 ? "text-emerald-700" : pct >= 50 ? "text-amber-700" : "text-rose-600"
                    }`}
                  >
                    {pct}%
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="space-y-4">
          {result.details.map((d, i) => (
            <div key={d.question_id} className="bg-white rounded-2xl border border-slate-200 p-5 space-y-3">
              <div className="flex flex-wrap items-start justify-between gap-3">
                <div className="flex items-center gap-2">
                  {d.is_correct ? (
                    <CheckCircle2 className="h-5 w-5 text-emerald-600 shrink-0" />
                  ) : (
                    <XCircle className="h-5 w-5 text-rose-600 shrink-0" />
                  )}
                  <span className="text-xs font-semibold px-2.5 py-0.5 rounded-full bg-slate-100 text-slate-700">
                    Q{i + 1} • {d.subject}
                  </span>
                </div>
                <div className="flex items-center gap-2">
                  <button
                    onClick={() => fetchDeepExplanation(d.question_id, d.chosen_index)}
                    disabled={explainingId === d.question_id}
                    className="inline-flex items-center gap-1 rounded-lg border border-emerald-200 bg-emerald-50 px-2.5 py-1 text-xs font-semibold text-emerald-800 hover:bg-emerald-100"
                  >
                    {explainingId === d.question_id ? (
                      <Loader2 className="h-3 w-3 animate-spin" />
                    ) : (
                      <Sparkles className="h-3 w-3" />
                    )}
                    Deep Clinical Explanation
                  </button>
                  <button
                    onClick={() =>
                      saveToFlashcard({
                        id: d.question_id,
                        subject: d.subject,
                        stem: d.stem,
                        correctText: d.options[d.correct_index],
                        explanation: d.explanation,
                        citation: d.source_citation,
                      })
                    }
                    disabled={savedCards[d.question_id]}
                    className="inline-flex items-center gap-1 rounded-lg border border-amber-200 bg-amber-50 px-2.5 py-1 text-xs font-semibold text-amber-800 hover:bg-amber-100 disabled:opacity-60"
                  >
                    <BookmarkPlus className="h-3 w-3" />
                    {savedCards[d.question_id] ? "Saved!" : "Save Flashcard"}
                  </button>
                </div>
              </div>

              <p className="text-sm font-medium text-slate-900 leading-relaxed">{d.stem}</p>

              <div className="grid grid-cols-1 gap-1.5 text-xs">
                {d.options.map((opt, idx) => {
                  const isCorr = idx === d.correct_index;
                  const isChosen = idx === d.chosen_index;
                  return (
                    <div
                      key={idx}
                      className={`rounded-lg px-3 py-2 border ${
                        isCorr
                          ? "bg-emerald-50 border-emerald-300 text-emerald-900 font-semibold"
                          : isChosen
                          ? "bg-rose-50 border-rose-300 text-rose-900"
                          : "bg-slate-50 border-slate-100 text-slate-600"
                      }`}
                    >
                      <span className="font-bold mr-2">{LETTERS[idx]}.</span>
                      {opt}
                    </div>
                  );
                })}
              </div>

              <div className="rounded-xl bg-slate-50 border border-slate-200 p-3.5 text-xs text-slate-700 leading-relaxed">
                <div className="font-bold text-slate-900 mb-1">Rationale ({d.source_citation}):</div>
                <MarkdownRenderer content={ragExplain[d.question_id]?.explanation || d.explanation} className="text-xs" />
              </div>

              {d.nigeria_guideline_note && (
                <div className="rounded-xl bg-amber-50 border border-amber-200 p-3 text-xs text-amber-900 flex items-start gap-2">
                  <ShieldAlert className="h-4 w-4 text-amber-700 shrink-0 mt-0.5" />
                  <span>
                    <strong>Nigeria Exam Alert: </strong>
                    {d.nigeria_guideline_note}
                  </span>
                </div>
              )}
            </div>
          ))}
        </div>
      </div>
    );
  }

  // =========================================================================
  // PHASE 2: ACTIVE CBT EXAM INTERFACE
  // =========================================================================
  const answeredCount = Object.keys(answers).length;
  const progressPct = questions.length ? Math.round((answeredCount / questions.length) * 100) : 0;
  const singleCheck = currentQ ? checkedSingle[currentQ.id] : undefined;

  return (
    <div className="space-y-4">
      {/* Exam Top Bar */}
      <div className="bg-white rounded-2xl border border-slate-200 p-4 space-y-3 shadow-2xs">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2.5">
            <button
              onClick={() => setPhase("lobby")}
              className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-2.5 py-1.5 text-xs font-semibold text-slate-600 hover:bg-slate-50"
            >
              <ArrowLeft className="h-3.5 w-3.5" />
              Setup
            </button>
            <div>
              <div className="font-bold text-sm text-slate-900 flex items-center gap-2">
                {MODE_OPTIONS.find((m) => m.id === mode)?.title}
                {newlyGenNotice > 0 && (
                  <span className="inline-flex items-center gap-1 rounded-full bg-indigo-50 border border-indigo-200 px-2 py-0.5 text-[10px] font-bold text-indigo-700">
                    <Sparkles className="h-3 w-3" />+{newlyGenNotice} Fresh AI Qs
                  </span>
                )}
              </div>
              <div className="text-[11px] text-slate-500">
                Shortcuts: <kbd className="px-1 bg-slate-100 rounded">A–E</kbd> answer •{" "}
                <kbd className="px-1 bg-slate-100 rounded">←/→</kbd> navigate •{" "}
                <kbd className="px-1 bg-slate-100 rounded">F</kbd> flag
              </div>
            </div>
          </div>

          <div className="flex items-center gap-2.5">
            <div
              className={`inline-flex items-center gap-1.5 rounded-xl px-3.5 py-1.5 text-xs font-mono font-bold border ${
                isTimeLow
                  ? "bg-rose-50 border-rose-300 text-rose-800 animate-pulse"
                  : "bg-slate-100 border-slate-200 text-slate-800"
              }`}
            >
              <Clock className="h-3.5 w-3.5 text-emerald-600" />
              {countdownLimitSec !== null ? `Left ${formatTime(displaySeconds)}` : formatTime(displaySeconds)}
            </div>
            <button
              onClick={startExamSession}
              className="inline-flex items-center gap-1 rounded-xl border border-slate-200 px-3 py-1.5 text-xs font-semibold text-slate-600 hover:bg-slate-50"
            >
              <RotateCcw className="h-3.5 w-3.5" />
              New Set
            </button>
          </div>
        </div>

        {/* Completion Progress Bar */}
        <div className="h-1.5 w-full rounded-full bg-slate-100 overflow-hidden">
          <div
            className="h-full rounded-full bg-emerald-500 transition-all"
            style={{ width: `${Math.max(3, progressPct)}%` }}
          />
        </div>
      </div>

      {currentQ ? (
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-5">
          {/* Active Question Card */}
          <div className="lg:col-span-3 bg-white rounded-2xl border border-slate-200 p-6 space-y-5 shadow-2xs">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex flex-wrap items-center gap-2">
                <span className="text-xs font-bold px-2.5 py-1 rounded-full bg-emerald-100 text-emerald-800">
                  Question {currentIdx + 1} of {questions.length}
                </span>
                <span className="text-xs font-semibold px-2.5 py-1 rounded-full bg-slate-100 text-slate-700">
                  {currentQ.subject}
                </span>
                <span
                  className={`text-[11px] font-bold px-2.5 py-0.5 rounded-full border ${
                    currentQ.difficulty === "hard"
                      ? "bg-amber-50 border-amber-200 text-amber-800"
                      : currentQ.difficulty === "foundation"
                      ? "bg-emerald-50 border-emerald-200 text-emerald-800"
                      : "bg-sky-50 border-sky-200 text-sky-800"
                  }`}
                >
                  <Award className="h-3 w-3 inline mr-1" />
                  {currentQ.difficulty_label || currentQ.difficulty}
                </span>
                {currentQ.is_ai_generated && (
                  <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-indigo-50 text-indigo-700 border border-indigo-200">
                    Adaptive Fresh Q
                  </span>
                )}
              </div>

              <button
                onClick={() => setFlagged((prev) => ({ ...prev, [currentQ.id]: !prev[currentQ.id] }))}
                className={`inline-flex items-center gap-1 rounded-lg px-2.5 py-1 text-xs font-semibold border ${
                  flagged[currentQ.id]
                    ? "bg-amber-50 border-amber-300 text-amber-800"
                    : "border-slate-200 text-slate-600 hover:bg-slate-50"
                }`}
              >
                <Flag className="h-3.5 w-3.5" />
                {flagged[currentQ.id] ? "Flagged" : "Flag"}
              </button>
            </div>

            <p className="text-[15.5px] font-medium text-slate-900 leading-relaxed">{currentQ.stem}</p>

            {/* Options A-E with Distractor Strike-Out */}
            <div className="space-y-2.5">
              {currentQ.options.map((opt, idx) => {
                const selected = answers[currentQ.id] === idx;
                const isStruck = Boolean(struckOut[currentQ.id]?.[idx]);
                const checkedCorrect = singleCheck && idx === singleCheck.correct_index;
                const checkedWrong = singleCheck && selected && idx !== singleCheck.correct_index;

                return (
                  <div
                    key={idx}
                    onClick={() => {
                      if (!singleCheck) setAnswers((prev) => ({ ...prev, [currentQ.id]: idx }));
                    }}
                    className={`w-full text-left rounded-xl border px-4 py-3 text-sm transition-all flex items-center justify-between gap-3 cursor-pointer ${
                      checkedCorrect
                        ? "border-emerald-500 bg-emerald-50 text-emerald-950 font-semibold"
                        : checkedWrong
                        ? "border-rose-400 bg-rose-50 text-rose-950"
                        : selected
                        ? "border-emerald-600 bg-emerald-50 text-emerald-950 font-medium ring-1 ring-emerald-500"
                        : "border-slate-200 hover:border-slate-300 hover:bg-slate-50 text-slate-800"
                    }`}
                  >
                    <div className="flex items-start gap-3">
                      <span
                        className={`inline-flex h-6 w-6 items-center justify-center rounded-full text-xs font-bold shrink-0 ${
                          checkedCorrect
                            ? "bg-emerald-600 text-white"
                            : checkedWrong
                            ? "bg-rose-600 text-white"
                            : selected
                            ? "bg-emerald-600 text-white"
                            : "bg-slate-100 text-slate-600"
                        }`}
                      >
                        {LETTERS[idx]}
                      </span>
                      <span className={isStruck ? "line-through opacity-45" : ""}>{opt}</span>
                    </div>

                    {!singleCheck && (
                      <button
                        type="button"
                        onClick={(e) => toggleStrike(currentQ.id, idx, e)}
                        className={`p-1.5 rounded-lg text-slate-400 hover:text-slate-700 hover:bg-slate-100 shrink-0 ${
                          isStruck ? "text-slate-700 bg-slate-100" : ""
                        }`}
                        title="Strike out distractor"
                      >
                        <Strikethrough className="h-3.5 w-3.5" />
                      </button>
                    )}
                  </div>
                );
              })}
            </div>

            {/* Instant Practice Feedback Panel */}
            {singleCheck && (
              <div className="space-y-3 pt-2">
                <div
                  className={`rounded-xl border p-4 space-y-2 ${
                    singleCheck.is_correct
                      ? "bg-emerald-50/80 border-emerald-200"
                      : "bg-rose-50/80 border-rose-200"
                  }`}
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-xs font-extrabold text-slate-900 flex items-center gap-1.5">
                      {singleCheck.is_correct ? (
                        <CheckCircle2 className="h-4 w-4 text-emerald-600" />
                      ) : (
                        <XCircle className="h-4 w-4 text-rose-600" />
                      )}
                      {singleCheck.is_correct ? "Correct!" : `Correct Answer: Option ${LETTERS[singleCheck.correct_index]}`}
                    </span>
                    <button
                      onClick={() =>
                        saveToFlashcard({
                          id: currentQ.id,
                          subject: currentQ.subject,
                          stem: currentQ.stem,
                          correctText: currentQ.options[singleCheck.correct_index],
                          explanation: singleCheck.explanation,
                          citation: singleCheck.source_citation,
                        })
                      }
                      disabled={savedCards[currentQ.id]}
                      className="inline-flex items-center gap-1 rounded-lg bg-white border border-amber-200 px-2.5 py-1 text-[11px] font-semibold text-amber-800 hover:bg-amber-50"
                    >
                      <BookmarkPlus className="h-3 w-3" />
                      {savedCards[currentQ.id] ? "Saved!" : "Save Flashcard"}
                    </button>
                  </div>
                  <MarkdownRenderer content={singleCheck.explanation} className="text-xs" />
                </div>

                {singleCheck.nigeria_guideline_note && (
                  <div className="rounded-xl bg-amber-50 border border-amber-200 p-3 text-xs text-amber-900 flex items-start gap-2">
                    <ShieldAlert className="h-4 w-4 text-amber-700 shrink-0 mt-0.5" />
                    <span>
                      <strong>Nigeria Exam Alert: </strong>
                      {singleCheck.nigeria_guideline_note}
                    </span>
                  </div>
                )}
              </div>
            )}

            {/* Navigation Footer */}
            <div className="flex flex-wrap items-center justify-between gap-2 pt-3 border-t border-slate-100">
              <button
                onClick={() => setCurrentIdx((i) => Math.max(0, i - 1))}
                disabled={currentIdx === 0}
                className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 px-4 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50 disabled:opacity-40"
              >
                <ArrowLeft className="h-3.5 w-3.5" />
                Previous
              </button>

              <div className="flex items-center gap-2">
                {(mode === "practice" || mode === "adaptive") && !singleCheck && answers[currentQ.id] !== undefined && (
                  <button
                    onClick={() => handleCheckSingle(currentQ)}
                    disabled={checkingSingle}
                    className="inline-flex items-center gap-1.5 rounded-xl border border-emerald-300 bg-emerald-50 px-4 py-2 text-xs font-bold text-emerald-800 hover:bg-emerald-100"
                  >
                    {checkingSingle ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <CheckCircle2 className="h-3.5 w-3.5" />}
                    Check Answer
                  </button>
                )}

                {currentIdx < questions.length - 1 ? (
                  <button
                    onClick={() => setCurrentIdx((i) => Math.min(questions.length - 1, i + 1))}
                    className="inline-flex items-center gap-1.5 rounded-xl bg-slate-900 px-5 py-2 text-xs font-bold text-white hover:bg-slate-800"
                  >
                    Next Question
                    <ArrowRight className="h-3.5 w-3.5" />
                  </button>
                ) : (
                  <button
                    onClick={handleSubmit}
                    disabled={submitting || answeredCount === 0}
                    className="inline-flex items-center gap-2 rounded-xl bg-emerald-600 px-5 py-2 text-xs font-bold text-white hover:bg-emerald-700 disabled:opacity-50"
                  >
                    {submitting && <Loader2 className="h-3.5 w-3.5 animate-spin" />}
                    Submit Exam ({answeredCount}/{questions.length})
                  </button>
                )}
              </div>
            </div>
          </div>

          {/* Right Question Navigator Palette */}
          <div className="bg-white rounded-2xl border border-slate-200 p-4 space-y-4 h-fit shadow-2xs">
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold uppercase tracking-wider text-slate-500">
                Question Palette
              </span>
              <span className="text-xs font-bold text-emerald-700">
                {answeredCount}/{questions.length}
              </span>
            </div>
            <div className="grid grid-cols-5 gap-2">
              {questions.map((q, idx) => {
                const isCurr = idx === currentIdx;
                const isAns = answers[q.id] !== undefined;
                const isFlag = flagged[q.id];
                const chk = checkedSingle[q.id];
                return (
                  <button
                    key={q.id}
                    onClick={() => setCurrentIdx(idx)}
                    className={`h-9 rounded-lg text-xs font-bold border transition-all ${
                      isCurr
                        ? "border-slate-900 bg-slate-900 text-white"
                        : chk
                        ? chk.is_correct
                          ? "border-emerald-400 bg-emerald-100 text-emerald-900"
                          : "border-rose-400 bg-rose-100 text-rose-900"
                        : isFlag
                        ? "border-amber-400 bg-amber-100 text-amber-900"
                        : isAns
                        ? "border-emerald-300 bg-emerald-100 text-emerald-900"
                        : "border-slate-200 bg-slate-50 text-slate-600"
                    }`}
                  >
                    {idx + 1}
                  </button>
                );
              })}
            </div>
            <button
              onClick={handleSubmit}
              disabled={submitting || answeredCount === 0}
              className="w-full rounded-xl bg-emerald-600 py-2.5 text-xs font-bold text-white hover:bg-emerald-700 disabled:opacity-50"
            >
              Finish & Score Exam ({answeredCount}/{questions.length})
            </button>
          </div>
        </div>
      ) : (
        <div className="bg-white rounded-2xl border border-slate-200 p-8 text-center text-sm text-slate-500">
          No questions found for this selection. Return to Setup and click &ldquo;Build Fresh AI Practice Set&rdquo;.
        </div>
      )}
    </div>
  );
}
