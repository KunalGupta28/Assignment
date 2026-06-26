"use client";

import { useEffect, useState, use } from "react";
import { useRouter } from "next/navigation";
import { startInterview, submitAnswer } from "@/lib/api";
import { Send, Loader2, BrainCircuit } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";

export default function InterviewPage({ params }: { params: Promise<{ id: string }> }) {
  const router = useRouter();
  const unwrappedParams = use(params);
  const sessionId = unwrappedParams.id;
  
  const [question, setQuestion] = useState<any>(null);
  const [answer, setAnswer] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [history, setHistory] = useState<{q: string, a: string}[]>([]);

  useEffect(() => {
    startInterview(sessionId)
      .then((data) => {
        setQuestion(data);
        setIsLoading(false);
      })
      .catch((err) => {
        console.error("Failed to start interview", err);
        // Might be already completed or error
        router.push(`/report/${sessionId}`);
      });
  }, [sessionId, router]);

  const handleSubmit = async () => {
    if (!answer.trim() || isSubmitting || !question) return;
    
    setIsSubmitting(true);
    const currentQText = question.question_text;
    const currentAnswer = answer;
    
    try {
      const res = await submitAnswer(sessionId, question.id, currentAnswer);
      
      setHistory([...history, { q: currentQText, a: currentAnswer }]);
      setAnswer("");
      
      if (res.status === "next_question") {
        setQuestion(res.question);
      } else {
        router.push(`/report/${sessionId}`);
      }
    } catch (err) {
      console.error("Submit failed", err);
      alert("Failed to submit answer.");
    } finally {
      setIsSubmitting(false);
    }
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-[#0f172a] flex flex-col items-center justify-center text-blue-400">
        <BrainCircuit className="w-12 h-12 animate-pulse mb-4" />
        <p>Generating personalized questions...</p>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[#0f172a] text-slate-100 flex p-6 lg:p-12 gap-8 max-w-7xl mx-auto">
      
      {/* Main Interview Area */}
      <div className="flex-1 flex flex-col max-w-3xl">
        <div className="flex items-center justify-between mb-8">
          <div className="flex items-center gap-2">
            <BrainCircuit className="text-blue-500 w-6 h-6" />
            <span className="font-semibold text-lg text-slate-200">InterviewAI</span>
          </div>
          <div className="text-sm font-medium px-3 py-1 bg-blue-500/10 text-blue-400 rounded-full border border-blue-500/20">
            Question {question?.order_index}
          </div>
        </div>

        <AnimatePresence mode="wait">
          <motion.div 
            key={question?.id}
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -20 }}
            transition={{ duration: 0.4 }}
            className="flex-1 flex flex-col"
          >
            <div className="bg-slate-800/40 border border-slate-700/50 rounded-2xl p-8 mb-6 shadow-lg relative overflow-hidden">
              <div className="absolute top-0 left-0 w-2 h-full bg-blue-500"></div>
              <h2 className="text-2xl leading-relaxed font-medium text-slate-100">
                {question?.question_text}
              </h2>
            </div>

            <div className="relative flex-1 min-h-[200px] mb-6">
              <textarea
                value={answer}
                onChange={(e) => setAnswer(e.target.value)}
                placeholder="Type your answer here..."
                className="w-full h-full bg-slate-900/50 border border-slate-700 rounded-2xl p-6 text-lg text-slate-200 focus:outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500 transition-all resize-none shadow-inner"
              />
            </div>

            <div className="flex justify-end">
              <button
                onClick={handleSubmit}
                disabled={!answer.trim() || isSubmitting}
                className="bg-blue-600 hover:bg-blue-500 disabled:bg-slate-700 disabled:text-slate-500 text-white px-8 py-4 rounded-xl font-medium flex items-center gap-2 transition-all"
              >
                {isSubmitting ? <Loader2 className="w-5 h-5 animate-spin" /> : <Send className="w-5 h-5" />}
                {isSubmitting ? "Submitting..." : "Submit Answer"}
              </button>
            </div>
          </motion.div>
        </AnimatePresence>
      </div>

      {/* History Sidebar */}
      <div className="hidden lg:flex w-80 flex-col border-l border-slate-800 pl-8">
        <h3 className="text-sm font-semibold text-slate-400 uppercase tracking-wider mb-6">Session History</h3>
        <div className="flex-1 overflow-y-auto space-y-6 pr-2 custom-scrollbar">
          {history.length === 0 ? (
            <p className="text-slate-600 text-sm">No answers submitted yet.</p>
          ) : (
            history.map((h, i) => (
              <motion.div 
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                key={i} 
                className="bg-slate-800/30 rounded-xl p-4 border border-slate-800"
              >
                <div className="text-xs font-medium text-blue-400 mb-2">Question {i + 1}</div>
                <p className="text-sm text-slate-300 mb-3 line-clamp-2">{h.q}</p>
                <div className="text-xs text-slate-500 bg-slate-900/50 p-2 rounded-lg line-clamp-3">
                  {h.a}
                </div>
              </motion.div>
            ))
          )}
        </div>
      </div>
    </div>
  );
}
