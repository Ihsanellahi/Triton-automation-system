import os
import json
import time
from typing import List, Optional
from fastapi import FastAPI, Depends, HTTPException, UploadFile, File, Form, BackgroundTasks
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy.orm import joinedload
from database import engine, Base, get_db, SessionLocal
import models
import schemas
from pypdf import PdfWriter, PdfReader
from PIL import Image
import io

from extractor import extract_source
from generator import generate_final_content, render_html
import ghl_client

Base.metadata.create_all(bind=engine)

# Lightweight migration: create_all only creates missing tables, not new columns
# on an existing one. errorMessage was added after the batch table already existed
# in dev databases, so patch it in if it's missing.
for _migration_sql in [
    "ALTER TABLE batch ADD COLUMN errorMessage TEXT",
    "ALTER TABLE batch ADD COLUMN eblastContentJson TEXT",
    "ALTER TABLE batch ADD COLUMN articleUrl TEXT",
]:
    try:
        with engine.connect() as conn:
            conn.exec_driver_sql(_migration_sql)
            conn.commit()
    except Exception:
        pass  # column already exists

app = FastAPI()

# Allow the deployed frontend origin(s) to call this API directly, in addition
# to being reached via the Next.js rewrite proxy. Comma-separated in env.
_allowed_origins = os.environ.get("ALLOWED_ORIGINS", "*")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if _allowed_origins == "*" else [o.strip() for o in _allowed_origins.split(",")],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

# Overridable via env vars so production deploys can point these at a
# persistent volume instead of the local repo layout.
OUTPUT_DIR = os.environ.get("OUTPUT_DIR", os.path.join(project_root, "Output"))
os.makedirs(OUTPUT_DIR, exist_ok=True)
app.mount("/outputs", StaticFiles(directory=OUTPUT_DIR), name="outputs")

FRONTEND_UPLOADS_DIR = os.environ.get(
    "UPLOADS_DIR", os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend", "uploads"))
)
os.makedirs(FRONTEND_UPLOADS_DIR, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=FRONTEND_UPLOADS_DIR), name="uploads")

PDFS_DIR = os.path.join(FRONTEND_UPLOADS_DIR, "pdfs")
SCREENSHOTS_DIR = os.path.join(FRONTEND_UPLOADS_DIR, "screenshots")
MERGED_DIR = os.path.join(FRONTEND_UPLOADS_DIR, "merged")

os.makedirs(PDFS_DIR, exist_ok=True)
os.makedirs(SCREENSHOTS_DIR, exist_ok=True)
os.makedirs(MERGED_DIR, exist_ok=True)


@app.get("/api/batches/list")
def get_batches(db: Session = Depends(get_db)):
    batches = db.query(models.Batch).order_by(models.Batch.createdAt.desc()).all()
    # Eager load items and sort them
    for batch in batches:
        batch.items = db.query(models.BatchItem).filter(models.BatchItem.batchId == batch.id).order_by(models.BatchItem.order.asc()).all()
    
    # Serialize to dicts using Pydantic
    try:
        batch_dicts = [schemas.Batch.model_validate(b).model_dump(mode='json') for b in batches] # Pydantic V2
    except AttributeError:
        batch_dicts = [schemas.Batch.from_orm(b).dict() for b in batches] # Pydantic V1

    return {"batches": batch_dicts}


@app.get("/api/batches/{batch_id}")
def get_batch(batch_id: int, db: Session = Depends(get_db)):
    batch = db.query(models.Batch).filter(models.Batch.id == batch_id).first()
    if not batch:
        raise HTTPException(status_code=404, detail="Batch not found")
        
    batch.items = db.query(models.BatchItem).filter(models.BatchItem.batchId == batch.id).order_by(models.BatchItem.order.asc()).all()
    
    try:
        batch_dict = schemas.Batch.model_validate(batch).model_dump(mode='json')
    except AttributeError:
        batch_dict = schemas.Batch.from_orm(batch).dict()

    return {"batch": batch_dict}


@app.post("/api/batches", status_code=201)
async def create_batch(
    urls: Optional[str] = Form(None),
    pdfs: List[UploadFile] = File([]),
    screenshots: List[UploadFile] = File([]),
    notes: Optional[str] = Form(None),
    contentType: str = Form("eblast"),
    db: Session = Depends(get_db)
):
    url_list = json.loads(urls) if urls else []
    
    if len(url_list) == 0 and len(pdfs) == 0 and len(screenshots) == 0 and not notes:
        raise HTTPException(status_code=400, detail="At least one URL, PDF, screenshot, or note is required.")

    batch = models.Batch(status="collecting", contentType=contentType)
    db.add(batch)
    db.commit()
    db.refresh(batch)

    order = 0

    for url in url_list:
        item = models.BatchItem(batchId=batch.id, type="url", value=url, order=order)
        db.add(item)
        order += 1

    for pdf in pdfs:
        if pdf.filename:
            file_content = await pdf.read()
            filename = f"{batch.id}_{int(time.time() * 1000)}_{pdf.filename}"
            filepath = os.path.join(PDFS_DIR, filename)
            with open(filepath, "wb") as f:
                f.write(file_content)
            
            item = models.BatchItem(batchId=batch.id, type="pdf", value=f"uploads/pdfs/{filename}", order=order)
            db.add(item)
            order += 1

    for screenshot in screenshots:
        if screenshot.filename:
            file_content = await screenshot.read()
            filename = f"{batch.id}_{int(time.time() * 1000)}_{screenshot.filename}"
            filepath = os.path.join(SCREENSHOTS_DIR, filename)
            with open(filepath, "wb") as f:
                f.write(file_content)
            
            item = models.BatchItem(batchId=batch.id, type="screenshot", value=f"uploads/screenshots/{filename}", order=order)
            db.add(item)
            order += 1

    if notes:
        item = models.BatchItem(batchId=batch.id, type="notes", value=notes, order=order)
        db.add(item)
        order += 1

    batch.status = "uploaded"
    db.commit()
    db.refresh(batch)
    
    # Reload with items
    batch.items = db.query(models.BatchItem).filter(models.BatchItem.batchId == batch.id).order_by(models.BatchItem.order.asc()).all()

    try:
        batch_dict = schemas.Batch.model_validate(batch).model_dump(mode='json')
    except AttributeError:
        batch_dict = schemas.Batch.from_orm(batch).dict()

    return {"success": True, "batch": batch_dict}


@app.patch("/api/items/{item_id}")
def update_item(item_id: int, body: schemas.BatchItemBase, db: Session = Depends(get_db)):
    item = db.query(models.BatchItem).filter(models.BatchItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    
    item.value = body.value
    db.commit()
    db.refresh(item)
    try:
        item_dict = schemas.BatchItem.model_validate(item).model_dump(mode='json')
    except AttributeError:
        item_dict = schemas.BatchItem.from_orm(item).dict()
    return {"item": item_dict}


@app.delete("/api/items/{item_id}")
def delete_item(item_id: int, db: Session = Depends(get_db)):
    item = db.query(models.BatchItem).filter(models.BatchItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    
    db.delete(item)
    db.commit()
    return {"success": True}


def process_batch_background(batch_id: int):
    db = SessionLocal()
    try:
        batch = db.query(models.Batch).filter(models.Batch.id == batch_id).first()
        if not batch:
            return
            
        items = db.query(models.BatchItem).filter(models.BatchItem.batchId == batch_id).all()
        
        # 1. Extraction Phase
        batch.progress = 10
        db.commit()
        extracted_texts = []
        for item in items:
            item.status = "processing"
            db.commit()
            
            val = item.value
            if item.type in ["pdf", "screenshot"]:
                # Map frontend path "uploads/..." to actual absolute path
                rel_path = val.replace("uploads/", "", 1).replace("uploads\\", "", 1)
                val = os.path.join(FRONTEND_UPLOADS_DIR, rel_path)
                
            text = extract_source(item.type, val)
            item.extractedText = text
            item.status = "completed"
            db.commit()
            extracted_texts.append(text)
            
        # 2. Generation Phase
        batch.status = "generating"
        batch.progress = 30
        db.commit()
        
        combined_text = "\n\n=== NEXT SOURCE ===\n\n".join(extracted_texts)

        print(f"[*] Generating Eblast...")
        batch.generatedNewsletter, eblast_json_data = generate_final_content(
            combined_text, content_type="eblast", article_url=batch.articleUrl, return_metadata=True
        )
        batch.eblastContentJson = json.dumps(eblast_json_data) if eblast_json_data else None
        batch.progress = 50
        db.commit()
        
        print(f"[*] Generating Blog...")
        batch.generatedWebsiteCopy, blog_json_data = generate_final_content(combined_text, content_type="blog", return_metadata=True)
        batch.progress = 70
        db.commit()
        
        print(f"[*] Generating Social...")
        batch.generatedSocialMedia, social_json = generate_final_content(combined_text, content_type="social", return_metadata=True)
        batch.progress = 90
        db.commit()
        
        # 3. Save files to Output folder and generate PNGs
        try:
            output_dir = os.path.join(OUTPUT_DIR, str(batch_id))
            os.makedirs(output_dir, exist_ok=True)

            print(f"[*] Saving HTML outputs to {output_dir}")
            with open(os.path.join(output_dir, "eblast.html"), "w", encoding="utf-8") as f:
                f.write(batch.generatedNewsletter)
            with open(os.path.join(output_dir, "blog.html"), "w", encoding="utf-8") as f:
                f.write(batch.generatedWebsiteCopy)
            with open(os.path.join(output_dir, "captions.json"), "w", encoding="utf-8") as f:
                json.dump({
                    "linkedin": social_json.get("caption_linkedin", ""),
                    "instagram": social_json.get("caption_instagram", ""),
                    "hashtags": social_json.get("hashtags", "")
                }, f)
            with open(os.path.join(output_dir, "fact_ledger.json"), "w", encoding="utf-8") as f:
                json.dump(blog_json_data.get("fact_ledger", []) if blog_json_data else [], f, indent=2)
                
                
            print(f"[*] Generating Social Media PNGs via Playwright...")
            from playwright.sync_api import sync_playwright
            with sync_playwright() as p:
                browser = p.chromium.launch()
                page = browser.new_page(viewport={"width": 1200, "height": 1500})
                page.set_content(batch.generatedSocialMedia, wait_until="networkidle")
                page.evaluate("document.fonts.ready")

                slides = page.locator('.slide')
                count = slides.count()
                print(f"[*] Found {count} social slides to render.")
                for i in range(count):
                    slides.nth(i).screenshot(path=os.path.join(output_dir, f"slide_{i+1}.png"))

                browser.close()
            print(f"[+] Successfully saved {count} PNGs to Output directory.")
        except Exception as save_err:
            print(f"[!] Error saving outputs: {repr(save_err)}")
        
        # 4. Save and complete
        batch.progress = 100
        batch.status = "completed"
        db.commit()
        
    except Exception as e:
        print(f"Background processing error: {e}")
        batch = db.query(models.Batch).filter(models.Batch.id == batch_id).first()
        if batch:
            batch.status = "failed"
            batch.errorMessage = str(e)
            db.commit()
    finally:
        db.close()


@app.post("/api/generate", status_code=201)
def generate_job(request: schemas.GenerateRequest, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    item_ids = request.itemIds
    if not item_ids:
        raise HTTPException(status_code=400, detail="No items selected.")

    # We just need to find the batch and set its status to processing
    first_item = db.query(models.BatchItem).filter(models.BatchItem.id == item_ids[0]).first()
    if not first_item:
        raise HTTPException(status_code=404, detail="BatchItem not found")

    batch = db.query(models.Batch).filter(models.Batch.id == first_item.batchId).first()
    if batch:
        batch.status = "processing"
        
        # Mark items as processing (will be updated again by background task)
        items = db.query(models.BatchItem).filter(models.BatchItem.batchId == batch.id).all()
        for i in items:
            i.status = "processing"
            
        db.commit()
        db.refresh(batch)

        # Trigger the background pipeline!
        background_tasks.add_task(process_batch_background, batch.id)

        try:
            batch_dict = schemas.Batch.model_validate(batch).model_dump(mode='json')
        except AttributeError:
            batch_dict = schemas.Batch.from_orm(batch).dict()
        
        return {"success": True, "batch": batch_dict}
    
    raise HTTPException(status_code=404, detail="Batch not found")

@app.patch("/api/batches/{batch_id}/article-url")
def update_article_url(batch_id: int, body: schemas.ArticleUrlUpdate, db: Session = Depends(get_db)):
    """Updates the batch's live published-blog URL and re-renders the eblast's
    'Read the Full Article' CTA from the already-generated eblast content -
    without re-invoking the model, since the URL is a manually-pasted link
    (the blog goes out as a GHL draft first and someone has to publish it and
    hand back the live link), not something the AI generates."""
    batch = db.query(models.Batch).filter(models.Batch.id == batch_id).first()
    if not batch:
        raise HTTPException(status_code=404, detail="Batch not found")

    batch.articleUrl = body.articleUrl

    if batch.eblastContentJson:
        eblast_json_data = json.loads(batch.eblastContentJson)
        batch.generatedNewsletter = render_html(eblast_json_data, content_type="eblast", article_url=batch.articleUrl)

        try:
            output_dir = os.path.join(OUTPUT_DIR, str(batch_id))
            os.makedirs(output_dir, exist_ok=True)
            with open(os.path.join(output_dir, "eblast.html"), "w", encoding="utf-8") as f:
                f.write(batch.generatedNewsletter)
        except Exception as save_err:
            print(f"[!] Error re-saving eblast output: {save_err}")

    db.commit()
    db.refresh(batch)

    try:
        batch_dict = schemas.Batch.model_validate(batch).model_dump(mode='json')
    except AttributeError:
        batch_dict = schemas.Batch.from_orm(batch).dict()
    return {"success": True, "batch": batch_dict}


@app.post("/api/batches/{batch_id}/publish")
async def publish_batch(batch_id: int, db: Session = Depends(get_db)):
    batch = db.query(models.Batch).filter(models.Batch.id == batch_id).first()
    if not batch:
        raise HTTPException(status_code=404, detail="Batch not found")
        
    if batch.status != "completed":
        raise HTTPException(status_code=400, detail="Batch is not completed yet.")
        
    import asyncio
    await asyncio.sleep(2)  # Simulate network request to GHL / LinkedIn / Instagram
    
    # Placeholder logic
    print(f"[*] Publishing Batch #{batch_id} to GHL (E-blast & Blog) and Socials (LinkedIn & Instagram)...")
    
    return {
        "success": True,
        "message": "Campaign successfully published to GHL, LinkedIn, and Instagram!"
    }


@app.post("/api/batches/{batch_id}/publish/blog")
def publish_blog_to_ghl(batch_id: int, db: Session = Depends(get_db)):
    """Sends this batch's generated blog report to the configured GHL Blog as a
    DRAFT post (never auto-published). First phase of the real GHL integration -
    eblast/social follow separately."""
    batch = db.query(models.Batch).filter(models.Batch.id == batch_id).first()
    if not batch:
        raise HTTPException(status_code=404, detail="Batch not found")

    if not batch.generatedWebsiteCopy:
        raise HTTPException(status_code=400, detail="This batch has no generated blog content yet.")

    try:
        post = ghl_client.create_blog_draft(batch.generatedWebsiteCopy)
    except ghl_client.GHLError as e:
        raise HTTPException(status_code=502, detail=str(e))

    return {
        "success": True,
        "post": {
            "id": post.get("_id"),
            "title": post.get("title"),
            "status": post.get("status"),
            "urlSlug": post.get("urlSlug"),
        },
    }
