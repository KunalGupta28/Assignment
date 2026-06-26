"use client";

import { useEffect, useState, use } from "react";
import { useRouter } from "next/navigation";
import { getReport } from "@/lib/api";
import { CheckCircle, BarChart3, FileText, ArrowLeft, Download, RefreshCw, BrainCircuit } from "lucide-react";
import { motion } from "framer-motion";

export default function ReportPage({ params }: { params: Promise<{ id: string }> }) {
  const router = useRouter();
  const unwrappedParams = use(params);
  const sessionId = unwrappedParams.id;
  
  const [report, setReport] = useState<any>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    getReport(sessionId)
      .then((data) => {
        setReport(data);
        setIsLoading(false);
      })
      .catch((err) => {
        console.error("Failed to load report", err);
        setIsLoading(false);
      });
  }, [sessionId]);

  if (isLoading) {
    return (
      <div className="min-h-screen bg-[#0f172a] flex flex-col items-center justify-center text-blue-400">
        <RefreshCw className="w-10 h-10 animate-spin mb-4" />
        <p>Analyzing interview session...</p>
      </div>
    );
  }

  if (!report) {
    return (
      <div className="min-h-screen bg-[#0f172a] text-white flex flex-col items-center justify-center">
        <p className="text-xl">Report not found or error occurred.</p>
        <button onClick={() => router.push("/")} className="mt-4 text-blue-400 underline">Return Home</button>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[#0f172a] text-slate-100 p-6 lg:p-12">
      <div className="max-w-5xl mx-auto">
        
        {/* Header */}
        <div className="flex flex-col md:flex-row justify-between items-start md:items-center mb-10 gap-4">
          <div>
            <button onClick={() => router.push("/")} className="flex items-center text-slate-400 hover:text-white text-sm mb-4 transition-colors">
              <ArrowLeft className="w-4 h-4 mr-2" /> Back to Home
            </button>
            <h1 className="text-3xl md:text-4xl font-bold text-white mb-2">Interview Report</h1>
            <p className="text-slate-400">
              Session for <span className="text-blue-400 font-medium">{report.role}</span>
              {report.candidate_name && ` • ${report.candidate_name}`}
            </p>
          </div>
          
          <button 
            onClick={() => window.print()}
            className="flex items-center px-4 py-2 bg-slate-800 hover:bg-slate-700 rounded-lg text-sm font-medium transition-colors"
          >
            <Download className="w-4 h-4 mr-2" />
            Download PDF
          </button>
        </div>

        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-10">
          <motion.div initial={{opacity:0, y:20}} animate={{opacity:1, y:0}} transition={{delay: 0.1}} className="bg-slate-800/50 rounded-2xl p-6 border border-slate-700/50 flex items-center gap-4">
            <div className="w-12 h-12 rounded-full bg-blue-500/20 flex items-center justify-center">
              <CheckCircle className="w-6 h-6 text-blue-400" />
            </div>
            <div>
              <p className="text-slate-400 text-sm">Questions Answered</p>
              <p className="text-2xl font-semibold">{report.total_questions}</p>
            </div>
          </motion.div>
          
          <motion.div initial={{opacity:0, y:20}} animate={{opacity:1, y:0}} transition={{delay: 0.2}} className="bg-slate-800/50 rounded-2xl p-6 border border-slate-700/50 flex items-center gap-4">
            <div className="w-12 h-12 rounded-full bg-purple-500/20 flex items-center justify-center">
              <BarChart3 className="w-6 h-6 text-purple-400" />
            </div>
            <div>
              <p className="text-slate-400 text-sm">Performance Score</p>
              <p className="text-2xl font-semibold">Qualitative</p>
            </div>
          </motion.div>

          <motion.div initial={{opacity:0, y:20}} animate={{opacity:1, y:0}} transition={{delay: 0.3}} className="bg-slate-800/50 rounded-2xl p-6 border border-slate-700/50 flex items-center gap-4">
            <div className="w-12 h-12 rounded-full bg-emerald-500/20 flex items-center justify-center">
              <FileText className="w-6 h-6 text-emerald-400" />
            </div>
            <div>
              <p className="text-slate-400 text-sm">Session Status</p>
              <p className="text-2xl font-semibold text-emerald-400">Completed</p>
            </div>
          </motion.div>
        </div>

        {/* Overall Summary */}
        <motion.div 
          initial={{opacity:0, y:20}} animate={{opacity:1, y:0}} transition={{delay: 0.4}}
          className="bg-gradient-to-br from-blue-900/40 to-indigo-900/20 border border-blue-500/30 rounded-2xl p-8 mb-10"
        >
          <h2 className="text-xl font-semibold text-white mb-4 flex items-center">
            <SparklesIcon className="w-5 h-5 mr-2 text-blue-400" />
            Executive Summary
          </h2>
          <p className="text-slate-300 leading-relaxed">
            {report.overall_summary}
          </p>
        </motion.div>

        {/* Q&A Breakdown */}
        <div>
          <h2 className="text-xl font-semibold text-white mb-6">Detailed Breakdown</h2>
          <div className="space-y-6">
            {report.qa_pairs.map((qa: any, idx: number) => (
              <motion.div 
                initial={{opacity:0, y:20}} animate={{opacity:1, y:0}} transition={{delay: 0.5 + (idx * 0.1)}}
                key={idx} 
                className="bg-slate-800/30 rounded-2xl p-6 md:p-8 border border-slate-700/50"
              >
                <div className="flex gap-4 mb-4">
                  <div className="flex-shrink-0 w-8 h-8 rounded-full bg-slate-700 flex items-center justify-center text-sm font-medium">
                    {idx + 1}
                  </div>
                  <div>
                    <h3 className="text-lg font-medium text-slate-100 mb-4">{qa.question}</h3>
                    
                    <div className="bg-slate-900/50 rounded-xl p-4 mb-4 border border-slate-800">
                      <p className="text-sm text-slate-400 mb-1 font-medium">Candidate's Answer:</p>
                      <p className="text-slate-300 whitespace-pre-wrap">{qa.answer}</p>
                    </div>
                    
                    <div className="bg-blue-900/20 rounded-xl p-4 border border-blue-500/20 flex gap-3">
                      <BrainCircuit className="w-5 h-5 text-blue-400 flex-shrink-0 mt-0.5" />
                      <div>
                        <p className="text-sm text-blue-300 mb-1 font-medium">AI Feedback:</p>
                        <p className="text-blue-200/80 text-sm">{qa.feedback}</p>
                      </div>
                    </div>
                  </div>
                </div>
              </motion.div>
            ))}
          </div>
        </div>

      </div>
    </div>
  );
}

function SparklesIcon(props: any) {
  return (
    <svg {...props} xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="m12 3-1.912 5.813a2 2 0 0 1-1.275 1.275L3 12l5.813 1.912a2 2 0 0 1 1.275 1.275L12 21l1.912-5.813a2 2 0 0 1 1.275-1.275L21 12l-5.813-1.912a2 2 0 0 1-1.275-1.275L12 3Z"/></svg>
  )
}
