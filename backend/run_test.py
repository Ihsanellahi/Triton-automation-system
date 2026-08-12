from generator import generate_final_content

source_text = """
The Westmount real estate market is seeing unprecedented changes as interest rates climb. 
Household debt has reached a new peak, and buyers are retreating. 
Sellers must now prepare for longer listing times. 
Condo developers are facing tight margins and should look toward multi-family assets.
"""

result = generate_final_content(source_text, "blog")
with open("test_country_home_blog.html", "w", encoding="utf-8") as f:
    f.write(result)
print("Saved to test_country_home_blog.html")
