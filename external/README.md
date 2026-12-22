# external/ (not shipped)

Third-party or Blizzard files the tools can use. Nothing here is committed. Create the folders as needed, or fetch the
public dependencies automatically with:

```
python3 tools/wc3/fetch_external.py
```

| Path | What | Public source / how to get it |
|---|---|---|
| `external/pjass/pjass` | pjass JASS syntax checker | Build from source: `https://github.com/lep/pjass` (`git clone https://github.com/lep/pjass && make`), or run `python3 tools/wc3/fetch_external.py` |
| `external/jass/common.j`, `Blizzard.j`, `common.ai` | WC3 script headers | Public JASS header repository (pjass-compatible): `https://github.com/cipherxof/war3-types` (raw files: `https://raw.githubusercontent.com/cipherxof/war3-types/master/scripts/common.j`, `blizzard.j` saved as `Blizzard.j`, and `common.ai`), or run `python3 tools/wc3/fetch_external.py` |
| `external/wc3data/warpack-stock-data-0.0.1/data/` (or set `WC3_STOCK_DATA` for `slk.py`/`dslk.py`) | Stock SLK tables (units, doodads, abilities) | crates.io archive (tar.gz): `https://static.crates.io/crates/warpack-stock-data/warpack-stock-data-0.0.1.crate` (source: `https://github.com/rhazarian/warpack`), unpacked into `external/wc3data/`, or run `python3 tools/wc3/fetch_external.py` |
| `~/tts/kokoro/` (or `$VWF_KOKORO_DIR`) | Kokoro-82M TTS model (`kokoro-v1.0.onnx`, `voices-v1.0.bin`, Apache-2.0) | `https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx` and `https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin`, or run `python3 tools/wc3/fetch_external.py` |
| `external/wc3data/listfile.txt`, `unitskin.json` | Optional game file list / skin data | Optional (checks skip or WARN without them); export with CascView if you own the game, or find a community WC3 listfile |
| `external/refmaps/wc3/ref/`, `external/refmaps/wc3/set/` | Optional reference ranked maps (`*.w3x`) | Optional (only needed to recalibrate thresholds; measurements are already bundled in `data/reference_metrics/`); download the current W3Champions map pool |

Environment overrides: `WC3_STOCK_DATA` (stock SLK `data/` dir, used by `slk.py`, `dslk.py` and the map-design checks), `PJASS` (pjass binary), `JASS_HEADERS` (folder with `common.j`/`Blizzard.j`), `VWF_KOKORO_DIR` (Kokoro TTS model dir).
