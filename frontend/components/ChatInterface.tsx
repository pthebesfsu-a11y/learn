"use client";

import { Send, User, Bot, Sparkles, BookOpen } from "lucide-react";
import { useState, useEffect, useRef } from "react";
import { motion, AnimatePresence } from "framer-motion";

interface Message {
    role: "user" | "bot";
    content: string;
}

interface ChatInterfaceProps {
    selectedChapterId: string | null;
}

export default function ChatInterface({ selectedChapterId }: ChatInterfaceProps) {
    const [input, setInput] = useState("");

    // Per-chapter message storage
    const [messagesByChapter, setMessagesByChapter] = useState<Record<string, Message[]>>({
        "default": [
            { role: "bot", content: "Hi! I'm your LearnMore assistant. Upload your textbook and select a chapter, then I'll help you explore and answer questions!" },
        ]
    });

    const messagesEndRef = useRef<HTMLDivElement>(null);

    // Get current chapter's messages or default
    const currentChapterKey = selectedChapterId || "default";
    const messages = messagesByChapter[currentChapterKey] || messagesByChapter["default"];

    // Auto-scroll to bottom when messages change
    useEffect(() => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    }, [messages]);

    // Show chapter change notification
    useEffect(() => {
        if (selectedChapterId && !messagesByChapter[selectedChapterId]) {
            // Initialize new chapter conversation
            setMessagesByChapter(prev => ({
                ...prev,
                [selectedChapterId]: [
                    {
                        role: "bot",
                        content: `Now viewing ${selectedChapterId}. Ask me anything about this chapter!`
                    }
                ]
            }));
        }
    }, [selectedChapterId]);

    const handleSend = async () => {
        if (!input.trim()) return;

        const userMsg: Message = { role: "user", content: input };

        // Add user message to current chapter
        setMessagesByChapter(prev => ({
            ...prev,
            [currentChapterKey]: [...(prev[currentChapterKey] || []), userMsg]
        }));

        setInput("");

        try {
            // Build API URL with chapter context
            const chapterId = selectedChapterId || "General";
            const url = `http://localhost:8000/chat?input_text=${encodeURIComponent(input)}&chapter_id=${encodeURIComponent(chapterId)}`;

            const response = await fetch(url, {
                method: 'POST',
            });

            const data = await response.json();

            const botMsg: Message = {
                role: "bot",
                content: data.response
            };

            // Add bot response to current chapter
            setMessagesByChapter(prev => ({
                ...prev,
                [currentChapterKey]: [...(prev[currentChapterKey] || []), botMsg]
            }));

        } catch (error) {
            console.error("Error calling chat API:", error);

            const errorMsg: Message = {
                role: "bot",
                content: "I'm having trouble connecting to my brain right now. Please make sure the backend is running!"
            };

            setMessagesByChapter(prev => ({
                ...prev,
                [currentChapterKey]: [...(prev[currentChapterKey] || []), errorMsg]
            }));
        }
    };

    return (
        <div className="flex flex-col h-full glass border-l w-96 z-10">
            <div className="p-4 border-b">
                <div className="flex items-center gap-2 mb-2">
                    <Sparkles className="w-4 h-4 text-accent" />
                    <span className="font-semibold">AI Assistant</span>
                </div>

                {/* Chapter Context Indicator */}
                {selectedChapterId && (
                    <motion.div
                        initial={{ opacity: 0, y: -10 }}
                        animate={{ opacity: 1, y: 0 }}
                        className="flex items-center gap-2 px-3 py-2 bg-accent/10 rounded-lg border border-accent/20"
                    >
                        <BookOpen className="w-3 h-3 text-accent" />
                        <span className="text-xs text-accent font-medium">
                            Context: {selectedChapterId}
                        </span>
                    </motion.div>
                )}

                {!selectedChapterId && (
                    <div className="text-xs text-foreground/40 italic">
                        Select a chapter for contextual answers
                    </div>
                )}
            </div>

            <div className="flex-1 overflow-y-auto p-4 space-y-4">
                <AnimatePresence>
                    {messages.map((msg, i) => (
                        <motion.div
                            initial={{ opacity: 0, y: 10 }}
                            animate={{ opacity: 1, y: 0 }}
                            key={i}
                            className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}
                        >
                            <div className={`max-w-[85%] p-3 rounded-2xl ${msg.role === "user"
                                ? "bg-accent text-accent-foreground rounded-tr-none"
                                : "bg-foreground/5 text-foreground/90 rounded-tl-none"
                                }`}>
                                <div className="flex items-center gap-2 mb-1 opacity-50">
                                    {msg.role === "user" ? <User className="w-3 h-3" /> : <Bot className="w-3 h-3" />}
                                    <span className="text-[10px] font-bold uppercase">{msg.role}</span>
                                </div>
                                <p className="text-sm leading-relaxed whitespace-pre-wrap">{msg.content}</p>
                            </div>
                        </motion.div>
                    ))}
                </AnimatePresence>
                <div ref={messagesEndRef} />
            </div>

            <div className="p-4 border-t">
                <div className="relative group">
                    <input
                        type="text"
                        value={input}
                        onChange={(e) => setInput(e.target.value)}
                        onKeyPress={(e) => e.key === "Enter" && handleSend()}
                        placeholder={selectedChapterId
                            ? `Ask about ${selectedChapterId}...`
                            : "Ask anything about the textbook..."}
                        className="w-full bg-foreground/5 border-none rounded-2xl py-3 pl-4 pr-12 focus:ring-2 focus:ring-accent/50 outline-none transition-all"
                    />
                    <button
                        onClick={handleSend}
                        className="absolute right-2 top-1/2 -translate-y-1/2 w-8 h-8 rounded-xl bg-accent text-accent-foreground flex items-center justify-center hover:opacity-90 transition-opacity"
                    >
                        <Send className="w-4 h-4" />
                    </button>
                </div>
                <p className="text-[10px] text-center mt-2 text-foreground/30 font-medium">
                    Powered by GPT-4o with Semantic Search
                </p>
            </div>
        </div>
    );
}
