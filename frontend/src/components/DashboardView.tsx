"use client";

import React, { useEffect, useState } from "react";
import {
  Activity,
  ArrowRight,
  Award,
  Brain,
  Calendar,
  CheckCircle2,
  ClipboardList,
  Clock,
  Compass,
  FileEdit,
  Flame,
  Image as ImageIcon,
  Info,
  Layers,
  Pencil,
  ShieldCheck,
  Sparkles,
  Stethoscope,
  Target,
  Users,
  X,
} from "lucide-react";
import { api } from "@/lib/api";
import type { DashboardData, ExamTrack, ModuleId, SubTrack } from "@/lib/types";

interface Props {
  track: ExamTrack;
  subTrack: SubTrack;
  dashboard: DashboardData | null;
  onNavigate: (mod: ModuleId) => void;
  onLaunchTarget: (opts: { module: ModuleId; subject?: string; prompt?: string }) => void;
  onPlanUpdated?: () => void;
}

const ACCENT_MAP: Record<
  string,
  { badge: string; bar: string; border: string; bgSoft: string; btn: string }
> = {
  emerald: {
    badge: "bg-emerald-100 text-emerald-800 border-emerald-200",
    bar: "bg-emerald-600",
    border: "border-emerald-200",
    bgSoft: "bg-gradient-to-br from-emerald-50/90 via-white to-teal-50/60",
    btn: "bg-emerald-600 hover:bg-emerald-700 text-white",
  },
  sky: {
    badge: "bg-sky-100 text-sky-800 border-sky-200",
    bar: "bg-sky-600",
    border: "border-sky-200",
    bgSoft: "bg-gradient-to-br from-sky-50/90 via-white to-indigo-50/50",
    btn: "bg-sky-600 hover:bg-sky-700 text-white",
  },
  amber: {
    badge: "bg-amber-100 text-amber-800 border-amber-200",
    bar: "bg-amber-600",
    border: "border-amber-200",
    bgSoft: "bg-gradient-to-br from-amber-50/90 via-white to-orange-50/50",
    btn: "bg-amber-600 hover:bg-amber-700 text-white",
  },
};

export function DashboardView({
  track,
  subTrack,
  dashboard,
  onNavigate,
  onLaunchTarget,
  onPlanUpdated,
}: Props) {
  const accent = ACCENT_MAP[track.accent] || ACCENT_MAP.emerald;
  const metrics = dashboard?.metrics;
  const readiness = dashboard?.readiness_score ?? 0;
  const studentLevel = dashboard?.student_level;
  const studyPlan = dashboard?.study_plan;
  const recommended = dashboard?.recommended_actions ?? [];
  const latestBriefing = dashboard?.latest_briefing;

  const [showExamInfo, setShowExamInfo] = useState(false);
  const [editingPlan, setEditingPlan] = useState(false);
  const [examDateInput, setExamDateInput] = useState(studyPlan?.target_exam_date || "");
  const [dailyGoalInput, setDailyGoalInput] = useState(studyPlan?.daily_question_goal || 20);
  const [savingPlan, setSavingPlan] = useState(false);

  useEffect(() => {
    if (studyPlan) {
      setExamDateInput(studyPlan.target_exam_date);
      setDailyGoalInput(studyPlan.daily_question_goal);
    }
  }, [studyPlan?.target_exam_date, studyPlan?.daily_question_goal]);

  const handleSavePlan = async (e: React.FormEvent) => {
    e.preventDefault();
    setSavingPlan(true);
    try {
      await api.updateStudyPlan({
        target_exam_date: examDateInput,
        daily_question_goal: Number(dailyGoalInput) || 20,
      });
      setEditingPlan(false);
      onPlanUpdated?.();
    } finally {
      setSavingPlan(false);
    }
  };

  const primaryAction = recommended[0];

  const allModuleCards: {
    id: ModuleId;
    title: string;
    desc: string;
    icon: React.ReactNode;
    tag: string;
  }[] = [
    {
      id: "cbt",
      title:
        track.id === "mdcn"
          ? "MDCN CBT Simulator"
          : track.id === "primaries"
          ? "Faculty CBT Drill"
          : "MBBS MCQ Exam Bank",
      desc:
        track.id === "mdcn"
          ? "Timed SBA MCQs with Nigerian guideline alerts & 50% pass gate."
          : track.id === "primaries"
          ? "Deep applied Basic Medical Sciences MCQs for WACS, WACP & NPMCN."
          : "Subject-split MCQs for 2nd MB, 3rd MB & Final MB.",
      icon: <ClipboardList className="h-4 w-4 text-emerald-700" />,
      tag: "50% Pass Gate",
    },
    {
      id: "spotter",
      title: track.id === "mdcn" ? "Picture Test / OSPE" : "Steeplechase & Spotting",
      desc: "Timed ECG, X-ray, Partograph, Instruments, Anatomy & Pathology slides.",
      icon: <ImageIcon className="h-4 w-4 text-indigo-700" />,
      tag: "Visual Exam",
    },
    {
      id: "osce",
      title: track.id === "mdcn" ? "5-Min AI OSCE" : "OSCE & External Viva",
      desc: "Voice + text patient clerking, counseling & safety-checked scorecards.",
      icon: <Stethoscope className="h-4 w-4 text-rose-700" />,
      tag: "Voice + Checklist",
    },
    {
      id: "meq",
      title: "Essay / MEQ Grader",
      desc: "Structured MBBS clinical cases graded on Nigerian marking schemes.",
      icon: <FileEdit className="h-4 w-4 text-sky-700" />,
      tag: "MBBS Written",
    },
    {
      id: "copilot",
      title: "AI Study Tutor",
      desc: "Interactive clinical tutor grounded in FMOH, NCDC & your own notes.",
      icon: <Brain className="h-4 w-4 text-teal-700" />,
      tag: "FMOH Cited",
    },
    {
      id: "flashcards",
      title: "Flashcards",
      desc: "Spaced repetition deck saved directly from missed exam questions.",
      icon: <Layers className="h-4 w-4 text-amber-700" />,
      tag: `${metrics?.flashcard_count ?? 0} Cards`,
    },
  ];
  const moduleCards = allModuleCards.filter((c) => track.enabled_modules.includes(c.id));

  return (
    <div className="space-y-6">
      {/* 1. SIMPLIFIED, ACTION-FOCUSED HERO BANNER + STUDENT LEVEL */}
      <div className={`rounded-2xl border ${accent.border} ${accent.bgSoft} p-5 sm:p-6 shadow-2xs`}>
        <div className="flex flex-col gap-5 lg:flex-row lg:items-center lg:justify-between">
          {/* Left: Level + Concise Goal + Primary CTA */}
          <div className="space-y-3 max-w-2xl">
            <div className="flex flex-wrap items-center gap-2">
              <span
                className={`inline-flex items-center gap-1.5 rounded-full border px-3 py-0.5 text-xs font-bold ${accent.badge}`}
              >
                <Award className="h-3.5 w-3.5" />
                {studentLevel?.title || "Level 0 • Fresh Starter"}
              </span>
              <span className="inline-flex items-center rounded-full bg-white/90 px-3 py-0.5 text-xs font-medium text-slate-700 border border-slate-200">
                {subTrack.name}
              </span>
              <button
                type="button"
                onClick={() => setShowExamInfo((v) => !v)}
                className="inline-flex items-center gap-1 rounded-full bg-white/70 hover:bg-white px-2.5 py-0.5 text-[11px] font-medium text-slate-500 hover:text-slate-800 border border-slate-200/80 transition-colors"
              >
                <Info className="h-3 w-3" />
                Exam Format
              </button>
            </div>

            <div>
              <h1 className="text-2xl font-extrabold text-slate-900 tracking-tight">
                {track.name}
              </h1>
              <p className="text-sm text-slate-600 mt-1">
                {studentLevel?.coaching_note ||
                  "Build mastery step-by-step across your Nigerian medical exam syllabus."}
              </p>
            </div>

            {/* Level XP Progress Strip */}
            <div className="max-w-md space-y-1">
              <div className="flex items-center justify-between text-[11px] font-semibold text-slate-600">
                <span>
                  Progress: <strong className="text-slate-900">{studentLevel?.xp ?? 0} XP</strong>
                </span>
                <span>
                  Next Level ({studentLevel?.next_level_xp ?? 50} XP)
                </span>
              </div>
              <div className="h-1.5 w-full rounded-full bg-slate-200/80 overflow-hidden">
                <div
                  className={`h-full rounded-full transition-all ${accent.bar}`}
                  style={{ width: `${Math.max(3, studentLevel?.progress_percent ?? 0)}%` }}
                />
              </div>
            </div>

            {/* Primary Action Buttons */}
            <div className="flex flex-wrap items-center gap-2.5 pt-1">
              <button
                onClick={() =>
                  primaryAction
                    ? onLaunchTarget({
                        module: primaryAction.target_module,
                        subject: primaryAction.target_subject,
                        prompt: primaryAction.tutor_prompt,
                      })
                    : onNavigate("cbt")
                }
                className={`inline-flex items-center gap-2 rounded-xl px-4 py-2.5 text-xs font-bold shadow-xs transition-all ${accent.btn}`}
              >
                <Sparkles className="h-4 w-4" />
                {primaryAction?.primary_label || "Start Daily Practice"}
                <ArrowRight className="h-3.5 w-3.5" />
              </button>
              <button
                onClick={() =>
                  onLaunchTarget({
                    module: "copilot",
                    prompt: `I am at ${studentLevel?.title || "Level 0"} preparing for ${track.name} (${subTrack.name}). Give me a focused 7-day study starter guide highlighting the highest-yield Nigerian topics.`,
                  })
                }
                className="inline-flex items-center gap-1.5 rounded-xl bg-white border border-slate-200 px-4 py-2.5 text-xs font-semibold text-slate-800 hover:bg-slate-50 shadow-2xs"
              >
                <Brain className="h-4 w-4 text-emerald-600" />
                Ask AI Study Coach
              </button>
            </div>
          </div>

          {/* Right: Compact Track Readiness Card */}
          <div className="bg-white rounded-2xl border border-slate-200/90 p-4 min-w-[240px] shadow-xs">
            <div className="flex items-center justify-between text-xs font-medium text-slate-500">
              <span>Exam Readiness</span>
              <span>Pass Mark: {track.pass_mark}%</span>
            </div>
            <div className="mt-1.5 flex items-baseline gap-2">
              <span className="text-3xl font-extrabold text-slate-900">{readiness}%</span>
              <span
                className={`text-xs font-bold ${
                  readiness >= 50 ? "text-emerald-700" : "text-amber-700"
                }`}
              >
                {dashboard?.readiness_status || "Starting at Level 0"}
              </span>
            </div>
            <div className="mt-2.5 h-2 w-full rounded-full bg-slate-100 overflow-hidden">
              <div
                className={`h-full rounded-full transition-all ${
                  readiness >= 50 ? accent.bar : readiness > 0 ? "bg-amber-500" : "bg-slate-300"
                }`}
                style={{ width: `${Math.min(100, Math.max(4, readiness))}%` }}
              />
            </div>
            <div className="mt-3 flex items-center justify-between text-[11px] text-slate-500">
              <span className="inline-flex items-center gap-1">
                <ShieldCheck className="h-3.5 w-3.5 text-emerald-600" />
                OSCE Safety: {metrics?.osce_safety_pass_rate ?? 100}%
              </span>
              <span>CBT Avg: {metrics?.cbt_avg_score ?? 0}%</span>
            </div>
          </div>
        </div>

        {/* Collapsible Official Exam Format Brief (keeps hero crisp by default) */}
        {showExamInfo && (
          <div className="mt-4 pt-4 border-t border-slate-200/80 grid grid-cols-1 md:grid-cols-3 gap-2.5">
            {track.format_summary.map((line, i) => (
              <div
                key={i}
                className="flex items-start gap-2 rounded-xl bg-white/85 border border-slate-200/70 p-3 text-xs text-slate-700"
              >
                <CheckCircle2 className="h-3.5 w-3.5 text-emerald-600 mt-0.5 shrink-0" />
                <span>{line}</span>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* 1B. LEAD MENTOR BRIEFING STRIP (DR. ADA'S LATEST REPORT FROM THE 3-AGENT COUNCIL) */}
      <div className="bg-white rounded-2xl border border-emerald-200/90 p-5 shadow-2xs flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
        <div className="flex items-start gap-3.5 min-w-0">
          <div className="h-11 w-11 rounded-2xl bg-emerald-600 text-white font-extrabold text-sm flex items-center justify-center shrink-0 shadow-2xs">
            DA
          </div>
          <div className="space-y-1 min-w-0">
            <div className="flex flex-wrap items-center gap-2">
              <span className="text-xs font-extrabold text-emerald-900">
                {latestBriefing ? `Dr. Ada • ${latestBriefing.session_label}` : "Meet Your 3 Personal Mentors"}
              </span>
              <span className="text-[10px] font-semibold px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200">
                Dr. Ada (5h) • Prof. Emeka (3h) • Tunde (1h)
              </span>
            </div>
            <div className="font-bold text-sm text-slate-900">
              {latestBriefing
                ? latestBriefing.headline
                : "Your mentorship council is ready to track your growth from Level 0"}
            </div>
            <p className="text-xs text-slate-600 leading-relaxed max-w-3xl">
              {latestBriefing
                ? latestBriefing.summary
                : "Dr. Ada, Prof. Emeka, and Tunde review your progress on a shared board, debate what you're doing right vs. what needs fixing twice a day, and chat with you 1-on-1 anytime."}
            </p>
          </div>
        </div>
        <div className="flex flex-wrap items-center gap-2 shrink-0">
          <button
            onClick={() => onNavigate("mentors")}
            className="inline-flex items-center gap-1.5 rounded-xl bg-slate-900 px-4 py-2.5 text-xs font-bold text-white hover:bg-emerald-700 transition-colors"
          >
            <Users className="h-3.5 w-3.5" />
            {latestBriefing ? "Open Mentor Board & Chat" : "Meet My Mentors"}
            <ArrowRight className="h-3.5 w-3.5" />
          </button>
        </div>
      </div>

      {/* 2. ADAPTIVE COACH ROW: EXAM COUNTDOWN & STUDY PLAN + RECOMMENDED NEXT ACTION */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        {/* Exam Countdown & Daily Study Plan (5 cols) */}
        <div className="lg:col-span-5 bg-white rounded-2xl border border-slate-200 p-5 flex flex-col justify-between gap-4 shadow-2xs">
          <div className="flex items-start justify-between gap-2">
            <div className="flex items-center gap-2">
              <div className="h-8 w-8 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-700 flex items-center justify-center">
                <Calendar className="h-4 w-4" />
              </div>
              <div>
                <h2 className="font-bold text-sm text-slate-900">Exam Countdown & Study Plan</h2>
                <p className="text-[11px] text-slate-500">
                  Target Date:{" "}
                  <strong className="text-slate-700">{studyPlan?.target_exam_date || "Set date"}</strong>
                </p>
              </div>
            </div>
            <button
              onClick={() => setEditingPlan((v) => !v)}
              className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-2.5 py-1 text-[11px] font-semibold text-slate-600 hover:bg-slate-50"
            >
              {editingPlan ? <X className="h-3 w-3" /> : <Pencil className="h-3 w-3" />}
              {editingPlan ? "Cancel" : "Edit Plan"}
            </button>
          </div>

          {editingPlan ? (
            <form onSubmit={handleSavePlan} className="space-y-3 rounded-xl bg-slate-50 border border-slate-200 p-3.5">
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-[11px] font-semibold text-slate-700 mb-1">
                    Target Exam Date
                  </label>
                  <input
                    type="date"
                    value={examDateInput}
                    onChange={(e) => setExamDateInput(e.target.value)}
                    className="w-full rounded-lg border border-slate-300 bg-white px-2.5 py-1.5 text-xs"
                    required
                  />
                </div>
                <div>
                  <label className="block text-[11px] font-semibold text-slate-700 mb-1">
                    Daily Target (Qs/day)
                  </label>
                  <input
                    type="number"
                    min={5}
                    max={200}
                    value={dailyGoalInput}
                    onChange={(e) => setDailyGoalInput(Number(e.target.value))}
                    className="w-full rounded-lg border border-slate-300 bg-white px-2.5 py-1.5 text-xs"
                    required
                  />
                </div>
              </div>
              <button
                type="submit"
                disabled={savingPlan}
                className="w-full rounded-xl bg-emerald-600 py-2 text-xs font-bold text-white hover:bg-emerald-700 disabled:opacity-50"
              >
                {savingPlan ? "Saving..." : "Save Study Plan"}
              </button>
            </form>
          ) : (
            <div className="grid grid-cols-3 gap-2.5">
              <div className="rounded-xl bg-slate-50 border border-slate-100 p-3 text-center">
                <div className="text-2xl font-extrabold text-slate-900">
                  {studyPlan?.days_remaining ?? 75}
                </div>
                <div className="text-[11px] font-medium text-slate-500">Days Left</div>
              </div>
              <div className="rounded-xl bg-emerald-50/70 border border-emerald-100 p-3 text-center">
                <div className="text-2xl font-extrabold text-emerald-800">
                  {studyPlan?.today_questions ?? 0}/{studyPlan?.daily_question_goal ?? 20}
                </div>
                <div className="text-[11px] font-medium text-emerald-700">Today&apos;s Goal</div>
              </div>
              <div className="rounded-xl bg-amber-50/70 border border-amber-100 p-3 text-center">
                <div className="text-2xl font-extrabold text-amber-800 inline-flex items-center gap-1">
                  <Flame className="h-4 w-4 text-amber-500" />
                  {studyPlan?.streak_days ?? 0}
                </div>
                <div className="text-[11px] font-medium text-amber-700">Day Streak</div>
              </div>
            </div>
          )}

          {/* Daily Target Progress Bar */}
          <div className="space-y-1.5">
            <div className="flex items-center justify-between text-xs">
              <span className="font-semibold text-slate-700 inline-flex items-center gap-1.5">
                <Target className="h-3.5 w-3.5 text-emerald-600" />
                Today&apos;s Study Target
              </span>
              <span className="font-bold text-emerald-700">
                {studyPlan?.today_progress_percent ?? 0}%
              </span>
            </div>
            <div className="h-2 w-full rounded-full bg-slate-100 overflow-hidden">
              <div
                className="h-full rounded-full bg-emerald-500 transition-all"
                style={{ width: `${Math.max(4, studyPlan?.today_progress_percent ?? 0)}%` }}
              />
            </div>
            <p className="text-[11px] text-slate-500">
              At {studyPlan?.daily_question_goal ?? 20} Qs/day, you&apos;ll cover{" "}
              <strong className="text-slate-700">
                {(studyPlan?.projected_total_questions ?? 1500).toLocaleString()} questions
              </strong>{" "}
              before exam day.
            </p>
          </div>
        </div>

        {/* Recommended Next Actions (7 cols — Replaces Raw Counts!) */}
        <div className="lg:col-span-7 bg-white rounded-2xl border border-slate-200 p-5 space-y-3.5 shadow-2xs">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <div className="h-8 w-8 rounded-xl bg-indigo-50 border border-indigo-200 text-indigo-700 flex items-center justify-center">
                <Compass className="h-4 w-4" />
              </div>
              <div>
                <h2 className="font-bold text-sm text-slate-900">Recommended Next Actions</h2>
                <p className="text-[11px] text-slate-500">
                  Personalized to your current level and weakest subjects in {subTrack.name}
                </p>
              </div>
            </div>
          </div>

          <div className="space-y-2.5">
            {recommended.length > 0 ? (
              recommended.map((rec) => {
                const badgeCls =
                  rec.priority === "urgent"
                    ? "bg-rose-100 text-rose-800 border-rose-200"
                    : rec.priority === "high"
                    ? "bg-amber-100 text-amber-900 border-amber-200"
                    : "bg-emerald-50 text-emerald-800 border-emerald-200";
                return (
                  <div
                    key={rec.id}
                    className="rounded-xl border border-slate-200/90 bg-slate-50/60 hover:bg-white hover:border-emerald-300 p-3.5 transition-all flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3"
                  >
                    <div className="space-y-1 min-w-0">
                      <span
                        className={`inline-flex items-center rounded-full border px-2 py-0.5 text-[10px] font-bold ${badgeCls}`}
                      >
                        {rec.badge}
                      </span>
                      <div className="font-bold text-sm text-slate-900">{rec.title}</div>
                      <p className="text-xs text-slate-600 leading-relaxed">{rec.description}</p>
                    </div>
                    <div className="flex flex-wrap sm:flex-col gap-1.5 shrink-0">
                      <button
                        onClick={() =>
                          onLaunchTarget({
                            module: rec.target_module,
                            subject: rec.target_subject,
                            prompt: rec.tutor_prompt,
                          })
                        }
                        className="inline-flex items-center justify-center gap-1.5 rounded-xl bg-slate-900 px-3.5 py-2 text-xs font-bold text-white hover:bg-emerald-700 transition-colors"
                      >
                        {rec.primary_label}
                        <ArrowRight className="h-3.5 w-3.5" />
                      </button>
                      {rec.secondary_label && rec.secondary_module && (
                        <button
                          onClick={() =>
                            onLaunchTarget({
                              module: rec.secondary_module!,
                              subject: rec.target_subject,
                              prompt: rec.tutor_prompt,
                            })
                          }
                          className="inline-flex items-center justify-center gap-1 rounded-xl border border-slate-200 bg-white px-3 py-1.5 text-[11px] font-semibold text-slate-700 hover:bg-emerald-50 hover:text-emerald-800 hover:border-emerald-300 transition-colors"
                        >
                          <Brain className="h-3 w-3 text-emerald-600" />
                          {rec.secondary_label}
                        </button>
                      )}
                    </div>
                  </div>
                );
              })
            ) : (
              <div className="rounded-xl border border-dashed border-slate-200 p-6 text-center text-xs text-slate-500">
                You&apos;re all caught up! Jump into a timed CBT mock or OSCE station below.
              </div>
            )}
          </div>
        </div>
      </div>

      {/* 3. CLICKABLE SUBJECT MASTERY ROADMAP + RECENT SESSIONS */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        {/* Clickable Subject Mastery (7 cols) */}
        <div className="lg:col-span-7 bg-white rounded-2xl border border-slate-200 p-5 space-y-3.5 shadow-2xs">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Activity className="h-4 w-4 text-emerald-600" />
              <div>
                <h3 className="font-bold text-sm text-slate-900">
                  Subject Mastery — Click Any Subject to Practice
                </h3>
                <p className="text-[11px] text-slate-500">
                  Every syllabus subject starts at 0% and updates automatically as you complete drills
                </p>
              </div>
            </div>
          </div>

          <div className="space-y-2">
            {(dashboard?.subject_mastery || []).map((sm) => {
              const started = sm.started ?? sm.attempts > 0;
              return (
                <div
                  key={sm.subject}
                  onClick={() => onLaunchTarget({ module: "cbt", subject: sm.subject })}
                  className="group rounded-xl border border-slate-100 bg-slate-50/70 hover:bg-white hover:border-emerald-300 p-3 transition-all cursor-pointer"
                >
                  <div className="flex flex-wrap items-center justify-between gap-2 mb-1.5">
                    <div className="flex items-center gap-2">
                      <span className="font-semibold text-xs text-slate-900 group-hover:text-emerald-800">
                        {sm.subject}
                      </span>
                      <span
                        className={`text-[10px] font-bold px-2 py-0.5 rounded-full ${
                          !started
                            ? "bg-slate-200/80 text-slate-600"
                            : sm.average_score >= 65
                            ? "bg-emerald-100 text-emerald-800"
                            : sm.average_score >= 50
                            ? "bg-amber-100 text-amber-800"
                            : "bg-rose-100 text-rose-800"
                        }`}
                      >
                        {started ? `${sm.average_score}% • ${sm.status}` : "0% • Not Started"}
                      </span>
                    </div>

                    <div
                      className="flex items-center gap-1.5"
                      onClick={(e) => e.stopPropagation()}
                    >
                      <button
                        onClick={() => onLaunchTarget({ module: "cbt", subject: sm.subject })}
                        className="inline-flex items-center gap-1 rounded-lg bg-white border border-slate-200 px-2.5 py-1 text-[11px] font-semibold text-slate-700 hover:bg-emerald-600 hover:text-white hover:border-emerald-600 transition-colors"
                      >
                        <ClipboardList className="h-3 w-3" />
                        Drill CBT
                      </button>
                      <button
                        onClick={() =>
                          onLaunchTarget({
                            module: "copilot",
                            subject: sm.subject,
                            prompt: started
                              ? `My mastery in ${sm.subject} is ${sm.average_score}% for ${track.name}. Explain the highest-yield ${sm.subject} Nigerian exam concepts and quiz me.`
                              : `I am starting ${sm.subject} from 0% for ${track.name} (${subTrack.name}). Teach me the core foundational topics and Nigerian guidelines first.`,
                          })
                        }
                        className="inline-flex items-center gap-1 rounded-lg bg-white border border-slate-200 px-2.5 py-1 text-[11px] font-semibold text-teal-700 hover:bg-teal-600 hover:text-white hover:border-teal-600 transition-colors"
                      >
                        <Brain className="h-3 w-3" />
                        AI Tutor
                      </button>
                    </div>
                  </div>

                  <div className="h-1.5 w-full rounded-full bg-slate-200/70 overflow-hidden">
                    <div
                      className={`h-full rounded-full transition-all ${
                        !started
                          ? "bg-slate-300"
                          : sm.average_score >= 65
                          ? "bg-emerald-500"
                          : sm.average_score >= 50
                          ? "bg-amber-500"
                          : "bg-rose-500"
                      }`}
                      style={{ width: `${started ? Math.max(4, sm.average_score) : 0}%` }}
                    />
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Recent Activity (5 cols) */}
        <div className="lg:col-span-5 bg-white rounded-2xl border border-slate-200 p-5 space-y-3.5 shadow-2xs">
          <div className="flex items-center gap-2">
            <Clock className="h-4 w-4 text-slate-600" />
            <div>
              <h3 className="font-bold text-sm text-slate-900">Recent Study Activity</h3>
              <p className="text-[11px] text-slate-500">Your latest scored sessions in {track.short_name}</p>
            </div>
          </div>
          {dashboard?.recent_activity && dashboard.recent_activity.length > 0 ? (
            <div className="space-y-2 max-h-[340px] overflow-y-auto pr-1">
              {dashboard.recent_activity.map((act) => (
                <div
                  key={act.id}
                  className="flex items-center justify-between rounded-xl border border-slate-100 bg-slate-50 px-3.5 py-2.5 text-xs"
                >
                  <div className="min-w-0 pr-2">
                    <div className="font-semibold text-slate-800 truncate">
                      {act.mode}{" "}
                      {act.label ? `— ${act.label}` : `(${act.total_questions} Qs)`}
                    </div>
                    {act.critical_safety_failed && (
                      <span className="text-[10px] font-bold text-rose-600">
                        Critical Safety Flag Failed
                      </span>
                    )}
                  </div>
                  <span
                    className={`px-2.5 py-0.5 rounded-full font-bold shrink-0 ${
                      act.passed ? "bg-emerald-100 text-emerald-800" : "bg-rose-100 text-rose-800"
                    }`}
                  >
                    {act.score_percent}%
                  </span>
                </div>
              ))}
            </div>
          ) : (
            <div className="rounded-xl border border-dashed border-slate-200 p-6 text-center space-y-2">
              <p className="text-xs text-slate-500">
                No completed sessions yet in <strong>{track.short_name}</strong>.
              </p>
              <button
                onClick={() => onNavigate("cbt")}
                className="inline-flex items-center gap-1.5 rounded-lg bg-emerald-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-emerald-700"
              >
                Start Your First Drill
                <ArrowRight className="h-3.5 w-3.5" />
              </button>
            </div>
          )}
        </div>
      </div>

      {/* 4. QUICK LAUNCH TRAINING MODULES STRIP */}
      <div>
        <h2 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-3">
          All {track.short_name} Training Modules
        </h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3.5">
          {moduleCards.map((card) => (
            <button
              key={card.id}
              onClick={() => onNavigate(card.id)}
              className="group text-left bg-white rounded-xl border border-slate-200 p-4 hover:border-emerald-400 hover:shadow-xs transition-all"
            >
              <div className="flex items-center justify-between mb-2">
                <div className="p-2 rounded-lg bg-slate-50 group-hover:bg-emerald-50 transition-colors">
                  {card.icon}
                </div>
                <span className="text-[10px] font-semibold px-2.5 py-0.5 rounded-full bg-slate-100 text-slate-700">
                  {card.tag}
                </span>
              </div>
              <h3 className="font-bold text-sm text-slate-900 group-hover:text-emerald-800">
                {card.title}
              </h3>
              <p className="mt-1 text-xs text-slate-600 leading-relaxed">{card.desc}</p>
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
