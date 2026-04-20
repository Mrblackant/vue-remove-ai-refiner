#!/usr/bin/env python3
import subprocess, sys
if __name__ == '__main__':
    cmd = ['python3', 'scripts/apply_refactor.py', 'patch'] + sys.argv[1:]
    subprocess.run(cmd, check=True)
