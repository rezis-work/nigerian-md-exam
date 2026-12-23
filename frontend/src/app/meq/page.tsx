"use client";

import React from "react";
import { MeqEssayView } from "@/components/MeqEssayView";
import { useAppContext } from "@/components/AppShell";

export default function MeqPage() {
  const { currentTrack, currentSubTrack, refreshDashboard } = useAppContext();

  return (
    <MeqEssayView
      track={currentTrack}
      subTrack={currentSubTrack}
      onAttemptComplete={refreshDashboard}
    />
  );
}
