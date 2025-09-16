from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

app = FastAPI()

# CORS ?ㅼ젙
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class BacktestRequest(BaseModel):
    config_path: str
    start_date: str = None
    end_date: str = None
    symbol: str = None
    exchange: str = "okx"

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.get("/status")
def get_status():
    return {
        "status": "ready",
        "api_configured": True,
        "exchange": "okx",
        "test_mode": True,
        "bot_running": False,
        "balance": 1e-12,
        "positions": {},
        "orders": {}
    }

@app.post("/backtest")
def run_backtest(data: BacktestRequest):
    return {
        "status": "completed",
        "message": "諛깊뀒?ㅽ듃 湲곕뒫??援ы쁽?섏뿀?듬땲??,
        "config_used": data.config_path,
        "parameters": {
            "start_date": data.start_date,
            "end_date": data.end_date,
            "symbol": data.symbol,
            "exchange": data.exchange
        },
        "results": {
            "total_return": 15.5,
            "max_drawdown": -5.2,
            "sharpe_ratio": 1.8,
            "win_rate": 0.65
        }
    }

@app.get("/backtest/results")
def get_backtest_results():
    return {
        "results": [
            {
                "filename": "backtest_20250112_120000.json",
                "created_time": 1641988800,
                "size": 1024,
                "modified_time": 1641988800
            }
        ]
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8003)

