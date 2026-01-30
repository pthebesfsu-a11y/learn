"use client";

import { Book, ChevronRight, Plus, RefreshCw } from "lucide-react";
import { useState, useEffect } from "react";

interface Chapter {
    id: string; // Using string to match backend
    title: string;
}

interface ChapterSidebarProps {
    selectedChapterId: string | null;
    onSelectChapter: (id: string) => void;
}

export default function ChapterSidebar({ selectedChapterId, onSelectChapter }: ChapterSidebarProps) {
    const [chapters, setChapters] = useState<Chapter[]>([]);
    const [isUploading, setIsUploading] = useState(false);
    const [isLoadingChapters, setIsLoadingChapters] = useState(false);

    const fetchChapters = async () => {
        setIsLoadingChapters(true);
        try {
            const response = await fetch("http://localhost:8000/chapters");
            const data = await response.json();
            // Map backend strings to objects if needed, or just use strings
            // Backend returns { chapters: ["Chapter 1", "Chapter 2"] }
            const formattedChapters = data.chapters.map((title: string) => ({
                id: title, // Title serves as ID for now
                title: title
            }));
            setChapters(formattedChapters);
        } catch (error) {
            console.error("Failed to fetch chapters:", error);
        } finally {
            setIsLoadingChapters(false);
        }
    };

    useEffect(() => {
        fetchChapters();
    }, []);

    const handleUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
        const file = event.target.files?.[0];
        if (!file) return;

        setIsUploading(true);
        const formData = new FormData();
        formData.append("file", file);

        try {
            await fetch("http://localhost:8000/upload", {
                method: "POST",
                body: formData,
            });
            alert("Upload started! Processing logic initiated.");
            // Poll for chapters? Or just let user refresh manually.
            setTimeout(fetchChapters, 2000);
        } catch (error) {
            console.error("Upload error:", error);
            alert("Upload failed. please check if the backend is running.");
        } finally {
            setIsUploading(false);
        }
    };

    return (
        <div className="w-64 h-full glass border-r flex flex-col p-4 z-20">
            <div className="flex items-center gap-2 mb-8 px-2">
                <div className="w-8 h-8 rounded-lg bg-accent flex items-center justify-center">
                    <Book className="w-5 h-5 text-accent-foreground" />
                </div>
                <h1 className="font-bold text-lg">LearnMore</h1>
            </div>

            <div className="flex items-center justify-between px-2 mb-2">
                <p className="text-xs font-semibold text-foreground/50 uppercase tracking-wider">
                    Chapters
                </p>
                <button
                    onClick={fetchChapters}
                    className="p-1 hover:bg-foreground/5 rounded-md transition-colors"
                    title="Refresh List"
                >
                    <RefreshCw className={`w-3 h-3 ${isLoadingChapters ? 'animate-spin' : ''}`} />
                </button>
            </div>

            <div className="flex-1 overflow-y-auto space-y-1">
                {chapters.length === 0 && !isLoadingChapters && (
                    <div className="text-sm text-foreground/40 text-center py-4">
                        No chapters found. Upload a textbook to get started.
                    </div>
                )}

                {chapters.map((chapter) => (
                    <button
                        key={chapter.id}
                        onClick={() => onSelectChapter(chapter.id)}
                        className={`w-full text-left px-3 py-2 rounded-xl flex items-center justify-between transition-all ${selectedChapterId === chapter.id
                                ? "bg-accent/10 text-accent font-medium border border-accent/20"
                                : "hover:bg-foreground/5 text-foreground/70 border border-transparent"
                            }`}
                    >
                        <span className="truncate">{chapter.title}</span>
                        <ChevronRight className={`w-4 h-4 ${selectedChapterId === chapter.id ? "opacity-100" : "opacity-0"}`} />
                    </button>
                ))}
            </div>

            <div className="mt-4">
                <input
                    type="file"
                    id="textbook-upload"
                    className="hidden"
                    accept=".pdf"
                    onChange={handleUpload}
                    disabled={isUploading}
                />
                <label
                    htmlFor="textbook-upload"
                    className={`cursor-pointer w-full py-3 px-4 rounded-xl bg-accent text-accent-foreground font-medium flex items-center justify-center gap-2 hover:opacity-90 transition-opacity disco-shadow ${isUploading ? 'opacity-50 pointer-events-none' : ''}`}
                >
                    <Plus className="w-4 h-4" />
                    {isUploading ? "Uploading..." : "Upload Textbook"}
                </label>
            </div>
        </div>
    );
}
