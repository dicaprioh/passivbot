"""
PassivBot Backtest Server
湲곕낯 諛깊뀒?ㅽ듃 ?쒕쾭 - test_backtest_server.py? ?명솚???좎?
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
import time
import asyncio
import random
@app.get("/backtest/list")
def list_backtests():
    """諛깊뀒?ㅽ듃 ?묒뾽 紐⑸줉(媛꾨떒??硫뷀??곗씠?? 諛섑솚 - UI??/backtest/list ?몄텧??吏?먰빀?덈떎"""
    try:
        tasks = []
        for tid, info in backtest_status.items():
            tasks.append({
                "id": tid,
                "status": info.get("status", "unknown"),
                "progress": info.get("progress", 0),
                "start_time": info.get("start_time", None),
                "symbol": info.get("symbol", None),
                "trading_type": info.get("trading_type", None),
                "result": info.get("result", None),
                "request": info.get("request", {}),
            })
        # 理쒖떊???뺣젹
        tasks.sort(key=lambda x: x.get("start_time") or 0, reverse=True)
        return {"tasks": tasks}
    except Exception as e:
        logger.error(f"諛깊뀒?ㅽ듃 紐⑸줉 議고쉶 ?ㅻ쪟: {e}")
        raise HTTPException(status_code=500, detail=str(e))

import logging
import json
import os
import psutil
from datetime import datetime
from pathlib import Path

# 濡쒓퉭 ?ㅼ젙
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ?ы듃 ?ъ슜 濡쒓렇 愿由??대옒??
class PortManager:
    def __init__(self, log_file="port_usage.json"):
        self.log_file = Path(__file__).parent.parent / log_file
        self.process_name = "backtest_server"
        self.setup_logging()
    
    def setup_logging(self):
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
    
    def kill_duplicate_processes(self, target_port):
        """以묐났 ?꾨줈?몄뒪 醫낅즺"""
        killed_pids = []
        try:
            current_pid = os.getpid()
            script_name = "backtest_server.py"
            
            for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
                try:
                    if proc.info['pid'] == current_pid:
                        continue
                        
                    cmdline = proc.info['cmdline']
                    if cmdline and script_name in ' '.join(cmdline):
                        proc.terminate()
                        killed_pids.append(proc.info['pid'])
                        self.logger.info(f"?뵦 以묐났 諛깊뀒?ㅽ듃 ?쒕쾭 醫낅즺: PID {proc.info['pid']}")
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
                    
        except Exception as e:
            self.logger.error(f"以묐났 ?꾨줈?몄뒪 醫낅즺 ?ㅽ뙣: {e}")
        
        return killed_pids
    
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
        port_log[self.process_name]['history'] = history[-10:]
        
        self.save_port_log(port_log)
        self.logger.info(f"?ы듃 {port} ?ъ슜 ?깅줉??(PID: {os.getpid()})")

# ?ы듃 留ㅻ땲? ?몄뒪?댁뒪 ?앹꽦
port_manager = PortManager()

app = FastAPI(title="PassivBot Backtest Server", version="1.0.0")

# 諛깊뀒?ㅽ듃 ?곹깭 ??μ냼
backtest_status = {}

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class BacktestRequest(BaseModel):
    symbol: str
    config_path: str
    start_date: str = "2024-01-01"
    end_date: str = "2024-12-31"
    exchange: str = "okx"
    user: str = "user1"
    passphrase: str = ""
    trading_type: str = "futures"

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "version": "1.0.0",
        "server_type": "backtest_server",
        "process_info": {
            "pid": os.getpid(),
            "port": 8007,
            "started_at": datetime.now().isoformat()
        },
        "duplicate_prevention": "enabled"
    }

@app.get("/status")
def get_server_status():
    return {
        "server": "backtest_server",
        "status": "running",
        "active_backtests": len(backtest_status),
        "port": 8007,
        "pid": os.getpid()
    }

@app.post("/backtest/start")
async def start_backtest(request: BacktestRequest):
    try:
        # ?щ낵 ?뺤떇 蹂??珥덇린??
        formatted_symbol = request.symbol.upper()
        
        # ?щ낵 ?뺤떇 蹂??
        if request.trading_type == "spot":
            if "-" not in request.symbol:
                formatted_symbol = f"{request.symbol.upper()}-USDT"
            else:
                formatted_symbol = request.symbol.upper()
        else:  # futures
            if "-SWAP" not in request.symbol:
                if "-" not in request.symbol:
                    formatted_symbol = f"{request.symbol.upper()}-USDT-SWAP"
                elif "-USDT" in request.symbol:
                    formatted_symbol = f"{request.symbol.upper()}-SWAP"
                else:
                    formatted_symbol = request.symbol.upper()
            else:
                formatted_symbol = request.symbol.upper()
        
        # 諛깊뀒?ㅽ듃 ID ?앹꽦
        backtest_id = f"backtest_{int(time.time())}"
        
        # 諛깊뀒?ㅽ듃 ?곹깭 珥덇린??
        backtest_status[backtest_id] = {
            "status": "running",
            "progress": 0,
            "start_time": time.time(),
            "symbol": formatted_symbol,
            "trading_type": request.trading_type,
            "result": None,
            "request": request.dict(),
            "message": "諛깊뀒?ㅽ듃媛 ?먯뿉 異붽??섏뿀?듬땲??,
            "last_update": datetime.now().isoformat()
        }
        
        # 鍮꾨룞湲?諛깊뀒?ㅽ듃 ?쒕??덉씠???쒖옉
        asyncio.create_task(simulate_backtest(backtest_id))
        
        return {
            "success": True,
            "task_id": backtest_id,
            "message": "諛깊뀒?ㅽ듃媛 ?쒖옉?섏뿀?듬땲??,
            "symbol": formatted_symbol,
            "trading_type": request.trading_type
        }
        
    except Exception as e:
        logger.error(f"諛깊뀒?ㅽ듃 ?쒖옉 ?ㅻ쪟: {str(e)}")
        raise HTTPException(status_code=500, detail=f"諛깊뀒?ㅽ듃 ?쒖옉 ?ㅽ뙣: {str(e)}")

async def simulate_backtest(backtest_id: str):
    """諛깊뀒?ㅽ듃 ?쒕??덉씠??""
    try:
        for progress in range(0, 101, 10):
            await asyncio.sleep(1)
            backtest_status[backtest_id]["progress"] = progress
            backtest_status[backtest_id]["last_update"] = datetime.now().isoformat()
            backtest_status[backtest_id]["message"] = f"吏꾪뻾 以? {progress}%"

        # 諛깊뀒?ㅽ듃 ?꾨즺
        backtest_status[backtest_id]["status"] = "completed"
        backtest_status[backtest_id]["last_update"] = datetime.now().isoformat()
        backtest_status[backtest_id]["message"] = "諛깊뀒?ㅽ듃 ?꾨즺"
        backtest_status[backtest_id]["result"] = {
            "total_return": round(random.uniform(-20, 50), 2),
            "max_drawdown": round(random.uniform(-15, -2), 2),
            "sharpe_ratio": round(random.uniform(0.5, 3.0), 2),
            "total_trades": random.randint(50, 300),
            "win_rate": round(random.uniform(45, 75), 1),
            "final_balance": round(random.uniform(8000, 15000), 2),
        }
        
    except Exception as e:
        backtest_status[backtest_id]["status"] = "failed"
        backtest_status[backtest_id]["error"] = str(e)

@app.get("/backtest/status/{task_id}")
def get_backtest_status(task_id: str):
    if task_id not in backtest_status:
        raise HTTPException(status_code=404, detail="諛깊뀒?ㅽ듃瑜?李얠쓣 ???놁뒿?덈떎")
    
    info = backtest_status[task_id]
    # Provide a friendly message and last update timestamp
    return {
        "id": task_id,
        "status": info.get("status", "unknown"),
        "progress": info.get("progress", 0),
        "start_time": info.get("start_time"),
        "symbol": info.get("symbol"),
        "trading_type": info.get("trading_type"),
        "result": info.get("result"),
        "message": info.get("message", ""),
        "last_update": info.get("last_update", datetime.now().isoformat()),
    }

@app.get("/backtest/result/{task_id}")
def get_backtest_result(task_id: str):
    if task_id not in backtest_status:
        raise HTTPException(status_code=404, detail="諛깊뀒?ㅽ듃瑜?李얠쓣 ???놁뒿?덈떎")
    
    status_data = backtest_status[task_id]
    # Mirror structure expected by UI
    if status_data["status"] == "running":
        return {
            "status": "running",
            "progress": status_data.get("progress", 0),
            "message": status_data.get("message", "諛깊뀒?ㅽ듃媛 吏꾪뻾 以묒엯?덈떎")
        }
    elif status_data["status"] == "completed":
        return {
            "status": "completed",
            "result": status_data.get("result", {}),
            "message": status_data.get("message", "諛깊뀒?ㅽ듃媛 ?꾨즺?섏뿀?듬땲??)
        }
    else:
        return {
            "status": "failed",
            "error": status_data.get('error', "?????녿뒗 ?ㅻ쪟"),
            "message": status_data.get('message', '')
        }

if __name__ == "__main__":
    target_port = 8007
    
    # 以묐났 ?꾨줈?몄뒪 醫낅즺
    killed_pids = port_manager.kill_duplicate_processes(target_port)
    if killed_pids:
        print(f"?뵦 以묐났 ?꾨줈?몄뒪 {len(killed_pids)}媛?醫낅즺?? {killed_pids}")
        time.sleep(2)
    
    # ?ы듃 ?ъ슜 ?깅줉
    port_manager.register_port_usage(target_port)
    
    print("=" * 60)
    print("?? PassivBot Backtest Server")
    print(f"?뱤 ?쒕쾭 ?쒖옉: http://127.0.0.1:{target_port}")
    print(f"?뵩 ?ъ뒪泥댄겕: http://127.0.0.1:{target_port}/health")
    print(f"?뱴 API 臾몄꽌: http://127.0.0.1:{target_port}/docs")
    print("=" * 60)
    
    uvicorn.run(app, host="127.0.0.1", port=target_port)

