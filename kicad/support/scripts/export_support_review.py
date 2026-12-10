#!/usr/bin/env python3
"""Compatibility entry point for the two current project exporters."""
from pathlib import Path
import runpy
runpy.run_path(str(Path(__file__).with_name('export_two_board_review.py')),run_name='__main__')
