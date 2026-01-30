"use client";

import { Send, User, Bot, Sparkles } from "lucide-react";
import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";

export default function ChatInterface() {
    const [input, setInput] = useState("");
    const [messages, setMessages] = useState([
        { role: "bot", content: "Hi! I'm your LearnMore assistant. Upload your textbook and I'll help you explore and create interactive lessons!" },
    ]);

    const handleSend = async () => {
        if (!input.trim()) return;
        const userMsg = { role: "user", content: input };
        setMessages(prev => [...prev, userMsg]);
        setInput("");

        try {
            const response = await fetch(`http://localhost:8000/chat?input_text=${encodeURIComponent(input)}`, {
                method: 'POST',
            });
            const data = await response.json();
            setMessages(prev => [...prev, {
                role: "bot",
                content: data.response
            }]);
        } catch (error) {
            console.error("Error calling chat API:", error);
            setMessages(prev => [...prev, {
                role: "bot",
                content: "I'm having trouble connecting to my brain right now. Please make sure the backend is running!"
            }]);
        }
    };

    return (
        <div className="flex flex-col h-full glass border-l w-96 z-10">
            <div className="p-4 border-b flex items-center justify-between">
                <div className="flex items-center gap-2">
                    <Sparkles className="w-4 h-4 text-accent" />
                    <span className="font-semibold">AI Assistant</span>
                </div>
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
                                <p className="text-sm leading-relaxed">{msg.content}</p>
                            </div>
                        </motion.div>
                    ))}
                </AnimatePresence>
            </div>

            <div className="p-4 border-t">
                <div className="relative group">
                    <input
                        type="text"
                        value={input}
                        onChange={(e) => setInput(e.target.value)}
                        onKeyPress={(e) => e.key === "Enter" && handleSend()}
                        placeholder="Ask anything about the textbook..."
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
                    Powered by Gemini AI Engine
                </p>
            </div>
        </div>
    );
}
