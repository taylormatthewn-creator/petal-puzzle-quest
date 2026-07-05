# Petal Puzzle Quest

A kid-friendly electronic jigsaw puzzle game built with Streamlit + HTML/JavaScript canvas.

## Features
- Nature / wildlife / animals / flowers themes
- Levels from 50 pieces up to 600 pieces
- Drag-and-drop jigsaw-style puzzle board
- Hint system for stuck players
- Mini-game reward after each completed level
- Progress saved in the browser with localStorage
- Deployable from GitHub to Streamlit Community Cloud

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy with GitHub + Streamlit Community Cloud
1. Create a GitHub repository, for example `petal-puzzle-quest`.
2. Upload `app.py`, `requirements.txt`, and this `README.md`.
3. Go to Streamlit Community Cloud.
4. Create a new app from the GitHub repo.
5. Set the main file path to `app.py`.
6. Deploy and share the Streamlit app link.

## Notes
This is a strong playable prototype. The puzzle pieces are rectangular jigsaw-style tiles with snap-to-place logic. A future upgrade can replace these with true interlocking jigsaw shapes using canvas clipping paths.
