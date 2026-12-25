"use client";

import React from "react";
import { CommunityView } from "@/components/CommunityView";
import { useAppContext } from "@/components/AppShell";

export default function CommunityPage() {
  const { user, tracks, currentTrack } = useAppContext();

  return <CommunityView user={user} tracks={tracks} activeTrack={currentTrack} />;
}
