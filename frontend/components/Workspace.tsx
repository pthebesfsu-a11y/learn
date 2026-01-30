"use client";

import { Box, Code, Play, Maximize2, RefreshCw } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";
import { useEffect, useState } from "react";

interface Artifact {
    id: string;
    title: string;
    description: string;
    type: string;
}

interface WorkspaceProps {
    selectedChapterId: string | null;
}

export default function Workspace({ selectedChapterId }: WorkspaceProps) {
    const [artifacts, setArtifacts] = useState<Artifact[]>([]);
    const [activeArtifact, setActiveArtifact] = useState<Artifact | null>(null);
    const [key, setKey] = useState(0); // To force iframe reload

    useEffect(() => {
        if (!selectedChapterId) {
            setArtifacts([]);
            setActiveArtifact(null);
            return;
        }

        const fetchArtifacts = async () => {
            try {
                // Determine if we need to encode the chapter ID (e.g., if it has spaces)
                // However, the backend likely expects the raw string if using it as a key.
                // It's safer to encodeURIComponent
                const response = await fetch(`http://localhost:8000/chapter/${encodeURIComponent(selectedChapterId)}/artifacts`);
                const data = await response.json();
                setArtifacts(data);
                if (data.length > 0) {
                    setActiveArtifact(data[0]);
                } else {
                    setActiveArtifact(null);
                }
            } catch (error) {
                console.error("Failed to fetch artifacts:", error);
            }
        };

        fetchArtifacts();
    }, [selectedChapterId]);

    const handleReset = () => {
        setKey(prev => prev + 1);
    };

    return (
        <div className="flex-1 h-full relative overflow-hidden bg-background">
            {/* Background Decorative Elements */}
            <div className="absolute top-0 right-0 w-[500px] h-[500px] bg-accent/5 rounded-full blur-3xl -translate-y-1/2 translate-x-1/2 pointer-events-none" />
            <div className="absolute bottom-0 left-0 w-[500px] h-[500px] bg-accent/5 rounded-full blur-3xl translate-y-1/2 -translate-x-1/2 pointer-events-none" />

            <div className="h-full flex flex-col p-6 relative z-10 w-full max-w-5xl mx-auto">
                <header className="flex items-center justify-between mb-6">
                    <div>
                        <h2 className="text-2xl font-bold tracking-tight">
                            {activeArtifact ? activeArtifact.title : (selectedChapterId ? "No Interactive Content" : "Select a Chapter")}
                        </h2>
                        <p className="text-sm text-foreground/50">
                            {activeArtifact ? activeArtifact.description : "Choose a chapter to view generated simulations."}
                        </p>
                    </div>
                    {activeArtifact && (
                        <div className="flex gap-2">
                            <button onClick={handleReset} className="p-2 rounded-xl hover:bg-foreground/5 transition-colors" title="Reset Simulation">
                                <RefreshCw className="w-5 h-5 text-foreground/60" />
                            </button>
                            <button className="p-2 rounded-xl hover:bg-foreground/5 transition-colors" title="View Code">
                                <Code className="w-5 h-5 text-foreground/60" />
                            </button>
                        </div>
                    )}
                </header>

                <div className="flex-1 relative rounded-3xl overflow-hidden glass border border-foreground/10 shadow-2xl bg-white/50">
                    <AnimatePresence mode="wait">
                        {activeArtifact ? (
                            <motion.iframe
                                key={`${activeArtifact.id}-${key}`}
                                initial={{ opacity: 0 }}
                                animate={{ opacity: 1 }}
                                exit={{ opacity: 0 }}
                                src={`http://localhost:8000/artifact/${activeArtifact.id}`}
                                className="w-full h-full border-none bg-white"
                                title={activeArtifact.title}
                                sandbox="allow-scripts allow-same-origin"
                            />
                        ) : (
                            <motion.div
                                initial={{ opacity: 0, scale: 0.98 }}
                                animate={{ opacity: 1, scale: 1 }}
                                className="w-full h-full flex flex-col items-center justify-center"
                            >
                                <Box className="w-16 h-16 text-foreground/10 mb-4" />
                                <p className="text-foreground/40 font-medium">
                                    {selectedChapterId ? "No interactions generated for this chapter yet." : "Select a chapter to begin."}
                                </p>
                            </motion.div>
                        )}
                    </AnimatePresence>
                </div>

                <footer className="mt-6 flex gap-4 overflow-x-auto pb-2 min-h-[50px]">
                    {artifacts.map((artifact) => (
                        <button
                            key={artifact.id}
                            onClick={() => setActiveArtifact(artifact)}
                            className={`px-4 py-2 rounded-xl text-xs font-medium whitespace-nowrap transition-all border ${activeArtifact?.id === artifact.id
                                    ? "bg-accent text-accent-foreground border-accent"
                                    : "glass text-foreground/60 hover:border-accent/40 border-transparent"
                                }`}
                        >
                            {artifact.title}
                        </button>
                    ))}
                </footer>
            </div>
        </div>
    );
}
