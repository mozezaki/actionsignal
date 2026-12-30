# Public evidence checks

The GitHub workflow uses Python3.13 and installs requirements.txt before tests. A temporal extraction test requires scikit-learn; the earlier dependency-free workflow failed on that import. The two standalone aggregate checkers use only the standard library. The historical `check_public_artifacts.py` checks210 older synthetic rows and the original aggregate metrics. The new `check_final_evidence.py` separately checks24 runs from expanded training, fixed-update training and the expanded temporal diagnostic.

The new check recomputes class precision/recall/F1, macro-F1 and accuracy where reported from confusion matrices. It requires the expected class supports, seed/arm identities and development-only flags. Four corruption fixtures verify rejection of incorrect scores, class support and precision. It does not validate original predictions, prove label correctness or reproduce model inference.

```powershell
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python src/check_public_artifacts.py
python src/check_final_evidence.py
```

Use a complete checkout for the historical check; the local research workspace is not a complete clone of every historical public file. New24-run arithmetic checks and their four fixtures passed locally. A fresh remote CI run must be checked separately before claiming the complete public workflow passes. Private message data are not required for these checks.
