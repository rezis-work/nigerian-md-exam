"use client";

import React, { useEffect, useMemo, useState } from "react";
import {
  ArrowLeft,
  ArrowRight,
  BookOpen,
  Eye,
  Layers,
  Loader2,
  PenLine,
  Plus,
  RotateCw,
  Sparkles,
  Trash2,
} from "lucide-react";
import { api } from "@/lib/api";
import type { ExamTrack, Flashcard, SubTrack } from "@/lib/types";
import { MarkdownRenderer } from "@/components/MarkdownRenderer";

interface Props {
  track: ExamTrack;
  subTrack: SubTrack;
  onChanged?: () => void;
}

function isStructuredMarkdown(text: string): boolean {
  return /(^|\n)\s*(#{1,6}\s?|[-*+]\s|\d+\.\s|\|)/m.test(text) || text.length > 140;
}

export function FlashcardsView({ track, subTrack, onChanged }: Props) {
  const [cards, setCards] = useState<Flashcard[]>([]);
  const [loading, setLoading] = useState(true);
  const [subjectFilter, setSubjectFilter] = useState("all");
  const [idx, setIdx] = useState(0);
  const [flipped, setFlipped] = useState(false);

  // Create Card State
  const [showNew, setShowNew] = useState(false);
  const [composerTab, setComposerTab] = useState<"write" | "preview">("write");
  const [front, setFront] = useState("");
  const [back, setBack] = useState("");
  const [citation, setCitation] = useState("");
  const [subject, setSubject] = useState(subTrack.subjects[0] || "Internal Medicine");
  const [saving, setSaving] = useState(false);

  // AI Generate Cards State
  const [showAiGen, setShowAiGen] = useState(false);
  const [aiSubject, setAiSubject] = useState(subTrack.subjects[0] || "Internal Medicine");
  const [aiTopic, setAiTopic] = useState("");
  const [generatingAi, setGeneratingAi] = useState(false);

  const load = async () => {
    setLoading(true);
    try {
      const res = await api.listFlashcards(track.id);
      setCards(res.flashcards);
      setIdx(0);
      setFlipped(false);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
    const defSubj = subTrack.subjects[0] || "Internal Medicine";
    setSubject(defSubj);
    setAiSubject(defSubj);
    setSubjectFilter("all");
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [track.id, subTrack.id]);

  const filteredCards = useMemo(() => {
    if (subjectFilter === "all") return cards;
    return cards.filter((c) => c.subject === subjectFilter);
  }, [cards, subjectFilter]);

  useEffect(() => {
    if (idx >= filteredCards.length) {
      setIdx(0);
      setFlipped(false);
    }
  }, [filteredCards.length, idx]);

  const deckSubjects = useMemo(() => {
    const counts: Record<string, number> = {};
    for (const c of cards) {
      counts[c.subject] = (counts[c.subject] || 0) + 1;
    }
    return counts;
  }, [cards]);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!front.trim() || !back.trim() || saving) return;
    setSaving(true);
    try {
      await api.createFlashcard({
        exam_track: track.id,
        subject,
        front,
        back,
        citation: citation.trim() || "Personal Study Card",
      });
      setFront("");
      setBack("");
      setCitation("");
      setComposerTab("write");
      setShowNew(false);
      await load();
      onChanged?.();
    } finally {
      setSaving(false);
    }
  };

  const handleAiGenerate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (generatingAi) return;
    setGeneratingAi(true);
    try {
      await api.generateFlashcards({
        exam_track: track.id,
        subject: aiSubject,
        topic: aiTopic.trim(),
        count: 5,
      });
      setAiTopic("");
      setShowAiGen(false);
      await load();
      onChanged?.();
    } finally {
      setGeneratingAi(false);
    }
  };

  const handleReview = async (rating: "again" | "good" | "easy") => {
    const current = filteredCards[idx];
    if (!current) return;
    await api.reviewFlashcard(current.id, rating);
    setFlipped(false);
    if (idx + 1 < filteredCards.length) {
      setIdx(idx + 1);
    } else {
      await load();
    }
    onChanged?.();
  };

  const handleDelete = async (cardId: string) => {
    await api.deleteFlashcard(cardId);
    await load();
    onChanged?.();
  };

  const current = filteredCards[idx];
  const activeContent = current ? (flipped ? current.back : current.front) : "";
  const activeStructured = isStructuredMarkdown(activeContent);

  return (
    <div className="max-w-4xl mx-auto space-y-5">
      {/* Header Banner */}
      <div className="bg-white rounded-2xl border border-slate-200 p-5 flex flex-wrap items-center justify-between gap-4 shadow-2xs">
        <div>
          <h2 className="text-lg font-extrabold text-slate-900 flex items-center gap-2">
            <Layers className="h-5 w-5 text-amber-600" />
            Spaced-Repetition Deck — {track.short_name}
          </h2>
          <p className="text-xs text-slate-500 mt-0.5">
            Supports formatted headings, bold doses, and bullet checklists. Save cards from CBT, Spotters, OSCE, or generate fresh cards with AI.
          </p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <button
            onClick={() => {
              setShowAiGen((v) => !v);
              setShowNew(false);
            }}
            className="inline-flex items-center gap-1.5 rounded-xl border border-indigo-200 bg-indigo-50 px-3.5 py-2 text-xs font-bold text-indigo-800 hover:bg-indigo-100"
          >
            <Sparkles className="h-4 w-4" />
            AI Build 5 Cards
          </button>
          <button
            onClick={() => {
              setShowNew((s) => !s);
              setShowAiGen(false);
            }}
            className="inline-flex items-center gap-1.5 rounded-xl bg-amber-600 px-4 py-2 text-xs font-bold text-white hover:bg-amber-700 shadow-2xs"
          >
            <Plus className="h-4 w-4" />
            New Card
          </button>
        </div>
      </div>

      {/* AI Card Generator Drawer */}
      {showAiGen && (
        <form onSubmit={handleAiGenerate} className="bg-white rounded-2xl border border-indigo-200 p-5 space-y-4 shadow-2xs">
          <div className="flex items-center justify-between">
            <div className="font-bold text-sm text-indigo-950 flex items-center gap-2">
              <Sparkles className="h-4 w-4 text-indigo-600" />
              Generate 5 High-Yield Nigerian Exam Cards
            </div>
            <button type="button" onClick={() => setShowAiGen(false)} className="text-xs text-slate-500 hover:text-slate-800">
              Close
            </button>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-bold text-slate-700 mb-1">Subject</label>
              <select
                value={aiSubject}
                onChange={(e) => setAiSubject(e.target.value)}
                className="w-full rounded-xl border border-slate-300 px-3 py-2 text-xs bg-white font-semibold"
              >
                {subTrack.subjects.map((s) => (
                  <option key={s} value={s}>
                    {s}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-bold text-slate-700 mb-1">Focus Topic (optional)</label>
              <input
                type="text"
                value={aiTopic}
                onChange={(e) => setAiTopic(e.target.value)}
                placeholder="e.g., Pritchard MgSO4, Severe Malaria <20kg, SAM Phase 1..."
                className="w-full rounded-xl border border-slate-300 px-3 py-2 text-xs"
              />
            </div>
          </div>
          <button
            type="submit"
            disabled={generatingAi}
            className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-5 py-2.5 text-xs font-bold text-white hover:bg-indigo-700 disabled:opacity-60"
          >
            {generatingAi ? <Loader2 className="h-4 w-4 animate-spin" /> : <Sparkles className="h-4 w-4" />}
            {generatingAi ? "Creating 5 Formatted Cards..." : "Create 5 Study Cards"}
          </button>
        </form>
      )}

      {/* Manual Create Card Composer with Live Rendered Preview */}
      {showNew && (
        <form onSubmit={handleCreate} className="bg-white rounded-2xl border border-amber-200 p-5 space-y-4 shadow-2xs">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="font-bold text-sm text-slate-900">Create Custom Study Flashcard</div>
            <div className="inline-flex rounded-xl bg-slate-100 p-1 border border-slate-200">
              <button
                type="button"
                onClick={() => setComposerTab("write")}
                className={`inline-flex items-center gap-1 rounded-lg px-3 py-1 text-xs font-bold ${
                  composerTab === "write" ? "bg-white text-slate-900 shadow-2xs" : "text-slate-600"
                }`}
              >
                <PenLine className="h-3.5 w-3.5" />
                Write
              </button>
              <button
                type="button"
                onClick={() => setComposerTab("preview")}
                className={`inline-flex items-center gap-1 rounded-lg px-3 py-1 text-xs font-bold ${
                  composerTab === "preview" ? "bg-white text-amber-800 shadow-2xs" : "text-slate-600"
                }`}
              >
                <Eye className="h-3.5 w-3.5" />
                Live Preview
              </button>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-bold text-slate-700 mb-1">Subject</label>
              <select
                value={subject}
                onChange={(e) => setSubject(e.target.value)}
                className="w-full rounded-xl border border-slate-300 px-3 py-2 text-xs bg-white font-semibold"
              >
                {subTrack.subjects.map((s) => (
                  <option key={s} value={s}>
                    {s}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-xs font-bold text-slate-700 mb-1">Reference / Citation (optional)</label>
              <input
                type="text"
                value={citation}
                onChange={(e) => setCitation(e.target.value)}
                placeholder="e.g., FMOH Nigeria STG / Ward Round Notes"
                className="w-full rounded-xl border border-slate-300 px-3 py-2 text-xs"
              />
            </div>
          </div>

          {composerTab === "write" ? (
            <>
              <div>
                <div className="flex items-center justify-between mb-1">
                  <label className="text-xs font-bold text-slate-700">Front (Prompt / Clinical Clincher)</label>
                  <span className="text-[11px] text-slate-400">Supports # Headings, **bold**, and - bullets</span>
                </div>
                <textarea
                  rows={2}
                  value={front}
                  onChange={(e) => setFront(e.target.value)}
                  placeholder="e.g., ### Eclampsia Monitoring&#10;What are the **3 clinical checks** and antidote for Pritchard MgSO4?"
                  className="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-xs leading-relaxed"
                />
              </div>
              <div>
                <label className="block text-xs font-bold text-slate-700 mb-1">Back (Answer / Exact Doses)</label>
                <textarea
                  rows={4}
                  value={back}
                  onChange={(e) => setBack(e.target.value)}
                  placeholder="### Pritchard MgSO4 Safety&#10;- **Patellar reflex:** Present&#10;- **Respiratory rate:** ≥16/min&#10;- **Urine output:** ≥30 mL/hr&#10;- **Antidote:** 10 mL of **10% IV Calcium Gluconate**"
                  className="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-xs leading-relaxed"
                />
              </div>
            </>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="rounded-xl bg-slate-50 border border-slate-200 p-4 space-y-2">
                <div className="text-[10px] font-bold uppercase tracking-wider text-slate-400">Front Preview</div>
                {front.trim() ? (
                  <MarkdownRenderer content={front} className="text-sm" />
                ) : (
                  <div className="text-xs text-slate-400 italic">Type front content to preview...</div>
                )}
              </div>
              <div className="rounded-xl bg-amber-50/50 border border-amber-200 p-4 space-y-2">
                <div className="text-[10px] font-bold uppercase tracking-wider text-amber-700">Back Preview</div>
                {back.trim() ? (
                  <MarkdownRenderer content={back} className="text-sm" />
                ) : (
                  <div className="text-xs text-slate-400 italic">Type back content to preview...</div>
                )}
              </div>
            </div>
          )}

          <div className="flex items-center justify-end gap-2">
            <button
              type="button"
              onClick={() => setShowNew(false)}
              className="rounded-xl border border-slate-200 px-4 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-50"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={saving || !front.trim() || !back.trim()}
              className="inline-flex items-center gap-1.5 rounded-xl bg-slate-900 px-5 py-2 text-xs font-bold text-white hover:bg-slate-800 disabled:opacity-50"
            >
              {saving && <Loader2 className="h-3.5 w-3.5 animate-spin" />}
              Save Flashcard
            </button>
          </div>
        </form>
      )}

      {/* Subject Filter Pills */}
      {cards.length > 0 && (
        <div className="flex flex-wrap items-center gap-1.5">
          <button
            onClick={() => {
              setSubjectFilter("all");
              setIdx(0);
              setFlipped(false);
            }}
            className={`rounded-full px-3 py-1 text-xs font-semibold border transition-all ${
              subjectFilter === "all"
                ? "bg-slate-900 border-slate-900 text-white"
                : "bg-white border-slate-200 text-slate-700 hover:bg-slate-50"
            }`}
          >
            All Cards ({cards.length})
          </button>
          {Object.entries(deckSubjects).map(([subj, cnt]) => (
            <button
              key={subj}
              onClick={() => {
                setSubjectFilter(subj);
                setIdx(0);
                setFlipped(false);
              }}
              className={`rounded-full px-3 py-1 text-xs font-semibold border transition-all ${
                subjectFilter === subj
                  ? "bg-amber-600 border-amber-600 text-white"
                  : "bg-white border-slate-200 text-slate-700 hover:bg-slate-50"
              }`}
            >
              {subj} ({cnt})
            </button>
          ))}
        </div>
      )}

      {/* Active Study Flip Card */}
      {loading ? (
        <div className="bg-white rounded-2xl border border-slate-200 p-12 text-center text-sm text-slate-500">
          <Loader2 className="h-6 w-6 animate-spin mx-auto mb-2 text-amber-600" />
          Loading your spaced-repetition deck...
        </div>
      ) : current ? (
        <div className="bg-white rounded-2xl border border-slate-200 p-6 sm:p-8 space-y-5 shadow-2xs">
          <div className="flex flex-wrap items-center justify-between gap-2 text-xs text-slate-500">
            <div className="flex items-center gap-2">
              <span className="font-bold px-2.5 py-0.5 rounded-full bg-amber-100 text-amber-900">
                {current.subject}
              </span>
              <span className="font-semibold text-slate-600">
                Card {idx + 1} of {filteredCards.length}
              </span>
            </div>
            <div className="flex items-center gap-3">
              <span className="font-semibold text-emerald-700">Mastery Lv.{current.ease_level}/5</span>
              <button
                onClick={() => handleDelete(current.id)}
                className="p-1.5 rounded-lg text-slate-400 hover:text-rose-600 hover:bg-rose-50"
                title="Delete flashcard"
              >
                <Trash2 className="h-3.5 w-3.5" />
              </button>
            </div>
          </div>

          <div
            onClick={() => setFlipped((f) => !f)}
            className={`min-h-[210px] flex flex-col justify-center cursor-pointer rounded-2xl border p-6 transition-all ${
              flipped
                ? "bg-emerald-50/40 border-emerald-200 hover:border-emerald-300"
                : "bg-slate-50 border-slate-200 hover:border-amber-300"
            }`}
          >
            <div className="text-[11px] font-bold uppercase tracking-wider text-slate-400 mb-3 text-center">
              {flipped ? "Answer & Clinical Rationale" : "Question / Clinical Clincher (Click to Flip)"}
            </div>
            <div className={activeStructured ? "text-left max-w-2xl mx-auto w-full" : "text-center max-w-xl mx-auto"}>
              <MarkdownRenderer content={activeContent} className="text-[14.5px]" />
            </div>
            {flipped && current.citation && (
              <div className="mt-4 pt-3 border-t border-emerald-200/60 text-[11px] text-emerald-800 font-semibold text-center flex items-center justify-center gap-1.5">
                <BookOpen className="h-3.5 w-3.5" />
                Source: {current.citation}
              </div>
            )}
          </div>

          <div className="flex flex-wrap items-center justify-between gap-3">
            <button
              onClick={() => {
                setFlipped(false);
                setIdx((i) => (i > 0 ? i - 1 : filteredCards.length - 1));
              }}
              className="inline-flex items-center gap-1 rounded-xl border border-slate-200 px-3.5 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50"
            >
              <ArrowLeft className="h-3.5 w-3.5" />
              Prev
            </button>

            {!flipped ? (
              <button
                onClick={() => setFlipped(true)}
                className="inline-flex items-center gap-2 rounded-xl bg-slate-900 px-6 py-2.5 text-xs font-bold text-white hover:bg-slate-800"
              >
                <RotateCw className="h-3.5 w-3.5" />
                Reveal Answer
              </button>
            ) : (
              <div className="flex flex-wrap items-center justify-center gap-2.5">
                <button
                  onClick={() => handleReview("again")}
                  className="rounded-xl bg-rose-100 text-rose-800 px-4 py-2 text-xs font-bold hover:bg-rose-200"
                >
                  Again (15m)
                </button>
                <button
                  onClick={() => handleReview("good")}
                  className="rounded-xl bg-amber-100 text-amber-900 px-4 py-2 text-xs font-bold hover:bg-amber-200"
                >
                  Good (1–3d)
                </button>
                <button
                  onClick={() => handleReview("easy")}
                  className="rounded-xl bg-emerald-100 text-emerald-900 px-4 py-2 text-xs font-bold hover:bg-emerald-200"
                >
                  Mastered (+5d)
                </button>
              </div>
            )}

            <button
              onClick={() => {
                setFlipped(false);
                setIdx((i) => (i + 1) % filteredCards.length);
              }}
              className="inline-flex items-center gap-1 rounded-xl border border-slate-200 px-3.5 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50"
            >
              Next
              <ArrowRight className="h-3.5 w-3.5" />
            </button>
          </div>
        </div>
      ) : (
        <div className="bg-white rounded-2xl border border-dashed border-slate-300 p-10 text-center space-y-3">
          <p className="text-sm text-slate-600">
            No flashcards in your <strong>{track.short_name}</strong> deck yet.
          </p>
          <p className="text-xs text-slate-500">
            Click <strong>AI Build 5 Cards</strong> to generate formatted cards instantly, click <strong>New Card</strong> to write your own, or save missed questions from CBT, Spotters &amp; OSCE!
          </p>
        </div>
      )}

      {/* All Cards Deck Overview */}
      {filteredCards.length > 1 && (
        <div className="bg-white rounded-2xl border border-slate-200 p-5 space-y-3 shadow-2xs">
          <div className="text-xs font-bold uppercase tracking-wider text-slate-500">
            All Cards in Deck ({filteredCards.length})
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {filteredCards.map((c, i) => (
              <div
                key={c.id}
                onClick={() => {
                  setIdx(i);
                  setFlipped(false);
                }}
                className={`cursor-pointer rounded-xl border p-3.5 space-y-1.5 transition-all ${
                  i === idx
                    ? "border-amber-400 bg-amber-50/50 ring-1 ring-amber-400/40"
                    : "border-slate-200 hover:border-slate-300 bg-slate-50/40"
                }`}
              >
                <div className="flex items-center justify-between gap-2 text-[10px]">
                  <span className="font-bold px-2 py-0.5 rounded-full bg-white border border-slate-200 text-amber-800">
                    {c.subject}
                  </span>
                  <span className="font-semibold text-slate-500">Lv.{c.ease_level}/5</span>
                </div>
                <div className="line-clamp-3">
                  <MarkdownRenderer content={c.front} className="text-xs" />
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
