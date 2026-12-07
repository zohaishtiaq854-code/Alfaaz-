"""Shared settings: the app under test is ../index.html (the same file that is deployed)."""
import os, pathlib
APP = (pathlib.Path(__file__).resolve().parent.parent / 'index.html').as_uri()
HERE = pathlib.Path(__file__).resolve().parent
def launch_args():
    # Uses Playwright's bundled Chromium; set CHROME=/path/to/chrome to use an installed browser instead.
    a = {'args': ['--no-sandbox']}
    if os.environ.get('CHROME'): a['executable_path'] = os.environ['CHROME']
    return a
