"use client";

import React from "react";
import { SpotterView } from "@/components/SpotterView";
import { useAppContext } from "@/components/AppShell";

export default function SpottersPage() {
  const { currentTrack, refreshDashboard } = useAppContext();

  return <SpotterView track={currentTrack} onAttemptComplete={refreshDashboard} />;
}
