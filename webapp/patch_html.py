import os
import re

html_files = [f for f in os.listdir('.') if f.endswith('.html')]

hamburger_html = """
        <button class="nav-hamburger" id="nav-hamburger" aria-label="Toggle Menu">
            <span></span>
            <span></span>
            <span></span>
        </button>
    </nav>
"""

drawer_html = """
    <!-- Mobile Navigation Drawer -->
    <div class="nav-drawer-backdrop" id="nav-backdrop"></div>
    <div class="nav-drawer" id="nav-drawer">
        <a href="index.html" class="nav-drawer-link">Map</a>
        <a href="resistance.html" class="nav-drawer-link">Resistance</a>
        <a href="doseresponse.html" class="nav-drawer-link">Dose-Response</a>
        <a href="biofilm.html" class="nav-drawer-link">Biofilm</a>
        <a href="network.html" class="nav-drawer-link">Network</a>
        <a href="insilico.html" class="nav-drawer-link">In Silico</a>
        <a href="submit.html" class="nav-drawer-link">Contribute</a>
    </div>
"""

for file in html_files:
    with open(file, 'r', encoding='utf-8') as f:
        content = f.read()

    if 'nav-hamburger' not in content:
        # Replace the closing </nav> with the hamburger button + </nav> + drawer
        content = content.replace('    </nav>', hamburger_html + drawer_html)
        
        with open(file, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"Patched {file}")
    else:
        print(f"Skipped {file} (already patched)")
