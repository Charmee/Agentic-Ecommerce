"use client";

import { useEffect, useRef, useState } from "react";
import { Bot, Send, User, Zap, ShoppingBag, Package, Headphones } from "lucide-react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { sendChatMessage } from "@/lib/api";
import { useSession } from "next-auth/react";
import { v4 as uuidv4 } from "uuid";

interface Message {
  id: string;
  role: "user" | "assistant";
  content: string;
  intent?: string;
  tool_calls?: Array<{ tool: string; args: Record<string, unknown> }>;
  timestamp: Date;
}

const INTENT_ICONS: Record<string, React.ReactNode> = {
  shopping: <ShoppingBag className="w-3 h-3" />,
  pricing: <Zap className="w-3 h-3" />,
  support: <Headphones className="w-3 h-3" />,
  inventory: <Package className="w-3 h-3" />,
};

const INTENT_COLORS: Record<string, string> = {
  shopping: "bg-brand-100 text-brand-700",
  pricing: "bg-amber-100 text-amber-700",
  support: "bg-blue-100 text-blue-700",
  inventory: "bg-green-100 text-green-700",
  general: "bg-gray-100 text-gray-600",
};

const SUGGESTIONS = [
  "Find me a gaming laptop under ₹1,00,000 with RTX GPU",
  "Best wireless mechanical keyboard under ₹5000",
  "Compare Sony WH-1000XM5 vs boAt Rockerz",
  "Show me today's best deals",
  "Where is my order?",
];

// Singleton session ID per browser tab
const SESSION_ID = uuidv4();

export default function ChatInterface() {
  const { data: session } = useSession();
  const [messages, setMessages] = useState<Message[]>([
    {
      id: "welcome",
      role: "assistant",
      content:
        "Hello! I'm **ShopBot AI** 🤖, your intelligent shopping assistant.\n\nI can help you:\n- 🔍 **Find products** using natural language\n- ⚖️ **Compare** options side-by-side\n- 🛒 **Add to cart** and checkout\n- 📦 **Track your orders**\n\nWhat are you looking for today?",
      timestamp: new Date(),
    },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const sendMessage = async (text: string) => {
    if (!text.trim() || loading) return;

    const userMsg: Message = {
      id: uuidv4(),
      role: "user",
      content: text,
      timestamp: new Date(),
    };

    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setLoading(true);

    try {
      const response = await sendChatMessage(text, SESSION_ID, session?.user?.user_id);

      const assistantMsg: Message = {
        id: uuidv4(),
        role: "assistant",
        content: response.response,
        intent: response.intent,
        tool_calls: response.tool_calls,
        timestamp: new Date(),
      };

      setMessages((prev) => [...prev, assistantMsg]);
      }  catch (err) {
          console.error("Chat API Error:", err);

          const errorMessage =
            err instanceof Error ? err.message : String(err);

          const errorMsg: Message = {
            id: uuidv4(),
            role: "assistant",
            content: `⚠️ ${errorMessage}`,
            timestamp: new Date(),
          };

          setMessages((prev) => [...prev, errorMsg]);
        }
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    sendMessage(input);
  };

  return (
    <div className="flex flex-col h-full bg-white rounded-2xl shadow-card-hover border border-purple-100/60 overflow-hidden">
      {/* Header */}
      <div className="flex items-center gap-3 p-4 relative overflow-hidden
                     bg-gradient-to-r from-brand-600 via-brand-700 to-brand-800 text-white">
        <div className="absolute inset-0 pointer-events-none opacity-20"
             style={{background: "radial-gradient(circle at 20% 50%, rgba(255,255,255,0.3) 0%, transparent 50%), radial-gradient(circle at 80% 20%, rgba(255,255,255,0.15) 0%, transparent 40%)"}} />
        <div className="w-10 h-10 rounded-xl bg-white/20 flex items-center justify-center ring-1 ring-white/30">
          <Bot className="w-6 h-6" />
        </div>
        <div>
          <h2 className="font-bold text-lg">ShopBot AI</h2>
          <p className="text-brand-200 text-xs">Multi-Agent Shopping Assistant</p>
        </div>
        <div className="ml-auto flex items-center gap-1.5">
          <span className="w-2 h-2 bg-green-400 rounded-full animate-pulse" />
          <span className="text-xs text-brand-200">Online</span>
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4 min-h-0 bg-gray-50/40">
        {messages.map((msg) => (
          <div
            key={msg.id}
            className={`flex gap-3 animate-slide-up ${
              msg.role === "user" ? "flex-row-reverse" : ""
            }`}
          >
            {/* Avatar */}
            <div
              className={`flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center ${
                msg.role === "assistant"
                  ? "bg-gradient-to-br from-brand-500 to-brand-700 text-white"
                  : "bg-gray-200 text-gray-600"
              }`}
            >
              {msg.role === "assistant" ? (
                <Bot className="w-4 h-4" />
              ) : (
                <User className="w-4 h-4" />
              )}
            </div>

            {/* Bubble */}
            <div
              className={`max-w-[80%] ${
                msg.role === "user" ? "items-end" : "items-start"
              } flex flex-col gap-1`}
            >
              <div
                className={`px-4 py-3 rounded-2xl text-sm leading-relaxed ${
                  msg.role === "user"
                    ? "bg-gradient-to-br from-brand-600 to-brand-700 text-white rounded-tr-sm"
                    : "bg-white text-gray-800 border border-purple-50/80 shadow-sm rounded-tl-sm"
                }`}
              >
                {msg.role === "assistant" ? (
                  <div className="prose-chat">
                    <ReactMarkdown remarkPlugins={[remarkGfm]}>
                      {msg.content}
                    </ReactMarkdown>
                  </div>
                ) : (
                  msg.content
                )}
              </div>

              {/* Intent badge + tool calls */}
              <div className="flex items-center gap-2 flex-wrap">
                <span className="text-xs text-gray-400" suppressHydrationWarning>
                  {msg.timestamp.toLocaleTimeString([], {
                    hour: "2-digit",
                    minute: "2-digit",
                    hour12: false,
                  })}
                </span>
                {msg.intent && msg.intent !== "general" && (
                  <span
                    className={`flex items-center gap-1 text-xs px-2 py-0.5 rounded-full font-medium ${
                      INTENT_COLORS[msg.intent] || INTENT_COLORS.general
                    }`}
                  >
                    {INTENT_ICONS[msg.intent]}
                    {msg.intent}
                  </span>
                )}
                {msg.tool_calls && msg.tool_calls.length > 0 && (
                  <span className="text-xs text-gray-400">
                    🔧 {msg.tool_calls.map((tc) => tc.tool).join(", ")}
                  </span>
                )}
              </div>
            </div>
          </div>
        ))}

        {/* Typing indicator */}
        {loading && (
          <div className="flex gap-3 animate-fade-in">
            <div className="w-8 h-8 rounded-full bg-gradient-to-br from-brand-500 to-brand-700 flex items-center justify-center">
              <Bot className="w-4 h-4 text-white" />
            </div>
            <div className="bg-gray-50 border border-gray-100 rounded-2xl rounded-tl-sm px-4 py-3">
              <div className="flex gap-1.5 items-center h-5">
                {[0, 1, 2].map((i) => (
                  <span
                    key={i}
                    className="w-2 h-2 bg-brand-400 rounded-full animate-bounce"
                    style={{ animationDelay: `${i * 0.15}s` }}
                  />
                ))}
              </div>
            </div>
          </div>
        )}

        <div ref={bottomRef} />
      </div>

      {/* Suggestions */}
      {messages.length <= 1 && (
        <div className="px-4 pb-2">
          <p className="text-xs text-gray-400 mb-2">Try asking:</p>
          <div className="flex flex-wrap gap-2">
            {SUGGESTIONS.map((s) => (
              <button
                key={s}
                onClick={() => sendMessage(s)}
                className="text-xs bg-brand-50 hover:bg-brand-100 text-brand-700 border border-brand-200 px-3 py-1.5 rounded-full transition-all hover:shadow-sm hover:border-brand-300 active:scale-95"
              >
                {s}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Input */}
      <form
        onSubmit={handleSubmit}
        className="flex gap-2 p-4 border-t border-purple-50 bg-white"
      >
        <input
          ref={inputRef}
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask me anything about products..."
          disabled={loading}
          className="input-base flex-1 bg-gray-50/80 disabled:opacity-50 disabled:cursor-not-allowed"
        />
        <button
          type="submit"
          disabled={loading || !input.trim()}
          className="px-4 py-2.5 bg-brand-600 hover:bg-brand-700 disabled:bg-gray-200 text-white disabled:text-gray-400 rounded-xl transition-all font-medium flex items-center gap-2 shadow-md hover:shadow-lg active:scale-95 disabled:shadow-none"
        >
          <Send className="w-4 h-4" />
        </button>
      </form>
    </div>
  );
}
