# Local Chess Figurine ONNX Classifier Training Pipeline

Clean, reproducible training pipeline for `src/server/books/figurines.onnx`:
- Input: `[N, 1, 32, 32]` `float32`, normalized as `(255 - gray_u8) / 255` (paper = `0.0`, ink = `1.0`).
- Output: `[N, 6]` `float32` logits for `['N', 'B', 'R', 'Q', 'K', 'OTHER']`.
- Preprocessing in `preprocess.py` matches `src/server/books/vision.ts:resize` and `src/server/books/figurines.ts` bit-for-bit.

## Setup (outside repository)

1. Create an isolated Python venv outside git (e.g. `%TEMP%\fignet-venv`):
   ```powershell
   py -3.12 -m venv "$env:TEMP\fignet-venv"
   & "$env:TEMP\fignet-venv\Scripts\python.exe" -m pip install torch --index-url https://download.pytorch.org/whl/cpu
   & "$env:TEMP\fignet-venv\Scripts\python.exe" -m pip install onnx onnxruntime onnxscript pillow numpy scipy fonttools
   ```
2. Populate open-license chess and Unicode fonts under `%TEMP%\fignet-data` (`chess-fonts/` and `unicode-fonts/`).
3. Run training and ONNX export:
   ```powershell
   & "$env:TEMP\fignet-venv\Scripts\python.exe" tools\train-figurines\train.py
   ```
   Pass `--blurred` to compare training on the 3x3 box-blurred `glyphVec` vs unblurred `32x32` raw crops.
