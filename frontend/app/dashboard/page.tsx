"use client";

import { useState, useRef, useEffect } from "react";
import { toast } from "sonner";
import { GenerationModal } from "../../components/GenerationModal";

export default function NewBatchPage() {
  const [urls, setUrls] = useState<string[]>([""]);
  const [pdfFiles, setPdfFiles] = useState<File[]>([]);
  const [screenshotFiles, setScreenshotFiles] = useState<File[]>([]);
  const [notes, setNotes] = useState("");
  const [contentType, setContentType] = useState("eblast");
  const [submitting, setSubmitting] = useState(false);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [pollingBatchId, setPollingBatchId] = useState<number | null>(null);
  const [generationComplete, setGenerationComplete] = useState(false);
  const [generationFailed, setGenerationFailed] = useState(false);
  const [generationError, setGenerationError] = useState<string | null>(null);
  const [progress, setProgress] = useState(0);

  useEffect(() => {
    let intervalId: NodeJS.Timeout;
    if (pollingBatchId && !generationComplete && !generationFailed) {
      intervalId = setInterval(async () => {
        try {
          const res = await fetch(`/api/batches/${pollingBatchId}`);
          if (res.ok) {
            const data = await res.json();
            if (data.batch.status === "completed") {
              setGenerationComplete(true);
              setProgress(100);
              clearInterval(intervalId);

              toast.success("AI Generation Complete!", {
                description: "Your content batch is ready to be reviewed.",
                duration: 10000,
              });
            } else if (data.batch.status === "failed") {
              setGenerationFailed(true);
              setGenerationError(data.batch.errorMessage || null);
              clearInterval(intervalId);

              toast.error("Generation Failed", {
                description: data.batch.errorMessage || "Something went wrong during generation.",
                duration: 10000,
              });
            } else if (data.batch.progress !== undefined) {
              setProgress(data.batch.progress);
            }
          }
        } catch (e) {
          console.error("Polling error", e);
        }
      }, 3000);
    }
    return () => {
      if (intervalId) clearInterval(intervalId);
    };
  }, [pollingBatchId, generationComplete, generationFailed]);

  const pdfInputRef = useRef<HTMLInputElement>(null);
  const screenshotInputRef = useRef<HTMLInputElement>(null);

  // --- URL handlers ---
  const handleAddUrl = () => {
    setUrls([...urls, ""]);
  };

  const handleUrlChange = (index: number, value: string) => {
    const updated = [...urls];
    updated[index] = value;
    setUrls(updated);
  };

  const handleRemoveUrl = (index: number) => {
    setUrls(urls.filter((_, i) => i !== index));
  };

  // --- PDF handlers ---
  const handlePdfChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) {
      setPdfFiles([...pdfFiles, ...Array.from(e.target.files)]);
    }
    e.target.value = "";
  };

  const handleRemovePdf = (index: number) => {
    setPdfFiles(pdfFiles.filter((_, i) => i !== index));
  };

  // --- Screenshot handlers ---
  const handleScreenshotChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) {
      setScreenshotFiles([...screenshotFiles, ...Array.from(e.target.files)]);
    }
    e.target.value = "";
  };

  const handleRemoveScreenshot = (index: number) => {
    setScreenshotFiles(screenshotFiles.filter((_, i) => i !== index));
  };

  // --- Eblast Image handler ---
  // --- Submit handler ---
  const handleSubmit = async () => {
    setSubmitting(true);
    setIsModalOpen(true);
    setGenerationComplete(false);
    setGenerationFailed(false);
    setGenerationError(null);
    setProgress(0);

    const formData = new FormData();
    formData.append("contentType", contentType);
    const cleanUrls = urls.filter((u) => u.trim() !== "");
    formData.append("urls", JSON.stringify(cleanUrls));

    pdfFiles.forEach((file) => {
      formData.append("pdfs", file);
    });

    screenshotFiles.forEach((file) => {
      formData.append("screenshots", file);
    });

    if (notes.trim() !== "") {
      formData.append("notes", notes.trim());
    }

    try {
      const res = await fetch("/api/batches", {
        method: "POST",
        body: formData,
      });

      const data = await res.json();

      if (!res.ok) {
        alert("Error: " + data.error);
        setIsModalOpen(false);
      } else {
        // Automatically trigger generation for all items in this batch
        const itemIds = data.batch.items.map((item: any) => item.id);
        if (itemIds.length > 0) {
          await fetch("/api/generate", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ itemIds }),
          });
        }

        setPollingBatchId(data.batch.id);
        setUrls([""]);
        setPdfFiles([]);
        setScreenshotFiles([]);
        setNotes("");
      }
    } catch (err) {
      console.error(err);
      alert("Something went wrong.");
      setIsModalOpen(false);
    }

    setSubmitting(false);
  };

  return (
    <div className="min-h-screen py-12 px-4 sm:px-6 lg:px-8 font-sans selection:bg-[#c9a46a]/30">
      <GenerationModal
        isOpen={isModalOpen}
        isComplete={generationComplete}
        isFailed={generationFailed}
        errorMessage={generationError}
        batchId={pollingBatchId}
        progress={progress}
        onClose={() => setIsModalOpen(false)}
      />
      
      <div className="max-w-3xl mx-auto space-y-8 relative">
        
        {/* Decorative Gold Glow */}
        <div className="absolute top-0 left-1/2 -translate-x-1/2 w-full max-w-lg h-64 bg-[#c9a46a]/10 blur-[100px] pointer-events-none rounded-full"></div>

        {/* Header Section */}
        <div className="text-center space-y-4 relative z-10">
          <h1 className="text-4xl md:text-5xl font-extrabold tracking-tight text-transparent bg-clip-text bg-gradient-to-r from-[#e2c792] via-[#c9a46a] to-[#a37d45]">
            Content Automation Engine
          </h1>
          <p className="text-lg text-slate-400 max-w-2xl mx-auto font-medium">
            Transform URLs, documents, and visual assets into ready-to-deploy marketing campaigns.
          </p>
        </div>

        {/* Main Card (Glassmorphism) */}
        <div className="relative group z-10">
          <div className="absolute -inset-0.5 bg-gradient-to-r from-[#c9a46a]/50 to-[#1a2340] rounded-3xl blur opacity-20 group-hover:opacity-40 transition duration-1000 group-hover:duration-500"></div>
          <div className="relative bg-[#1a2340]/60 backdrop-blur-xl border border-[#c9a46a]/20 rounded-3xl p-8 sm:p-10 shadow-2xl space-y-12">
            
            {/* Content Type Toggle */}
            <div className="flex justify-center">
              <div className="flex bg-[#101626]/80 p-1.5 rounded-xl border border-[#c9a46a]/20 w-fit">
                <button 
                  onClick={() => setContentType("eblast")}
                  type="button"
                  className={`px-6 py-2.5 rounded-lg text-sm font-semibold transition-all ${contentType === "eblast" ? "bg-[#c9a46a] text-[#101626] shadow-md" : "text-slate-400 hover:text-white"}`}
                >
                  Deal E-blast
                </button>
                <button 
                  onClick={() => setContentType("blog")}
                  type="button"
                  className={`px-6 py-2.5 rounded-lg text-sm font-semibold transition-all ${contentType === "blog" ? "bg-[#c9a46a] text-[#101626] shadow-md" : "text-slate-400 hover:text-white"}`}
                >
                  Blog Post
                </button>
                <button 
                  onClick={() => setContentType("social")}
                  type="button"
                  className={`px-6 py-2.5 rounded-lg text-sm font-semibold transition-all ${contentType === "social" ? "bg-[#c9a46a] text-[#101626] shadow-md" : "text-slate-400 hover:text-white"}`}
                >
                  Social Carousel
                </button>
              </div>
            </div>

            {/* URLs Section */}
            <section className="space-y-5">
              <div className="flex items-center gap-3">
                <div className="p-2 bg-[#c9a46a]/10 rounded-lg text-[#c9a46a] border border-[#c9a46a]/20">
                  <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13.828 10.172a4 4 0 00-5.656 0l-4 4a4 4 0 105.656 5.656l1.102-1.101m-.758-4.899a4 4 0 005.656 0l4-4a4 4 0 00-5.656-5.656l-1.1 1.1" />
                  </svg>
                </div>
                <h2 className="text-xl font-semibold text-white tracking-wide">Source URLs</h2>
              </div>
              <div className="space-y-3">
                {urls.map((url, index) => (
                  <div key={index} className="flex gap-3 relative group/input">
                    <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none text-[#c9a46a]/50">
                      <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13.828 10.172a4 4 0 00-5.656 0l-4 4a4 4 0 105.656 5.656l1.102-1.101m-.758-4.899a4 4 0 005.656 0l4-4a4 4 0 00-5.656-5.656l-1.1 1.1" /></svg>
                    </div>
                    <input
                      type="url"
                      value={url}
                      onChange={(e) => handleUrlChange(index, e.target.value)}
                      placeholder="https://example.com/article"
                      className="w-full bg-[#101626]/80 border border-[#c9a46a]/20 rounded-xl py-3 pl-10 pr-4 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-[#c9a46a] focus:ring-1 focus:ring-[#c9a46a] transition-all duration-300 shadow-inner"
                    />
                    {urls.length > 1 && (
                      <button
                        onClick={() => handleRemoveUrl(index)}
                        className="opacity-0 group-hover/input:opacity-100 absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-red-400 p-1 bg-[#1a2340] rounded-md transition-all duration-200 border border-white/5"
                        type="button"
                        title="Remove URL"
                      >
                        <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                        </svg>
                      </button>
                    )}
                  </div>
                ))}
              </div>
              <button
                onClick={handleAddUrl}
                type="button"
                className="inline-flex items-center gap-2 text-sm font-semibold text-[#c9a46a] hover:text-[#e2c792] transition-colors px-1 uppercase tracking-wider"
              >
                <span>+</span> Add another URL
              </button>
            </section>

            <hr className="border-[#c9a46a]/10" />

            {/* PDFs Section */}
            <section className="space-y-5">
              <div className="flex items-center gap-3">
                <div className="p-2 bg-[#c9a46a]/10 rounded-lg text-[#c9a46a] border border-[#c9a46a]/20">
                  <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                  </svg>
                </div>
                <h2 className="text-xl font-semibold text-white tracking-wide">PDF Documents</h2>
              </div>

              <input
                ref={pdfInputRef}
                type="file"
                accept="application/pdf"
                multiple
                onChange={handlePdfChange}
                className="hidden"
              />

              <button
                type="button"
                onClick={() => pdfInputRef.current?.click()}
                className="w-full relative overflow-hidden group/dropzone border-2 border-dashed border-[#c9a46a]/20 rounded-2xl p-10 flex flex-col items-center justify-center gap-3 bg-[#101626]/50 hover:bg-[#c9a46a]/5 hover:border-[#c9a46a]/50 transition-all duration-300"
              >
                <div className="absolute inset-0 bg-gradient-to-b from-transparent to-[#c9a46a]/5 opacity-0 group-hover/dropzone:opacity-100 transition-opacity"></div>
                <div className="p-4 bg-[#1a2340] rounded-full text-[#c9a46a] border border-[#c9a46a]/20 group-hover/dropzone:scale-110 group-hover/dropzone:bg-[#c9a46a]/10 transition-all duration-300 shadow-[0_0_15px_rgba(201,164,106,0.1)]">
                   <svg className="w-8 h-8" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
                  </svg>
                </div>
                <div className="text-center">
                  <p className="font-semibold text-slate-200">Click to upload PDFs</p>
                  <p className="text-sm text-slate-500 mt-1">Multiple files supported (Max 50MB)</p>
                </div>
              </button>

              {pdfFiles.length > 0 && (
                <ul className="grid grid-cols-1 sm:grid-cols-2 gap-3 mt-4">
                  {pdfFiles.map((file, index) => (
                    <li key={index} className="flex items-center gap-3 p-3 bg-[#101626]/80 border border-[#c9a46a]/20 rounded-xl group/file hover:border-[#c9a46a]/40 transition-colors">
                      <div className="p-2 bg-[#c9a46a]/10 text-[#c9a46a] rounded-lg shrink-0">
                        <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M7 21h10a2 2 0 002-2V9.414a1 1 0 00-.293-.707l-5.414-5.414A1 1 0 0012.586 3H7a2 2 0 00-2 2v14a2 2 0 002 2z" /></svg>
                      </div>
                      <span className="text-sm text-slate-300 truncate flex-1 font-medium">{file.name}</span>
                      <button
                        onClick={() => handleRemovePdf(index)}
                        className="p-1.5 text-slate-500 hover:text-red-400 hover:bg-red-500/10 rounded-md transition-colors"
                        type="button"
                        title="Remove file"
                      >
                        <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" /></svg>
                      </button>
                    </li>
                  ))}
                </ul>
              )}
            </section>

            <hr className="border-[#c9a46a]/10" />

            {/* Screenshots Section */}
            <section className="space-y-5">
              <div className="flex items-center gap-3">
                <div className="p-2 bg-[#c9a46a]/10 rounded-lg text-[#c9a46a] border border-[#c9a46a]/20">
                  <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
                  </svg>
                </div>
                <h2 className="text-xl font-semibold text-white tracking-wide">Screenshots / Images</h2>
              </div>

              <input
                ref={screenshotInputRef}
                type="file"
                accept="image/*"
                multiple
                onChange={handleScreenshotChange}
                className="hidden"
              />

              <button
                type="button"
                onClick={() => screenshotInputRef.current?.click()}
                className="w-full relative overflow-hidden group/dropzone border-2 border-dashed border-[#c9a46a]/20 rounded-2xl p-10 flex flex-col items-center justify-center gap-3 bg-[#101626]/50 hover:bg-[#c9a46a]/5 hover:border-[#c9a46a]/50 transition-all duration-300"
              >
                <div className="absolute inset-0 bg-gradient-to-b from-transparent to-[#c9a46a]/5 opacity-0 group-hover/dropzone:opacity-100 transition-opacity"></div>
                <div className="p-4 bg-[#1a2340] rounded-full text-[#c9a46a] border border-[#c9a46a]/20 group-hover/dropzone:scale-110 group-hover/dropzone:bg-[#c9a46a]/10 transition-all duration-300 shadow-[0_0_15px_rgba(201,164,106,0.1)]">
                   <svg className="w-8 h-8" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" />
                  </svg>
                </div>
                <div className="text-center">
                  <p className="font-semibold text-slate-200">Click to upload images</p>
                  <p className="text-sm text-slate-500 mt-1">PNG, JPG, WEBP supported</p>
                </div>
              </button>

              {screenshotFiles.length > 0 && (
                <ul className="grid grid-cols-1 sm:grid-cols-2 gap-3 mt-4">
                  {screenshotFiles.map((file, index) => (
                    <li key={index} className="flex items-center gap-3 p-3 bg-[#101626]/80 border border-[#c9a46a]/20 rounded-xl group/file hover:border-[#c9a46a]/40 transition-colors">
                      <div className="p-2 bg-[#c9a46a]/10 text-[#c9a46a] rounded-lg shrink-0">
                        <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z" /></svg>
                      </div>
                      <span className="text-sm text-slate-300 truncate flex-1 font-medium">{file.name}</span>
                      <button
                        onClick={() => handleRemoveScreenshot(index)}
                        className="p-1.5 text-slate-500 hover:text-red-400 hover:bg-red-500/10 rounded-md transition-colors"
                        type="button"
                        title="Remove file"
                      >
                        <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" /></svg>
                      </button>
                    </li>
                  ))}
                </ul>
              )}
            </section>

            <hr className="border-[#c9a46a]/10" />

            {/* Notes Section */}
            <section className="space-y-5">
              <div className="flex items-center gap-3">
                <div className="p-2 bg-[#c9a46a]/10 rounded-lg text-[#c9a46a] border border-[#c9a46a]/20">
                  <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" />
                  </svg>
                </div>
                <h2 className="text-xl font-semibold text-white tracking-wide">Manual Notes</h2>
              </div>
              
              <textarea
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                placeholder="Add any specific context, ideas, or instructions for this content batch..."
                rows={4}
                className="w-full bg-[#101626]/80 border border-[#c9a46a]/20 rounded-2xl p-4 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-[#c9a46a] focus:ring-1 focus:ring-[#c9a46a] transition-all duration-300 shadow-inner resize-y"
              />
            </section>

            {/* Submit Action */}
            <div className="pt-6">
              <button
                onClick={handleSubmit}
                disabled={submitting}
                type="button"
                className="w-full relative overflow-hidden group bg-gradient-to-r from-[#c9a46a] to-[#a37d45] hover:from-[#e2c792] hover:to-[#c9a46a] text-[#101626] px-8 py-5 rounded-2xl font-bold text-lg flex items-center justify-center gap-3 transition-all duration-300 disabled:opacity-50 disabled:cursor-not-allowed shadow-[0_0_30px_rgba(201,164,106,0.3)] hover:shadow-[0_0_50px_rgba(201,164,106,0.5)] hover:-translate-y-1 active:translate-y-0"
              >
                {/* Shine effect on button */}
                <div className="absolute inset-0 bg-white/20 -translate-x-full group-hover:animate-[shimmer_1.5s_infinite] skew-x-12"></div>
                
                {submitting ? (
                  <>
                    <span className="h-5 w-5 border-2 border-[#101626] border-t-transparent rounded-full animate-spin relative z-10" />
                    <span className="relative z-10">Processing Content...</span>
                  </>
                ) : (
                  <>
                    <span className="relative z-10 uppercase tracking-widest text-sm">Generate Content</span>
                    <svg className="w-5 h-5 relative z-10 group-hover:translate-x-1 transition-transform" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                    </svg>
                  </>
                )}
              </button>
            </div>
            
          </div>
        </div>

      </div>
    </div>
  );
}