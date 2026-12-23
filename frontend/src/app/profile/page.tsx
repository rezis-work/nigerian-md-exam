"use client";

import React from "react";
import { ProfileView } from "@/components/ProfileView";
import { useAppContext } from "@/components/AppShell";

export default function ProfilePage() {
  const { tracks, user, handleUserUpdated, launchTarget, handleSignOut } = useAppContext();

  return (
    <ProfileView
      tracks={tracks}
      user={user}
      onUserUpdated={handleUserUpdated}
      onLaunchTarget={launchTarget}
      onSignOut={handleSignOut}
    />
  );
}
