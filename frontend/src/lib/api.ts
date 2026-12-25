import type {
  CbtCheckSingleResponse,
  CbtDifficulty,
  CbtMode,
  CbtQuestion,
  CbtStatsResponse,
  CbtSubmitResponse,
  ChatSessionSummary,
  DashboardData,
  ExamTrack,
  Flashcard,
  MentorBoardPostItem,
  MentorDirectChatMsg,
  MentorId,
  MentorScheduleData,
  MentorsOverviewData,
  MeqCase,
  MeqGradeResponse,
  OsceMessage,
  OsceScorecard,
  OsceStation,
  OsceStatsResponse,
  RagQueryResponse,
  SavedChatMessage,
  AvatarColor,
  CommunityChatMessage,
  CommunityUserCard,
  ConnectionRequestItem,
  SpotterCircuitSubmitResponse,
  SpotterGradeResponse,
  SpotterItem,
  SpotterStatsResponse,
  StudentFriendItem,
  StudentProfileDetails,
  StudyCallSession,
  StudyGroupItem,
  StudyStyle,
  TrackId,
  UploadedDoc,
  UserProfile,
  VoiceOsceStartResponse,
  VoiceOsceTranscriptResponse,
} from "./types";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

let authToken: string | null = null;

export function setAuthToken(token: string | null) {
  authToken = token;
  if (typeof window !== "undefined") {
    if (token) localStorage.setItem("medprep_ng_token", token);
    else localStorage.removeItem("medprep_ng_token");
  }
}

export function getStoredToken(): string | null {
  if (authToken) return authToken;
  if (typeof window !== "undefined") {
    authToken = localStorage.getItem("medprep_ng_token");
  }
  return authToken;
}

export function clearAuthToken() {
  authToken = null;
  if (typeof window !== "undefined") {
    localStorage.removeItem("medprep_ng_token");
  }
}

async function apiFetch<T>(path: string, init?: RequestInit): Promise<T> {
  const token = getStoredToken();
  const headers: Record<string, string> = {};
  if (!(init?.body instanceof FormData)) {
    headers["Content-Type"] = "application/json";
  }
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }
  const res = await fetch(`${API_URL}${path}`, {
    ...init,
    headers: { ...headers, ...(init?.headers as Record<string, string>) },
  });
  if (!res.ok) {
    const errText = await res.text().catch(() => res.statusText);
    let cleanMsg = errText || `Request failed (${res.status})`;
    try {
      const parsed = JSON.parse(errText);
      if (parsed && typeof parsed.detail === "string") cleanMsg = parsed.detail;
    } catch {
      // keep raw message
    }
    throw new Error(cleanMsg);
  }
  return res.json();
}

export const api = {
  health: () =>
    apiFetch<{
      status: string;
      orchestrator?: string;
      graphs?: string[];
      ai_provider: string;
      live_llm: boolean;
      models?: { sol: string; luna: string; embeddings: string };
      qdrant_mode: string;
      qdrant_collections: Record<string, number>;
    }>("/health"),

  register: async (payload: {
    email: string;
    full_name: string;
    password: string;
    active_track: TrackId;
    active_sub_track: string;
    school_or_country?: string;
  }) => {
    const res = await apiFetch<{ access_token: string; user: UserProfile }>("/api/auth/register", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    setAuthToken(res.access_token);
    return res;
  },

  login: async (email: string, password: string) => {
    const res = await apiFetch<{ access_token: string; user: UserProfile }>("/api/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password }),
    });
    setAuthToken(res.access_token);
    return res;
  },

  demoLogin: async () => {
    const res = await apiFetch<{ access_token: string; user: UserProfile }>("/api/auth/demo", {
      method: "POST",
    });
    setAuthToken(res.access_token);
    return res;
  },

  me: () => apiFetch<UserProfile>("/api/auth/me"),

  getProfile: () => apiFetch<StudentProfileDetails>("/api/auth/profile"),

  updateProfile: (payload: {
    full_name?: string;
    school_or_country?: string;
    graduation_year?: string;
    current_level?: string;
    target_specialty?: string;
    bio?: string;
    active_track?: TrackId;
    active_sub_track?: string;
    target_exam_date?: string;
    daily_question_goal?: number;
    study_hours_per_day?: number;
    preferred_study_style?: StudyStyle;
    avatar_color?: AvatarColor;
  }) =>
    apiFetch<UserProfile>("/api/auth/profile", {
      method: "PATCH",
      body: JSON.stringify(payload),
    }),

  changePassword: (current_password: string, new_password: string) =>
    apiFetch<{ status: string; message: string }>("/api/auth/change-password", {
      method: "POST",
      body: JSON.stringify({ current_password, new_password }),
    }),

  updateTrack: (active_track: TrackId, active_sub_track?: string) =>
    apiFetch<UserProfile>("/api/auth/track", {
      method: "PATCH",
      body: JSON.stringify({ active_track, active_sub_track }),
    }),

  updateStudyPlan: (payload: { target_exam_date?: string; daily_question_goal?: number }) =>
    apiFetch<UserProfile>("/api/auth/study-plan", {
      method: "PATCH",
      body: JSON.stringify(payload),
    }),

  getTracks: () => apiFetch<{ tracks: ExamTrack[] }>("/api/tracks"),

  getDashboard: (exam_track: TrackId, sub_track?: string) => {
    const params = new URLSearchParams({ exam_track });
    if (sub_track) params.set("sub_track", sub_track);
    return apiFetch<DashboardData>(`/api/analytics/dashboard?${params}`);
  },

  ragQuery: (payload: {
    question: string;
    exam_track: TrackId;
    sub_track?: string;
    subject?: string;
    include_personal_notes?: boolean;
    history?: { role: string; content: string }[];
    model_tier?: "auto" | "sol" | "luna";
  }) =>
    apiFetch<RagQueryResponse>("/api/rag/query", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  listChatSessions: (exam_track: TrackId) =>
    apiFetch<{ sessions: ChatSessionSummary[] }>(`/api/rag/sessions?exam_track=${exam_track}`),

  getChatSession: (sessionId: string) =>
    apiFetch<{ session: ChatSessionSummary; messages: SavedChatMessage[] }>(`/api/rag/sessions/${sessionId}`),

  deleteChatSession: (sessionId: string) =>
    apiFetch<{ deleted: boolean }>(`/api/rag/sessions/${sessionId}`, { method: "DELETE" }),

  ragStream: async (
    payload: {
      question: string;
      exam_track: TrackId;
      sub_track?: string;
      subject?: string;
      include_personal_notes?: boolean;
      history?: { role: string; content: string }[];
      model_tier?: "auto" | "sol" | "luna";
      session_id?: string | null;
    },
    onEvent: (evt: Record<string, unknown>) => void,
    signal?: AbortSignal
  ) => {
    const token = getStoredToken();
    const headers: Record<string, string> = { "Content-Type": "application/json" };
    if (token) headers["Authorization"] = `Bearer ${token}`;

    const res = await fetch(`${API_URL}/api/rag/stream`, {
      method: "POST",
      headers,
      body: JSON.stringify(payload),
      signal,
    });
    if (!res.ok || !res.body) {
      throw new Error(`Stream failed (${res.status})`);
    }
    const reader = res.body.getReader();
    const decoder = new TextDecoder("utf-8");
    let buffer = "";

    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      const parts = buffer.split("\n\n");
      buffer = parts.pop() || "";
      for (const part of parts) {
        const line = part.trim();
        if (!line.startsWith("data:")) continue;
        const jsonStr = line.slice(5).trim();
        if (!jsonStr) continue;
        try {
          onEvent(JSON.parse(jsonStr));
        } catch {
          // ignore malformed chunk
        }
      }
    }
  },

  uploadDocument: (form: FormData) =>
    apiFetch<UploadedDoc>("/api/rag/upload", {
      method: "POST",
      body: form,
    }),

  listDocuments: () => apiFetch<{ documents: UploadedDoc[] }>("/api/rag/documents"),

  deleteDocument: (docId: string) =>
    apiFetch<{ deleted: boolean }>(`/api/rag/documents/${docId}`, { method: "DELETE" }),

  getCbtStats: (exam_track: TrackId, sub_track?: string) => {
    const params = new URLSearchParams({ exam_track });
    if (sub_track) params.set("sub_track", sub_track);
    return apiFetch<CbtStatsResponse>(`/api/cbt/stats?${params}`);
  },

  getCbtQuestions: (
    exam_track: TrackId,
    opts?: {
      sub_track?: string;
      subject?: string;
      difficulty?: CbtDifficulty;
      mode?: CbtMode;
      limit?: number;
      auto_generate?: boolean;
    }
  ) => {
    const params = new URLSearchParams({
      exam_track,
      limit: String(opts?.limit ?? 10),
      mode: opts?.mode ?? "practice",
      auto_generate: String(opts?.auto_generate ?? false),
    });
    if (opts?.sub_track && opts.sub_track !== "all") params.set("sub_track", opts.sub_track);
    if (opts?.subject && opts.subject !== "all") params.set("subject", opts.subject);
    if (opts?.difficulty && opts.difficulty !== "all") params.set("difficulty", opts.difficulty);
    return apiFetch<{
      questions: CbtQuestion[];
      total: number;
      newly_generated: number;
      mode: string;
      difficulty: string;
    }>(`/api/cbt/questions?${params}`);
  },

  generateCbtSet: (payload: {
    exam_track: TrackId;
    sub_track?: string;
    subject?: string;
    difficulty: "foundation" | "clinical" | "hard";
    count: number;
    use_weaknesses?: boolean;
    include_personal_notes?: boolean;
  }) =>
    apiFetch<{ questions: CbtQuestion[]; generated_count: number; persisted_count: number }>(
      "/api/cbt/generate",
      {
        method: "POST",
        body: JSON.stringify(payload),
      }
    ),

  checkSingleCbt: (question_id: string, chosen_index: number) =>
    apiFetch<CbtCheckSingleResponse>("/api/cbt/check-single", {
      method: "POST",
      body: JSON.stringify({ question_id, chosen_index }),
    }),

  submitCbt: (payload: {
    exam_track: TrackId;
    sub_track?: string;
    duration_seconds: number;
    answers: Record<string, number>;
  }) =>
    apiFetch<CbtSubmitResponse>("/api/cbt/submit", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  explainCbt: (question_id: string, chosen_index?: number) =>
    apiFetch<{
      explanation: string;
      citations: { index: number; title: string; authority_label: string; snippet: string }[];
      nigeria_guideline_alerts: string[];
    }>("/api/cbt/explain", {
      method: "POST",
      body: JSON.stringify({ question_id, chosen_index }),
    }),

  getSpotterStats: (exam_track: TrackId) =>
    apiFetch<SpotterStatsResponse>(`/api/spotters/stats?exam_track=${exam_track}`),

  getSpotters: (
    exam_track: TrackId,
    opts?: { modality?: string; subject?: string; difficulty?: string; shuffle?: boolean; limit?: number }
  ) => {
    const params = new URLSearchParams({ exam_track });
    if (opts?.modality && opts.modality !== "all") params.set("modality", opts.modality);
    if (opts?.subject && opts.subject !== "all") params.set("subject", opts.subject);
    if (opts?.difficulty && opts.difficulty !== "all") params.set("difficulty", opts.difficulty);
    if (opts?.shuffle) params.set("shuffle", "true");
    if (opts?.limit) params.set("limit", String(opts.limit));
    return apiFetch<{ total_available: number; spotters: SpotterItem[] }>(`/api/spotters/items?${params}`);
  },

  gradeSpotter: (spotter_id: string, exam_track: TrackId, student_answer: string) =>
    apiFetch<SpotterGradeResponse>("/api/spotters/grade", {
      method: "POST",
      body: JSON.stringify({ spotter_id, exam_track, student_answer }),
    }),

  submitSpotterCircuit: (payload: {
    exam_track: TrackId;
    duration_seconds: number;
    answers: Record<string, string>;
  }) =>
    apiFetch<SpotterCircuitSubmitResponse>("/api/spotters/submit-circuit", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  getOsceStats: (exam_track: TrackId) =>
    apiFetch<OsceStatsResponse>(`/api/osce/stats?exam_track=${exam_track}`),

  getOsceStations: (
    exam_track: TrackId,
    opts?: { station_type?: string; subject?: string; difficulty?: string; circuit_size?: number }
  ) => {
    const params = new URLSearchParams({ exam_track });
    if (opts?.station_type && opts.station_type !== "all") params.set("station_type", opts.station_type);
    if (opts?.subject && opts.subject !== "all") params.set("subject", opts.subject);
    if (opts?.difficulty && opts.difficulty !== "all") params.set("difficulty", opts.difficulty);
    if (opts?.circuit_size) params.set("circuit_size", String(opts.circuit_size));
    return apiFetch<{ total_available: number; stations: OsceStation[] }>(`/api/osce/stations?${params}`);
  },

  startOsce: (station_id: string, exam_track: TrackId) =>
    apiFetch<{ session_id: string; station: OsceStation; transcript: OsceMessage[] }>("/api/osce/start", {
      method: "POST",
      body: JSON.stringify({ station_id, exam_track }),
    }),

  sendOsceMessage: (session_id: string, message: string) =>
    apiFetch<{ session_id: string; reply: OsceMessage; transcript: OsceMessage[] }>("/api/osce/message", {
      method: "POST",
      body: JSON.stringify({ session_id, message }),
    }),

  finishOsce: (session_id: string) =>
    apiFetch<OsceScorecard>("/api/osce/finish", {
      method: "POST",
      body: JSON.stringify({ session_id }),
    }),

  getVoiceOsceStatus: () =>
    apiFetch<{ enabled: boolean; realtime_model: string; provider: string }>("/api/osce/voice/status"),

  startVoiceOsce: (station_id: string, exam_track: TrackId) =>
    apiFetch<VoiceOsceStartResponse>("/api/osce/voice/start", {
      method: "POST",
      body: JSON.stringify({ station_id, exam_track }),
    }),

  greetVoiceOsce: (session_id: string) =>
    apiFetch<{ ok: boolean; status: string; greeted?: boolean }>(`/api/osce/voice/${session_id}/greet`, {
      method: "POST",
    }),

  getVoiceOsceTranscript: (session_id: string) =>
    apiFetch<VoiceOsceTranscriptResponse>(`/api/osce/voice/${session_id}/transcript`),

  finishVoiceOsce: (session_id: string, additional_notes?: string) =>
    apiFetch<OsceScorecard>(`/api/osce/voice/${session_id}/finish`, {
      method: "POST",
      body: JSON.stringify({ additional_notes: additional_notes || "" }),
    }),

  getMeqCases: (exam_track: TrackId, sub_track?: string) => {
    const params = new URLSearchParams({ exam_track });
    if (sub_track && sub_track !== "all") params.set("sub_track", sub_track);
    return apiFetch<{ cases: MeqCase[] }>(`/api/meq/cases?${params}`);
  },

  gradeMeq: (case_id: string, exam_track: TrackId, sub_track: string, answers: Record<string, string>) =>
    apiFetch<MeqGradeResponse>("/api/meq/grade", {
      method: "POST",
      body: JSON.stringify({ case_id, exam_track, sub_track, answers }),
    }),

  listFlashcards: (exam_track: TrackId) =>
    apiFetch<{ flashcards: Flashcard[] }>(`/api/analytics/flashcards?exam_track=${exam_track}`),

  createFlashcard: (payload: {
    exam_track: TrackId;
    subject: string;
    front: string;
    back: string;
    citation?: string;
  }) =>
    apiFetch<Flashcard>("/api/analytics/flashcards", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  reviewFlashcard: (card_id: string, rating: "again" | "good" | "easy") =>
    apiFetch<{ id: string; ease_level: number; review_count: number }>(
      `/api/analytics/flashcards/${card_id}/review`,
      {
        method: "POST",
        body: JSON.stringify({ rating }),
      }
    ),

  deleteFlashcard: (card_id: string) =>
    apiFetch<{ deleted: boolean; id: string }>(`/api/analytics/flashcards/${card_id}`, {
      method: "DELETE",
    }),

  generateFlashcards: (payload: {
    exam_track: TrackId;
    subject: string;
    topic?: string;
    count?: number;
  }) =>
    apiFetch<{ created_count: number; flashcards: Flashcard[] }>("/api/analytics/flashcards/generate", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  getMentorsOverview: (exam_track: TrackId) =>
    apiFetch<MentorsOverviewData>(`/api/mentors/overview?exam_track=${exam_track}`),

  triggerMentorCheckin: (agent_id: MentorId, exam_track: TrackId) =>
    apiFetch<{ post: MentorBoardPostItem }>(`/api/mentors/checkin/${agent_id}`, {
      method: "POST",
      body: JSON.stringify({ exam_track }),
    }),

  runMentorCouncil: (exam_track: TrackId, session_label?: string) =>
    apiFetch<{ briefing: Record<string, unknown>; discussion: MentorBoardPostItem[] }>(
      "/api/mentors/council/run",
      {
        method: "POST",
        body: JSON.stringify({ exam_track, session_label }),
      }
    ),

  postBoardNote: (exam_track: TrackId, content: string) =>
    apiFetch<{ student_post: MentorBoardPostItem; ada_reply: MentorBoardPostItem }>(
      "/api/mentors/board/note",
      {
        method: "POST",
        body: JSON.stringify({ exam_track, content }),
      }
    ),

  updateMentorSchedule: (payload: Partial<MentorScheduleData>) =>
    apiFetch<MentorScheduleData>("/api/mentors/schedule", {
      method: "PATCH",
      body: JSON.stringify(payload),
    }),

  getMentorDirectChat: (agent_id: MentorId, exam_track: TrackId) =>
    apiFetch<{ agent_id: MentorId; messages: MentorDirectChatMsg[] }>(
      `/api/mentors/chat/${agent_id}?exam_track=${exam_track}`
    ),

  clearMentorDirectChat: (agent_id: MentorId, exam_track: TrackId) =>
    apiFetch<{ cleared: boolean }>(`/api/mentors/chat/${agent_id}?exam_track=${exam_track}`, {
      method: "DELETE",
    }),

  streamMentorDirectChat: async (
    agent_id: MentorId,
    payload: { exam_track: TrackId; message: string },
    onEvent: (evt: Record<string, unknown>) => void,
    signal?: AbortSignal
  ) => {
    const token = getStoredToken();
    const headers: Record<string, string> = { "Content-Type": "application/json" };
    if (token) headers["Authorization"] = `Bearer ${token}`;

    const res = await fetch(`${API_URL}/api/mentors/chat/${agent_id}/stream`, {
      method: "POST",
      headers,
      body: JSON.stringify(payload),
      signal,
    });
    if (!res.ok || !res.body) {
      throw new Error(`Mentor chat failed (${res.status})`);
    }
    const reader = res.body.getReader();
    const decoder = new TextDecoder("utf-8");
    let buffer = "";

    while (true) {
      const { value, done } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      const parts = buffer.split("\n\n");
      buffer = parts.pop() || "";
      for (const part of parts) {
        const line = part.trim();
        if (!line.startsWith("data:")) continue;
        const jsonStr = line.slice(5).trim();
        if (!jsonStr) continue;
        try {
          onEvent(JSON.parse(jsonStr));
        } catch {
          // ignore
        }
      }
    }
  },

  // =========================================================================
  // STUDY COMMUNITY (STUDENT SEARCH, PARTNERS, STUDY GROUPS, CHAT & CALLS)
  // =========================================================================
  searchStudents: (opts?: { q?: string; exam_track?: string; limit?: number }) => {
    const params = new URLSearchParams();
    if (opts?.q) params.set("q", opts.q);
    if (opts?.exam_track && opts.exam_track !== "all") params.set("exam_track", opts.exam_track);
    if (opts?.limit) params.set("limit", String(opts.limit));
    return apiFetch<{ users: CommunityUserCard[]; total: number }>(`/api/community/users/search?${params}`);
  },

  getConnections: () =>
    apiFetch<{
      friends: StudentFriendItem[];
      incoming_requests: ConnectionRequestItem[];
      outgoing_requests: ConnectionRequestItem[];
    }>("/api/community/connections"),

  sendConnectionRequest: (target_user_id: string) =>
    apiFetch<{ connection_id: string; status: string; message: string }>("/api/community/connections/request", {
      method: "POST",
      body: JSON.stringify({ target_user_id }),
    }),

  respondConnectionRequest: (connection_id: string, action: "accept" | "decline") =>
    apiFetch<{ connection_id: string; status: string }>(`/api/community/connections/${connection_id}/respond`, {
      method: "POST",
      body: JSON.stringify({ action }),
    }),

  removeConnection: (connection_id: string) =>
    apiFetch<{ deleted: boolean }>(`/api/community/connections/${connection_id}`, {
      method: "DELETE",
    }),

  listStudyGroups: (opts?: { exam_track?: string; q?: string }) => {
    const params = new URLSearchParams();
    if (opts?.exam_track && opts.exam_track !== "all") params.set("exam_track", opts.exam_track);
    if (opts?.q) params.set("q", opts.q);
    return apiFetch<{ my_groups: StudyGroupItem[]; discover_groups: StudyGroupItem[] }>(
      `/api/community/groups?${params}`
    );
  },

  createStudyGroup: (payload: {
    name: string;
    description?: string;
    exam_track: TrackId;
    focus_subject?: string;
    is_public?: boolean;
    member_ids?: string[];
  }) =>
    apiFetch<StudyGroupItem>("/api/community/groups", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  joinStudyGroup: (group_id: string) =>
    apiFetch<{ joined: boolean; group_id: string }>(`/api/community/groups/${group_id}/join`, {
      method: "POST",
    }),

  inviteToStudyGroup: (group_id: string, user_ids: string[]) =>
    apiFetch<{ added_count: number; added_names: string[] }>(`/api/community/groups/${group_id}/invite`, {
      method: "POST",
      body: JSON.stringify({ user_ids }),
    }),

  leaveStudyGroup: (group_id: string) =>
    apiFetch<{ left: boolean; group_id: string }>(`/api/community/groups/${group_id}/leave`, {
      method: "POST",
    }),

  getCommunityMessages: (room_type: "dm" | "group", target_id: string, limit = 80) =>
    apiFetch<{
      room_id: string;
      room_type: "dm" | "group";
      room_title: string;
      messages: CommunityChatMessage[];
    }>(`/api/community/messages/${room_type}/${target_id}?limit=${limit}`),

  sendCommunityMessage: (room_type: "dm" | "group", target_id: string, content: string) =>
    apiFetch<CommunityChatMessage>(`/api/community/messages/${room_type}/${target_id}`, {
      method: "POST",
      body: JSON.stringify({ content }),
    }),

  joinStudyCall: (payload: {
    room_type: "dm" | "group";
    target_id: string;
    media_mode: "video" | "audio";
    notify_chat?: boolean;
  }) =>
    apiFetch<StudyCallSession>("/api/community/calls/join", {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  endStudyCall: (room_type: "dm" | "group", target_id: string) =>
    apiFetch<{ ended: boolean }>("/api/community/calls/end", {
      method: "POST",
      body: JSON.stringify({ room_type, target_id }),
    }),
};
