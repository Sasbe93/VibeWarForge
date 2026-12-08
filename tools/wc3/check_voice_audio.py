"""check_voice_audio: voice files in the map are real speech (no silence, tone, stub or one file for every line).
   python3 tools/wc3/check_voice_audio.py MAP.w3x      (wraps tools/lib/voice_audio.py; exit 1 on FAIL)"""
import os, sys, runpy
sys.argv = [sys.argv[0]] + sys.argv[1:]
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib', 'voice_audio.py'), run_name='__main__')
