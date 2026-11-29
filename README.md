# PrimeKG + Google Knowledge Graph Pipeline

Build a medical knowledge graph from [PrimeKG](https://github.com/mims-harvard/PrimeKG), check how many of its drugs and diseases also exist in the Google Knowledge Graph, and visualize the connections as a clear hub-and-spoke graph.

## Talking presentation

An AI male voice presents the whole project slide by slide, with live subtitles.

[![Watch the presentation](https://img.shields.io/badge/Watch-Talking_Presentation-00b8d4?style=for-the-badge)](https://tayyabshah15.github.io/primekg-google-kg-pipeline/)

Click the button, then press **Start presentation**. An AI voice explains every step with live subtitles (use Chrome or Edge on a laptop, with the volume on).

## Pipeline

```mermaid
flowchart LR
    A[nodes.csv + edges.csv] --> B[1. Build graph<br>NetworkX]
    B --> C[2. Match with<br>Google KG API]
    C --> D[3. Match-rate<br>charts]
    B --> E[4. Hub-and-spoke<br>visualization]
    C --> E
```

| Step | What it does | Output |
|---|---|---|
| 1 | Loads the CSV files into a NetworkX directed graph (name, type and source on every node, relation on every edge) | in-memory graph |
| 2 | Searches 1000 random drugs and diseases in the Google Knowledge Graph API | `outputs/google_match_results.json` |
| 3 | Draws a pie chart (overall match rate) and a bar chart (drugs vs diseases) | `outputs/final_match_charts.png` |
| 4 | Draws a core node with its neighbors, relation labels, source clouds and the Google match result | `outputs/hub_*.png` |

## Setup

```bash
git clone https://github.com/Tayyabshah15/primekg-google-kg-pipeline.git
cd primekg-google-kg-pipeline
pip install -r requirements.txt
```

1. Download PrimeKG from [its official repository](https://github.com/mims-harvard/PrimeKG) (it has its own license). Create a `data/` folder and put `nodes.csv` and `edges.csv` in it.
2. Get a Google Knowledge Graph Search API key and set it as an environment variable. **Never commit your key.**

```bash
export GOOGLE_API_KEY="your_key"      # Windows PowerShell: $env:GOOGLE_API_KEY="your_key"
python src/primekg_pipeline.py
```

Without a key, Step 2 is skipped and the graph visuals are still created. In Google Colab, upload the CSV files to `/content`; paths are detected automatically.

To draw one specific node after the script has run: `draw_hub(name_to_id["Aspirin"])`.

## Project structure

```
src/primekg_pipeline.py   full pipeline (steps 1 to 4)
docs/index.html           talking presentation (served by GitHub Pages)
data/                     put nodes.csv and edges.csv here (not committed)
outputs/                  generated results (not committed)
```

## Author

Tayyab Shah, BS Artificial Intelligence, University of Agriculture Peshawar.
Submitted to Dr. Ishaq.

## License

Code: MIT. PrimeKG data and the Google Knowledge Graph API have their own terms.
