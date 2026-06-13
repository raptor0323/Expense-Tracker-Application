
import os
import django
from django.conf import settings
from django.template import engines
from django.template.loader import get_template

def validate_templates():
    # Setup Django
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'expence_manage_system.settings')
    django.setup()

    base_dir = r"c:\BNB\project\expense_project_download\expence"
    template_errors = []

    print("Scanning for templates...")
    for root, dirs, files in os.walk(base_dir):
        for file in files:
            if file.endswith(".html"):
                full_path = os.path.join(root, file)
                rel_path = os.path.relpath(full_path, base_dir)
                
                # Construct template name as Django expects it (relative to templates dir)
                # But here we can just try to load the file content and compile it directly
                # to catch syntax errors regardless of path resolution
                
                try:
                    with open(full_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    # Try to compile the string
                    engines['django'].from_string(content)
                    # print(f"✔ {rel_path} - OK")
                except Exception as e:
                    print(f"❌ ERROR in FILE: {file}")
                    print(f"   DETAILS: {e}")
                    template_errors.append((rel_path, str(e)))

    with open('template_errors.log', 'w', encoding='utf-8') as log_file:
        if not template_errors:
            print("\n🎉 All templates passed syntax check!")
            log_file.write("All templates passed syntax check!\n")
        else:
            print(f"\nFound {len(template_errors)} errors. See template_errors.log")
            log_file.write(f"Found {len(template_errors)} errors:\n")
            for path, error in template_errors:
                log_file.write(f"- {path}\n  ERROR: {error}\n\n")

if __name__ == "__main__":
    validate_templates()
