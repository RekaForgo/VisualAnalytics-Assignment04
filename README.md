# Assignment 4 — Detecting Faces in Historical Newspapers
*by: Réka Forgó, date: 06/05/2026*

This repository contains the code for Assignment 4 of Visual Analytics (Spring 2026). 

It uses a pretrained face detection model (MTCNN, via `facenet-pytorch`) to count human faces on every page of three historical Swiss newspapers, then aggregates the results by decade to look at how the prevalence of pictured faces in print media has changed over time.

For each newspaper the script produces:

- a CSV with the total number of faces per decade and the percentage of pages in that decade that contain at least one face
- a bar plot of the percentage of pages with faces per decade

## Data

The data is the corpus of historic Swiss newspapers used:

- **GDL**: *Gazette de Lausanne* (1804-1991)
- **JDG**: *Journal de Genève* (1826-1994)
- **IMP**: *L'Impartial* (1881-2017)

The data is available on UCloud in the shared drive under `newspapers/`. It is not included in this repository because of its size. Each newspaper folder contains image files named in the format `NEWSPAPER-YYYY-MM-DD-edition-pNNNN`, e.g. `GDL-1798-02-05-a-p0001.jpg`.

To run the code, either:

- copy the data into `in/newspapers/` so that `in/newspapers/GDL/`, `in/newspapers/IMP/`, and `in/newspapers/JDG/` exist, **or**
- download the data from: https://zenodo.org/records/3706863, **or** 
- pass the path to the shared drive directly with the `--data` flag (see below).

## Repository structure

```
.
├── in/                  
│   └── newspapers/
│       ├── GDL/
│       ├── IMP/
│       └── JDG/
├── src/
│   └── main.py
├── out/                 
├── README.md
├── requirements.txt
└── setup.sh

```

## Setup and running

When initalising the job, run setup.sh (included in the repository)

1. From the project root:

```bash
bash setup.sh
source venv/bin/activate
```

(This creates a virtual environment and installs the pinned dependencies from `requirements.txt`.)

2. Then run the script, also from the project root:

```bash
python src/main.py
```

**!!!** If the data is not in `in/newspapers/`, point at it explicitly. On UCloud, for example:

```bash
python src/main.py --data /work/DATA_DRIVE/newspapers
```

*note* The code takes long to run. It is processing 1000s of pages per newspaper.


### Arguments

| Flag | Default | Description |
|---|---|---|
| `--data` | `in/newspapers` | Path to the folder containing the `GDL/`, `IMP/`, `JDG/` subfolders. |
| `--out` | `out` | Folder where CSVs and plots are written. |


## Output

For each newspaper the script writes two files into `out/`:

- `{NEWSPAPER}_decades.csv`: columns: `decade`, `total_faces`, `n_pages`, `pages_with_faces`, `pct_pages_with_faces`
- `{NEWSPAPER}_plot.png`: bar plot of `pct_pages_with_faces` per decade

## Results and discussion

![ ](out/GDL_plot.png) 

![ ](out/IMP_plot.png)

![ ](out/JDG_plot.png)


Overall trends:

- All three newspapers show a clear upward trajectory in the percentage of pages containing detected faces, consistent with the broader shift from text-heavy to image-led layouts over the 19th-20th centuries. 
- The 1980s in particular show a synchronized jump across all three papers (GDL 14% -> 32%, JDG 22% -> 35%, IMP 41% -> 50%), likely reflecting the move toward magazine-style layouts and routine use of photography in late 20th-century newspapers.

The three papers differ in character:

- L'Impartial (IMP) shows substantially higher face rates than the other two throughout. It's peaking at 77.7% of pages in the 2010s, against ~35% for Gazette de Lausanne and Journal de Genève in the 1990s. 
- The total face counts: in IMP's 2010s data, 699 detected faces across 188 pages averages out to around 3.7 faces per page. 
- GDL and JDG data ends in the early 1990s; only IMP continues into the 2000s and 2010s.

False positives:

- The pre-1880s percentages need to be read with caution. 
Halftone printing in newspapers only became viable in the 1880s-1890s, so any non-trivial face rate before that period is essentially the model finding face-like patterns in non-photographic content (decorative drop caps, ornaments, dense text, scan artefacts) - this is seen in the GDL plot for example.

Furthermore two things make the early data especially noisy:

- small sample sizes amplify the effect. GDL has only 20 pages in the 1790s and 32 in the 1820s. This means a single false positive in 20 pages already produces a 5% rate.
- The two early-period papers behave differently. GDL shows 15-25% face detections in the 1790s-1830s, while JDG over the same period sits between 0 and 4%. The model itself is the same; the difference is in scan quality, paper texture, and layout. This suggests the model is not uniformly broken on historical papers, but it might be sensitive to specific visual artefacts that GDL's early issues happen to contain.

An improvement could be to filter MTCNN's output by confidence score (the model returns a probability with each detection). A threshold of around 0.9 would suppress most low-confidence false positives.


## Limitations

A few things worth keeping in mind when reading the output:

- MTCNN was trained on contemporary photographs. Its behaviour on 19th-century newspapers,  prints, and scans is not what it was designed for (see more above in Results).

- The three papers cover different date ranges, and within each paper the number of pages per decade is not constant. Comparisons across papers should be read with that in mind.

