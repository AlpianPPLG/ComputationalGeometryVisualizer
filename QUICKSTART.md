# 🚀 Quick Start Guide

## Installation (One-Time Setup)

1. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Running the Application

### Option 1: Main Menu (Recommended)
```bash
python main.py
```
This launches an interactive menu where you can choose which visualization to run.

### Option 2: Direct Module Launch

**Convex Hull Visualizer:**
```bash
python ConvexHull.py
```

**Voronoi & Delaunay Visualizer:**
```bash
python VoronoiDelaunay.py
```

**Line Intersection & Closest Pair:**
```bash
python LineIntersection.py
```

## Quick Tutorial

### Convex Hull Module
1. Click anywhere on the canvas to add points
2. Click "Random" to generate random points
3. Click "Graham Scan" or "Jarvis March" to start algorithm
4. Use "Next Step" to step through algorithm manually
5. Or click "Auto Play" to watch it run automatically

### Voronoi & Delaunay Module
1. Click to add points (or use "Random")
2. Click "Voronoi" to see Voronoi diagram
3. Click "Delaunay" to see triangulation
4. Click "Both" to overlay both
5. Toggle "Circles" to show circumcircles
6. Toggle "Regions" to show colored areas

### Line Intersection Module
1. Click "Intersections" mode
2. Click and drag to draw line segments
3. Click "Find" to detect all intersections
4. Or click "Random Lines" for automatic generation

### Closest Pair Module
1. Click "Closest Pair" mode
2. Click to add points (or "Random Points")
3. Click "Find" to compute closest pair
4. The closest pair will be highlighted with distance shown

## Tips
- Press ESC or close window to exit
- Use "Clear" to start over
- Each module runs independently
- You can run multiple modules simultaneously

## Troubleshooting
- If window doesn't open, check pygame installation
- If slow, reduce number of points/lines
- Make sure Python 3.8+ is installed

Enjoy! 📐✨
