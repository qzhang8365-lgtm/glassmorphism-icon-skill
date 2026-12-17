"""Run the packaged maintenance checks from any working directory."""
from pathlib import Path
import argparse
import sys
from importlib import import_module

HERE=Path(__file__).resolve().parent
SUITES=sorted(f.stem[6:] for f in HERE.glob('check_*.py'))

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('names',nargs='*',help='Available checks: '+', '.join(SUITES))
    args=parser.parse_args()
    for name in args.names:
        if name not in SUITES:parser.error('Unknown check '+name)
    sys.path.insert(0,str(HERE.parent/'scripts'))
    for name in args.names or SUITES:
        print('Running',name,flush=True)
        import_module('check_'+name).run()

if __name__=='__main__':main()
