"""Utilities for managing enabled configs persistence and canonical ids.

This module provides:
- norm_cfg_id(path_or_name): canonical id for a config (basename with dots replaced)
- load_enabled_configs(path): returns list of canonical ids (if file missing, returns [])
- save_enabled_configs(path, ids): saves list atomically using portalocker if available, else a simple lockfile
- migrate_enabled_entries(path, configs_dir): optional helper to transform old entries that were stored as filenames/paths
"""
from __future__ import annotations
import json
import os
import time
import datetime
from typing import List

try:
    import portalocker  # type: ignore
    _HAS_PORTALOCKER = True
except Exception:
    _HAS_PORTALOCKER = False


def norm_cfg_id(name: str) -> str:
    if not name:
        return 'unknown'
    base = os.path.basename(name)
    # Remove .json extension if present
    if base.lower().endswith('.json'):
        base = base[:-5]
    # Replace spaces and dots with underscores, convert to lowercase
    return base.replace(' ', '_').replace('.', '_').lower()


def load_enabled_configs(path: str) -> List[str]:
    # Return list of enabled canonical ids (backwards-compatible with list format)
    try:
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, list):
                    return [str(x) for x in data]
                if isinstance(data, dict):
                    return list(data.keys())
    except Exception:
        pass
    return []


def load_enabled_metadata(path: str) -> dict:
    """Return dict mapping canonical id -> metadata (or empty dict)."""
    try:
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if isinstance(data, dict):
                    return data
                if isinstance(data, list):
                    # convert legacy list into dict with minimal metadata
                    return {str(x): {"enabled_at": None} for x in data}
    except Exception:
        pass
    return {}


def _atomic_write(path: str, data: str) -> None:
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        f.write(data)
    try:
        os.replace(tmp, path)
    except Exception as e:
        print(f"Atomic write failed: {e}")
        try:
            if os.path.exists(path):
                os.remove(path)
        except Exception as e2:
            print(f"Failed to remove old file: {e2}")
        os.replace(tmp, path)


def save_enabled_configs(path: str, cfg_ids) -> bool:
    """Save enabled configs. `cfg_ids` may be a list of ids or a dict mapping id->metadata.
    The file will be saved as a JSON object {id: metadata}.
    """
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        # normalize to mapping
        if isinstance(cfg_ids, list):
            now = datetime.datetime.now().isoformat()
            payload_obj = {str(x): {"enabled_at": now} for x in cfg_ids}
        elif isinstance(cfg_ids, dict):
            payload_obj = cfg_ids
        else:
            return False
        payload = json.dumps(payload_obj, indent=2, ensure_ascii=False)
        if _HAS_PORTALOCKER:
            # use portalocker for atomic write with lock
            with open(path, 'a+', encoding='utf-8') as f:
                f.seek(0)
                portalocker.lock(f, portalocker.LOCK_EX)
                _atomic_write(path, payload)
                portalocker.unlock(f)
        else:
            # simple lockfile approach
            lock = path + '.lock'
            start = time.time()
            while True:
                try:
                    fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                    os.close(fd)
                    break
                except FileExistsError:
                    if time.time() - start > 1.0:
                        return False
                    time.sleep(0.05)
            try:
                _atomic_write(path, payload)
            finally:
                try:
                    if os.path.exists(lock):
                        os.remove(lock)
                except Exception:
                    pass
        return True
    except Exception:
        return False


def migrate_enabled_entries(path: str, configs_dir: str) -> List[str]:
    """If enabled list exists with filenames/paths, convert to canonical ids found in configs_dir.
    Returns the migrated list (possibly empty).
    """
    existing = load_enabled_configs(path)
    if not existing:
        return []
    result = []
    # build mapping of basenames and full paths to ids
    files = []
    if os.path.exists(configs_dir):
        files = [os.path.join(configs_dir, f) for f in os.listdir(configs_dir) if f.endswith('.json')]
    for item in existing:
        # if item matches a basename or path, map to canonical id
        matched = None
        for f in files:
            if os.path.basename(f) == item or f == item:
                matched = norm_cfg_id(f)
                break
        if matched:
            result.append(matched)
        else:
            # if it's already an id-like, keep it
            result.append(item)
    # save migrated list
    try:
        save_enabled_configs(path, result)
    except Exception:
        pass
    return result


def load_investment_configs() -> List[dict]:
    """Load investment configurations from the configs directory."""
    configs_dir = os.path.join('configs', 'investment')
    configs = []
    enabled_configs = load_enabled_configs(os.path.join('configs', 'investment', 'enabled_configs.json'))
    try:
        if os.path.exists(configs_dir):
            for file in os.listdir(configs_dir):
                if file.endswith('.json') and file != 'enabled_configs.json':
                    config_path = os.path.join(configs_dir, file)
                    config_id = norm_cfg_id(file)
                    try:
                        with open(config_path, 'r', encoding='utf-8') as f:
                            content = f.read().strip()
                            if not content:
                                continue  # Skip empty files
                            config_data = json.loads(content)
                        # Only treat as investment config if it has required keys
                        if isinstance(config_data, dict) and (
                            'symbol' in config_data or 'exchange' in config_data or 'trading_type' in config_data):
                            config = {
                                'id': config_id,
                                'name': config_data.get('name', file.replace('.json', '')),
                                'path': config_path,
                                'enabled': config_id in enabled_configs,
                                'mock_enabled': config_data.get('mock_enabled', False),
                                'real_enabled': config_data.get('real_enabled', False),
                                'exchange': config_data.get('exchange', 'unknown'),
                                'data': config_data,
                                'type': 'config'
                            }
                            configs.append(config)
                    except json.JSONDecodeError:
                        print(f"Error parsing JSON in {file}: invalid JSON format")
                        continue
                    except Exception as e:
                        print(f"Error loading config {file}: {e}")
                        continue
    except Exception as e:
        print(f"Error loading investment configs: {e}")
    return configs


def update_config_status(config_id: str, enabled: bool) -> bool:
    """Update the enabled status of a configuration."""
    try:
        enabled_configs_path = os.path.join('configs', 'investment', 'enabled_configs.json')
        current_enabled = load_enabled_configs(enabled_configs_path)
        
        if enabled and config_id not in current_enabled:
            current_enabled.append(config_id)
        elif not enabled and config_id in current_enabled:
            current_enabled.remove(config_id)
        
        return save_enabled_configs(enabled_configs_path, current_enabled)
    except Exception as e:
        print(f"Error updating config status: {e}")
        return False


def update_mock_status(config_id: str, enabled: bool) -> bool:
    """Update the mock trading status of a configuration."""
    try:
        # Find the config file
        configs_dir = 'configs'
        for file in os.listdir(configs_dir):
            if file.endswith('.json') and norm_cfg_id(file) == config_id:
                config_path = os.path.join(configs_dir, file)
                with open(config_path, 'r', encoding='utf-8') as f:
                    config_data = json.load(f)
                
                config_data['mock_enabled'] = enabled
                
                with open(config_path, 'w', encoding='utf-8') as f:
                    json.dump(config_data, f, indent=2, ensure_ascii=False)
                
                return True
        return False
    except Exception as e:
        print(f"Error updating mock status: {e}")
        return False


def update_real_status(config_id: str, enabled: bool) -> bool:
    """Update the real trading status of a configuration."""
    try:
        # Find the config file
        configs_dir = 'configs'
        for file in os.listdir(configs_dir):
            if file.endswith('.json') and norm_cfg_id(file) == config_id:
                config_path = os.path.join(configs_dir, file)
                with open(config_path, 'r', encoding='utf-8') as f:
                    config_data = json.load(f)
                
                config_data['real_enabled'] = enabled
                
                with open(config_path, 'w', encoding='utf-8') as f:
                    json.dump(config_data, f, indent=2, ensure_ascii=False)
                
                return True
        return False
    except Exception as e:
        print(f"Error updating real status: {e}")
        return False


def get_mock_results(config_id: str) -> dict:
    """Get mock trading results for a configuration."""
    try:
        results_path = os.path.join('logs', f'mock_results_{config_id}.json')
        if os.path.exists(results_path):
            with open(results_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {"message": "紐⑥쓽?ъ옄 寃곌낵媛 ?놁뒿?덈떎."}
    except Exception as e:
        return {"error": f"寃곌낵瑜?遺덈윭?ㅻ뒗 以??ㅻ쪟媛 諛쒖깮?덉뒿?덈떎: {e}"}


def get_real_results(config_id: str) -> dict:
    """Get real trading results for a configuration."""
    try:
        results_path = os.path.join('logs', f'real_results_{config_id}.json')
        if os.path.exists(results_path):
            with open(results_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {"message": "?ㅺ굅??寃곌낵媛 ?놁뒿?덈떎."}
    except Exception as e:
        return {"error": f"寃곌낵瑜?遺덈윭?ㅻ뒗 以??ㅻ쪟媛 諛쒖깮?덉뒿?덈떎: {e}"}

