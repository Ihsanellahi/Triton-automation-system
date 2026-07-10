"use client";

import { useState, useRef } from "react";

export default function NewBatchPage() {
  const [urls, setUrls] = useState<string[]>([""]);
  const [pdfFiles, setPdfFiles] = useState<File[]>([]);
  const [screenshotFiles, setScreenshotFiles] = useState<File[]>([]);
  const [submitting, setSubmitting] = useState(false);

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

  // --- Submit handler ---
  const handleSubmit = async () => {
    setSubmitting(true);

    const formData = new FormData();
    const cleanUrls = urls.filter((u) => u.trim() !== "");
    formData.append("urls", JSON.stringify(cleanUrls));

    pdfFiles.forEach((file) => {
      formData.append("pdfs", file);
    });

    screenshotFiles.forEach((file) => {
      formData.append("screenshots", file);
    });

    try {
      const res = await fetch("/api/batches", {
        method: "POST",
        body: formData,
      });

      const data = await res.json();

      if (!res.ok) {
        alert("Error: " + data.error);
      } else {
        alert("Batch created successfully! ID: " + data.batch.id);
        setUrls([""]);
        setPdfFiles([]);
        setScreenshotFiles([]);
      }
    } catch (err) {
      console.error(err);
      alert("Something went wrong.");
    }

    setSubmitting(false);
  };

  return (
    <div className="max-w-2xl mx-auto p-8 space-y-10 bg-white text-black min-h-screen">
      <div>
        <h1 className="text-2xl font-bold text-black">New Content Batch</h1>
        <p className="text-sm text-gray-500 mt-1">
          Add URLs, PDFs, or screenshots to generate marketing content.
        </p>
      </div>

      {/* URLs Section */}
      <section className="space-y-3">
        <h2 className="text-base font-semibold text-black">URLs</h2>
        {urls.map((url, index) => (
          <div key={index} className="flex gap-2">
            <input
              type="text"
              value={url}
              onChange={(e) => handleUrlChange(index, e.target.value)}
              placeholder="https://example.com/article"
              className="flex-1 border border-gray-300 rounded-md px-3 py-2 text-sm text-black placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
            {urls.length > 1 && (
              <button
                onClick={() => handleRemoveUrl(index)}
                className="text-xs font-medium text-red-600 border border-red-200 bg-red-50 hover:bg-red-100 px-3 py-1 rounded-md transition"
                type="button"
              >
                Remove
              </button>
            )}
          </div>
        ))}
        <button
          onClick={handleAddUrl}
          type="button"
          className="text-sm font-medium text-blue-600 border border-blue-200 bg-blue-50 hover:bg-blue-100 px-4 py-2 rounded-md transition"
        >
          + Add URL
        </button>
      </section>

      {/* PDFs Section */}
      <section className="space-y-3">
        <h2 className="text-base font-semibold text-black">PDFs</h2>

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
          className="w-full border-2 border-dashed border-gray-300 rounded-lg py-8 flex flex-col items-center gap-2 hover:border-blue-500 hover:bg-blue-50 transition"
        >
          <span className="text-3xl">📄</span>
          <span className="font-medium text-black">Click to upload PDFs</span>
          <span className="text-sm text-gray-500">
            Multiple files supported
          </span>
        </button>

        {pdfFiles.length > 0 && (
          <ul className="space-y-1 mt-2">
            {pdfFiles.map((file, index) => (
              <li
                key={index}
                className="flex justify-between items-center text-sm border border-gray-200 rounded-md px-3 py-2 bg-gray-50"
              >
                <span className="text-black truncate">📄 {file.name}</span>
                <button
                  onClick={() => handleRemovePdf(index)}
                  className="text-xs font-medium text-red-600 border border-red-200 bg-red-50 hover:bg-red-100 px-3 py-1 rounded-md transition ml-2 shrink-0"
                  type="button"
                >
                  Remove
                </button>
              </li>
            ))}
          </ul>
        )}
      </section>

      {/* Screenshots Section */}
      <section className="space-y-3">
        <h2 className="text-base font-semibold text-black">Screenshots</h2>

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
          className="w-full border-2 border-dashed border-gray-300 rounded-lg py-8 flex flex-col items-center gap-2 hover:border-blue-500 hover:bg-blue-50 transition"
        >
          <span className="text-3xl">🖼️</span>
          <span className="font-medium text-black">
            Click to upload Screenshots
          </span>
          <span className="text-sm text-gray-500">
            Multiple images supported
          </span>
        </button>

        {screenshotFiles.length > 0 && (
          <ul className="space-y-1 mt-2">
            {screenshotFiles.map((file, index) => (
              <li
                key={index}
                className="flex justify-between items-center text-sm border border-gray-200 rounded-md px-3 py-2 bg-gray-50"
              >
                <span className="text-black truncate">🖼️ {file.name}</span>
                <button
                  onClick={() => handleRemoveScreenshot(index)}
                  className="text-xs font-medium text-red-600 border border-red-200 bg-red-50 hover:bg-red-100 px-3 py-1 rounded-md transition ml-2 shrink-0"
                  type="button"
                >
                  Remove
                </button>
              </li>
            ))}
          </ul>
        )}
      </section>

      <button
        onClick={handleSubmit}
        disabled={submitting}
        type="button"
        className="w-full bg-blue-600 hover:bg-blue-700 active:bg-blue-800 text-white px-6 py-4 rounded-lg font-semibold text-base flex items-center justify-center gap-2 transition disabled:opacity-50 disabled:cursor-not-allowed shadow-sm"
      >
        {submitting ? (
          <>
            <span className="h-4 w-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
            Submitting...
          </>
        ) : (
          <>
            <span></span>
            Submit Batch
          </>
        )}
      </button>
    </div>
  );
}