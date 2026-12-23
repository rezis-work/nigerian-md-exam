"use client";

import React from "react";
import { RagCopilotView } from "@/components/RagCopilotView";
import { useAppContext } from "@/components/AppShell";

export default function TutorPage() {
  const {
    currentTrack,
    currentSubTrack,
    targetSubject,
    targetPrompt,
    consumeTargetPrompt,
    refreshDashboard,
  } = useAppContext();

  return (
    <RagCopilotView
      track={currentTrack}
      subTrack={currentSubTrack}
      initialSubject={targetSubject}
      initialPrompt={targetPrompt}
      onInitialPromptConsumed={consumeTargetPrompt}
      onDocumentsChanged={refreshDashboard}
    />
  );
}
