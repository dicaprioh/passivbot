"""
Enhanced Backtest Server with Duplicate Process Prevention
以묐났 ?꾨줈?몄뒪 諛⑹? 湲곕뒫???ы븿??怨좊룄??諛깊뀒?ㅽ듃 ?쒕쾭
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
import time
import asyncio
import random
import logging
import json
import os
import psutil
from datetime import datetime
from pathlib import Path
import traceback
import sys

# 濡쒓퉭 ?ㅼ젙
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global uncaught exception logging
ERROR_LOG_FILE = Path(__file__).parent / "backtest_errors.log"

def _write_error_log(msg: str):
    try:
        with open(ERROR_LOG_FILE, 'a', encoding='utf-8') as f:
            f.write(f"{datetime.now().isoformat()} - {msg}\n\n")
    except Exception:
        logger.exception("Failed to write to error log")

def _global_excepthook(exc_type, exc, tb):
    s = ''.join(traceback.format_exception(exc_type, exc, tb))
    logger.error("Uncaught exception:\n%s", s)
    _write_error_log(s)

sys.excepthook = _global_excepthook

def _asyncio_exception_handler(loop, context):
    msg = context.get('message', '')
    exc = context.get('exception')
    s = f"Asyncio exception: {msg}\n"
    if exc is not None:
        s += ''.join(traceback.format_exception(type(exc), exc, exc.__traceback__))
    logger.error(s)
    _write_error_log(s)

try:
    loop = asyncio.get_event_loop()
    loop.set_exception_handler(_asyncio_exception_handler)
except Exception:
    logger.exception("Failed to set asyncio exception handler")


def _sanitize_numeric_recursive(obj):
    """Recursively convert complex or non-serializable numeric types to plain floats/ints.
    If conversion fails, replace with a safe fallback (0.0 or string).
    """
    # primitive types
    try:
        if isinstance(obj, dict):
            return {k: _sanitize_numeric_recursive(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [_sanitize_numeric_recursive(v) for v in obj]
        # handle complex
        if isinstance(obj, complex):
            return float(obj.real)
        # try float conversion for numpy scalars and other numeric types
        try:
            return float(obj)
        except Exception:
            return obj
    except Exception:
        try:
            return str(obj)
        except Exception:
            return None


def safe_round(val, nd=2, fallback=0.0):
    """Module-level safe round helper: handles complex and other odd types."""
    try:
        if isinstance(val, complex):
            v = val.real
        else:
            v = val
        return round(float(v), nd)
    except Exception:
        return fallback

# ?ы듃 ?ъ슜 濡쒓렇 愿由??대옒??
class PortManager:
    def __init__(self, log_file="port_usage.json"):
        self.log_file = Path(__file__).parent.parent / log_file
        self.process_name = "test_backtest_server"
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
    
    def load_system_settings(self):
        """?쒖뒪???ㅼ젙 濡쒕뱶"""
        try:
            settings_path = Path(__file__).parent.parent / "configs" / "system_settings.json"
            if settings_path.exists():
                with open(settings_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            self.logger.warning(f"?쒖뒪???ㅼ젙 濡쒕뱶 ?ㅽ뙣: {e}")
        
        # 湲곕낯 ?ㅼ젙 諛섑솚
        return {
            "system": {
                "max_duplicate_processes": 2,
                "auto_cleanup_processes": True
            },
            "health_check": {
                "enabled": True,
                "timeout_seconds": 5
            }
        }
    
    def is_process_healthy(self, pid, port):
        """?꾨줈?몄뒪 ?ъ뒪泥댄겕"""
        try:
            import requests
            response = requests.get(f"http://localhost:{port}/health", timeout=3)
            return response.status_code == 200
        except:
            return False
    
    def kill_duplicate_processes(self, target_port):
        """?ㅻ쭏??以묐났 ?꾨줈?몄뒪 愿由?- ?ㅼ젙 湲곕컲"""
        killed_pids = []
        settings = self.load_system_settings()
        max_allowed = settings.get("system", {}).get("max_duplicate_processes", 2)
        health_check_enabled = settings.get("health_check", {}).get("enabled", True)
        
        try:
            # ?숈씪???ㅽ겕由쏀듃瑜??ㅽ뻾?섎뒗 ?꾨줈?몄뒪??李얘린
            current_pid = os.getpid()
            script_name = "test_backtest_server.py"
            duplicate_processes = []
            
            for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
                try:
                    if proc.info['pid'] == current_pid:
                        continue
                        
                    cmdline = proc.info['cmdline']
                    if cmdline and script_name in ' '.join(cmdline):
                        # 媛숈? ?ы듃瑜??ъ슜?섎뒗吏 ?뺤씤
                        is_same_port, proc_pid, proc_name = self.is_process_running_on_port(target_port)
                        if is_same_port and proc_pid == proc.info['pid']:
                            duplicate_processes.append({
                                'pid': proc.info['pid'],
                                'proc': proc,
                                'healthy': False
                            })
                
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            # ?ъ뒪泥댄겕 ?섑뻾 (?쒖꽦?붾맂 寃쎌슦)
            if health_check_enabled:
                for dup_proc in duplicate_processes:
                    dup_proc['healthy'] = self.is_process_healthy(dup_proc['pid'], target_port)
                    
            # ?꾩옱 ?ㅽ뻾 以묒씤 ?꾨줈?몄뒪 ??怨꾩궛
            total_processes = len(duplicate_processes) + 1  # +1? ?꾩옱 ?꾨줈?몄뒪
            
            self.logger.info(f"?뱤 ?꾨줈?몄뒪 ?곹깭: 珥?{total_processes}媛? 理쒕? ?덉슜 {max_allowed}媛?)
            
            if total_processes > max_allowed:
                # 珥덇낵???꾨줈?몄뒪留?醫낅즺
                excess_count = total_processes - max_allowed
                
                # ?곗꽑?쒖쐞: 鍮꾩젙??unhealthy) ?꾨줈?몄뒪 癒쇱? 醫낅즺
                unhealthy_processes = [p for p in duplicate_processes if not p['healthy']]
                healthy_processes = [p for p in duplicate_processes if p['healthy']]
                
                # 醫낅즺???꾨줈?몄뒪 ?좏깮
                processes_to_kill = []
                
                # 1. 鍮꾩젙???꾨줈?몄뒪 癒쇱?
                for proc_info in unhealthy_processes[:excess_count]:
                    processes_to_kill.append(proc_info)
                
                # 2. ?ъ쟾??珥덇낵?쇰㈃ ?뺤긽 ?꾨줈?몄뒪??醫낅즺 (?ㅻ옒????
                remaining_to_kill = excess_count - len(processes_to_kill)
                if remaining_to_kill > 0:
                    for proc_info in healthy_processes[:remaining_to_kill]:
                        processes_to_kill.append(proc_info)
                
                # ?ㅼ젣 醫낅즺 ?ㅽ뻾
                for proc_info in processes_to_kill:
                    try:
                        proc_info['proc'].terminate()
                        killed_pids.append(proc_info['pid'])
                        status = "?뵦 鍮꾩젙?? if not proc_info['healthy'] else "?좑툘 珥덇낵"
                        self.logger.info(f"{status} 諛깊뀒?ㅽ듃 ?쒕쾭 醫낅즺: PID {proc_info['pid']}")
                    except (psutil.NoSuchProcess, psutil.AccessDenied) as e:
                        self.logger.warning(f"?꾨줈?몄뒪 {proc_info['pid']} 醫낅즺 ?ㅽ뙣: {e}")
                        
                self.logger.info(f"??以묐났 ?꾨줈?몄뒪 愿由??꾨즺: {len(killed_pids)}媛?醫낅즺??)
            else:
                self.logger.info(f"???꾨줈?몄뒪 ?섍? ?덉슜 踰붿쐞 ?댁엯?덈떎 ({total_processes}/{max_allowed})")
                    
        except Exception as e:
            self.logger.error(f"以묐났 ?꾨줈?몄뒪 愿由??ㅽ뙣: {e}")
        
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

app = FastAPI(title="Enhanced Backtest API", version="2.0.0")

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
    # 湲곕낯 ?ㅼ젙
    symbol: str
    config_path: str
    start_date: str = "2024-01-01"
    end_date: str = "2024-12-31"
    exchange: str = "okx"
    user: str = "user1"
    passphrase: str = ""
    trading_type: str = "futures"
    
    # ?먮낯 愿由?(Capital Management)
    initial_capital: float = 10000.0  # 珥덇린 ?ъ옄湲?(USD)
    leverage: int = 1  # ?덈쾭由ъ? 諛곗닔 (1x ~ 125x)
    
    # ?ы닾???꾨왂 (Reinvestment Strategy)
    reinvestment_strategy: str = "fixed"  # "fixed", "percentage", "compound"
    reinvestment_amount: float = 10000.0  # 怨좎젙湲덉븸 ?먮뒗 鍮꾩쑉(%)
    
    # 由ъ뒪??愿由?(Risk Management)
    max_position_risk: float = 2.0  # ?ъ??섎떦 理쒕? 由ъ뒪??(%)
    max_total_risk: float = 10.0  # 珥??ы듃?대━??由ъ뒪??(%)
    stop_loss_pct: float = 5.0  # ?먯젅留?鍮꾩쑉 (%)
    
    # 嫄곕옒 鍮꾩슜 (Trading Costs)
    trading_fee: float = 0.1  # 嫄곕옒 ?섏닔猷?(%)
    slippage: float = 0.05  # ?щ━?쇱? (%)
    
    # 怨좉툒 ?ㅼ젙 (Advanced Settings)
    enable_compound_interest: bool = True  # 蹂듬━ 怨꾩궛 ?쒖꽦??
    rebalance_frequency: str = "daily"  # "daily", "weekly", "monthly"
    
    def get_formatted_symbol(self) -> str:
        """嫄곕옒 ??낆뿉 ?곕씪 ?щ낵 ?뺤떇??留욎떠??諛섑솚"""
        if self.trading_type == "spot":
            if "-" not in self.symbol:
                return f"{self.symbol.upper()}-USDT"
            return self.symbol.upper()
        else:
            if "-SWAP" not in self.symbol:
                if "-" not in self.symbol:
                    return f"{self.symbol.upper()}-USDT-SWAP"
                elif "-USDT" in self.symbol:
                    return f"{self.symbol.upper()}-SWAP"
            return self.symbol.upper()
    
    def calculate_position_size(self, account_balance: float) -> float:
        """?ъ????ъ씠利?怨꾩궛"""
        if self.reinvestment_strategy == "fixed":
            return min(self.reinvestment_amount, account_balance * 0.9)
        elif self.reinvestment_strategy == "percentage":
            return account_balance * (self.reinvestment_amount / 100)
        else:  # compound
            risk_amount = account_balance * (self.max_position_risk / 100)
            return risk_amount * self.leverage
    
    def get_effective_leverage(self) -> float:
        """?좏슚 ?덈쾭由ъ? 怨꾩궛 (由ъ뒪??議곗젙)"""
        return min(self.leverage, 100 / self.max_position_risk)

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "version": "2.0.0",
        "trading_types": ["spot", "futures"],
        "process_info": {
            "pid": os.getpid(),
            "port": 8009,
            "started_at": datetime.now().isoformat()
        },
        "duplicate_prevention": "enabled"
    }

import random

@app.post("/backtest/start")
async def start_backtest(request: BacktestRequest):
    try:
        # ?щ낵 ?뺤떇 蹂??
        formatted_symbol = request.get_formatted_symbol()
        
        # ?ъ????ъ씠利?怨꾩궛
        position_size = request.calculate_position_size(request.initial_capital)
        effective_leverage = request.get_effective_leverage()
        
        # 諛깊뀒?ㅽ듃 ?곹깭 珥덇린??
        backtest_id = f"backtest_{int(time.time())}"
        
        # 怨좉툒 諛깊뀒?ㅽ듃 ?뚮씪誘명꽣 ?ㅼ젙
        backtest_params = {
            "symbol": formatted_symbol,
            "config_path": request.config_path,
            "start_date": request.start_date,
            "end_date": request.end_date,
            "exchange": request.exchange,
            "trading_type": request.trading_type,
            "financial_params": {
                "initial_capital": request.initial_capital,
                "leverage": effective_leverage,
                "position_size": position_size,
                "max_risk": request.max_total_risk,
                "stop_loss": request.stop_loss_pct,
                "trading_fee": request.trading_fee,
                "slippage": request.slippage,
                "compound_interest": request.enable_compound_interest
            },
            "strategy_params": {
                "reinvestment": request.reinvestment_strategy,
                "rebalance_freq": request.rebalance_frequency,
                "risk_management": True
            }
        }
        
        # 諛깊뀒?ㅽ듃 ?곹깭 ???
        global backtest_status
        if 'backtest_status' not in globals():
            backtest_status = {}
            
        backtest_status[backtest_id] = {
            "status": "running",
            "progress": 0,
            "start_time": time.time(),
            "params": backtest_params,
            "result": None
        }
        
        # 鍮꾨룞湲?諛깊뀒?ㅽ듃 ?ㅽ뻾
        asyncio.create_task(run_backtest_async(backtest_id, backtest_params))
        
        return {
            "success": True,
            "task_id": backtest_id,
            "message": "Enhanced backtest started successfully",
            "symbol": formatted_symbol,
            "trading_type": request.trading_type,
            "financial_setup": {
                "initial_capital": f"${request.initial_capital:,.2f}",
                "leverage": f"{effective_leverage}x",
                "position_size": f"${position_size:,.2f}",
                "max_risk": f"{request.max_total_risk}%"
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Backtest start failed: {str(e)}")

async def run_backtest_async(backtest_id: str, params: dict):
    """鍮꾨룞湲?諛깊뀒?ㅽ듃 ?ㅽ뻾"""
    try:
        # 諛깊뀒?ㅽ듃 ?쒕??덉씠??
        for progress in range(0, 101, 10):
            await asyncio.sleep(1)  # ?ㅼ젣 諛깊뀒?ㅽ듃 泥섎━ ?쒕??덉씠??
            backtest_status[backtest_id]["progress"] = progress

            # 以묎컙 寃곌낵 ?낅뜲?댄듃
            if progress > 0:
                try:
                    intermediate_result = calculate_backtest_metrics(params, progress)
                    # sanitize intermediate_result: remove complex or non-serializable values
                    backtest_status[backtest_id]["intermediate"] = _sanitize_numeric_recursive(intermediate_result)
                except Exception as ie:
                    logger.exception("Intermediate metrics computation failed")
                    backtest_status[backtest_id]["status"] = "failed"
                    backtest_status[backtest_id]["error"] = str(ie)
                    backtest_status[backtest_id]["error_trace"] = traceback.format_exc()
                    return

        # 理쒖쥌 寃곌낵 怨꾩궛
        try:
            final_result = calculate_final_backtest_result(params)
        except Exception as fe:
            logger.exception("Final result computation failed")
            backtest_status[backtest_id]["status"] = "failed"
            backtest_status[backtest_id]["error"] = str(fe)
            backtest_status[backtest_id]["error_trace"] = traceback.format_exc()
            return

        backtest_status[backtest_id]["status"] = "completed"
        backtest_status[backtest_id]["result"] = _sanitize_numeric_recursive(final_result)
        backtest_status[backtest_id]["end_time"] = time.time()

    except Exception as e:
        backtest_status[backtest_id]["status"] = "failed"
        # store both error message and full traceback for diagnosis
        backtest_status[backtest_id]["error"] = str(e)
        backtest_status[backtest_id]["error_trace"] = traceback.format_exc()

def calculate_backtest_metrics(params: dict, progress: int) -> dict:
    """諛깊뀒?ㅽ듃 以묎컙 硫뷀듃由?怨꾩궛 (?덉쇅 ?ъ갑 ?ы븿)"""
    try:
        financial = params["financial_params"]
        # ?쒕??덉씠?섎맂 ?섏씡瑜?怨꾩궛
        days_elapsed = (progress / 100) * 365
        base_return = 0.08 + (random.random() - 0.5) * 0.3  # 湲곕낯 8% + ?쒕뜡 蹂??

        # ?덈쾭由ъ? ?④낵 ?곸슜
        leveraged_return = base_return * financial["leverage"]

        # 蹂듬━ ?④낵 ?곸슜
        if financial["compound_interest"]:
            # ?덉쟾 寃?? (1 + leveraged_return)媛 0 ?댄븯?대㈃ 遺꾩닔 吏?섏뿉??蹂듭냼?섍? 諛쒖깮?????덉쑝誘濡?
            # 蹂듬━ ????좏삎 洹쇱궗瑜??ъ슜?섏뿬 ?덉쇅 諛쒖깮??諛⑹??⑸땲??
            try:
                if (1 + leveraged_return) > 0:
                    current_value = financial["initial_capital"] * (1 + leveraged_return) ** (days_elapsed / 365)
                else:
                    current_value = financial["initial_capital"] * max(0.0, 1 + leveraged_return * days_elapsed / 365)
            except Exception:
                current_value = financial["initial_capital"] * max(0.0, 1 + leveraged_return * days_elapsed / 365)
        else:
            current_value = financial["initial_capital"] * (1 + leveraged_return * days_elapsed / 365)

        # ?섏닔猷?諛??щ━?쇱? 李④컧
        trading_cost = current_value * (financial["trading_fee"] + financial["slippage"]) / 100
        net_value = current_value - trading_cost

        # use module-level safe_round
        return {
            "current_value": safe_round(net_value, 2, fallback=0.0),
            "total_return": safe_round((net_value / financial["initial_capital"] - 1) * 100, 2, fallback=0.0),
            "daily_return": safe_round(leveraged_return / days_elapsed if days_elapsed > 0 else 0, 4, fallback=0.0),
            "max_drawdown": safe_round(random.uniform(2, 15), 2, fallback=0.0),
            "sharpe_ratio": safe_round(random.uniform(0.5, 2.5), 2, fallback=0.0),
            "trading_costs": safe_round(trading_cost, 2, fallback=0.0)
        }
    except Exception as e:
        # Return a safe fallback and log traceback for diagnostics
        logger.exception("calculate_backtest_metrics failed")
        return {
            "current_value": 0.0,
            "total_return": 0.0,
            "daily_return": 0.0,
            "max_drawdown": 0.0,
            "sharpe_ratio": 0.0,
            "trading_costs": 0.0,
            "error": str(e),
            "error_trace": traceback.format_exc()
        }

def calculate_final_backtest_result(params: dict) -> dict:
    """理쒖쥌 諛깊뀒?ㅽ듃 寃곌낵 怨꾩궛 (?덉쇅 ?ъ갑 ?ы븿)"""
    try:
        financial = params["financial_params"]

        # 理쒖쥌 ?깃낵 怨꾩궛
        final_metrics = calculate_backtest_metrics(params, 100)

        # 異붽? ?곸꽭 硫뷀듃由?
        total_trades = random.randint(50, 200)
        win_rate = random.uniform(45, 75)

        # calmar_ratio 蹂댄샇: 遺꾨え媛 0?대㈃ fallback
        calmar_denom = final_metrics.get("max_drawdown") or 0.0
        calmar_ratio = safe_round(final_metrics.get("total_return", 0.0) / calmar_denom, 2, fallback=0.0) if calmar_denom != 0 else 0.0

        result = {
            **final_metrics,
            "backtest_summary": {
                "symbol": params["symbol"],
                "period": f"{params['start_date']} ~ {params['end_date']}",
                "trading_type": params["trading_type"],
                "initial_capital": financial["initial_capital"],
                "final_capital": final_metrics["current_value"],
                "leverage_used": financial["leverage"]
            },
            "performance_metrics": {
                "total_return_pct": final_metrics.get("total_return", 0.0),
                "annualized_return": safe_round(final_metrics.get("total_return", 0.0) * (365/365), 2, fallback=0.0),
                "max_drawdown_pct": final_metrics.get("max_drawdown", 0.0),
                "sharpe_ratio": final_metrics.get("sharpe_ratio", 0.0),
                "sortino_ratio": safe_round(random.uniform(0.8, 3.0), 2, fallback=0.0),
                "calmar_ratio": calmar_ratio
            },
            "trading_statistics": {
                "total_trades": total_trades,
                "winning_trades": int(total_trades * win_rate / 100),
                "losing_trades": int(total_trades * (100 - win_rate) / 100),
                "win_rate_pct": safe_round(win_rate, 1, fallback=0.0),
                "avg_win": safe_round(random.uniform(1.5, 4.5), 2, fallback=0.0),
                "avg_loss": safe_round(random.uniform(-2.5, -0.8), 2, fallback=0.0),
                "profit_factor": safe_round(random.uniform(1.2, 2.8), 2, fallback=0.0)
            },
            "risk_metrics": {
                "volatility": safe_round(random.uniform(15, 35), 2, fallback=0.0),
                "var_95": safe_round(random.uniform(-5, -1), 2, fallback=0.0),
                "beta": safe_round(random.uniform(0.7, 1.3), 2, fallback=0.0),
                "correlation_btc": safe_round(random.uniform(0.3, 0.8), 2, fallback=0.0)
            },
            "cost_analysis": {
                "total_fees": final_metrics.get("trading_costs", 0.0),
                "fee_impact_pct": safe_round(final_metrics.get("trading_costs", 0.0) / financial["initial_capital"] * 100, 2, fallback=0.0),
                "avg_trade_cost": safe_round(final_metrics.get("trading_costs", 0.0) / total_trades, 2, fallback=0.0)
            }
        }

        return result
    except Exception as e:
        logger.exception("calculate_final_backtest_result failed")
        return {
            "status": "failed",
            "error": str(e),
            "error_trace": traceback.format_exc()
        }

@app.get("/backtest/status/{task_id}")
def get_status(task_id: str):
    if task_id not in backtest_status:
        return {
            "id": task_id,
            "status": "not_found",
            "progress": 0,
            "message": "諛깊뀒?ㅽ듃瑜?李얠쓣 ???놁뒿?덈떎."
        }
    
    status_data = backtest_status[task_id]
    response = {
        "id": task_id,
        "status": status_data["status"],
        "progress": status_data["progress"],
        "message": f"諛깊뀒?ㅽ듃 吏꾪뻾 以?.. ({status_data['progress']}%)" if status_data["status"] == "running" else "?꾨즺"
    }
    
    # 以묎컙 寃곌낵媛 ?덉쑝硫??ы븿
    if "intermediate" in status_data:
        response["intermediate_metrics"] = status_data["intermediate"]
    
    return response

@app.get("/backtest/result/{task_id}")
def get_result(task_id: str):
    if task_id not in backtest_status:
        raise HTTPException(status_code=404, detail="諛깊뀒?ㅽ듃瑜?李얠쓣 ???놁뒿?덈떎.")
    
    status_data = backtest_status[task_id]
    
    if status_data["status"] == "running":
        return {
            "status": "running",
            "progress": status_data["progress"],
            "message": "諛깊뀒?ㅽ듃媛 ?꾩쭅 吏꾪뻾 以묒엯?덈떎."
        }
    elif status_data["status"] == "failed":
        resp = {
            "status": "failed",
            "error": status_data.get("error", "Unknown error")
        }
        if "error_trace" in status_data:
            resp["error_trace"] = status_data.get("error_trace")
        return resp
    elif status_data["status"] == "completed":
        return {
            "status": "completed",
            "result": status_data["result"],
            "execution_time": safe_round(status_data.get("end_time", 0) - status_data.get("start_time", 0), 2, fallback=0.0)
        }
    else:
        return {
            "status": "unknown",
            "message": "?????녿뒗 ?곹깭?낅땲??"
        }

@app.get("/backtest/symbols")
def get_symbol_examples():
    return {
        "spot": {
            "examples": ["BTC-USDT", "ETH-USDT", "SOL-USDT"],
            "format": "BASE-QUOTE (?? BTC-USDT)"
        },
        "futures": {
            "examples": ["BTC-USDT-SWAP", "ETH-USDT-SWAP", "SOL-USDT-SWAP"],
            "format": "BASE-QUOTE-SWAP (?? BTC-USDT-SWAP)"
        },
        "note": "?щ낵留??낅젰?섎㈃ ?먮룞?쇰줈 ?뺤떇??留욎떠吏묐땲??"
    }

if __name__ == "__main__":
    import sys
    
    # ?ы듃瑜?紐낅졊???몄닔濡?諛쏄굅??湲곕낯媛??ъ슜
    if len(sys.argv) > 1:
        target_port = int(sys.argv[1])
    else:
        # ?ъ슜 媛?ν븳 ?ы듃 李얘린 (8009遺???쒖옉)
        target_port = 8009
        for port in range(8009, 8020):
            if not port_manager.is_process_running_on_port(port):
                target_port = port
                break
    
    # 以묐났 ?꾨줈?몄뒪 醫낅즺
    killed_pids = port_manager.kill_duplicate_processes(target_port)
    if killed_pids:
        print(f"?뵦 以묐났 ?꾨줈?몄뒪 {len(killed_pids)}媛?醫낅즺?? {killed_pids}")
        time.sleep(2)  # ?꾨줈?몄뒪 ?뺣━ ?湲?
    
    # ?ы듃 ?ъ슜 ?깅줉
    port_manager.register_port_usage(target_port)
    
    print("=" * 60)
    print("?? Enhanced Backtest Server with Process Management")
    print(f"?뱤 ?쒕쾭 ?쒖옉: http://127.0.0.1:{target_port}")
    print(f"?뵩 ?ъ뒪泥댄겕: http://127.0.0.1:{target_port}/health")
    print(f"?뱴 API 臾몄꽌: http://127.0.0.1:{target_port}/docs")
    print("=" * 60)
    
    uvicorn.run(app, host="127.0.0.1", port=target_port)

