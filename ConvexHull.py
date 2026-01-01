"""
Computational Geometry Visualizer - Convex Hull Algorithms
Implements Graham Scan and Jarvis March (Gift Wrapping) algorithms
with interactive visualization and step-by-step execution.
"""

import pygame
import math
import random
from enum import Enum
from typing import List, Tuple, Optional
import sys

# Initialize Pygame
pygame.init()

# Constants
WINDOW_WIDTH = 1400
WINDOW_HEIGHT = 900
FPS = 60

# Color Palette (Modern, vibrant design)
COLORS = {
    'background': (15, 23, 42),  # Slate-900
    'surface': (30, 41, 59),  # Slate-800
    'primary': (99, 102, 241),  # Indigo-500
    'primary_light': (129, 140, 248),  # Indigo-400
    'secondary': (236, 72, 153),  # Pink-500
    'accent': (34, 211, 238),  # Cyan-400
    'success': (34, 197, 94),  # Green-500
    'warning': (251, 191, 36),  # Amber-400
    'error': (239, 68, 68),  # Red-500
    'text': (248, 250, 252),  # Slate-50
    'text_secondary': (148, 163, 184),  # Slate-400
    'point': (168, 85, 247),  # Purple-500
    'point_highlight': (192, 132, 252),  # Purple-400
    'hull_line': (34, 211, 238),  # Cyan-400
    'current_line': (251, 191, 36),  # Amber-400
    'grid': (51, 65, 85),  # Slate-700
}

class AlgorithmState(Enum):
    """Enum for algorithm execution states"""
    IDLE = 0
    RUNNING = 1
    PAUSED = 2
    COMPLETED = 3

class Point:
    """Represents a 2D point with visualization properties"""
    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y
        self.color = COLORS['point']
        self.radius = 6
        self.is_hull = False
        self.is_current = False
        self.is_pivot = False
        
    def __repr__(self):
        return f"Point({self.x}, {self.y})"
    
    def distance_to(self, other: 'Point') -> float:
        """Calculate Euclidean distance to another point"""
        return math.sqrt((self.x - other.x)**2 + (self.y - other.y)**2)
    
    def draw(self, surface: pygame.Surface):
        """Draw the point on the surface"""
        color = self.color
        radius = self.radius
        
        if self.is_pivot:
            color = COLORS['error']
            radius = 10
        elif self.is_current:
            color = COLORS['warning']
            radius = 8
        elif self.is_hull:
            color = COLORS['success']
            radius = 7
            
        # Draw outer glow
        for i in range(3):
            glow_radius = radius + (3 - i) * 2
            glow_color = (*color[:3], 50 - i * 15)
            s = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, glow_color, (glow_radius, glow_radius), glow_radius)
            surface.blit(s, (int(self.x - glow_radius), int(self.y - glow_radius)))
        
        # Draw main point
        pygame.draw.circle(surface, color, (int(self.x), int(self.y)), radius)
        pygame.draw.circle(surface, COLORS['text'], (int(self.x), int(self.y)), radius, 2)

def cross_product(o: Point, a: Point, b: Point) -> float:
    """
    Calculate the cross product of vectors OA and OB.
    Returns positive if counter-clockwise, negative if clockwise, 0 if collinear.
    """
    return (a.x - o.x) * (b.y - o.y) - (a.y - o.y) * (b.x - o.x)

def polar_angle(pivot: Point, point: Point) -> float:
    """Calculate polar angle from pivot to point"""
    return math.atan2(point.y - pivot.y, point.x - pivot.x)

class GrahamScan:
    """Graham Scan algorithm for computing convex hull"""
    
    def __init__(self, points: List[Point]):
        self.points = points.copy()
        self.hull = []
        self.step = 0
        self.sorted_points = []
        self.current_point = None
        self.state = AlgorithmState.IDLE
        self.pivot = None
        self.stack = []
        self.description = ""
        
    def find_pivot(self) -> Point:
        """Find the lowest point (and leftmost if tie)"""
        pivot = min(self.points, key=lambda p: (p.y, p.x))
        pivot.is_pivot = True
        self.pivot = pivot
        self.description = f"Step 1: Found pivot point at ({pivot.x:.0f}, {pivot.y:.0f})"
        return pivot
    
    def sort_by_polar_angle(self):
        """Sort points by polar angle with respect to pivot"""
        pivot = self.pivot
        other_points = [p for p in self.points if p != pivot]
        
        # Sort by polar angle, then by distance if angles are equal
        self.sorted_points = sorted(
            other_points,
            key=lambda p: (polar_angle(pivot, p), pivot.distance_to(p))
        )
        self.sorted_points.insert(0, pivot)
        self.description = "Step 2: Sorted points by polar angle from pivot"
        
    def execute_step(self) -> bool:
        """Execute one step of the algorithm. Returns True if algorithm continues."""
        if self.state == AlgorithmState.IDLE:
            self.find_pivot()
            self.state = AlgorithmState.RUNNING
            return True
            
        if self.state == AlgorithmState.RUNNING:
            if not self.sorted_points:
                self.sort_by_polar_angle()
                self.stack = [self.sorted_points[0], self.sorted_points[1]]
                self.step = 2
                return True
            
            if self.step < len(self.sorted_points):
                current = self.sorted_points[self.step]
                current.is_current = True
                self.current_point = current
                
                # Remove points that make clockwise turn
                while len(self.stack) > 1:
                    top = self.stack[-1]
                    second = self.stack[-2]
                    
                    if cross_product(second, top, current) <= 0:
                        removed = self.stack.pop()
                        removed.is_hull = False
                        self.description = f"Step {self.step + 1}: Removing point ({removed.x:.0f}, {removed.y:.0f}) - makes clockwise turn"
                    else:
                        break
                
                self.stack.append(current)
                current.is_hull = True
                self.description = f"Step {self.step + 1}: Adding point ({current.x:.0f}, {current.y:.0f}) to hull"
                self.step += 1
                
                if self.current_point:
                    self.current_point.is_current = False
                
                return True
            else:
                self.hull = self.stack
                self.state = AlgorithmState.COMPLETED
                self.description = f"Completed! Convex hull has {len(self.hull)} vertices"
                return False
                
        return False

class JarvisMarch:
    """Jarvis March (Gift Wrapping) algorithm for computing convex hull"""
    
    def __init__(self, points: List[Point]):
        self.points = points.copy()
        self.hull = []
        self.step = 0
        self.current_point = None
        self.candidate_point = None
        self.state = AlgorithmState.IDLE
        self.leftmost = None
        self.description = ""
        self.checking_points = []
        
    def find_leftmost(self) -> Point:
        """Find the leftmost point"""
        leftmost = min(self.points, key=lambda p: (p.x, p.y))
        leftmost.is_pivot = True
        self.leftmost = leftmost
        self.description = f"Step 1: Found leftmost point at ({leftmost.x:.0f}, {leftmost.y:.0f})"
        return leftmost
    
    def execute_step(self) -> bool:
        """Execute one step of the algorithm. Returns True if algorithm continues."""
        if self.state == AlgorithmState.IDLE:
            self.find_leftmost()
            self.hull.append(self.leftmost)
            self.leftmost.is_hull = True
            self.current_point = self.leftmost
            self.state = AlgorithmState.RUNNING
            return True
            
        if self.state == AlgorithmState.RUNNING:
            # Find the most counter-clockwise point
            endpoint = self.points[0]
            
            for candidate in self.points:
                if endpoint == self.current_point or \
                   cross_product(self.current_point, endpoint, candidate) > 0:
                    endpoint = candidate
            
            endpoint.is_current = True
            self.candidate_point = endpoint
            
            # If we've wrapped around to the start, we're done
            if endpoint == self.hull[0]:
                self.state = AlgorithmState.COMPLETED
                self.description = f"Completed! Convex hull has {len(self.hull)} vertices"
                if self.candidate_point:
                    self.candidate_point.is_current = False
                return False
            
            # Add to hull
            if endpoint not in self.hull:
                self.hull.append(endpoint)
                endpoint.is_hull = True
                self.description = f"Step {len(self.hull)}: Adding point ({endpoint.x:.0f}, {endpoint.y:.0f}) to hull"
            
            if self.current_point:
                self.current_point.is_current = False
            
            self.current_point = endpoint
            self.step += 1
            return True
            
        return False

class Button:
    """Interactive button with hover effects"""
    
    def __init__(self, x: int, y: int, width: int, height: int, text: str, 
                 color: Tuple[int, int, int], hover_color: Tuple[int, int, int]):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.is_hovered = False
        self.font = pygame.font.Font(None, 28)
        
    def draw(self, surface: pygame.Surface):
        """Draw the button with hover effect"""
        color = self.hover_color if self.is_hovered else self.color
        
        # Draw shadow
        shadow_rect = self.rect.copy()
        shadow_rect.y += 4
        pygame.draw.rect(surface, (0, 0, 0, 100), shadow_rect, border_radius=8)
        
        # Draw button
        pygame.draw.rect(surface, color, self.rect, border_radius=8)
        pygame.draw.rect(surface, COLORS['text'], self.rect, 2, border_radius=8)
        
        # Draw text
        text_surface = self.font.render(self.text, True, COLORS['text'])
        text_rect = text_surface.get_rect(center=self.rect.center)
        surface.blit(text_surface, text_rect)
        
    def handle_event(self, event: pygame.event.Event) -> bool:
        """Handle mouse events. Returns True if button was clicked."""
        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                return True
        return False

class ConvexHullVisualizer:
    """Main visualizer application"""
    
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Computational Geometry - Convex Hull Visualizer")
        self.clock = pygame.time.Clock()
        self.running = True
        
        # State
        self.points = []
        self.algorithm = None
        self.auto_play = False
        self.step_delay = 500  # milliseconds
        self.last_step_time = 0
        
        # UI Elements
        self.setup_ui()
        
        # Fonts
        self.title_font = pygame.font.Font(None, 48)
        self.subtitle_font = pygame.font.Font(None, 32)
        self.text_font = pygame.font.Font(None, 24)
        
    def setup_ui(self):
        """Setup UI buttons and elements"""
        button_y = WINDOW_HEIGHT - 80
        button_width = 140
        button_height = 50
        spacing = 20
        
        start_x = 50
        
        self.buttons = {
            'graham': Button(start_x, button_y, button_width, button_height, 
                           "Graham Scan", COLORS['primary'], COLORS['primary_light']),
            'jarvis': Button(start_x + button_width + spacing, button_y, button_width, button_height,
                           "Jarvis March", COLORS['secondary'], COLORS['point_highlight']),
            'step': Button(start_x + 2 * (button_width + spacing), button_y, button_width, button_height,
                         "Next Step", COLORS['accent'], COLORS['success']),
            'auto': Button(start_x + 3 * (button_width + spacing), button_y, button_width, button_height,
                         "Auto Play", COLORS['success'], COLORS['warning']),
            'reset': Button(start_x + 4 * (button_width + spacing), button_y, button_width, button_height,
                          "Reset", COLORS['warning'], COLORS['error']),
            'random': Button(start_x + 5 * (button_width + spacing), button_y, button_width, button_height,
                           "Random", COLORS['point'], COLORS['point_highlight']),
            'clear': Button(start_x + 6 * (button_width + spacing), button_y, button_width, button_height,
                          "Clear All", COLORS['error'], COLORS['secondary']),
        }
        
    def draw_grid(self):
        """Draw background grid"""
        for x in range(0, WINDOW_WIDTH, 50):
            pygame.draw.line(self.screen, COLORS['grid'], (x, 0), (x, WINDOW_HEIGHT - 120), 1)
        for y in range(0, WINDOW_HEIGHT - 120, 50):
            pygame.draw.line(self.screen, COLORS['grid'], (0, y), (WINDOW_WIDTH, y), 1)
            
    def draw_hull(self):
        """Draw the convex hull lines"""
        if self.algorithm and len(self.algorithm.hull) > 1:
            hull_points = [(int(p.x), int(p.y)) for p in self.algorithm.hull]
            
            # Draw filled polygon with transparency
            if len(hull_points) > 2:
                s = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
                pygame.draw.polygon(s, (*COLORS['hull_line'], 30), hull_points)
                self.screen.blit(s, (0, 0))
            
            # Draw hull edges with glow effect
            for i in range(len(hull_points)):
                start = hull_points[i]
                end = hull_points[(i + 1) % len(hull_points)]
                
                # Glow effect
                for width in range(8, 0, -2):
                    alpha = 30 + (8 - width) * 10
                    s = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
                    pygame.draw.line(s, (*COLORS['hull_line'], alpha), start, end, width)
                    self.screen.blit(s, (0, 0))
                
                # Main line
                pygame.draw.line(self.screen, COLORS['hull_line'], start, end, 3)
                
    def draw_info_panel(self):
        """Draw information panel"""
        panel_rect = pygame.Rect(0, WINDOW_HEIGHT - 120, WINDOW_WIDTH, 120)
        
        # Draw panel background with gradient
        for i in range(120):
            alpha = int(255 * (1 - i / 120))
            color = tuple(int(c * 0.3) for c in COLORS['surface'])
            pygame.draw.line(self.screen, (*color, alpha), 
                           (0, WINDOW_HEIGHT - 120 + i), 
                           (WINDOW_WIDTH, WINDOW_HEIGHT - 120 + i))
        
        pygame.draw.rect(self.screen, COLORS['surface'], panel_rect)
        pygame.draw.line(self.screen, COLORS['primary'], 
                        (0, WINDOW_HEIGHT - 120), (WINDOW_WIDTH, WINDOW_HEIGHT - 120), 3)
        
        # Draw buttons
        for button in self.buttons.values():
            button.draw(self.screen)
            
    def draw_stats(self):
        """Draw statistics and algorithm description"""
        stats_x = 20
        stats_y = 20
        
        # Title
        title = self.title_font.render("Convex Hull Visualizer", True, COLORS['text'])
        self.screen.blit(title, (stats_x, stats_y))
        
        # Stats
        stats_y += 60
        stats = [
            f"Points: {len(self.points)}",
            f"Hull Vertices: {len(self.algorithm.hull) if self.algorithm else 0}",
        ]
        
        if self.algorithm:
            algo_name = "Graham Scan" if isinstance(self.algorithm, GrahamScan) else "Jarvis March"
            stats.insert(0, f"Algorithm: {algo_name}")
            
        for stat in stats:
            text = self.text_font.render(stat, True, COLORS['text_secondary'])
            self.screen.blit(text, (stats_x, stats_y))
            stats_y += 30
            
        # Algorithm description
        if self.algorithm and self.algorithm.description:
            stats_y += 20
            desc_lines = self.wrap_text(self.algorithm.description, 600)
            for line in desc_lines:
                text = self.text_font.render(line, True, COLORS['accent'])
                self.screen.blit(text, (stats_x, stats_y))
                stats_y += 28
                
    def wrap_text(self, text: str, max_width: int) -> List[str]:
        """Wrap text to fit within max_width"""
        words = text.split()
        lines = []
        current_line = []
        
        for word in words:
            test_line = ' '.join(current_line + [word])
            if self.text_font.size(test_line)[0] <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]
                
        if current_line:
            lines.append(' '.join(current_line))
            
        return lines
        
    def add_random_points(self, count: int = 15):
        """Add random points to the canvas"""
        margin = 100
        for _ in range(count):
            x = random.randint(margin, WINDOW_WIDTH - margin)
            y = random.randint(margin, WINDOW_HEIGHT - 200)
            self.points.append(Point(x, y))
            
    def reset_algorithm(self):
        """Reset the current algorithm"""
        if self.algorithm:
            for point in self.points:
                point.is_hull = False
                point.is_current = False
                point.is_pivot = False
            self.algorithm = None
            self.auto_play = False
            
    def handle_events(self):
        """Handle pygame events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                
            # Handle button clicks
            for name, button in self.buttons.items():
                if button.handle_event(event):
                    self.handle_button_click(name)
                    
            # Add point on click (in canvas area)
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = event.pos
                if mouse_pos[1] < WINDOW_HEIGHT - 120:  # Not in button area
                    if not self.algorithm:  # Only add points when no algorithm running
                        self.points.append(Point(mouse_pos[0], mouse_pos[1]))
                        
    def handle_button_click(self, button_name: str):
        """Handle button click events"""
        if button_name == 'graham':
            if len(self.points) >= 3:
                self.reset_algorithm()
                self.algorithm = GrahamScan(self.points)
                
        elif button_name == 'jarvis':
            if len(self.points) >= 3:
                self.reset_algorithm()
                self.algorithm = JarvisMarch(self.points)
                
        elif button_name == 'step':
            if self.algorithm:
                self.algorithm.execute_step()
                
        elif button_name == 'auto':
            if self.algorithm:
                self.auto_play = not self.auto_play
                self.buttons['auto'].text = "Pause" if self.auto_play else "Auto Play"
                
        elif button_name == 'reset':
            self.reset_algorithm()
            
        elif button_name == 'random':
            self.reset_algorithm()
            self.points.clear()
            self.add_random_points()
            
        elif button_name == 'clear':
            self.reset_algorithm()
            self.points.clear()
            
    def update(self):
        """Update game state"""
        current_time = pygame.time.get_ticks()
        
        if self.auto_play and self.algorithm:
            if current_time - self.last_step_time > self.step_delay:
                continues = self.algorithm.execute_step()
                if not continues:
                    self.auto_play = False
                    self.buttons['auto'].text = "Auto Play"
                self.last_step_time = current_time
                
    def draw(self):
        """Draw everything"""
        self.screen.fill(COLORS['background'])
        
        # Draw grid
        self.draw_grid()
        
        # Draw convex hull
        self.draw_hull()
        
        # Draw points
        for point in self.points:
            point.draw(self.screen)
            
        # Draw UI
        self.draw_info_panel()
        self.draw_stats()
        
        pygame.display.flip()
        
    def run(self):
        """Main game loop"""
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
            
        pygame.quit()
        sys.exit()

def main():
    """Main entry point"""
    visualizer = ConvexHullVisualizer()
    visualizer.run()

if __name__ == "__main__":
    main()
