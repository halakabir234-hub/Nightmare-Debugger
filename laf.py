# ============================================================
# 🔥 Nightmare Debugger — Single File App (Backend + Frontend)
# ============================================================

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import autopep8
import ast
# Removed unused imports to clean up
import re 
import os
from pathlib import Path # Added for safely handling file paths

# Removed unnecessary openai API key line

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

# ============================================================
# 🧠 BACKEND — Code Analyzer + Fixer
# ============================================================

def detect_syntax_error(code: str):
    try:
        ast.parse(code)
        return None
    except SyntaxError as e:
        return f"Syntax error on line {e.lineno}: {e.msg}"

def auto_fix(code: str):

    lines = code.split("\n")
    issues = []
    fixed_lines = []

    for line in lines:
        stripped = line.strip()

        if stripped.startswith("print ") and "(" not in stripped:
            after_print = stripped.replace("print", "", 1).strip()
            corrected = f"print({after_print})"
            fixed_lines.append(corrected)
            issues.append(f"Missing parentheses in call to print. Did you mean: {corrected}")
            continue

        if stripped.startswith("print") and "," in stripped and "(" not in stripped:
            contents = stripped.replace("print", "").replace(",", "").strip()
            corrected = f'print("{contents}")'
            fixed_lines.append(corrected)
            issues.append(f"Missing parentheses in call to print. Did you mean: {corrected}")
            continue

        keywords = ["if ", "for ", "while ", "def ", "class "]
        if any(stripped.startswith(k) for k in keywords) and not stripped.endswith(":"):
            fixed_lines.append(line + ":")
            issues.append("Missing colon ':' at end of statement.")
            continue

        fixed_lines.append(line)

    if not issues:
        issues.append("No major issues detected. Code slightly formatted.")

    fixed_code = "\n".join(fixed_lines)
    return fixed_code, issues

# ============================================================
# 🔊 SPOOKY STORY AUDIO SYSTEM
# ============================================================

# Define the audio files list
AUDIO_FILES = ['1.mp3', '2.mp3', '3.mp3', '4.mp3', '5.mp3']
story_index = 0 # Global counter to track which audio file to play next

# Endpoint to serve the audio files
@app.get("/audio/{filename}")
async def get_audio(filename: str):
    """Securely serves the requested audio file."""
    if filename not in AUDIO_FILES:
        return JSONResponse(status_code=404, content={"message": "Audio file not found."})

    # Resolve the path relative to the current working directory (where app.py is run)
    file_path = Path(filename)
    
    # Check if the file exists and is a file before serving
    if not file_path.exists() or not file_path.is_file():
        return JSONResponse(status_code=500, content={"message": f"Server error: '{filename}' not found on disk."})

    # FileResponse handles streaming the file to the client
    return FileResponse(file_path, media_type="audio/mpeg", filename=filename)


@app.post("/analyze")
async def analyze_code(req: Request):
    global story_index
    data = await req.json()
    code = data.get("code", "")

    if not code.strip():
        return JSONResponse({"error": "No code provided."})

    issues = []

    syntax_issue = detect_syntax_error(code)
    if syntax_issue:
        issues.append(syntax_issue)

    fixed_code, explanation = auto_fix(code)

    # --- AUDIO INTEGRATION ---
    # 1. Determine the audio file name to return (using modulo for wrapping)
    audio_filename = AUDIO_FILES[story_index % len(AUDIO_FILES)]
    
    # 2. Increment the index for the next call
    story_index = (story_index + 1)
    
    # 3. Construct the URL for the frontend to play
    audio_url = f"/audio/{audio_filename}"
    # --- END AUDIO INTEGRATION ---

    return JSONResponse({
        "issues": issues,
        "fixed_code": fixed_code,
        "explanation": explanation,
        "audio_url": audio_url # Pass the audio URL back to the frontend
    })


# ============================================================
# 🎨 FRONTEND — Spooky HTML/JS/CSS
# (Modified to include audio player, copy button, and thematic title)
# ============================================================

html_page = """
<!DOCTYPE html>
<html>
<head>
<title>Nightmare Debugger 🩸</title>

<style>
    @import url('https://fonts.googleapis.com/css2?family=Nosifer&display=swap');

    body {
        background: #0b0b0c url('https://i.imgur.com/QmX3bqH.png') repeat;
        background-size: 500px;
        color: #ff2d4d;
        font-family: Arial, sans-serif;
        padding: 30px;
        text-align: center;
    }

    h1 {
        font-family: 'Nosifer', cursive;
        font-size: 52px;
        color: #ff2d4d;
        text-shadow: 0 0 15px #b3002d;
        margin-bottom: 10px;
    }

    .container {
        width: 80%;
        margin: auto;
        background: rgba(20, 0, 0, 0.75);
        border: 2px solid #b3002d;
        padding: 20px;
        border-radius: 12px;
        box-shadow: 0 0 20px #ff0033;
    }

    textarea {
        width: 90%;
        height: 220px;
        background: #1a0007;
        color: #ffb3c1;
        border: 2px solid #660018;
        padding: 10px;
        font-size: 15px;
        border-radius: 8px;
        outline: none;
    }

    button {
        background: #b3002d;
        color: white;
        padding: 12px 30px;
        border: none;
        margin-top: 15px;
        cursor: pointer;
        font-size: 18px;
        border-radius: 10px;
        text-shadow: 0 0 5px black;
        box-shadow: 0 0 10px #ff0033;
        transition: 0.2s;
    }

    button:hover {
        background: #ff0033;
        box-shadow: 0 0 20px #ff4d6a;
        transform: scale(1.05);
    }

    #output {
        margin-top: 25px;
        white-space: pre-wrap;
        text-align: left;
        color: #ffccd5;
        font-size: 15px;
        background: #26000f;
        padding: 15px;
        border-radius: 10px;
        border: 2px solid #520019;
    }
    
    /* Style for the container holding the fixed code title and copy button */
    .fixed-code-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 5px;
    }

    /* Style for the copy button */
    .copy-btn {
        background: #ff0033;
        padding: 5px 15px;
        margin: 0;
        font-size: 14px;
        box-shadow: none;
        transition: background 0.3s;
    }
    .copy-btn:hover {
        background: #cc0029;
    }
    
    #thematicTitle {
        margin-top: 15px;
        font-weight: bold;
        font-size: 1.1em;
        color: #7aff96; /* A slightly sickly green for contrast */
        text-align: center;
    }

</style>
</head>

<body>

<h1>Nightmare Debugger 🧛‍♂️</h1>
<p>Paste your broken code below… if you dare. 🩸</p>

<div class="container">
    <textarea id="codeInput" placeholder="Paste code here..."></textarea><br>
    <button onclick="exorcise()">EXORCISE CODE ⚰️</button>

    <div id="output"></div>

    <!-- Audio element for playing the spooky story - hidden from the user -->
    <audio id="storyAudio" src="" preload="auto"></audio>
</div>

<script>

function copyCode(button) {
    const codeElement = document.getElementById("fixedCodePre");
    if (codeElement) {
        // Use the clipboard API if available
        navigator.clipboard.writeText(codeElement.textContent).then(() => {
            button.textContent = 'Copied! ✅';
            setTimeout(() => {
                button.textContent = 'Copy 📋';
            }, 2000);
        }).catch(err => {
            console.error('Could not copy text using clipboard API. Falling back to execCommand.', err);
            // Fallback: execCommand is needed for compatibility
            const range = document.createRange();
            range.selectNodeContents(codeElement);
            const selection = window.getSelection();
            selection.removeAllRanges();
            selection.addRange(range);
            document.execCommand('copy');
            selection.removeAllRanges(); // Clear selection after copy
            button.textContent = 'Copied! ✅';
            setTimeout(() => {
                button.textContent = 'Copy 📋';
            }, 2000);
        });
    }
}

function exorcise() {
    let code = document.getElementById("codeInput").value;
    const exorciseButton = document.querySelector('button[onclick="exorcise()"]');
    exorciseButton.disabled = true; // Disable button during processing
    
    fetch('/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ code: code })
    })
    .then(res => res.json())
    .then(data => {
        let html = "";

        if (data.error) {
            html = "<b>Error:</b> " + data.error;
        } else {
            if (data.issues.length > 0) {
                html += "<h3>👻 Issues Found:</h3>";
                data.issues.forEach(i => {
                    html += "💀 " + i + "<br>";
                });
            } else {
                html += "<h3>🎉 No Issues Found!</h3>";
            }
            
            // --- FIXED CODE WITH COPY BUTTON ---
            html += '<div class="fixed-code-header">';
            html += "<h3>🧹 Fixed Code:</h3>";
            html += '<button id="copyButton" onclick="copyCode(this)" class="copy-btn">Copy 📋</button>';
            html += '</div>';
            
            // Note: Added id="fixedCodePre" for the copy function to target
            html += "<pre id='fixedCodePre'>" + data.fixed_code.replace(/</g, "&lt;") + "</pre>";
            
            // --- NEW THEMATIC TITLE ---
            html += "<p id='thematicTitle'>Exorcism Complete: Code Tastes Fresh! 🍎</p>";
            // -----------------------------
        }

        document.getElementById("output").innerHTML = html;

        // --- AUDIO PLAYBACK INTEGRATION ---
        const audioPlayer = document.getElementById("storyAudio");
        
        if (data.audio_url) {
            // Set the source to the URL provided by the backend
            audioPlayer.src = data.audio_url;
            // Play the audio automatically
            audioPlayer.play()
                .catch(error => {
                    // This warning appears if the browser prevents autoplay (common, requires user interaction first)
                    console.warn("Autoplay failed. The user may need to interact with the page first.", error);
                });
        }
        // --- END AUDIO INTEGRATION ---

        // Re-enable button after operation completes
        exorciseButton.disabled = false;
        
    })
    .catch(error => {
        console.error('Fetch error:', error);
        exorciseButton.disabled = false;
    });
}
</script>

</body>
</html>
"""

@app.get("/", response_class=HTMLResponse)
async def home():
    return HTMLResponse(html_page)

# ============================================================
# 🚀 RUN APP
# ============================================================

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)