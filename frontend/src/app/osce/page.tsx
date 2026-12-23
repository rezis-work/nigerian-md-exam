"use client";

import React from "react";
import { OsceVivaView } from "@/components/OsceVivaView";
import { useAppContext } from "@/components/AppShell";

export default function OscePage() {
  const { currentTrack, refreshDashboard } = useAppContext();

  return <OsceVivaView track={currentTrack} onAttemptComplete={refreshDashboard} />;
}
