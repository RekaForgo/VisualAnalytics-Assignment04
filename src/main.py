import os
import argparse
import pandas as pd
import matplotlib.pyplot as plt
from PIL import Image
import torch
from facenet_pytorch import MTCNN
from tqdm import tqdm


NEWSPAPERS = ["GDL", "IMP", "JDG"]
IMG_EXTS = (".jpg", ".jpeg", ".png", ".jp2", ".tif", ".tiff")


def parse_args():
    p = argparse.ArgumentParser()
    p.add_argument("--data", default=os.path.join("in", "newspapers"))
    p.add_argument("--out", default="out")
    return p.parse_args()


def get_decade(filename):
    year = int(filename.split("-")[1])
    return (year // 10) * 10


def count_faces(path, mtcnn):
    try:
        img = Image.open(path).convert("RGB")
        boxes, _ = mtcnn.detect(img)
        return 0 if boxes is None else len(boxes)
    except Exception:
        return 0


def process_newspaper(name, folder, mtcnn):
    files = sorted(f for f in os.listdir(folder) if f.lower().endswith(IMG_EXTS))
    rows = []
    for f in tqdm(files, desc=name):
        n = count_faces(os.path.join(folder, f), mtcnn)
        rows.append({"file": f, "decade": get_decade(f), "n_faces": n})
    return pd.DataFrame(rows)


def summarize(df):
    g = df.groupby("decade").agg(
        total_faces=("n_faces", "sum"),
        n_pages=("n_faces", "size"),
        pages_with_faces=("n_faces", lambda x: (x > 0).sum()),
    ).reset_index()
    g["pct_pages_with_faces"] = 100 * g["pages_with_faces"] / g["n_pages"]
    return g


def save_plot(summary, name, path):
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(summary["decade"].astype(str), summary["pct_pages_with_faces"])
    ax.set_xlabel("Decade")
    ax.set_ylabel("% of pages with faces")
    ax.set_title(f"{name}: percentage of pages with faces per decade")
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()


def main():
    args = parse_args()
    os.makedirs(args.out, exist_ok=True)

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Using device: {device}")
    mtcnn = MTCNN(keep_all=True, device=device)

    for name in NEWSPAPERS:
        folder = os.path.join(args.data, name)
        if not os.path.isdir(folder):
            print(f"Skipping {name}: folder not found at {folder}")
            continue

        df = process_newspaper(name, folder, mtcnn)
        summary = summarize(df)

        summary.to_csv(os.path.join(args.out, f"{name}_decades.csv"), index=False)
        save_plot(summary, name, os.path.join(args.out, f"{name}_plot.png"))
        print(f"Done: {name}")


if __name__ == "__main__":
    main()
