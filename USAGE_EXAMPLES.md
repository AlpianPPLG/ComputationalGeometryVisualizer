# 🎮 Usage Examples & Demonstrations

## Getting Started

### First Time Setup
```bash
# 1. Navigate to project directory
cd d:\Development\ComputationalGeometryVisualizer

# 2. Install dependencies (one-time only)
pip install -r requirements.txt

# 3. Launch the main menu
python main.py
```

---

## Example Workflows

### Example 1: Exploring Convex Hull with Graham Scan

1. **Launch the module**:
   ```bash
   python ConvexHull.py
   ```

2. **Add points manually**:
   - Click anywhere on the canvas to add points
   - Try adding 10-15 points in various positions

3. **Run Graham Scan**:
   - Click "Graham Scan" button
   - Click "Next Step" repeatedly to see each step
   - Watch as the algorithm:
     - Finds the pivot (lowest point)
     - Sorts points by polar angle
     - Builds the hull incrementally

4. **Try Auto-Play**:
   - Click "Reset" to start over
   - Click "Graham Scan" again
   - Click "Auto Play" to watch automatic execution

5. **Compare with Jarvis March**:
   - Click "Reset"
   - Click "Jarvis March"
   - Click "Auto Play"
   - Notice the different approach (wrapping vs. sorting)

---

### Example 2: Creating Beautiful Voronoi Diagrams

1. **Launch the module**:
   ```bash
   python VoronoiDelaunay.py
   ```

2. **Generate random points**:
   - Click "Random" to generate 20 random points
   - Voronoi diagram appears automatically

3. **Explore different views**:
   - Click "Voronoi" - See only Voronoi edges
   - Click "Delaunay" - See only triangulation
   - Click "Both" - See overlay of both
   - Click "Circles" - Toggle circumcircles
   - Click "Regions" - Toggle colored regions

4. **Add custom points**:
   - Click "Clear"
   - Click to add points one by one
   - Watch the diagram update in real-time

5. **Create artistic patterns**:
   - Add points in symmetric patterns
   - Toggle regions on for colorful display
   - Perfect for understanding spatial partitioning!

---

### Example 3: Finding Line Intersections

1. **Launch the module**:
   ```bash
   python LineIntersection.py
   ```

2. **Draw line segments**:
   - Ensure "Intersections" mode is selected
   - Click and drag to draw a line segment
   - Draw 5-10 line segments
   - Try to make some intersect

3. **Find intersections**:
   - Click "Find" button
   - Intersecting segments turn amber
   - Intersection points appear in red
   - Count shows total intersections found

4. **Try random lines**:
   - Click "Random Lines"
   - Click "Find"
   - See how many intersections occur randomly

---

### Example 4: Closest Pair of Points

1. **In the same module** (LineIntersection.py):
   - Click "Closest Pair" button to switch modes

2. **Add points**:
   - Click to add 15-20 points randomly
   - Or click "Random Points"

3. **Find closest pair**:
   - Click "Find" button
   - The two closest points highlight in amber
   - A green line connects them
   - Distance displays in the middle

4. **Experiment**:
   - Add more points near the closest pair
   - Click "Find" again
   - See if the closest pair changes

---

### Example 5: Interactive Polygon Triangulation

1. **Launch the module**:
   ```bash
   python PolygonTriangulation.py
   ```

2. **Draw a custom polygon**:
   - Click "Start Drawing"
   - Click to add vertices (at least 4)
   - Create an interesting shape
   - Click "Finish Polygon"

3. **Triangulate step-by-step**:
   - Click "Triangulate" to initialize
   - Click "Next Step" to remove one ear at a time
   - Watch vertices marked as "ears" (yellow)
   - See triangles appear with different colors

4. **Try auto-play**:
   - Click "Triangulate" again
   - Click "Auto Play"
   - Watch the full triangulation unfold

5. **Generate random polygons**:
   - Click "Random" for a random convex polygon
   - Click "Triangulate" then "Auto Play"
   - Repeat to see different patterns

---

## Advanced Usage Tips

### Tip 1: Educational Demonstrations
- Use step-by-step mode for teaching
- Pause at each step to explain what's happening
- Compare different algorithms on the same data

### Tip 2: Algorithm Comparison
1. Generate random points in ConvexHull.py
2. Run Graham Scan with step-by-step
3. Count the steps
4. Reset and run Jarvis March
5. Compare efficiency

### Tip 3: Creating Test Cases
- **Best Case**: Points already in convex position
- **Worst Case**: Points in a circle (for Jarvis March)
- **Degenerate Cases**: Collinear points, duplicate points

### Tip 4: Visual Patterns
- Create symmetric point patterns in Voronoi
- Draw regular polygons in Triangulation
- Create grid patterns for line intersections

### Tip 5: Performance Testing
- Add 50+ points to test performance
- Compare rendering speed across modules
- Find the limits of your system

---

## Common Scenarios

### Scenario 1: Teaching a Class
```bash
# Launch main menu for students
python main.py

# Demonstrate each algorithm:
# 1. Convex Hull - Show both algorithms
# 2. Voronoi - Explain spatial partitioning
# 3. Line Intersection - Discuss complexity
# 4. Triangulation - Show ear clipping
```

### Scenario 2: Self-Learning
1. Read the algorithm description in README.md
2. Launch the corresponding module
3. Add a few points manually
4. Run step-by-step to understand
5. Try random data to see general behavior

### Scenario 3: Research/Prototyping
- Use as a base for implementing new algorithms
- Modify existing algorithms
- Test geometric concepts visually
- Prototype before implementing in production

---

## Keyboard Shortcuts

### All Modules
- **ESC**: Close the application
- **Mouse Click**: Add point/vertex (when applicable)
- **Mouse Drag**: Draw line (in LineIntersection.py)

### Window Management
- Close button (X): Exit application
- Minimize: Minimize window
- Can run multiple modules simultaneously

---

## Troubleshooting Examples

### Issue: "No module named pygame"
```bash
# Solution:
pip install pygame
# or
pip install -r requirements.txt
```

### Issue: Window opens then closes immediately
```bash
# Solution: Run from command line to see errors
python main.py
# Check for syntax errors or missing dependencies
```

### Issue: Slow performance with many points
```bash
# Solution:
# 1. Use fewer points (< 50)
# 2. Close other applications
# 3. Reduce window size if needed
```

### Issue: Voronoi diagram not showing
```bash
# Solution:
# 1. Need at least 3 points
# 2. Ensure scipy is installed: pip install scipy
# 3. Points must not all be collinear
```

---

## Sample Data Sets

### Small Test Set (5 points)
Good for learning and step-by-step:
- Click at: (200, 200), (400, 150), (600, 300), (300, 400), (500, 450)

### Medium Test Set (10 points)
Good for demonstrations:
- Use "Random" button with default settings

### Large Test Set (50+ points)
Good for performance testing:
- Modify random generation count in code
- Or click "Random" multiple times

---

## Best Practices

1. **Start Simple**: Begin with few points
2. **Use Step-by-Step**: Understand before auto-play
3. **Experiment**: Try different point configurations
4. **Compare**: Run multiple algorithms on same data
5. **Learn**: Read algorithm descriptions while watching

---

## Fun Challenges

### Challenge 1: Minimal Convex Hull
- Find the minimum number of points needed for a convex hull
- Answer: 3 points (triangle)

### Challenge 2: Maximum Intersections
- With 5 line segments, what's the maximum intersections?
- Try to achieve it!

### Challenge 3: Perfect Triangulation
- Create a polygon that triangulates into exactly 5 triangles
- Hint: You need 7 vertices

### Challenge 4: Symmetric Voronoi
- Create a perfectly symmetric Voronoi diagram
- Try with 4 points in a square

---

## Recording Demonstrations

To record your screen for presentations:
1. Use Windows Game Bar (Win + G)
2. Or use OBS Studio (free)
3. Record at 1080p for best quality
4. Focus on one module at a time

---

**Happy Visualizing! 📐✨**

For more information, see:
- README.md - Full documentation
- QUICKSTART.md - Quick reference
- PROJECT_SUMMARY.md - Technical details
