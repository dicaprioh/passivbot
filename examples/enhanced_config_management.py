#!/usr/bin/env python3
"""
Example: Integrate configs_utils with existing passivbot scripts
"""

import sys
from pathlib import Path

# Add repo root to path
repo_root = Path(__file__).parent.parent
sys.path.insert(0, str(repo_root))

from ui.configs_utils import norm_cfg_id, load_enabled_configs, save_enabled_configs

def enhance_existing_config_script():
    """Example of enhancing existing config management"""
    
    # Your existing config directory
    configs_dir = repo_root / "configs"
    enabled_path = configs_dir / "enabled_configs.json"
    
    # Get all available config files
    config_files = list(configs_dir.glob("*.json"))
    config_files = [f for f in config_files if f.name not in ["enabled_configs.json", "exchange_settings.json"]]
    
    print(f"?뱚 Found {len(config_files)} config files:")
    
    # Show normalized IDs for each config
    available_configs = {}
    for config_file in config_files:
        config_id = norm_cfg_id(config_file.name)
        available_configs[config_id] = config_file
        print(f"  {config_file.name} ??{config_id}")
    
    # Load currently enabled configs
    enabled_configs = load_enabled_configs(str(enabled_path))
    print(f"\n?숋툘 Currently enabled: {enabled_configs}")
    
    # Example: Enable configs based on some criteria
    # (In your case, this might be based on backtesting performance, user selection, etc.)
    
    # For demo, let's enable configs that contain certain keywords
    auto_enable_keywords = ["approved", "top", "pumpdump"]
    auto_enabled = []
    
    for config_id, config_path in available_configs.items():
        if any(keyword in config_id.lower() for keyword in auto_enable_keywords):
            auto_enabled.append(config_id)
    
    if auto_enabled:
        print(f"\n?쨼 Auto-enabling {len(auto_enabled)} configs based on keywords:")
        for cfg in auto_enabled:
            print(f"  ??{cfg}")
        
        # Merge with existing enabled configs
        all_enabled = list(set(enabled_configs + auto_enabled))
        
        # Save updated list
        success = save_enabled_configs(str(enabled_path), all_enabled)
        print(f"\n?뮶 Saved {len(all_enabled)} enabled configs: {success}")

def batch_config_operations():
    """Example: Batch operations on configs"""
    
    configs_dir = repo_root / "configs"
    enabled_path = configs_dir / "enabled_configs.json"
    
    # Load current enabled configs
    enabled = load_enabled_configs(str(enabled_path))
    
    print("?뵩 Batch Config Operations:")
    print(f"  Current enabled count: {len(enabled)}")
    
    # Example operations you might want to do:
    
    # 1. Enable all "approved" configs
    all_configs = [norm_cfg_id(f.name) for f in configs_dir.glob("*.json") 
                   if "approved" in f.name.lower()]
    
    if all_configs:
        save_enabled_configs(str(enabled_path), all_configs)
        print(f"  ??Enabled all 'approved' configs: {len(all_configs)}")
    
    # 2. Disable all configs (clear the list)
    # save_enabled_configs(str(enabled_path), [])
    # print("  ??Disabled all configs")
    
    # 3. Enable only high-performance configs (example)
    # high_perf_configs = ["top15mcap", "top20mcap", "top23mcap"]
    # save_enabled_configs(str(enabled_path), high_perf_configs)
    # print(f"  ??Enabled only high-performance configs: {len(high_perf_configs)}")

if __name__ == "__main__":
    print("?? Enhanced Config Management with configs_utils")
    print("=" * 60)
    
    enhance_existing_config_script()
    print("\n" + "-" * 60)
    batch_config_operations()
    
    print("\n?뮕 Next Steps:")
    print("  1. Integrate this into your existing scripts")
    print("  2. Use in Streamlit app (already done!)")
    print("  3. Add to automated config selection logic")
    print("  4. Enhance with performance-based auto-enabling")

