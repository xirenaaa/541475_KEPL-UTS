"""Build the revised report using the retained reference's formatting."""
from pathlib import Path
import runpy

runpy.run_path(str(Path(__file__).resolve().parent / 'real' / 'build_report_reference.py'), run_name='__main__')
