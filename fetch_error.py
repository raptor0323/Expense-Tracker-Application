
import urllib.request
import urllib.error

url = "http://127.0.0.1:8000/reports/profit/"
try:
    with urllib.request.urlopen(url) as response:
        print(f"Status: {response.status}")
        print(response.read().decode('utf-8')[:500]) # First 500 chars usually OK
except urllib.error.HTTPError as e:
    print(f"HTTP Error: {e.code}")
    content = e.read().decode('utf-8')
    # Print lines containing "Exception" or "Error" or "Traceback"
    print("\n--- TRACEBACK EXTRACT ---")
    for line in content.splitlines():
        if "Exception" in line or "Error" in line or "line" in line:
             print(line.strip())
    # Save full content for analysis
    with open("error_page.html", "w", encoding='utf-8') as f:
        f.write(content)
except Exception as e:
    print(f"Other Error: {e}")
