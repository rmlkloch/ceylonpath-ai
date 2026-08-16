# Data Directory - CeylonPath AI

This root-level directory stores mock geospatial datasets, SQLite databases, and RAG document vectors.

## Folder Structure

```
data/
├── mock_geospatial/     # GeoJSON, Shapefiles, KML mock datasets
├── vectors/             # RAG document vector stores / embeddings cache
└── ceylonpath.db        # Primary SQLite database (git-ignored)
```

> **Note:** Databases (`*.db`, `*.sqlite`) and vector indexes in this folder are excluded from version control via the root `.gitignore`.
