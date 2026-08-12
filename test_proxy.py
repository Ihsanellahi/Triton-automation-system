import requests

try:
    res = requests.post("http://127.0.0.1:3000/api/batches", data={"urls": '["https://example.com"]', "contentType": "eblast"})
    print("Status:", res.status_code)
    print("Response:", res.text)
except Exception as e:
    print("Error:", e)
