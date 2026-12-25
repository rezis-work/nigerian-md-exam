"use client";

import React, { useEffect, useRef, useState } from "react";
import {
  Call,
  ParticipantView,
  ParticipantsAudio,
  StreamCall,
  StreamVideo,
  StreamVideoClient,
  useCallStateHooks,
} from "@stream-io/video-react-sdk";
import {
  AlertCircle,
  Loader2,
  Mic,
  MicOff,
  Monitor,
  MonitorOff,
  PhoneOff,
  Radio,
  Users,
  Video,
  VideoOff,
} from "lucide-react";
import { api } from "@/lib/api";
import type { StudyCallSession } from "@/lib/types";

interface Props {
  session: StudyCallSession;
  onClose: () => void;
}

function StudyCallGrid({
  session,
  onLeave,
}: {
  session: StudyCallSession;
  onLeave: (wasLastParticipant: boolean) => void;
}) {
  const {
    useParticipants,
    useRemoteParticipants,
    useMicrophoneState,
    useCameraState,
    useScreenShareState,
  } = useCallStateHooks();

  const participants = useParticipants();
  const remoteParticipants = useRemoteParticipants();
  const { microphone, isMute: isMicMuted } = useMicrophoneState();
  const { camera, isMute: isCamOff } = useCameraState();
  const { screenShare, isMute: isScreenOff } = useScreenShareState();

  const isSharingScreen = !isScreenOff;

  const gridCols =
    participants.length <= 1
      ? "grid-cols-1 max-w-2xl mx-auto"
      : participants.length === 2
      ? "grid-cols-1 md:grid-cols-2"
      : participants.length <= 4
      ? "grid-cols-1 sm:grid-cols-2"
      : "grid-cols-1 sm:grid-cols-2 lg:grid-cols-3";

  return (
    <div className="flex flex-col h-full">
      <ParticipantsAudio participants={remoteParticipants} />

      {/* Top Call Bar */}
      <div className="px-5 py-3.5 border-b border-white/10 flex flex-wrap items-center justify-between gap-3 bg-slate-950/90">
        <div className="flex items-center gap-3 min-w-0">
          <span className="h-2.5 w-2.5 rounded-full bg-emerald-400 animate-pulse shrink-0" />
          <div className="min-w-0">
            <div className="text-sm font-extrabold text-white truncate">
              {session.room_title}
            </div>
            <div className="text-[11px] text-slate-400 flex items-center gap-2">
              <span className="inline-flex items-center gap-1">
                <Radio className="h-3 w-3 text-emerald-400" />
                {session.room_type === "group" ? "Live Study Group Call" : "1-on-1 Study Call"}
              </span>
              <span>•</span>
              <span className="inline-flex items-center gap-1">
                <Users className="h-3 w-3" />
                {participants.length} {participants.length === 1 ? "student" : "students"} in call
              </span>
            </div>
          </div>
        </div>

        <button
          type="button"
          onClick={() => onLeave(remoteParticipants.length === 0)}
          className="inline-flex items-center gap-1.5 rounded-xl bg-rose-600 px-3.5 py-2 text-xs font-bold text-white hover:bg-rose-700"
        >
          <PhoneOff className="h-3.5 w-3.5" />
          Leave Call
        </button>
      </div>

      {/* Responsive Participant Video/Audio Grid */}
      <div className="flex-1 overflow-y-auto p-5 bg-gradient-to-br from-slate-950 via-slate-900 to-emerald-950">
        <div className={`grid ${gridCols} gap-4 h-full auto-rows-fr`}>
          {participants.map((p) => {
            const hasVideo = Boolean(p.publishedTracks?.length && p.videoStream);
            const displayName = p.name || p.userId || "Student";
            const initials =
              displayName
                .split(" ")
                .filter(Boolean)
                .slice(0, 2)
                .map((x) => x[0]?.toUpperCase())
                .join("") || "ST";

            return (
              <div
                key={p.sessionId}
                className={`relative rounded-2xl overflow-hidden bg-white/5 border min-h-[220px] flex items-center justify-center transition-all ${
                  p.isSpeaking
                    ? "border-emerald-400 ring-2 ring-emerald-400/35"
                    : "border-white/10"
                }`}
              >
                {hasVideo ? (
                  <div className="w-full h-full min-h-[220px] [&_.str-video__participant-view]:!w-full [&_.str-video__participant-view]:!h-full [&_video]:!w-full [&_video]:!h-full [&_video]:!min-h-[220px] [&_video]:!object-cover">
                    <ParticipantView participant={p} muteAudio={p.isLocalParticipant} />
                  </div>
                ) : (
                  <div className="flex flex-col items-center justify-center p-6 text-center">
                    <div
                      className={`h-16 w-16 rounded-2xl flex items-center justify-center text-xl font-extrabold shadow-inner ${
                        p.isSpeaking
                          ? "bg-emerald-500 text-white"
                          : "bg-white/15 text-white border border-white/20"
                      }`}
                    >
                      {initials}
                    </div>
                    <div className="mt-3 text-sm font-bold text-white">{displayName}</div>
                    <div className="text-[11px] text-slate-400 mt-0.5">
                      {p.isSpeaking ? "Speaking..." : "Camera off"}
                    </div>
                  </div>
                )}

                <div className="absolute bottom-2.5 left-2.5 inline-flex items-center gap-1.5 rounded-full bg-black/60 backdrop-blur-xs px-2.5 py-1 text-[11px] font-semibold text-white">
                  <span>{p.isLocalParticipant ? `${displayName} (You)` : displayName}</span>
                </div>
              </div>
            );
          })}
        </div>

        {remoteParticipants.length === 0 && (
          <div className="text-center text-xs text-slate-300 mt-4">
            Waiting for your study partner / group members to join — a live <strong>Join Call</strong> button was posted in the chat!
          </div>
        )}
      </div>

      {/* Bottom Media Control Bar */}
      <div className="px-5 py-4 border-t border-white/10 bg-slate-950/95 flex flex-wrap items-center justify-center gap-3">
        <button
          type="button"
          onClick={() => microphone.toggle().catch(() => {})}
          className={`inline-flex items-center gap-2 rounded-full px-5 py-2.5 text-xs font-bold transition-all ${
            isMicMuted
              ? "bg-rose-600 text-white hover:bg-rose-700"
              : "bg-white/15 text-white hover:bg-white/25 border border-white/15"
          }`}
        >
          {isMicMuted ? <MicOff className="h-4 w-4" /> : <Mic className="h-4 w-4 text-emerald-300" />}
          {isMicMuted ? "Unmute" : "Mic On"}
        </button>

        <button
          type="button"
          onClick={() => camera.toggle().catch(() => {})}
          className={`inline-flex items-center gap-2 rounded-full px-5 py-2.5 text-xs font-bold transition-all ${
            !isCamOff
              ? "bg-sky-600 text-white hover:bg-sky-700"
              : "bg-white/10 text-slate-200 hover:bg-white/20 border border-white/15"
          }`}
        >
          {isCamOff ? <VideoOff className="h-4 w-4" /> : <Video className="h-4 w-4" />}
          {isCamOff ? "Camera Off" : "Camera On"}
        </button>

        <button
          type="button"
          onClick={() => screenShare.toggle().catch(() => {})}
          className={`inline-flex items-center gap-2 rounded-full px-5 py-2.5 text-xs font-bold transition-all ${
            isSharingScreen
              ? "bg-amber-500 text-slate-950 hover:bg-amber-400"
              : "bg-white/10 text-slate-200 hover:bg-white/20 border border-white/15"
          }`}
        >
          {isSharingScreen ? <MonitorOff className="h-4 w-4" /> : <Monitor className="h-4 w-4" />}
          {isSharingScreen ? "Stop Share" : "Share Screen"}
        </button>

        <button
          type="button"
          onClick={() => onLeave(remoteParticipants.length === 0)}
          className="inline-flex items-center gap-2 rounded-full bg-rose-600 px-5 py-2.5 text-xs font-bold text-white hover:bg-rose-700"
        >
          <PhoneOff className="h-4 w-4" />
          End / Leave
        </button>
      </div>
    </div>
  );
}

export function StudyCallModal({ session, onClose }: Props) {
  const [client, setClient] = useState<StreamVideoClient | null>(null);
  const [call, setCall] = useState<Call | null>(null);
  const [err, setErr] = useState<string | null>(null);

  const clientRef = useRef<StreamVideoClient | null>(null);
  const callRef = useRef<Call | null>(null);

  useEffect(() => {
    let cancelled = false;

    async function init() {
      try {
        const cl = new StreamVideoClient({
          apiKey: session.stream_api_key,
          user: {
            id: session.stream_user_id,
            name: session.stream_user_name,
          },
          token: session.stream_token,
        });
        const c = cl.call(session.call_type, session.call_id);
        clientRef.current = cl;
        callRef.current = c;

        if (session.media_mode === "audio") {
          await c.camera.disable().catch(() => {});
        }
        await c.join({ create: true });
        await c.microphone.enable().catch(() => {});
        if (session.media_mode === "video") {
          await c.camera.enable().catch(() => {});
        }

        if (cancelled) {
          await c.leave().catch(() => {});
          await cl.disconnectUser().catch(() => {});
          return;
        }
        setClient(cl);
        setCall(c);
      } catch (e: unknown) {
        if (!cancelled) {
          setErr(e instanceof Error ? e.message : "Could not connect to study call.");
        }
      }
    }

    init();

    return () => {
      cancelled = true;
      const c = callRef.current;
      const cl = clientRef.current;
      callRef.current = null;
      clientRef.current = null;
      if (c) c.leave().catch(() => {});
      if (cl) cl.disconnectUser().catch(() => {});
    };
  }, [session]);

  const handleLeave = async (wasLastParticipant: boolean) => {
    const c = callRef.current;
    const cl = clientRef.current;
    callRef.current = null;
    clientRef.current = null;
    if (c) await c.leave().catch(() => {});
    if (cl) await cl.disconnectUser().catch(() => {});
    if (wasLastParticipant && session.room_type === "group") {
      api.endStudyCall(session.room_type, session.target_id).catch(() => {});
    }
    onClose();
  };

  return (
    <div className="fixed inset-0 z-50 bg-slate-950/85 backdrop-blur-xs flex items-center justify-center p-2 sm:p-5">
      <div className="w-full max-w-5xl h-[88vh] rounded-3xl overflow-hidden border border-white/15 bg-slate-950 shadow-2xl flex flex-col">
        {err ? (
          <div className="flex-1 flex flex-col items-center justify-center p-8 text-center text-white space-y-3">
            <AlertCircle className="h-9 w-9 text-rose-400" />
            <div className="text-base font-bold">Could Not Join Study Call</div>
            <p className="text-xs text-slate-300 max-w-md">{err}</p>
            <button
              type="button"
              onClick={onClose}
              className="rounded-xl bg-white px-4 py-2 text-xs font-bold text-slate-900 hover:bg-slate-100"
            >
              Close
            </button>
          </div>
        ) : client && call ? (
          <StreamVideo client={client}>
            <StreamCall call={call}>
              <StudyCallGrid session={session} onLeave={handleLeave} />
            </StreamCall>
          </StreamVideo>
        ) : (
          <div className="flex-1 flex flex-col items-center justify-center gap-3 text-white p-8">
            <Loader2 className="h-8 w-8 animate-spin text-emerald-400" />
            <div className="text-sm font-bold">Joining {session.room_title}...</div>
            <div className="text-xs text-slate-400">
              Allow microphone{session.media_mode === "video" ? " & camera" : ""} access to start studying together.
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
