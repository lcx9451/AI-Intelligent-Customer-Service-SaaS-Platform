"""Batch script to migrate all files to use centralized logger."""

import os
import re

BACKEND_APP_DIR = os.path.join(os.path.dirname(__file__), "..", "app")

SKIP_FILES = {"logging.py", "migrate_logger.py"}

count = 0
updated_files = []

for root, dirs, files in os.walk(BACKEND_APP_DIR):
    for filename in files:
        if filename in SKIP_FILES or not filename.endswith('.py'):
            continue
        
        filepath = os.path.join(root, filename)
        with open(filepath, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        new_lines = []
        found_import = False
        found_logger = False
        import_replaced = False
        
        i = 0
        while i < len(lines):
            line = lines[i]
            stripped = line.strip()
            
            # Match "import logging" line
            if stripped == "import logging" and not found_import:
                found_import = True
                i += 1
                continue
            
            # Match "logger = logging.getLogger(__name__)" line
            if "logger = logging.getLogger(__name__)" in stripped and not found_logger:
                found_logger = True
                # Insert the new import before this line
                if not import_replaced:
                    new_lines.append("from app.core.logging import get_logger\n")
                    new_lines.append("logger = get_logger()\n")
                    import_replaced = True
                i += 1
                continue
            
            new_lines.append(line)
            i += 1
        
        if found_logger:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.writelines(new_lines)
            rel_path = os.path.relpath(filepath, os.path.dirname(BACKEND_APP_DIR))
            updated_files.append(rel_path)
            count += 1

for f in sorted(updated_files):
    print(f"  ✅ {f}")

print(f"\n✅ Updated {count} files to use centralized logger.")
