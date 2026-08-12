import sys
import docx

doc = docx.Document(sys.argv[1])
with open("docx_output.txt", "w", encoding="utf-8") as f:
    for p in doc.paragraphs:
        f.write(p.text + "\n")
