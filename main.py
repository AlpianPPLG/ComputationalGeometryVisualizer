"""
Computational Geometry Visualizer - Main Menu
Launch different geometry visualization modules
"""

import pygame
import sys
import subprocess
import os

# Initialize Pygame
pygame.init()

# Constants
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 800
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
    'text': (248, 250, 252),
    'text_secondary': (148, 163, 184),
}

class MenuButton:
    """Menu button with hover effects and description"""
    
    def __init__(self, x: int, y: int, width: int, height: int, 
                 title: str, description: str, color: tuple, script: str):
        self.rect = pygame.Rect(x, y, width, height)
        self.title = title
        self.description = description
        self.color = color
        self.script = script
        self.is_hovered = False
        self.title_font = pygame.font.Font(None, 36)
        self.desc_font = pygame.font.Font(None, 22)
        
    def draw(self, surface: pygame.Surface):
        """Draw the menu button"""
        # Hover effect
        if self.is_hovered:
            # Glow effect
            for i in range(5):
                glow_rect = self.rect.inflate(i * 4, i * 4)
                alpha = 30 - i * 5
                s = pygame.Surface((glow_rect.width, glow_rect.height), pygame.SRCALPHA)
                pygame.draw.rect(s, (*self.color, alpha), s.get_rect(), border_radius=15)
                surface.blit(s, glow_rect.topleft)
        
        # Main button
        color = tuple(min(c + 30, 255) for c in self.color) if self.is_hovered else self.color
        pygame.draw.rect(surface, color, self.rect, border_radius=12)
        pygame.draw.rect(surface, COLORS['text'], self.rect, 3, border_radius=12)
        
        # Title
        title_surface = self.title_font.render(self.title, True, COLORS['text'])
        title_rect = title_surface.get_rect(centerx=self.rect.centerx, top=self.rect.top + 20)
        surface.blit(title_surface, title_rect)
        
        # Description (wrapped)
        desc_y = title_rect.bottom + 15
        words = self.description.split()
        lines = []
        current_line = []
        
        for word in words:
            test_line = ' '.join(current_line + [word])
            if self.desc_font.size(test_line)[0] <= self.rect.width - 40:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]
        if current_line:
            lines.append(' '.join(current_line))
        
        for line in lines:
            desc_surface = self.desc_font.render(line, True, COLORS['text_secondary'])
            desc_rect = desc_surface.get_rect(centerx=self.rect.centerx, top=desc_y)
            surface.blit(desc_surface, desc_rect)
            desc_y += 25
            
    def handle_event(self, event: pygame.event.Event) -> bool:
        """Handle mouse events"""
        if event.type == pygame.MOUSEMOTION:
            self.is_hovered = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                return True
        return False

class MainMenu:
    """Main menu application"""
    
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Computational Geometry Visualizer")
        self.clock = pygame.time.Clock()
        self.running = True
        
        # Fonts
        self.title_font = pygame.font.Font(None, 72)
        self.subtitle_font = pygame.font.Font(None, 32)
        self.text_font = pygame.font.Font(None, 24)
        
        # Setup menu buttons
        self.setup_buttons()
        
    def setup_buttons(self):
        """Setup menu buttons"""
        button_width = 450
        button_height = 120
        spacing = 20
        start_y = 160
        center_x = WINDOW_WIDTH // 2 - button_width // 2
        
        self.buttons = [
            MenuButton(
                center_x, start_y, button_width, button_height,
                "🔷 Convex Hull",
                "Graham Scan & Jarvis March algorithms with step-by-step visualization",
                COLORS['primary'],
                "ConvexHull.py"
            ),
            MenuButton(
                center_x, start_y + button_height + spacing, button_width, button_height,
                "🔶 Voronoi & Delaunay",
                "Voronoi diagrams and Delaunay triangulation with colored regions",
                COLORS['secondary'],
                "VoronoiDelaunay.py"
            ),
            MenuButton(
                center_x, start_y + 2 * (button_height + spacing), button_width, button_height,
                "🔸 Line Intersection",
                "Line segment intersections and closest pair of points algorithms",
                COLORS['accent'],
                "LineIntersection.py"
            ),
            MenuButton(
                center_x, start_y + 3 * (button_height + spacing), button_width, button_height,
                "🔺 Polygon Triangulation",
                "Ear clipping algorithm with interactive polygon drawing",
                COLORS['success'],
                "PolygonTriangulation.py"
            ),
        ]
        
    def draw_header(self):
        """Draw the header"""
        # Title
        title = self.title_font.render("Computational Geometry", True, COLORS['text'])
        title_rect = title.get_rect(centerx=WINDOW_WIDTH // 2, top=30)
        
        # Title glow
        for i in range(3):
            glow_surface = self.title_font.render("Computational Geometry", True, 
                                                  (*COLORS['primary'], 50 - i * 15))
            glow_rect = glow_surface.get_rect(centerx=WINDOW_WIDTH // 2 + i, top=30 + i)
            self.screen.blit(glow_surface, glow_rect)
        
        self.screen.blit(title, title_rect)
        
        # Subtitle
        subtitle = self.subtitle_font.render("Interactive Algorithm Visualizations", True, COLORS['text_secondary'])
        subtitle_rect = subtitle.get_rect(centerx=WINDOW_WIDTH // 2, top=title_rect.bottom + 10)
        self.screen.blit(subtitle, subtitle_rect)
        
        # Decorative line
        line_y = subtitle_rect.bottom + 20
        pygame.draw.line(self.screen, COLORS['primary'], 
                        (WINDOW_WIDTH // 2 - 200, line_y), 
                        (WINDOW_WIDTH // 2 + 200, line_y), 3)
        
    def draw_footer(self):
        """Draw the footer"""
        footer_text = "Click on any module to launch • Press ESC to exit"
        footer = self.text_font.render(footer_text, True, COLORS['text_secondary'])
        footer_rect = footer.get_rect(centerx=WINDOW_WIDTH // 2, bottom=WINDOW_HEIGHT - 20)
        self.screen.blit(footer, footer_rect)
        
    def draw_background_pattern(self):
        """Draw animated background pattern"""
        # Grid
        for x in range(0, WINDOW_WIDTH, 50):
            pygame.draw.line(self.screen, (51, 65, 85, 30), (x, 0), (x, WINDOW_HEIGHT), 1)
        for y in range(0, WINDOW_HEIGHT, 50):
            pygame.draw.line(self.screen, (51, 65, 85, 30), (0, y), (WINDOW_WIDTH, y), 1)
            
    def launch_module(self, script: str):
        """Launch a visualization module"""
        script_path = os.path.join(os.path.dirname(__file__), script)
        if os.path.exists(script_path):
            try:
                # Launch in a new process
                subprocess.Popen([sys.executable, script_path])
            except Exception as e:
                print(f"Error launching {script}: {e}")
        else:
            print(f"Script not found: {script_path}")
            
    def handle_events(self):
        """Handle events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                    
            for button in self.buttons:
                if button.handle_event(event):
                    self.launch_module(button.script)
                    
    def draw(self):
        """Draw everything"""
        self.screen.fill(COLORS['background'])
        self.draw_background_pattern()
        self.draw_header()
        
        # Draw buttons
        for button in self.buttons:
            button.draw(self.screen)
            
        self.draw_footer()
        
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
    menu = MainMenu()
    menu.run()

if __name__ == "__main__":
    main()
