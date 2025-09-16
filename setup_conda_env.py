
import os
import sys

# Force conda environment
os.environ['CONDA_DEFAULT_ENV'] = 'base'
os.environ['CONDA_PREFIX'] = 'C:/Users/dicap/anaconda3'
os.environ['PATH'] = 'C:/Users/dicap/anaconda3;C:/Users/dicap/anaconda3/Scripts;C:/Users/dicap/anaconda3/Library/bin;' + os.environ.get('PATH', '')

# Add project paths
project_root = r'c:\Users\dicap\Github\passivbot'
src_path = os.path.join(project_root, 'src')
sys.path.insert(0, project_root)
sys.path.insert(0, src_path)

print(f"Python version: {sys.version}")
print(f"Python executable: {sys.executable}")

