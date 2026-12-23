"use client";

import React from "react";
import { FlashcardsView } from "@/components/FlashcardsView";
import { useAppContext } from "@/components/AppShell";

export default function FlashcardsPage() {
  const { currentTrack, currentSubTrack, refreshDashboard } = useAppContext();

  return (
    <FlashcardsView
      track={currentTrack}
      subTrack={currentSubTrack}
      onChanged={refreshDashboard}
    />
  );
}
