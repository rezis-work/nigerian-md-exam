"use client";

import React from "react";
import { CbtExamView } from "@/components/CbtExamView";
import { useAppContext } from "@/components/AppShell";

export default function CbtPage() {
  const { currentTrack, currentSubTrack, targetSubject, refreshDashboard } = useAppContext();

  return (
    <CbtExamView
      track={currentTrack}
      subTrack={currentSubTrack}
      initialSubject={targetSubject}
      onAttemptComplete={refreshDashboard}
    />
  );
}
