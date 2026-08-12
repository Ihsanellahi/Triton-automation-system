# Source Text Extraction Context & Strategy

This document outlines the architecture and strategy for extracting raw text and data from user-uploaded sources (Manual Notes, PDFs, URLs, and Screenshots) before feeding them to the OpenAI API for content generation.

## Overall Workflow
1. When `/api/generate` is triggered, the batch status updates to `processing`.
2. A background worker loops through every item in the batch.
3. Specific extraction logic (detailed below) is applied based on the `type` of the item.
4. The extracted markdown/text is saved into the `extractedText` column of the `BatchItem` table.
5. All extracted texts are aggregated and sent to OpenAI to generate the final Real Estate website and newsletter copy. The `web_search` tool is enabled during this final generation step so the model can perform live internet research if requested.

---

## 1. Manual Notes
*   **Strategy**: Direct Pass-through
*   **Implementation**: The user's notes are natively stored as text in the database (`BatchItem.value`). We simply copy this string into the `extractedText` column. 

## 2. PDF Documents
*   **Strategy**: PyMuPDF + OpenAI GPT-4o-mini Vision
*   **Implementation**: 
    *   Standard PDF parsers (like `pypdf`) fail to read tables, graphs, and complex layouts which are critical in real estate market reports.
    *   We use the `PyMuPDF` (`fitz`) library to convert every page of the uploaded PDF into a high-resolution image.
    *   We pass these page images directly to the **OpenAI GPT-4o-mini Vision API**.
    *   GPT-4o-mini natively reads the charts, perfectly transcribes the data in tables, and extracts all text effortlessly into structured Markdown.

## 3. Source URLs
*   **Strategy**: Jina Reader API
*   **Implementation**:
    *   OpenAI's raw API lacks a native "read this specific URL" extraction function (the `web_search` tool is for dynamic search queries, not deterministic scraping of a single page).
    *   We use the free **Jina Reader API** (`r.jina.ai`).
    *   By prepending `https://r.jina.ai/` to the user's provided URL, Jina's servers strip out ads, popups, and navigation elements, instantly returning the core article as clean, LLM-ready Markdown text.

## 4. Screenshots & Images
*   **Strategy**: OpenAI GPT-4o-mini Vision
*   **Implementation**: 
    *   Similar to the PDF strategy, we pass the raw uploaded image directly to the OpenAI GPT-4o-mini Vision API.
    *   We instruct the model to perfectly transcribe and describe any text, data, or charts present in the screenshot.
