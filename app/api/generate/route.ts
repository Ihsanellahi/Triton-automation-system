import { NextRequest, NextResponse } from "next/server";
import { prisma } from "@/lib/prisma";
import { PDFDocument } from "pdf-lib";
import { readFile, writeFile } from "fs/promises";
import path from "path";
import sharp from "sharp";

function getBatchLabel(items: { batchId: number }[]) {
  const uniqueBatchIds = Array.from(new Set(items.map((i) => i.batchId))).sort(
    (a, b) => a - b
  );
  return uniqueBatchIds.join("-");
}

export async function POST(request: NextRequest) {
  try {
    const body = await request.json();
    const itemIds: number[] = body.itemIds;

    if (!itemIds || itemIds.length === 0) {
      return NextResponse.json(
        { error: "No items selected." },
        { status: 400 }
      );
    }

    const selectedItems = await prisma.batchItem.findMany({
      where: { id: { in: itemIds } },
    });

    const pdfItems = selectedItems.filter((i) => i.type === "pdf");
    const screenshotItems = selectedItems.filter((i) => i.type === "screenshot");

    const job = await prisma.generationJob.create({
      data: { status: "pending" },
    });

    for (const itemId of itemIds) {
      await prisma.generationJobItem.create({
        data: { jobId: job.id, itemId: itemId },
      });
    }

    await prisma.batchItem.updateMany({
      where: { id: { in: itemIds } },
      data: { status: "processing" },
    });

    // ---------- PDF Merge ----------
    let mergedPdfPath: string | null = null;

    if (pdfItems.length > 0) {
      const mergedPdf = await PDFDocument.create();

      for (const item of pdfItems) {
        const fullPath = path.join(process.cwd(), item.value);
        const existingPdfBytes = await readFile(fullPath);
        const existingPdf = await PDFDocument.load(existingPdfBytes);
        const copiedPages = await mergedPdf.copyPages(
          existingPdf,
          existingPdf.getPageIndices()
        );
        copiedPages.forEach((page) => mergedPdf.addPage(page));
      }

      const mergedPdfBytes = await mergedPdf.save();
      const batchLabel = getBatchLabel(pdfItems);
      const fileName = `batch_${batchLabel}_pdf_merged.pdf`;
      const filePath = path.join(process.cwd(), "uploads", "merged", fileName);
      await writeFile(filePath, mergedPdfBytes);
      mergedPdfPath = `uploads/merged/${fileName}`;
    }

    // ---------- Screenshot Merge (images ko as-is PDF pages mein daalna) ----------
    let mergedScreenshotPath: string | null = null;

    if (screenshotItems.length > 0) {
      const mergedImagesPdf = await PDFDocument.create();

      for (const item of screenshotItems) {
        const fullPath = path.join(process.cwd(), item.value);

        // sharp se image ko PNG mein normalize karo (chahe original jpg/png/webp kuch bhi ho)
        const pngBuffer = await sharp(fullPath).png().toBuffer();
        const metadata = await sharp(pngBuffer).metadata();

        const imgWidth = metadata.width ?? 800;
        const imgHeight = metadata.height ?? 600;

        const pngImage = await mergedImagesPdf.embedPng(pngBuffer);

        const page = mergedImagesPdf.addPage([imgWidth, imgHeight]);
        page.drawImage(pngImage, {
          x: 0,
          y: 0,
          width: imgWidth,
          height: imgHeight,
        });
      }

      const mergedImagesPdfBytes = await mergedImagesPdf.save();
      const batchLabel = getBatchLabel(screenshotItems);
      const fileName = `batch_${batchLabel}_ss_merged.pdf`;
      const filePath = path.join(process.cwd(), "uploads", "merged", fileName);
      await writeFile(filePath, mergedImagesPdfBytes);
      mergedScreenshotPath = `uploads/merged/${fileName}`;
    }

    const updatedJob = await prisma.generationJob.update({
      where: { id: job.id },
      data: {
        mergedPdfPath: mergedPdfPath,
        mergedScreenshotPath: mergedScreenshotPath,
      },
    });

    return NextResponse.json(
      { success: true, job: updatedJob },
      { status: 201 }
    );
  } catch (error) {
    console.error("Error creating generation job:", error);
    return NextResponse.json(
      { error: "Failed to start generation." },
      { status: 500 }
    );
  }
}