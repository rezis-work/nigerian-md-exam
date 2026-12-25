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
  Clock,
  Loader2,
  Mic,
  MicOff,
  PhoneCall,
  PhoneOff,
  Radio,
  ShieldCheck,
  Stethoscope,
  Video,
  VideoOff,
  Volume2,
} from "lucide-react";
import { api } from "@/lib/api";
import type { OsceMessage, OsceScorecard, VoiceOsceStartResponse } from "@/lib/types";

interface Props {
  callInfo: VoiceOsceStartResponse;
  timeLeft: number;
  circuitBanner?: React.ReactNode;
  onCompleted: (scorecard: OsceScorecard) => void;
  onCancel: () => void;
}

function formatTimer(sec: number) {
  const m = Math.floor(sec / 60);
  const s = sec % 60;
  return `${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
}

interface InnerStageProps {
  callInfo: VoiceOsceStartResponse;
  timeLeft: number;
  transcript: OsceMessage[];
  callConnected: boolean;
  finishing: boolean;
  closingNote: string;
  setClosingNote: (v: string) => void;
  onFinishCall: () => void;
  onExitCall: () => void;
}

function LiveConsultationStage({
  callInfo,
  timeLeft,
  transcript,
  callConnected,
  finishing,
  closingNote,
  setClosingNote,
  onFinishCall,
  onExitCall,
}: InnerStageProps) {
  const {
    useRemoteParticipants,
    useLocalParticipant,
    useMicrophoneState,
    useCameraState,
  } = useCallStateHooks();

  const remoteParticipants = useRemoteParticipants();
  const localParticipant = useLocalParticipant();
  const { microphone, isMute: isMicMuted } = useMicrophoneState();
  const { camera, isMute: isCamOff } = useCameraState();

  const transcriptEndRef = useRef<HTMLDivElement>(null);
  const aiParticipant = remoteParticipants[0];
  const aiSpeaking = Boolean(aiParticipant?.isSpeaking);
  const studentSpeaking = Boolean(localParticipant?.isSpeaking);

  useEffect(() => {
    if (transcriptEndRef.current) {
      transcriptEndRef.current.scrollTop = transcriptEndRef.current.scrollHeight;
    }
  }, [transcript.length]);

  const toggleMic = async () => {
    try {
      await microphone.toggle();
    } catch {
      // ignore permission errors
    }
  };

  const toggleCam = async () => {
    try {
      await camera.toggle();
    } catch {
      // ignore permission errors
    }
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
      {/* Remote AI Patient Audio Playback (Required by Stream Video SDK) */}
      <ParticipantsAudio participants={remoteParticipants} />

      {/* Left Column: Candidate Door Brief, Vital Signs & Call Controls */}
      <div className="bg-white rounded-2xl border border-slate-200 p-5 space-y-4 h-fit shadow-2xs">
        <div className="flex items-center justify-between gap-2">
          <span className="inline-flex items-center gap-1.5 text-xs font-bold uppercase text-emerald-700">
            <Radio className="h-3.5 w-3.5 animate-pulse" />
            Live Voice OSCE
          </span>
          <span
            className={`inline-flex items-center gap-1 rounded-lg px-2.5 py-1 text-xs font-mono font-bold ${
              timeLeft <= 45 ? "bg-rose-100 text-rose-800 animate-pulse" : "bg-slate-100 text-slate-800"
            }`}
          >
            <Clock className="h-3.5 w-3.5" />
            {formatTimer(timeLeft)}
          </span>
        </div>

        <div>
          <div className="text-[11px] font-semibold text-slate-500 uppercase tracking-wide">
            {callInfo.station.subject} • {callInfo.station.station_type}
          </div>
          <h3 className="font-bold text-slate-900 text-sm mt-0.5">{callInfo.station.title}</h3>
        </div>

        <p className="text-xs text-slate-600 leading-relaxed">{callInfo.station.candidate_instructions}</p>

        {callInfo.station.vital_signs && Object.keys(callInfo.station.vital_signs).length > 0 && (
          <div className="rounded-xl bg-slate-50 border border-slate-200 p-3 space-y-1.5">
            <div className="text-[11px] font-bold uppercase text-slate-500">
              Vital Signs &amp; Bedside Data
            </div>
            <div className="grid grid-cols-2 gap-1.5 text-xs">
              {Object.entries(callInfo.station.vital_signs).map(([k, v]) => (
                <div key={k} className="bg-white rounded px-2 py-1 border border-slate-100">
                  <span className="text-slate-500">{k}: </span>
                  <strong className="text-slate-900">{v}</strong>
                </div>
              ))}
            </div>
          </div>
        )}

        <div className="space-y-1.5 pt-1">
          <label className="text-[11px] font-bold text-slate-600">
            Optional Final Prescription / Closing Note (Included in Grading)
          </label>
          <textarea
            rows={2}
            value={closingNote}
            onChange={(e) => setClosingNote(e.target.value)}
            placeholder="Optional: note any exact drug dose or management summary before ending..."
            className="w-full rounded-xl border border-slate-200 bg-slate-50/70 px-3 py-2 text-xs text-slate-800 focus:bg-white focus:border-emerald-500 focus:outline-none"
          />
        </div>

        <div className="space-y-2 pt-2 border-t border-slate-100">
          <button
            type="button"
            onClick={onFinishCall}
            disabled={finishing}
            className="w-full inline-flex items-center justify-center gap-2 rounded-xl bg-rose-600 px-4 py-3 text-xs font-bold text-white hover:bg-rose-700 disabled:opacity-60 shadow-xs"
          >
            {finishing ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <PhoneOff className="h-4 w-4" />
            )}
            {finishing ? "Examiner Grading & Sharing to Mentors..." : "End Call & Get Examiner Feedback"}
          </button>

          <button
            type="button"
            onClick={onExitCall}
            disabled={finishing}
            className="w-full text-center text-xs font-semibold text-slate-500 hover:text-slate-800 py-1"
          >
            Cancel &amp; Leave Without Grading
          </button>
        </div>
      </div>

      {/* Right Column: Live Voice/Video Consultation Stage + Live Captions */}
      <div className="lg:col-span-2 flex flex-col gap-4">
        {/* Consultation Call Stage */}
        <div className="rounded-3xl bg-gradient-to-br from-slate-950 via-slate-900 to-emerald-950 text-white p-6 shadow-sm border border-slate-800 space-y-5">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <span
                className={`h-2.5 w-2.5 rounded-full ${
                  callConnected ? "bg-emerald-400 animate-pulse" : "bg-amber-400 animate-ping"
                }`}
              />
              <span className="text-xs font-bold tracking-wide">
                {callConnected
                  ? aiParticipant
                    ? "Connected • Live Clinical Call Active"
                    : "Connected • Waiting for Patient Audio..."
                  : "Connecting to Consultation Room..."}
              </span>
            </div>
            <span className="inline-flex items-center gap-1.5 rounded-full bg-white/10 border border-white/15 px-2.5 py-0.5 text-[11px] font-medium text-emerald-200">
              <ShieldCheck className="h-3.5 w-3.5" />
              Auto-Debrief to Mentor Board
            </span>
          </div>

          {/* Two-Tile Consultation View: AI Patient + Optional Student Camera */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            {/* AI Standardized Patient / Examiner Tile */}
            <div
              className={`relative rounded-2xl bg-white/5 border p-6 flex flex-col items-center justify-center text-center min-h-[210px] transition-all ${
                aiSpeaking
                  ? "border-emerald-400 ring-2 ring-emerald-400/30 bg-emerald-950/40"
                  : "border-white/10"
              }`}
            >
              <div className="relative">
                {aiSpeaking && (
                  <>
                    <span className="absolute -inset-3 rounded-full bg-emerald-400/20 animate-ping" />
                    <span className="absolute -inset-1.5 rounded-full bg-emerald-400/25" />
                  </>
                )}
                <div className="relative h-16 w-16 rounded-2xl bg-gradient-to-br from-emerald-500 to-teal-600 flex items-center justify-center shadow-lg">
                  <Stethoscope className="h-8 w-8 text-white" />
                </div>
              </div>
              <div className="mt-4 font-extrabold text-sm text-white">{callInfo.agent_role}</div>
              <div className="text-[11px] text-slate-300 mt-0.5">{callInfo.station.subject}</div>
              <div className="mt-3 inline-flex items-center gap-1.5 rounded-full bg-black/30 px-3 py-1 text-[11px] font-semibold">
                <Volume2 className={`h-3.5 w-3.5 ${aiSpeaking ? "text-emerald-400" : "text-slate-400"}`} />
                <span className={aiSpeaking ? "text-emerald-300" : "text-slate-300"}>
                  {aiSpeaking ? "Speaking now..." : "Listening to you..."}
                </span>
              </div>
            </div>

            {/* Candidate Self Tile (Audio-first + Optional Webcam!) */}
            <div
              className={`relative rounded-2xl bg-white/5 border overflow-hidden flex flex-col items-center justify-center text-center min-h-[210px] transition-all ${
                studentSpeaking && !isMicMuted
                  ? "border-sky-400 ring-2 ring-sky-400/30"
                  : "border-white/10"
              }`}
            >
              {localParticipant && !isCamOff ? (
                <div className="w-full h-full min-h-[210px] relative [&_.str-video__participant-view]:!w-full [&_.str-video__participant-view]:!h-full [&_video]:!w-full [&_video]:!h-[210px] [&_video]:!object-cover">
                  <ParticipantView participant={localParticipant} muteAudio />
                  <div className="absolute bottom-2 left-2 rounded-full bg-black/60 px-2.5 py-0.5 text-[10px] font-bold text-white">
                    You (Candidate)
                  </div>
                </div>
              ) : (
                <div className="p-6 flex flex-col items-center justify-center">
                  <div
                    className={`h-16 w-16 rounded-2xl flex items-center justify-center text-lg font-extrabold shadow-inner ${
                      isMicMuted
                        ? "bg-rose-500/20 text-rose-200 border border-rose-400/30"
                        : "bg-sky-500/20 text-sky-100 border border-sky-400/30"
                    }`}
                  >
                    {callInfo.stream_user_name
                      .split(" ")
                      .filter(Boolean)
                      .slice(0, 2)
                      .map((p) => p[0]?.toUpperCase())
                      .join("") || "DR"}
                  </div>
                  <div className="mt-3 font-bold text-sm text-white">{callInfo.stream_user_name}</div>
                  <div className="text-[11px] text-slate-400 mt-0.5">
                    {isMicMuted
                      ? "Microphone muted"
                      : studentSpeaking
                      ? "Your voice is coming through clearly..."
                      : "Speak naturally — ask questions as in the OSCE cubicle"}
                  </div>
                </div>
              )}
            </div>
          </div>

          {/* Call Controls Bar */}
          <div className="flex flex-wrap items-center justify-center gap-3 pt-1">
            <button
              type="button"
              onClick={toggleMic}
              className={`inline-flex items-center gap-2 rounded-full px-5 py-2.5 text-xs font-bold transition-all ${
                isMicMuted
                  ? "bg-rose-600 text-white hover:bg-rose-700"
                  : "bg-white/15 text-white hover:bg-white/25 border border-white/15"
              }`}
            >
              {isMicMuted ? <MicOff className="h-4 w-4" /> : <Mic className="h-4 w-4 text-emerald-300" />}
              {isMicMuted ? "Unmute Mic" : "Mic Active"}
            </button>

            <button
              type="button"
              onClick={toggleCam}
              className={`inline-flex items-center gap-2 rounded-full px-5 py-2.5 text-xs font-bold transition-all ${
                !isCamOff
                  ? "bg-sky-600 text-white hover:bg-sky-700"
                  : "bg-white/10 text-slate-200 hover:bg-white/20 border border-white/15"
              }`}
            >
              {isCamOff ? <VideoOff className="h-4 w-4" /> : <Video className="h-4 w-4" />}
              {isCamOff ? "Turn Camera On" : "Camera On"}
            </button>

            <button
              type="button"
              onClick={onFinishCall}
              disabled={finishing}
              className="inline-flex items-center gap-2 rounded-full bg-rose-600 px-5 py-2.5 text-xs font-bold text-white hover:bg-rose-700 disabled:opacity-60"
            >
              {finishing ? <Loader2 className="h-4 w-4 animate-spin" /> : <PhoneOff className="h-4 w-4" />}
              {finishing ? "Grading..." : "End & Grade"}
            </button>
          </div>
        </div>

        {/* Live Spoken Transcript Panel */}
        <div className="bg-white rounded-2xl border border-slate-200 flex flex-col h-[270px] overflow-hidden shadow-2xs">
          <div className="px-4 py-2.5 border-b border-slate-100 bg-slate-50/70 flex items-center justify-between">
            <div className="text-xs font-bold text-slate-800 flex items-center gap-1.5">
              <PhoneCall className="h-3.5 w-3.5 text-emerald-600" />
              Live Consultation Transcript
            </div>
            <span className="text-[11px] text-slate-500">
              {transcript.length} {transcript.length === 1 ? "turn" : "turns"} captured
            </span>
          </div>
          <div ref={transcriptEndRef} className="flex-1 overflow-y-auto p-4 space-y-2.5">
            {transcript.length === 0 ? (
              <div className="h-full flex flex-col items-center justify-center text-center text-xs text-slate-400 px-6">
                <p className="font-semibold text-slate-600">Start speaking whenever you&apos;re ready!</p>
                <p className="mt-1">
                  Introduce yourself, confirm patient identity, and begin clerking — live captions will appear here automatically.
                </p>
              </div>
            ) : (
              transcript.map((m, idx) => (
                <div
                  key={idx}
                  className={`flex ${m.sender === "candidate" ? "justify-end" : "justify-start"}`}
                >
                  <div
                    className={`max-w-[85%] rounded-2xl px-3.5 py-2 text-xs leading-relaxed ${
                      m.sender === "candidate"
                        ? "bg-emerald-600 text-white rounded-br-sm"
                        : "bg-slate-100 text-slate-800 rounded-bl-sm"
                    }`}
                  >
                    <div className="text-[10px] font-bold uppercase opacity-75 mb-0.5">
                      {m.sender === "candidate" ? "You (Spoken)" : m.role}
                    </div>
                    <div>{m.text}</div>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

export function OsceCallRoom({
  callInfo,
  timeLeft,
  circuitBanner,
  onCompleted,
  onCancel,
}: Props) {
  const [videoClient, setVideoClient] = useState<StreamVideoClient | null>(null);
  const [streamCall, setStreamCall] = useState<Call | null>(null);
  const [connected, setConnected] = useState(false);
  const [connError, setConnError] = useState<string | null>(null);
  const [transcript, setTranscript] = useState<OsceMessage[]>([]);
  const [closingNote, setClosingNote] = useState("");
  const [finishing, setFinishing] = useState(false);

  const clientRef = useRef<StreamVideoClient | null>(null);
  const callRef = useRef<Call | null>(null);

  useEffect(() => {
    let cancelled = false;

    async function connectCall() {
      try {
        const client = new StreamVideoClient({
          apiKey: callInfo.stream_api_key,
          user: {
            id: callInfo.stream_user_id,
            name: callInfo.stream_user_name,
          },
          token: callInfo.stream_token,
        });
        const call = client.call(callInfo.call_type, callInfo.call_id);
        clientRef.current = client;
        callRef.current = call;

        // Audio-first OSCE consultation: camera starts OFF (student can enable anytime)
        try {
          await call.camera.disable();
        } catch {
          // ignore if no camera present
        }
        await call.join({ create: false });
        try {
          await call.microphone.enable();
        } catch {
          // student may still grant permission manually
        }

        if (cancelled) {
          await call.leave().catch(() => {});
          await client.disconnectUser().catch(() => {});
          return;
        }

        setVideoClient(client);
        setStreamCall(call);
        setConnected(true);

        // Trigger the AI simulated patient to speak their opening greeting now that the student is in the room!
        api.greetVoiceOsce(callInfo.session_id).catch(() => {});
      } catch (err: unknown) {
        if (!cancelled) {
          setConnError(
            err instanceof Error
              ? err.message
              : "Could not join live consultation call. Please check your microphone permission."
          );
        }
      }
    }

    connectCall();

    return () => {
      cancelled = true;
      const c = callRef.current;
      const cl = clientRef.current;
      callRef.current = null;
      clientRef.current = null;
      if (c) c.leave().catch(() => {});
      if (cl) cl.disconnectUser().catch(() => {});
    };
  }, [callInfo]);

  // Poll live backend transcript every 1.5s while call is active
  useEffect(() => {
    if (finishing) return;
    let mounted = true;
    const poll = async () => {
      try {
        const snap = await api.getVoiceOsceTranscript(callInfo.session_id);
        if (!mounted) return;
        setTranscript(snap.transcript || []);
        if (snap.error) {
          setConnError(snap.error);
        }
      } catch {
        // ignore transient network glitches
      }
    };
    poll();
    const timer = setInterval(poll, 1500);
    return () => {
      mounted = false;
      clearInterval(timer);
    };
  }, [callInfo.session_id, finishing]);

  const leaveStreamCleanly = async () => {
    const c = callRef.current;
    const cl = clientRef.current;
    callRef.current = null;
    clientRef.current = null;
    if (c) await c.leave().catch(() => {});
    if (cl) await cl.disconnectUser().catch(() => {});
  };

  const handleFinishCall = async () => {
    if (finishing) return;
    setFinishing(true);
    try {
      await leaveStreamCleanly();
      const scorecard = await api.finishVoiceOsce(callInfo.session_id, closingNote);
      onCompleted(scorecard);
    } catch (err: unknown) {
      setConnError(err instanceof Error ? err.message : "Failed to grade voice OSCE call.");
      setFinishing(false);
    }
  };

  const handleExitCall = async () => {
    await leaveStreamCleanly();
    onCancel();
  };

  if (connError && !connected) {
    return (
      <div className="bg-white rounded-2xl border border-rose-200 p-6 max-w-xl mx-auto text-center space-y-3">
        <AlertCircle className="h-8 w-8 text-rose-600 mx-auto" />
        <h3 className="font-bold text-slate-900">Could Not Connect Live Voice Call</h3>
        <p className="text-xs text-slate-600">{connError}</p>
        <button
          type="button"
          onClick={handleExitCall}
          className="rounded-xl bg-slate-900 px-4 py-2 text-xs font-bold text-white hover:bg-slate-800"
        >
          Back to OSCE Stations
        </button>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {circuitBanner}

      {connError && (
        <div className="rounded-xl bg-amber-50 border border-amber-200 px-4 py-2.5 text-xs text-amber-900 flex items-center gap-2">
          <AlertCircle className="h-4 w-4 text-amber-600 shrink-0" />
          <span>{connError}</span>
        </div>
      )}

      {videoClient && streamCall ? (
        <StreamVideo client={videoClient}>
          <StreamCall call={streamCall}>
            <LiveConsultationStage
              callInfo={callInfo}
              timeLeft={timeLeft}
              transcript={transcript}
              callConnected={connected}
              finishing={finishing}
              closingNote={closingNote}
              setClosingNote={setClosingNote}
              onFinishCall={handleFinishCall}
              onExitCall={handleExitCall}
            />
          </StreamCall>
        </StreamVideo>
      ) : (
        <div className="rounded-3xl bg-slate-950 text-white p-12 flex flex-col items-center justify-center text-center gap-3">
          <Loader2 className="h-8 w-8 animate-spin text-emerald-400" />
          <div className="text-sm font-bold">Connecting you to {callInfo.agent_role}...</div>
          <div className="text-xs text-slate-400 max-w-md">
            Allow microphone access if prompted. Your 5-minute bell will start as soon as you enter the consultation room.
          </div>
        </div>
      )}
    </div>
  );
}
