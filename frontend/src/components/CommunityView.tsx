"use client";

import React, { useEffect, useRef, useState } from "react";
import {
  Check,
  Globe,
  GraduationCap,
  Loader2,
  Lock,
  LogOut,
  MessageCircle,
  PhoneCall,
  Plus,
  Radio,
  Search,
  Send,
  UserCheck,
  UserPlus,
  Users,
  Video,
  X,
} from "lucide-react";
import { api } from "@/lib/api";
import type {
  AvatarColor,
  CommunityChatMessage,
  CommunityUserCard,
  ConnectionRequestItem,
  ExamTrack,
  StudentFriendItem,
  StudyCallSession,
  StudyGroupItem,
  TrackId,
  UserProfile,
} from "@/lib/types";
import { StudyCallModal } from "@/components/StudyCallModal";

interface Props {
  user: UserProfile;
  tracks: ExamTrack[];
  activeTrack: ExamTrack;
}

type CommunityTab = "chats" | "discover" | "groups";

const AVATAR_BG: Record<AvatarColor, string> = {
  emerald: "bg-emerald-600",
  sky: "bg-sky-600",
  indigo: "bg-indigo-600",
  amber: "bg-amber-600",
  rose: "bg-rose-600",
  teal: "bg-teal-600",
};

const TRACK_BADGE: Record<TrackId, string> = {
  mdcn: "bg-emerald-50 text-emerald-800 border-emerald-200",
  mbbs: "bg-sky-50 text-sky-800 border-sky-200",
  primaries: "bg-amber-50 text-amber-800 border-amber-200",
};

function initialsOf(name: string) {
  return (
    (name || "ST")
      .split(" ")
      .filter(Boolean)
      .slice(0, 2)
      .map((p) => p[0]?.toUpperCase())
      .join("") || "ST"
  );
}

export function CommunityView({ user, tracks, activeTrack }: Props) {
  const [tab, setTab] = useState<CommunityTab>("chats");
  const [loading, setLoading] = useState(true);
  const [bannerMsg, setBannerMsg] = useState<string | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  // Friends & Connections
  const [friends, setFriends] = useState<StudentFriendItem[]>([]);
  const [incoming, setIncoming] = useState<ConnectionRequestItem[]>([]);
  const [outgoing, setOutgoing] = useState<ConnectionRequestItem[]>([]);

  // Student Search
  const [searchQ, setSearchQ] = useState("");
  const [searchTrack, setSearchTrack] = useState<string>("all");
  const [searchResults, setSearchResults] = useState<CommunityUserCard[]>([]);
  const [searching, setSearching] = useState(false);

  // Study Groups
  const [myGroups, setMyGroups] = useState<StudyGroupItem[]>([]);
  const [discoverGroups, setDiscoverGroups] = useState<StudyGroupItem[]>([]);
  const [groupSearchQ, setGroupSearchQ] = useState("");
  const [showCreateGroup, setShowCreateGroup] = useState(false);
  const [newGrpName, setNewGrpName] = useState("");
  const [newGrpDesc, setNewGrpDesc] = useState("");
  const [newGrpTrack, setNewGrpTrack] = useState<TrackId>(activeTrack.id);
  const [newGrpSubject, setNewGrpSubject] = useState("All Subjects");
  const [newGrpPublic, setNewGrpPublic] = useState(true);
  const [newGrpMemberIds, setNewGrpMemberIds] = useState<string[]>([]);
  const [creatingGroup, setCreatingGroup] = useState(false);

  // Active Chat Room
  const [activeRoom, setActiveRoom] = useState<{
    room_type: "dm" | "group";
    target_id: string;
    title: string;
    subtitle: string;
  } | null>(null);
  const [messages, setMessages] = useState<CommunityChatMessage[]>([]);
  const [msgInput, setMsgInput] = useState("");
  const [sendingMsg, setSendingMsg] = useState(false);
  const [showInviteModal, setShowInviteModal] = useState(false);
  const [inviteSelection, setInviteSelection] = useState<string[]>([]);
  const msgEndRef = useRef<HTMLDivElement>(null);

  // Live Study Call Modal (GetStream Video/Audio)
  const [activeCall, setActiveCall] = useState<StudyCallSession | null>(null);
  const [startingCall, setStartingCall] = useState(false);

  const flashBanner = (msg: string) => {
    setBannerMsg(msg);
    setErrorMsg(null);
    setTimeout(() => setBannerMsg(null), 3500);
  };

  const loadAll = async () => {
    try {
      const [connRes, grpRes] = await Promise.all([
        api.getConnections(),
        api.listStudyGroups({ q: groupSearchQ }),
      ]);
      setFriends(connRes.friends);
      setIncoming(connRes.incoming_requests);
      setOutgoing(connRes.outgoing_requests);
      setMyGroups(grpRes.my_groups);
      setDiscoverGroups(grpRes.discover_groups);

      // Auto-select first available chat room if none selected
      setActiveRoom((prev) => {
        if (prev) return prev;
        if (grpRes.my_groups.length > 0) {
          const g = grpRes.my_groups[0];
          return {
            room_type: "group",
            target_id: g.id,
            title: g.name,
            subtitle: `${g.member_count} members • ${g.focus_subject}`,
          };
        }
        if (connRes.friends.length > 0) {
          const f = connRes.friends[0];
          return {
            room_type: "dm",
            target_id: f.user.id,
            title: f.user.full_name,
            subtitle: f.user.school_or_country || f.user.active_track.toUpperCase(),
          };
        }
        return null;
      });
    } catch (e: unknown) {
      setErrorMsg(e instanceof Error ? e.message : "Could not load study community.");
    } finally {
      setLoading(false);
    }
  };

  const runStudentSearch = async (qVal = searchQ, trackVal = searchTrack) => {
    setSearching(true);
    try {
      const res = await api.searchStudents({ q: qVal, exam_track: trackVal, limit: 30 });
      setSearchResults(res.users);
    } catch {
      // ignore
    } finally {
      setSearching(false);
    }
  };

  useEffect(() => {
    loadAll();
    runStudentSearch("", "all");
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // Poll active room messages every 2.5s while viewing Chats
  useEffect(() => {
    if (!activeRoom || tab !== "chats") return;
    let mounted = true;
    const fetchMsgs = async () => {
      try {
        const res = await api.getCommunityMessages(activeRoom.room_type, activeRoom.target_id);
        if (!mounted) return;
        setMessages((prev) => {
          if (prev.length !== res.messages.length || prev[prev.length - 1]?.id !== res.messages[res.messages.length - 1]?.id) {
            setTimeout(() => {
              if (msgEndRef.current) {
                msgEndRef.current.scrollTop = msgEndRef.current.scrollHeight;
              }
            }, 30);
          }
          return res.messages;
        });
      } catch {
        // ignore transient errors
      }
    };
    fetchMsgs();
    const timer = setInterval(fetchMsgs, 2500);
    return () => {
      mounted = false;
      clearInterval(timer);
    };
  }, [activeRoom, tab]);

  const handleAddFriend = async (targetUserId: string) => {
    try {
      const res = await api.sendConnectionRequest(targetUserId);
      flashBanner(res.message);
      await Promise.all([loadAll(), runStudentSearch()]);
    } catch (e: unknown) {
      setErrorMsg(e instanceof Error ? e.message : "Could not send request.");
    }
  };

  const handleRespondRequest = async (connectionId: string, action: "accept" | "decline") => {
    try {
      await api.respondConnectionRequest(connectionId, action);
      flashBanner(action === "accept" ? "Study partner request accepted!" : "Request declined.");
      await Promise.all([loadAll(), runStudentSearch()]);
    } catch (e: unknown) {
      setErrorMsg(e instanceof Error ? e.message : "Failed to respond to request.");
    }
  };

  const handleCreateGroup = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newGrpName.trim()) return;
    setCreatingGroup(true);
    try {
      const created = await api.createStudyGroup({
        name: newGrpName.trim(),
        description: newGrpDesc.trim(),
        exam_track: newGrpTrack,
        focus_subject: newGrpSubject,
        is_public: newGrpPublic,
        member_ids: newGrpMemberIds,
      });
      setNewGrpName("");
      setNewGrpDesc("");
      setNewGrpMemberIds([]);
      setShowCreateGroup(false);
      await loadAll();
      setActiveRoom({
        room_type: "group",
        target_id: created.id,
        title: created.name,
        subtitle: `${created.member_count} members • ${created.focus_subject}`,
      });
      setTab("chats");
      flashBanner(`Study group "${created.name}" created!`);
    } catch (e: unknown) {
      setErrorMsg(e instanceof Error ? e.message : "Could not create study group.");
    } finally {
      setCreatingGroup(false);
    }
  };

  const handleJoinGroup = async (grp: StudyGroupItem) => {
    try {
      await api.joinStudyGroup(grp.id);
      await loadAll();
      setActiveRoom({
        room_type: "group",
        target_id: grp.id,
        title: grp.name,
        subtitle: `${grp.member_count + 1} members • ${grp.focus_subject}`,
      });
      setTab("chats");
      flashBanner(`Joined "${grp.name}"!`);
    } catch (e: unknown) {
      setErrorMsg(e instanceof Error ? e.message : "Could not join group.");
    }
  };

  const handleLeaveGroup = async (groupId: string) => {
    try {
      await api.leaveStudyGroup(groupId);
      if (activeRoom?.room_type === "group" && activeRoom.target_id === groupId) {
        setActiveRoom(null);
        setMessages([]);
      }
      await loadAll();
      flashBanner("Left study group.");
    } catch (e: unknown) {
      setErrorMsg(e instanceof Error ? e.message : "Could not leave group.");
    }
  };

  const handleInviteFriendsToGroup = async () => {
    if (!activeRoom || activeRoom.room_type !== "group" || inviteSelection.length === 0) return;
    try {
      const res = await api.inviteToStudyGroup(activeRoom.target_id, inviteSelection);
      setInviteSelection([]);
      setShowInviteModal(false);
      await loadAll();
      flashBanner(`Added ${res.added_count} study partner(s) to the group!`);
    } catch (e: unknown) {
      setErrorMsg(e instanceof Error ? e.message : "Could not invite partners.");
    }
  };

  const handleSendMessage = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!activeRoom || !msgInput.trim() || sendingMsg) return;
    const body = msgInput.trim();
    setMsgInput("");
    setSendingMsg(true);
    try {
      const sent = await api.sendCommunityMessage(activeRoom.room_type, activeRoom.target_id, body);
      setMessages((prev) => [...prev, sent]);
      setTimeout(() => {
        if (msgEndRef.current) msgEndRef.current.scrollTop = msgEndRef.current.scrollHeight;
      }, 30);
    } catch (e: unknown) {
      setErrorMsg(e instanceof Error ? e.message : "Message failed to send.");
    } finally {
      setSendingMsg(false);
    }
  };

  const handleStartOrJoinCall = async (
    room_type: "dm" | "group",
    target_id: string,
    media_mode: "video" | "audio",
    notify_chat = true
  ) => {
    if (startingCall) return;
    setStartingCall(true);
    setErrorMsg(null);
    try {
      const session = await api.joinStudyCall({
        room_type,
        target_id,
        media_mode,
        notify_chat,
      });
      setActiveCall(session);
      loadAll();
    } catch (e: unknown) {
      setErrorMsg(e instanceof Error ? e.message : "Could not launch study call.");
    } finally {
      setStartingCall(false);
    }
  };

  const activeGroupObj =
    activeRoom?.room_type === "group"
      ? myGroups.find((g) => g.id === activeRoom.target_id) || null
      : null;

  const invitableFriends = activeGroupObj
    ? friends.filter((f) => !activeGroupObj.members.some((m) => m.id === f.user.id))
    : [];

  return (
    <div className="space-y-5">
      {/* Live Multi-Participant Video/Audio Study Call Modal */}
      {activeCall && (
        <StudyCallModal
          session={activeCall}
          onClose={() => {
            setActiveCall(null);
            loadAll();
          }}
        />
      )}

      {/* Top Community Hub Banner */}
      <div className="bg-white rounded-2xl border border-slate-200 p-5 shadow-2xs flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
        <div className="space-y-1">
          <div className="inline-flex items-center gap-1.5 rounded-full bg-emerald-50 border border-emerald-200 px-3 py-0.5 text-[11px] font-bold text-emerald-800">
            <Users className="h-3.5 w-3.5" />
            Peer Study Network • 1-on-1 &amp; Group Calls
          </div>
          <h1 className="text-xl font-extrabold text-slate-900">
            Nigerian Medical Study Community
          </h1>
          <p className="text-xs text-slate-600">
            Find study partners preparing for MDCN, MBBS &amp; Residency Primaries, build study groups, chat, and launch live video/audio study rooms together.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <div className="inline-flex rounded-xl bg-slate-100 p-1 border border-slate-200">
            <button
              type="button"
              onClick={() => setTab("chats")}
              className={`inline-flex items-center gap-1.5 rounded-lg px-3.5 py-2 text-xs font-bold transition-all ${
                tab === "chats" ? "bg-white text-slate-900 shadow-2xs" : "text-slate-600 hover:text-slate-900"
              }`}
            >
              <MessageCircle className="h-3.5 w-3.5 text-emerald-600" />
              Chats &amp; Calls
            </button>
            <button
              type="button"
              onClick={() => {
                setTab("discover");
                runStudentSearch();
              }}
              className={`inline-flex items-center gap-1.5 rounded-lg px-3.5 py-2 text-xs font-bold transition-all ${
                tab === "discover" ? "bg-white text-slate-900 shadow-2xs" : "text-slate-600 hover:text-slate-900"
              }`}
            >
              <Search className="h-3.5 w-3.5 text-sky-600" />
              Find Students
              {incoming.length > 0 && (
                <span className="rounded-full bg-rose-600 text-white px-1.5 py-0.2 text-[10px] font-extrabold">
                  {incoming.length}
                </span>
              )}
            </button>
            <button
              type="button"
              onClick={() => setTab("groups")}
              className={`inline-flex items-center gap-1.5 rounded-lg px-3.5 py-2 text-xs font-bold transition-all ${
                tab === "groups" ? "bg-white text-slate-900 shadow-2xs" : "text-slate-600 hover:text-slate-900"
              }`}
            >
              <Users className="h-3.5 w-3.5 text-indigo-600" />
              Study Groups ({myGroups.length})
            </button>
          </div>
        </div>
      </div>

      {/* Feedback Alerts */}
      {bannerMsg && (
        <div className="rounded-xl bg-emerald-50 border border-emerald-200 px-4 py-2.5 text-xs font-semibold text-emerald-800 flex items-center justify-between">
          <span>{bannerMsg}</span>
          <button onClick={() => setBannerMsg(null)} className="text-emerald-700">
            <X className="h-3.5 w-3.5" />
          </button>
        </div>
      )}
      {errorMsg && (
        <div className="rounded-xl bg-rose-50 border border-rose-200 px-4 py-2.5 text-xs font-semibold text-rose-800 flex items-center justify-between">
          <span>{errorMsg}</span>
          <button onClick={() => setErrorMsg(null)} className="text-rose-700">
            <X className="h-3.5 w-3.5" />
          </button>
        </div>
      )}

      {/* Pending Incoming Requests Strip (Visible on any tab!) */}
      {incoming.length > 0 && (
        <div className="rounded-2xl bg-amber-50/90 border border-amber-200 p-4 space-y-2.5">
          <div className="text-xs font-extrabold text-amber-950 flex items-center gap-1.5">
            <UserPlus className="h-4 w-4 text-amber-700" />
            Incoming Study Partner Requests ({incoming.length})
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-2.5">
            {incoming.map((req) => (
              <div
                key={req.connection_id}
                className="bg-white rounded-xl border border-amber-200 px-3.5 py-2.5 flex items-center justify-between gap-3"
              >
                <div className="flex items-center gap-2.5 min-w-0">
                  <div
                    className={`h-8 w-8 rounded-full ${
                      AVATAR_BG[req.user.avatar_color] || "bg-emerald-600"
                    } text-white text-xs font-extrabold flex items-center justify-center shrink-0`}
                  >
                    {initialsOf(req.user.full_name)}
                  </div>
                  <div className="min-w-0">
                    <div className="text-xs font-bold text-slate-900 truncate">{req.user.full_name}</div>
                    <div className="text-[11px] text-slate-500 truncate">
                      {req.user.school_or_country || req.user.active_track.toUpperCase()}
                    </div>
                  </div>
                </div>
                <div className="flex items-center gap-1.5 shrink-0">
                  <button
                    onClick={() => handleRespondRequest(req.connection_id, "accept")}
                    className="inline-flex items-center gap-1 rounded-lg bg-emerald-600 px-2.5 py-1.5 text-[11px] font-bold text-white hover:bg-emerald-700"
                  >
                    <Check className="h-3 w-3" /> Accept
                  </button>
                  <button
                    onClick={() => handleRespondRequest(req.connection_id, "decline")}
                    className="rounded-lg border border-slate-200 bg-white px-2.5 py-1.5 text-[11px] font-semibold text-slate-600 hover:bg-rose-50 hover:text-rose-700"
                  >
                    Decline
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* =================================================================== */}
      {/* TAB 1: CHATS & LIVE STUDY CALLS                                     */}
      {/* =================================================================== */}
      {tab === "chats" && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
          {/* Sidebar: Study Groups & Study Partners */}
          <div className="bg-white rounded-2xl border border-slate-200 p-4 space-y-4 h-[620px] flex flex-col shadow-2xs">
            <div className="flex items-center justify-between">
              <span className="text-xs font-extrabold uppercase tracking-wider text-slate-500">
                Study Rooms
              </span>
              <button
                type="button"
                onClick={() => {
                  setTab("groups");
                  setShowCreateGroup(true);
                }}
                className="inline-flex items-center gap-1 rounded-lg bg-emerald-50 border border-emerald-200 px-2.5 py-1 text-[11px] font-bold text-emerald-800 hover:bg-emerald-100"
              >
                <Plus className="h-3 w-3" /> New Group
              </button>
            </div>

            <div className="flex-1 overflow-y-auto space-y-4 pr-1">
              {/* My Study Groups */}
              <div className="space-y-1.5">
                <div className="text-[10.5px] font-bold uppercase tracking-wider text-slate-400 px-1">
                  My Study Groups ({myGroups.length})
                </div>
                {myGroups.length === 0 ? (
                  <button
                    type="button"
                    onClick={() => setTab("groups")}
                    className="w-full text-left rounded-xl border border-dashed border-slate-200 p-3 text-xs text-slate-500 hover:border-emerald-300 hover:text-emerald-700"
                  >
                    + Create or join a Study Group to revise together
                  </button>
                ) : (
                  myGroups.map((g) => {
                    const isSelected = activeRoom?.room_type === "group" && activeRoom.target_id === g.id;
                    return (
                      <button
                        key={g.id}
                        type="button"
                        onClick={() =>
                          setActiveRoom({
                            room_type: "group",
                            target_id: g.id,
                            title: g.name,
                            subtitle: `${g.member_count} members • ${g.focus_subject}`,
                          })
                        }
                        className={`w-full text-left rounded-xl p-2.5 border transition-all flex items-start justify-between gap-2 ${
                          isSelected
                            ? "bg-emerald-50 border-emerald-300"
                            : "bg-white border-transparent hover:bg-slate-50 hover:border-slate-200"
                        }`}
                      >
                        <div className="min-w-0">
                          <div className="flex items-center gap-1.5">
                            <span className="text-xs font-bold text-slate-900 truncate">{g.name}</span>
                            {g.active_call_id && (
                              <span className="inline-flex items-center gap-1 rounded-full bg-emerald-600 text-white px-1.5 py-0.2 text-[9px] font-bold shrink-0">
                                <Radio className="h-2.5 w-2.5 animate-pulse" />
                                Live
                              </span>
                            )}
                          </div>
                          <div className="text-[11px] text-slate-500 truncate mt-0.5">
                            {g.last_message || `${g.member_count} members • ${g.focus_subject}`}
                          </div>
                        </div>
                        <span className="text-[10px] font-bold text-slate-400 shrink-0">
                          {g.member_count}
                        </span>
                      </button>
                    );
                  })
                )}
              </div>

              {/* Study Partners (1-on-1 DMs) */}
              <div className="space-y-1.5">
                <div className="text-[10.5px] font-bold uppercase tracking-wider text-slate-400 px-1">
                  Study Partners ({friends.length})
                </div>
                {friends.length === 0 ? (
                  <button
                    type="button"
                    onClick={() => {
                      setTab("discover");
                      runStudentSearch();
                    }}
                    className="w-full text-left rounded-xl border border-dashed border-slate-200 p-3 text-xs text-slate-500 hover:border-sky-300 hover:text-sky-700"
                  >
                    + Search &amp; add students to chat and study 1-on-1
                  </button>
                ) : (
                  friends.map((f) => {
                    const isSelected = activeRoom?.room_type === "dm" && activeRoom.target_id === f.user.id;
                    return (
                      <button
                        key={f.connection_id}
                        type="button"
                        onClick={() =>
                          setActiveRoom({
                            room_type: "dm",
                            target_id: f.user.id,
                            title: f.user.full_name,
                            subtitle: f.user.school_or_country || f.user.active_track.toUpperCase(),
                          })
                        }
                        className={`w-full text-left rounded-xl p-2.5 border transition-all flex items-center gap-2.5 ${
                          isSelected
                            ? "bg-sky-50 border-sky-300"
                            : "bg-white border-transparent hover:bg-slate-50 hover:border-slate-200"
                        }`}
                      >
                        <div
                          className={`h-8 w-8 rounded-full ${
                            AVATAR_BG[f.user.avatar_color] || "bg-emerald-600"
                          } text-white text-[11px] font-extrabold flex items-center justify-center shrink-0`}
                        >
                          {initialsOf(f.user.full_name)}
                        </div>
                        <div className="min-w-0 flex-1">
                          <div className="text-xs font-bold text-slate-900 truncate">
                            {f.user.full_name}
                          </div>
                          <div className="text-[11px] text-slate-500 truncate">
                            {f.last_message || f.user.school_or_country || "Connected partner"}
                          </div>
                        </div>
                      </button>
                    );
                  })
                )}
              </div>
            </div>
          </div>

          {/* Active Chat Room & Call Controls */}
          <div className="lg:col-span-2 bg-white rounded-2xl border border-slate-200 h-[620px] flex flex-col overflow-hidden shadow-2xs">
            {activeRoom ? (
              <>
                {/* Room Header */}
                <div className="px-5 py-3.5 border-b border-slate-100 bg-slate-50/70 flex flex-wrap items-center justify-between gap-3">
                  <div className="min-w-0">
                    <div className="text-sm font-extrabold text-slate-900 truncate">
                      {activeRoom.title}
                    </div>
                    <div className="text-[11px] text-slate-500 truncate">{activeRoom.subtitle}</div>
                  </div>
                  <div className="flex flex-wrap items-center gap-2">
                    {activeRoom.room_type === "group" && (
                      <button
                        type="button"
                        onClick={() => setShowInviteModal((v) => !v)}
                        className="inline-flex items-center gap-1 rounded-xl border border-slate-200 bg-white px-3 py-1.5 text-xs font-bold text-slate-700 hover:bg-slate-50"
                      >
                        <UserPlus className="h-3.5 w-3.5 text-indigo-600" />
                        Invite
                      </button>
                    )}
                    <button
                      type="button"
                      disabled={startingCall}
                      onClick={() =>
                        handleStartOrJoinCall(activeRoom.room_type, activeRoom.target_id, "audio", true)
                      }
                      className="inline-flex items-center gap-1.5 rounded-xl border border-emerald-200 bg-emerald-50 px-3 py-1.5 text-xs font-bold text-emerald-800 hover:bg-emerald-100 disabled:opacity-60"
                    >
                      <PhoneCall className="h-3.5 w-3.5" />
                      Voice Call
                    </button>
                    <button
                      type="button"
                      disabled={startingCall}
                      onClick={() =>
                        handleStartOrJoinCall(activeRoom.room_type, activeRoom.target_id, "video", true)
                      }
                      className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-600 px-3.5 py-1.5 text-xs font-bold text-white hover:bg-emerald-700 disabled:opacity-60 shadow-2xs"
                    >
                      {startingCall ? (
                        <Loader2 className="h-3.5 w-3.5 animate-spin" />
                      ) : (
                        <Video className="h-3.5 w-3.5" />
                      )}
                      Video Call
                    </button>
                  </div>
                </div>

                {/* Inline Group Invite Drawer */}
                {showInviteModal && activeRoom.room_type === "group" && (
                  <div className="px-5 py-3 bg-indigo-50/70 border-b border-indigo-200 space-y-2.5">
                    <div className="flex items-center justify-between text-xs font-bold text-indigo-950">
                      <span>Add Study Partners to {activeRoom.title}</span>
                      <button onClick={() => setShowInviteModal(false)}>
                        <X className="h-3.5 w-3.5 text-indigo-700" />
                      </button>
                    </div>
                    {invitableFriends.length === 0 ? (
                      <p className="text-[11px] text-indigo-800">
                        All your current study partners are already in this group — or search and add more students first!
                      </p>
                    ) : (
                      <div className="flex flex-wrap items-center gap-2">
                        {invitableFriends.map((f) => {
                          const checked = inviteSelection.includes(f.user.id);
                          return (
                            <button
                              key={f.user.id}
                              type="button"
                              onClick={() =>
                                setInviteSelection((prev) =>
                                  checked ? prev.filter((id) => id !== f.user.id) : [...prev, f.user.id]
                                )
                              }
                              className={`rounded-full px-3 py-1 text-xs font-semibold border ${
                                checked
                                  ? "bg-indigo-600 border-indigo-600 text-white"
                                  : "bg-white border-indigo-200 text-indigo-900"
                              }`}
                            >
                              {checked ? "✓ " : "+ "}
                              {f.user.full_name}
                            </button>
                          );
                        })}
                        <button
                          type="button"
                          disabled={inviteSelection.length === 0}
                          onClick={handleInviteFriendsToGroup}
                          className="rounded-xl bg-slate-900 px-3 py-1 text-xs font-bold text-white hover:bg-slate-800 disabled:opacity-50"
                        >
                          Add Selected ({inviteSelection.length})
                        </button>
                      </div>
                    )}
                  </div>
                )}

                {/* Active Group Call Banner */}
                {activeGroupObj?.active_call_id && (
                  <div className="px-5 py-2.5 bg-emerald-600 text-white flex items-center justify-between gap-3 text-xs">
                    <div className="flex items-center gap-2 font-semibold">
                      <Radio className="h-4 w-4 animate-pulse" />
                      Live Study Call active (started by {activeGroupObj.active_call_started_by || "member"})
                    </div>
                    <button
                      type="button"
                      onClick={() =>
                        handleStartOrJoinCall("group", activeGroupObj.id, "video", false)
                      }
                      className="rounded-lg bg-white px-3 py-1 text-xs font-extrabold text-emerald-800 hover:bg-emerald-50"
                    >
                      Join Call Now
                    </button>
                  </div>
                )}

                {/* Messages Feed */}
                <div ref={msgEndRef} className="flex-1 overflow-y-auto p-5 space-y-3">
                  {messages.length === 0 ? (
                    <div className="h-full flex flex-col items-center justify-center text-center text-xs text-slate-400">
                      <MessageCircle className="h-8 w-8 text-slate-300 mb-2" />
                      <div className="font-bold text-slate-600">Start the study conversation!</div>
                      <p className="mt-1 max-w-sm">
                        Share high-yield notes, quiz each other on FMOH/NCDC protocols, or click Video/Voice Call above to study live.
                      </p>
                    </div>
                  ) : (
                    messages.map((m) => {
                      const isMe = m.sender_id === user.id;
                      if (m.message_type === "system") {
                        return (
                          <div key={m.id} className="text-center">
                            <span className="inline-block rounded-full bg-slate-100 px-3 py-1 text-[11px] font-medium text-slate-500">
                              {m.content}
                            </span>
                          </div>
                        );
                      }
                      if (m.message_type === "call_invite") {
                        return (
                          <div key={m.id} className="flex justify-center">
                            <div className="rounded-2xl border border-emerald-200 bg-emerald-50/90 px-4 py-3 flex flex-wrap items-center justify-between gap-3 max-w-md w-full">
                              <div className="flex items-center gap-2.5">
                                <span className="h-8 w-8 rounded-xl bg-emerald-600 text-white flex items-center justify-center shrink-0">
                                  {m.metadata?.media_mode === "audio" ? (
                                    <PhoneCall className="h-4 w-4" />
                                  ) : (
                                    <Video className="h-4 w-4" />
                                  )}
                                </span>
                                <div className="text-xs">
                                  <div className="font-bold text-emerald-950">{m.content}</div>
                                  <div className="text-[10.5px] text-emerald-700">
                                    Click to enter the shared study call room
                                  </div>
                                </div>
                              </div>
                              <button
                                type="button"
                                onClick={() =>
                                  handleStartOrJoinCall(
                                    activeRoom.room_type,
                                    activeRoom.target_id,
                                    m.metadata?.media_mode === "audio" ? "audio" : "video",
                                    false
                                  )
                                }
                                className="rounded-xl bg-emerald-600 px-3.5 py-1.5 text-xs font-bold text-white hover:bg-emerald-700"
                              >
                                Join Call
                              </button>
                            </div>
                          </div>
                        );
                      }
                      return (
                        <div key={m.id} className={`flex ${isMe ? "justify-end" : "justify-start"}`}>
                          <div
                            className={`max-w-[78%] rounded-2xl px-4 py-2.5 text-sm leading-relaxed ${
                              isMe
                                ? "bg-emerald-600 text-white rounded-br-sm"
                                : "bg-slate-100 text-slate-900 rounded-bl-sm"
                            }`}
                          >
                            {!isMe && (
                              <div className="text-[10.5px] font-bold text-emerald-800 mb-0.5">
                                {m.sender_name}
                                {m.sender_school ? ` • ${m.sender_school}` : ""}
                              </div>
                            )}
                            <div className="whitespace-pre-wrap text-[13.5px]">{m.content}</div>
                          </div>
                        </div>
                      );
                    })
                  )}
                </div>

                {/* Message Composer */}
                <form
                  onSubmit={handleSendMessage}
                  className="p-3.5 border-t border-slate-100 bg-slate-50/60 flex items-center gap-2"
                >
                  <input
                    value={msgInput}
                    onChange={(e) => setMsgInput(e.target.value)}
                    placeholder={`Message ${activeRoom.title}...`}
                    className="flex-1 rounded-xl border border-slate-300 bg-white px-3.5 py-2.5 text-sm focus:border-emerald-500 focus:outline-none"
                  />
                  <button
                    type="submit"
                    disabled={sendingMsg || !msgInput.trim()}
                    className="inline-flex items-center gap-1.5 rounded-xl bg-slate-900 px-4 py-2.5 text-xs font-bold text-white hover:bg-slate-800 disabled:opacity-50"
                  >
                    <Send className="h-3.5 w-3.5" />
                    Send
                  </button>
                </form>
              </>
            ) : (
              <div className="flex-1 flex flex-col items-center justify-center p-8 text-center space-y-3">
                <Users className="h-10 w-10 text-emerald-600/70" />
                <div className="text-base font-extrabold text-slate-900">
                  Connect with Fellow Nigerian Medical Students
                </div>
                <p className="text-xs text-slate-500 max-w-md">
                  Search for classmates or MDCN/MBBS/Primaries peers to add as study partners, or create a study group to chat and host live voice/video revision calls.
                </p>
                <div className="flex flex-wrap items-center justify-center gap-2 pt-1">
                  <button
                    type="button"
                    onClick={() => {
                      setTab("discover");
                      runStudentSearch();
                    }}
                    className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-600 px-4 py-2.5 text-xs font-bold text-white hover:bg-emerald-700"
                  >
                    <Search className="h-3.5 w-3.5" />
                    Find Study Partners
                  </button>
                  <button
                    type="button"
                    onClick={() => {
                      setTab("groups");
                      setShowCreateGroup(true);
                    }}
                    className="inline-flex items-center gap-1.5 rounded-xl border border-slate-300 bg-white px-4 py-2.5 text-xs font-bold text-slate-800 hover:bg-slate-50"
                  >
                    <Plus className="h-3.5 w-3.5" />
                    Create Study Group
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* =================================================================== */}
      {/* TAB 2: FIND STUDENTS (SEARCH & ADD STUDY PARTNERS)                  */}
      {/* =================================================================== */}
      {tab === "discover" && (
        <div className="space-y-4">
          <form
            onSubmit={(e) => {
              e.preventDefault();
              runStudentSearch();
            }}
            className="bg-white rounded-2xl border border-slate-200 p-4 flex flex-col sm:flex-row items-stretch sm:items-center gap-2.5 shadow-2xs"
          >
            <div className="relative flex-1">
              <Search className="h-4 w-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
              <input
                value={searchQ}
                onChange={(e) => setSearchQ(e.target.value)}
                placeholder="Search students by name, email, medical school (e.g. UNILAG, UI, Ukraine), or specialty..."
                className="w-full rounded-xl border border-slate-300 bg-slate-50 pl-10 pr-3.5 py-2.5 text-xs text-slate-900 focus:bg-white focus:border-emerald-500 focus:outline-none"
              />
            </div>
            <select
              value={searchTrack}
              onChange={(e) => {
                setSearchTrack(e.target.value);
                runStudentSearch(searchQ, e.target.value);
              }}
              className="rounded-xl border border-slate-300 bg-white px-3 py-2.5 text-xs font-semibold text-slate-800"
            >
              <option value="all">All Exam Tracks</option>
              {tracks.map((t) => (
                <option key={t.id} value={t.id}>
                  {t.short_name}
                </option>
              ))}
            </select>
            <button
              type="submit"
              disabled={searching}
              className="inline-flex items-center justify-center gap-1.5 rounded-xl bg-slate-900 px-5 py-2.5 text-xs font-bold text-white hover:bg-slate-800 disabled:opacity-60"
            >
              {searching ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <Search className="h-3.5 w-3.5" />}
              Search
            </button>
          </form>

          {loading || searching ? (
            <div className="py-12 text-center text-xs text-slate-500 flex items-center justify-center gap-2">
              <Loader2 className="h-4 w-4 animate-spin text-emerald-600" />
              Searching registered students...
            </div>
          ) : searchResults.length === 0 ? (
            <div className="bg-white rounded-2xl border border-slate-200 p-10 text-center text-xs text-slate-500">
              No students matched your search yet. Try clearing the filter or invite a classmate to register on MedPrep NG!
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {searchResults.map((stu) => (
                <div
                  key={stu.id}
                  className="bg-white rounded-2xl border border-slate-200 p-5 flex flex-col justify-between gap-4 shadow-2xs hover:border-emerald-300 transition-all"
                >
                  <div className="space-y-2.5">
                    <div className="flex items-start gap-3">
                      <div
                        className={`h-11 w-11 rounded-xl ${
                          AVATAR_BG[stu.avatar_color] || "bg-emerald-600"
                        } text-white text-sm font-extrabold flex items-center justify-center shrink-0`}
                      >
                        {initialsOf(stu.full_name)}
                      </div>
                      <div className="min-w-0">
                        <div className="text-sm font-extrabold text-slate-900 truncate">
                          {stu.full_name}
                        </div>
                        <div className="text-[11px] text-slate-500 truncate flex items-center gap-1 mt-0.5">
                          <GraduationCap className="h-3 w-3 shrink-0" />
                          {stu.school_or_country || "Medical Student"}
                        </div>
                      </div>
                    </div>

                    <div className="flex flex-wrap gap-1.5">
                      <span
                        className={`text-[10px] font-bold px-2 py-0.5 rounded-full border uppercase ${
                          TRACK_BADGE[stu.active_track] || TRACK_BADGE.mdcn
                        }`}
                      >
                        {stu.active_track}
                      </span>
                      {stu.current_level && (
                        <span className="text-[10px] font-semibold px-2 py-0.5 rounded-full bg-slate-100 text-slate-700">
                          {stu.current_level}
                        </span>
                      )}
                      {stu.target_specialty && (
                        <span className="text-[10px] font-semibold px-2 py-0.5 rounded-full bg-indigo-50 text-indigo-800">
                          {stu.target_specialty}
                        </span>
                      )}
                    </div>

                    {stu.bio && (
                      <p className="text-[11.5px] text-slate-600 line-clamp-2 leading-relaxed">
                        {stu.bio}
                      </p>
                    )}
                  </div>

                  <div className="pt-2 border-t border-slate-100 flex items-center gap-2">
                    {stu.connection_status === "accepted" ? (
                      <>
                        <button
                          type="button"
                          onClick={() => {
                            setActiveRoom({
                              room_type: "dm",
                              target_id: stu.id,
                              title: stu.full_name,
                              subtitle: stu.school_or_country || stu.active_track.toUpperCase(),
                            });
                            setTab("chats");
                          }}
                          className="flex-1 inline-flex items-center justify-center gap-1.5 rounded-xl bg-slate-900 px-3 py-2 text-xs font-bold text-white hover:bg-slate-800"
                        >
                          <MessageCircle className="h-3.5 w-3.5" />
                          Chat
                        </button>
                        <button
                          type="button"
                          onClick={() => handleStartOrJoinCall("dm", stu.id, "video", true)}
                          className="inline-flex items-center justify-center gap-1 rounded-xl bg-emerald-600 px-3 py-2 text-xs font-bold text-white hover:bg-emerald-700"
                        >
                          <Video className="h-3.5 w-3.5" />
                          Call
                        </button>
                      </>
                    ) : stu.connection_status === "pending_sent" ? (
                      <span className="w-full inline-flex items-center justify-center gap-1.5 rounded-xl bg-slate-100 border border-slate-200 px-3 py-2 text-xs font-bold text-slate-600">
                        <UserCheck className="h-3.5 w-3.5" />
                        Request Sent
                      </span>
                    ) : stu.connection_status === "pending_received" && stu.connection_id ? (
                      <button
                        type="button"
                        onClick={() => handleRespondRequest(stu.connection_id!, "accept")}
                        className="w-full inline-flex items-center justify-center gap-1.5 rounded-xl bg-emerald-600 px-3 py-2 text-xs font-bold text-white hover:bg-emerald-700"
                      >
                        <Check className="h-3.5 w-3.5" />
                        Accept Study Partner Request
                      </button>
                    ) : (
                      <button
                        type="button"
                        onClick={() => handleAddFriend(stu.id)}
                        className="w-full inline-flex items-center justify-center gap-1.5 rounded-xl bg-emerald-600 px-3 py-2 text-xs font-bold text-white hover:bg-emerald-700"
                      >
                        <UserPlus className="h-3.5 w-3.5" />
                        Add Study Partner
                      </button>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* =================================================================== */}
      {/* TAB 3: STUDY GROUPS (CREATE, MY GROUPS & DISCOVER)                  */}
      {/* =================================================================== */}
      {tab === "groups" && (
        <div className="space-y-5">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="relative flex-1 min-w-[240px] max-w-md">
              <Search className="h-4 w-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
              <input
                value={groupSearchQ}
                onChange={(e) => setGroupSearchQ(e.target.value)}
                onKeyDown={(e) => e.key === "Enter" && loadAll()}
                placeholder="Filter public study groups by name or subject..."
                className="w-full rounded-xl border border-slate-300 bg-white pl-9 pr-3 py-2 text-xs focus:border-emerald-500 focus:outline-none"
              />
            </div>
            <button
              type="button"
              onClick={() => setShowCreateGroup((v) => !v)}
              className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-600 px-4 py-2.5 text-xs font-bold text-white hover:bg-emerald-700 shadow-2xs"
            >
              <Plus className="h-4 w-4" />
              {showCreateGroup ? "Close Form" : "Create Study Group"}
            </button>
          </div>

          {/* Create Study Group Form */}
          {showCreateGroup && (
            <form
              onSubmit={handleCreateGroup}
              className="bg-white rounded-2xl border border-emerald-200 p-6 space-y-4 shadow-xs"
            >
              <h2 className="text-sm font-extrabold text-slate-900">Create a New Nigerian Medical Study Group</h2>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div className="space-y-1">
                  <label className="text-xs font-bold text-slate-700">Group Name</label>
                  <input
                    required
                    value={newGrpName}
                    onChange={(e) => setNewGrpName(e.target.value)}
                    placeholder="e.g., Nov MDCN Night Revision Squad"
                    className="w-full rounded-xl border border-slate-300 px-3.5 py-2 text-xs focus:border-emerald-500 focus:outline-none"
                  />
                </div>
                <div className="space-y-1">
                  <label className="text-xs font-bold text-slate-700">Exam Track</label>
                  <select
                    value={newGrpTrack}
                    onChange={(e) => setNewGrpTrack(e.target.value as TrackId)}
                    className="w-full rounded-xl border border-slate-300 px-3.5 py-2 text-xs bg-white font-semibold"
                  >
                    {tracks.map((t) => (
                      <option key={t.id} value={t.id}>
                        {t.name}
                      </option>
                    ))}
                  </select>
                </div>
                <div className="space-y-1">
                  <label className="text-xs font-bold text-slate-700">Focus Subject</label>
                  <input
                    value={newGrpSubject}
                    onChange={(e) => setNewGrpSubject(e.target.value)}
                    placeholder="e.g., All Subjects, O&G, Internal Medicine, Anatomy..."
                    className="w-full rounded-xl border border-slate-300 px-3.5 py-2 text-xs focus:border-emerald-500 focus:outline-none"
                  />
                </div>
                <div className="space-y-1">
                  <label className="text-xs font-bold text-slate-700">Visibility</label>
                  <div className="flex gap-2">
                    <button
                      type="button"
                      onClick={() => setNewGrpPublic(true)}
                      className={`flex-1 inline-flex items-center justify-center gap-1.5 rounded-xl border py-2 text-xs font-bold ${
                        newGrpPublic
                          ? "bg-emerald-600 border-emerald-600 text-white"
                          : "bg-slate-50 border-slate-200 text-slate-600"
                      }`}
                    >
                      <Globe className="h-3.5 w-3.5" /> Public
                    </button>
                    <button
                      type="button"
                      onClick={() => setNewGrpPublic(false)}
                      className={`flex-1 inline-flex items-center justify-center gap-1.5 rounded-xl border py-2 text-xs font-bold ${
                        !newGrpPublic
                          ? "bg-slate-900 border-slate-900 text-white"
                          : "bg-slate-50 border-slate-200 text-slate-600"
                      }`}
                    >
                      <Lock className="h-3.5 w-3.5" /> Invite Only
                    </button>
                  </div>
                </div>
                <div className="sm:col-span-2 space-y-1">
                  <label className="text-xs font-bold text-slate-700">Description / Study Schedule</label>
                  <textarea
                    rows={2}
                    value={newGrpDesc}
                    onChange={(e) => setNewGrpDesc(e.target.value)}
                    placeholder="e.g., Daily 8pm WAT live OSCE practice + 30 CBT questions review."
                    className="w-full rounded-xl border border-slate-300 px-3.5 py-2 text-xs focus:border-emerald-500 focus:outline-none"
                  />
                </div>

                {friends.length > 0 && (
                  <div className="sm:col-span-2 space-y-1.5">
                    <label className="text-xs font-bold text-slate-700">
                      Invite Connected Study Partners (Optional)
                    </label>
                    <div className="flex flex-wrap gap-1.5">
                      {friends.map((f) => {
                        const picked = newGrpMemberIds.includes(f.user.id);
                        return (
                          <button
                            key={f.user.id}
                            type="button"
                            onClick={() =>
                              setNewGrpMemberIds((prev) =>
                                picked ? prev.filter((id) => id !== f.user.id) : [...prev, f.user.id]
                              )
                            }
                            className={`rounded-full px-3 py-1 text-xs font-semibold border ${
                              picked
                                ? "bg-emerald-600 border-emerald-600 text-white"
                                : "bg-slate-50 border-slate-200 text-slate-700"
                            }`}
                          >
                            {picked ? "✓ " : "+ "}
                            {f.user.full_name}
                          </button>
                        );
                      })}
                    </div>
                  </div>
                )}
              </div>

              <div className="flex justify-end">
                <button
                  type="submit"
                  disabled={creatingGroup}
                  className="inline-flex items-center gap-2 rounded-xl bg-emerald-600 px-5 py-2.5 text-xs font-bold text-white hover:bg-emerald-700 disabled:opacity-60"
                >
                  {creatingGroup ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <Plus className="h-3.5 w-3.5" />}
                  Create Study Group
                </button>
              </div>
            </form>
          )}

          {/* My Study Groups */}
          <div className="space-y-3">
            <h3 className="text-xs font-extrabold uppercase tracking-wider text-slate-500">
              My Study Groups ({myGroups.length})
            </h3>
            {myGroups.length === 0 ? (
              <div className="bg-white rounded-2xl border border-dashed border-slate-200 p-8 text-center text-xs text-slate-500">
                You haven&apos;t joined or created a study group yet. Create one above or join a public group below!
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {myGroups.map((g) => (
                  <div
                    key={g.id}
                    className="bg-white rounded-2xl border border-slate-200 p-5 flex flex-col justify-between gap-4 shadow-2xs"
                  >
                    <div className="space-y-2">
                      <div className="flex items-center justify-between gap-2">
                        <div className="flex items-center gap-1.5">
                          <span
                            className={`text-[10px] font-bold px-2 py-0.5 rounded-full border uppercase ${
                              TRACK_BADGE[g.exam_track] || TRACK_BADGE.mdcn
                            }`}
                          >
                            {g.exam_track}
                          </span>
                          <span className="text-[11px] font-semibold text-slate-600">{g.focus_subject}</span>
                        </div>
                        {g.active_call_id && (
                          <span className="inline-flex items-center gap-1 rounded-full bg-emerald-600 text-white px-2.5 py-0.5 text-[10px] font-bold">
                            <Radio className="h-3 w-3 animate-pulse" /> Live Call
                          </span>
                        )}
                      </div>
                      <h4 className="text-sm font-extrabold text-slate-900">{g.name}</h4>
                      {g.description && <p className="text-xs text-slate-600">{g.description}</p>}
                      <div className="text-[11px] text-slate-500 font-medium">
                        {g.member_count} {g.member_count === 1 ? "member" : "members"} •{" "}
                        {g.is_public ? "Public" : "Invite-only"}
                      </div>
                    </div>

                    <div className="flex flex-wrap items-center gap-2 pt-2 border-t border-slate-100">
                      <button
                        type="button"
                        onClick={() => {
                          setActiveRoom({
                            room_type: "group",
                            target_id: g.id,
                            title: g.name,
                            subtitle: `${g.member_count} members • ${g.focus_subject}`,
                          });
                          setTab("chats");
                        }}
                        className="flex-1 inline-flex items-center justify-center gap-1.5 rounded-xl bg-slate-900 px-3 py-2 text-xs font-bold text-white hover:bg-slate-800"
                      >
                        <MessageCircle className="h-3.5 w-3.5" />
                        Open Chat
                      </button>
                      <button
                        type="button"
                        onClick={() => handleStartOrJoinCall("group", g.id, "video", !g.active_call_id)}
                        className="inline-flex items-center justify-center gap-1.5 rounded-xl bg-emerald-600 px-3.5 py-2 text-xs font-bold text-white hover:bg-emerald-700"
                      >
                        <Video className="h-3.5 w-3.5" />
                        {g.active_call_id ? "Join Call" : "Start Call"}
                      </button>
                      <button
                        type="button"
                        onClick={() => handleLeaveGroup(g.id)}
                        className="p-2 rounded-xl border border-slate-200 text-slate-500 hover:text-rose-600 hover:bg-rose-50"
                        title="Leave study group"
                      >
                        <LogOut className="h-3.5 w-3.5" />
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>

          {/* Discover Public Study Groups */}
          <div className="space-y-3">
            <h3 className="text-xs font-extrabold uppercase tracking-wider text-slate-500">
              Discover Public Study Groups ({discoverGroups.length})
            </h3>
            {discoverGroups.length === 0 ? (
              <div className="bg-white rounded-2xl border border-slate-200 p-6 text-center text-xs text-slate-500">
                No other public study groups yet — create the first public study group for your exam diet above!
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {discoverGroups.map((g) => (
                  <div
                    key={g.id}
                    className="bg-white rounded-2xl border border-slate-200 p-5 flex flex-col justify-between gap-3 shadow-2xs"
                  >
                    <div className="space-y-1.5">
                      <div className="flex items-center gap-1.5">
                        <span
                          className={`text-[10px] font-bold px-2 py-0.5 rounded-full border uppercase ${
                            TRACK_BADGE[g.exam_track] || TRACK_BADGE.mdcn
                          }`}
                        >
                          {g.exam_track}
                        </span>
                        <span className="text-[11px] font-semibold text-slate-600">{g.focus_subject}</span>
                      </div>
                      <h4 className="text-sm font-extrabold text-slate-900">{g.name}</h4>
                      {g.description && <p className="text-xs text-slate-600 line-clamp-2">{g.description}</p>}
                      <div className="text-[11px] text-slate-500">
                        {g.member_count} {g.member_count === 1 ? "member" : "members"}
                      </div>
                    </div>
                    <button
                      type="button"
                      onClick={() => handleJoinGroup(g)}
                      className="w-full rounded-xl bg-emerald-600 px-3.5 py-2 text-xs font-bold text-white hover:bg-emerald-700"
                    >
                      Join Study Group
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
