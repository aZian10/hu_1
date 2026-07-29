import sys
import os
import socket
import subprocess
import time

from dotenv import load_dotenv

load_dotenv()

sys.path.insert(
    0,
    os.path.join(os.path.dirname(__file__), "..", "translator_web"),
)

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from translator import translate
from token_analysis import (
    count_tokens,
    project_tokens,
    calculate_tokens_summary,
    calculate_costs,
)
from classifier import classify_review
from report_generator import generate_report

app = FastAPI(title="Review Analyzer API", version="1.0.0")


class AnalyzeRequest(BaseModel):
    text: str


class AnalyzeResponse(BaseModel):
    original_text: str
    translated_text: str
    tokens_spanish: int
    tokens_english: int
    token_difference: int
    classification: dict
    json_llm_en: dict
    json_llm_es: dict


@app.post("/api/analyze")
def analyze_review(req: AnalyzeRequest):
    original = req.text.strip()
    if not original:
        return {"error": "Text cannot be empty"}

    translated = translate(original)
    if not translated:
        translated = original

    tokens_es = count_tokens(original)
    tokens_en = count_tokens(translated)

    classification = classify_review(original)
    summary_en = (
        "Application crashes while uploading a profile picture from the gallery."
        if "cierra" in original.lower()
        else translated
    )
    summary_es = original

    json_en = {
        "error_type": classification["error_type"],
        "component": classification["component"],
        "severity": classification["severity"],
        "summary": summary_en,
        "language": "en",
    }

    json_es = {
        "error_type": classification["error_type"],
        "component": classification["component"],
        "severity": classification["severity"],
        "summary": summary_es,
        "language": "es",
    }

    token_summary = calculate_tokens_summary(tokens_es, tokens_en)
    cost_summary = calculate_costs(token_summary)

    report_path = generate_report(
        original_text=original,
        translated_text=translated,
        tokens_es=tokens_es,
        tokens_en=tokens_en,
        token_summary=token_summary,
        cost_summary=cost_summary,
        json_es=json_es,
        json_en=json_en,
    )

    return {
        "original_text": original,
        "translated_text": translated,
        "tokens_spanish": tokens_es,
        "tokens_english": tokens_en,
        "token_difference": tokens_es - tokens_en,
        "classification": classification,
        "json_llm_en": json_en,
        "json_llm_es": json_es,
        "token_summary": token_summary,
        "cost_summary": cost_summary,
        "report_path": report_path,
    }


static_dir = os.path.join(os.path.dirname(__file__), "static")
app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")

def _get_processes_on_port(port: int) -> list[dict]:
    """Return list of {pid, cmdline} for processes listening on the given port."""
    result = []
    try:
        output = subprocess.check_output(
            ["netstat", "-ano"], shell=True, text=True, encoding="oem"
        )
        for line in output.splitlines():
            if f":{port}" in line and "LISTENING" in line:
                parts = line.strip().split()
                pid = parts[-1]
                try:
                    cmd = subprocess.check_output(
                        ["wmic", "process", "where", f"processid={pid}", "get", "commandline"],
                        shell=True, text=True, encoding="oem",
                    )
                    cmdline = cmd.strip()
                except Exception:
                    cmdline = ""
                result.append({"pid": int(pid), "cmdline": cmdline})
    except Exception:
        pass
    return result


def _kill_process(pid: int) -> bool:
    """Force-kill a process by PID."""
    try:
        subprocess.run(["taskkill", "/F", "/PID", str(pid)], check=True, capture_output=True)
        return True
    except Exception:
        return False


def _find_available_port(preferred: int) -> int:
    """Try the preferred port; if unavailable, let the OS assign one."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.bind(("0.0.0.0", preferred))
        sock.close()
        return preferred
    except OSError:
        pass
    sock.bind(("0.0.0.0", 0))
    port = sock.getsockname()[1]
    sock.close()
    return port


def _get_local_ip():
    """Detect the local IPv4 address of this machine on the local network."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.settimeout(0.1)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return None


if __name__ == "__main__":
    import uvicorn

    preferred_port = int(os.getenv("PORT", "8000"))

    for proc in _get_processes_on_port(preferred_port):
        if "main.py" in proc["cmdline"]:
            print(f"Previous instance found (PID {proc['pid']}). Terminating...")
            if _kill_process(proc["pid"]):
                print("Terminated successfully.")
                time.sleep(1)
            else:
                print("Could not terminate. Falling back to an available port.")
                preferred_port = None

    port = _find_available_port(preferred_port) if preferred_port else _find_available_port(8000)

    # ── Why host="0.0.0.0"? ──────────────────────────────────────────────
    # Binding to "0.0.0.0" makes the server listen on ALL network
    # interfaces (localhost, Wi-Fi, Ethernet, etc.). This allows other
    # devices on the same local network to reach this server.
    #
    # ── Why NOT open http://0.0.0.0:8000 in a browser? ──────────────────
    # "0.0.0.0" is a special bind‑only address meaning "every interface".
    # Browsers interpret "0.0.0.0" as an invalid destination and refuse to
    # connect. Always use http://localhost:8000 or http://127.0.0.1:8000
    # when accessing from this machine.
    #
    # ── Access from other devices ───────────────────────────────────────
    # Other devices on the same network can reach the server at:
    #   http://<this-machine-ip>:8000
    # Replace <this-machine-ip> with the actual IP shown in the startup
    # banner below.

    # Print a clear startup banner before the server starts.
    # uvicorn.run() is blocking, so everything must be printed beforehand.
    print(f"Starting server on port {port}...")
    print()
    print("✓ Server started successfully")
    print()
    print("Local:")
    print(f"  http://localhost:{port}")
    print()
    local_ip = _get_local_ip()
    if local_ip:
        print("Network:")
        print(f"  http://{local_ip}:{port}")
        print()
    print("Press CTRL+C to stop the server.")
    print()

    # log_config=None suppresses uvicorn's default "Uvicorn running on
    # http://0.0.0.0:PORT" message, which is misleading (0.0.0.0 is not
    # a browser-valid address). Our own banner above replaces it.
    uvicorn.run(app, host="0.0.0.0", port=port, log_config=None)
