import os
import json
from ui import configs_utils


def test_save_empty_list_and_load(tmp_path):
    p = tmp_path / "configs"
    p.mkdir()
    enabled_path = str(p / "enabled_configs.json")
    ok = configs_utils.save_enabled_configs(enabled_path, [])
    assert ok
    loaded = configs_utils.load_enabled_configs(enabled_path)
    assert isinstance(loaded, list)
    assert loaded == []
    meta = configs_utils.load_enabled_metadata(enabled_path)
    assert isinstance(meta, dict)


def test_save_dict_metadata_and_load(tmp_path):
    p = tmp_path / "configs"
    p.mkdir()
    enabled_path = str(p / "enabled_configs.json")
    payload = {"a_cfg": {"enabled_at": "2025-09-15T00:00:00"}}
    ok = configs_utils.save_enabled_configs(enabled_path, payload)
    assert ok
    loaded = configs_utils.load_enabled_configs(enabled_path)
    assert isinstance(loaded, list)
    assert "a_cfg" in loaded
    meta = configs_utils.load_enabled_metadata(enabled_path)
    assert isinstance(meta, dict)
    assert meta.get('a_cfg', {}).get('enabled_at') == "2025-09-15T00:00:00"

