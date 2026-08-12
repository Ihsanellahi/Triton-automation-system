import React, { useEffect, useState } from 'react';
import Link from 'next/link';

interface Props {
  isOpen: boolean;
  isComplete: boolean;
  isFailed?: boolean;
  errorMessage?: string | null;
  batchId?: number | null;
  progress?: number;
  onClose: () => void;
}

export function GenerationModal({ isOpen, isComplete, isFailed = false, errorMessage, batchId, progress: externalProgress = 0, onClose }: Props) {
  const [internalProgress, setInternalProgress] = useState(0);

  useEffect(() => {
    if (isOpen && !isComplete && !isFailed) {
      setInternalProgress(0);
      const interval = setInterval(() => {
        setInternalProgress((prev) => {
          // If external progress is higher, jump to it
          if (externalProgress > prev) return externalProgress;
          // Otherwise, slowly creep up to 95%
          if (prev < 95) {
            return prev + Math.floor(Math.random() * 3) + 1;
          }
          return prev;
        });
      }, 800);
      return () => clearInterval(interval);
    } else if (isComplete) {
      setInternalProgress(100);
    }
  }, [isOpen, isComplete, isFailed, externalProgress]);

  const displayProgress = Math.max(internalProgress, externalProgress);

  if (!isOpen) return null;

  if (isFailed) {
    return (
      <div className="fixed inset-0 z-[100] flex items-center justify-center p-4">
        <div className="absolute inset-0 bg-black/60 backdrop-blur-md transition-opacity" onClick={onClose}></div>
        <div className="relative bg-[#1a2340]/90 backdrop-blur-2xl border border-red-500/30 rounded-3xl p-8 sm:p-10 max-w-md w-full shadow-[0_0_50px_rgba(239,68,68,0.15)] flex flex-col items-center text-center overflow-hidden animate-in zoom-in-95 duration-300">
          <div className="relative mb-8 mt-4">
            <div className="absolute inset-0 bg-red-500 blur-xl opacity-20 rounded-full animate-pulse"></div>
            <div className="w-20 h-20 bg-red-500/20 border-2 border-red-500/50 rounded-full flex items-center justify-center relative z-10 shadow-[0_0_20px_rgba(239,68,68,0.3)]">
              <svg className="w-10 h-10 text-red-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M6 18L18 6M6 6l12 12" />
              </svg>
            </div>
          </div>
          <h3 className="text-2xl font-bold text-white mb-3">Generation Failed</h3>
          <p className="text-slate-400 text-sm font-medium mb-6 leading-relaxed break-words">
            {errorMessage || "Something went wrong while generating this batch. Please try again."}
          </p>
          <button
            onClick={onClose}
            className="w-full bg-gradient-to-r from-red-600 to-red-500 hover:from-red-500 hover:to-red-400 text-white font-bold py-3.5 px-6 rounded-xl transition-all uppercase tracking-wide text-sm"
          >
            Dismiss
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="fixed inset-0 z-[100] flex items-center justify-center p-4">
      <div 
        className="absolute inset-0 bg-black/60 backdrop-blur-md transition-opacity" 
        onClick={!isComplete ? undefined : onClose}
      ></div>
      
      <div className="relative bg-[#1a2340]/90 backdrop-blur-2xl border border-[#c9a46a]/30 rounded-3xl p-8 sm:p-10 max-w-md w-full shadow-[0_0_50px_rgba(201,164,106,0.15)] flex flex-col items-center text-center overflow-hidden animate-in zoom-in-95 duration-300">
        
        {/* Glow effect */}
        <div className="absolute inset-0 bg-gradient-to-tr from-[#c9a46a]/0 via-[#c9a46a]/5 to-[#c9a46a]/0 pointer-events-none"></div>

        {!isComplete ? (
          <>
            <div className="relative mb-8 mt-4">
              <div className="absolute inset-0 bg-[#c9a46a] blur-xl opacity-20 rounded-full animate-pulse"></div>
              <div className="w-20 h-20 border-4 border-[#101626] border-t-[#c9a46a] border-r-[#e2c792] rounded-full animate-spin relative z-10 shadow-lg"></div>
              
              {/* Progress Percentage Text in Center */}
              <div className="absolute inset-0 flex items-center justify-center z-20">
                <span className="text-[#c9a46a] font-bold text-xs">{displayProgress}%</span>
              </div>
            </div>
            
            <h3 className="text-2xl font-bold text-white mb-3">AI is Generating</h3>
            <p className="text-slate-400 text-sm font-medium leading-relaxed mb-6">
              Please wait while the Triton Engine processes your sources into a premium marketing campaign...
            </p>

            {/* Progress Bar Container */}
            <div className="w-full bg-[#101626] rounded-full h-2.5 mb-2 overflow-hidden border border-[#c9a46a]/10">
              <div 
                className="bg-gradient-to-r from-[#c9a46a] to-[#e2c792] h-2.5 rounded-full shadow-[0_0_10px_rgba(201,164,106,0.5)] transition-all duration-500 ease-out"
                style={{ width: `${displayProgress}%` }}
              ></div>
            </div>
            <div className="w-full flex justify-between text-[10px] uppercase font-bold text-[#c9a46a]/60 tracking-wider">
              <span>Extracting</span>
              <span>Publishing</span>
            </div>
          </>
        ) : (
          <>
            <div className="relative mb-8 mt-4">
              <div className="absolute inset-0 bg-emerald-500 blur-xl opacity-20 rounded-full animate-pulse"></div>
              <div className="w-20 h-20 bg-emerald-500/20 border-2 border-emerald-500/50 rounded-full flex items-center justify-center relative z-10 shadow-[0_0_20px_rgba(16,185,129,0.3)]">
                <svg className="w-10 h-10 text-emerald-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M5 13l4 4L19 7" />
                </svg>
              </div>
            </div>
            <h3 className="text-2xl font-bold text-white mb-3">Generation Complete!</h3>
            <p className="text-slate-400 text-sm font-medium mb-8 leading-relaxed">
              Your marketing assets have been successfully created.
            </p>
            
            {batchId && (
              <Link 
                href={`/dashboard/batch/${batchId}`}
                className="w-full bg-gradient-to-r from-emerald-600 to-emerald-500 hover:from-emerald-500 hover:to-emerald-400 text-white font-bold py-3.5 px-6 rounded-xl transition-all shadow-[0_0_20px_rgba(16,185,129,0.3)] hover:shadow-[0_0_30px_rgba(16,185,129,0.5)] hover:-translate-y-0.5 uppercase tracking-wide text-sm flex items-center justify-center gap-2"
              >
                View Results
                <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M14 5l7 7m0 0l-7 7m7-7H3" /></svg>
              </Link>
            )}
            <button 
              onClick={onClose}
              className="mt-5 text-slate-500 hover:text-slate-300 text-sm font-semibold transition-colors"
            >
              Dismiss
            </button>
          </>
        )}
      </div>
    </div>
  );
}
