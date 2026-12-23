"use client";

import React, { useEffect, useState } from "react";
import { CheckCircle2, FileEdit, Loader2, Send, XCircle } from "lucide-react";
import { api } from "@/lib/api";
import type { ExamTrack, MeqCase, MeqGradeResponse, SubTrack } from "@/lib/types";

interface Props {
  track: ExamTrack;
  subTrack: SubTrack;
  onAttemptComplete?: () => void;
}

export function MeqEssayView({ track, subTrack, onAttemptComplete }: Props) {
  const [cases, setCases] = useState<MeqCase[]>([]);
  const [selected, setSelected] = useState<MeqCase | null>(null);
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [loading, setLoading] = useState(true);
  const [grading, setGrading] = useState(false);
  const [result, setResult] = useState<MeqGradeResponse | null>(null);

  useEffect(() => {
    setLoading(true);
    api
      .getMeqCases(track.id, subTrack.id)
      .then((res) => {
        setCases(res.cases);
        setSelected(res.cases[0] || null);
        setAnswers({});
        setResult(null);
      })
      .finally(() => setLoading(false));
  }, [track.id, subTrack.id]);

  const chooseCase = (c: MeqCase) => {
    setSelected(c);
    setAnswers({});
    setResult(null);
  };

  const handleGrade = async () => {
    if (!selected) return;
    setGrading(true);
    try {
      const res = await api.gradeMeq(selected.id, track.id, subTrack.id, answers);
      setResult(res);
      onAttemptComplete?.();
    } finally {
      setGrading(false);
    }
  };

  if (loading) {
    return (
      <div className="bg-white rounded-2xl border border-slate-200 p-12 text-center text-sm text-slate-500">
        <Loader2 className="h-6 w-6 animate-spin mx-auto mb-2 text-sky-600" />
        Loading MBBS MEQ / Essay Cases...
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 lg:grid-cols-4 gap-5">
      {/* Case List */}
      <div className="bg-white rounded-2xl border border-slate-200 p-4 space-y-2 h-fit">
        <div className="text-xs font-bold uppercase tracking-wider text-slate-500 px-1 mb-2">
          MBBS Essay / MEQ Papers ({cases.length})
        </div>
        {cases.map((c) => (
          <button
            key={c.id}
            onClick={() => chooseCase(c)}
            className={`w-full text-left rounded-xl p-3 border transition-all ${
              selected?.id === c.id
                ? "border-sky-500 bg-sky-50/70"
                : "border-slate-100 hover:border-slate-300 bg-slate-50/60"
            }`}
          >
            <div className="flex items-center justify-between text-[10px]">
              <span className="font-bold text-sky-700">{c.subject}</span>
              <span className="text-slate-500">{c.total_marks} marks</span>
            </div>
            <div className="mt-1 text-xs font-semibold text-slate-900">{c.title}</div>
          </button>
        ))}
      </div>

      {/* Main MEQ Editor & Grader */}
      {selected ? (
        <div className="lg:col-span-3 space-y-4">
          <div className="bg-white rounded-2xl border border-slate-200 p-6 space-y-5">
            <div>
              <div className="flex items-center gap-2">
                <FileEdit className="h-5 w-5 text-sky-600" />
                <h2 className="font-bold text-slate-900">{selected.title}</h2>
              </div>
              <div className="mt-3 rounded-xl bg-sky-50/70 border border-sky-200 p-4 text-sm text-slate-800 leading-relaxed">
                <strong>Clinical Vignette: </strong>
                {selected.vignette}
              </div>
            </div>

            <div className="space-y-4">
              {selected.parts.map((part) => (
                <div key={part.id} className="space-y-1.5">
                  <div className="flex items-center justify-between text-xs font-semibold text-slate-800">
                    <span>{part.prompt}</span>
                    <span className="text-sky-700 shrink-0">[{part.max_marks} marks]</span>
                  </div>
                  <textarea
                    rows={4}
                    value={answers[part.id] || ""}
                    onChange={(e) => setAnswers((prev) => ({ ...prev, [part.id]: e.target.value }))}
                    placeholder="Write structured bullet points or short essay answer (drugs, doses, diagnostic steps, mechanisms)..."
                    className="w-full rounded-xl border border-slate-300 p-3 text-sm focus:outline-none focus:ring-2 focus:ring-sky-500"
                  />
                </div>
              ))}
            </div>

            <button
              onClick={handleGrade}
              disabled={grading}
              className="inline-flex items-center gap-2 rounded-xl bg-sky-600 px-5 py-2.5 text-xs font-semibold text-white hover:bg-sky-700 disabled:opacity-50"
            >
              {grading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Send className="h-4 w-4" />}
              Grade Essay Against Nigerian Marking Scheme
            </button>
          </div>

          {result && (
            <div className="space-y-4">
              <div
                className={`rounded-2xl border p-5 ${
                  result.passed ? "bg-emerald-50 border-emerald-200" : "bg-rose-50 border-rose-200"
                }`}
              >
                <div className="text-xs font-bold uppercase text-slate-600">MBBS External Examiner Result</div>
                <div className="text-2xl font-extrabold text-slate-900 mt-1">
                  {result.score_percent}% ({result.earned_marks}/{result.total_marks} marks) — {result.grade_band}
                </div>
              </div>

              {result.parts.map((p) => (
                <div key={p.part_id} className="bg-white rounded-2xl border border-slate-200 p-5 space-y-3">
                  <div className="flex items-center justify-between text-xs font-bold text-slate-900">
                    <span>{p.prompt}</span>
                    <span className="text-sky-700">
                      {p.earned_marks}/{p.max_marks} ({p.score_percent}%)
                    </span>
                  </div>
                  <div className="space-y-1.5">
                    {p.marking_points.map((mp) => (
                      <div key={mp.id} className="flex items-start gap-2 text-xs">
                        {mp.awarded ? (
                          <CheckCircle2 className="h-4 w-4 text-emerald-600 shrink-0 mt-0.5" />
                        ) : (
                          <XCircle className="h-4 w-4 text-rose-500 shrink-0 mt-0.5" />
                        )}
                        <span className={mp.awarded ? "text-slate-800" : "text-slate-500"}>
                          {mp.point} <strong>({mp.marks}m)</strong>
                        </span>
                      </div>
                    ))}
                  </div>
                  <div className="rounded-xl bg-slate-50 border border-slate-200 p-3 text-xs text-slate-700">
                    <strong>Model Answer: </strong>
                    {p.model_answer}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      ) : (
        <div className="lg:col-span-3 bg-white rounded-2xl border border-slate-200 p-8 text-center text-sm text-slate-500">
          No MEQ cases available for this track.
        </div>
      )}
    </div>
  );
}
