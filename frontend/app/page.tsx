"use client";

import ChapterSidebar from "@/components/ChapterSidebar";
import ChatInterface from "@/components/ChatInterface";
import Workspace from "@/components/Workspace";
import { useState } from "react";

export default function Home() {
  const [selectedChapterId, setSelectedChapterId] = useState<string | null>(null);

  return (
    <main className="flex h-screen w-screen overflow-hidden bg-background font-sans selection:bg-accent/20">
      <ChapterSidebar
        selectedChapterId={selectedChapterId}
        onSelectChapter={setSelectedChapterId}
      />
      <Workspace selectedChapterId={selectedChapterId} />
      <ChatInterface selectedChapterId={selectedChapterId} />
    </main>
  );
}
