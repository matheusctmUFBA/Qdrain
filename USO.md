# QDrain v1.2.0 - Multilingual Urban & Highway Stormwater Plugin (PT / EN / ES)

## Key Features
1. **Multilingual Interface (`core/i18n.py`)**:
   - Automatically detects QGIS locale (`Portugues`, `English`, `Espanol`) or allows manual language selection in **Settings -> 1. Layers & DEM -> Interface Language** (updates the panel immediately on Save).
2. **Built-in Pure-Python SWMM Hydrodynamic Engine (`core/swmm_engine.py`)**:
   - Runs unsteady rainfall-runoff and conduit/channel routing directly inside QGIS without requiring external `swmm5.exe`.
3. **Complete Drainage Engineering Workflow (QWater / QEsg style)**:
   - Physical `.shp` generator, DEM (`.tif`/`.ecw`) elevation extractor, hybrid Catchment delineation (Blocks+Streets, DEM terrain-only, or freehand drawing), spatial IDF lookup (ANA/SGB/IDF-BR), commercial pipes (Concrete/HDPE/PVC), half-round/rectangular/trapezoidal channels, stepped chutes, curb/grate inlets, DNIT manholes (with or without integrated grates), and AutoCAD `.DXF` longitudinal profiles.
