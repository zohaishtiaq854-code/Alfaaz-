# Alfaaz – a personalised, caregiver-supported voice assistant for people with Parkinson's disease

This repository contains the prototype and the evaluation materials for the paper
**"A Personalized, Caregiver-Supported AI Voice Assistant That Adapts to People with Parkinson's Disease"**.

**Live demo:** https://USERNAME.github.io/alfaaz/ (replace `USERNAME` with your GitHub user name)

## The app (`index.html`)
A single self-contained web page. Open the live demo link in **Chrome or Edge** (desktop or Android) or **Safari** (iPhone).
Speech input uses the browser's Web Speech API (en-US recognizer, also for Roman Urdu) and needs an internet connection.
The microphone does **not** work when the file is opened directly from the computer (`file:///…`); use the web link.
All data is stored only in the browser (`localStorage`, key `vb2`).

## Real-speech test (`speech-test.html`)
Open `https://USERNAME.github.io/alfaaz/speech-test.html` in Chrome, say each of the 15 vocabulary phrases normally, slowly and softly (45 items), and download the JSON. Then run `python evaluation/run_speech_test.py alfaaz_speech_test.json` to pass the real Web Speech transcripts through Alfaaz.

## Evaluation (`evaluation/`)
| File | What it does | Paper |
|---|---|---|
| `scenarios.json` | The 65 scripted test utterances (15 personal expressions, 30 recognition-error variants, 6 partial utterances, 10 unseen requests, 4 default commands) | Sec. IV-A |
| `run_eval.py` | Runs all utterances through the app's own `interp()` function in personalised and baseline modes → `results.json` | Table II, Fig. 6 |
| `ablation.py` | Five conditions: no vocabulary (exact / fuzzy), vocabulary + exact match, vocabulary + fuzzy without clarification, full Alfaaz → `ablation.json` | Table II, Fig. 6 |
| `extra.py` | Acceptance-threshold sweep and time-of-day context check → `extra.json` | Sec. V-B |
| `bonus_sweep.py` | Sensitivity of the time-of-day bonus (0–0.20, worst and best case) → `bonus_sweep.json` | Sec. V-B |
| `functional.py`, `functional2.py` | 15 functional tests through the user interface (control, privacy, SOS countdown, one-button scanning, spoken output) | Sec. V-C |
| `run_speech_test.py` | Runs real Web Speech transcripts from `speech-test.html` through `interp()` → `speech_test_results.json` | future work |
| `plot_ablation.py` | Draws the results chart | Fig. 6 |
| `plot_voice.py` + `parkinsons.data` | Voice measures from the public Oxford Parkinson's dataset (Little et al., 2009; obtained from Kaggle/UCI) | Fig. 1 |

The app is deterministic, so the scripts reproduce the reported counts exactly.

### Running
```bash
cd evaluation
pip install -r requirements.txt
playwright install chromium        # or: export CHROME=/path/to/chrome
python run_eval.py
python ablation.py
python extra.py
python bonus_sweep.py
python functional.py               # about 1 minute (includes a 30 s timeout test)
python functional2.py
python plot_ablation.py
python plot_voice.py
```

## Limitations
The test utterances are scripted text transcripts written by the author; no audio was passed through a speech recognizer and no people with Parkinson's disease took part. See the paper's Limitations section.
