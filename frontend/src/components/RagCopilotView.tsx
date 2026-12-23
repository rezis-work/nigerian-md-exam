"use client";

import React, { useEffect, useRef, useState } from "react";
import {
  AlertCircle,
  BookmarkPlus,
  BookOpen,
  Check,
  Copy,
  FileUp,
  History,
  Loader2,
  MessageSquare,
  MessageSquarePlus,
  Moon,
  Paperclip,
  RefreshCw,
  Send,
  ShieldAlert,
  Sparkles,
  Square,
  Sun,
  Trash2,
  X,
  Zap,
} from "lucide-react";
import { api } from "@/lib/api";
import type {
  ChatSessionSummary,
  Citation,
  ExamTrack,
  ModelTier,
  SubTrack,
  UploadedDoc,
} from "@/lib/types";
import { MarkdownRenderer } from "@/components/MarkdownRenderer";

interface Props {
  track: ExamTrack;
  subTrack: SubTrack;
  initialSubject?: string;
  initialPrompt?: string;
  onInitialPromptConsumed?: () => void;
  onDocumentsChanged?: () => void;
}

interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  streaming?: boolean;
  statusText?: string;
  selectedTier?: string;
  selectedModel?: string;
  citations?: Citation[];
  nigeriaAlerts?: string[];
  safetyNotes?: string[];
  followUps?: string[];
  savedFlashcard?: boolean;
}

const AUTHORITY_SHORT_LABELS: Record<string, string> = {
  fmoh_nstg: "FMOH Guideline",
  ncdc: "NCDC Protocol",
  who_imci: "WHO / IMCI",
  mdcn_ethics: "MDCN Ethics",
  west_african_text: "West African Text",
  curated_note: "Curriculum Note",
  user_upload: "My Note",
};

const STARTER_CARDS: Record<
  string,
  { title: string; tag: string; prompt: string; modeHint: "deep" | "quick" }[]
> = {
  mdcn: [
    {
      title: "Severe Malaria Dosing (<20 kg Child)",
      tag: "FMOH Guideline",
      prompt:
        "What is the exact FMOH Nigeria first-line IV Artesunate regimen and post-parenteral plan for severe malaria in a 16kg child?",
      modeHint: "deep",
    },
    {
      title: "Eclampsia Pritchard MgSO4 & Antidote",
      tag: "O&G Emergency",
      prompt:
        "Give me a structured table of the Pritchard Magnesium Sulfate regimen, toxicity monitoring checks, and antidote for eclampsia in Nigeria.",
      modeHint: "deep",
    },
    {
      title: "NCDC Lassa Fever Protocol & IDSR",
      tag: "NCDC Outbreak",
      prompt: "Outline Lassa fever red flags, IV Ribavirin timing, and exact NCDC notification steps.",
      modeHint: "quick",
    },
    {
      title: "SAM Phase-1 Stabilization Traps",
      tag: "Paediatrics IMCI",
      prompt:
        "What interventions are strictly contraindicated during Phase 1 stabilization of Severe Acute Malnutrition and why?",
      modeHint: "deep",
    },
  ],
  mbbs: [
    {
      title: "Erb's vs Klumpke's Palsy (2nd MB)",
      tag: "Anatomy Viva",
      prompt:
        "Compare Erb-Duchenne palsy and Klumpke's palsy in a clean table (roots, muscles, deformity, Horner's syndrome) for 2nd MB viva.",
      modeHint: "quick",
    },
    {
      title: "G6PD Neonatal Jaundice Triggers",
      tag: "2nd MB Biochemistry",
      prompt:
        "Explain the biochemical role of G6PD in RBCs and list Nigerian household triggers causing neonatal haemolysis.",
      modeHint: "quick",
    },
    {
      title: "Typhoid Ileal Perforation Resuscitation",
      tag: "Final MB Surgery",
      prompt:
        "Walk me through the pre-operative resuscitation and surgical decision-making for Typhoid Ileal Perforation per Badoe.",
      modeHint: "deep",
    },
    {
      title: "HIV-TB Co-infection (TLD + Rifampicin)",
      tag: "Final MB Medicine",
      prompt:
        "Explain the NACA Nigeria TLD regimen, ART timing in pulmonary vs CNS TB, and exact Dolutegravir dose adjustment with Rifampicin.",
      modeHint: "deep",
    },
  ],
  primaries: [
    {
      title: "DKA Acid-Base & Winter's Formula",
      tag: "WACP Primary",
      prompt:
        "Walk through calculating Anion Gap and Winter's Formula for a DKA patient (pH 7.18, HCO3- 10, PaCO2 24, Na+ 138, Cl- 102).",
      modeHint: "deep",
    },
    {
      title: "Hesselbach's Triangle & Hernias",
      tag: "WACS Surgical",
      prompt:
        "State the boundaries of Hesselbach's triangle and compare anatomical coverings of direct vs indirect inguinal hernias.",
      modeHint: "quick",
    },
    {
      title: "Endemic Burkitt Lymphoma Pathology",
      tag: "NPMCN / WACP",
      prompt:
        "Explain the EBV/malaria pathogenesis, t(8;14) c-MYC mechanism, starry-sky histology, and tumour lysis syndrome risk in Burkitt lymphoma.",
      modeHint: "deep",
    },
    {
      title: "Organophosphate Toxicity Mechanism",
      tag: "Pharmacology",
      prompt:
        "Compare the receptor mechanisms of Atropine and Pralidoxime (2-PAM) and explain 'aging' in organophosphate poisoning.",
      modeHint: "deep",
    },
  ],
};

export function RagCopilotView({
  track,
  subTrack,
  initialSubject,
  initialPrompt,
  onInitialPromptConsumed,
  onDocumentsChanged,
}: Props) {
  // Persistent Chat Sessions State
  const [sessions, setSessions] = useState<ChatSessionSummary[]>([]);
  const [activeSessionId, setActiveSessionId] = useState<string | null>(null);
  const [loadingSession, setLoadingSession] = useState(false);
  const [showSessionsDrawer, setShowSessionsDrawer] = useState(true);

  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [subject, setSubject] = useState(initialSubject || "all");
  const [includePersonal, setIncludePersonal] = useState(true);
  const [modelTier, setModelTier] = useState<ModelTier>("auto");
  const [isStreaming, setIsStreaming] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Interactive Message UI State
  const [expandedCite, setExpandedCite] = useState<string | null>(null);
  const [copiedId, setCopiedId] = useState<string | null>(null);
  const [showInlineRefs, setShowInlineRefs] = useState(true);

  // Personal Study Notes Side Panel
  const [showNotesPanel, setShowNotesPanel] = useState(false);
  const [docs, setDocs] = useState<UploadedDoc[]>([]);
  const [uploading, setUploading] = useState(false);
  const [uploadTitle, setUploadTitle] = useState("");
  const [uploadSubject, setUploadSubject] = useState(subTrack.subjects[0] || "General");
  const [uploadFile, setUploadFile] = useState<File | null>(null);
  const [uploadMsg, setUploadMsg] = useState<string | null>(null);

  const scrollContainerRef = useRef<HTMLDivElement>(null);
  const abortRef = useRef<AbortController | null>(null);

  const loadDocs = async () => {
    try {
      const res = await api.listDocuments();
      setDocs(res.documents);
    } catch {
      // ignore
    }
  };

  const loadSessions = async () => {
    try {
      const res = await api.listChatSessions(track.id);
      setSessions(res.sessions);
    } catch {
      // ignore
    }
  };

  useEffect(() => {
    loadDocs();
  }, []);

  useEffect(() => {
    setSubject(initialSubject || "all");
    setUploadSubject(subTrack.subjects[0] || "General");
    setActiveSessionId(null);
    setMessages([]);
    loadSessions();
  }, [track.id, subTrack.id, initialSubject]);

  useEffect(() => {
    if (initialPrompt && !isStreaming) {
      const promptToRun = initialPrompt;
      onInitialPromptConsumed?.();
      sendMessage(promptToRun);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [initialPrompt]);

  useEffect(() => {
    const el = scrollContainerRef.current;
    if (el) {
      el.scrollTop = el.scrollHeight;
    }
  }, [messages]);

  const openSession = async (sessionId: string) => {
    if (isStreaming) return;
    setLoadingSession(true);
    setError(null);
    try {
      const res = await api.getChatSession(sessionId);
      setActiveSessionId(res.session.id);
      setMessages(
        res.messages.map((m) => ({
          id: m.id,
          role: m.role,
          content: m.content,
          selectedTier: m.selected_tier,
          selectedModel: m.selected_model,
          citations: m.citations || [],
          nigeriaAlerts: m.nigeria_alerts || [],
          safetyNotes: m.safety_notes || [],
          followUps: m.follow_ups || [],
        }))
      );
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Could not load conversation");
    } finally {
      setLoadingSession(false);
    }
  };

  const handleDeleteSession = async (e: React.MouseEvent, sessionId: string) => {
    e.stopPropagation();
    await api.deleteChatSession(sessionId);
    if (activeSessionId === sessionId) {
      setActiveSessionId(null);
      setMessages([]);
    }
    await loadSessions();
  };

  const startNewChat = () => {
    if (isStreaming) {
      abortRef.current?.abort();
    }
    setActiveSessionId(null);
    setMessages([]);
    setError(null);
  };

  const stopStreaming = () => {
    abortRef.current?.abort();
    abortRef.current = null;
    setIsStreaming(false);
    setMessages((prev) =>
      prev.map((m) =>
        m.streaming
          ? {
              ...m,
              streaming: false,
              statusText: undefined,
              content: m.content || "_Generation stopped._",
            }
          : m
      )
    );
  };

  const sendMessage = async (customText?: string, overrideTier?: ModelTier) => {
    const q = (customText ?? input).trim();
    if (!q || isStreaming) return;

    setError(null);
    if (!customText) setInput("");

    const userMsgId = crypto.randomUUID();
    const aiMsgId = crypto.randomUUID();
    const effectiveTier = overrideTier || modelTier;

    const historyPayload = messages
      .filter((m) => !m.streaming && m.content)
      .slice(-8)
      .map((m) => ({ role: m.role, content: m.content }));

    setMessages((prev) => [
      ...prev,
      { id: userMsgId, role: "user", content: q },
      {
        id: aiMsgId,
        role: "assistant",
        content: "",
        streaming: true,
        statusText: "Consulting Nigerian clinical guidelines & curriculum...",
      },
    ]);

    const controller = new AbortController();
    abortRef.current = controller;
    setIsStreaming(true);

    let resolvedSessionId = activeSessionId;

    try {
      await api.ragStream(
        {
          question: q,
          exam_track: track.id,
          sub_track: subTrack.id,
          subject: subject === "all" ? undefined : subject,
          include_personal_notes: includePersonal,
          history: historyPayload,
          model_tier: effectiveTier,
          session_id: activeSessionId,
        },
        (evt) => {
          const type = String(evt.type || "");
          if (type === "session") {
            const sid = String(evt.session_id || "");
            if (sid) {
              resolvedSessionId = sid;
              setActiveSessionId(sid);
            }
          } else if (type === "status") {
            setMessages((prev) =>
              prev.map((m) => (m.id === aiMsgId ? { ...m, statusText: String(evt.stage || "") } : m))
            );
          } else if (type === "meta") {
            setMessages((prev) =>
              prev.map((m) =>
                m.id === aiMsgId
                  ? {
                      ...m,
                      selectedTier: String(evt.selected_tier || "luna"),
                      selectedModel: String(evt.selected_model || ""),
                      citations: (evt.citations as Citation[]) || [],
                      nigeriaAlerts: (evt.nigeria_guideline_alerts as string[]) || [],
                    }
                  : m
              )
            );
          } else if (type === "token") {
            const chunk = String(evt.content || "");
            setMessages((prev) =>
              prev.map((m) =>
                m.id === aiMsgId ? { ...m, statusText: undefined, content: m.content + chunk } : m
              )
            );
          } else if (type === "done") {
            setMessages((prev) =>
              prev.map((m) =>
                m.id === aiMsgId
                  ? {
                      ...m,
                      streaming: false,
                      statusText: undefined,
                      safetyNotes: (evt.safety_notes as string[]) || [],
                      followUps: (evt.follow_up_suggestions as string[]) || [],
                      selectedTier: String(evt.selected_tier || m.selectedTier || "luna"),
                      selectedModel: String(evt.selected_model || evt.provider || m.selectedModel || ""),
                    }
                  : m
              )
            );
          }
        },
        controller.signal
      );

      if (resolvedSessionId) {
        await loadSessions();
      }
    } catch (e: unknown) {
      if ((e as Error)?.name === "AbortError") {
        return;
      }
      const msg = e instanceof Error ? e.message : "Could not complete response";
      setError(msg);
      setMessages((prev) =>
        prev.map((m) =>
          m.id === aiMsgId
            ? {
                ...m,
                streaming: false,
                statusText: undefined,
                content: m.content || "Sorry, there was a brief connection issue. Please try again.",
              }
            : m
        )
      );
    } finally {
      abortRef.current = null;
      setIsStreaming(false);
    }
  };

  const handleRegenerate = () => {
    if (isStreaming || messages.length < 2) return;
    const lastUser = [...messages].reverse().find((m) => m.role === "user");
    if (!lastUser) return;
    sendMessage(lastUser.content);
  };

  const handleCopy = (id: string, text: string) => {
    navigator.clipboard.writeText(text);
    setCopiedId(id);
    setTimeout(() => setCopiedId(null), 1800);
  };

  const handleSaveFlashcard = async (msg: ChatMessage, idx: number) => {
    const prevUser = [...messages.slice(0, idx)].reverse().find((m) => m.role === "user");
    const front = prevUser?.content || "High-Yield Nigerian Medical Concept";
    const subj = msg.citations?.[0]?.subject || subTrack.subjects[0] || "General";
    await api.createFlashcard({
      exam_track: track.id,
      subject: subj,
      front,
      back: msg.content.slice(0, 1200),
      citation: msg.citations?.[0]?.title || "MedPrep NG Clinical Tutor",
    });
    setMessages((prev) => prev.map((m) => (m.id === msg.id ? { ...m, savedFlashcard: true } : m)));
    onDocumentsChanged?.();
  };

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!uploadFile) return;
    setUploading(true);
    setUploadMsg(null);
    try {
      const fd = new FormData();
      fd.append("file", uploadFile);
      fd.append("title", uploadTitle.trim() || uploadFile.name);
      fd.append("exam_tracks", track.id);
      fd.append("subject", uploadSubject);
      fd.append("source_authority", "user_upload");
      const doc = await api.uploadDocument(fd);
      setUploadMsg(`Added "${doc.title}" to your personal study library.`);
      setUploadTitle("");
      setUploadFile(null);
      await loadDocs();
      onDocumentsChanged?.();
    } catch (err: unknown) {
      setUploadMsg(err instanceof Error ? err.message : "Upload failed");
    } finally {
      setUploading(false);
    }
  };

  const handleDeleteDoc = async (docId: string) => {
    await api.deleteDocument(docId);
    await loadDocs();
    onDocumentsChanged?.();
  };

  const renderModeBadge = (tier?: string, model?: string) => {
    const isSol = tier === "sol" || (model || "").includes("sol");
    if (isSol) {
      return (
        <span className="inline-flex items-center gap-1 rounded-full bg-amber-50 border border-amber-200 px-2.5 py-0.5 text-[11px] font-semibold text-amber-800">
          <Sun className="h-3 w-3 text-amber-500" />
          Deep Clinical Reasoning
        </span>
      );
    }
    return (
      <span className="inline-flex items-center gap-1 rounded-full bg-indigo-50 border border-indigo-200 px-2.5 py-0.5 text-[11px] font-semibold text-indigo-800">
        <Moon className="h-3 w-3 text-indigo-500" />
        Quick Clinical Recall
      </span>
    );
  };

  const starters = STARTER_CARDS[track.id] || STARTER_CARDS.mdcn;

  return (
    <div className="flex gap-4 h-[calc(100vh-195px)] min-h-[600px]">
      {/* LEFT PERSISTENT STUDY SESSIONS SIDEBAR */}
      {showSessionsDrawer && (
        <aside className="hidden md:flex w-64 shrink-0 flex-col bg-white rounded-2xl border border-slate-200/90 shadow-xs overflow-hidden">
          <div className="p-3 border-b border-slate-100">
            <button
              onClick={startNewChat}
              className="w-full inline-flex items-center justify-center gap-2 rounded-xl bg-emerald-600 px-3.5 py-2.5 text-xs font-bold text-white hover:bg-emerald-700 transition-colors shadow-2xs"
            >
              <MessageSquarePlus className="h-4 w-4" />
              New Study Chat
            </button>
          </div>
          <div className="flex-1 overflow-y-auto p-2.5 space-y-1">
            <div className="px-2 py-1 text-[10px] font-bold uppercase tracking-wider text-slate-400">
              Saved {track.short_name} Sessions ({sessions.length})
            </div>
            {sessions.length === 0 ? (
              <div className="px-2 py-6 text-center text-xs text-slate-400">
                Your study chats will automatically save here so you can pick up right where you left off.
              </div>
            ) : (
              sessions.map((s) => {
                const isActive = s.id === activeSessionId;
                return (
                  <div
                    key={s.id}
                    onClick={() => openSession(s.id)}
                    className={`group flex items-start justify-between gap-2 rounded-xl px-2.5 py-2 text-xs cursor-pointer transition-all ${
                      isActive
                        ? "bg-emerald-50 text-emerald-950 font-semibold border border-emerald-200"
                        : "text-slate-700 hover:bg-slate-50 border border-transparent"
                    }`}
                  >
                    <div className="flex items-start gap-2 min-w-0">
                      <MessageSquare
                        className={`h-3.5 w-3.5 mt-0.5 shrink-0 ${
                          isActive ? "text-emerald-600" : "text-slate-400"
                        }`}
                      />
                      <div className="min-w-0">
                        <div className="truncate leading-snug">{s.title}</div>
                        <div className="text-[10px] text-slate-400 mt-0.5">
                          {s.message_count} {s.message_count === 1 ? "message" : "messages"}
                        </div>
                      </div>
                    </div>
                    <button
                      onClick={(e) => handleDeleteSession(e, s.id)}
                      className="opacity-0 group-hover:opacity-100 p-1 rounded text-slate-400 hover:text-rose-600 transition-opacity"
                      title="Delete session"
                    >
                      <Trash2 className="h-3 w-3" />
                    </button>
                  </div>
                );
              })
            )}
          </div>
        </aside>
      )}

      {/* MAIN CONVERSATIONAL CLINICAL TUTOR WORKSPACE */}
      <div className="flex-1 flex flex-col bg-white rounded-2xl border border-slate-200/90 shadow-xs overflow-hidden">
        {/* Top Chat Toolbar */}
        <div className="px-4 sm:px-5 py-3 border-b border-slate-100 bg-gradient-to-r from-slate-50/90 to-white flex flex-wrap items-center justify-between gap-2.5">
          <div className="flex items-center gap-2.5">
            <button
              onClick={() => setShowSessionsDrawer((v) => !v)}
              className="hidden md:inline-flex p-2 rounded-xl border border-slate-200 bg-white text-slate-600 hover:bg-slate-50"
              title="Toggle saved sessions"
            >
              <History className="h-4 w-4" />
            </button>
            <div className="h-8 w-8 rounded-xl bg-gradient-to-br from-emerald-600 to-teal-700 text-white flex items-center justify-center shadow-2xs">
              <Sparkles className="h-4 w-4" />
            </div>
            <div>
              <div className="text-sm font-bold text-slate-900 leading-tight">
                AI Clinical Study Tutor
              </div>
              <div className="text-[11px] text-slate-500">
                {track.short_name} • {subTrack.name} • FMOH & NCDC Guidelines
              </div>
            </div>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            {/* Clean Response Depth Selector (Auto / Quick / Deep) */}
            <div className="inline-flex items-center rounded-xl bg-slate-100 p-0.5 border border-slate-200 text-[11px] font-semibold">
              <button
                onClick={() => setModelTier("auto")}
                className={`inline-flex items-center gap-1 rounded-lg px-2.5 py-1 transition-all ${
                  modelTier === "auto"
                    ? "bg-white text-slate-900 shadow-2xs"
                    : "text-slate-600 hover:text-slate-900"
                }`}
                title="Automatically adapts depth to your exam level and question complexity"
              >
                <Zap className="h-3 w-3 text-emerald-600" />
                Auto
              </button>
              <button
                onClick={() => setModelTier("luna")}
                className={`inline-flex items-center gap-1 rounded-lg px-2.5 py-1 transition-all ${
                  modelTier === "luna"
                    ? "bg-indigo-600 text-white shadow-2xs"
                    : "text-slate-600 hover:text-slate-900"
                }`}
                title="Fast concise answers & bedside mnemonics"
              >
                <Moon className="h-3 w-3" />
                Quick
              </button>
              <button
                onClick={() => setModelTier("sol")}
                className={`inline-flex items-center gap-1 rounded-lg px-2.5 py-1 transition-all ${
                  modelTier === "sol"
                    ? "bg-amber-500 text-white shadow-2xs"
                    : "text-slate-600 hover:text-slate-900"
                }`}
                title="In-depth clinical reasoning, protocols & differentials"
              >
                <Sun className="h-3 w-3" />
                Deep
              </button>
            </div>

            {/* Subject Filter */}
            <select
              value={subject}
              onChange={(e) => setSubject(e.target.value)}
              className="text-xs rounded-xl border border-slate-200 px-2.5 py-1.5 bg-white text-slate-700 font-medium"
            >
              <option value="all">All Subjects</option>
              {subTrack.subjects.map((s) => (
                <option key={s} value={s}>
                  {s}
                </option>
              ))}
            </select>

            {/* Inline Source Numbers Toggle */}
            <button
              type="button"
              onClick={() => setShowInlineRefs((v) => !v)}
              className={`inline-flex items-center gap-1.5 rounded-xl border px-2.5 py-1.5 text-[11px] font-semibold transition-colors ${
                showInlineRefs
                  ? "bg-emerald-50 border-emerald-200 text-emerald-800 hover:bg-emerald-100"
                  : "bg-white border-slate-200 text-slate-500 hover:bg-slate-50 hover:text-slate-700"
              }`}
              title="Show or hide clickable source numbers inside answers (sources still appear below every answer)"
            >
              <span className="inline-flex items-center justify-center rounded bg-white/80 border border-current/20 px-1 text-[9.5px] font-bold">
                1
              </span>
              {showInlineRefs ? "Refs On" : "Refs Hidden"}
            </button>

            {/* School Notes Drawer Toggle */}
            <button
              onClick={() => setShowNotesPanel((v) => !v)}
              className={`inline-flex items-center gap-1.5 rounded-xl border px-3 py-1.5 text-xs font-semibold transition-colors ${
                showNotesPanel
                  ? "bg-sky-600 border-sky-600 text-white"
                  : "bg-white border-slate-200 text-slate-700 hover:bg-slate-50"
              }`}
            >
              <BookOpen className="h-3.5 w-3.5" />
              My Notes ({docs.length})
            </button>

            {/* Mobile New Chat */}
            {messages.length > 0 && (
              <button
                onClick={startNewChat}
                className="md:hidden inline-flex items-center gap-1 rounded-xl border border-slate-200 bg-white px-2.5 py-1.5 text-xs font-semibold text-slate-600 hover:bg-slate-50"
              >
                <MessageSquarePlus className="h-3.5 w-3.5" />
                New
              </button>
            )}
          </div>
        </div>

        {/* Scrollable Chat Stream */}
        <div
          ref={scrollContainerRef}
          className="flex-1 overflow-y-auto px-4 sm:px-6 py-5 space-y-6 bg-gradient-to-b from-slate-50/40 to-white"
        >
          {loadingSession ? (
            <div className="h-full flex flex-col items-center justify-center text-slate-500 text-xs gap-2">
              <Loader2 className="h-6 w-6 animate-spin text-emerald-600" />
              Loading saved study session...
            </div>
          ) : messages.length === 0 ? (
            /* WELCOME HERO INSIDE CHAT */
            <div className="max-w-3xl mx-auto py-6 space-y-6">
              <div className="text-center space-y-2">
                <div className="inline-flex items-center gap-2 rounded-full bg-emerald-50 border border-emerald-200 px-3.5 py-1 text-xs font-semibold text-emerald-800">
                  <Sparkles className="h-3.5 w-3.5" />
                  Grounded in Nigerian FMOH, NCDC & Teaching Hospital Standards
                </div>
                <h2 className="text-2xl font-extrabold text-slate-900 tracking-tight">
                  What topic should we master for {track.short_name}?
                </h2>
                <p className="text-sm text-slate-500 max-w-xl mx-auto">
                  Ask clinical scenarios, drug doses, differentials, or follow-ups naturally. Conversations are automatically saved to your study history.
                </p>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                {starters.map((card) => (
                  <button
                    key={card.title}
                    onClick={() => sendMessage(card.prompt)}
                    className="group text-left rounded-2xl border border-slate-200 bg-white p-4 hover:border-emerald-400 hover:shadow-sm transition-all"
                  >
                    <div className="flex items-center justify-between mb-1.5">
                      <span className="text-[11px] font-bold text-emerald-700">{card.tag}</span>
                      {card.modeHint === "deep" ? (
                        <span className="inline-flex items-center gap-1 text-[10px] font-semibold text-amber-700 bg-amber-50 px-2 py-0.5 rounded-full">
                          <Sun className="h-3 w-3" /> Deep
                        </span>
                      ) : (
                        <span className="inline-flex items-center gap-1 text-[10px] font-semibold text-indigo-700 bg-indigo-50 px-2 py-0.5 rounded-full">
                          <Moon className="h-3 w-3" /> Quick
                        </span>
                      )}
                    </div>
                    <div className="font-bold text-sm text-slate-900 group-hover:text-emerald-800">
                      {card.title}
                    </div>
                    <p className="text-xs text-slate-500 mt-1 line-clamp-2">{card.prompt}</p>
                  </button>
                ))}
              </div>
            </div>
          ) : (
            <div className="max-w-3xl mx-auto space-y-6">
              {messages.map((msg, mIdx) =>
                msg.role === "user" ? (
                  <div key={msg.id} className="flex justify-end">
                    <div className="max-w-[82%] rounded-2xl rounded-tr-sm bg-slate-900 text-white px-4 py-3 text-sm leading-relaxed shadow-xs">
                      {msg.content}
                    </div>
                  </div>
                ) : (
                  <div key={msg.id} className="flex items-start gap-3">
                    <div className="h-8 w-8 rounded-xl bg-emerald-100 text-emerald-800 border border-emerald-200 flex items-center justify-center shrink-0 mt-0.5">
                      <Sparkles className="h-4 w-4" />
                    </div>

                    <div className="flex-1 min-w-0 space-y-3">
                      {/* Clean Mode Badge */}
                      <div className="flex flex-wrap items-center gap-2">
                        {renderModeBadge(msg.selectedTier, msg.selectedModel)}
                        {msg.streaming && (
                          <span className="inline-flex items-center gap-1.5 text-[11px] font-medium text-emerald-700">
                            <span className="h-1.5 w-1.5 rounded-full bg-emerald-500 animate-ping" />
                            Writing...
                          </span>
                        )}
                      </div>

                      {/* Live Thinking Status before first token */}
                      {msg.statusText && !msg.content && (
                        <div className="inline-flex items-center gap-2 rounded-xl bg-emerald-50 border border-emerald-200 px-3.5 py-2.5 text-xs font-medium text-emerald-800">
                          <Loader2 className="h-3.5 w-3.5 animate-spin" />
                          {msg.statusText}
                        </div>
                      )}

                      {/* Rich Clinical Response Card */}
                      {msg.content && (
                        <div className="rounded-2xl border border-slate-200/80 bg-white px-5 py-4 shadow-2xs">
                          <div className={msg.streaming ? "streaming-cursor" : ""}>
                            <MarkdownRenderer
                              content={msg.content}
                              citations={msg.citations}
                              showInlineCitations={showInlineRefs}
                              onCitationClick={(num) => {
                                const citeKey = `${msg.id}-${num}`;
                                setExpandedCite((prev) => (prev === citeKey ? null : citeKey));
                                requestAnimationFrame(() => {
                                  document
                                    .getElementById(`cite-strip-${msg.id}`)
                                    ?.scrollIntoView({ behavior: "smooth", block: "nearest" });
                                });
                              }}
                            />
                          </div>
                        </div>
                      )}

                      {/* Nigeria Clinical Guideline Callout */}
                      {!msg.streaming && msg.nigeriaAlerts && msg.nigeriaAlerts.length > 0 && (
                        <div className="rounded-xl border border-amber-300/90 bg-amber-50/90 px-4 py-3 space-y-1">
                          <div className="flex items-center gap-1.5 text-[11px] font-bold text-amber-900 uppercase tracking-wide">
                            <ShieldAlert className="h-3.5 w-3.5 text-amber-700" />
                            Nigerian Clinical Guideline Note
                          </div>
                          {msg.nigeriaAlerts.map((a, idx) => (
                            <p key={idx} className="text-xs text-amber-950/90 leading-relaxed">
                              {a}
                            </p>
                          ))}
                        </div>
                      )}

                      {/* Safety Reminders */}
                      {!msg.streaming && msg.safetyNotes && msg.safetyNotes.length > 0 && (
                        <div className="rounded-xl bg-rose-50 border border-rose-200 px-3.5 py-2.5 text-xs text-rose-900 space-y-1">
                          {msg.safetyNotes.map((sn, i) => (
                            <div key={i} className="font-medium">
                              ⚠️ {sn}
                            </div>
                          ))}
                        </div>
                      )}

                      {/* Interactive Reference Sources Strip */}
                      {!msg.streaming && msg.citations && msg.citations.length > 0 && (
                        <div id={`cite-strip-${msg.id}`} className="space-y-2 pt-0.5">
                          <div className="text-[10px] font-bold uppercase tracking-wider text-slate-400">
                            Reference Sources (Click any badge to inspect excerpt)
                          </div>
                          <div className="flex flex-wrap gap-1.5">
                            {msg.citations.map((c) => {
                              const citeKey = `${msg.id}-${c.index}`;
                              const open = expandedCite === citeKey;
                              const label =
                                c.owner_id !== "global"
                                  ? "My Note"
                                  : AUTHORITY_SHORT_LABELS[c.source_authority] || "Clinical Reference";
                              return (
                                <button
                                  key={citeKey}
                                  onClick={() => setExpandedCite(open ? null : citeKey)}
                                  className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-[11px] font-medium transition-all ${
                                    open
                                      ? "bg-emerald-600 border-emerald-600 text-white"
                                      : "bg-slate-50 border-slate-200 text-slate-700 hover:border-emerald-300 hover:bg-emerald-50"
                                  }`}
                                >
                                  <span className="font-bold">[{c.index}]</span>
                                  <span className="truncate max-w-[180px]">{c.title}</span>
                                  <span
                                    className={`text-[10px] px-1.5 py-0.2 rounded-full ${
                                      open ? "bg-emerald-700 text-emerald-50" : "bg-white text-slate-500 border border-slate-200"
                                    }`}
                                  >
                                    {label}
                                  </span>
                                </button>
                              );
                            })}
                          </div>

                          {/* Expanded Reference Excerpt */}
                          {msg.citations.map((c) => {
                            const citeKey = `${msg.id}-${c.index}`;
                            if (expandedCite !== citeKey) return null;
                            return (
                              <div
                                key={`panel-${citeKey}`}
                                className="rounded-xl border border-emerald-200 bg-emerald-50/60 p-3.5 text-xs space-y-1"
                              >
                                <div className="flex items-center justify-between gap-2">
                                  <span className="font-bold text-emerald-950">
                                    [{c.index}] {c.title}
                                  </span>
                                  <span className="text-[10px] font-semibold text-emerald-700 shrink-0">
                                    {c.authority_label}
                                  </span>
                                </div>
                                <p className="text-slate-700 leading-relaxed">{c.snippet}</p>
                              </div>
                            );
                          })}
                        </div>
                      )}

                      {/* Action Toolbar (Copy, Save Flashcard, Regenerate) */}
                      {!msg.streaming && msg.content && (
                        <div className="space-y-2.5 pt-0.5">
                          <div className="flex flex-wrap items-center gap-2 text-[11px] text-slate-500">
                            <button
                              onClick={() => handleCopy(msg.id, msg.content)}
                              className="inline-flex items-center gap-1 rounded-lg px-2 py-1 hover:bg-slate-100 hover:text-slate-800"
                            >
                              {copiedId === msg.id ? (
                                <Check className="h-3.5 w-3.5 text-emerald-600" />
                              ) : (
                                <Copy className="h-3.5 w-3.5" />
                              )}
                              {copiedId === msg.id ? "Copied" : "Copy"}
                            </button>

                            <button
                              onClick={() => handleSaveFlashcard(msg, mIdx)}
                              disabled={msg.savedFlashcard}
                              className="inline-flex items-center gap-1 rounded-lg px-2 py-1 hover:bg-amber-50 hover:text-amber-800 disabled:text-emerald-700"
                            >
                              <BookmarkPlus className="h-3.5 w-3.5" />
                              {msg.savedFlashcard ? "Saved to Flashcards" : "Save Flashcard"}
                            </button>

                            {mIdx === messages.length - 1 && (
                              <button
                                onClick={handleRegenerate}
                                className="inline-flex items-center gap-1 rounded-lg px-2 py-1 hover:bg-slate-100 hover:text-slate-800"
                              >
                                <RefreshCw className="h-3.5 w-3.5" />
                                Regenerate
                              </button>
                            )}
                          </div>

                          {/* Smart Follow-Up Chips */}
                          {mIdx === messages.length - 1 && msg.followUps && msg.followUps.length > 0 && (
                            <div className="flex flex-wrap gap-1.5">
                              {msg.followUps.map((fu) => (
                                <button
                                  key={fu}
                                  onClick={() => sendMessage(fu)}
                                  className="text-xs rounded-full border border-emerald-200 bg-emerald-50/70 px-3 py-1.5 text-emerald-900 hover:bg-emerald-100 transition-colors"
                                >
                                  ↳ {fu}
                                </button>
                              ))}
                            </div>
                          )}
                        </div>
                      )}
                    </div>
                  </div>
                )
              )}
            </div>
          )}
        </div>

        {/* Error Strip */}
        {error && (
          <div className="mx-4 mb-2 rounded-xl bg-rose-50 border border-rose-200 px-3.5 py-2 text-xs text-rose-700 flex items-center justify-between">
            <span className="inline-flex items-center gap-1.5">
              <AlertCircle className="h-4 w-4" />
              {error}
            </span>
            <button onClick={() => setError(null)}>
              <X className="h-3.5 w-3.5" />
            </button>
          </div>
        )}

        {/* Sticky Bottom Composer */}
        <div className="p-3.5 sm:p-4 border-t border-slate-200 bg-white">
          <div className="max-w-3xl mx-auto">
            <div className="rounded-2xl border border-slate-300 bg-slate-50/60 focus-within:bg-white focus-within:border-emerald-500 focus-within:ring-2 focus-within:ring-emerald-500/20 transition-all p-2">
              <textarea
                rows={2}
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === "Enter" && !e.shiftKey) {
                    e.preventDefault();
                    sendMessage();
                  }
                }}
                placeholder={`Ask anything for ${track.short_name} (${subTrack.name})... drug doses, differentials, exam traps, or follow-ups`}
                className="w-full resize-none bg-transparent px-2.5 py-1 text-sm text-slate-900 placeholder:text-slate-400 focus:outline-none"
              />
              <div className="flex items-center justify-between pt-1.5 px-1.5">
                <div className="flex items-center gap-3 text-[11px] text-slate-500">
                  <button
                    type="button"
                    onClick={() => setShowNotesPanel(true)}
                    className="inline-flex items-center gap-1 hover:text-sky-700 font-medium"
                  >
                    <Paperclip className="h-3.5 w-3.5" />
                    Attach Lecture PDF
                  </button>
                  <label className="inline-flex items-center gap-1.5 cursor-pointer">
                    <input
                      type="checkbox"
                      checked={includePersonal}
                      onChange={(e) => setIncludePersonal(e.target.checked)}
                      className="rounded border-slate-300 text-emerald-600"
                    />
                    Include My Notes
                  </label>
                </div>

                {isStreaming ? (
                  <button
                    onClick={stopStreaming}
                    className="inline-flex items-center gap-1.5 rounded-xl bg-slate-900 px-4 py-2 text-xs font-bold text-white hover:bg-slate-800 shadow-2xs transition-all"
                  >
                    <Square className="h-3 w-3 fill-current" />
                    Stop
                  </button>
                ) : (
                  <button
                    onClick={() => sendMessage()}
                    disabled={!input.trim()}
                    className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-600 px-4 py-2 text-xs font-bold text-white hover:bg-emerald-700 disabled:opacity-45 shadow-2xs transition-all"
                  >
                    <Send className="h-3.5 w-3.5" />
                    Send
                  </button>
                )}
              </div>
            </div>
            <div className="mt-1.5 text-center text-[10px] text-slate-400">
              Grounded in FMOH Nigeria, NCDC & curriculum references • Always verify doses clinically before bedside use
            </div>
          </div>
        </div>
      </div>

      {/* COLLAPSIBLE PERSONAL LECTURE NOTES PANEL */}
      {showNotesPanel && (
        <div className="w-full lg:w-80 shrink-0 bg-white rounded-2xl border border-slate-200 shadow-xs p-5 flex flex-col gap-4 overflow-y-auto">
          <div className="flex items-center justify-between">
            <h3 className="font-bold text-sm text-slate-900 flex items-center gap-2">
              <FileUp className="h-4 w-4 text-sky-600" />
              My Lecture Notes & PDFs
            </h3>
            <button
              onClick={() => setShowNotesPanel(false)}
              className="p-1 rounded-lg text-slate-400 hover:bg-slate-100 hover:text-slate-700"
            >
              <X className="h-4 w-4" />
            </button>
          </div>
          <p className="text-xs text-slate-500 leading-relaxed">
            Upload UCH, LUTH, UNTH, ABU, or personal lecture slides and handouts into your private study library.
          </p>

          <form onSubmit={handleUpload} className="space-y-3">
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Note Title</label>
              <input
                type="text"
                value={uploadTitle}
                onChange={(e) => setUploadTitle(e.target.value)}
                placeholder="e.g., LUTH Paediatrics Handout"
                className="w-full rounded-xl border border-slate-300 px-3 py-2 text-xs"
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">Subject</label>
              <select
                value={uploadSubject}
                onChange={(e) => setUploadSubject(e.target.value)}
                className="w-full rounded-xl border border-slate-300 px-3 py-2 text-xs bg-white"
              >
                {subTrack.subjects.map((s) => (
                  <option key={s} value={s}>
                    {s}
                  </option>
                ))}
                <option value="General">General</option>
              </select>
            </div>
            <div>
              <label className="block text-xs font-medium text-slate-700 mb-1">File (.pdf, .txt, .md)</label>
              <input
                type="file"
                accept=".pdf,.txt,.md"
                onChange={(e) => setUploadFile(e.target.files?.[0] || null)}
                className="w-full text-xs text-slate-600 file:mr-2 file:rounded-lg file:border-0 file:bg-sky-50 file:px-3 file:py-1.5 file:text-xs file:font-semibold file:text-sky-700 hover:file:bg-sky-100"
              />
            </div>
            <button
              type="submit"
              disabled={!uploadFile || uploading}
              className="w-full inline-flex items-center justify-center gap-2 rounded-xl bg-sky-600 px-4 py-2 text-xs font-semibold text-white hover:bg-sky-700 disabled:opacity-50"
            >
              {uploading ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <FileUp className="h-3.5 w-3.5" />}
              Add to My Study Library
            </button>
          </form>

          {uploadMsg && (
            <div className="rounded-xl bg-emerald-50 border border-emerald-200 p-2.5 text-xs text-emerald-800">
              {uploadMsg}
            </div>
          )}

          <div className="pt-2 border-t border-slate-100 flex-1">
            <div className="text-xs font-bold text-slate-700 mb-2">
              Saved Lecture Notes ({docs.length})
            </div>
            {docs.length === 0 ? (
              <p className="text-xs text-slate-400">No personal notes uploaded yet.</p>
            ) : (
              <div className="space-y-2">
                {docs.map((d) => (
                  <div
                    key={d.id}
                    className="flex items-center justify-between gap-2 rounded-xl border border-slate-100 bg-slate-50 p-2.5 text-xs"
                  >
                    <div className="min-w-0">
                      <div className="font-semibold text-slate-800 truncate">{d.title}</div>
                      <div className="text-[11px] text-slate-500">{d.subject} • Ready to study</div>
                    </div>
                    <button
                      onClick={() => handleDeleteDoc(d.id)}
                      className="p-1.5 text-slate-400 hover:text-rose-600"
                      title="Remove note"
                    >
                      <Trash2 className="h-3.5 w-3.5" />
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
