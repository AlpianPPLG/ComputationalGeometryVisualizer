# 📐 Computational Geometry Visualizer

An interactive Python application for visualizing fundamental computational geometry algorithms with beautiful, modern UI and step-by-step execution.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Pygame](https://img.shields.io/badge/Pygame-2.5.2-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## 🌟 Features

This project implements multiple computational geometry algorithms with interactive visualizations:

### 1. **Convex Hull Algorithms** (`ConvexHull.py`)
- **Graham Scan Algorithm**
  - Find lowest point as pivot
  - Sort points by polar angle
  - Process points maintaining convex property
  - Step-by-step visualization
  
- **Jarvis March (Gift Wrapping)**
  - Find leftmost point
  - Iteratively find most counter-clockwise points
  - Wrap around the point set
  
**Features:**
- ✨ Interactive point placement (click to add)
- 🎮 Step-by-step execution mode
- ⚡ Auto-play mode with adjustable speed
- 🎨 Visual highlighting of current operations
- 📊 Real-time statistics
- 🎲 Random point generation

### 2. **Voronoi Diagrams & Delaunay Triangulation** (`VoronoiDelaunay.py`)
- **Voronoi Diagrams**
  - Partition space based on nearest points
  - Colored region visualization
  - Edge rendering with glow effects
  
- **Delaunay Triangulation**
  - Dual graph of Voronoi diagram
  - Triangle mesh generation
  - Circumcircle visualization
  
**Features:**
- 🎨 Colored Voronoi regions
- 🔺 Delaunay triangle mesh
- ⭕ Circumcircle display
- 🔄 Toggle between views
- 📍 Interactive point placement

### 3. **Line Intersection & Closest Pair** (`LineIntersection.py`)
- **Line Segment Intersection**
  - Detect all pairwise intersections
  - Highlight intersecting segments
  - Visual intersection points
  
- **Closest Pair of Points**
  - Divide-and-conquer algorithm
  - O(n log n) time complexity
  - Distance visualization
  
**Features:**
- ✏️ Interactive line drawing (click and drag)
- 🎯 Automatic intersection detection
- 📏 Distance measurement display
- 🔍 Visual highlighting of results
- 🎲 Random generation for both modes

## 🚀 Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Setup

1. **Clone or download this repository**

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

The required packages are:
- `pygame==2.5.2` - Game development framework for GUI
- `numpy==1.24.3` - Numerical computing
- `scipy==1.11.4` - Scientific computing (for Voronoi/Delaunay)
- `matplotlib==3.8.2` - Color utilities

## 🎮 Usage

### Launch the Main Menu
```bash
python main.py
```

This opens an interactive menu where you can select which visualization to launch.

### Or Run Individual Modules

**Convex Hull:**
```bash
python ConvexHull.py
```

**Voronoi & Delaunay:**
```bash
python VoronoiDelaunay.py
```

**Line Intersection & Closest Pair:**
```bash
python LineIntersection.py
```

## 🎯 Controls

### Convex Hull Module
- **Left Click**: Add a point
- **Graham Scan Button**: Start Graham Scan algorithm
- **Jarvis March Button**: Start Jarvis March algorithm
- **Next Step**: Execute one step of the algorithm
- **Auto Play**: Automatically execute steps
- **Random**: Generate random points
- **Reset**: Reset the current algorithm
- **Clear All**: Remove all points

### Voronoi & Delaunay Module
- **Left Click**: Add a point
- **Voronoi Button**: Show only Voronoi diagram
- **Delaunay Button**: Show only Delaunay triangulation
- **Both Button**: Show both overlaid
- **Circles Button**: Toggle circumcircle display
- **Regions Button**: Toggle colored regions
- **Random**: Generate random points
- **Clear**: Remove all points

### Line Intersection & Closest Pair Module
- **Intersections Mode**:
  - Click and drag to draw line segments
  - **Find Button**: Detect all intersections
  
- **Closest Pair Mode**:
  - Click to add points
  - **Find Button**: Find closest pair
  
- **Intersections Button**: Switch to intersection mode
- **Closest Pair Button**: Switch to closest pair mode
- **Random Lines**: Generate random line segments
- **Random Points**: Generate random points
- **Clear**: Remove all elements

## 🧮 Algorithms Explained

### Graham Scan (Convex Hull)
**Time Complexity:** O(n log n)

1. Find the point with lowest y-coordinate (pivot)
2. Sort all other points by polar angle with respect to pivot
3. Process points in order, maintaining convex hull property
4. Remove points that create clockwise turns

### Jarvis March (Convex Hull)
**Time Complexity:** O(nh) where h is hull size

1. Start with leftmost point
2. Find most counter-clockwise point from current point
3. Add to hull and repeat until wrapping back to start

### Voronoi Diagrams
**Time Complexity:** O(n log n)

- Partition plane into regions based on nearest point
- Each region contains all points closer to one site than any other
- Uses Fortune's algorithm (via scipy)

### Delaunay Triangulation
**Time Complexity:** O(n log n)

- Dual graph of Voronoi diagram
- Maximizes minimum angle of triangles
- No point lies inside circumcircle of any triangle
- Uses Bowyer-Watson algorithm (via scipy)

### Line Segment Intersection
**Time Complexity:** O(n²) for brute force

- Check all pairs of line segments
- Compute intersection point if exists
- Highlight intersecting segments

### Closest Pair of Points
**Time Complexity:** O(n log n)

1. Sort points by x-coordinate
2. Divide points into two halves
3. Recursively find closest pair in each half
4. Check points near dividing line
5. Return minimum distance pair

## 🎨 Design Features

- **Modern UI**: Vibrant color palette with glassmorphism effects
- **Smooth Animations**: Glow effects and hover states
- **Visual Feedback**: Real-time highlighting of algorithm steps
- **Responsive Design**: Clean layout with organized controls
- **Educational**: Step-by-step execution for learning

## 📁 Project Structure

```
ComputationalGeometryVisualizer/
│
├── main.py                    # Main menu launcher
├── ConvexHull.py             # Convex hull algorithms
├── VoronoiDelaunay.py        # Voronoi & Delaunay
├── LineIntersection.py       # Line intersection & closest pair
├── requirements.txt          # Python dependencies
└── README.md                 # This file
```

## 🔧 Technical Details

### Color Palette
- Background: Slate-900 (#0F172A)
- Surface: Slate-800 (#1E293B)
- Primary: Indigo-500 (#6366F1)
- Secondary: Pink-500 (#EC4899)
- Accent: Cyan-400 (#22D3EE)
- Success: Green-500 (#22C55E)

### Performance
- 60 FPS rendering
- Efficient point/line rendering with pygame
- Optimized algorithms with proper complexity
- Smooth animations with alpha blending

## 🎓 Educational Value

This project is perfect for:
- **Students** learning computational geometry
- **Teachers** demonstrating algorithms visually
- **Developers** understanding geometric algorithms
- **Researchers** prototyping geometric solutions

## 🐛 Troubleshooting

**Issue: Module not found error**
```bash
pip install -r requirements.txt
```

**Issue: Pygame window not opening**
- Ensure you have proper graphics drivers
- Try updating pygame: `pip install --upgrade pygame`

**Issue: Slow performance**
- Reduce number of points/lines
- Close other applications
- Check if running on dedicated GPU

## 📝 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Feel free to:
- Add new geometric algorithms
- Improve visualizations
- Optimize performance
- Fix bugs
- Enhance documentation

## 🌟 Future Enhancements

Potential additions:
- Polygon triangulation
- Sweep line algorithms
- 3D convex hull
- Point location queries
- Range searching
- Geometric transformations

## 📧 Contact

For questions, suggestions, or issues, please open an issue on the repository.

---

**Enjoy exploring computational geometry! 📐✨**
