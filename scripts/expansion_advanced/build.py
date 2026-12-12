from pathlib import Path
import importlib
from common import write
for name in ('dp_sequences','dp_grids_stocks','dp_patterns','backtracking','graphs_paths','graphs_connections','greedy'):
    if Path(__file__).with_name(name+'.py').exists(): importlib.import_module(name)
write()
