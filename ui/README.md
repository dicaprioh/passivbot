UI notes — Enabled-Configs Manager and running Streamlit
=====================================================

Quick notes for developers using the Streamlit UI in this repository.

1) Running the Streamlit app with the project's Anaconda Python

   Use your Anaconda Python so the same environment used for tests and requirements is used by Streamlit. Example PowerShell command:

   ```powershell
   & 'C:\Users\dicap\anaconda3\python.exe' -m streamlit run ui/streamlit_app.py --server.port=8530 --server.headless=true
   ```

   If the port is already in use, choose another port (e.g. 8502, 8503, 8531).

2) Enabled-Configs Manager

   - The manager persists enabled configs to `configs/enabled_configs.json` using `ui/configs_utils.py`.
   - IDs are normalized by `norm_cfg_id(path_or_name)` (basename with '.' replaced by '_').
   - The UI supports bulk enable/disable and per-config toggles; enabling a config makes it the active uploaded config in the session.

3) Headless smoke tests

   There's a lightweight smoke script to validate persistence and backtest-save behavior without starting Streamlit:

   ```powershell
   & 'C:\Users\dicap\anaconda3\python.exe' scripts\headless_ui_smoke.py
   ```

4) Notes and troubleshooting

   - When importing `ui/streamlit_app.py` directly (for headless tests) Streamlit will emit informational messages such as `missing ScriptRunContext!` — these are harmless.
   - If you see `CondaError: KeyboardInterrupt` while starting Streamlit from VS Code integrated terminals, try running the commands in a fresh terminal or an elevated PowerShell.
