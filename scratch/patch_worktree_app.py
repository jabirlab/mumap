file_path = r"C:\Users\legen\.gemini\antigravity\worktrees\mumap\mumap-full-stack-build\app.py"

with open(file_path, "r", encoding="utf-8") as f:
    code = f.read()

# Clean up indentation errors from previous search/replace in the worktree file
code = code.replace(
    "                                                fig.update_layout(**DARK, height=380, title=None,",
    "                        fig.update_layout(**DARK, height=380, title=None,"
)

code = code.replace(
    "                        fig.update_layout(**DARK, height=460, xaxis_type=\"log\",",
    "            fig.update_layout(**DARK, height=460, xaxis_type=\"log\","
)

code = code.replace(
    "                        fig.update_layout(**DARK, height=460, title=f\"Spearman r = {sr:.3f}  (p = {sp:.4f})\",",
    "            fig.update_layout(**DARK, height=460, title=f\"Spearman r = {sr:.3f}  (p = {sp:.4f})\","
)

code = code.replace(
    "                        fig2.update_layout(**DARK, height=360,",
    "            fig2.update_layout(**DARK, height=360,"
)

code = code.replace(
    "                                fig2.update_layout(**DARK, height=360, title=\"Interaction Class Summary\",",
    "                fig2.update_layout(**DARK, height=360, title=\"Interaction Class Summary\","
)

# Write back the cleaned file
with open(file_path, "w", encoding="utf-8") as f:
    f.write(code)

print("Worktree app.py Indentation cleanup completed successfully!")
