import sys
import os
from bs4 import BeautifulSoup

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from generator import generate_final_content

def main():
    content_path = r"C:\Users\lenovo\.gemini\antigravity-ide\brain\e7f231cf-84a6-4bf0-be70-880577be6322\.system_generated\steps\3137\content.md"
    with open(content_path, "r", encoding="utf-8") as f:
        content = f.read()
    
    # Simple strip to just get text
    soup = BeautifulSoup(content, "html.parser")
    text_content = soup.get_text(separator="\n", strip=True)

    print("Generating blog post... this might take a minute.")
    result = generate_final_content(text_content, "blog")
    
    # Save to the root output dir
    out_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "blog-post.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(result)
        
    print(f"Successfully saved to {out_path}")

if __name__ == "__main__":
    main()
