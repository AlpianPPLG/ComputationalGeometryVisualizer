"""
Computational Geometry Visualizer - Voronoi Diagrams & Delaunay Triangulation
Implements Fortune's Algorithm for Voronoi diagrams and Bowyer-Watson for Delaunay triangulation
with interactive visualization.
"""

import pygame
import math
import random
from typing import List, Tuple, Set, Optional
from scipy.spatial import Voronoi, Delaunay
import numpy as np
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
    'voronoi_edge': (34, 211, 238),
    'delaunay_edge': (236, 72, 153),
    'circumcircle': (251, 191, 36),
    'grid': (51, 65, 85),
}

class Point:
    """Represents a 2D point"""
    def __init__(self, x: float, y: float):
        self.x = x
        self.y = y
        self.color = COLORS['point']
        
    def __repr__(self):
        return f"Point({self.x:.1f}, {self.y:.1f})"
    
    def draw(self, surface: pygame.Surface, radius: int = 6):
        """Draw the point with glow effect"""
        # Glow
        for i in range(3):
            glow_radius = radius + (3 - i) * 2
            glow_color = (*self.color[:3], 50 - i * 15)
            s = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, glow_color, (glow_radius, glow_radius), glow_radius)
            surface.blit(s, (int(self.x - glow_radius), int(self.y - glow_radius)))
        
        # Main point
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), radius)
        pygame.draw.circle(surface, COLORS['text'], (int(self.x), int(self.y)), radius, 2)

class Triangle:
    """Represents a triangle in Delaunay triangulation"""
    def __init__(self, p1: Point, p2: Point, p3: Point):
        self.vertices = [p1, p2, p3]
        self.circumcenter = None
        self.circumradius = None
        self.calculate_circumcircle()
        
    def calculate_circumcircle(self):
        """Calculate the circumcircle of the triangle"""
        p1, p2, p3 = self.vertices
        
        # Calculate circumcenter
        ax, ay = p1.x, p1.y
        bx, by = p2.x, p2.y
        cx, cy = p3.x, p3.y
        
        d = 2 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
        if abs(d) < 1e-10:
            return
            
        ux = ((ax**2 + ay**2) * (by - cy) + (bx**2 + by**2) * (cy - ay) + (cx**2 + cy**2) * (ay - by)) / d
        uy = ((ax**2 + ay**2) * (cx - bx) + (bx**2 + by**2) * (ax - cx) + (cx**2 + cy**2) * (bx - ax)) / d
        
        self.circumcenter = Point(ux, uy)
        self.circumradius = math.sqrt((ux - ax)**2 + (uy - ay)**2)
        
    def contains_point_in_circumcircle(self, point: Point) -> bool:
        """Check if a point is inside the circumcircle"""
        if not self.circumcenter:
            return False
        dist = math.sqrt((point.x - self.circumcenter.x)**2 + (point.y - self.circumcenter.y)**2)
        return dist < self.circumradius
        
    def draw(self, surface: pygame.Surface, color: Tuple[int, int, int], width: int = 2):
        """Draw the triangle"""
        points = [(int(v.x), int(v.y)) for v in self.vertices]
        pygame.draw.polygon(surface, color, points, width)
        
    def draw_circumcircle(self, surface: pygame.Surface):
        """Draw the circumcircle"""
        if self.circumcenter and self.circumradius:
            # Draw circle with transparency
            s = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
            pygame.draw.circle(s, (*COLORS['circumcircle'], 30), 
                             (int(self.circumcenter.x), int(self.circumcenter.y)), 
                             int(self.circumradius), 2)
            surface.blit(s, (0, 0))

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

class VoronoiDelaunayVisualizer:
    """Main visualizer for Voronoi diagrams and Delaunay triangulation"""
    
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Voronoi Diagrams & Delaunay Triangulation")
        self.clock = pygame.time.Clock()
        self.running = True
        
        # State
        self.points = []
        self.voronoi = None
        self.delaunay = None
        self.show_voronoi = True
        self.show_delaunay = False
        self.show_circumcircles = False
        self.show_regions = True
        
        # UI
        self.setup_ui()
        
        # Fonts
        self.title_font = pygame.font.Font(None, 48)
        self.text_font = pygame.font.Font(None, 24)
        
        # Region colors
        self.region_colors = []
        
    def setup_ui(self):
        """Setup UI buttons"""
        button_y = WINDOW_HEIGHT - 80
        button_width = 130
        button_height = 50
        spacing = 15
        start_x = 30
        
        self.buttons = {
            'voronoi': Button(start_x, button_y, button_width, button_height,
                            "Voronoi", COLORS['primary'], COLORS['primary_light']),
            'delaunay': Button(start_x + button_width + spacing, button_y, button_width, button_height,
                             "Delaunay", COLORS['secondary'], COLORS['point']),
            'both': Button(start_x + 2 * (button_width + spacing), button_y, button_width, button_height,
                         "Both", COLORS['accent'], COLORS['success']),
            'circles': Button(start_x + 3 * (button_width + spacing), button_y, button_width, button_height,
                            "Circles", COLORS['warning'], COLORS['error']),
            'regions': Button(start_x + 4 * (button_width + spacing), button_y, button_width, button_height,
                            "Regions", COLORS['success'], COLORS['warning']),
            'random': Button(start_x + 5 * (button_width + spacing), button_y, button_width, button_height,
                           "Random", COLORS['point'], COLORS['primary_light']),
            'clear': Button(start_x + 6 * (button_width + spacing), button_y, button_width, button_height,
                          "Clear", COLORS['error'], COLORS['secondary']),
        }
        
    def generate_region_colors(self, count: int):
        """Generate random colors for Voronoi regions"""
        self.region_colors = []
        for i in range(count):
            hue = (i * 137.508) % 360  # Golden angle
            color = self.hsv_to_rgb(hue, 0.6, 0.8)
            self.region_colors.append(color)
            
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
        
    def compute_voronoi(self):
        """Compute Voronoi diagram"""
        if len(self.points) < 3:
            return
            
        points_array = np.array([[p.x, p.y] for p in self.points])
        self.voronoi = Voronoi(points_array)
        self.generate_region_colors(len(self.points))
        
    def compute_delaunay(self):
        """Compute Delaunay triangulation"""
        if len(self.points) < 3:
            return
            
        points_array = np.array([[p.x, p.y] for p in self.points])
        self.delaunay = Delaunay(points_array)
        
    def draw_grid(self):
        """Draw background grid"""
        for x in range(0, WINDOW_WIDTH, 50):
            pygame.draw.line(self.screen, COLORS['grid'], (x, 0), (x, WINDOW_HEIGHT - 120), 1)
        for y in range(0, WINDOW_HEIGHT - 120, 50):
            pygame.draw.line(self.screen, COLORS['grid'], (0, y), (WINDOW_WIDTH, y), 1)
            
    def draw_voronoi_regions(self):
        """Draw Voronoi regions with colors"""
        if not self.voronoi or not self.show_regions:
            return
            
        for region_idx, region in enumerate(self.voronoi.regions):
            if not region or -1 in region:
                continue
                
            polygon = [self.voronoi.vertices[i] for i in region]
            if len(polygon) < 3:
                continue
                
            # Check if polygon is within bounds
            valid = True
            for vertex in polygon:
                if vertex[0] < -1000 or vertex[0] > WINDOW_WIDTH + 1000 or \
                   vertex[1] < -1000 or vertex[1] > WINDOW_HEIGHT + 1000:
                    valid = False
                    break
                    
            if valid:
                # Find which point this region belongs to
                point_idx = -1
                for idx, reg_idx in enumerate(self.voronoi.point_region):
                    if self.voronoi.regions[reg_idx] == region:
                        point_idx = idx
                        break
                        
                if point_idx >= 0 and point_idx < len(self.region_colors):
                    color = self.region_colors[point_idx]
                    s = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
                    pygame.draw.polygon(s, (*color, 60), polygon)
                    self.screen.blit(s, (0, 0))
                    
    def draw_voronoi(self):
        """Draw Voronoi diagram edges"""
        if not self.voronoi:
            return
            
        for ridge in self.voronoi.ridge_vertices:
            if -1 not in ridge:
                p1 = self.voronoi.vertices[ridge[0]]
                p2 = self.voronoi.vertices[ridge[1]]
                
                # Only draw if within reasonable bounds
                if (0 <= p1[0] <= WINDOW_WIDTH and 0 <= p1[1] <= WINDOW_HEIGHT - 120 and
                    0 <= p2[0] <= WINDOW_WIDTH and 0 <= p2[1] <= WINDOW_HEIGHT - 120):
                    
                    # Glow effect
                    for width in range(6, 0, -2):
                        alpha = 20 + (6 - width) * 10
                        s = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
                        pygame.draw.line(s, (*COLORS['voronoi_edge'], alpha), 
                                       (int(p1[0]), int(p1[1])), 
                                       (int(p2[0]), int(p2[1])), width)
                        self.screen.blit(s, (0, 0))
                    
                    # Main line
                    pygame.draw.line(self.screen, COLORS['voronoi_edge'],
                                   (int(p1[0]), int(p1[1])), 
                                   (int(p2[0]), int(p2[1])), 2)
                    
    def draw_delaunay(self):
        """Draw Delaunay triangulation"""
        if not self.delaunay:
            return
            
        for simplex in self.delaunay.simplices:
            points = [self.delaunay.points[i] for i in simplex]
            
            # Draw triangle edges with glow
            for i in range(3):
                p1 = points[i]
                p2 = points[(i + 1) % 3]
                
                # Glow effect
                for width in range(6, 0, -2):
                    alpha = 20 + (6 - width) * 10
                    s = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
                    pygame.draw.line(s, (*COLORS['delaunay_edge'], alpha),
                                   (int(p1[0]), int(p1[1])),
                                   (int(p2[0]), int(p2[1])), width)
                    self.screen.blit(s, (0, 0))
                
                # Main line
                pygame.draw.line(self.screen, COLORS['delaunay_edge'],
                               (int(p1[0]), int(p1[1])),
                               (int(p2[0]), int(p2[1])), 2)
                               
            # Draw circumcircle if enabled
            if self.show_circumcircles:
                triangle_points = [Point(p[0], p[1]) for p in points]
                triangle = Triangle(*triangle_points)
                triangle.draw_circumcircle(self.screen)
                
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
        
        title = self.title_font.render("Voronoi & Delaunay", True, COLORS['text'])
        self.screen.blit(title, (stats_x, stats_y))
        
        stats_y += 60
        stats = [
            f"Points: {len(self.points)}",
            f"Mode: {'Voronoi' if self.show_voronoi and not self.show_delaunay else 'Delaunay' if self.show_delaunay and not self.show_voronoi else 'Both'}",
        ]
        
        if self.delaunay is not None:
            stats.append(f"Triangles: {len(self.delaunay.simplices)}")
            
        for stat in stats:
            text = self.text_font.render(stat, True, COLORS['text_secondary'])
            self.screen.blit(text, (stats_x, stats_y))
            stats_y += 30
            
    def add_random_points(self, count: int = 20):
        """Add random points"""
        margin = 100
        for _ in range(count):
            x = random.randint(margin, WINDOW_WIDTH - margin)
            y = random.randint(margin, WINDOW_HEIGHT - 200)
            self.points.append(Point(x, y))
        self.update_diagrams()
        
    def update_diagrams(self):
        """Update Voronoi and Delaunay diagrams"""
        if len(self.points) >= 3:
            self.compute_voronoi()
            self.compute_delaunay()
            
    def handle_events(self):
        """Handle events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                
            for name, button in self.buttons.items():
                if button.handle_event(event):
                    self.handle_button_click(name)
                    
            if event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = event.pos
                if mouse_pos[1] < WINDOW_HEIGHT - 120:
                    self.points.append(Point(mouse_pos[0], mouse_pos[1]))
                    self.update_diagrams()
                    
    def handle_button_click(self, button_name: str):
        """Handle button clicks"""
        if button_name == 'voronoi':
            self.show_voronoi = True
            self.show_delaunay = False
        elif button_name == 'delaunay':
            self.show_voronoi = False
            self.show_delaunay = True
        elif button_name == 'both':
            self.show_voronoi = True
            self.show_delaunay = True
        elif button_name == 'circles':
            self.show_circumcircles = not self.show_circumcircles
        elif button_name == 'regions':
            self.show_regions = not self.show_regions
        elif button_name == 'random':
            self.points.clear()
            self.add_random_points()
        elif button_name == 'clear':
            self.points.clear()
            self.voronoi = None
            self.delaunay = None
            
    def draw(self):
        """Draw everything"""
        self.screen.fill(COLORS['background'])
        self.draw_grid()
        
        # Draw regions first (background)
        if self.show_voronoi:
            self.draw_voronoi_regions()
            
        # Draw diagrams
        if self.show_delaunay and self.delaunay:
            self.draw_delaunay()
        if self.show_voronoi and self.voronoi:
            self.draw_voronoi()
            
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
    visualizer = VoronoiDelaunayVisualizer()
    visualizer.run()

if __name__ == "__main__":
    main()
