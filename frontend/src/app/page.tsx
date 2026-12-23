"use client";

import React from "react";
import { DashboardView } from "@/components/DashboardView";
import { useAppContext } from "@/components/AppShell";

export default function OverviewPage() {
  const { currentTrack, currentSubTrack, dashboard, navigateToModule, launchTarget, refreshDashboard } =
    useAppContext();

  return (
    <DashboardView
      track={currentTrack}
      subTrack={currentSubTrack}
      dashboard={dashboard}
      onNavigate={navigateToModule}
      onLaunchTarget={launchTarget}
      onPlanUpdated={refreshDashboard}
    />
  );
}
