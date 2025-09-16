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
import asyncio
import pandas as pd
import logging
import psutil
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any, List

# ??app ?좎뼵??理쒖긽?⑥뿉 ?꾩튂
app = FastAPI()
@app.get("/logs/{service_name}")
def get_service_log(service_name: str, port: Optional[int] = None, lines: int = 2000):
    """Return last N lines of stderr log for a service."""
    logs_dir = os.path.join(project_root(), "logs")
    if port is None:
        # Try to infer port from port_usage.json
        port_log_path = os.path.join(project_root(), "port_usage.json")
        try:
            with open(port_log_path, "r", encoding="utf-8") as f:
                port_data = json.load(f)
            port = port_data.get(service_name, {}).get("last_port")
        except Exception:
            port = None
    log_path = os.path.join(logs_dir, f"{service_name}_{port}.stderr.log") if port else None
    if log_path and os.path.exists(log_path):
        try:
            with open(log_path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()[-lines:]
            return JSONResponse(content={"log": content, "path": log_path})
        except Exception as e:
            return JSONResponse(content={"error": str(e)}, status_code=500)
    return JSONResponse(content={"error": "Log file not found", "path": log_path}, status_code=404)

app = FastAPI()

# ?ы듃 ?ъ슜 濡쒓렇 愿由??대옒??
class PortManager:
    def __init__(self, log_file="port_usage.json"):
        self.log_file = Path(__file__).parent.parent / log_file
        self.process_name = "api_server"
        self.setup_logging()
    
    def setup_logging(self):
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(f"PortManager-{self.process_name}")
    
    def load_port_log(self):
        """?ы듃 ?ъ슜 濡쒓렇 ?뚯씪 ?쎄린"""
        try:
            if self.log_file.exists():
                with open(self.log_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            self.logger.warning(f"?ы듃 濡쒓렇 ?뚯씪 ?쎄린 ?ㅽ뙣: {e}")
        return {}
    
    def save_port_log(self, port_data):
        """?ы듃 ?ъ슜 濡쒓렇 ?뚯씪 ???""
        try:
            with open(self.log_file, 'w', encoding='utf-8') as f:
                json.dump(port_data, f, indent=2, ensure_ascii=False)
            self.logger.info(f"?ы듃 濡쒓렇 ??λ맖: {self.log_file}")
        except Exception as e:
            self.logger.error(f"?ы듃 濡쒓렇 ????ㅽ뙣: {e}")
    
    def is_process_running_on_port(self, port):
        """?뱀젙 ?ы듃?먯꽌 ?ㅽ뻾 以묒씤 ?꾨줈?몄뒪 ?뺤씤"""
        try:
            for conn in psutil.net_connections():
                if conn.laddr.port == port and conn.status == 'LISTEN':
                    try:
                        proc = psutil.Process(conn.pid)
                        return True, conn.pid, proc.name()
                    except (psutil.NoSuchProcess, psutil.AccessDenied):
                        continue
        except Exception as e:
            self.logger.error(f"?ы듃 {port} ?꾨줈?몄뒪 ?뺤씤 ?ㅽ뙣: {e}")
        return False, None, None
    
    def get_last_used_port(self):
        """???꾨줈?몄뒪媛 留덉?留됱쑝濡??ъ슜???ы듃 諛섑솚"""
        port_log = self.load_port_log()
        process_data = port_log.get(self.process_name, {})
        last_port = process_data.get('last_port')
        
        if last_port:
            is_running, pid, proc_name = self.is_process_running_on_port(last_port)
            if is_running:
                self.logger.info(f"?ы듃 {last_port}?먯꽌 ?대? {self.process_name} ?ㅽ뻾 以?(PID: {pid})")
                return last_port, True  # ?대? ?ㅽ뻾 以?
            else:
                self.logger.info(f"留덉?留??ъ슜 ?ы듃 {last_port}???꾩옱 ?ъ슜 媛??)
                return last_port, False  # ?ъ슜 媛??
        
        return None, False
    
    def register_port_usage(self, port):
        """?ы듃 ?ъ슜 ?깅줉"""
        port_log = self.load_port_log()
        
        if self.process_name not in port_log:
            port_log[self.process_name] = {}
        
        port_log[self.process_name].update({
            'last_port': port,
            'pid': os.getpid(),
            'started_at': datetime.now().isoformat(),
            'history': port_log[self.process_name].get('history', [])
        })
        
        # ?덉뒪?좊━??異붽? (理쒕? 10媛?
        history = port_log[self.process_name]['history']
        history.append({
            'port': port,
            'pid': os.getpid(),
            'started_at': datetime.now().isoformat()
        })
        port_log[self.process_name]['history'] = history[-10:]  # 理쒓렐 10媛쒕쭔 ?좎?
        
        self.save_port_log(port_log)
        self.logger.info(f"?ы듃 {port} ?ъ슜 ?깅줉??(PID: {os.getpid()})")

# ?ы듃 留ㅻ땲? ?몄뒪?댁뒪 ?앹꽦
port_manager = PortManager()

# CORS ?ㅼ젙 異붽?
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

bot_process = None
bot_lock = threading.Lock()

# 珥덇린 ?곹깭 ?ㅼ젙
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
    mode: Optional[str] = "paper"  # 'paper' or 'live'

class BacktestRequest(BaseModel):
    config_path: str
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    symbol: Optional[str] = None
    exchange: str = "okx"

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
        if not os.path.exists(status_path):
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
        with open(api_keys_path, "r") as f:
            api_keys = json.load(f)
        status["api_configured"] = "okx_01" in api_keys
        if status["api_configured"]:
            status["exchange"] = "okx"
            status["test_mode"] = api_keys["okx_01"].get("test", False)
        status.setdefault("last_config", status.get("last_config"))
        status.setdefault("pid", status.get("pid"))
        try:
            running = bool(bot_process and bot_process.poll() is None)
        except Exception:
            running = False
        status["bot_running"] = running
        if status.get("status") == "started" and not running:
            status["status"] = "stopped"
        # Surface recent error log if bot crashed
        if status["status"] == "stopped" and status.get("pid"):
            logs_dir = os.path.join(project_root(), "logs")
            log_path = os.path.join(logs_dir, "bot_stderr_stdout.log")
            if os.path.exists(log_path):
                try:
                    with open(log_path, "r", encoding="utf-8", errors="ignore") as f:
                        status["recent_log"] = f.read()[-2000:]
                except Exception:
                    status["recent_log"] = "(濡쒓렇 ?쎄린 ?ㅽ뙣)"
        return JSONResponse(content=status)
    except Exception as e:
        error_message = f"Error in status endpoint: {str(e)}\n{traceback.format_exc()}"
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
        # Use conda python with explicit environment and absolute path
        main_path = os.path.join(project_root(), "src", "main.py")
        resolved = resolve_config_path(data.config_path)
        if not os.path.exists(resolved):
            return JSONResponse(content={"status": "error", "message": f"config not found: {resolved}"}, status_code=400)
            
        conda_python_path = "C:/Users/dicap/anaconda3/python.exe"
        
    # Fallback to conda run if direct python doesn't work
        if os.path.exists(conda_python_path):
            cmd = [conda_python_path, main_path, resolved]
        else:
            conda_cmd = ["C:/Users/dicap/anaconda3/Scripts/conda.exe", "run", "-p", "C:/Users/dicap/anaconda3", "--no-capture-output", "python"]
            cmd = conda_cmd + [main_path, resolved]
        print(f"Starting bot with command: {cmd}")  # Debug log
        try:
            # Ensure Rust build can be skipped on first run
            env = os.environ.copy()
            env.setdefault("SKIP_RUST_COMPILE", "1")
            
            # Force conda environment paths
            env["PATH"] = "C:/Users/dicap/anaconda3;C:/Users/dicap/anaconda3/Scripts;C:/Users/dicap/anaconda3/Library/bin;" + env.get("PATH", "")
            env["CONDA_DEFAULT_ENV"] = "base"
            env["CONDA_PREFIX"] = "C:/Users/dicap/anaconda3"
            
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
            # Pass selected mode into bot subprocess via env var so main.py / passivbot can read it
            try:
                mode = getattr(data, 'mode', 'paper') or 'paper'
                env['BOT_MODE'] = mode
            except Exception:
                env['BOT_MODE'] = 'paper'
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
                "mode": getattr(data, 'mode', 'paper') if hasattr(data, 'mode') else 'paper',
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
    # API keys basics - only required for live mode
    mode = getattr(data, 'mode', 'paper') or 'paper'
    try:
        with open(os.path.join(project_root(), "api-keys.json"), "r", encoding="utf-8") as f:
            keys_obj = json.load(f)
        details["okx_keys_present"] = "okx_01" in keys_obj
        if mode == 'live':
            if details["okx_keys_present"]:
                for k in ("key", "secret", "passphrase"):
                    if k not in keys_obj["okx_01"]:
                        ok = False
                        details.setdefault("missing_fields", []).append(k)
            else:
                ok = False
                details.setdefault("missing_fields", []).append('okx_01')
        else:
            # In paper mode, just report presence but don't fail
            pass
    except Exception as e:
        if mode == 'live':
            ok = False
            details["api_keys_error"] = str(e)
        else:
            details["api_keys_error"] = str(e)
    return JSONResponse(content={"ok": ok, "details": details})

@app.post("/backtest")
async def run_backtest(data: BacktestRequest):
    """諛깊뀒?ㅽ듃 ?ㅽ뻾 ?붾뱶?ъ씤??""
    try:
        resolved_config = resolve_config_path(data.config_path)
        if not os.path.exists(resolved_config):
            return JSONResponse(
                content={"status": "error", "message": f"Config file not found: {resolved_config}"}, 
                status_code=400
            )
        
        # 諛깊뀒?ㅽ듃 ?ㅽ겕由쏀듃 寃쎈줈
        backtest_path = os.path.join(project_root(), "src", "backtest.py")
        conda_python_path = "C:/Users/dicap/anaconda3/python.exe"
        
        # 諛깊뀒?ㅽ듃 紐낅졊 援ъ꽦
        cmd = [conda_python_path, backtest_path, resolved_config]
        
        # ?좏깮???뚮씪誘명꽣 異붽?
        if data.start_date:
            cmd.extend(["--start_date", data.start_date])
        if data.end_date:
            cmd.extend(["--end_date", data.end_date])
        if data.symbol:
            cmd.extend(["--symbol", data.symbol])
        cmd.extend(["--exchange", data.exchange])
        
        print(f"Running backtest with command: {cmd}")
        
        # ?섍꼍 蹂???ㅼ젙
        env = os.environ.copy()
        env["PATH"] = "C:/Users/dicap/anaconda3;C:/Users/dicap/anaconda3/Scripts;C:/Users/dicap/anaconda3/Library/bin;" + env.get("PATH", "")
        env["CONDA_DEFAULT_ENV"] = "base"
        env["CONDA_PREFIX"] = "C:/Users/dicap/anaconda3"
        
        # 諛깊뀒?ㅽ듃 ?ㅽ뻾 (??꾩븘??5遺?
        process = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300,  # 5遺???꾩븘??
            env=env,
            cwd=project_root()
        )
        
        if process.returncode != 0:
            return JSONResponse(
                content={
                    "status": "error", 
                    "message": f"Backtest failed: {process.stderr}",
                    "stdout": process.stdout
                }, 
                status_code=500
            )
        
        # 諛깊뀒?ㅽ듃 寃곌낵 ?뚯떛 (寃곌낵 ?뚯씪?대굹 stdout?먯꽌)
        result_data = {
            "status": "completed",
            "stdout": process.stdout,
            "stderr": process.stderr,
            "config_used": resolved_config,
            "parameters": {
                "start_date": data.start_date,
                "end_date": data.end_date,
                "symbol": data.symbol,
                "exchange": data.exchange
            }
        }
        
        # 諛깊뀒?ㅽ듃 寃곌낵 ?뚯씪???앹꽦?섏뿀?붿? ?뺤씤
        results_dir = os.path.join(project_root(), "backtests")
        if os.path.exists(results_dir):
            # 媛??理쒓렐 寃곌낵 ?뚯씪 李얘린
            result_files = [f for f in os.listdir(results_dir) if f.endswith('.json')]
            if result_files:
                latest_file = max(result_files, key=lambda f: os.path.getctime(os.path.join(results_dir, f)))
                result_path = os.path.join(results_dir, latest_file)
                try:
                    with open(result_path, 'r') as f:
                        backtest_results = json.load(f)
                    result_data["results"] = backtest_results
                    result_data["result_file"] = latest_file
                except Exception as e:
                    result_data["result_parse_error"] = str(e)
        
        return JSONResponse(content=result_data)
        
    except subprocess.TimeoutExpired:
        return JSONResponse(
            content={"status": "error", "message": "Backtest timed out (5 minutes)"}, 
            status_code=408
        )
    except Exception as e:
        error_message = f"Error running backtest: {str(e)}\n{traceback.format_exc()}"
        print(error_message)
        return JSONResponse(
            content={"status": "error", "message": str(e)}, 
            status_code=500
        )

@app.get("/backtest/results")
def get_backtest_results():
    """諛깊뀒?ㅽ듃 寃곌낵 紐⑸줉 議고쉶"""
    try:
        results_dir = os.path.join(project_root(), "backtests")
        if not os.path.exists(results_dir):
            return JSONResponse(content={"results": []})
        
        result_files = []
        for filename in os.listdir(results_dir):
            if filename.endswith('.json'):
                filepath = os.path.join(results_dir, filename)
                try:
                    stat = os.stat(filepath)
                    result_files.append({
                        "filename": filename,
                        "created_time": stat.st_ctime,
                        "size": stat.st_size,
                        "modified_time": stat.st_mtime
                    })
                except Exception as e:
                    print(f"Error reading file {filename}: {e}")
        
        # ?앹꽦 ?쒓컙 ?쒖쑝濡??뺣젹 (理쒖떊 ??
        result_files.sort(key=lambda x: x["created_time"], reverse=True)
        
        return JSONResponse(content={"results": result_files})
        
    except Exception as e:
        return JSONResponse(
            content={"status": "error", "message": str(e)}, 
            status_code=500
        )

@app.get("/backtest/results/{filename}")
def get_backtest_result_detail(filename: str):
    """?뱀젙 諛깊뀒?ㅽ듃 寃곌낵 ?곸꽭 議고쉶"""
    try:
        results_dir = os.path.join(project_root(), "backtests")
        filepath = os.path.join(results_dir, filename)
        
        if not os.path.exists(filepath):
            return JSONResponse(
                content={"status": "error", "message": "Result file not found"}, 
                status_code=404
            )
        
        with open(filepath, 'r') as f:
            result_data = json.load(f)
        
        return JSONResponse(content=result_data)
        
    except Exception as e:
        return JSONResponse(
            content={"status": "error", "message": str(e)}, 
            status_code=500
        )

@app.delete("/backtest/results/{filename}")
def delete_backtest_result(filename: str):
    """諛깊뀒?ㅽ듃 寃곌낵 ?뚯씪 ??젣"""
    try:
        results_dir = os.path.join(project_root(), "backtests")
        filepath = os.path.join(results_dir, filename)
        
        if not os.path.exists(filepath):
            return JSONResponse(
                content={"status": "error", "message": "Result file not found"}, 
                status_code=404
            )
        
        os.remove(filepath)
        return JSONResponse(content={"status": "success", "message": "File deleted"})
        
    except Exception as e:
        return JSONResponse(
            content={"status": "error", "message": str(e)}, 
            status_code=500
        )

# ?뚮┝ 湲곕뒫? Telegram/Discord ?쇱씠釉뚮윭由щ줈 蹂꾨룄 援ы쁽 ?꾩슂

if __name__ == "__main__":
    import socket
    import uvicorn
    
    def find_free_port(start_port=8003, exclude_ports=None):
        """?ъ슜 媛?ν븳 ?ы듃 李얘린 (?쒖쇅???ы듃 紐⑸줉 ?ы븿)"""
        exclude_ports = exclude_ports or []
        for port in range(start_port, start_port + 10):
            if port in exclude_ports:
                continue
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    s.bind(('0.0.0.0', port))
                    return port
            except OSError:
                continue
        return None
    
    # Port management system
    print("Checking for existing API server process...")
    last_port, is_running = port_manager.get_last_used_port()
    target_port = None
    killed_pid = None

    if last_port:
        # Check if last used port is available
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.bind(('0.0.0.0', last_port))
                target_port = last_port
                print(f"Reusing previous port {last_port}.")
        except OSError:
            print(f"Previous port {last_port} is in use. Checking PID and attempting to terminate...")
            # Find and kill PID
            is_running, pid, proc_name = port_manager.is_process_running_on_port(last_port)
            if is_running and pid:
                print(f"Terminating process using port {last_port} (PID: {pid}, Name: {proc_name})...")
                try:
                    p = psutil.Process(pid)
                    p.terminate()
                    p.wait(timeout=5)
                    killed_pid = pid
                    print(f"PID {pid} terminated successfully.")
                except Exception as e:
                    print(f"Failed to terminate PID {pid}: {e}")
            # Retry
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    s.bind(('0.0.0.0', last_port))
                    target_port = last_port
                    print(f"Reusing port {last_port} after termination.")
            except OSError:
                print(f"Port {last_port} still unavailable after termination. Searching for a new port.")

    if not target_port:
        target_port = find_free_port(8003)

    if target_port:
        print(f"Starting API server on port {target_port}...")
        # Register port usage
        port_manager.register_port_usage(target_port)
        try:
            uvicorn.run(app, host="0.0.0.0", port=target_port)
        except KeyboardInterrupt:
            print(f"\nAPI server stopped (port {target_port})")
        except Exception as e:
            print(f"Server run error: {e}")
    else:
        print("No available port found.")

# ?ㅽ뻾 諛⑸쾿: python api/server.py ?먮뒗 uvicorn api.server:app --reload

