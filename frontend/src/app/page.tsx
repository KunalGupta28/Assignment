"use client";

import { useState, useEffect, useRef } from "react";
import { useRouter } from "next/navigation";
import { uploadResume, getRoles, createSession } from "@/lib/api";
import { Upload, ChevronDown, CheckCircle2, Loader2, Sparkles } from "lucide-react";
import { motion } from "framer-motion";

export default function Home() {
  const router = useRouter();
  const [file, setFile] = useState<File | null>(null);
  const [roles, setRoles] = useState<string[]>([]);
  const [selectedRole, setSelectedRole] = useState("");
  const [candidateName, setCandidateName] = useState("");
  const [isUploading, setIsUploading] = useState(false);
  const [extractedData, setExtractedData] = useState<any>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    getRoles().then((data) => {
      setRoles(data.roles);
      if (data.roles.length > 0) setSelectedRole(data.roles[0]);
    }).catch(console.error);
  }, []);

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      const selectedFile = e.target.files[0];
      setFile(selectedFile);
      setIsUploading(true);
      try {
        const data = await uploadResume(selectedFile);
        setExtractedData(data);
      } catch (error) {
        console.error("Upload failed", error);
        alert("Failed to parse resume. Please try a different file.");
        setFile(null);
      } finally {
        setIsUploading(false);
      }
    }
  };

  const handleStart = async () => {
    if (!extractedData || !selectedRole) return;
    setIsUploading(true);
    try {
      const session = await createSession({
        role: selectedRole,
        candidate_name: candidateName,
        resume_text: extractedData.resume_text,
        extracted_skills: extractedData.extracted_skills
      });
      router.push(`/interview/${session.id}`);
    } catch (error) {
      console.error("Session creation failed", error);
      alert("Failed to start interview.");
      setIsUploading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#0f172a] text-slate-100 flex flex-col items-center justify-center p-6 relative overflow-hidden">
      {/* Background decoration */}
      <div className="absolute top-0 left-0 w-full h-full overflow-hidden z-0">
        <div className="absolute -top-[10%] -left-[10%] w-[40%] h-[40%] rounded-full bg-blue-600/20 blur-[120px]"></div>
        <div className="absolute top-[60%] -right-[10%] w-[30%] h-[40%] rounded-full bg-purple-600/20 blur-[120px]"></div>
      </div>

      <motion.div 
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6 }}
        className="z-10 w-full max-w-xl bg-slate-800/60 backdrop-blur-xl border border-slate-700/50 rounded-2xl shadow-2xl p-8"
      >
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center p-3 bg-blue-500/10 rounded-xl mb-4">
            <Sparkles className="w-8 h-8 text-blue-400" />
          </div>
          <h1 className="text-3xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-indigo-400">
            InterviewAI
          </h1>
          <p className="text-slate-400 mt-2 text-sm">Role-based Candidate Screening by PGAGI</p>
        </div>

        <div className="space-y-6">
          <div>
            <label className="block text-sm font-medium text-slate-300 mb-2">Candidate Name (Optional)</label>
            <input 
              type="text" 
              value={candidateName}
              onChange={(e) => setCandidateName(e.target.value)}
              placeholder="e.g. Jane Doe"
              className="w-full bg-slate-900/50 border border-slate-700 rounded-lg px-4 py-3 text-slate-100 focus:outline-none focus:ring-2 focus:ring-blue-500 transition-all"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-slate-300 mb-2">Target Role</label>
            <div className="relative">
              <select 
                value={selectedRole}
                onChange={(e) => setSelectedRole(e.target.value)}
                className="w-full bg-slate-900/50 border border-slate-700 rounded-lg px-4 py-3 text-slate-100 appearance-none focus:outline-none focus:ring-2 focus:ring-blue-500 transition-all"
              >
                {roles.map(r => <option key={r} value={r}>{r}</option>)}
              </select>
              <ChevronDown className="absolute right-4 top-3.5 w-5 h-5 text-slate-400 pointer-events-none" />
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-slate-300 mb-2">Resume (PDF or TXT)</label>
            
            <div 
              onClick={() => fileInputRef.current?.click()}
              className={`border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all ${
                file ? "border-green-500/50 bg-green-500/5" : "border-slate-700 hover:border-blue-500/50 hover:bg-slate-800/80"
              }`}
            >
              <input 
                type="file" 
                ref={fileInputRef} 
                onChange={handleFileChange} 
                accept=".pdf,.txt" 
                className="hidden" 
              />
              {isUploading && !extractedData ? (
                <div className="flex flex-col items-center">
                  <Loader2 className="w-8 h-8 text-blue-400 animate-spin mb-3" />
                  <p className="text-slate-300 text-sm">Processing Resume...</p>
                </div>
              ) : extractedData ? (
                <div className="flex flex-col items-center">
                  <div className="w-12 h-12 bg-green-500/20 rounded-full flex items-center justify-center mb-3">
                    <CheckCircle2 className="w-6 h-6 text-green-400" />
                  </div>
                  <p className="text-slate-200 font-medium">{file?.name}</p>
                  <p className="text-slate-400 text-xs mt-1">
                    {extractedData.extracted_skills.skills.length} skills identified
                  </p>
                </div>
              ) : (
                <div className="flex flex-col items-center">
                  <div className="w-12 h-12 bg-slate-800 rounded-full flex items-center justify-center mb-3">
                    <Upload className="w-6 h-6 text-slate-400" />
                  </div>
                  <p className="text-slate-300">Click to upload or drag and drop</p>
                  <p className="text-slate-500 text-xs mt-2">Max file size: 10MB</p>
                </div>
              )}
            </div>
          </div>

          <button 
            onClick={handleStart}
            disabled={!extractedData || isUploading}
            className={`w-full py-4 rounded-xl font-medium text-lg transition-all flex justify-center items-center ${
              extractedData && !isUploading 
                ? "bg-blue-600 hover:bg-blue-500 text-white shadow-[0_0_20px_rgba(37,99,235,0.3)] hover:shadow-[0_0_25px_rgba(37,99,235,0.5)]" 
                : "bg-slate-700/50 text-slate-500 cursor-not-allowed"
            }`}
          >
            {isUploading && extractedData ? <Loader2 className="w-5 h-5 animate-spin mr-2" /> : null}
            Start Interview
          </button>
        </div>
      </motion.div>
    </div>
  );
}
