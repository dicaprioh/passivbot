#!/usr/bin/env python3
"""
Examples of how to use configs_utils.py in your applications.
This demonstrates the main functions and common usage patterns.
"""

import sys
from pathlib import Path

# Add the repo root to path so we can import configs_utils
repo_root = Path(__file__).parent.parent
sys.path.insert(0, str(repo_root))

from ui.configs_utils import (
    norm_cfg_id,
    load_enabled_configs,
    save_enabled_configs,
    load_enabled_metadata,
    migrate_enabled_entries
)

def example_config_id_normalization():
    """Example: Normalize config filenames to canonical IDs"""
    print("?뵩 Config ID Normalization Examples:")
    
    examples = [
        "My Trading Config.json",
        "aggressive-strategy.json", 
        "岳앭츍?꾠겒??븼.json",
        "config with spaces & symbols!.json",
        "/path/to/config.json"
    ]
    
    for filename in examples:
        normalized = norm_cfg_id(filename)
        print(f"  '{filename}' ??'{normalized}'")
    print()

def example_enabled_configs_management():
    """Example: Manage enabled configs list"""
    print("?숋툘 Enabled Configs Management:")
    
    # Path to store enabled configs
    enabled_path = repo_root / "configs" / "enabled_configs.json"
    
    # 1. Save some enabled configs
    test_configs = ["strategy_a", "strategy_b", "conservative_config"]
    success = save_enabled_configs(str(enabled_path), test_configs)
    print(f"  ??Saved {len(test_configs)} configs: {success}")
    
    # 2. Load enabled configs back
    loaded = load_enabled_configs(str(enabled_path))
    print(f"  ??Loaded configs: {loaded}")
    
    # 3. Load with metadata (timestamps, etc.)
    metadata = load_enabled_metadata(str(enabled_path))
    print(f"  ??Metadata keys: {list(metadata.keys())}")
    
    # Show when each config was enabled
    for cfg_id, info in metadata.items():
        if isinstance(info, dict) and 'enabled_at' in info:
            print(f"    - {cfg_id}: enabled at {info['enabled_at']}")
    print()

def example_streamlit_integration():
    """Example: How to use in Streamlit apps"""
    print("?뙋 Streamlit Integration Pattern:")
    
    code_example = '''
import streamlit as st
from ui.configs_utils import norm_cfg_id, load_enabled_configs, save_enabled_configs

# In your Streamlit app:
def render_config_manager():
    st.subheader("?숋툘 Configuration Manager")
    
    # Load current enabled configs
    enabled_path = "configs/enabled_configs.json"
    enabled_configs = load_enabled_configs(enabled_path)
    
    # Show available configs
    available_configs = ["strategy_1", "strategy_2", "aggressive", "conservative"]
    
    # Create checkboxes for each config
    new_enabled = []
    for config in available_configs:
        is_enabled = config in enabled_configs
        if st.checkbox(f"Enable {config}", value=is_enabled, key=f"enable_{config}"):
            new_enabled.append(config)
    
    # Save changes
    if st.button("Save Configuration"):
        success = save_enabled_configs(enabled_path, new_enabled)
        if success:
            st.success(f"Saved {len(new_enabled)} enabled configs!")
            st.rerun()  # Refresh the UI
        else:
            st.error("Failed to save configuration")
    
    # Show current status
    st.caption(f"Currently enabled: {len(enabled_configs)} configs")
'''
    
    print(code_example)

def example_migration_and_compatibility():
    """Example: Handle legacy config formats"""
    print("?봽 Migration & Compatibility:")
    
    # Simulate legacy enabled configs file (just a list)
    legacy_path = repo_root / "configs" / "legacy_enabled.json"
    configs_dir = repo_root / "configs"
    
    # Create example legacy file
    import json
    legacy_data = ["Old Config 1.json", "Old Config 2.json"]
    legacy_path.parent.mkdir(exist_ok=True)
    
    with open(legacy_path, 'w') as f:
        json.dump(legacy_data, f)
    
    print(f"  ?뱚 Created legacy file with: {legacy_data}")
    
    # Migrate to new format
    migrated = migrate_enabled_entries(str(legacy_path), str(configs_dir))
    print(f"  ??Migrated to canonical IDs: {migrated}")
    
    # Clean up
    legacy_path.unlink()
    print("  ?㏏ Cleaned up example file")
    print()

def example_error_handling():
    """Example: Robust error handling"""
    print("?썳截?Error Handling Examples:")
    
    # Try to load from non-existent file
    missing_configs = load_enabled_configs("nonexistent/path.json")
    print(f"  ??Missing file handling: {missing_configs} (returns empty list)")
    
    # Try to load metadata from missing file  
    missing_metadata = load_enabled_metadata("nonexistent/path.json")
    print(f"  ??Missing metadata handling: {missing_metadata} (returns empty dict)")
    
    # Save to directory that doesn't exist (it will be created)
    test_path = repo_root / "temp_test_dir" / "test_config.json"
    success = save_enabled_configs(str(test_path), ["test"])
    print(f"  ??Auto-create directories: {success}")
    
    # Clean up
    if test_path.exists():
        test_path.unlink()
        test_path.parent.rmdir()
    print()

def main():
    """Run all examples"""
    print("?? configs_utils.py Usage Examples")
    print("=" * 50)
    
    example_config_id_normalization()
    example_enabled_configs_management()
    example_streamlit_integration()
    example_migration_and_compatibility()
    example_error_handling()
    
    print("?뮕 Key Benefits:")
    print("  - Atomic file operations (no corruption)")
    print("  - Advisory locking (multi-process safe)")
    print("  - Automatic migration from legacy formats")
    print("  - Robust error handling")
    print("  - Unicode filename support")
    print("  - Timestamp tracking for enabled configs")

if __name__ == "__main__":
    main()

