import os
from extractor import extract_source
from generator import generate_final_content

def main():
    url = "https://www.westmountmag.ca/blog/2026/07/16/country-home/"
    print(f"Extracting text from {url}...")
    try:
        text = extract_source("url", url)
    except Exception as e:
        print(f"Failed to extract: {e}")
        return
        
    print("Generating blog content...")
    try:
        html = generate_final_content(text, content_type="blog")
    except Exception as e:
        print(f"Failed to generate: {e}")
        return
        
    output_path = os.path.join(os.path.dirname(__file__), "..", "Output", "test_country_home_blog.html")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html)
        
    print(f"Success! Saved to {output_path}")

if __name__ == "__main__":
    main()
