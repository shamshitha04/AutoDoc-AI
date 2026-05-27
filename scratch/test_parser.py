import os
from parser import parse_files

file_path = "test_app.py"
with open(file_path, "rb") as f:
    content = f.read()

routes = parse_files([(file_path, content)])
print(f"Found {len(routes)} routes.")
for r in routes:
    print(f"- {r['http_method']} {r['path']} ({r['handler_name']})")
