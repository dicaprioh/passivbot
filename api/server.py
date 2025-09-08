from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import subprocess
import os
import sys
import threading
import time
import json
import traceback

app = FastAPI()

# CORS 설정 추가
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

bot_process = None
bot_lock = threading.Lock()

# 초기 상태 설정
try:
    with open("status.json", "w") as f:
        json.dump({
            "status": "initialized",
            "balance": {},
            "positions": {},
            "orders": {}
        }, f)
except Exception as e:
    print(f"Error initializing status.json: {str(e)}")

class ConfigPath(BaseModel):
    config_path: str

def project_root() -> str:
    return os.path.dirname(os.path.dirname(__file__))

def resolve_config_path(raw_path: str) -> str:
    # Absolute path
    if os.path.isabs(raw_path) and os.path.exists(raw_path):
        return raw_path
    # Try as given relative to project root
    cand = os.path.join(project_root(), raw_path)
    if os.path.exists(cand):
        return cand
    # Try inside UI folder (for uploaded_config.json)
    cand = os.path.join(project_root(), "ui", raw_path)
    if os.path.exists(cand):
        return cand
    # Try examples default if nothing else
    default_cand = os.path.join(project_root(), "configs", "examples", "all_approved.json")
    return default_cand

@app.get("/status")
async def get_status():
    try:
        # Load current status
        status_path = os.path.join(os.path.dirname(__file__), "status.json")
        print(f"Reading status from: {status_path}")  # Debug log

        if not os.path.exists(status_path):
            # Create initial status file if it doesn't exist
            initial_status = {
                "status": "initialized",
                "balance": {},
                "positions": {},
                "orders": {}
            }
            with open(status_path, "w") as f:
                json.dump(initial_status, f)
            status = initial_status
        else:
            with open(status_path, "r") as f:
                status = json.load(f)

        # Load API keys
        api_keys_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "api-keys.json")
        print(f"Reading API keys from: {api_keys_path}")  # Debug log

        with open(api_keys_path, "r") as f:
            api_keys = json.load(f)

        # Add connection info to status
        status["api_configured"] = "okx_01" in api_keys
        if status["api_configured"]:
            status["exchange"] = "okx"
            status["test_mode"] = api_keys["okx_01"].get("test", False)

        # Attach runtime info if available
        status.setdefault("last_config", status.get("last_config"))
        status.setdefault("pid", status.get("pid"))
        # Report if bot process is currently running
        try:
            running = bool(bot_process and bot_process.poll() is None)
        except Exception:
            running = False
        status["bot_running"] = running
        if status.get("status") == "started" and not running:
            # Reflect crash/exit in status while keeping last_config & pid for diagnostics
            status["status"] = "stopped"
        print("Returning status:", status)  # Debug log
        return JSONResponse(content=status)

    except Exception as e:
        error_message = f"Error in status endpoint: {str(e)}\n{traceback.format_exc()}"
        print(error_message)  # Debug log
        return JSONResponse(
            content={"status": "error", "message": str(e)},
            status_code=500
        )

@app.post("/start")
def start_bot(data: ConfigPath):
    global bot_process
    print(f"Received start request with config: {data.config_path}")  # Debug log
    with bot_lock:
        if bot_process and bot_process.poll() is None:
            print("Bot is already running")  # Debug log
            return JSONResponse(content={"status": "already running"})
        python_path = os.path.join(project_root(), "venv", "Scripts", "python.exe")
        if not os.path.exists(python_path):
            python_path = sys.executable
        main_path = os.path.join(project_root(), "src", "main.py")
        resolved = resolve_config_path(data.config_path)
        if not os.path.exists(resolved):
            return JSONResponse(content={"status": "error", "message": f"config not found: {resolved}"}, status_code=400)
        cmd = [python_path, main_path, resolved]
        print(f"Starting bot with command: {cmd}")  # Debug log
        try:
            # Ensure Rust build can be skipped on first run
            env = os.environ.copy()
            env.setdefault("SKIP_RUST_COMPILE", "1")
            # Ensure the subprocess can import local modules in the repo (e.g. src/passivbot_rust.py)
            try:
                repo_root = project_root()
                src_path = os.path.join(repo_root, "src")
                existing = env.get("PYTHONPATH", "")
                parts = [p for p in [repo_root, src_path, existing] if p]
                env["PYTHONPATH"] = os.pathsep.join(parts)
            except Exception:
                # fallback: don't block start if setting PYTHONPATH fails
                pass
            # Write logs to file for later inspection
            logs_dir = os.path.join(project_root(), "logs")
            os.makedirs(logs_dir, exist_ok=True)
            log_path = os.path.join(logs_dir, "bot_stderr_stdout.log")
            log_file = open(log_path, "a", encoding="utf-8")
            bot_process = subprocess.Popen(cmd, env=env, stdout=log_file, stderr=log_file)
            # Update status file
            status_path = os.path.join(os.path.dirname(__file__), "status.json")
            try:
                with open(status_path, "r", encoding="utf-8") as f:
                    status_obj = json.load(f)
            except Exception:
                status_obj = {"status": "unknown"}
            status_obj.update({
                "status": "started",
                "last_config": resolved,
                "pid": bot_process.pid,
            })
            with open(status_path, "w", encoding="utf-8") as f:
                json.dump(status_obj, f)
        except Exception as e:
            return JSONResponse(content={"status": "error", "message": str(e)}, status_code=500)
    return JSONResponse(content={"status": "started", "config": resolved, "pid": bot_process.pid})

@app.post("/stop")
def stop_bot():
    global bot_process
    with bot_lock:
        if bot_process and bot_process.poll() is None:
            bot_process.terminate()
            time.sleep(1)
            return JSONResponse(content={"status": "stopped"})
        else:
            return JSONResponse(content={"status": "not running"})

# Simple health check
@app.get("/health")
def health():
    return {"ok": True}

# Diagnostics: validate JSON files and basic config
@app.get("/diag")
def diag():
    report = {"ok": True, "checks": {}}
    # Check status.json
    status_path = os.path.join(os.path.dirname(__file__), "status.json")
    try:
        with open(status_path, "r", encoding="utf-8") as f:
            status_obj = json.load(f)
        report["checks"]["status.json"] = {"valid": True, "keys": list(status_obj.keys())}
    except Exception as e:
        report["ok"] = False
        report["checks"]["status.json"] = {"valid": False, "error": str(e)}

    # Check api-keys.json
    api_keys_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "api-keys.json")
    try:
        with open(api_keys_path, "r", encoding="utf-8") as f:
            keys_obj = json.load(f)
        report["checks"]["api-keys.json"] = {
            "valid": True,
            "has_okx_01": "okx_01" in keys_obj,
            "exchange": keys_obj.get("okx_01", {}).get("exchange") if "okx_01" in keys_obj else None,
            "fields_okx_01": list(keys_obj.get("okx_01", {}).keys()) if "okx_01" in keys_obj else []
        }
    except Exception as e:
        report["ok"] = False
        report["checks"]["api-keys.json"] = {"valid": False, "error": str(e)}

    return JSONResponse(content=report)

# Preflight check for a given config path
@app.post("/preflight")
def preflight(data: ConfigPath):
    resolved = resolve_config_path(data.config_path)
    ok = True
    details = {"resolved_path": resolved, "exists": os.path.exists(resolved)}
    if not os.path.exists(resolved):
        ok = False
        details["error"] = "Config file does not exist"
    # API keys basics
    try:
        with open(os.path.join(project_root(), "api-keys.json"), "r", encoding="utf-8") as f:
            keys_obj = json.load(f)
        details["okx_keys_present"] = "okx_01" in keys_obj
        if details["okx_keys_present"]:
            for k in ("key", "secret", "passphrase"):
                if k not in keys_obj["okx_01"]:
                    ok = False
                    details.setdefault("missing_fields", []).append(k)
    except Exception as e:
        ok = False
        details["api_keys_error"] = str(e)
    return JSONResponse(content={"ok": ok, "details": details})

@app.post("/backtest")
def run_backtest(data: ConfigPath):
    # TODO: passivbot 백테스트 기능과 연동 필요
    # 예시로 더미 결과 반환
    result = {
        "equity_curve": [100, 105, 110, 108, 115],
        "summary": {"profit": 15, "max_drawdown": 7}
    }
    return result

# 알림 기능은 Telegram/Discord 라이브러리로 별도 구현 필요

# 실행 방법: uvicorn api.server:app --reload
