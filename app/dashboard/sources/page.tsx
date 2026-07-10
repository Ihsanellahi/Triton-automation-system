"use client";

import { useState, useEffect } from "react";

type BatchItem = {
  id: number;
  batchId: number;
  type: string;
  value: string;
  status: string;
  createdAt: string;
};

type Batch = {
  id: number;
  status: string;
  createdAt: string;
  items: BatchItem[];
};

const TABS = ["url", "pdf", "screenshot"] as const;

export default function SourceLibraryPage() {
  const [batches, setBatches] = useState<Batch[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedIds, setSelectedIds] = useState<number[]>([]);
  const [activeTab, setActiveTab] = useState<Record<number, string>>({});
  const [editingId, setEditingId] = useState<number | null>(null);
  const [editValue, setEditValue] = useState("");
  const [generating, setGenerating] = useState(false);

  const fetchBatches = async () => {
    setLoading(true);
    try {
      const res = await fetch("/api/batches/list");
      const data = await res.json();
      setBatches(data.batches || []);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchBatches();
  }, []);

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
      alert("Failed to delete.");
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
      alert("Failed to update.");
    }
  };

  const handleGenerate = async () => {
    if (selectedIds.length === 0) {
      alert("Please select at least one item.");
      return;
    }
    setGenerating(true);
    try {
      const res = await fetch("/api/generate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ itemIds: selectedIds }),
      });
      const data = await res.json();
      if (!res.ok) {
        alert("Error: " + data.error);
      } else {
        alert(`Generation started! Job ID: ${data.jobId}`);
        setSelectedIds([]);
        fetchBatches();
      }
    } catch (err) {
      console.error(err);
      alert("Something went wrong.");
    } finally {
      setGenerating(false);
    }
  };

  const statusColor = (status: string) => {
    switch (status) {
      case "pending":
        return "bg-gray-100 text-gray-700 border border-gray-200";
      case "processing":
        return "bg-yellow-50 text-yellow-700 border border-yellow-200";
      case "completed":
        return "bg-green-50 text-green-700 border border-green-200";
      case "error":
        return "bg-red-50 text-red-700 border border-red-200";
      default:
        return "bg-gray-100 text-gray-700 border border-gray-200";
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
      <div className="p-8 bg-white text-black min-h-screen">Loading...</div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto p-8 space-y-8 pb-28 bg-white text-black min-h-screen">
      <div>
        <h1 className="text-2xl font-bold text-black">Source Library</h1>
        <p className="text-sm text-gray-500 mt-1">
          Select items and generate content, or edit/delete existing sources.
        </p>
      </div>

      {batches.length === 0 && (
        <p className="text-gray-500 text-sm">
          No batches yet. Go add some sources.
        </p>
      )}

      {batches.map((batch) => {
        const currentTab = getActiveTab(batch.id);
        const filteredItems = batch.items.filter((i) => i.type === currentTab);

        return (
          <div
            key={batch.id}
            className="border border-gray-200 rounded-lg p-5 space-y-4 bg-white shadow-sm"
          >
            <div className="flex justify-between items-center">
              <h2 className="font-semibold text-black">Batch #{batch.id}</h2>
              <span className="text-xs text-gray-500">
                {formatDate(batch.createdAt)}
              </span>
            </div>

            {/* Tabs */}
            <div className="flex gap-1 border-b border-gray-200">
              {TABS.map((tab) => {
                const count = batch.items.filter((i) => i.type === tab).length;
                return (
                  <button
                    key={tab}
                    onClick={() => setTab(batch.id, tab)}
                    className={`px-4 py-2 text-sm font-medium capitalize border-b-2 transition ${
                      currentTab === tab
                        ? "border-blue-600 text-blue-600"
                        : "border-transparent text-gray-500 hover:text-gray-700"
                    }`}
                  >
                    {tab}s ({count})
                  </button>
                );
              })}
            </div>

            {/* Items list */}
            <div className="space-y-2">
              {filteredItems.length === 0 && (
                <p className="text-sm text-gray-400">
                  No {currentTab}s in this batch.
                </p>
              )}
              {filteredItems.map((item) => (
                <div
                  key={item.id}
                  className="flex items-center gap-3 border border-gray-200 rounded-md px-3 py-2.5 bg-white"
                >
                  <input
                    type="checkbox"
                    checked={selectedIds.includes(item.id)}
                    onChange={() => toggleSelect(item.id)}
                    className="h-4 w-4 accent-blue-600"
                  />

                  <div className="flex-1 min-w-0">
                    {editingId === item.id ? (
                      <div className="flex gap-2">
                        <input
                          type="text"
                          value={editValue}
                          onChange={(e) => setEditValue(e.target.value)}
                          className="flex-1 border border-gray-300 rounded-md px-2 py-1 text-sm text-black focus:outline-none focus:ring-2 focus:ring-blue-500"
                        />
                        <button
                          onClick={saveEdit}
                          className="text-xs font-medium text-green-700 border border-green-200 bg-green-50 hover:bg-green-100 px-3 py-1 rounded-md transition"
                          type="button"
                        >
                          Save
                        </button>
                        <button
                          onClick={() => setEditingId(null)}
                          className="text-xs font-medium text-gray-600 border border-gray-200 bg-gray-50 hover:bg-gray-100 px-3 py-1 rounded-md transition"
                          type="button"
                        >
                          Cancel
                        </button>
                      </div>
                    ) : (
                      <p className="text-sm text-black truncate">
                        {item.value}
                      </p>
                    )}
                    <p className="text-xs text-gray-400 mt-0.5">
                      {formatDate(item.createdAt)}
                    </p>
                  </div>

                  <span
                    className={`text-xs px-2.5 py-1 rounded-full font-medium shrink-0 ${statusColor(
                      item.status
                    )}`}
                  >
                    {item.status}
                  </span>

                  {item.type === "url" && editingId !== item.id && (
                    <button
                      onClick={() => startEdit(item)}
                      className="text-xs font-medium text-blue-600 border border-blue-200 bg-blue-50 hover:bg-blue-100 px-3 py-1.5 rounded-md transition shrink-0"
                      type="button"
                    >
                      Edit
                    </button>
                  )}

                  <button
                    onClick={() => handleDelete(item.id)}
                    className="text-xs font-medium text-red-600 border border-red-200 bg-red-50 hover:bg-red-100 px-3 py-1.5 rounded-md transition shrink-0"
                    type="button"
                  >
                    Delete
                  </button>
                </div>
              ))}
            </div>
          </div>
        );
      })}

      {/* Sticky Generate Bar */}
      {selectedIds.length > 0 && (
        <div className="fixed bottom-0 left-64 right-0 bg-white border-t border-gray-200 p-4 flex justify-center shadow-lg">
          <button
            onClick={handleGenerate}
            disabled={generating}
            type="button"
            className="bg-blue-600 hover:bg-blue-700 active:bg-blue-800 text-white px-6 py-3 rounded-lg font-semibold disabled:opacity-50 transition shadow-sm flex items-center gap-2"
          >
            {generating ? (
              <>
                <span className="h-4 w-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
                Starting...
              </>
            ) : (
              `Generate Selected (${selectedIds.length})`
            )}
          </button>
        </div>
      )}
    </div>
  );
}