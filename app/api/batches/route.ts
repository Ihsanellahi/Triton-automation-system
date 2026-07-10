import { NextRequest, NextResponse } from "next/server";
import { prisma } from "@/lib/prisma";
import { writeFile } from "fs/promises";
import path from "path";

export async function POST(request: NextRequest) {
  try {
    const formData = await request.formData();

    const urlsRaw = formData.get("urls") as string | null;
    const urls: string[] = urlsRaw ? JSON.parse(urlsRaw) : [];

    const pdfFiles = formData.getAll("pdfs") as File[];
    const screenshotFiles = formData.getAll("screenshots") as File[];

    if (urls.length === 0 && pdfFiles.length === 0 && screenshotFiles.length === 0) {
      return NextResponse.json(
        { error: "At least one URL, PDF, or screenshot is required." },
        { status: 400 }
      );
    }

    const batch = await prisma.batch.create({
      data: {
        status: "collecting",
      },
    });

    let order = 0;

    for (const url of urls) {
      await prisma.batchItem.create({
        data: {
          batchId: batch.id,
          type: "url",
          value: url,
          order: order++,
        },
      });
    }

    for (const file of pdfFiles) {
      const buffer = Buffer.from(await file.arrayBuffer());
      const fileName = `${batch.id}_${Date.now()}_${file.name}`;
      const filePath = path.join(process.cwd(), "uploads", "pdfs", fileName);

      await writeFile(filePath, buffer);

      await prisma.batchItem.create({
        data: {
          batchId: batch.id,
          type: "pdf",
          value: `uploads/pdfs/${fileName}`,
          order: order++,
        },
      });
    }

    for (const file of screenshotFiles) {
      const buffer = Buffer.from(await file.arrayBuffer());
      const fileName = `${batch.id}_${Date.now()}_${file.name}`;
      const filePath = path.join(process.cwd(), "uploads", "screenshots", fileName);

      await writeFile(filePath, buffer);

      await prisma.batchItem.create({
        data: {
          batchId: batch.id,
          type: "screenshot",
          value: `uploads/screenshots/${fileName}`,
          order: order++,
        },
      });
    }

    const updatedBatch = await prisma.batch.update({
      where: { id: batch.id },
      data: { status: "uploaded" },
    });

    return NextResponse.json({ success: true, batch: updatedBatch }, { status: 201 });
  } catch (error) {
    console.error("Error creating batch:", error);
    return NextResponse.json(
      { error: "Something went wrong while creating the batch." },
      { status: 500 }
    );
  }
}