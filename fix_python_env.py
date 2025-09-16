#!/usr/bin/env python3
"""
Python Environment Conflict Resolver for Passivbot
???ㅽ겕由쏀듃??Python 3.12/3.13 ?섍꼍 異⑸룎???닿껐?⑸땲??
"""

import subprocess
import sys
import os
from pathlib import Path

def check_conda_environment():
    """Check if conda environment is properly set up"""
    try:
        result = subprocess.run([
            "C:/Users/dicap/anaconda3/python.exe", 
            "-c", 
            "import sys; print(f'Python: {sys.version}'); import ccxt; print(f'ccxt: {ccxt.__version__}')"
        ], capture_output=True, text=True, timeout=10)
        
        if result.returncode == 0:
            print("??Conda Python 3.13 ?섍꼍 ?곹깭:")
            print(result.stdout)
            return True
        else:
            print("??Conda ?섍꼍 臾몄젣:")
            print(result.stderr)
            return False
    except Exception as e:
        print(f"??Conda ?섍꼍 泥댄겕 ?ㅽ뙣: {e}")
        return False

def install_missing_packages():
    """Install missing packages in conda environment"""
    packages = [
        "ccxt==4.4.99",
        "prettytable==3.0.0", 
        "sortedcontainers==2.4.0",
        "fastapi",
        "uvicorn",
        "requests"
    ]
    
    print("?벀 ?꾩닔 ?⑦궎吏 ?ㅼ튂 以?..")
    for package in packages:
        try:
            result = subprocess.run([
                "C:/Users/dicap/anaconda3/Scripts/conda.exe", 
                "run", "-p", "C:/Users/dicap/anaconda3", 
                "pip", "install", package
            ], capture_output=True, text=True, timeout=60)
            
            if result.returncode == 0:
                print(f"??{package} ?ㅼ튂 ?꾨즺")
            else:
                print(f"??{package} ?ㅼ튂 ?ㅽ뙣: {result.stderr}")
        except Exception as e:
            print(f"??{package} ?ㅼ튂 ?ㅻ쪟: {e}")

def fix_python_paths():
    """Fix Python paths to use conda environment exclusively"""
    conda_path = "C:/Users/dicap/anaconda3"
    
    # Check if conda python exists
    conda_python = os.path.join(conda_path, "python.exe")
    if not os.path.exists(conda_python):
        print(f"??Conda Python not found at {conda_python}")
        return False
    
    print(f"??Conda Python found: {conda_python}")
    
    # Create environment activation script
    script_content = f"""
import os
import sys

# Force conda environment
os.environ['CONDA_DEFAULT_ENV'] = 'base'
os.environ['CONDA_PREFIX'] = '{conda_path}'
os.environ['PATH'] = '{conda_path};{conda_path}/Scripts;{conda_path}/Library/bin;' + os.environ.get('PATH', '')

# Add project paths
project_root = r'{os.getcwd()}'
src_path = os.path.join(project_root, 'src')
sys.path.insert(0, project_root)
sys.path.insert(0, src_path)

print(f"Python version: {{sys.version}}")
print(f"Python executable: {{sys.executable}}")
"""
    
    with open("setup_conda_env.py", "w") as f:
        f.write(script_content)
    
    print("???섍꼍 ?ㅼ젙 ?ㅽ겕由쏀듃 ?앹꽦 ?꾨즺")
    return True

def main():
    print("?뵩 Passivbot Python ?섍꼍 異⑸룎 ?닿껐 ?쒖옉...")
    print("=" * 50)
    
    # Step 1: Check conda environment
    print("1截뤴깵 Conda ?섍꼍 ?곹깭 ?뺤씤...")
    conda_ok = check_conda_environment()
    
    # Step 2: Install missing packages
    print("\n2截뤴깵 ?⑦궎吏 ?ㅼ튂...")
    install_missing_packages()
    
    # Step 3: Fix paths
    print("\n3截뤴깵 寃쎈줈 ?ㅼ젙 ?섏젙...")
    fix_python_paths()
    
    # Step 4: Final verification
    print("\n4截뤴깵 理쒖쥌 寃利?..")
    final_check = check_conda_environment()
    
    if final_check:
        print("\n?럦 ?섍꼍 ?ㅼ젙 ?꾨즺!")
        print("?댁젣 ?ㅼ쓬 紐낅졊?쇰줈 遊뉗쓣 ?쒖옉?????덉뒿?덈떎:")
        print("  python start_bot_conda.bat ui/uploaded_config.json")
    else:
        print("\n?좑툘 ?쇰? 臾몄젣媛 ?⑥븘?덉뒿?덈떎. ?섎룞 ?뺤씤???꾩슂?⑸땲??")

if __name__ == "__main__":
    main()

