import re
import subprocess
import tempfile
import os
import sys
import html
from markdown import markdown  # pip install markdown

def run_cpp(code):
    """Compile and run a C++ snippet, return its stdout as HTML <pre> block."""
    with tempfile.TemporaryDirectory() as tmpdir:
        cpp_path = os.path.join(tmpdir, "snippet.cpp")
        exe_path = os.path.join(tmpdir, "snippet.out")
        with open(cpp_path, "w") as f:
            f.write(code)

        compile_cmd = ["g++", cpp_path, "-std=c++17", "-O2", "-o", exe_path]
        result = subprocess.run(compile_cmd, capture_output=True, text=True)

        if result.returncode != 0:
            return f"<pre style='color:red;'><b>Compilation error:</b>\n{html.escape(result.stderr)}</pre>"

        run = subprocess.run([exe_path], capture_output=True, text=True)
        if run.returncode != 0:
            return f"<pre style='color:red;'><b>Runtime error:</b>\n{html.escape(run.stderr)}</pre>"

        return f"<pre>{html.escape(run.stdout.strip())}</pre>"

def process_cppmd_to_html(path_in, path_out):
    with open(path_in, "r") as f:
        text = f.read()

    # Match C++ code blocks fenced with ```cpp ... ```
    pattern = re.compile(r"```cpp(.*?)```", re.DOTALL)

    def replace_block(match):
        code = match.group(1).strip()
        print("Running code block...")
        output = run_cpp(code)
        escaped_code = html.escape(code)
        return f"```cpp\n{code}\n```\n\n**Output:**\n\n{output}"

    # Replace all C++ blocks with executed output (still Markdown-formatted)
    rendered_md = pattern.sub(replace_block, text)

    # Convert Markdown to HTML
    rendered_html_body = markdown(rendered_md, extensions=["fenced_code", "codehilite"])

    # Wrap in template
    html_template = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>{os.path.basename(path_in)}</title>
<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/styles/github.min.css">
<script src="https://cdnjs.cloudflare.com/ajax/libs/highlight.js/11.9.0/highlight.min.js"></script>
<script>hljs.highlightAll();</script>
<style>
body {{
  font-family: 'Consolas', 'Courier New', monospace;
  margin: 40px;
  background-color: #fdfdfd;
  color: #222;
  line-height: 1.5;
}}
pre {{
  background: #f4f4f4;
  padding: 10px;
  border-radius: 6px;
  overflow-x: auto;
}}
h1, h2, h3 {{
  font-family: 'Segoe UI', sans-serif;
}}
</style>
</head>
<body>
{rendered_html_body}
</body>
</html>"""

    with open(path_out, "w") as f:
        f.write(html_template)

    print(f"\n✅ HTML render complete -> {path_out}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python cppmd_html.py example.cppmd")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = os.path.splitext(input_file)[0] + ".html"
    process_cppmd_to_html(input_file, output_file)
