"use client";

import React, { useEffect, useState } from "react";
import { Layers, Plus, RotateCw } from "lucide-react";
import { api } from "@/lib/api";
import type { ExamTrack, Flashcard, SubTrack } from "@/lib/types";

interface Props {
  track: ExamTrack;
  subTrack: SubTrack;
  onChanged?: () => void;
}

export function FlashcardsView({ track, subTrack, onChanged }: Props) {
  const [cards, setCards] = useState<Flashcard[]>([]);
  const [idx, setIdx] = useState(0);
  const [flipped, setFlipped] = useState(false);
  const [showNew, setShowNew] = useState(false);
  const [front, setFront] = useState("");
  const [back, setBack] = useState("");
  const [subject, setSubject] = useState(subTrack.subjects[0] || "General");

  const load = async () => {
    const res = await api.listFlashcards(track.id);
    setCards(res.flashcards);
    setIdx(0);
    setFlipped(false);
  };

  useEffect(() => {
    load();
    setSubject(subTrack.subjects[0] || "General");
  }, [track.id, subTrack.id]);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!front.trim() || !back.trim()) return;
    await api.createFlashcard({
      exam_track: track.id,
      subject,
      front,
      back,
      citation: "Custom Study Card",
    });
    setFront("");
    setBack("");
    setShowNew(false);
    await load();
    onChanged?.();
  };

  const handleReview = async (rating: "again" | "good" | "easy") => {
    const current = cards[idx];
    if (!current) return;
    await api.reviewFlashcard(current.id, rating);
    setFlipped(false);
    if (idx + 1 < cards.length) setIdx(idx + 1);
    else await load();
  };

  const current = cards[idx];

  return (
    <div className="max-w-3xl mx-auto space-y-5">
      <div className="bg-white rounded-2xl border border-slate-200 p-5 flex items-center justify-between">
        <div>
          <h2 className="font-bold text-slate-900 flex items-center gap-2">
            <Layers className="h-5 w-5 text-amber-600" />
            Spaced-Repetition Deck — {track.short_name}
          </h2>
          <p className="text-xs text-slate-500">
            Save missed CBT questions automatically or add high-yield Nigerian exam clinchers.
          </p>
        </div>
        <button
          onClick={() => setShowNew((s) => !s)}
          className="inline-flex items-center gap-1.5 rounded-xl bg-amber-600 px-3.5 py-2 text-xs font-semibold text-white hover:bg-amber-700"
        >
          <Plus className="h-4 w-4" />
          New Card
        </button>
      </div>

      {showNew && (
        <form onSubmit={handleCreate} className="bg-white rounded-2xl border border-amber-200 p-5 space-y-3">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-semibold text-slate-700 mb-1">Subject</label>
              <select
                value={subject}
                onChange={(e) => setSubject(e.target.value)}
                className="w-full rounded-lg border border-slate-300 px-3 py-2 text-xs bg-white"
              >
                {subTrack.subjects.map((s) => (
                  <option key={s} value={s}>
                    {s}
                  </option>
                ))}
              </select>
            </div>
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Front (Prompt / Clinical Clincher)</label>
            <input
              type="text"
              value={front}
              onChange={(e) => setFront(e.target.value)}
              placeholder="e.g., Antidote and 3 monitoring criteria for Pritchard MgSO4 regimen?"
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-xs"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Back (Answer / Dose)</label>
            <textarea
              rows={3}
              value={back}
              onChange={(e) => setBack(e.target.value)}
              placeholder="10 mL of 10% Calcium Gluconate IV; Check knee jerk (+), RR >=16/min, Urine output >=30 mL/hr."
              className="w-full rounded-lg border border-slate-300 px-3 py-2 text-xs"
            />
          </div>
          <button
            type="submit"
            className="rounded-xl bg-slate-900 px-4 py-2 text-xs font-semibold text-white hover:bg-slate-800"
          >
            Save Flashcard
          </button>
        </form>
      )}

      {current ? (
        <div className="bg-white rounded-2xl border border-slate-200 p-8 space-y-6 text-center shadow-xs">
          <div className="flex items-center justify-between text-xs text-slate-500">
            <span className="font-semibold px-2.5 py-0.5 rounded-full bg-amber-100 text-amber-800">
              {current.subject}
            </span>
            <span>
              Card {idx + 1} of {cards.length} • Mastery Lv.{current.ease_level}/5
            </span>
          </div>

          <div
            onClick={() => setFlipped((f) => !f)}
            className="min-h-[180px] flex flex-col items-center justify-center cursor-pointer rounded-xl bg-slate-50 border border-slate-200 p-6 hover:border-amber-300 transition-colors"
          >
            <div className="text-[11px] font-bold uppercase tracking-wider text-slate-400 mb-2">
              {flipped ? "Answer / Rationale" : "Question / Clincher (Click to Flip)"}
            </div>
            <p className="text-sm font-medium text-slate-900 whitespace-pre-wrap leading-relaxed max-w-xl">
              {flipped ? current.back : current.front}
            </p>
            {flipped && current.citation && (
              <div className="mt-3 text-[11px] text-emerald-700 font-semibold">Source: {current.citation}</div>
            )}
          </div>

          {!flipped ? (
            <button
              onClick={() => setFlipped(true)}
              className="inline-flex items-center gap-2 rounded-xl bg-slate-900 px-6 py-2.5 text-xs font-semibold text-white hover:bg-slate-800"
            >
              <RotateCw className="h-3.5 w-3.5" />
              Reveal Answer
            </button>
          ) : (
            <div className="flex items-center justify-center gap-3">
              <button
                onClick={() => handleReview("again")}
                className="rounded-xl bg-rose-100 text-rose-800 px-5 py-2 text-xs font-bold hover:bg-rose-200"
              >
                Again (15m)
              </button>
              <button
                onClick={() => handleReview("good")}
                className="rounded-xl bg-amber-100 text-amber-900 px-5 py-2 text-xs font-bold hover:bg-amber-200"
              >
                Good (1–3d)
              </button>
              <button
                onClick={() => handleReview("easy")}
                className="rounded-xl bg-emerald-100 text-emerald-900 px-5 py-2 text-xs font-bold hover:bg-emerald-200"
              >
                Mastered (+5d)
              </button>
            </div>
          )}
        </div>
      ) : (
        <div className="bg-white rounded-2xl border border-dashed border-slate-300 p-10 text-center text-sm text-slate-500">
          No flashcards in your <strong>{track.short_name}</strong> deck yet. Take a CBT exam and click{" "}
          <strong>Save Flashcard</strong> on missed questions, or click <strong>New Card</strong> above!
        </div>
      )}
    </div>
  );
}
