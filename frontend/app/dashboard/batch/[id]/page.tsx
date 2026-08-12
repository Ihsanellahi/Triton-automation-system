"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import { toast } from "sonner";
import React from "react";

export default function BatchResultsPage() {
  const { id } = useParams();
  const router = useRouter();
  const [batch, setBatch] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<"eblast" | "blog" | "social">("eblast");
  const [captions, setCaptions] = useState<{ linkedin?: string; instagram?: string; hashtags?: string } | null>(null);
  const [publishing, setPublishing] = useState(false);
  const [sendingBlogDraft, setSendingBlogDraft] = useState(false);
  const [articleUrlInput, setArticleUrlInput] = useState("");
  const [savingArticleUrl, setSavingArticleUrl] = useState(false);

  useEffect(() => {
    setArticleUrlInput(batch?.articleUrl || "");
  }, [batch?.articleUrl]);

  useEffect(() => {
    if (batch?.status === "completed") {
      fetch(`/outputs/${id}/captions.json`)
        .then(r => r.ok ? r.json() : null)
        .then(data => {
          if (data) setCaptions(data);
        })
        .catch(e => console.error("Failed to load captions", e));
    }
  }, [batch?.status, id]);

  useEffect(() => {
    async function fetchBatch() {
      try {
        const res = await fetch(`/api/batches/${id}`);
        if (!res.ok) throw new Error("Failed to fetch batch");
        const data = await res.json();
        setBatch(data.batch);
      } catch (e) {
        console.error(e);
      } finally {
        setLoading(false);
      }
    }
    fetchBatch();
  }, [id]);

  const handlePublish = async () => {
    setPublishing(true);
    try {
      const res = await fetch(`/api/batches/${id}/publish`, {
        method: "POST",
      });
      const data = await res.json();
      if (!res.ok) {
        toast.error(data.detail || "Failed to upload");
      } else {
        toast.success("Uploading to GHL Emails, GHL Website, LinkedIn, and Instagram...");
      }
    } catch (e) {
      console.error("Publish error", e);
      toast.error("Something went wrong while uploading.");
    } finally {
      setPublishing(false);
    }
  };

  const handleSendBlogToGHL = async () => {
    setSendingBlogDraft(true);
    try {
      const res = await fetch(`/api/batches/${id}/publish/blog`, {
        method: "POST",
      });
      const data = await res.json();
      if (!res.ok) {
        toast.error(data.detail || "Failed to send blog to GHL.");
      } else {
        toast.success(`Draft created in GHL: "${data.post.title}"`, {
          description: "Saved as a DRAFT - review and publish it from within GHL when ready.",
          duration: 8000,
        });
      }
    } catch (e) {
      console.error("GHL blog draft error", e);
      toast.error("Something went wrong while sending to GHL.");
    } finally {
      setSendingBlogDraft(false);
    }
  };

  const handleSaveArticleUrl = async () => {
    setSavingArticleUrl(true);
    try {
      const res = await fetch(`/api/batches/${id}/article-url`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ articleUrl: articleUrlInput.trim() }),
      });
      const data = await res.json();
      if (!res.ok) {
        toast.error(data.detail || "Failed to save the article link.");
      } else {
        setBatch(data.batch);
        toast.success("Article link saved - the eblast's CTA button now points to it.");
      }
    } catch (e) {
      console.error("Article URL save error", e);
      toast.error("Something went wrong while saving the link.");
    } finally {
      setSavingArticleUrl(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center font-sans bg-[#101626]">
        <span className="h-8 w-8 border-2 border-[#c9a46a] border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  if (!batch) {
    return (
      <div className="min-h-screen flex items-center justify-center flex-col gap-4 font-sans text-slate-300 bg-[#101626]">
        <p className="text-xl">Batch not found.</p>
        <button onClick={() => router.push("/dashboard/sources")} className="text-[#c9a46a] underline">Go back</button>
      </div>
    );
  }

  // The social carousel always produces exactly 4 slides.
  const possibleSlides = Array.from({ length: 4 }, (_, i) => i + 1);

  return (
    <div className="min-h-screen py-8 px-4 sm:px-6 lg:px-8 font-sans bg-[#101626]">
      <div className="max-w-7xl mx-auto space-y-6">
        
        {/* Header */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h1 className="text-3xl font-extrabold text-transparent bg-clip-text bg-gradient-to-r from-[#e2c792] to-[#c9a46a]">
              Batch Results
            </h1>
            <p className="text-slate-400 mt-1 text-sm">
              Reviewing generated assets for batch #{batch.id}
            </p>
          </div>
          
          <div className="flex items-center gap-3">
            <button 
              onClick={() => router.push("/dashboard")}
              className="px-5 py-2.5 bg-[#1a2340] hover:bg-[#c9a46a]/10 border border-[#c9a46a]/20 text-[#c9a46a] rounded-xl text-sm font-bold transition-all shadow-sm"
            >
              Create New Batch
            </button>
            <button 
              onClick={handlePublish}
              disabled={publishing || batch.status !== "completed"}
              className="px-6 py-2.5 bg-gradient-to-r from-[#c9a46a] to-[#a37d45] hover:from-[#e2c792] hover:to-[#c9a46a] text-[#101626] rounded-xl text-sm font-extrabold transition-all shadow-[0_0_15px_rgba(201,164,106,0.3)] hover:shadow-[0_0_25px_rgba(201,164,106,0.5)] disabled:opacity-50 flex items-center gap-2"
            >
              {publishing ? (
                <>
                  <span className="h-4 w-4 border-2 border-[#101626] border-t-transparent rounded-full animate-spin" />
                  Uploading...
                </>
              ) : (
                <>
                  <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-8l-4-4m0 0L8 8m4-4v12" /></svg>
                  Upload to GHL & Socials
                </>
              )}
            </button>
          </div>
        </div>

        {/* Status Warning */}
        {batch.status !== "completed" && (
          <div className={`border p-4 rounded-xl text-sm font-semibold flex items-center gap-2 ${
            batch.status === "failed" 
              ? "bg-rose-500/10 border-rose-500/30 text-rose-400" 
              : "bg-amber-500/10 border-amber-500/30 text-amber-400"
          }`}>
            {batch.status === "failed" ? (
              <svg className="w-5 h-5 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
              </svg>
            ) : (
              <span className="h-4 w-4 border-2 border-amber-400 border-t-transparent rounded-full animate-spin shrink-0" />
            )}
            {batch.status === "failed" 
              ? `This batch failed during generation: ${batch.errorMessage || "Check backend logs"}. The results below are partial/incomplete.`
              : `This batch is currently ${batch.status}. The results below may be incomplete.`
            }
          </div>
        )}

        {/* Tab Navigation */}
        <div className="flex items-center justify-between flex-wrap gap-3">
          <div className="flex bg-[#1a2340]/60 p-1.5 rounded-xl border border-[#c9a46a]/20 w-fit backdrop-blur-md shadow-lg">
            <button
              onClick={() => setActiveTab("eblast")}
              className={`px-6 py-2.5 rounded-lg text-sm font-semibold transition-all ${activeTab === "eblast" ? "bg-[#c9a46a] text-[#101626] shadow-md" : "text-slate-400 hover:text-white"}`}
            >
              E-blast
            </button>
            <button
              onClick={() => setActiveTab("blog")}
              className={`px-6 py-2.5 rounded-lg text-sm font-semibold transition-all ${activeTab === "blog" ? "bg-[#c9a46a] text-[#101626] shadow-md" : "text-slate-400 hover:text-white"}`}
            >
              Blog Post
            </button>
            <button
              onClick={() => setActiveTab("social")}
              className={`px-6 py-2.5 rounded-lg text-sm font-semibold transition-all ${activeTab === "social" ? "bg-[#c9a46a] text-[#101626] shadow-md" : "text-slate-400 hover:text-white"}`}
            >
              Social Graphics
            </button>
          </div>

          {activeTab === "blog" && (
            <button
              onClick={handleSendBlogToGHL}
              disabled={sendingBlogDraft || batch.status !== "completed" || !batch.generatedWebsiteCopy}
              className="px-5 py-2.5 bg-gradient-to-r from-[#c9a46a] to-[#a37d45] hover:from-[#e2c792] hover:to-[#c9a46a] text-[#101626] rounded-xl text-sm font-extrabold transition-all shadow-[0_0_15px_rgba(201,164,106,0.3)] hover:shadow-[0_0_25px_rgba(201,164,106,0.5)] disabled:opacity-50 flex items-center gap-2"
            >
              {sendingBlogDraft ? (
                <>
                  <span className="h-4 w-4 border-2 border-[#101626] border-t-transparent rounded-full animate-spin" />
                  Sending Draft...
                </>
              ) : (
                <>
                  <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2.5} d="M4 16v1a3 3 0 003 3h10a3 3 0 003-3v-1m-4-8l-4-4m0 0L8 8m4-4v12" /></svg>
                  Send Blog to GHL Draft
                </>
              )}
            </button>
          )}
        </div>

        {activeTab === "eblast" && (
          <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-3 bg-[#1a2340]/60 border border-[#c9a46a]/20 rounded-xl p-3 backdrop-blur-md">
            <label className="text-sm text-slate-400 font-semibold whitespace-nowrap px-1">Article URL</label>
            <input
              type="url"
              value={articleUrlInput}
              onChange={(e) => setArticleUrlInput(e.target.value)}
              placeholder="Paste the live published blog URL here (e.g. from GHL after you publish it)"
              className="flex-1 px-3 py-2 rounded-lg bg-[#101626] border border-[#c9a46a]/20 text-slate-200 text-sm placeholder:text-slate-500 focus:outline-none focus:border-[#c9a46a]/60"
            />
            <button
              onClick={handleSaveArticleUrl}
              disabled={savingArticleUrl || !articleUrlInput.trim()}
              className="px-5 py-2 bg-gradient-to-r from-[#c9a46a] to-[#a37d45] hover:from-[#e2c792] hover:to-[#c9a46a] text-[#101626] rounded-lg text-sm font-bold transition-all disabled:opacity-50 whitespace-nowrap"
            >
              {savingArticleUrl ? "Saving..." : "Save Link"}
            </button>
          </div>
        )}

        {/* Content Viewer */}
        <div className="bg-white rounded-3xl overflow-hidden shadow-2xl border-4 border-[#1a2340] min-h-[700px] flex">
          
          {activeTab === "eblast" && (
            <iframe 
              srcDoc={batch.generatedNewsletter || "<h2>No Eblast generated yet.</h2>"} 
              className="w-full h-full min-h-[800px] bg-white border-0" 
              title="Eblast Preview"
            />
          )}

          {activeTab === "blog" && (
            <iframe 
              srcDoc={batch.generatedWebsiteCopy || "<h2>No Blog generated yet.</h2>"} 
              className="w-full h-full min-h-[800px] bg-white border-0" 
              title="Blog Preview"
            />
          )}

          {activeTab === "social" && (
            <div className="w-full p-8 bg-slate-50 overflow-y-auto min-h-[800px] flex flex-col gap-8">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-8 max-w-5xl mx-auto">
                {possibleSlides.map((num) => {
                  return (
                    <div key={num} className="flex flex-col gap-2">
                      <img
                        src={`/outputs/${batch.id}/slide_${num}.png`}
                        alt={`Slide ${num}`}
                        className="w-full aspect-square bg-white shadow-lg rounded-xl border border-slate-200"
                        onError={(e) => {
                          // Hide the image container completely if the image doesn't exist
                          e.currentTarget.parentElement!.style.display = "none";
                        }}
                      />
                    </div>
                  );
                })}
              </div>
              
              {/* Captions UI */}
              {captions && (
                <div className="max-w-5xl mx-auto w-full grid grid-cols-1 md:grid-cols-2 gap-8 mt-4">
                  {/* LinkedIn */}
                  <div className="bg-white p-6 rounded-2xl shadow-xl border border-slate-200 flex flex-col gap-4">
                    <div className="flex justify-between items-center">
                      <h3 className="font-bold text-[#0077b5] text-lg flex items-center gap-2">
                         LinkedIn Caption
                      </h3>
                      <button 
                        onClick={() => {
                          navigator.clipboard.writeText(`${captions.linkedin}\n\n${captions.hashtags}`);
                          toast.success("LinkedIn caption copied!");
                        }}
                        className="text-xs bg-slate-100 hover:bg-slate-200 text-slate-600 px-3 py-1.5 rounded-md font-semibold transition-colors"
                      >
                        Copy
                      </button>
                    </div>
                    <p className="text-sm text-slate-700 whitespace-pre-wrap flex-1">{captions.linkedin}</p>
                    <p className="text-sm text-[#0077b5] font-semibold">{captions.hashtags}</p>
                  </div>

                  {/* Instagram */}
                  <div className="bg-white p-6 rounded-2xl shadow-xl border border-slate-200 flex flex-col gap-4">
                    <div className="flex justify-between items-center">
                      <h3 className="font-bold text-transparent bg-clip-text bg-gradient-to-r from-[#f09433] via-[#dc2743] to-[#bc1888] text-lg flex items-center gap-2">
                        Instagram Caption
                      </h3>
                      <button 
                        onClick={() => {
                          navigator.clipboard.writeText(`${captions.instagram}\n\n${captions.hashtags}`);
                          toast.success("Instagram caption copied!");
                        }}
                        className="text-xs bg-slate-100 hover:bg-slate-200 text-slate-600 px-3 py-1.5 rounded-md font-semibold transition-colors"
                      >
                        Copy
                      </button>
                    </div>
                    <p className="text-sm text-slate-700 whitespace-pre-wrap flex-1">{captions.instagram}</p>
                    <p className="text-sm text-[#bc1888] font-semibold">{captions.hashtags}</p>
                  </div>
                </div>
              )}
            </div>
          )}

        </div>
      </div>
    </div>
  );
}
