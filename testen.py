import subprocess,sys
from pathlib import Path
for mapnaam in ('bronnen','monitor','toets','perceel','extra'):
    print(mapnaam,flush=True)
    subprocess.run([sys.executable,'-B','-m','unittest','discover','-s',mapnaam],cwd=Path(__file__).parent,check=True)
