import os
import requests
import fitz  # PyMuPDF
from openai import OpenAI
import base64
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))


class ExtractionError(Exception):
    """Raised when a source (URL/PDF/screenshot) cannot be extracted. Must
    propagate to the caller rather than being swallowed into a bracketed
    error string - otherwise that error string gets treated as real article
    content and fed straight into the AI generators, which will dutifully
    write a whole report analyzing the error message instead of failing loudly."""


def extract_url_with_jina(url: str) -> str:
    """Uses Jina Reader API to perfectly extract markdown from a URL."""
    try:
        print(f"[*] Extracting URL via Jina: {url}")
        jina_url = f"https://r.jina.ai/{url}"
        response = requests.get(jina_url, timeout=30)
        response.raise_for_status()
        return response.text
    except Exception as e:
        print(f"Error extracting URL {url}: {str(e)}")
        raise ExtractionError(
            f"Could not retrieve the article at this URL: {url}. ({str(e)}) "
            f"Check the link is correct and reachable, or paste the article text directly instead."
        ) from e


def process_image_with_vision(image_bytes: bytes, mime_type: str = "image/jpeg") -> str:
    """Sends an image to OpenAI Vision to extract structured markdown text and data."""
    base64_image = base64.b64encode(image_bytes).decode('utf-8')
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini", # Fast, extremely cheap vision model
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": "Extract all text, data, and charts from this image into structured Markdown. If it is a real estate document, ensure numbers and financials are captured perfectly. Do not include any conversational filler. Just the data."
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:{mime_type};base64,{base64_image}"
                            }
                        }
                    ]
                }
            ],
            max_tokens=2500,
        )
        return response.choices[0].message.content
    except Exception as e:
        raise ExtractionError(f"Could not process image with the Vision API: {str(e)}") from e


def extract_pdf_with_pymupdf_and_vision(file_path: str) -> str:
    """Converts a PDF to images using PyMuPDF and sends each page to OpenAI Vision."""
    extracted_text = []
    try:
        print(f"[*] Extracting PDF: {file_path}")
        doc = fitz.open(file_path)

        # Limit to 10 pages max to prevent OpenAI rate limiting
        total_pages = len(doc)
        pages_to_process = min(total_pages, 10)

        if total_pages > 10:
            print(f"    - PDF has {total_pages} pages. Truncating to first 10 pages.")

        for page_num in range(pages_to_process):
            print(f"    - Processing page {page_num + 1}/{pages_to_process}")
            page = doc.load_page(page_num)
            # Render page to a high-resolution pixmap (matrix scale 2 for better OCR)
            pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))

            # Convert directly to JPEG bytes natively in PyMuPDF
            img_bytes = pix.tobytes("jpeg")

            page_text = process_image_with_vision(img_bytes, mime_type="image/jpeg")
            extracted_text.append(f"--- Document Page {page_num + 1} ---\n{page_text}")

        doc.close()
        return "\n\n".join(extracted_text)
    except ExtractionError:
        raise
    except Exception as e:
        print(f"Error extracting PDF {file_path}: {str(e)}")
        raise ExtractionError(f"Could not process the PDF file ({os.path.basename(file_path)}): {str(e)}") from e


def process_screenshot(file_path: str) -> str:
    """Extracts text from a screenshot image file."""
    try:
        print(f"[*] Extracting Screenshot: {file_path}")
        with open(file_path, "rb") as image_file:
            return process_image_with_vision(image_file.read(), mime_type="image/jpeg")
    except ExtractionError:
        raise
    except Exception as e:
        print(f"Error extracting screenshot {file_path}: {str(e)}")
        raise ExtractionError(f"Could not process the screenshot ({os.path.basename(file_path)}): {str(e)}") from e


# Central routing function for the backend worker
def extract_source(item_type: str, item_value: str) -> str:
    """
    Given an item_type (url, pdf, screenshot, manual_notes) and its value,
    returns the extracted Markdown text. Raises ExtractionError on failure -
    this must never be silently swallowed into a placeholder string that
    then gets fed into the AI as if it were real source content.
    """
    if item_type == "notes":
        return item_value
    elif item_type == "url":
        return extract_url_with_jina(item_value)
    elif item_type == "pdf":
        return extract_pdf_with_pymupdf_and_vision(item_value)
    elif item_type == "screenshot":
        return process_screenshot(item_value)
    else:
        raise ExtractionError(f"Unknown source type: {item_type}")
