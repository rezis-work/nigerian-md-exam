"use client";

import React from "react";
import { MentorsView } from "@/components/MentorsView";
import { useAppContext } from "@/components/AppShell";

export default function MentorsPage() {
  const { currentTrack, currentSubTrack, launchTarget, refreshDashboard } = useAppContext();

  return (
    <MentorsView
      track={currentTrack}
      subTrack={currentSubTrack}
      onLaunchTarget={launchTarget}
      onDataUpdated={refreshDashboard}
    />
  );
}
