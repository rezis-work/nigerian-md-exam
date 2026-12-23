"use client";

import React, { useEffect, useState } from "react";
import {
  Award,
  BookOpen,
  Brain,
  Calendar,
  CheckCircle2,
  ClipboardList,
  Clock,
  Flame,
  GraduationCap,
  KeyRound,
  Layers,
  Loader2,
  Lock,
  LogOut,
  Mail,
  Save,
  ShieldCheck,
  Sparkles,
  Stethoscope,
  Target,
  TrendingUp,
  User as UserIcon,
} from "lucide-react";
import { api } from "@/lib/api";
import type {
  AvatarColor,
  ExamTrack,
  ModuleId,
  StudentProfileDetails,
  StudyStyle,
  TrackId,
  UserProfile,
} from "@/lib/types";

interface Props {
  tracks: ExamTrack[];
  user: UserProfile;
  onUserUpdated: (updated: UserProfile) => void;
  onLaunchTarget: (opts: { module: ModuleId; subject?: string; prompt?: string }) => void;
  onSignOut: () => void;
}

type ProfileTab = "identity" | "study_plan" | "progress" | "security";

const AVATAR_STYLES: Record<
  AvatarColor,
  { bg: string; hero: string; ring: string; swatch: string; label: string }
> = {
  emerald: {
    bg: "bg-emerald-600",
    hero: "from-emerald-800 via-emerald-700 to-teal-700",
    ring: "ring-emerald-300",
    swatch: "bg-emerald-600",
    label: "Emerald",
  },
  sky: {
    bg: "bg-sky-600",
    hero: "from-sky-800 via-sky-700 to-cyan-700",
    ring: "ring-sky-300",
    swatch: "bg-sky-600",
    label: "Sky",
  },
  indigo: {
    bg: "bg-indigo-600",
    hero: "from-indigo-800 via-indigo-700 to-violet-700",
    ring: "ring-indigo-300",
    swatch: "bg-indigo-600",
    label: "Indigo",
  },
  amber: {
    bg: "bg-amber-600",
    hero: "from-amber-700 via-orange-600 to-amber-600",
    ring: "ring-amber-300",
    swatch: "bg-amber-600",
    label: "Amber",
  },
  rose: {
    bg: "bg-rose-600",
    hero: "from-rose-800 via-rose-700 to-pink-700",
    ring: "ring-rose-300",
    swatch: "bg-rose-600",
    label: "Rose",
  },
  teal: {
    bg: "bg-teal-600",
    hero: "from-teal-800 via-teal-700 to-emerald-700",
    ring: "ring-teal-300",
    swatch: "bg-teal-600",
    label: "Teal",
  },
};

const LEVEL_OPTIONS = [
  "Foreign Medical Graduate (MDCN)",
  "Foreign Dental Graduate (MDCN BDS)",
  "Pre-Clinical MBBS (200L–300L / 2nd MB)",
  "Pathology & Pharm MBBS (400L / 3rd MB)",
  "Clinical MBBS (500L–600L / Final MB)",
  "House Officer (Internship)",
  "NYSC Medical Officer",
  "Medical Officer (Residency Primaries)",
  "Dental Officer (BDS)",
];

const SPECIALTY_OPTIONS = [
  "Undecided / General Practice",
  "Internal Medicine",
  "General Surgery",
  "Obstetrics & Gynaecology",
  "Paediatrics",
  "Community Health / Public Health",
  "Family Medicine",
  "Orthopaedics & Trauma",
  "Ophthalmology",
  "ENT (Otorhinolaryngology)",
  "Psychiatry",
  "Anaesthesia & Critical Care",
  "Radiology",
  "Pathology / Laboratory Medicine",
  "Dermatology",
  "Oral & Maxillofacial Surgery",
  "Restorative / Child Dental Health",
];

const STUDY_STYLES: Array<{
  id: StudyStyle;
  title: string;
  desc: string;
}> = [
  {
    id: "balanced",
    title: "Balanced Clinical Prep",
    desc: "Mix of FMOH/NCDC protocols, SBA MCQ drills, and structured explanations.",
  },
  {
    id: "case_based",
    title: "Case-Based & Bedside",
    desc: "Learn through Nigerian ward vignettes, OSCE differentials, and red-flag traps.",
  },
  {
    id: "rapid_drill",
    title: "Rapid High-Yield Drills",
    desc: "Short punchy mnemonics, exam-buzzword tables, and high-volume MCQ speed.",
  },
  {
    id: "deep_concepts",
    title: "Deep Pathophysiology",
    desc: "First-principles mechanisms, anatomy/pharmacology reasoning for Primaries & Viva.",
  },
];

export function ProfileView({
  tracks,
  user,
  onUserUpdated,
  onLaunchTarget,
  onSignOut,
}: Props) {
  const [activeTab, setActiveTab] = useState<ProfileTab>("identity");
  const [details, setDetails] = useState<StudentProfileDetails | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [saveMsg, setSaveMsg] = useState<string | null>(null);
  const [saveErr, setSaveErr] = useState<string | null>(null);

  // Editable Form State
  const [fullName, setFullName] = useState(user.full_name || "");
  const [schoolOrCountry, setSchoolOrCountry] = useState(user.school_or_country || "");
  const [graduationYear, setGraduationYear] = useState(user.graduation_year || "");
  const [currentLevel, setCurrentLevel] = useState(user.current_level || "");
  const [targetSpecialty, setTargetSpecialty] = useState(user.target_specialty || "");
  const [bio, setBio] = useState(user.bio || "");
  const [avatarColor, setAvatarColor] = useState<AvatarColor>(
    (user.avatar_color as AvatarColor) || "emerald"
  );

  // Exam & Study Plan Form State
  const [selectedTrack, setSelectedTrack] = useState<TrackId>(user.active_track);
  const [selectedSubTrack, setSelectedSubTrack] = useState<string>(user.active_sub_track);
  const [targetExamDate, setTargetExamDate] = useState(user.target_exam_date || "");
  const [dailyGoal, setDailyGoal] = useState<number>(user.daily_question_goal || 20);
  const [studyHours, setStudyHours] = useState<number>(user.study_hours_per_day || 3.0);
  const [studyStyle, setStudyStyle] = useState<StudyStyle>(
    (user.preferred_study_style as StudyStyle) || "balanced"
  );

  // Password Change Form State
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [pwSaving, setPwSaving] = useState(false);
  const [pwMsg, setPwMsg] = useState<string | null>(null);
  const [pwErr, setPwErr] = useState<string | null>(null);

  const loadProfile = async () => {
    setLoading(true);
    try {
      const data = await api.getProfile();
      setDetails(data);
      const u = data.user;
      setFullName(u.full_name || "");
      setSchoolOrCountry(u.school_or_country || "");
      setGraduationYear(u.graduation_year || "");
      setCurrentLevel(u.current_level || "");
      setTargetSpecialty(u.target_specialty || "");
      setBio(u.bio || "");
      setAvatarColor((u.avatar_color as AvatarColor) || "emerald");
      setSelectedTrack(u.active_track);
      setSelectedSubTrack(u.active_sub_track);
      setTargetExamDate(u.target_exam_date || "");
      setDailyGoal(u.daily_question_goal || 20);
      setStudyHours(u.study_hours_per_day || 3.0);
      setStudyStyle((u.preferred_study_style as StudyStyle) || "balanced");
    } catch (err: unknown) {
      setSaveErr(err instanceof Error ? err.message : "Failed to load profile");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadProfile();
  }, []);

  const handleTrackChange = (nextTrack: TrackId) => {
    setSelectedTrack(nextTrack);
    const tObj = tracks.find((t) => t.id === nextTrack);
    if (tObj && !tObj.sub_tracks.some((s) => s.id === selectedSubTrack)) {
      setSelectedSubTrack(tObj.sub_tracks[0].id);
    }
  };

  const handleSaveProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    setSaveMsg(null);
    setSaveErr(null);
    try {
      const updated = await api.updateProfile({
        full_name: fullName,
        school_or_country: schoolOrCountry,
        graduation_year: graduationYear,
        current_level: currentLevel,
        target_specialty: targetSpecialty,
        bio,
        avatar_color: avatarColor,
        active_track: selectedTrack,
        active_sub_track: selectedSubTrack,
        target_exam_date: targetExamDate,
        daily_question_goal: dailyGoal,
        study_hours_per_day: studyHours,
        preferred_study_style: studyStyle,
      });
      onUserUpdated(updated);
      await loadProfile();
      setSaveMsg("Profile saved! Your Dashboard & AI Mentors are now synced.");
      setTimeout(() => setSaveMsg(null), 4000);
    } catch (err: unknown) {
      setSaveErr(err instanceof Error ? err.message : "Could not save profile.");
    } finally {
      setSaving(false);
    }
  };

  const handleChangePassword = async (e: React.FormEvent) => {
    e.preventDefault();
    setPwMsg(null);
    setPwErr(null);
    if (newPassword.length < 6) {
      setPwErr("New password must be at least 6 characters.");
      return;
    }
    if (newPassword !== confirmPassword) {
      setPwErr("New password and confirmation do not match.");
      return;
    }
    setPwSaving(true);
    try {
      const res = await api.changePassword(currentPassword, newPassword);
      setPwMsg(res.message || "Password updated successfully.");
      setCurrentPassword("");
      setNewPassword("");
      setConfirmPassword("");
    } catch (err: unknown) {
      setPwErr(err instanceof Error ? err.message : "Could not update password.");
    } finally {
      setPwSaving(false);
    }
  };

  const theme = AVATAR_STYLES[avatarColor] || AVATAR_STYLES.emerald;
  const initials =
    (fullName || user.full_name || "ST")
      .split(" ")
      .filter(Boolean)
      .slice(0, 2)
      .map((p) => p[0]?.toUpperCase())
      .join("") || "ST";

  const activeTrackObj = tracks.find((t) => t.id === selectedTrack) || tracks[0];
  const memberSince = details?.user.created_at
    ? new Date(details.user.created_at).toLocaleDateString(undefined, {
        month: "short",
        year: "numeric",
      })
    : "2026";

  if (loading && !details) {
    return (
      <div className="flex flex-col items-center justify-center py-20 gap-3 text-slate-500">
        <Loader2 className="h-7 w-7 animate-spin text-emerald-600" />
        <div className="text-sm font-medium">Loading your student profile...</div>
      </div>
    );
  }

  const stats = details?.stats;
  const rank = details?.rank;
  const completeness = details?.profile_completeness ?? 50;

  return (
    <div className="space-y-6">
      {/* HERO STUDENT IDENTITY BANNER */}
      <div
        className={`relative overflow-hidden rounded-3xl bg-gradient-to-br ${theme.hero} text-white p-6 sm:p-8 shadow-sm`}
      >
        <div className="relative z-10 flex flex-col lg:flex-row lg:items-center lg:justify-between gap-6">
          <div className="flex items-start sm:items-center gap-4 sm:gap-5">
            <div
              className={`h-16 w-16 sm:h-20 sm:w-20 rounded-2xl bg-white/15 backdrop-blur-xs border border-white/30 flex items-center justify-center text-2xl sm:text-3xl font-extrabold tracking-tight shadow-inner shrink-0`}
            >
              {initials}
            </div>
            <div className="space-y-1.5 min-w-0">
              <div className="flex flex-wrap items-center gap-2">
                <h1 className="text-xl sm:text-2xl font-extrabold tracking-tight truncate">
                  {fullName || user.full_name}
                </h1>
                <span className="inline-flex items-center gap-1 rounded-full bg-white/20 px-2.5 py-0.5 text-[11px] font-bold backdrop-blur-xs">
                  <Award className="h-3.5 w-3.5" />
                  {rank?.title || "Level 0 • Fresh Candidate"}
                </span>
              </div>
              <div className="flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-white/90">
                <span className="inline-flex items-center gap-1">
                  <GraduationCap className="h-3.5 w-3.5 opacity-85" />
                  {schoolOrCountry || "Add your medical school / country"}
                  {graduationYear ? ` • Class of ${graduationYear}` : ""}
                </span>
                {currentLevel && (
                  <span className="inline-flex items-center gap-1 rounded-md bg-black/15 px-2 py-0.5 font-semibold">
                    {currentLevel}
                  </span>
                )}
                {targetSpecialty && (
                  <span className="inline-flex items-center gap-1 rounded-md bg-black/15 px-2 py-0.5 font-semibold">
                    <Stethoscope className="h-3 w-3" />
                    {targetSpecialty}
                  </span>
                )}
              </div>
              <div className="flex flex-wrap items-center gap-3 text-[11px] text-white/80 pt-0.5">
                <span className="inline-flex items-center gap-1">
                  <Mail className="h-3 w-3" />
                  {user.email}
                </span>
                <span>•</span>
                <span>Member since {memberSince}</span>
                {stats?.days_until_exam !== null && stats?.days_until_exam !== undefined && (
                  <>
                    <span>•</span>
                    <span className="font-bold text-amber-200">
                      {stats.days_until_exam > 0
                        ? `${stats.days_until_exam} days to exam`
                        : stats.days_until_exam === 0
                        ? "Exam day is today!"
                        : "Update exam date"}
                    </span>
                  </>
                )}
              </div>
            </div>
          </div>

          {/* Profile Completeness & XP Pill */}
          <div className="rounded-2xl bg-black/20 backdrop-blur-xs border border-white/15 p-4 min-w-[230px] space-y-2.5">
            <div className="flex items-center justify-between text-xs">
              <span className="font-semibold text-white/90">Profile Personalization</span>
              <span className="font-extrabold">{completeness}%</span>
            </div>
            <div className="h-2 w-full rounded-full bg-white/20 overflow-hidden">
              <div
                className="h-full rounded-full bg-white transition-all duration-500"
                style={{ width: `${completeness}%` }}
              />
            </div>
            <div className="text-[11px] text-white/80 leading-snug">
              {completeness < 100
                ? "Complete your school, specialty & exam date so Dr. Ada, Prof. Emeka & Tunde tailor every study plan."
                : "100% personalized — your AI Mentors & Study Plan are fully tuned to your goal!"}
            </div>
          </div>
        </div>

        {/* 5-STAT CAREER STRIP */}
        <div className="relative z-10 grid grid-cols-2 sm:grid-cols-5 gap-3 mt-6 pt-5 border-t border-white/15">
          <div className="rounded-xl bg-white/10 px-3.5 py-2.5">
            <div className="text-[10.5px] uppercase tracking-wider text-white/75 font-semibold">
              Questions Practiced
            </div>
            <div className="text-xl font-extrabold mt-0.5">{stats?.total_questions ?? 0}</div>
          </div>
          <div className="rounded-xl bg-white/10 px-3.5 py-2.5">
            <div className="text-[10.5px] uppercase tracking-wider text-white/75 font-semibold">
              Overall Accuracy
            </div>
            <div className="text-xl font-extrabold mt-0.5">
              {stats?.total_questions ? `${stats.overall_accuracy}%` : "—"}
            </div>
          </div>
          <div className="rounded-xl bg-white/10 px-3.5 py-2.5">
            <div className="text-[10.5px] uppercase tracking-wider text-white/75 font-semibold">
              OSCEs Passed
            </div>
            <div className="text-xl font-extrabold mt-0.5">
              {stats?.osce_passed ?? 0}
              <span className="text-xs font-medium text-white/75">
                {" "}
                / {stats?.osce_completed ?? 0}
              </span>
            </div>
          </div>
          <div className="rounded-xl bg-white/10 px-3.5 py-2.5">
            <div className="text-[10.5px] uppercase tracking-wider text-white/75 font-semibold flex items-center gap-1">
              <Flame className="h-3 w-3 text-amber-300" />
              Study Streak
            </div>
            <div className="text-xl font-extrabold mt-0.5">
              {stats?.streak_days ?? 0}{" "}
              <span className="text-xs font-medium text-white/75">days</span>
            </div>
          </div>
          <div className="rounded-xl bg-white/10 px-3.5 py-2.5 col-span-2 sm:col-span-1">
            <div className="text-[10.5px] uppercase tracking-wider text-white/75 font-semibold">
              Cards & Notes
            </div>
            <div className="text-xl font-extrabold mt-0.5">
              {stats?.flashcards_total ?? 0}
              <span className="text-xs font-medium text-white/75">
                {" "}
                • {stats?.uploaded_notes ?? 0} PDFs
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* PROFILE SUB-NAVIGATION */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="inline-flex flex-wrap items-center gap-1.5 rounded-2xl bg-white p-1.5 border border-slate-200 shadow-2xs">
          {[
            { id: "identity" as const, label: "Academic & Identity", icon: <UserIcon className="h-3.5 w-3.5" /> },
            { id: "study_plan" as const, label: "Exam & Study Plan", icon: <Target className="h-3.5 w-3.5" /> },
            { id: "progress" as const, label: "Progress & Milestones", icon: <TrendingUp className="h-3.5 w-3.5" /> },
            { id: "security" as const, label: "Account & Security", icon: <ShieldCheck className="h-3.5 w-3.5" /> },
          ].map((t) => (
            <button
              key={t.id}
              type="button"
              onClick={() => setActiveTab(t.id)}
              className={`inline-flex items-center gap-1.5 rounded-xl px-3.5 py-2 text-xs font-bold transition-all ${
                activeTab === t.id
                  ? "bg-slate-900 text-white shadow-2xs"
                  : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
              }`}
            >
              {t.icon}
              {t.label}
            </button>
          ))}
        </div>

        {saveMsg && (
          <div className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-50 border border-emerald-200 px-3 py-1.5 text-xs font-semibold text-emerald-800">
            <CheckCircle2 className="h-3.5 w-3.5" />
            {saveMsg}
          </div>
        )}
        {saveErr && (
          <div className="inline-flex items-center gap-1.5 rounded-xl bg-rose-50 border border-rose-200 px-3 py-1.5 text-xs font-semibold text-rose-700">
            {saveErr}
          </div>
        )}
      </div>

      {/* TAB 1: ACADEMIC & IDENTITY */}
      {activeTab === "identity" && (
        <form onSubmit={handleSaveProfile} className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 rounded-2xl bg-white border border-slate-200 p-6 space-y-5 shadow-2xs">
            <div>
              <h2 className="text-base font-extrabold text-slate-900">Student Academic Identity</h2>
              <p className="text-xs text-slate-500 mt-0.5">
                Used to personalize your study roadmap, clinical feedback, and AI Mentor briefings.
              </p>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="space-y-1.5">
                <label className="text-xs font-bold text-slate-700">Full Name</label>
                <input
                  type="text"
                  required
                  value={fullName}
                  onChange={(e) => setFullName(e.target.value)}
                  placeholder="e.g., Dr. Amina Bello"
                  className="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm text-slate-900 focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-100"
                />
              </div>

              <div className="space-y-1.5">
                <label className="text-xs font-bold text-slate-700">
                  Medical School / Country of Training
                </label>
                <input
                  type="text"
                  value={schoolOrCountry}
                  onChange={(e) => setSchoolOrCountry(e.target.value)}
                  placeholder="e.g., UNILAG / Ukraine / Sudan / UI Ibadan"
                  className="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm text-slate-900 focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-100"
                />
              </div>

              <div className="space-y-1.5">
                <label className="text-xs font-bold text-slate-700">Current Stage / Level</label>
                <select
                  value={LEVEL_OPTIONS.includes(currentLevel) ? currentLevel : ""}
                  onChange={(e) => setCurrentLevel(e.target.value)}
                  className="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm text-slate-900 bg-white focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-100"
                >
                  <option value="">Select your current clinical stage...</option>
                  {LEVEL_OPTIONS.map((opt) => (
                    <option key={opt} value={opt}>
                      {opt}
                    </option>
                  ))}
                </select>
              </div>

              <div className="space-y-1.5">
                <label className="text-xs font-bold text-slate-700">
                  Graduation Year (Expected or Completed)
                </label>
                <input
                  type="text"
                  value={graduationYear}
                  onChange={(e) => setGraduationYear(e.target.value)}
                  placeholder="e.g., 2025 or 2026"
                  maxLength={16}
                  className="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm text-slate-900 focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-100"
                />
              </div>

              <div className="sm:col-span-2 space-y-1.5">
                <label className="text-xs font-bold text-slate-700">
                  Target Medical / Dental Specialty Interest
                </label>
                <select
                  value={SPECIALTY_OPTIONS.includes(targetSpecialty) ? targetSpecialty : ""}
                  onChange={(e) => setTargetSpecialty(e.target.value)}
                  className="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm text-slate-900 bg-white focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-100"
                >
                  <option value="">Choose your target specialty...</option>
                  {SPECIALTY_OPTIONS.map((opt) => (
                    <option key={opt} value={opt}>
                      {opt}
                    </option>
                  ))}
                </select>
              </div>

              <div className="sm:col-span-2 space-y-1.5">
                <label className="text-xs font-bold text-slate-700">
                  Personal Exam Vision & Study Notes (Shared with your AI Mentors)
                </label>
                <textarea
                  rows={3}
                  value={bio}
                  onChange={(e) => setBio(e.target.value)}
                  placeholder="e.g., Sitting November MDCN diet — I want to strengthen O&G emergencies, Paediatrics doses, and OSCE time management so I pass in one sitting."
                  className="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm text-slate-900 focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-100"
                />
              </div>
            </div>

            <div className="flex justify-end pt-2 border-t border-slate-100">
              <button
                type="submit"
                disabled={saving}
                className="inline-flex items-center gap-2 rounded-xl bg-emerald-600 px-5 py-2.5 text-xs font-bold text-white hover:bg-emerald-700 disabled:opacity-60 shadow-xs"
              >
                {saving ? <Loader2 className="h-4 w-4 animate-spin" /> : <Save className="h-4 w-4" />}
                Save Profile Changes
              </button>
            </div>
          </div>

          {/* Right Column: Profile Theme & Quick Actions */}
          <div className="space-y-5">
            <div className="rounded-2xl bg-white border border-slate-200 p-5 space-y-4 shadow-2xs">
              <div>
                <h3 className="text-sm font-extrabold text-slate-900">Profile Theme Color</h3>
                <p className="text-xs text-slate-500 mt-0.5">
                  Personalize your student badge across the platform.
                </p>
              </div>
              <div className="grid grid-cols-3 gap-2">
                {(Object.keys(AVATAR_STYLES) as AvatarColor[]).map((colorKey) => {
                  const style = AVATAR_STYLES[colorKey];
                  const active = avatarColor === colorKey;
                  return (
                    <button
                      key={colorKey}
                      type="button"
                      onClick={() => setAvatarColor(colorKey)}
                      className={`flex items-center gap-2 rounded-xl border px-3 py-2 text-xs font-semibold transition-all ${
                        active
                          ? "border-slate-900 bg-slate-900 text-white"
                          : "border-slate-200 bg-slate-50 text-slate-700 hover:bg-white"
                      }`}
                    >
                      <span className={`h-3.5 w-3.5 rounded-full ${style.swatch} border border-white/60`} />
                      {style.label}
                    </button>
                  );
                })}
              </div>
            </div>

            <div className="rounded-2xl bg-emerald-50/70 border border-emerald-200 p-5 space-y-3">
              <div className="flex items-center gap-2 text-emerald-900 font-extrabold text-sm">
                <Sparkles className="h-4 w-4 text-emerald-600" />
                AI Mentors Connected
              </div>
              <p className="text-xs text-emerald-900/80 leading-relaxed">
                Dr. Ada (Lead Mentor), Prof. Emeka (Clinical Examiner), and Tunde (Study Coach) automatically read your medical school, target specialty, exam date, and learning style so their check-ins fit your exact Nigerian exam diet.
              </p>
              <button
                type="button"
                onClick={() => onLaunchTarget({ module: "mentors" })}
                className="w-full rounded-xl bg-emerald-700 px-3.5 py-2 text-xs font-bold text-white hover:bg-emerald-800 transition-colors"
              >
                Open My Mentors Council
              </button>
            </div>
          </div>
        </form>
      )}

      {/* TAB 2: EXAM TRACK & STUDY PLAN */}
      {activeTab === "study_plan" && (
        <form onSubmit={handleSaveProfile} className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 rounded-2xl bg-white border border-slate-200 p-6 space-y-6 shadow-2xs">
            <div>
              <h2 className="text-base font-extrabold text-slate-900">Exam Track & Study Plan</h2>
              <p className="text-xs text-slate-500 mt-0.5">
                Configure your target Nigerian medical exam diet, daily pace, and preferred AI tutoring style.
              </p>
            </div>

            {/* Track & Sub-Track */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="space-y-1.5">
                <label className="text-xs font-bold text-slate-700">Primary Exam Track</label>
                <select
                  value={selectedTrack}
                  onChange={(e) => handleTrackChange(e.target.value as TrackId)}
                  className="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm font-semibold text-slate-900 bg-white focus:border-emerald-500 focus:outline-none"
                >
                  {tracks.map((t) => (
                    <option key={t.id} value={t.id}>
                      {t.name}
                    </option>
                  ))}
                </select>
              </div>
              <div className="space-y-1.5">
                <label className="text-xs font-bold text-slate-700">Level / Faculty</label>
                <select
                  value={selectedSubTrack}
                  onChange={(e) => setSelectedSubTrack(e.target.value)}
                  className="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm font-semibold text-slate-900 bg-white focus:border-emerald-500 focus:outline-none"
                >
                  {activeTrackObj?.sub_tracks.map((st) => (
                    <option key={st.id} value={st.id}>
                      {st.name}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            {/* Exam Date & Study Hours */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="space-y-1.5">
                <label className="text-xs font-bold text-slate-700 flex items-center gap-1.5">
                  <Calendar className="h-3.5 w-3.5 text-emerald-600" />
                  Target Exam Date
                </label>
                <input
                  type="date"
                  value={targetExamDate}
                  onChange={(e) => setTargetExamDate(e.target.value)}
                  className="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm text-slate-900 focus:border-emerald-500 focus:outline-none"
                />
              </div>

              <div className="space-y-1.5">
                <label className="text-xs font-bold text-slate-700 flex items-center gap-1.5">
                  <Clock className="h-3.5 w-3.5 text-emerald-600" />
                  Daily Study Commitment ({studyHours} hrs/day)
                </label>
                <input
                  type="range"
                  min={1}
                  max={12}
                  step={0.5}
                  value={studyHours}
                  onChange={(e) => setStudyHours(parseFloat(e.target.value))}
                  className="w-full accent-emerald-600 mt-2"
                />
                <div className="flex justify-between text-[10px] text-slate-400 font-medium">
                  <span>1 hr (Light)</span>
                  <span>4 hrs (Standard)</span>
                  <span>8+ hrs (Intensive)</span>
                </div>
              </div>
            </div>

            {/* Daily Question Goal */}
            <div className="space-y-2">
              <label className="text-xs font-bold text-slate-700">
                Daily CBT Question Goal ({dailyGoal} questions/day)
              </label>
              <div className="flex flex-wrap gap-2">
                {[10, 20, 30, 50, 75, 100].map((preset) => (
                  <button
                    key={preset}
                    type="button"
                    onClick={() => setDailyGoal(preset)}
                    className={`rounded-xl px-3.5 py-1.5 text-xs font-bold border transition-all ${
                      dailyGoal === preset
                        ? "bg-emerald-600 border-emerald-600 text-white"
                        : "bg-slate-50 border-slate-200 text-slate-700 hover:bg-white"
                    }`}
                  >
                    {preset} Qs / day
                  </button>
                ))}
              </div>
            </div>

            {/* Preferred AI Teaching Style */}
            <div className="space-y-2">
              <label className="text-xs font-bold text-slate-700">
                Preferred AI Study & Mentoring Style
              </label>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                {STUDY_STYLES.map((st) => {
                  const selected = studyStyle === st.id;
                  return (
                    <button
                      key={st.id}
                      type="button"
                      onClick={() => setStudyStyle(st.id)}
                      className={`text-left rounded-xl border p-3.5 transition-all ${
                        selected
                          ? "border-emerald-600 bg-emerald-50/70 ring-1 ring-emerald-500"
                          : "border-slate-200 bg-white hover:border-slate-300"
                      }`}
                    >
                      <div className="text-xs font-extrabold text-slate-900">{st.title}</div>
                      <div className="text-[11px] text-slate-600 mt-1 leading-relaxed">{st.desc}</div>
                    </button>
                  );
                })}
              </div>
            </div>

            <div className="flex justify-end pt-2 border-t border-slate-100">
              <button
                type="submit"
                disabled={saving}
                className="inline-flex items-center gap-2 rounded-xl bg-emerald-600 px-5 py-2.5 text-xs font-bold text-white hover:bg-emerald-700 disabled:opacity-60 shadow-xs"
              >
                {saving ? <Loader2 className="h-4 w-4 animate-spin" /> : <Save className="h-4 w-4" />}
                Save Study Plan
              </button>
            </div>
          </div>

          {/* Right Column: Live Countdown Summary */}
          <div className="space-y-5">
            <div className="rounded-2xl bg-white border border-slate-200 p-5 space-y-3 shadow-2xs">
              <h3 className="text-sm font-extrabold text-slate-900">Your Syllabus Scope</h3>
              <p className="text-xs text-slate-500">
                {activeTrackObj?.name} •{" "}
                {activeTrackObj?.sub_tracks.find((s) => s.id === selectedSubTrack)?.name}
              </p>
              <div className="flex flex-wrap gap-1.5 pt-1">
                {(
                  activeTrackObj?.sub_tracks.find((s) => s.id === selectedSubTrack)?.subjects || []
                ).map((subj) => (
                  <span
                    key={subj}
                    className="rounded-lg bg-slate-100 border border-slate-200 px-2 py-0.5 text-[11px] font-medium text-slate-700"
                  >
                    {subj}
                  </span>
                ))}
              </div>
            </div>

            <div className="rounded-2xl bg-slate-900 text-white p-5 space-y-2">
              <div className="text-[11px] font-bold uppercase tracking-wider text-emerald-400">
                Projected Monthly Volume
              </div>
              <div className="text-2xl font-extrabold">{dailyGoal * 30} Questions</div>
              <p className="text-xs text-slate-300 leading-relaxed">
                At {dailyGoal} questions & {studyHours} hrs/day, you will complete{" "}
                <strong className="text-white">{Math.round(studyHours * 30)} study hours</strong> per
                month across CBT, Picture Spotters, OSCE, and Flashcards.
              </p>
            </div>
          </div>
        </form>
      )}

      {/* TAB 3: PROGRESS & ACHIEVEMENTS */}
      {activeTab === "progress" && (
        <div className="space-y-6">
          {/* Readiness Rank & Unlocked Milestones */}
          <div className="rounded-2xl bg-white border border-slate-200 p-6 space-y-4 shadow-2xs">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <h2 className="text-base font-extrabold text-slate-900">
                  Clinical Milestones & Readiness Badges
                </h2>
                <p className="text-xs text-slate-500 mt-0.5">
                  {rank?.title} • {rank?.xp ?? 0} XP — Next: {rank?.next_milestone}
                </p>
              </div>
              <span className="rounded-full bg-emerald-50 border border-emerald-200 px-3 py-1 text-xs font-bold text-emerald-800">
                {(details?.badges || []).filter((b) => b.unlocked).length} /{" "}
                {(details?.badges || []).length} Unlocked
              </span>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
              {(details?.badges || []).map((b) => (
                <div
                  key={b.id}
                  className={`rounded-xl border p-4 flex items-start gap-3 transition-all ${
                    b.unlocked
                      ? "bg-emerald-50/70 border-emerald-200"
                      : "bg-slate-50/70 border-slate-200 opacity-75"
                  }`}
                >
                  <div
                    className={`h-9 w-9 rounded-xl flex items-center justify-center shrink-0 ${
                      b.unlocked
                        ? "bg-emerald-600 text-white shadow-2xs"
                        : "bg-slate-200 text-slate-500"
                    }`}
                  >
                    {b.unlocked ? <Award className="h-4 w-4" /> : <Lock className="h-4 w-4" />}
                  </div>
                  <div className="min-w-0">
                    <div className="text-xs font-extrabold text-slate-900">{b.title}</div>
                    <div className="text-[11px] text-slate-600 mt-0.5 leading-snug">
                      {b.description}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Subject Performance Summary */}
            <div className="rounded-2xl bg-white border border-slate-200 p-6 space-y-4 shadow-2xs">
              <div className="flex items-center justify-between">
                <h3 className="text-sm font-extrabold text-slate-900">
                  Subject Mastery Across Attempts
                </h3>
                <span className="text-[11px] text-slate-400">Click any subject to drill</span>
              </div>
              {details?.subject_summary && details.subject_summary.length > 0 ? (
                <div className="space-y-2.5">
                  {details.subject_summary.map((s) => (
                    <button
                      key={s.subject}
                      type="button"
                      onClick={() => onLaunchTarget({ module: "cbt", subject: s.subject })}
                      className="w-full text-left rounded-xl border border-slate-100 hover:border-emerald-200 hover:bg-emerald-50/40 p-3 transition-all"
                    >
                      <div className="flex items-center justify-between text-xs font-bold text-slate-800 mb-1.5">
                        <span>{s.subject}</span>
                        <span
                          className={
                            s.accuracy_percent >= 70
                              ? "text-emerald-700"
                              : s.accuracy_percent >= 50
                              ? "text-amber-700"
                              : "text-rose-700"
                          }
                        >
                          {s.accuracy_percent}% ({s.correct}/{s.total})
                        </span>
                      </div>
                      <div className="h-1.5 rounded-full bg-slate-100 overflow-hidden">
                        <div
                          className={`h-full rounded-full ${
                            s.accuracy_percent >= 70
                              ? "bg-emerald-500"
                              : s.accuracy_percent >= 50
                              ? "bg-amber-500"
                              : "bg-rose-500"
                          }`}
                          style={{ width: `${Math.min(100, s.accuracy_percent)}%` }}
                        />
                      </div>
                    </button>
                  ))}
                </div>
              ) : (
                <div className="rounded-xl bg-slate-50 border border-dashed border-slate-200 p-6 text-center space-y-2">
                  <ClipboardList className="h-6 w-6 text-slate-400 mx-auto" />
                  <div className="text-xs font-bold text-slate-700">No exam attempts recorded yet</div>
                  <p className="text-[11px] text-slate-500">
                    Start a quick 5-question CBT drill to map your subject strengths and weak spots.
                  </p>
                  <button
                    type="button"
                    onClick={() => onLaunchTarget({ module: "cbt" })}
                    className="inline-flex items-center gap-1.5 rounded-lg bg-emerald-600 px-3.5 py-1.5 text-xs font-bold text-white hover:bg-emerald-700"
                  >
                    Launch First CBT Drill
                  </button>
                </div>
              )}
            </div>

            {/* Recent Exam Activity + Mentor Memory */}
            <div className="space-y-5">
              <div className="rounded-2xl bg-white border border-slate-200 p-6 space-y-3 shadow-2xs">
                <h3 className="text-sm font-extrabold text-slate-900">Recent Study & Exam Activity</h3>
                {details?.recent_activity && details.recent_activity.length > 0 ? (
                  <div className="divide-y divide-slate-100">
                    {details.recent_activity.map((item) => (
                      <div key={item.id} className="py-2.5 flex items-center justify-between gap-3">
                        <div className="min-w-0">
                          <div className="text-xs font-bold text-slate-800 truncate">{item.title}</div>
                          <div className="text-[11px] text-slate-500">{item.detail}</div>
                        </div>
                        <span
                          className={`shrink-0 rounded-full px-2.5 py-0.5 text-[11px] font-bold ${
                            item.passed
                              ? "bg-emerald-50 text-emerald-700 border border-emerald-200"
                              : "bg-rose-50 text-rose-700 border border-rose-200"
                          }`}
                        >
                          {item.score_percent}%
                        </span>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="text-xs text-slate-500 py-4 text-center">
                    Your completed CBT exams, Picture Tests, MEQs, and OSCE stations will appear here.
                  </div>
                )}
              </div>

              <div className="rounded-2xl bg-white border border-slate-200 p-5 space-y-3 shadow-2xs">
                <div className="flex items-center justify-between">
                  <h3 className="text-sm font-extrabold text-slate-900 flex items-center gap-1.5">
                    <Brain className="h-4 w-4 text-emerald-600" />
                    What Your AI Mentors Remember
                  </h3>
                  <button
                    type="button"
                    onClick={() => onLaunchTarget({ module: "mentors" })}
                    className="text-[11px] font-bold text-emerald-700 hover:underline"
                  >
                    Open Council →
                  </button>
                </div>
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
                  <div className="rounded-xl bg-emerald-50/60 border border-emerald-100 p-3">
                    <div className="text-[10.5px] font-bold uppercase text-emerald-800 mb-1">
                      Tracked Strengths
                    </div>
                    {details?.mentor_memory.strengths.length ? (
                      <ul className="list-disc pl-4 space-y-1 text-slate-700 text-[11px]">
                        {details.mentor_memory.strengths.map((s, i) => (
                          <li key={i}>{s}</li>
                        ))}
                      </ul>
                    ) : (
                      <div className="text-[11px] text-slate-500">Will populate after your first drills.</div>
                    )}
                  </div>
                  <div className="rounded-xl bg-amber-50/70 border border-amber-100 p-3">
                    <div className="text-[10.5px] font-bold uppercase text-amber-900 mb-1">
                      Watch-List / Clinical Traps
                    </div>
                    {details?.mentor_memory.weaknesses_and_traps.length ? (
                      <ul className="list-disc pl-4 space-y-1 text-slate-700 text-[11px]">
                        {details.mentor_memory.weaknesses_and_traps.map((w, i) => (
                          <li key={i}>{w}</li>
                        ))}
                      </ul>
                    ) : (
                      <div className="text-[11px] text-slate-500">No traps flagged yet.</div>
                    )}
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* TAB 4: ACCOUNT & SECURITY */}
      {activeTab === "security" && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <form
            onSubmit={handleChangePassword}
            className="rounded-2xl bg-white border border-slate-200 p-6 space-y-4 shadow-2xs"
          >
            <div className="flex items-center gap-2">
              <KeyRound className="h-4 w-4 text-emerald-600" />
              <h2 className="text-base font-extrabold text-slate-900">Change Password</h2>
            </div>

            {pwMsg && (
              <div className="rounded-xl bg-emerald-50 border border-emerald-200 px-3.5 py-2.5 text-xs font-semibold text-emerald-800">
                {pwMsg}
              </div>
            )}
            {pwErr && (
              <div className="rounded-xl bg-rose-50 border border-rose-200 px-3.5 py-2.5 text-xs font-semibold text-rose-700">
                {pwErr}
              </div>
            )}

            <div className="space-y-1.5">
              <label className="text-xs font-bold text-slate-700">Current Password</label>
              <input
                type="password"
                required
                value={currentPassword}
                onChange={(e) => setCurrentPassword(e.target.value)}
                className="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm focus:border-emerald-500 focus:outline-none"
              />
            </div>
            <div className="space-y-1.5">
              <label className="text-xs font-bold text-slate-700">New Password (min 6 characters)</label>
              <input
                type="password"
                required
                minLength={6}
                value={newPassword}
                onChange={(e) => setNewPassword(e.target.value)}
                className="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm focus:border-emerald-500 focus:outline-none"
              />
            </div>
            <div className="space-y-1.5">
              <label className="text-xs font-bold text-slate-700">Confirm New Password</label>
              <input
                type="password"
                required
                minLength={6}
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                className="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm focus:border-emerald-500 focus:outline-none"
              />
            </div>

            <button
              type="submit"
              disabled={pwSaving}
              className="inline-flex items-center gap-2 rounded-xl bg-slate-900 px-4 py-2.5 text-xs font-bold text-white hover:bg-slate-800 disabled:opacity-60"
            >
              {pwSaving ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <KeyRound className="h-3.5 w-3.5" />}
              Update Password
            </button>
          </form>

          <div className="rounded-2xl bg-white border border-slate-200 p-6 space-y-5 shadow-2xs">
            <h2 className="text-base font-extrabold text-slate-900">Student Account Details</h2>
            <div className="space-y-3 text-xs">
              <div className="flex items-center justify-between py-2 border-b border-slate-100">
                <span className="text-slate-500 font-medium">Registered Email</span>
                <span className="font-bold text-slate-900">{user.email}</span>
              </div>
              <div className="flex items-center justify-between py-2 border-b border-slate-100">
                <span className="text-slate-500 font-medium">Account Role</span>
                <span className="rounded-full bg-emerald-50 border border-emerald-200 px-2.5 py-0.5 font-bold text-emerald-800">
                  Student Candidate
                </span>
              </div>
              <div className="flex items-center justify-between py-2 border-b border-slate-100">
                <span className="text-slate-500 font-medium">Personal Data Isolation</span>
                <span className="font-semibold text-emerald-700">Private & Encrypted</span>
              </div>
              <div className="flex items-center justify-between py-2">
                <span className="text-slate-500 font-medium">Saved Study Assets</span>
                <span className="font-semibold text-slate-800 inline-flex items-center gap-2">
                  <span className="inline-flex items-center gap-1">
                    <Layers className="h-3.5 w-3.5 text-emerald-600" />
                    {stats?.flashcards_total ?? 0} cards
                  </span>
                  <span>•</span>
                  <span className="inline-flex items-center gap-1">
                    <BookOpen className="h-3.5 w-3.5 text-sky-600" />
                    {stats?.uploaded_notes ?? 0} notes
                  </span>
                </span>
              </div>
            </div>

            <div className="pt-3 border-t border-slate-100">
              <button
                type="button"
                onClick={onSignOut}
                className="inline-flex items-center gap-2 rounded-xl border border-rose-200 bg-rose-50 px-4 py-2.5 text-xs font-bold text-rose-700 hover:bg-rose-100 transition-colors"
              >
                <LogOut className="h-3.5 w-3.5" />
                Sign Out of MedPrep NG
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
