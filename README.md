# PrimeKG + Google Knowledge Graph Pipeline

Build a medical knowledge graph from [PrimeKG](https://github.com/mims-harvard/PrimeKG), check how many of its drugs and diseases also exist in the Google Knowledge Graph, and visualize the connections as a clear hub-and-spoke graph.

## Talking presentation

An AI male voice presents the whole project slide by slide, with live subtitles.

- **Live demo:** -[Open the talking presentation](https://tayyabshah15.github.io/primekg-google-kg-pipeline/) (enable GitHub Pages, see below)
- **Video:** add your recorded video link here
- **Script:** [docs/narration_script.md](docs/narration_script.md)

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

<!-- After running, copy your images into assets/ and uncomment:
![Match charts](assets/final_match_charts.png)
![Hub graph](assets/hub_graph.png)
-->

## Setup

```bash
git clone https://github.com/Tayyabshah15/primekg-google-kg-pipeline.git
cd primekg-google-kg-pipeline
pip install -r requirements.txt
```

1. Put `nodes.csv` and `edges.csv` in `data/` (see [data/README.md](data/README.md)).
2. Get a Google Knowledge Graph Search API key and set it. **Never commit your key.**

```bash
export GOOGLE_API_KEY="your_key"      # Windows PowerShell: $env:GOOGLE_API_KEY="your_key"
python src/primekg_pipeline.py
```

Without a key, Step 2 is skipped and the graph visuals are still created. In Google Colab, upload the CSV files to `/content`; paths are detected automatically.

You can also draw one specific node after the script has run: `draw_hub(name_to_id["Aspirin"])`.

## Publish the presentation (GitHub Pages)

Repository **Settings → Pages → Branch: `main`, folder: `/docs` → Save**. Open the link in Chrome or Edge on a laptop and press Start. The voice is chosen automatically (Microsoft David if available).

## Project structure

```
src/primekg_pipeline.py   full pipeline (steps 1 to 4)
docs/index.html           talking presentation (GitHub Pages)
docs/narration_script.md  spoken text of every slide
data/                     put nodes.csv and edges.csv here
outputs/                  generated results (not committed)
assets/                   screenshots for this README
```

## Author

Tayyab Shah, BS Artificial Intelligence, University of Agriculture Peshawar.
Submitted to Dr. Ishaq.

## License

Code: MIT. PrimeKG data and the Google Knowledge Graph API have their own terms.
