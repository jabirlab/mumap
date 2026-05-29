import os

webapp_dir = os.path.join(os.getcwd(), 'webapp')
html_files = [f for f in os.listdir(webapp_dir) if f.endswith('.html')]

# 1. Patch HTML files to add <meta name="color-scheme" content="dark">
for filename in html_files:
    filepath = os.path.join(webapp_dir, filename)
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    if 'name="color-scheme"' not in content:
        # Insert right after <meta charset="UTF-8">
        patched = content.replace(
            '<meta charset="UTF-8">',
            '<meta charset="UTF-8">\n    <meta name="color-scheme" content="dark">'
        )
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(patched)
        print(f"Patched HTML: {filename}")
    else:
        print(f"Skipped HTML: {filename} (already has color-scheme meta)")

# 2. Patch style.css to add color-scheme: dark; to :root
css_path = os.path.join(webapp_dir, 'style.css')
with open(css_path, 'r', encoding='utf-8') as f:
    css_content = f.read()

if 'color-scheme: dark;' not in css_content:
    patched_css = css_content.replace(
        ':root {',
        ':root {\n    color-scheme: dark;'
    )
    with open(css_path, 'w', encoding='utf-8') as f:
        f.write(patched_css)
    print("Patched style.css")
else:
    print("Skipped style.css (already has color-scheme)")
