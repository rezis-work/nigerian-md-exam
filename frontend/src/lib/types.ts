export type TrackId = "mdcn" | "mbbs" | "primaries";

export type ModuleId =
  | "dashboard"
  | "mentors"
  | "cbt"
  | "spotter"
  | "osce"
  | "meq"
  | "copilot"
  | "flashcards"
  | "community"
  | "profile";

export interface SubTrack {
  id: string;
  name: string;
  description: string;
  subjects: string[];
}

export interface ExamTrack {
  id: TrackId;
  name: string;
  short_name: string;
  tagline: string;
  body: string;
  frequency: string;
  pass_mark: number;
  accent: string;
  format_summary: string[];
  enabled_modules: ModuleId[];
  sub_tracks: SubTrack[];
}

export type AvatarColor = "emerald" | "sky" | "indigo" | "amber" | "rose" | "teal";
export type StudyStyle = "balanced" | "case_based" | "rapid_drill" | "deep_concepts";

export interface UserProfile {
  id: string;
  email: string;
  full_name: string;
  role?: string;
  is_demo?: boolean;
  active_track: TrackId;
  active_sub_track: string;
  school_or_country: string;
  target_exam_date?: string;
  daily_question_goal?: number;
  bio?: string;
  graduation_year?: string;
  current_level?: string;
  target_specialty?: string;
  study_hours_per_day?: number;
  preferred_study_style?: StudyStyle;
  avatar_color?: AvatarColor;
  created_at?: string | null;
}

export interface StudentProfileDetails {
  user: UserProfile;
  profile_completeness: number;
  rank: {
    level: number;
    title: string;
    next_milestone: string;
    xp: number;
  };
  stats: {
    total_attempts: number;
    cbt_attempts: number;
    spotter_attempts: number;
    meq_attempts: number;
    total_questions: number;
    total_correct: number;
    overall_accuracy: number;
    osce_completed: number;
    osce_passed: number;
    flashcards_total: number;
    flashcards_mastered: number;
    uploaded_notes: number;
    tutor_sessions: number;
    streak_days: number;
    days_until_exam: number | null;
  };
  badges: Array<{
    id: string;
    title: string;
    description: string;
    unlocked: boolean;
  }>;
  subject_summary: Array<{
    subject: string;
    correct: number;
    total: number;
    accuracy_percent: number;
  }>;
  recent_activity: Array<{
    id: string;
    type: string;
    title: string;
    score_percent: number;
    passed: boolean;
    detail: string;
    created_at?: string | null;
  }>;
  mentor_memory: {
    momentum_state: string;
    strengths: string[];
    weaknesses_and_traps: string[];
    pinned_goals: string[];
  };
}

export interface Citation {
  index: number;
  title: string;
  subject?: string;
  source_authority: string;
  authority_label: string;
  source_citation?: string;
  owner_id?: string;
  snippet: string;
  score?: number;
}

export type ModelTier = "auto" | "sol" | "luna";

export interface RagQueryResponse {
  answer: string;
  citations: Citation[];
  nigeria_guideline_alerts: string[];
  safety_notes?: string[];
  follow_up_suggestions?: string[];
  rewritten_query?: string;
  selected_tier?: string;
  selected_model?: string;
  routing_reason?: string;
  provider: string;
  orchestrator?: string;
  graph_trace?: string[];
}

export interface UploadedDoc {
  id: string;
  title: string;
  filename: string;
  exam_tracks: string[];
  subject: string;
  source_authority: string;
  chunk_count: number;
  created_at?: string;
}

export interface ChatSessionSummary {
  id: string;
  exam_track: string;
  sub_track?: string;
  title: string;
  message_count: number;
  updated_at?: string;
  created_at?: string;
}

export interface SavedChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  selected_tier?: string;
  selected_model?: string;
  citations?: Citation[];
  nigeria_alerts?: string[];
  safety_notes?: string[];
  follow_ups?: string[];
  created_at?: string;
}

export type CbtDifficulty = "all" | "foundation" | "clinical" | "hard";
export type CbtMode = "practice" | "timed" | "adaptive" | "mock";

export interface CbtQuestion {
  id: string;
  exam_tracks: string[];
  sub_tracks: string[];
  subject: string;
  subtopic: string;
  difficulty: string;
  difficulty_label?: string;
  year_tag: string;
  stem: string;
  options: string[];
  image_url?: string | null;
  nigeria_guideline_note?: string;
  is_ai_generated?: boolean;
}

export interface CbtStatsResponse {
  exam_track: string;
  sub_track: string;
  total_available: number;
  by_difficulty: { foundation: number; clinical: number; hard: number };
  by_subject: Record<string, number>;
  has_weakness_data: boolean;
  weakness_count: number;
}

export interface CbtCheckSingleResponse {
  question_id: string;
  chosen_index: number;
  correct_index: number;
  is_correct: boolean;
  explanation: string;
  nigeria_guideline_note: string;
  source_citation: string;
}

export interface CbtSubmitResponse {
  attempt_id: string;
  exam_track: string;
  total_questions: number;
  correct_count: number;
  score_percent: number;
  pass_mark: number;
  passed: boolean;
  gate_message: string;
  subject_breakdown: Record<string, number>;
  details: {
    question_id: string;
    subject: string;
    stem: string;
    options: string[];
    chosen_index: number;
    correct_index: number;
    is_correct: boolean;
    explanation: string;
    nigeria_guideline_note: string;
    source_citation: string;
  }[];
}

export interface SpotterItem {
  id: string;
  title: string;
  subject: string;
  modality: string;
  difficulty?: string;
  difficulty_label?: string;
  exam_tracks: string[];
  sub_tracks: string[];
  image_url: string;
  clinical_stem: string;
  prompts: string[];
  time_limit_sec: number;
}

export interface SpotterStatsResponse {
  exam_track: string;
  total_available: number;
  by_modality: Record<string, number>;
  by_subject: Record<string, number>;
  by_difficulty: { foundation: number; clinical: number; hard: number };
}

export interface SpotterGradeResponse {
  spotter_id: string;
  title?: string;
  subject?: string;
  modality?: string;
  image_url?: string;
  student_answer?: string;
  is_correct: boolean;
  score_percent: number;
  matched_keywords: string[];
  missed_concepts?: string[];
  examiner_feedback?: string;
  critical_safety_warning?: string;
  expected_answer: string;
  key_findings: string[];
  management_or_significance: string;
  nigeria_exam_trap?: string;
  differentials: string[];
  related_spotters?: { id: string; title: string; modality: string }[];
}

export interface SpotterCircuitSubmitResponse {
  attempt_id: string;
  exam_track: string;
  total_stations: number;
  passed_stations: number;
  score_percent: number;
  pass_mark: number;
  passed: boolean;
  duration_seconds: number;
  gate_message: string;
  subject_breakdown: Record<string, number>;
  details: SpotterGradeResponse[];
}

export interface OsceStation {
  id: string;
  title: string;
  subject: string;
  station_type: string;
  difficulty?: string;
  difficulty_label?: string;
  ai_role: string;
  exam_tracks: string[];
  sub_tracks: string[];
  time_limit_sec: number;
  candidate_instructions: string;
  vital_signs: Record<string, string>;
  opening_prompt?: string;
  safety_flag_count?: number;
}

export interface OsceStatsResponse {
  exam_track: string;
  total_available: number;
  by_type: Record<string, number>;
  by_subject: Record<string, number>;
  by_difficulty: { foundation: number; clinical: number; hard: number };
  passed_station_count: number;
  completed_stations: Record<
    string,
    { best_score: number; passed: boolean; attempts: number; last_safety_fail: boolean }
  >;
}

export interface OsceMessage {
  sender: "ai" | "candidate";
  role: string;
  text: string;
  timestamp: string;
}

export interface OsceScorecard {
  station_id: string;
  station_title: string;
  earned_points: number;
  total_points: number;
  score_percent: number;
  pass_mark: number;
  critical_safety_failed: boolean;
  passed: boolean;
  domain_scores: Record<string, number>;
  checklist_results: {
    id: string;
    domain: string;
    criterion: string;
    points: number;
    met: boolean;
    evidence: string;
  }[];
  safety_results: {
    id: string;
    description: string;
    triggered: boolean;
    reason: string;
  }[];
  examiner_feedback: string;
  strengths?: string[];
  top_improvements: string[];
  communication_rating?: string;
  next_study_action?: string;
  model_summary: string;
  shared_to_mentor_board?: boolean;
  mentor_board_post_id?: string;
  mentor_board_tag?: string;
  mode?: "voice_call" | "text";
  transcript?: OsceMessage[];
  orchestrator?: string;
  graph_trace?: string[];
}

export interface VoiceOsceStartResponse {
  session_id: string;
  stream_api_key: string;
  stream_user_id: string;
  stream_user_name: string;
  stream_token: string;
  call_type: string;
  call_id: string;
  agent_user_id: string;
  agent_role: string;
  realtime_model: string;
  status: string;
  station: OsceStation;
}

export interface VoiceOsceTranscriptResponse {
  active: boolean;
  status: string;
  error?: string | null;
  transcript: OsceMessage[];
  turn_count: number;
}

export interface MeqCase {
  id: string;
  title: string;
  subject: string;
  exam_tracks: string[];
  sub_tracks: string[];
  vignette: string;
  total_marks: number;
  parts: {
    id: string;
    prompt: string;
    max_marks: number;
  }[];
}

export interface MeqGradeResponse {
  case_id: string;
  title: string;
  subject: string;
  earned_marks: number;
  total_marks: number;
  score_percent: number;
  passed: boolean;
  grade_band: string;
  parts: {
    part_id: string;
    prompt: string;
    student_answer: string;
    earned_marks: number;
    max_marks: number;
    score_percent: number;
    marking_points: { id: string; point: string; marks: number; awarded: boolean }[];
    model_answer: string;
    feedback: string;
  }[];
  citations: { title: string; authority_label: string }[];
  orchestrator?: string;
  graph_trace?: string[];
}

export interface StudentLevel {
  level: number;
  title: string;
  short_label: string;
  xp: number;
  next_level_xp: number;
  progress_percent: number;
  is_beginner: boolean;
  coaching_note: string;
}

export interface StudyPlan {
  target_exam_date: string;
  has_custom_date: boolean;
  days_remaining: number;
  daily_question_goal: number;
  today_questions: number;
  today_progress_percent: number;
  streak_days: number;
  projected_total_questions: number;
}

export interface RecommendedAction {
  id: string;
  priority: "urgent" | "high" | "medium" | "low";
  badge: string;
  title: string;
  description: string;
  primary_label: string;
  target_module: ModuleId;
  target_subject: string;
  secondary_label?: string;
  secondary_module?: ModuleId;
  tutor_prompt?: string;
}

export type MentorId = "ada" | "emeka" | "tunde";

export interface MentorPersonaInfo {
  id: MentorId;
  name: string;
  title: string;
  role_badge: string;
  short_bio: string;
  accent: string;
  tier: string;
  model_name: string;
  interval_hours: number;
  cadence_label: string;
  last_checkin_at?: string | null;
  latest_note?: string | null;
  chat_starters: string[];
}

export interface StudentMemoryProfileData {
  strengths: string[];
  weaknesses_and_traps: string[];
  pinned_goals: string[];
  recent_wins: string[];
  student_notes: string[];
  momentum_state: string;
  updated_at?: string | null;
}

export interface CouncilBriefingItem {
  id: string;
  thread_id?: string;
  session_label: string;
  headline: string;
  summary: string;
  what_went_well: string[];
  what_to_fix: string[];
  recommended_actions: {
    label: string;
    module: ModuleId;
    subject?: string;
    prompt?: string;
  }[];
  is_read: boolean;
  created_at?: string | null;
}

export interface MentorBoardPostItem {
  id: string;
  thread_id: string;
  author_id: MentorId | "student";
  post_type: string;
  tag: string;
  content: string;
  created_at?: string | null;
}

export interface MentorScheduleData {
  auto_enabled: boolean;
  tunde_interval_hours: number;
  emeka_interval_hours: number;
  ada_interval_hours: number;
  morning_time: string;
  evening_time: string;
  last_council_at?: string | null;
}

export interface MentorsOverviewData {
  exam_track: string;
  mentors: MentorPersonaInfo[];
  memory_profile: StudentMemoryProfileData;
  unread_briefings: number;
  briefings: CouncilBriefingItem[];
  board_posts: MentorBoardPostItem[];
  schedule: MentorScheduleData;
}

export interface MentorDirectChatMsg {
  id: string;
  role: "user" | "assistant";
  content: string;
  streaming?: boolean;
  statusText?: string;
  synced_to_board?: boolean;
  created_at?: string | null;
}

export interface DashboardData {
  exam_track: string;
  track_name: string;
  pass_mark: number;
  readiness_score: number;
  readiness_status: string;
  student_level: StudentLevel;
  study_plan: StudyPlan;
  recommended_actions: RecommendedAction[];
  latest_briefing?: CouncilBriefingItem | null;
  metrics: {
    cbt_attempts: number;
    cbt_avg_score: number;
    spotter_attempts: number;
    meq_attempts: number;
    osce_completed: number;
    osce_avg_score: number;
    osce_safety_pass_rate: number;
    flashcard_count: number;
    uploaded_docs_count: number;
  };
  subject_mastery: {
    subject: string;
    average_score: number;
    attempts: number;
    status: string;
    started?: boolean;
  }[];
  recent_activity: {
    id: string;
    mode: string;
    score_percent: number;
    passed: boolean;
    total_questions: number;
    label?: string;
    critical_safety_failed?: boolean;
    created_at?: string;
  }[];
  qdrant_counts: Record<string, number>;
}

export interface Flashcard {
  id: string;
  exam_track: string;
  subject: string;
  front: string;
  back: string;
  citation: string;
  ease_level: number;
  review_count: number;
  next_review_at?: string;
}

export interface CommunityUserCard {
  id: string;
  full_name: string;
  email: string;
  active_track: TrackId;
  active_sub_track: string;
  school_or_country: string;
  current_level: string;
  target_specialty: string;
  graduation_year: string;
  avatar_color: AvatarColor;
  bio: string;
  connection_status?: "none" | "pending_sent" | "pending_received" | "accepted";
  connection_id?: string | null;
}

export interface StudentFriendItem {
  connection_id: string;
  room_id: string;
  user: CommunityUserCard;
  last_message: string;
  last_message_at?: string | null;
  last_message_type?: string | null;
}

export interface ConnectionRequestItem {
  connection_id: string;
  user: CommunityUserCard;
  created_at?: string | null;
}

export interface StudyGroupItem {
  id: string;
  room_id: string;
  name: string;
  description: string;
  exam_track: TrackId;
  focus_subject: string;
  is_public: boolean;
  created_by: string;
  is_member: boolean;
  my_role?: string | null;
  member_count: number;
  members: Array<{
    id: string;
    full_name: string;
    avatar_color: AvatarColor;
    role: string;
    school_or_country: string;
  }>;
  active_call_id?: string | null;
  active_call_started_by?: string | null;
  last_message: string;
  last_message_at?: string | null;
  created_at?: string | null;
}

export interface CommunityChatMessage {
  id: string;
  room_type: "dm" | "group";
  room_id: string;
  sender_id: string;
  sender_name: string;
  sender_avatar_color: AvatarColor;
  sender_school: string;
  message_type: "text" | "call_invite" | "system";
  content: string;
  metadata?: {
    call_id?: string;
    call_type?: string;
    media_mode?: "video" | "audio";
    room_type?: "dm" | "group";
    target_id?: string;
  };
  created_at?: string | null;
}

export interface StudyCallSession {
  stream_api_key: string;
  stream_user_id: string;
  stream_user_name: string;
  stream_token: string;
  call_type: string;
  call_id: string;
  room_type: "dm" | "group";
  target_id: string;
  room_title: string;
  media_mode: "video" | "audio";
}
