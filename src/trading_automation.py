#!/usr/bin/env python3
"""
Trading Automation System with Config Selection
Integrates configs_utils.py for automated trading workflows including:
- Intelligent config selection based on backtest performance
- Paper trading automation
- Continuous backtesting and optimization
- Performance monitoring and config rotation
"""

import sys
import json
import time
import asyncio
import logging
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict

# Add repo root to path
repo_root = Path(__file__).parent.parent
sys.path.insert(0, str(repo_root))

from ui.configs_utils import (
    norm_cfg_id,
    load_enabled_configs,
    save_enabled_configs,
    load_enabled_metadata
)

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

@dataclass
class ConfigPerformance:
    """Track performance metrics for each config"""
    config_id: str
    win_rate: float
    total_return: float
    sharpe_ratio: float
    max_drawdown: float
    num_trades: int
    last_backtest: str
    enabled: bool = False
    paper_trading: bool = False
    live_trading: bool = False

@dataclass
class TradingSession:
    """Track active trading sessions"""
    config_id: str
    session_type: str  # 'paper', 'live', 'backtest'
    start_time: str
    symbol: str
    initial_capital: float
    current_capital: float
    active: bool = True

class TradingAutomationManager:
    """Main class for trading automation with intelligent config selection"""
    
    def __init__(self, base_dir: Path = None):
        self.base_dir = base_dir or repo_root
        self.configs_dir = self.base_dir / "configs"
        self.logs_dir = self.base_dir / "logs"
        self.backtests_dir = self.logs_dir / "backtests"
        self.enabled_configs_path = self.configs_dir / "enabled_configs.json"
        self.performance_db_path = self.logs_dir / "config_performance.json"
        self.trading_sessions_path = self.logs_dir / "trading_sessions.json"
        
        # Ensure directories exist
        for dir_path in [self.logs_dir, self.backtests_dir]:
            dir_path.mkdir(parents=True, exist_ok=True)
        
        # Performance tracking
        self.performance_db: Dict[str, ConfigPerformance] = {}
        self.trading_sessions: List[TradingSession] = []
        
        self._load_performance_db()
        self._load_trading_sessions()

    def _load_performance_db(self):
        """Load config performance database"""
        if self.performance_db_path.exists():
            try:
                with open(self.performance_db_path, 'r') as f:
                    data = json.load(f)
                    self.performance_db = {
                        k: ConfigPerformance(**v) for k, v in data.items()
                    }
                logger.info(f"Loaded performance data for {len(self.performance_db)} configs")
            except Exception as e:
                logger.error(f"Error loading performance DB: {e}")
                self.performance_db = {}

    def _save_performance_db(self):
        """Save config performance database"""
        try:
            data = {k: asdict(v) for k, v in self.performance_db.items()}
            with open(self.performance_db_path, 'w') as f:
                json.dump(data, f, indent=2)
            logger.info(f"Saved performance data for {len(self.performance_db)} configs")
        except Exception as e:
            logger.error(f"Error saving performance DB: {e}")

    def _load_trading_sessions(self):
        """Load active trading sessions"""
        if self.trading_sessions_path.exists():
            try:
                with open(self.trading_sessions_path, 'r') as f:
                    data = json.load(f)
                    self.trading_sessions = [TradingSession(**session) for session in data]
                logger.info(f"Loaded {len(self.trading_sessions)} trading sessions")
            except Exception as e:
                logger.error(f"Error loading trading sessions: {e}")
                self.trading_sessions = []

    def _save_trading_sessions(self):
        """Save trading sessions"""
        try:
            data = [asdict(session) for session in self.trading_sessions]
            with open(self.trading_sessions_path, 'w') as f:
                json.dump(data, f, indent=2)
            logger.info(f"Saved {len(self.trading_sessions)} trading sessions")
        except Exception as e:
            logger.error(f"Error saving trading sessions: {e}")

    def discover_configs(self) -> List[str]:
        """Discover all available config files"""
        config_files = list(self.configs_dir.glob("*.json"))
        exclude_files = {"enabled_configs.json", "exchange_settings.json", "system_settings.json"}
        
        configs = []
        for config_file in config_files:
            if config_file.name not in exclude_files:
                config_id = norm_cfg_id(config_file.name)
                configs.append(config_id)
        
        logger.info(f"Discovered {len(configs)} trading configs")
        return configs

    def analyze_backtest_results(self) -> Dict[str, ConfigPerformance]:
        """Analyze backtest results and update performance database"""
        backtest_index_path = self.backtests_dir / "index.json"
        
        if not backtest_index_path.exists():
            logger.warning("No backtest index found")
            return {}
        
        try:
            with open(backtest_index_path, 'r') as f:
                backtest_index = json.load(f)
        except Exception as e:
            logger.error(f"Error reading backtest index: {e}")
            return {}
        
        # Group results by config
        config_results = {}
        for result in backtest_index:
            config_id = result.get('config_id', 'unknown')
            if config_id not in config_results:
                config_results[config_id] = []
            config_results[config_id].append(result)
        
        # Calculate performance metrics for each config
        updated_configs = {}
        for config_id, results in config_results.items():
            if not results:
                continue
            
            # Calculate aggregated metrics
            win_rates = [r.get('win_rate', 0) for r in results if r.get('win_rate')]
            returns = []
            
            for r in results:
                initial = r.get('initial_capital', 1000)
                final = r.get('final_capital', initial)
                if initial > 0:
                    returns.append((final - initial) / initial)
            
            if win_rates and returns:
                avg_win_rate = sum(win_rates) / len(win_rates)
                avg_return = sum(returns) / len(returns)
                
                # Simple Sharpe ratio approximation (return / volatility)
                return_volatility = (sum((r - avg_return) ** 2 for r in returns) / len(returns)) ** 0.5
                sharpe_ratio = avg_return / return_volatility if return_volatility > 0 else 0
                
                # Max drawdown (simplified)
                max_drawdown = min(returns) if returns else 0
                
                performance = ConfigPerformance(
                    config_id=config_id,
                    win_rate=avg_win_rate,
                    total_return=avg_return,
                    sharpe_ratio=sharpe_ratio,
                    max_drawdown=abs(max_drawdown),
                    num_trades=len(results),
                    last_backtest=datetime.now().isoformat(),
                    enabled=config_id in load_enabled_configs(str(self.enabled_configs_path))
                )
                
                self.performance_db[config_id] = performance
                updated_configs[config_id] = performance
        
        self._save_performance_db()
        logger.info(f"Updated performance data for {len(updated_configs)} configs")
        return updated_configs

    def select_top_configs(self, criteria: str = "sharpe", top_n: int = 5) -> List[str]:
        """Select top performing configs based on criteria"""
        if not self.performance_db:
            logger.warning("No performance data available for config selection")
            return []
        
        # Sort configs by selected criteria
        if criteria == "sharpe":
            sorted_configs = sorted(
                self.performance_db.items(),
                key=lambda x: x[1].sharpe_ratio,
                reverse=True
            )
        elif criteria == "win_rate":
            sorted_configs = sorted(
                self.performance_db.items(),
                key=lambda x: x[1].win_rate,
                reverse=True
            )
        elif criteria == "return":
            sorted_configs = sorted(
                self.performance_db.items(),
                key=lambda x: x[1].total_return,
                reverse=True
            )
        else:
            logger.error(f"Unknown criteria: {criteria}")
            return []
        
        # Filter configs with minimum performance thresholds
        min_win_rate = 0.55  # 55% win rate minimum
        min_trades = 10      # At least 10 trades for statistical significance
        
        filtered_configs = []
        for config_id, perf in sorted_configs:
            if (perf.win_rate >= min_win_rate and 
                perf.num_trades >= min_trades and 
                perf.total_return > 0):
                filtered_configs.append(config_id)
        
        top_configs = filtered_configs[:top_n]
        logger.info(f"Selected top {len(top_configs)} configs by {criteria}: {top_configs}")
        return top_configs

    def enable_top_configs(self, criteria: str = "sharpe", top_n: int = 5) -> bool:
        """Automatically enable top performing configs"""
        top_configs = self.select_top_configs(criteria, top_n)
        
        if not top_configs:
            logger.warning("No configs meet the performance criteria")
            return False
        
        success = save_enabled_configs(str(self.enabled_configs_path), top_configs)
        
        if success:
            # Update performance DB to mark configs as enabled
            for config_id in self.performance_db:
                self.performance_db[config_id].enabled = config_id in top_configs
            self._save_performance_db()
            
            logger.info(f"Enabled {len(top_configs)} top performing configs")
            return True
        else:
            logger.error("Failed to save enabled configs")
            return False

    def start_paper_trading(self, config_id: str, symbol: str = "BTCUSDT", 
                           initial_capital: float = 1000.0) -> bool:
        """Start paper trading session for a config"""
        # Check if config is already in paper trading
        for session in self.trading_sessions:
            if (session.config_id == config_id and 
                session.session_type == "paper" and 
                session.active):
                logger.warning(f"Config {config_id} already in paper trading")
                return False
        
        # Create new trading session
        session = TradingSession(
            config_id=config_id,
            session_type="paper",
            start_time=datetime.now().isoformat(),
            symbol=symbol,
            initial_capital=initial_capital,
            current_capital=initial_capital
        )
        
        self.trading_sessions.append(session)
        self._save_trading_sessions()
        
        # Update performance DB
        if config_id in self.performance_db:
            self.performance_db[config_id].paper_trading = True
            self._save_performance_db()
        
        logger.info(f"Started paper trading for {config_id} on {symbol}")
        return True

    def stop_paper_trading(self, config_id: str) -> bool:
        """Stop paper trading session for a config"""
        for session in self.trading_sessions:
            if (session.config_id == config_id and 
                session.session_type == "paper" and 
                session.active):
                session.active = False
                self._save_trading_sessions()
                
                # Update performance DB
                if config_id in self.performance_db:
                    self.performance_db[config_id].paper_trading = False
                    self._save_performance_db()
                
                logger.info(f"Stopped paper trading for {config_id}")
                return True
        
        logger.warning(f"No active paper trading session found for {config_id}")
        return False

    def run_automated_backtest(self, config_id: str, symbol: str = "BTCUSDT") -> bool:
        """Run automated backtest for a specific config"""
        logger.info(f"Starting automated backtest for {config_id} on {symbol}")
        
        # This would integrate with your existing backtest system
        # For now, simulate a backtest result
        import random
        
        # Simulate backtest execution time
        time.sleep(2)
        
        # Simulate backtest results
        initial_capital = 1000.0
        final_capital = initial_capital * (0.9 + random.random() * 0.4)  # 90% to 130% return
        win_rate = 0.4 + random.random() * 0.4  # 40% to 80% win rate
        
        # Save backtest result
        result = {
            "task_id": f"auto_{config_id}_{int(time.time())}",
            "config_id": config_id,
            "symbol": symbol,
            "server": "automated",
            "initial_capital": initial_capital,
            "final_capital": final_capital,
            "win_rate": win_rate,
            "saved_at": datetime.now().isoformat(),
            "status": "completed"
        }
        
        # Save to backtest results
        result_file = self.backtests_dir / f"{result['task_id']}.json"
        with open(result_file, 'w') as f:
            json.dump(result, f, indent=2)
        
        # Update index
        index_path = self.backtests_dir / "index.json"
        index_data = []
        if index_path.exists():
            with open(index_path, 'r') as f:
                index_data = json.load(f)
        
        index_data.append(result)
        with open(index_path, 'w') as f:
            json.dump(index_data, f, indent=2)
        
        logger.info(f"Completed backtest for {config_id}: {win_rate:.1%} win rate, {final_capital:.2f} final capital")
        return True

    def run_continuous_optimization(self, interval_hours: int = 24):
        """Run continuous optimization cycle"""
        logger.info(f"Starting continuous optimization cycle (every {interval_hours} hours)")
        
        while True:
            try:
                logger.info("=== Starting Optimization Cycle ===")
                
                # 1. Discover available configs
                all_configs = self.discover_configs()
                
                # 2. Run backtests for configs that need updating
                enabled_configs = load_enabled_configs(str(self.enabled_configs_path))
                
                for config_id in enabled_configs:
                    logger.info(f"Running backtest for enabled config: {config_id}")
                    self.run_automated_backtest(config_id)
                
                # 3. Analyze results and update performance
                self.analyze_backtest_results()
                
                # 4. Select and enable top performing configs
                self.enable_top_configs(criteria="sharpe", top_n=5)
                
                # 5. Start paper trading for newly enabled configs
                newly_enabled = load_enabled_configs(str(self.enabled_configs_path))
                for config_id in newly_enabled:
                    # Check if not already in paper trading
                    in_paper_trading = any(
                        s.config_id == config_id and s.session_type == "paper" and s.active
                        for s in self.trading_sessions
                    )
                    
                    if not in_paper_trading:
                        self.start_paper_trading(config_id)
                
                logger.info("=== Optimization Cycle Complete ===")
                
                # Wait for next cycle
                time.sleep(interval_hours * 3600)
                
            except KeyboardInterrupt:
                logger.info("Stopping continuous optimization")
                break
            except Exception as e:
                logger.error(f"Error in optimization cycle: {e}")
                time.sleep(300)  # Wait 5 minutes before retrying

    def get_status_report(self) -> Dict:
        """Get comprehensive status report"""
        enabled_configs = load_enabled_configs(str(self.enabled_configs_path))
        
        # Active trading sessions
        active_sessions = [s for s in self.trading_sessions if s.active]
        paper_sessions = [s for s in active_sessions if s.session_type == "paper"]
        
        # Performance summary
        total_configs = len(self.performance_db)
        profitable_configs = len([p for p in self.performance_db.values() if p.total_return > 0])
        
        status = {
            "timestamp": datetime.now().isoformat(),
            "configs": {
                "total_discovered": len(self.discover_configs()),
                "total_analyzed": total_configs,
                "profitable": profitable_configs,
                "enabled": len(enabled_configs),
                "enabled_list": enabled_configs
            },
            "trading_sessions": {
                "total_active": len(active_sessions),
                "paper_trading": len(paper_sessions),
                "paper_configs": [s.config_id for s in paper_sessions]
            },
            "performance": {
                "top_performers": self.select_top_configs("sharpe", 3),
                "avg_win_rate": sum(p.win_rate for p in self.performance_db.values()) / total_configs if total_configs > 0 else 0,
                "avg_return": sum(p.total_return for p in self.performance_db.values()) / total_configs if total_configs > 0 else 0
            }
        }
        
        return status

def main():
    """Main function for trading automation"""
    print("?쨼 Trading Automation System")
    print("=" * 50)
    
    # Initialize automation manager
    automation = TradingAutomationManager()
    
    # Show current status
    status = automation.get_status_report()
    
    print(f"?뱤 System Status:")
    print(f"  Total configs: {status['configs']['total_discovered']}")
    print(f"  Analyzed configs: {status['configs']['total_analyzed']}")
    print(f"  Profitable configs: {status['configs']['profitable']}")
    print(f"  Currently enabled: {status['configs']['enabled']}")
    print(f"  Active paper trading: {status['trading_sessions']['paper_trading']}")
    
    print(f"\n?룇 Top Performers: {', '.join(status['performance']['top_performers'])}")
    print(f"?뱢 Average Win Rate: {status['performance']['avg_win_rate']:.1%}")
    print(f"?뮥 Average Return: {status['performance']['avg_return']:.1%}")
    
    # Demo operations
    print(f"\n?렞 Demo Operations:")
    
    # 1. Analyze existing backtest results
    print("1. Analyzing backtest results...")
    automation.analyze_backtest_results()
    
    # 2. Select and enable top configs
    print("2. Selecting top performing configs...")
    automation.enable_top_configs(criteria="sharpe", top_n=3)
    
    # 3. Start paper trading for enabled configs
    print("3. Starting paper trading sessions...")
    enabled = load_enabled_configs(str(automation.enabled_configs_path))
    for config_id in enabled[:2]:  # Start paper trading for top 2
        automation.start_paper_trading(config_id)
    
    # 4. Run sample backtest
    print("4. Running sample automated backtest...")
    if enabled:
        automation.run_automated_backtest(enabled[0])
    
    # Final status
    final_status = automation.get_status_report()
    print(f"\n?뱤 Final Status:")
    print(f"  Enabled configs: {final_status['configs']['enabled_list']}")
    print(f"  Paper trading: {final_status['trading_sessions']['paper_configs']}")
    
    print(f"\n?뮕 Next Steps:")
    print(f"  1. Run: automation.run_continuous_optimization() for 24/7 operation")
    print(f"  2. Integrate with your existing trading bots")
    print(f"  3. Set up alerts for performance monitoring")
    print(f"  4. Add risk management rules")

if __name__ == "__main__":
    main()
