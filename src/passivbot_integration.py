#!/usr/bin/env python3
"""
Passivbot Integration Layer for Trading Automation
Connects trading_automation.py with existing passivbot infrastructure
"""

import sys
import json
import subprocess
import asyncio
from pathlib import Path
from typing import Dict, List, Optional
import logging

# Add repo root to path
repo_root = Path(__file__).parent.parent
sys.path.insert(0, str(repo_root))

from src.trading_automation import TradingAutomationManager, ConfigPerformance
from ui.configs_utils import load_enabled_configs, save_enabled_configs

logger = logging.getLogger(__name__)

class PassivbotIntegration:
    """Integration layer between trading automation and passivbot"""
    
    def __init__(self):
        self.automation = TradingAutomationManager()
        self.base_dir = repo_root
        
    def run_passivbot_backtest(self, config_path: str, symbol: str = "BTCUSDT", 
                              days: int = 30) -> Optional[Dict]:
        """Run actual passivbot backtest"""
        try:
            # Construct backtest command for your existing system
            cmd = [
                sys.executable,
                "backtest.py",  # Your main backtest script
                "--config", config_path,
                "--symbol", symbol,
                "--days", str(days),
                "--output-json"  # Assuming JSON output option
            ]
            
            logger.info(f"Running backtest: {' '.join(cmd)}")
            
            # Run backtest process
            result = subprocess.run(
                cmd,
                cwd=self.base_dir,
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )
            
            if result.returncode == 0:
                # Parse backtest results
                try:
                    output_data = json.loads(result.stdout)
                    return output_data
                except json.JSONDecodeError:
                    logger.error("Failed to parse backtest JSON output")
                    return None
            else:
                logger.error(f"Backtest failed: {result.stderr}")
                return None
                
        except subprocess.TimeoutExpired:
            logger.error("Backtest timed out")
            return None
        except Exception as e:
            logger.error(f"Error running backtest: {e}")
            return None

    def start_passivbot_instance(self, config_path: str, symbol: str, 
                                mode: str = "paper") -> bool:
        """Start a passivbot trading instance"""
        try:
            cmd = [
                sys.executable,
                "start_bot.py",  # Your bot starter script
                "--config", config_path,
                "--symbol", symbol,
                "--mode", mode,
                "--daemon"  # Run as daemon
            ]
            
            logger.info(f"Starting bot: {' '.join(cmd)}")
            
            # Start bot process
            process = subprocess.Popen(
                cmd,
                cwd=self.base_dir,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            
            # Give it a moment to start
            import time
            time.sleep(2)
            
            # Check if process is still running
            if process.poll() is None:
                logger.info(f"Bot started successfully (PID: {process.pid})")
                return True
            else:
                logger.error("Bot failed to start or exited immediately")
                return False
                
        except Exception as e:
            logger.error(f"Error starting bot: {e}")
            return False

    def stop_passivbot_instance(self, config_id: str, symbol: str) -> bool:
        """Stop a specific passivbot instance"""
        try:
            # This would depend on your bot management system
            # Could use process management, API calls, or signal files
            
            cmd = [
                sys.executable,
                "stop_bot.py",  # Your bot stopper script
                "--config-id", config_id,
                "--symbol", symbol
            ]
            
            result = subprocess.run(cmd, cwd=self.base_dir, capture_output=True)
            
            if result.returncode == 0:
                logger.info(f"Stopped bot for {config_id} on {symbol}")
                return True
            else:
                logger.error(f"Failed to stop bot: {result.stderr}")
                return False
                
        except Exception as e:
            logger.error(f"Error stopping bot: {e}")
            return False

    def get_live_performance(self, config_id: str, symbol: str) -> Optional[Dict]:
        """Get live performance data from running bot"""
        try:
            # Read from bot's performance log or API
            performance_file = self.base_dir / "logs" / f"{config_id}_{symbol}_performance.json"
            
            if performance_file.exists():
                with open(performance_file, 'r') as f:
                    return json.load(f)
            else:
                logger.warning(f"No performance file found for {config_id} on {symbol}")
                return None
                
        except Exception as e:
            logger.error(f"Error reading live performance: {e}")
            return None

    def automated_config_rotation(self, evaluation_period_hours: int = 24,
                                 min_performance_threshold: float = 0.02) -> Dict:
        """Automated config rotation based on live performance"""
        logger.info("Starting automated config rotation...")
        
        results = {
            "rotated_configs": [],
            "kept_configs": [],
            "new_configs": [],
            "stopped_configs": []
        }
        
        # Get currently enabled configs
        enabled_configs = load_enabled_configs(str(self.automation.enabled_configs_path))
        
        # Evaluate each enabled config's recent performance
        underperforming_configs = []
        
        for config_id in enabled_configs:
            performance = self.get_live_performance(config_id, "BTCUSDT")
            
            if performance:
                # Check recent performance (simplified)
                recent_return = performance.get("recent_return", 0)
                
                if recent_return < min_performance_threshold:
                    underperforming_configs.append(config_id)
                    logger.warning(f"Config {config_id} underperforming: {recent_return:.2%}")
                else:
                    results["kept_configs"].append(config_id)
                    logger.info(f"Config {config_id} performing well: {recent_return:.2%}")
        
        # Find replacement configs
        if underperforming_configs:
            # Run fresh backtests on available configs
            all_configs = self.automation.discover_configs()
            unused_configs = [c for c in all_configs if c not in enabled_configs]
            
            replacement_candidates = []
            for config_id in unused_configs[:5]:  # Test top 5 unused configs
                config_path = self.base_dir / "configs" / f"{config_id}.json"
                if config_path.exists():
                    logger.info(f"Testing replacement candidate: {config_id}")
                    backtest_result = self.run_passivbot_backtest(str(config_path))
                    
                    if backtest_result:
                        # Evaluate backtest performance
                        win_rate = backtest_result.get("win_rate", 0)
                        total_return = backtest_result.get("total_return", 0)
                        
                        if win_rate > 0.6 and total_return > 0.05:  # 60% win rate, 5% return
                            replacement_candidates.append((config_id, total_return))
            
            # Sort by performance and select replacements
            replacement_candidates.sort(key=lambda x: x[1], reverse=True)
            
            # Perform rotation
            new_enabled = [c for c in enabled_configs if c not in underperforming_configs]
            
            for i, underperforming in enumerate(underperforming_configs):
                if i < len(replacement_candidates):
                    replacement_config = replacement_candidates[i][0]
                    
                    # Stop underperforming bot
                    self.stop_passivbot_instance(underperforming, "BTCUSDT")
                    results["stopped_configs"].append(underperforming)
                    
                    # Add replacement
                    new_enabled.append(replacement_config)
                    results["new_configs"].append(replacement_config)
                    
                    # Start new bot
                    config_path = self.base_dir / "configs" / f"{replacement_config}.json"
                    self.start_passivbot_instance(str(config_path), "BTCUSDT", "paper")
                    
                    results["rotated_configs"].append({
                        "removed": underperforming,
                        "added": replacement_config
                    })
            
            # Save new enabled configs
            save_enabled_configs(str(self.automation.enabled_configs_path), new_enabled)
            logger.info(f"Config rotation complete. New enabled configs: {new_enabled}")
        
        return results

    def setup_paper_trading_farm(self, symbols: List[str] = None) -> Dict:
        """Set up paper trading farm for enabled configs"""
        if symbols is None:
            symbols = ["BTCUSDT", "ETHUSDT", "ADAUSDT"]
        
        enabled_configs = load_enabled_configs(str(self.automation.enabled_configs_path))
        
        results = {
            "started": [],
            "failed": [],
            "already_running": []
        }
        
        for config_id in enabled_configs:
            config_path = self.base_dir / "configs" / f"{config_id}.json"
            
            if not config_path.exists():
                logger.warning(f"Config file not found: {config_path}")
                continue
            
            for symbol in symbols:
                # Check if already running
                performance = self.get_live_performance(config_id, symbol)
                if performance and performance.get("status") == "running":
                    results["already_running"].append(f"{config_id}_{symbol}")
                    continue
                
                # Start paper trading
                success = self.start_passivbot_instance(str(config_path), symbol, "paper")
                
                if success:
                    results["started"].append(f"{config_id}_{symbol}")
                    # Register in automation system
                    self.automation.start_paper_trading(config_id, symbol)
                else:
                    results["failed"].append(f"{config_id}_{symbol}")
        
        logger.info(f"Paper trading farm setup: {len(results['started'])} started, "
                   f"{len(results['failed'])} failed, {len(results['already_running'])} already running")
        
        return results

def main():
    """Main integration demo"""
    print("?뵕 Passivbot Integration Layer")
    print("=" * 50)
    
    integration = PassivbotIntegration()
    
    # 1. Setup paper trading farm
    print("1. Setting up paper trading farm...")
    farm_results = integration.setup_paper_trading_farm()
    print(f"   Started: {len(farm_results['started'])} instances")
    print(f"   Failed: {len(farm_results['failed'])} instances")
    print(f"   Already running: {len(farm_results['already_running'])} instances")
    
    # 2. Show current automation status
    status = integration.automation.get_status_report()
    print(f"\n?뱤 Automation Status:")
    print(f"   Enabled configs: {len(status['configs']['enabled'])}")
    print(f"   Paper trading sessions: {len(status['trading_sessions']['paper_configs'])}")
    print(f"   Top performers: {', '.join(status['performance']['top_performers'])}")
    
    # 3. Demo config evaluation (would normally run continuously)
    print(f"\n?봽 Config Rotation Demo:")
    print("   (In production, this would run every 24 hours)")
    # rotation_results = integration.automated_config_rotation()
    # print(f"   Rotated: {len(rotation_results['rotated_configs'])} configs")
    
    print(f"\n?뮕 Production Usage:")
    print(f"   1. Run as background service for 24/7 operation")
    print(f"   2. Monitor performance via logs/trading_sessions.json")
    print(f"   3. Set up alerts for performance degradation")
    print(f"   4. Integrate with your existing bot management system")

if __name__ == "__main__":
    main()
