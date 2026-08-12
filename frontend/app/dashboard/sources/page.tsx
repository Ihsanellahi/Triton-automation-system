"use client";

import { useState, useEffect, useRef } from "react";
import Link from "next/link";
import { toast } from "sonner";
import { GenerationModal } from "../../../components/GenerationModal";

type BatchItem = {
  id: number;
  batchId: number;
  type: string;
  value: string;
  filename?: string;
  status: string;
  createdAt: string;
};

type Batch = {
  id: number;
  status: string;
  progress?: number;
  errorMessage?: string | null;
  createdAt: string;
  items: BatchItem[];
};

const TABS = ["url", "pdf", "screenshot", "notes"] as const;

export default function SourceLibraryPage() {
  const [batches, setBatches] = useState<Batch[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedIds, setSelectedIds] = useState<number[]>([]);
  const [activeTab, setActiveTab] = useState<Record<number, string>>({});
  const [editingId, setEditingId] = useState<number | null>(null);
  const [editValue, setEditValue] = useState("");
  const [generating, setGenerating] = useState(false);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [generationComplete, setGenerationComplete] = useState(false);
  const [generationFailed, setGenerationFailed] = useState(false);
  const [generationError, setGenerationError] = useState<string | null>(null);
  const [generatingBatchId, setGeneratingBatchId] = useState<number | null>(null);
  const [progress, setProgress] = useState(0);
  const prevBatchesRef = useRef<Batch[]>([]);

  const fetchBatches = async () => {
    setLoading(true);
    try {
      const res = await fetch("/api/batches/list");
      const data = await res.json();
      setBatches(data.batches || []);
      prevBatchesRef.current = data.batches || [];
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const fetchBatchesSilent = async () => {
    try {
      const res = await fetch("/api/batches/list");
      const data = await res.json();
      const newBatches = data.batches || [];
      
      // Compare and notify
      newBatches.forEach((newBatch: Batch) => {
        const oldBatch = prevBatchesRef.current.find(b => b.id === newBatch.id);
        const wasInProgress = oldBatch && (oldBatch.status === "processing" || oldBatch.status === "generating");
        if (wasInProgress && newBatch.status === "completed") {
          toast.success(`Batch #${newBatch.id} Complete!`, {
            description: "Your content batch is ready to be reviewed.",
            duration: 10000,
          });
        } else if (wasInProgress && newBatch.status === "failed") {
          toast.error(`Batch #${newBatch.id} Failed`, {
            description: newBatch.errorMessage || "Something went wrong during generation.",
            duration: 10000,
          });
        }
      });
      
      prevBatchesRef.current = newBatches;
      setBatches(newBatches);
    } catch (err) {
      console.error(err);
    }
  };

  useEffect(() => {
    fetchBatches();
    
    const intervalId = setInterval(() => {
      fetchBatchesSilent();
    }, 4000);

    return () => clearInterval(intervalId);
  }, []);

  // Watch the batch's own status while the generation modal is open. Item-level
  // status turns "completed" right after extraction, before generation even
  // starts, so it can't be used to detect that the batch is actually done - or
  // that it failed. batch.status is the source of truth for both.
  useEffect(() => {
    if (isModalOpen && !generationComplete && !generationFailed && selectedIds.length > 0 && batches.length > 0) {

      let currentBatch: Batch | null = null;
      for (const b of batches) {
        if (b.items.some(i => i.id === selectedIds[0])) {
          currentBatch = b;
          break;
        }
      }

      if (!currentBatch) return;

      if (currentBatch.progress !== undefined) {
        setProgress(currentBatch.progress);
      }

      if (currentBatch.status === "failed") {
        setGenerationFailed(true);
        setGenerationError(currentBatch.errorMessage || null);
      } else if (currentBatch.status === "completed") {
        setGenerationComplete(true);
        setGeneratingBatchId(currentBatch.id);
      }
    }
  }, [batches, isModalOpen, generationComplete, generationFailed, selectedIds]);

  const getActiveTab = (batchId: number) => activeTab[batchId] || "url";

  const setTab = (batchId: number, tab: string) => {
    setActiveTab({ ...activeTab, [batchId]: tab });
  };

  const toggleSelect = (id: number) => {
    setSelectedIds((prev) =>
      prev.includes(id) ? prev.filter((i) => i !== id) : [...prev, id]
    );
  };

  const handleDelete = async (id: number) => {
    if (!confirm("Delete this item?")) return;
    try {
      await fetch(`/api/items/${id}`, { method: "DELETE" });
      setSelectedIds((prev) => prev.filter((i) => i !== id));
      fetchBatches();
    } catch (err) {
      console.error(err);
      toast.error("Failed to delete.");
    }
  };

  const startEdit = (item: BatchItem) => {
    setEditingId(item.id);
    setEditValue(item.value);
  };

  const saveEdit = async () => {
    if (editingId === null) return;
    try {
      await fetch(`/api/items/${editingId}`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ value: editValue }),
      });
      setEditingId(null);
      fetchBatches();
    } catch (err) {
      console.error(err);
      toast.error("Failed to update.");
    }
  };

  const handleGenerate = async () => {
    if (selectedIds.length === 0) {
      toast.error("Please select at least one item.");
      return;
    }
    setGenerating(true);
    setIsModalOpen(true);
    setGenerationComplete(false);
    setGenerationFailed(false);
    setGenerationError(null);
    setProgress(0);
    
    try {
      const res = await fetch("/api/generate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ itemIds: selectedIds }),
      });
      const data = await res.json();
      if (!res.ok) {
        toast.error("Error: " + data.error);
        setIsModalOpen(false);
      } else {
        fetchBatches();
      }
    } catch (err) {
      console.error(err);
      toast.error("Something went wrong.");
      setIsModalOpen(false);
    } finally {
      setGenerating(false);
    }
  };

  const statusColor = (status: string) => {
    switch (status) {
      case "pending":
        return "bg-slate-800 text-slate-300 border border-slate-700";
      case "processing":
        return "bg-[#c9a46a]/20 text-[#c9a46a] border border-[#c9a46a]/30";
      case "completed":
        return "bg-emerald-500/20 text-emerald-400 border border-emerald-500/30";
      case "error":
        return "bg-rose-500/20 text-rose-400 border border-rose-500/30";
      default:
        return "bg-slate-800 text-slate-300 border border-slate-700";
    }
  };

  const formatDate = (dateStr: string) => {
    const d = new Date(dateStr);
    return d.toLocaleString("en-US", {
      dateStyle: "medium",
      timeStyle: "short",
    });
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-screen text-[#c9a46a]">
        <div className="flex flex-col items-center gap-4">
          <span className="h-8 w-8 border-4 border-[#c9a46a]/30 border-t-[#c9a46a] rounded-full animate-spin" />
          <p className="font-medium tracking-widest uppercase text-sm">Loading Library...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-5xl mx-auto p-8 space-y-8 pb-32 font-sans selection:bg-[#c9a46a]/30">
      
      <GenerationModal
        isOpen={isModalOpen}
        isComplete={generationComplete}
        isFailed={generationFailed}
        errorMessage={generationError}
        batchId={generatingBatchId}
        progress={progress}
        onClose={() => {
          setIsModalOpen(false);
          if (generationComplete) {
            setSelectedIds([]);
          }
        }}
      />

      {/* Header */}
      <div className="flex items-center justify-between border-b border-[#c9a46a]/20 pb-6">
        <div>
          <h1 className="text-3xl font-extrabold tracking-tight text-transparent bg-clip-text bg-gradient-to-r from-[#e2c792] via-[#c9a46a] to-[#a37d45]">
            Source Library
          </h1>
          <p className="text-sm text-slate-400 mt-2 font-medium">
            Manage your uploaded assets and select items to generate marketing campaigns.
          </p>
        </div>
        <Link 
          href="/dashboard"
          className="bg-[#1a2340] hover:bg-[#c9a46a]/10 text-[#c9a46a] border border-[#c9a46a]/30 px-5 py-2.5 rounded-xl text-sm font-semibold transition-all duration-300 shadow-lg shadow-[#c9a46a]/5"
        >
          + Add New Source
        </Link>
      </div>

      {batches.length === 0 && (
        <div className="text-center py-20 bg-[#1a2340]/40 border border-[#c9a46a]/10 rounded-3xl backdrop-blur-sm">
          <div className="inline-flex items-center justify-center p-4 bg-[#c9a46a]/10 rounded-full mb-4 text-[#c9a46a]">
            <svg className="w-8 h-8" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M19 11H5m14 0a2 2 0 012 2v6a2 2 0 01-2 2H5a2 2 0 01-2-2v-6a2 2 0 012-2m14 0V9a2 2 0 00-2-2M5 11V9a2 2 0 002-2m0 0V5a2 2 0 012-2h6a2 2 0 012 2v2M7 7h10" /></svg>
          </div>
          <h3 className="text-xl font-semibold text-white mb-2">No Sources Found</h3>
          <p className="text-slate-400 mb-6 max-w-md mx-auto">You haven't created any content batches yet. Upload your first source to get started.</p>
          <Link 
            href="/dashboard"
            className="inline-block bg-[#c9a46a] text-[#101626] px-6 py-3 rounded-xl font-bold transition-all duration-300 hover:shadow-[0_0_20px_rgba(201,164,106,0.4)]"
          >
            Create First Batch
          </Link>
        </div>
      )}

      <div className="space-y-6">
        {batches.map((batch) => {
          const currentTab = getActiveTab(batch.id);
          const filteredItems = batch.items.filter((i) => i.type === currentTab);

          return (
            <div
              key={batch.id}
              className="bg-[#1a2340]/60 backdrop-blur-xl border border-[#c9a46a]/20 rounded-2xl overflow-hidden shadow-2xl transition-all duration-300 hover:border-[#c9a46a]/40"
            >
              {/* Batch Header */}
              <div className="flex justify-between items-center bg-black/20 p-5 border-b border-[#c9a46a]/10">
                <div className="flex items-center gap-3">
                  <div className="w-2 h-8 bg-gradient-to-b from-[#e2c792] to-[#c9a46a] rounded-full"></div>
                  <h2 className="font-bold text-white text-lg tracking-wide">Batch #{batch.id}</h2>
                  {(batch.status === "completed" || batch.status === "failed") && (
                    <Link 
                      href={`/dashboard/batch/${batch.id}`}
                      className="ml-4 bg-emerald-600/90 text-white px-4 py-1.5 rounded-lg text-xs font-bold uppercase tracking-wider hover:bg-emerald-500 transition-colors shadow-[0_0_15px_rgba(16,185,129,0.3)]"
                    >
                      View Results
                    </Link>
                  )}
                </div>
                <div className="flex items-center gap-2 text-sm text-slate-400 font-medium">
                  <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" /></svg>
                  {formatDate(batch.createdAt)}
                </div>
              </div>

              {/* Tabs */}
              <div className="flex gap-4 px-5 pt-3 bg-black/10 border-b border-[#c9a46a]/10">
                {TABS.map((tab) => {
                  const count = batch.items.filter((i) => i.type === tab).length;
                  const isActive = currentTab === tab;
                  return (
                    <button
                      key={tab}
                      onClick={() => setTab(batch.id, tab)}
                      className={`px-4 py-3 text-sm font-semibold capitalize transition-all border-b-2 relative ${
                        isActive
                          ? "border-[#c9a46a] text-[#c9a46a]"
                          : "border-transparent text-slate-400 hover:text-slate-200"
                      }`}
                    >
                      {tab}s ({count})
                      {isActive && (
                        <div className="absolute bottom-0 left-0 w-full h-[1px] bg-[#c9a46a] shadow-[0_0_10px_rgba(201,164,106,0.8)]"></div>
                      )}
                    </button>
                  );
                })}
              </div>

              {/* Items list */}
              <div className="p-5 space-y-3">
                {filteredItems.length === 0 && (
                  <div className="text-center py-8">
                    <p className="text-sm text-slate-500 font-medium">
                      No {currentTab}s found in this batch.
                    </p>
                  </div>
                )}
                {filteredItems.map((item) => (
                  <div
                    key={item.id}
                    className="flex items-center gap-4 border border-[#c9a46a]/10 rounded-xl px-4 py-3 bg-[#101626]/80 hover:bg-[#101626] transition-colors group/item"
                  >
                    <input
                      type="checkbox"
                      checked={selectedIds.includes(item.id)}
                      onChange={() => toggleSelect(item.id)}
                      className="h-5 w-5 rounded border-[#c9a46a]/30 bg-black/40 text-[#c9a46a] focus:ring-[#c9a46a] focus:ring-offset-0 cursor-pointer"
                    />

                    <div className="flex-1 min-w-0">
                      {editingId === item.id ? (
                        <div className="flex gap-2">
                          <input
                            type="text"
                            value={editValue}
                            onChange={(e) => setEditValue(e.target.value)}
                            className="flex-1 bg-black/40 border border-[#c9a46a]/30 rounded-lg px-3 py-1.5 text-sm text-white focus:outline-none focus:border-[#c9a46a]"
                          />
                          <button
                            onClick={saveEdit}
                            className="text-xs font-bold text-[#101626] bg-[#c9a46a] hover:bg-[#e2c792] px-4 py-1.5 rounded-lg transition"
                            type="button"
                          >
                            Save
                          </button>
                          <button
                            onClick={() => setEditingId(null)}
                            className="text-xs font-bold text-slate-300 border border-slate-600 hover:bg-slate-800 px-4 py-1.5 rounded-lg transition"
                            type="button"
                          >
                            Cancel
                          </button>
                        </div>
                      ) : (
                        <p className="text-sm text-slate-200 truncate font-medium">
                          {item.filename || item.value}
                        </p>
                      )}
                      <p className="text-xs text-slate-500 mt-1">
                        {formatDate(item.createdAt)}
                      </p>
                    </div>

                    <span
                      className={`text-xs px-3 py-1 rounded-md font-semibold tracking-wide shrink-0 ${statusColor(
                        item.status
                      )}`}
                    >
                      {item.status.toUpperCase()}
                    </span>

                    <div className="flex gap-2 opacity-0 group-hover/item:opacity-100 transition-opacity shrink-0">
                      {item.type === "url" && editingId !== item.id && (
                        <button
                          onClick={() => startEdit(item)}
                          className="text-slate-400 hover:text-[#c9a46a] p-1.5 bg-[#1a2340] rounded-md transition-colors border border-transparent hover:border-[#c9a46a]/30"
                          type="button"
                          title="Edit URL"
                        >
                          <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M11 5H6a2 2 0 00-2 2v11a2 2 0 002 2h11a2 2 0 002-2v-5m-1.414-9.414a2 2 0 112.828 2.828L11.828 15H9v-2.828l8.586-8.586z" /></svg>
                        </button>
                      )}

                      <button
                        onClick={() => handleDelete(item.id)}
                        className="text-slate-400 hover:text-rose-400 p-1.5 bg-[#1a2340] rounded-md transition-colors border border-transparent hover:border-rose-500/30"
                        type="button"
                        title="Delete Item"
                      >
                         <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" /></svg>
                      </button>
                    </div>

                  </div>
                ))}
              </div>
            </div>
          );
        })}
      </div>

      {/* Sticky Generate Bar */}
      {selectedIds.length > 0 && (
        <div className="fixed bottom-0 left-64 right-0 bg-[#1a2340]/90 backdrop-blur-xl border-t border-[#c9a46a]/20 p-6 flex justify-center shadow-[0_-10px_40px_rgba(0,0,0,0.5)] z-50">
          <button
            onClick={handleGenerate}
            disabled={generating}
            type="button"
            className="w-full max-w-lg relative overflow-hidden group bg-gradient-to-r from-[#c9a46a] to-[#a37d45] hover:from-[#e2c792] hover:to-[#c9a46a] text-[#101626] px-8 py-4 rounded-xl font-bold text-lg flex items-center justify-center gap-3 transition-all duration-300 disabled:opacity-50 disabled:cursor-not-allowed shadow-[0_0_20px_rgba(201,164,106,0.3)] hover:shadow-[0_0_40px_rgba(201,164,106,0.5)] hover:-translate-y-1 active:translate-y-0"
          >
            {/* Shine effect */}
            <div className="absolute inset-0 bg-white/20 -translate-x-full group-hover:animate-[shimmer_1.5s_infinite] skew-x-12"></div>
            
            {generating ? (
              <>
                <span className="h-5 w-5 border-2 border-[#101626] border-t-transparent rounded-full animate-spin relative z-10" />
                <span className="relative z-10">Starting Generation...</span>
              </>
            ) : (
              <>
                <span className="relative z-10 uppercase tracking-widest text-sm">Generate Campaigns ({selectedIds.length})</span>
                <svg className="w-5 h-5 relative z-10 group-hover:translate-x-1 transition-transform" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
                </svg>
              </>
            )}
          </button>
        </div>
      )}
    </div>
  );
}