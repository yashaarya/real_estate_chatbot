#!/usr/bin/env python
import os
import sys
from pathlib import Path

def main():
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
    try:
        from django.core.management import execute_from_command_line
    except Exception as exc:
        raise
    execute_from_command_line(sys.argv)

if __name__ == '__main__':
    main()
