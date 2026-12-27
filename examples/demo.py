"""Run the illustrated sample on a clean output directory."""
import sys, shutil, subprocess
from pathlib import Path
here=Path(__file__).resolve().parent
cli=here.parent/'skills/travel-zine/scripts/zine.py'
photos=here/'art'
work=Path(sys.argv[1] if len(sys.argv)>1 else 'demo-output').resolve()
subprocess.run([sys.executable,cli,'scan',photos,work],check=True)
shutil.copyfile(here/'book.json',work/'book.json')
subprocess.run([sys.executable,cli,'build',photos,work],check=True)
