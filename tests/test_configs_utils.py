import os
import json
import tempfile
from ui import configs_utils


def test_save_and_load_enabled_configs(tmp_path):
    p = tmp_path / "configs"
    p.mkdir()
    enabled_path = str(p / "enabled_configs.json")
    ids = ["myconfig_json", "other_config"]
    ok = configs_utils.save_enabled_configs(enabled_path, ids)
    assert ok
    loaded = configs_utils.load_enabled_configs(enabled_path)
    assert isinstance(loaded, list)
    assert set(loaded) == set(ids)
    # metadata file should be a mapping
    meta = configs_utils.load_enabled_metadata(enabled_path)
    assert isinstance(meta, dict)
    for k in ids:
        assert k in meta
        assert 'enabled_at' in meta[k]


def test_migrate_enabled_entries(tmp_path):
    configs_dir = tmp_path / "configs"
    configs_dir.mkdir()
    # create two config files
    f1 = configs_dir / "one.json"
    f2 = configs_dir / "two.json"
    f1.write_text('{}')
    f2.write_text('{}')
    enabled_path = str(tmp_path / 'enabled_configs.json')
    # create legacy list with basenames
    with open(enabled_path, 'w', encoding='utf-8') as f:
        json.dump(["one.json", "/not/exist.json"], f)
    migrated = configs_utils.migrate_enabled_entries(enabled_path, str(configs_dir))
    assert isinstance(migrated, list)
    # should map one.json to canonical id
    assert configs_utils.norm_cfg_id(str(f1)) in migrated
    # saved metadata file should contain canonical key
    meta = configs_utils.load_enabled_metadata(enabled_path)
    assert configs_utils.norm_cfg_id(str(f1)) in meta

