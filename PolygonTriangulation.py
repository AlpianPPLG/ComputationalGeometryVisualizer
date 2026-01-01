"""
Computational Geometry Visualizer - Polygon Triangulation
Implements ear clipping algorithm for polygon triangulation
with interactive polygon creation and step-by-step visualization.
"""

import pygame
import math
import random
from typing import List, Tuple, Optional
from enum import Enum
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
    'polygon_edge': (34, 211, 238),
    'diagonal': (236, 72, 153),
    'ear': (251, 191, 36),
    'grid': (51, 65, 85),
}

class Point:
    """Represents a 2D point"""
    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y
        self.is_ear = False
        self.is_current = False
        
    def __repr__(self):
        return f"Point({self.x:.1f}, {self.y:.1f})"
    
    def distance_to(self, other: 'Point') -> float:
        return math.sqrt((self.x - other.x)**2 + (self.y - other.y)**2)
    
    def draw(self, surface: pygame.Surface):
        """Draw the point"""
        if self.is_ear:
            color = COLORS['ear']
            radius = 9
        elif self.is_current:
            color = COLORS['warning']
            radius = 8
        else:
            color = COLORS['point']
            radius = 6
            
        # Glow
        for i in range(3):
            glow_radius = radius + (3 - i) * 2
            glow_color = (*color[:3], 50 - i * 15)
            s = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, glow_color, (glow_radius, glow_radius), glow_radius)
            surface.blit(s, (int(self.x - glow_radius), int(self.y - glow_radius)))
        
        pygame.draw.circle(surface, color, (int(self.x), int(self.y)), radius)
        pygame.draw.circle(surface, COLORS['text'], (int(self.x), int(self.y)), radius, 2)

def cross_product(o: Point, a: Point, b: Point) -> float:
    """Calculate cross product of vectors OA and OB"""
    return (a.x - o.x) * (b.y - o.y) - (a.y - o.y) * (b.x - o.x)

def point_in_triangle(p: Point, a: Point, b: Point, c: Point) -> bool:
    """Check if point p is inside triangle abc"""
    d1 = cross_product(a, b, p)
    d2 = cross_product(b, c, p)
    d3 = cross_product(c, a, p)
    
    has_neg = (d1 < 0) or (d2 < 0) or (d3 < 0)
    has_pos = (d1 > 0) or (d2 > 0) or (d3 > 0)
    
    return not (has_neg and has_pos)

def is_convex_vertex(prev: Point, curr: Point, next: Point) -> bool:
    """Check if vertex is convex (interior angle < 180)"""
    return cross_product(prev, curr, next) > 0

def is_ear(vertices: List[Point], i: int) -> bool:
    """Check if vertex i is an ear"""
    n = len(vertices)
    prev = vertices[(i - 1) % n]
    curr = vertices[i]
    next = vertices[(i + 1) % n]
    
    # Must be convex
    if not is_convex_vertex(prev, curr, next):
        return False
    
    # Check if any other vertex is inside the triangle
    for j in range(n):
        if j == i or j == (i - 1) % n or j == (i + 1) % n:
            continue
        if point_in_triangle(vertices[j], prev, curr, next):
            return False
            
    return True

class Triangle:
    """Represents a triangle"""
    def __init__(self, p1: Point, p2: Point, p3: Point):
        self.vertices = [p1, p2, p3]
        self.color = self.generate_color()
        
    def generate_color(self) -> Tuple[int, int, int]:
        """Generate a random pastel color"""
        hue = random.randint(0, 360)
        return self.hsv_to_rgb(hue, 0.5, 0.9)
    
    def hsv_to_rgb(self, h: float, s: float, v: float) -> Tuple[int, int, int]:
        """Convert HSV to RGB"""
        h = h / 60.0
        c = v * s
        x = c * (1 - abs(h % 2 - 1))
        m = v - c
        
        if h < 1:
            r, g, b = c, x, 0
        elif h < 2:
            r, g, b = x, c, 0
        elif h < 3:
            r, g, b = 0, c, x
        elif h < 4:
            r, g, b = 0, x, c
        elif h < 5:
            r, g, b = x, 0, c
        else:
            r, g, b = c, 0, x
            
        return (int((r + m) * 255), int((g + m) * 255), int((b + m) * 255))
        
    def draw(self, surface: pygame.Surface):
        """Draw the triangle"""
        points = [(int(v.x), int(v.y)) for v in self.vertices]
        
        # Draw filled triangle with transparency
        s = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        pygame.draw.polygon(s, (*self.color, 80), points)
        surface.blit(s, (0, 0))
        
        # Draw edges
        pygame.draw.polygon(surface, COLORS['diagonal'], points, 2)

class EarClipping:
    """Ear clipping algorithm for polygon triangulation"""
    
    def __init__(self, vertices: List[Point]):
        self.original_vertices = vertices.copy()
        self.vertices = vertices.copy()
        self.triangles = []
        self.current_ear = None
        self.step = 0
        self.completed = False
        
    def find_ears(self) -> List[int]:
        """Find all ear vertices"""
        ears = []
        for i in range(len(self.vertices)):
            if is_ear(self.vertices, i):
                ears.append(i)
                self.vertices[i].is_ear = True
            else:
                self.vertices[i].is_ear = False
        return ears
        
    def execute_step(self) -> bool:
        """Execute one step of triangulation"""
        if len(self.vertices) < 3:
            self.completed = True
            return False
            
        if len(self.vertices) == 3:
            # Last triangle
            self.triangles.append(Triangle(*self.vertices))
            self.completed = True
            return False
            
        # Find ears
        ears = self.find_ears()
        
        if not ears:
            # Shouldn't happen with valid simple polygon
            self.completed = True
            return False
            
        # Clip the first ear
        ear_idx = ears[0]
        n = len(self.vertices)
        prev = self.vertices[(ear_idx - 1) % n]
        curr = self.vertices[ear_idx]
        next = self.vertices[(ear_idx + 1) % n]
        
        # Create triangle
        self.triangles.append(Triangle(prev, curr, next))
        
        # Remove ear vertex
        self.current_ear = curr
        self.vertices.pop(ear_idx)
        
        self.step += 1
        return True
        
    def reset(self):
        """Reset the algorithm"""
        self.vertices = self.original_vertices.copy()
        self.triangles = []
        self.current_ear = None
        self.step = 0
        self.completed = False
        for v in self.vertices:
            v.is_ear = False
            v.is_current = False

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

class PolygonTriangulationVisualizer:
    """Main visualizer for polygon triangulation"""
    
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Polygon Triangulation - Ear Clipping")
        self.clock = pygame.time.Clock()
        self.running = True
        
        # State
        self.polygon_vertices = []
        self.is_drawing_polygon = False
        self.algorithm = None
        self.auto_play = False
        self.step_delay = 800
        self.last_step_time = 0
        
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
            'start': Button(start_x, button_y, button_width, button_height,
                          "Start Drawing", COLORS['primary'], COLORS['primary_light']),
            'finish': Button(start_x + button_width + spacing, button_y, button_width, button_height,
                           "Finish Polygon", COLORS['success'], COLORS['warning']),
            'triangulate': Button(start_x + 2 * (button_width + spacing), button_y, button_width, button_height,
                                "Triangulate", COLORS['secondary'], COLORS['point']),
            'step': Button(start_x + 3 * (button_width + spacing), button_y, button_width, button_height,
                         "Next Step", COLORS['accent'], COLORS['success']),
            'auto': Button(start_x + 4 * (button_width + spacing), button_y, button_width, button_height,
                         "Auto Play", COLORS['warning'], COLORS['error']),
            'random': Button(start_x + 5 * (button_width + spacing), button_y, button_width, button_height,
                           "Random", COLORS['point'], COLORS['primary_light']),
            'clear': Button(start_x + 6 * (button_width + spacing), button_y, button_width, button_height,
                          "Clear", COLORS['error'], COLORS['secondary']),
        }
        
    def generate_random_polygon(self, num_vertices: int = 8):
        """Generate a random convex polygon"""
        self.polygon_vertices.clear()
        
        # Generate points on a circle and randomize
        center_x, center_y = WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 50
        radius = 250
        
        angles = sorted([random.uniform(0, 2 * math.pi) for _ in range(num_vertices)])
        
        for angle in angles:
            r = radius + random.uniform(-50, 50)
            x = center_x + r * math.cos(angle)
            y = center_y + r * math.sin(angle)
            self.polygon_vertices.append(Point(x, y))
            
        self.is_drawing_polygon = False
        
    def draw_grid(self):
        """Draw background grid"""
        for x in range(0, WINDOW_WIDTH, 50):
            pygame.draw.line(self.screen, COLORS['grid'], (x, 0), (x, WINDOW_HEIGHT - 120), 1)
        for y in range(0, WINDOW_HEIGHT - 120, 50):
            pygame.draw.line(self.screen, COLORS['grid'], (0, y), (WINDOW_WIDTH, y), 1)
            
    def draw_polygon(self):
        """Draw the polygon"""
        if len(self.polygon_vertices) < 2:
            return
            
        points = [(int(v.x), int(v.y)) for v in self.polygon_vertices]
        
        # Draw filled polygon
        if len(points) >= 3:
            s = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
            pygame.draw.polygon(s, (*COLORS['polygon_edge'], 40), points)
            self.screen.blit(s, (0, 0))
        
        # Draw edges with glow
        for i in range(len(points)):
            start = points[i]
            end = points[(i + 1) % len(points)] if not self.is_drawing_polygon or i < len(points) - 1 else points[i]
            
            if start != end:
                # Glow
                for width in range(6, 0, -2):
                    alpha = 20 + (6 - width) * 10
                    s = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
                    pygame.draw.line(s, (*COLORS['polygon_edge'], alpha), start, end, width)
                    self.screen.blit(s, (0, 0))
                
                pygame.draw.line(self.screen, COLORS['polygon_edge'], start, end, 3)
                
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
        
        title = self.title_font.render("Polygon Triangulation", True, COLORS['text'])
        self.screen.blit(title, (stats_x, stats_y))
        
        stats_y += 60
        
        stats = [
            f"Vertices: {len(self.polygon_vertices)}",
        ]
        
        if self.algorithm:
            stats.append(f"Triangles: {len(self.algorithm.triangles)}")
            stats.append(f"Remaining: {len(self.algorithm.vertices)}")
            if self.algorithm.completed:
                stats.append("✓ Triangulation Complete!")
        else:
            if self.is_drawing_polygon:
                stats.append("Click to add vertices")
            else:
                stats.append("Click 'Start Drawing' to begin")
                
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
                if self.is_drawing_polygon and not self.algorithm:
                    self.polygon_vertices.append(Point(event.pos[0], event.pos[1]))
                    
    def handle_button_click(self, button_name: str):
        """Handle button clicks"""
        if button_name == 'start':
            self.polygon_vertices.clear()
            self.is_drawing_polygon = True
            self.algorithm = None
            self.auto_play = False
            
        elif button_name == 'finish':
            self.is_drawing_polygon = False
            
        elif button_name == 'triangulate':
            if len(self.polygon_vertices) >= 3 and not self.is_drawing_polygon:
                self.algorithm = EarClipping(self.polygon_vertices)
                self.auto_play = False
                
        elif button_name == 'step':
            if self.algorithm and not self.algorithm.completed:
                self.algorithm.execute_step()
                
        elif button_name == 'auto':
            if self.algorithm:
                self.auto_play = not self.auto_play
                self.buttons['auto'].text = "Pause" if self.auto_play else "Auto Play"
                
        elif button_name == 'random':
            self.generate_random_polygon()
            self.algorithm = None
            self.auto_play = False
            
        elif button_name == 'clear':
            self.polygon_vertices.clear()
            self.algorithm = None
            self.is_drawing_polygon = False
            self.auto_play = False
            
    def update(self):
        """Update state"""
        current_time = pygame.time.get_ticks()
        
        if self.auto_play and self.algorithm and not self.algorithm.completed:
            if current_time - self.last_step_time > self.step_delay:
                continues = self.algorithm.execute_step()
                if not continues:
                    self.auto_play = False
                    self.buttons['auto'].text = "Auto Play"
                self.last_step_time = current_time
                
    def draw(self):
        """Draw everything"""
        self.screen.fill(COLORS['background'])
        self.draw_grid()
        
        # Draw triangles
        if self.algorithm:
            for triangle in self.algorithm.triangles:
                triangle.draw(self.screen)
                
        # Draw polygon
        self.draw_polygon()
        
        # Draw vertices
        vertices_to_draw = self.algorithm.vertices if self.algorithm else self.polygon_vertices
        for vertex in vertices_to_draw:
            vertex.draw(self.screen)
            
        self.draw_info_panel()
        self.draw_stats()
        
        pygame.display.flip()
        
    def run(self):
        """Main loop"""
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
            
        pygame.quit()
        sys.exit()

def main():
    visualizer = PolygonTriangulationVisualizer()
    visualizer.run()

if __name__ == "__main__":
    main()
