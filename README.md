# Elbo

A lightweight desktop tool for cleaning and grouping SEO keyword lists — built with Python and PySide6.

Paste in a raw list of keywords (one keyword per line) and Elbo will remove duplicates, then (optionally) group them by spelling similarity, by meaning, and by search intent, all exported into a single, multi-sheet Excel file.
**Note**: Current version of Elbo uses an English-only AI model, therefore using Elbo for any keyword other than English results in inaccurate operations.

## Features

- **Exact deduplication** : removes identical repeated keywords from your list
- **Similarity grouping** : groups keywords that are spelled nearly the same (e.g. typos, minor variations), powered by Damerau-Levenshtein string distance
- **Semantic grouping** : groups keywords that *mean* the same thing, even with completely different wording, using sentence embeddings and clustering
- **Search intent classification** : labels each keyword as Commercial, Informational, Transactional, or Navigational, based on semantic similarity to reference phrases
- **One-click Excel export** : results are written to a single `.xlsx` file, with each enabled feature getting its own sheet

## How to use

1. Download the latest `Elbo.exe` from the [Releases](../../releases) page
2. Run it — no installation or setup needed
3. Paste your keyword list into the text box (one keyword per line)
4. Check whichever grouping options you want (similarity / meaning / intent)
5. Click the button and choose where to save your Excel file
6. Open the generated `.xlsx` — each feature you checked has its own sheet

## Running from source

If you'd rather run it directly with Python instead of the packaged `.exe`:

```bash
pip install PySide6 pandas rapidfuzz sentence-transformers scikit-learn torch
python ELBO.py
```

The first time semantic grouping or intent classification is used, Elbo downloads a small sentence-embedding model (`msmarco-MiniLM-L6-cos-v5`) automatically and caches it locally for future runs.

## Tech stack

- **PySide6** — desktop GUI
- **pandas** — Excel export
- **rapidfuzz** — fast string similarity
- **sentence-transformers** — semantic embeddings
- **scikit-learn (DBSCAN)** — semantic clustering

## License

MIT — see [LICENSE](LICENSE) for details.
