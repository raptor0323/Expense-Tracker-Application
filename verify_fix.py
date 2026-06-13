
import os
path = r"c:\BNB\project\expense_project_download\expence\expenses\templates\expenses\reports\transfer_history_report.html"
if os.path.exists(path):
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()
        if "y==selected_year" in content:
            print("BROKEN: y==selected_year found")
        elif "y == selected_year" in content:
            print("FIXED: y == selected_year found")
        else:
            print("UNKNOWN: neither found")
else:
    print("File not found")
