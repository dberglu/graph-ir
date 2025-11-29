"use client";

import { useState, useRef, useEffect } from "react";
import { Send, Sparkles, X, Mic } from "lucide-react";

interface CopilotOverlayProps {
    onClose: () => void;
    onGraphAction: (action: any) => void;
}

interface Message {
    role: "user" | "assistant";
    content: string;
}

export default function CopilotOverlay({ onClose, onGraphAction }: CopilotOverlayProps) {
    const [messages, setMessages] = useState<Message[]>([
        { role: "assistant", content: "I'm your Graph Commander. Ask me to filter the graph, find connections, or analyze risks." }
    ]);
    const [input, setInput] = useState("");
    const [loading, setLoading] = useState(false);
    const messagesEndRef = useRef<HTMLDivElement>(null);

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    };

    useEffect(() => {
        scrollToBottom();
    }, [messages]);

    const handleSubmit = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!input.trim()) return;

        const userMsg = input;
        setInput("");
        setMessages((prev) => [...prev, { role: "user", content: userMsg }]);
        setLoading(true);

        try {
            const res = await fetch("http://localhost:8000/chat/command", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ query: userMsg }),
            });
            const data = await res.json();

            setMessages((prev) => [...prev, { role: "assistant", content: data.message }]);

            // Execute Graph Actions if present
            if (data.actions) {
                data.actions.forEach((action: any) => {
                    console.log("Executing Action:", action);
                    onGraphAction(action);
                });
            }
        } catch (err) {
            console.error(err);
            setMessages((prev) => [...prev, { role: "assistant", content: "Sorry, I encountered an error processing your command." }]);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="fixed bottom-8 left-1/2 -translate-x-1/2 w-[600px] max-w-[90vw] bg-white/90 backdrop-blur-xl shadow-2xl rounded-3xl border border-indigo-100 z-50 flex flex-col overflow-hidden animate-in slide-in-from-bottom-10 duration-500">
            {/* Header */}
            <div className="p-4 border-b border-indigo-50 flex items-center justify-between bg-gradient-to-r from-indigo-50/50 to-white">
                <div className="flex items-center gap-2 text-indigo-900 font-bold">
                    <div className="w-8 h-8 bg-indigo-600 rounded-full flex items-center justify-center text-white shadow-lg shadow-indigo-200">
                        <Sparkles size={16} />
                    </div>
                    Graph Copilot
                </div>
                <button onClick={onClose} className="text-slate-400 hover:text-slate-600 transition-colors">
                    <X size={20} />
                </button>
            </div>

            {/* Messages */}
            <div className="flex-1 p-4 overflow-y-auto max-h-[400px] min-h-[200px] space-y-4 bg-slate-50/30">
                {messages.map((msg, idx) => (
                    <div key={idx} className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}>
                        <div
                            className={`max-w-[80%] px-4 py-3 rounded-2xl text-sm leading-relaxed shadow-sm ${msg.role === "user"
                                    ? "bg-indigo-600 text-white rounded-br-none"
                                    : "bg-white text-slate-700 border border-slate-100 rounded-bl-none"
                                }`}
                        >
                            {msg.content}
                        </div>
                    </div>
                ))}
                {loading && (
                    <div className="flex justify-start">
                        <div className="bg-white px-4 py-3 rounded-2xl rounded-bl-none border border-slate-100 shadow-sm flex items-center gap-2">
                            <div className="w-2 h-2 bg-indigo-400 rounded-full animate-bounce" style={{ animationDelay: "0ms" }} />
                            <div className="w-2 h-2 bg-indigo-400 rounded-full animate-bounce" style={{ animationDelay: "150ms" }} />
                            <div className="w-2 h-2 bg-indigo-400 rounded-full animate-bounce" style={{ animationDelay: "300ms" }} />
                        </div>
                    </div>
                )}
                <div ref={messagesEndRef} />
            </div>

            {/* Input */}
            <form onSubmit={handleSubmit} className="p-4 bg-white border-t border-slate-100">
                <div className="relative flex items-center">
                    <input
                        type="text"
                        className="w-full pl-4 pr-12 py-3 bg-slate-50 border border-slate-200 rounded-xl focus:outline-none focus:ring-2 focus:ring-indigo-500/20 focus:border-indigo-500 transition-all text-slate-900 placeholder-slate-400"
                        placeholder="Ask to filter, zoom, or analyze..."
                        value={input}
                        onChange={(e) => setInput(e.target.value)}
                        disabled={loading}
                    />
                    <button
                        type="submit"
                        disabled={!input.trim() || loading}
                        className="absolute right-2 p-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 disabled:opacity-50 disabled:hover:bg-indigo-600 transition-all shadow-md"
                    >
                        <Send size={16} />
                    </button>
                </div>
            </form>
        </div>
    );
}
