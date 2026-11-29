# PrimeKG + Google Knowledge Graph Pipeline

Build a medical knowledge graph from [PrimeKG](https://github.com/mims-harvard/PrimeKG), check how many of its drugs and diseases also exist in the Google Knowledge Graph, and visualize the connections as a clear hub-and-spoke graph.

## Run it in one click

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Tayyabshah15/primekg-google-kg-pipeline/blob/main/notebooks/run_in_colab.ipynb)

Open the notebook, then click **Runtime → Run all**. The data downloads automatically and the charts and graphs appear in the notebook. No API key and no file upload are needed.

## Talking presentation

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

## Results

Sample: 1000 random PrimeKG nodes (drugs and diseases), searched in the Google Knowledge Graph.

| | Matched |
|---|---|
| Overall | 319 / 1000 (31.9%) |
| Drugs | about 85% |
| Diseases | about 8% |

Google covers drugs far better than diseases.

![Match charts](assets/final_match_charts.png)

**Example graphs.** Each graph shows one core node, its neighbors, the relation on every arrow, the source database (clouds), and whether Google also knows the core node (box at the bottom).

| Matched in Google KG | Matched in Google KG | Not found in Google KG |
|---|---|---|
| ![Haloperidol](assets/hub_Haloperidol.png) | ![cataract](assets/hub_cataract.png) | ![Quinidine](assets/hub_Quinidine.png) |

**Note:** a match means Google returned a top result of the right type, not necessarily the identical name (for example, "cataract" matched "Cataract surgery"). Exact name checking is a possible improvement.

## Setup

```bash
git clone https://github.com/Tayyabshah15/primekg-google-kg-pipeline.git
cd primekg-google-kg-pipeline
pip install -r requirements.txt
```

1. **Data:** nothing to prepare. On the first run the script downloads PrimeKG (`nodes.tab` ~9 MB and `edges.csv` ~390 MB) from [Harvard Dataverse](https://doi.org/10.7910/DVN/IXA7BM) into `data/`. PrimeKG has its own license, see its [official repository](https://github.com/mims-harvard/PrimeKG).
2. Get a Google Knowledge Graph Search API key and set it as an environment variable. **Never commit your key.**

```bash
export GOOGLE_API_KEY="your_key"      # Windows PowerShell: $env:GOOGLE_API_KEY="your_key"
python src/primekg_pipeline.py
```

Without a key, Step 2 is skipped and the graph visuals are still created. In Google Colab the files are downloaded to `/content` automatically; no upload is needed.

To draw one specific node after the script has run: `draw_hub(name_to_id["Aspirin"])`.

## Project structure

```
src/primekg_pipeline.py   full pipeline (steps 1 to 4)
docs/index.html           talking presentation (served by GitHub Pages)
data/                     PrimeKG files, downloaded automatically (not committed)
results/                  ready Google match results (so no API key is needed)
notebooks/run_in_colab.ipynb   one-click Colab notebook
outputs/                  generated results (not committed)
```

## Author

Tayyab Shah, BS Artificial Intelligence, University of Agriculture Peshawar.
Submitted to Dr. Ishaq.

## License

Code: MIT. PrimeKG data and the Google Knowledge Graph API have their own terms.
