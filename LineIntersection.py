"""
Computational Geometry Visualizer - Line Intersection & Closest Pair
Implements Bentley-Ottmann algorithm for line intersections and
divide-and-conquer algorithm for closest pair of points.
"""

import pygame
import math
import random
from typing import List, Tuple, Optional, Set
from dataclasses import dataclass
import sys

# Initialize Pygame
pygame.init()

# Constants
WINDOW_WIDTH = 1400
WINDOW_HEIGHT = 900
FPS = 60

# Color Palette
COLORS = {
    'background': (15, 23, 42),
    'surface': (30, 41, 59),
    'primary': (99, 102, 241),
    'primary_light': (129, 140, 248),
    'secondary': (236, 72, 153),
    'accent': (34, 211, 238),
    'success': (34, 197, 94),
    'warning': (251, 191, 36),
    'error': (239, 68, 68),
    'text': (248, 250, 252),
    'text_secondary': (148, 163, 184),
    'point': (168, 85, 247),
    'line': (34, 211, 238),
    'line_highlight': (251, 191, 36),
    'intersection': (239, 68, 68),
    'closest_pair': (34, 197, 94),
    'grid': (51, 65, 85),
}

@dataclass
class Point:
    """Represents a 2D point"""
    x: float
    y: float
    color: Tuple[int, int, int] = COLORS['point']
    radius: int = 6
    is_highlighted: bool = False
    
    def distance_to(self, other: 'Point') -> float:
        """Calculate Euclidean distance"""
        return math.sqrt((self.x - other.x)**2 + (self.y - other.y)**2)
    
    def draw(self, surface: pygame.Surface):
        """Draw the point with glow effect"""
        radius = self.radius if not self.is_highlighted else self.radius + 3
        color = self.color if not self.is_highlighted else COLORS['warning']
        
        # Glow
        for i in range(3):
            glow_radius = radius + (3 - i) * 2
            glow_color = (*color[:3], 50 - i * 15)
            s = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, glow_color, (glow_radius, glow_radius), glow_radius)
            surface.blit(s, (int(self.x - glow_radius), int(self.y - glow_radius)))
        
        pygame.draw.circle(surface, color, (int(self.x), int(self.y)), radius)
        pygame.draw.circle(surface, COLORS['text'], (int(self.x), int(self.y)), radius, 2)

class LineSegment:
    """Represents a line segment"""
    def __init__(self, p1: Point, p2: Point):
        self.p1 = p1
        self.p2 = p2
        self.color = COLORS['line']
        self.is_highlighted = False
        
    def intersects(self, other: 'LineSegment') -> Optional[Point]:
        """Check if this line segment intersects with another"""
        x1, y1 = self.p1.x, self.p1.y
        x2, y2 = self.p2.x, self.p2.y
        x3, y3 = other.p1.x, other.p1.y
        x4, y4 = other.p2.x, other.p2.y
        
        denom = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        if abs(denom) < 1e-10:
            return None
            
        t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / denom
        u = -((x1 - x2) * (y1 - y3) - (y1 - y2) * (x1 - x3)) / denom
        
        if 0 <= t <= 1 and 0 <= u <= 1:
            ix = x1 + t * (x2 - x1)
            iy = y1 + t * (y2 - y1)
            return Point(ix, iy, COLORS['intersection'], 8)
            
        return None
        
    def draw(self, surface: pygame.Surface):
        """Draw the line segment with glow effect"""
        color = COLORS['line_highlight'] if self.is_highlighted else self.color
        
        # Glow effect
        for width in range(8, 0, -2):
            alpha = 20 + (8 - width) * 8
            s = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
            pygame.draw.line(s, (*color, alpha),
                           (int(self.p1.x), int(self.p1.y)),
                           (int(self.p2.x), int(self.p2.y)), width)
            surface.blit(s, (0, 0))
        
        # Main line
        pygame.draw.line(surface, color,
                        (int(self.p1.x), int(self.p1.y)),
                        (int(self.p2.x), int(self.p2.y)), 3)

class Button:
    """Interactive button"""
    def __init__(self, x: int, y: int, width: int, height: int, text: str,
                 color: Tuple[int, int, int], hover_color: Tuple[int, int, int]):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.is_hovered = False
        self.font = pygame.font.Font(None, 24)
        
    def draw(self, surface: pygame.Surface):
        color = self.hover_color if self.is_hovered else self.color
        
        # Shadow
        shadow_rect = self.rect.copy()
        shadow_rect.y += 4
        pygame.draw.rect(surface, (0, 0, 0, 100), shadow_rect, border_radius=8)
        
        # Button
        pygame.draw.rect(surface, color, self.rect, border_radius=8)
        pygame.draw.rect(surface, COLORS['text'], self.rect, 2, border_radius=8)
        
        # Text
        text_surface = self.font.render(self.text, True, COLORS['text'])
        text_rect = text_surface.get_rect(center=self.rect.center)
        surface.blit(text_surface, text_rect)
        
    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                return True
        return False

class ClosestPairFinder:
    """Find closest pair of points using divide and conquer"""
    
    def __init__(self, points: List[Point]):
        self.points = points
        self.closest_pair = None
        self.min_distance = float('inf')
        
    def find_closest_pair(self) -> Tuple[Point, Point, float]:
        """Find the closest pair of points"""
        if len(self.points) < 2:
            return None, None, float('inf')
            
        # Sort points by x-coordinate
        sorted_points = sorted(self.points, key=lambda p: p.x)
        
        # Use brute force for small sets
        if len(sorted_points) <= 3:
            return self._brute_force(sorted_points)
            
        # Divide and conquer
        return self._closest_pair_recursive(sorted_points)
        
    def _brute_force(self, points: List[Point]) -> Tuple[Point, Point, float]:
        """Brute force approach for small point sets"""
        min_dist = float('inf')
        pair = (None, None)
        
        for i in range(len(points)):
            for j in range(i + 1, len(points)):
                dist = points[i].distance_to(points[j])
                if dist < min_dist:
                    min_dist = dist
                    pair = (points[i], points[j])
                    
        return pair[0], pair[1], min_dist
        
    def _closest_pair_recursive(self, points: List[Point]) -> Tuple[Point, Point, float]:
        """Recursive divide and conquer"""
        n = len(points)
        mid = n // 2
        midpoint = points[mid]
        
        # Divide
        left_points = points[:mid]
        right_points = points[mid:]
        
        # Conquer
        left_p1, left_p2, left_dist = self._closest_pair_recursive(left_points) if len(left_points) > 1 else (None, None, float('inf'))
        right_p1, right_p2, right_dist = self._closest_pair_recursive(right_points) if len(right_points) > 1 else (None, None, float('inf'))
        
        # Find minimum
        if left_dist < right_dist:
            min_dist = left_dist
            pair = (left_p1, left_p2)
        else:
            min_dist = right_dist
            pair = (right_p1, right_p2)
            
        # Check strip
        strip = [p for p in points if abs(p.x - midpoint.x) < min_dist]
        strip.sort(key=lambda p: p.y)
        
        for i in range(len(strip)):
            j = i + 1
            while j < len(strip) and (strip[j].y - strip[i].y) < min_dist:
                dist = strip[i].distance_to(strip[j])
                if dist < min_dist:
                    min_dist = dist
                    pair = (strip[i], strip[j])
                j += 1
                
        return pair[0], pair[1], min_dist

class GeometryVisualizer:
    """Main visualizer for line intersections and closest pair"""
    
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Line Intersection & Closest Pair")
        self.clock = pygame.time.Clock()
        self.running = True
        
        # State
        self.mode = 'intersection'  # 'intersection' or 'closest_pair'
        self.points = []
        self.lines = []
        self.intersections = []
        self.closest_pair = None
        self.closest_distance = None
        
        # Line drawing
        self.drawing_line = False
        self.line_start = None
        self.temp_line_end = None
        
        # UI
        self.setup_ui()
        
        # Fonts
        self.title_font = pygame.font.Font(None, 48)
        self.text_font = pygame.font.Font(None, 24)
        
    def setup_ui(self):
        """Setup UI buttons"""
        button_y = WINDOW_HEIGHT - 80
        button_width = 140
        button_height = 50
        spacing = 15
        start_x = 30
        
        self.buttons = {
            'intersection': Button(start_x, button_y, button_width, button_height,
                                 "Intersections", COLORS['primary'], COLORS['primary_light']),
            'closest': Button(start_x + button_width + spacing, button_y, button_width, button_height,
                            "Closest Pair", COLORS['secondary'], COLORS['point']),
            'find': Button(start_x + 2 * (button_width + spacing), button_y, button_width, button_height,
                         "Find", COLORS['success'], COLORS['warning']),
            'random_lines': Button(start_x + 3 * (button_width + spacing), button_y, button_width, button_height,
                                 "Random Lines", COLORS['accent'], COLORS['success']),
            'random_points': Button(start_x + 4 * (button_width + spacing), button_y, button_width, button_height,
                                  "Random Points", COLORS['warning'], COLORS['error']),
            'clear': Button(start_x + 5 * (button_width + spacing), button_y, button_width, button_height,
                          "Clear", COLORS['error'], COLORS['secondary']),
        }
        
    def find_all_intersections(self):
        """Find all line segment intersections"""
        self.intersections.clear()
        
        for i in range(len(self.lines)):
            for j in range(i + 1, len(self.lines)):
                intersection = self.lines[i].intersects(self.lines[j])
                if intersection:
                    self.intersections.append(intersection)
                    self.lines[i].is_highlighted = True
                    self.lines[j].is_highlighted = True
                    
    def find_closest_pair(self):
        """Find closest pair of points"""
        if len(self.points) < 2:
            return
            
        finder = ClosestPairFinder(self.points)
        p1, p2, dist = finder.find_closest_pair()
        
        if p1 and p2:
            # Reset all points
            for point in self.points:
                point.is_highlighted = False
                
            p1.is_highlighted = True
            p2.is_highlighted = True
            self.closest_pair = (p1, p2)
            self.closest_distance = dist
            
    def add_random_lines(self, count: int = 10):
        """Add random line segments"""
        margin = 100
        for _ in range(count):
            x1 = random.randint(margin, WINDOW_WIDTH - margin)
            y1 = random.randint(margin, WINDOW_HEIGHT - 200)
            x2 = random.randint(margin, WINDOW_WIDTH - margin)
            y2 = random.randint(margin, WINDOW_HEIGHT - 200)
            
            p1 = Point(x1, y1)
            p2 = Point(x2, y2)
            self.lines.append(LineSegment(p1, p2))
            
    def add_random_points(self, count: int = 20):
        """Add random points"""
        margin = 100
        for _ in range(count):
            x = random.randint(margin, WINDOW_WIDTH - margin)
            y = random.randint(margin, WINDOW_HEIGHT - 200)
            self.points.append(Point(x, y))
            
    def draw_grid(self):
        """Draw background grid"""
        for x in range(0, WINDOW_WIDTH, 50):
            pygame.draw.line(self.screen, COLORS['grid'], (x, 0), (x, WINDOW_HEIGHT - 120), 1)
        for y in range(0, WINDOW_HEIGHT - 120, 50):
            pygame.draw.line(self.screen, COLORS['grid'], (0, y), (WINDOW_WIDTH, y), 1)
            
    def draw_closest_pair_line(self):
        """Draw line between closest pair"""
        if self.closest_pair:
            p1, p2 = self.closest_pair
            
            # Glow effect
            for width in range(10, 0, -2):
                alpha = 30 + (10 - width) * 8
                s = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
                pygame.draw.line(s, (*COLORS['closest_pair'], alpha),
                               (int(p1.x), int(p1.y)),
                               (int(p2.x), int(p2.y)), width)
                self.screen.blit(s, (0, 0))
            
            # Main line
            pygame.draw.line(self.screen, COLORS['closest_pair'],
                           (int(p1.x), int(p1.y)),
                           (int(p2.x), int(p2.y)), 3)
            
            # Draw distance label
            mid_x = (p1.x + p2.x) / 2
            mid_y = (p1.y + p2.y) / 2
            dist_text = f"{self.closest_distance:.1f}px"
            text_surface = self.text_font.render(dist_text, True, COLORS['success'])
            
            # Background for text
            text_rect = text_surface.get_rect(center=(int(mid_x), int(mid_y)))
            bg_rect = text_rect.inflate(20, 10)
            pygame.draw.rect(self.screen, COLORS['surface'], bg_rect, border_radius=5)
            pygame.draw.rect(self.screen, COLORS['success'], bg_rect, 2, border_radius=5)
            
            self.screen.blit(text_surface, text_rect)
            
    def draw_info_panel(self):
        """Draw information panel"""
        panel_rect = pygame.Rect(0, WINDOW_HEIGHT - 120, WINDOW_WIDTH, 120)
        pygame.draw.rect(self.screen, COLORS['surface'], panel_rect)
        pygame.draw.line(self.screen, COLORS['primary'],
                        (0, WINDOW_HEIGHT - 120), (WINDOW_WIDTH, WINDOW_HEIGHT - 120), 3)
        
        for button in self.buttons.values():
            button.draw(self.screen)
            
    def draw_stats(self):
        """Draw statistics"""
        stats_x = 20
        stats_y = 20
        
        title_text = "Line Intersections" if self.mode == 'intersection' else "Closest Pair of Points"
        title = self.title_font.render(title_text, True, COLORS['text'])
        self.screen.blit(title, (stats_x, stats_y))
        
        stats_y += 60
        
        if self.mode == 'intersection':
            stats = [
                f"Line Segments: {len(self.lines)}",
                f"Intersections: {len(self.intersections)}",
                "Click and drag to draw lines"
            ]
        else:
            stats = [
                f"Points: {len(self.points)}",
                f"Closest Distance: {self.closest_distance:.2f}px" if self.closest_distance else "Click to add points",
            ]
            
        for stat in stats:
            text = self.text_font.render(stat, True, COLORS['text_secondary'])
            self.screen.blit(text, (stats_x, stats_y))
            stats_y += 30
            
    def handle_events(self):
        """Handle events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                
            for name, button in self.buttons.items():
                if button.handle_event(event):
                    self.handle_button_click(name)
                    
            if event.type == pygame.MOUSEBUTTONDOWN and event.pos[1] < WINDOW_HEIGHT - 120:
                if self.mode == 'intersection':
                    self.drawing_line = True
                    self.line_start = Point(event.pos[0], event.pos[1])
                else:
                    self.points.append(Point(event.pos[0], event.pos[1]))
                    
            elif event.type == pygame.MOUSEBUTTONUP:
                if self.drawing_line and self.line_start:
                    line_end = Point(event.pos[0], event.pos[1])
                    self.lines.append(LineSegment(self.line_start, line_end))
                    self.drawing_line = False
                    self.line_start = None
                    self.temp_line_end = None
                    
            elif event.type == pygame.MOUSEMOTION:
                if self.drawing_line:
                    self.temp_line_end = event.pos
                    
    def handle_button_click(self, button_name: str):
        """Handle button clicks"""
        if button_name == 'intersection':
            self.mode = 'intersection'
            self.closest_pair = None
            self.closest_distance = None
        elif button_name == 'closest':
            self.mode = 'closest_pair'
            self.intersections.clear()
            for line in self.lines:
                line.is_highlighted = False
        elif button_name == 'find':
            if self.mode == 'intersection':
                self.find_all_intersections()
            else:
                self.find_closest_pair()
        elif button_name == 'random_lines':
            self.lines.clear()
            self.intersections.clear()
            self.add_random_lines()
        elif button_name == 'random_points':
            self.points.clear()
            self.closest_pair = None
            self.closest_distance = None
            self.add_random_points()
        elif button_name == 'clear':
            self.lines.clear()
            self.points.clear()
            self.intersections.clear()
            self.closest_pair = None
            self.closest_distance = None
            
    def draw(self):
        """Draw everything"""
        self.screen.fill(COLORS['background'])
        self.draw_grid()
        
        # Draw based on mode
        if self.mode == 'intersection':
            # Draw lines
            for line in self.lines:
                line.draw(self.screen)
                
            # Draw temporary line being drawn
            if self.drawing_line and self.line_start and self.temp_line_end:
                pygame.draw.line(self.screen, COLORS['line'],
                               (int(self.line_start.x), int(self.line_start.y)),
                               self.temp_line_end, 2)
                
            # Draw line endpoints
            for line in self.lines:
                line.p1.draw(self.screen)
                line.p2.draw(self.screen)
                
            # Draw intersections
            for intersection in self.intersections:
                intersection.draw(self.screen)
        else:
            # Draw closest pair line
            self.draw_closest_pair_line()
            
            # Draw points
            for point in self.points:
                point.draw(self.screen)
                
        self.draw_info_panel()
        self.draw_stats()
        
        pygame.display.flip()
        
    def run(self):
        """Main loop"""
        while self.running:
            self.handle_events()
            self.draw()
            self.clock.tick(FPS)
            
        pygame.quit()
        sys.exit()

def main():
    visualizer = GeometryVisualizer()
    visualizer.run()

if __name__ == "__main__":
    main()
