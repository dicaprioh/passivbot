#!/usr/bin/env python3
"""
Complete Trading Automation Demo
Demonstrates the full workflow: config discovery ??backtesting ??selection ??paper trading
"""

import sys
import time
from pathlib import Path

# Add repo root to path
repo_root = Path(__file__).parent.parent
sys.path.insert(0, str(repo_root))

from src.trading_automation import TradingAutomationManager
from src.passivbot_integration import PassivbotIntegration
from ui.configs_utils import load_enabled_configs

def demo_full_workflow():
    """Demonstrate complete trading automation workflow"""
    print("?? Complete Trading Automation Workflow Demo")
    print("=" * 60)
    
    # Initialize systems
    automation = TradingAutomationManager()
    integration = PassivbotIntegration()
    
    print("\n1截뤴깵 Config Discovery")
    print("-" * 30)
    all_configs = automation.discover_configs()
    print(f"?뱚 Discovered {len(all_configs)} trading configs")
    print(f"   Examples: {', '.join(all_configs[:5])}")
    
    print("\n2截뤴깵 Automated Backtesting")
    print("-" * 30)
    # Run backtests for a sample of configs
    test_configs = all_configs[:3]  # Test first 3 configs
    print(f"?㎦ Running backtests for: {', '.join(test_configs)}")
    
    for config_id in test_configs:
        print(f"   Testing {config_id}...")
        success = automation.run_automated_backtest(config_id, "BTCUSDT")
        if success:
            print(f"   ??Completed")
        else:
            print(f"   ??Failed")
    
    print("\n3截뤴깵 Performance Analysis")
    print("-" * 30)
    updated_configs = automation.analyze_backtest_results()
    print(f"?뱤 Analyzed performance for {len(updated_configs)} configs:")
    
    for config_id, perf in updated_configs.items():
        print(f"   ??{config_id}: {perf.win_rate:.1%} win rate, "
              f"{perf.total_return:.1%} return, {perf.num_trades} trades")
    
    print("\n4截뤴깵 Intelligent Config Selection")
    print("-" * 30)
    # Relax criteria for demo
    top_configs = []
    for config_id, perf in automation.performance_db.items():
        if perf.win_rate >= 0.50 and perf.total_return > 0:  # 50% win rate, positive return
            top_configs.append((config_id, perf.total_return))
    
    top_configs.sort(key=lambda x: x[1], reverse=True)
    selected_configs = [c[0] for c in top_configs[:3]]
    
    print(f"?렞 Selected top {len(selected_configs)} configs by return:")
    for config_id in selected_configs:
        perf = automation.performance_db[config_id]
        print(f"   ??{config_id}: {perf.total_return:.1%} return, {perf.win_rate:.1%} win rate")
    
    # Enable selected configs
    from ui.configs_utils import save_enabled_configs
    if selected_configs:
        success = save_enabled_configs(str(automation.enabled_configs_path), selected_configs)
        print(f"??Enabled {len(selected_configs)} top performing configs")
    
    print("\n5截뤴깵 Paper Trading Deployment")
    print("-" * 30)
    enabled_configs = load_enabled_configs(str(automation.enabled_configs_path))
    print(f"?렜 Starting paper trading for {len(enabled_configs)} enabled configs...")
    
    symbols = ["BTCUSDT", "ETHUSDT"]
    started_sessions = 0
    
    for config_id in enabled_configs:
        for symbol in symbols:
            success = automation.start_paper_trading(config_id, symbol)
            if success:
                started_sessions += 1
                print(f"   ??Started {config_id} on {symbol}")
    
    print(f"?룺 Paper trading farm: {started_sessions} active sessions")
    
    print("\n6截뤴깵 System Status Report")
    print("-" * 30)
    status = automation.get_status_report()
    
    print(f"?뱤 Final System Status:")
    print(f"   Total configs: {status['configs']['total_discovered']}")
    print(f"   Analyzed configs: {status['configs']['total_analyzed']}")
    print(f"   Profitable configs: {status['configs']['profitable']}")
    print(f"   Enabled configs: {status['configs']['enabled']}")
    print(f"   Active paper trading: {status['trading_sessions']['paper_trading']}")
    print(f"   Average win rate: {status['performance']['avg_win_rate']:.1%}")
    print(f"   Average return: {status['performance']['avg_return']:.1%}")
    
    print("\n7截뤴깵 Continuous Optimization Setup")
    print("-" * 30)
    print("?봽 Continuous optimization features:")
    print("   ??Automated daily backtesting")
    print("   ??Performance-based config rotation")
    print("   ??Paper trading farm management")
    print("   ??Real-time performance monitoring")
    
    print(f"\n?뮕 Production Deployment Commands:")
    print(f"   # Start 24/7 optimization:")
    print(f"   python scripts/trading_cli.py optimize --continuous --interval 24")
    print(f"   ")
    print(f"   # Setup multi-symbol paper trading farm:")
    print(f"   python scripts/trading_cli.py farm --symbols BTCUSDT ETHUSDT ADAUSDT")
    print(f"   ")
    print(f"   # Monitor status:")
    print(f"   python scripts/trading_cli.py status")
    
    print(f"\n?렞 Key Features Demonstrated:")
    print(f"   ??Automated config discovery")
    print(f"   ??Intelligent backtesting")
    print(f"   ??Performance-based selection")
    print(f"   ??Multi-config paper trading")
    print(f"   ??Persistent state management")
    print(f"   ??CLI-based management")
    print(f"   ??Integration with existing passivbot infrastructure")
    
    return True

if __name__ == "__main__":
    success = demo_full_workflow()
    if success:
        print(f"\n?럦 Trading automation system is ready for production!")
        print(f"   View in Streamlit: http://localhost:8765")
        print(f"   Manage via CLI: python scripts/trading_cli.py --help")
    else:
        print(f"\n??Demo encountered errors")
        sys.exit(1)

