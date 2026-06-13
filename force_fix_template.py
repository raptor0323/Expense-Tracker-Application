
import os


file_path = r"c:\BNB\project\expense_project_download\expence\expenses\templates\expenses\report.html"

try:
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Check if the error is present
    bad_syntax_1 = "{% if selected_month==m %}"
    good_syntax_1 = "{% if selected_month == m %}"
    
    bad_syntax_2 = "{% if selected_year==y %}"
    good_syntax_2 = "{% if selected_year == y %}"
    
    modified = False
    
    if bad_syntax_1 in content:
        print("Found bad syntax 1. Fixing...")
        content = content.replace(bad_syntax_1, good_syntax_1)
        modified = True
        
    if bad_syntax_2 in content:
        print("Found bad syntax 2. Fixing...")
        content = content.replace(bad_syntax_2, good_syntax_2)
        modified = True

    if modified:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print("File updated.")
    else:
        print("File already has correct syntax (or couldn't find exact string).")

    # Verify again
    with open(file_path, 'r', encoding='utf-8') as f:
        final_content = f.read()
    
    if good_syntax_1 in final_content and good_syntax_2 in final_content:
        print("VERIFICATION SUCCESS: Syntax is correct.")
    else:
        print("VERIFICATION FAILED: Syntax might still be wrong.")

except Exception as e:
    print(f"Error: {e}")

