import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import math


class Key3D:
    def __init__(self, x, y, width, height, label, key_id):
        self.x = x
        self.y = y
        self.z = 0
        self.width = width
        self.height = height
        self.depth = 0.3
        self.label = label
        self.key_id = key_id
        self.pressed = False
        self.press_amount = 0
        self.color = (0.8, 0.8, 0.8)
        self.pressed_color = (0.4, 0.6, 1.0)
        self.output_text = ""

    def set_output(self, text):
        self.output_text = text

    def press(self):
        self.pressed = True
        self.press_amount = 0.2

    def update(self):
        if not self.pressed and self.press_amount > 0:
            self.press_amount -= 0.02
            if self.press_amount < 0:
                self.press_amount = 0

    def release(self):
        self.pressed = False

    def draw(self):
        z_offset = -self.press_amount
        color = self.pressed_color if self.pressed else self.color

        glPushMatrix()
        glTranslatef(self.x, self.y, z_offset)

        self._draw_box(self.width, self.height, self.depth, color)

        glPopMatrix()

    def _draw_box(self, w, h, d, color):
        glBegin(GL_QUADS)

        glColor3f(color[0], color[1], color[2])
        glVertex3f(0, 0, d)
        glVertex3f(w, 0, d)
        glVertex3f(w, h, d)
        glVertex3f(0, h, d)

        glColor3f(color[0] * 0.8, color[1] * 0.8, color[2] * 0.8)
        glVertex3f(0, 0, 0)
        glVertex3f(w, 0, 0)
        glVertex3f(w, 0, d)
        glVertex3f(0, 0, d)

        glVertex3f(0, h, 0)
        glVertex3f(w, h, 0)
        glVertex3f(w, h, d)
        glVertex3f(0, h, d)

        glColor3f(color[0] * 0.7, color[1] * 0.7, color[2] * 0.7)
        glVertex3f(0, 0, 0)
        glVertex3f(0, h, 0)
        glVertex3f(0, h, d)
        glVertex3f(0, 0, d)

        glVertex3f(w, 0, 0)
        glVertex3f(w, h, 0)
        glVertex3f(w, h, d)
        glVertex3f(w, 0, d)

        glColor3f(color[0] * 0.5, color[1] * 0.5, color[2] * 0.5)
        glVertex3f(0, 0, 0)
        glVertex3f(w, 0, 0)
        glVertex3f(w, h, 0)
        glVertex3f(0, h, 0)

        glEnd()


class Keyboard3D:
    def __init__(self, handler):
        self.handler = handler
        self.keys = {}
        self.width = 1280
        self.height = 720
        self.camera_angle_x = 30
        self.camera_angle_y = 0
        self.camera_distance = 20
        self.combo = []
        self.combo_timeout = 500
        self.last_key_time = 0
        self.combo_text = "Press any key!"
        self.esc_count = 0
        self.esc_last_time = 0
        self.esc_timeout = 500
        self.last_pressed_output = ""
        self._init_pygame()
        self._init_opengl()
        self._create_keyboard()
        self._load_key_outputs()

    def _init_pygame(self):
        pygame.init()
        pygame.display.gl_set_attribute(pygame.GL_MULTISAMPLEBUFFERS, 1)
        pygame.display.gl_set_attribute(pygame.GL_MULTISAMPLESAMPLES, 8)
        pygame.display.set_mode((self.width, self.height), DOUBLEBUF | OPENGL | RESIZABLE)
        pygame.display.set_caption("3D Keyboard")
        pygame.font.init()
        self.font = pygame.font.SysFont('Arial', 24)
        self.small_font = pygame.font.SysFont('Arial', 18)

    def _init_opengl(self):
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_MULTISAMPLE)
        glEnable(GL_LINE_SMOOTH)
        glEnable(GL_POLYGON_SMOOTH)
        glHint(GL_LINE_SMOOTH_HINT, GL_NICEST)
        glHint(GL_POLYGON_SMOOTH_HINT, GL_NICEST)
        glClearColor(0.2, 0.2, 0.2, 1.0)
        glMatrixMode(GL_PROJECTION)
        gluPerspective(45, (self.width / self.height), 0.1, 100.0)
        glMatrixMode(GL_MODELVIEW)

    def _create_keyboard(self):
        key_size = 0.9
        gap = 0.1

        layout = [
            (["escape", "f1", "f2", "f3", "f4", "f5", "f6", "f7", "f8", "f9", "f10", "f11", "f12"], 0, 4),
            (["`", "1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "-", "=", "backspace"], 0, 3),
            (["tab", "q", "w", "e", "r", "t", "y", "u", "i", "o", "p", "[", "]", "\\"], 0, 2),
            (["caps_lock", "a", "s", "d", "f", "g", "h", "j", "k", "l", ";", "'", "return"], 0, 1),
            (["shift_l", "z", "x", "c", "v", "b", "n", "m", ",", ".", "/", "shift_r"], 0, 0),
            (["control_l", "win_l", "alt_l", "space", "alt_r", "win_r", "app", "control_r"], 0, -1),
        ]

        special_widths = {
            "backspace": 1.8,
            "tab": 1.4,
            "caps_lock": 1.6,
            "return": 1.8,
            "shift_l": 2.0,
            "shift_r": 2.4,
            "space": 5.0,
            "control_l": 1.3,
            "control_r": 1.3,
            "win_l": 1.0,
            "win_r": 1.0,
            "alt_l": 1.2,
            "alt_r": 1.2,
            "app": 1.0,
            "escape": 0.9,
        }

        x_center = -7
        y_center = -1.5

        for row_keys, x_offset, y_pos in layout:
            x = x_offset + x_center
            for key_name in row_keys:
                width = special_widths.get(key_name, key_size)
                key_id = f"btn_{key_name}"
                label = key_name.upper() if len(key_name) == 1 else key_name.replace("_", " ").title()
                self.keys[key_name] = Key3D(x, y_pos + y_center, width, key_size, label, key_id)
                x += width + gap

        arrow_y = -2.5 + y_center
        self.keys["up"] = Key3D(11 + x_center, arrow_y + 1, key_size, key_size, "↑", "btn_up")
        self.keys["down"] = Key3D(11 + x_center, arrow_y, key_size, key_size, "↓", "btn_down")
        self.keys["left"] = Key3D(10 + x_center, arrow_y, key_size, key_size, "←", "btn_left")
        self.keys["right"] = Key3D(12 + x_center, arrow_y, key_size, key_size, "→", "btn_right")

    def _load_key_outputs(self):
        for key_name, key_obj in self.keys.items():
            button_id = f"btn_{key_name}"
            for button in self.handler.buttons:
                if button["id"] == button_id:
                    key_obj.set_output(button.get("output", ""))
                    break

    def _handle_key_press(self, event):
        key_name = pygame.key.name(event.key).lower().replace(" ", "_")

        key_map = {
            "left_shift": "shift_l",
            "right_shift": "shift_r",
            "left_ctrl": "control_l",
            "right_ctrl": "control_r",
            "left_alt": "alt_l",
            "right_alt": "alt_r",
            "left_meta": "win_l",
            "right_meta": "win_r",
            "caps_lock": "caps_lock",
            "backspace": "backspace",
            "return": "return",
            "tab": "tab",
            "escape": "escape",
        }

        key_name = key_map.get(key_name, key_name)

        if key_name in self.keys:
            self.keys[key_name].press()
            self.last_pressed_output = self.keys[key_name].output_text

        current_time = pygame.time.get_ticks()
        if current_time - self.last_key_time > self.combo_timeout:
            self.combo = []
        self.last_key_time = current_time

        button_id = f"btn_{key_name}"
        output = self.handler.handle_press(button_id)
        if output:
            self.combo.append(output)
        else:
            self.combo.append(key_name.upper())

        self.combo_text = " + ".join(self.combo)

    def _handle_key_release(self, event):
        key_name = pygame.key.name(event.key).lower().replace(" ", "_")

        key_map = {
            "left_shift": "shift_l",
            "right_shift": "shift_r",
            "left_ctrl": "control_l",
            "right_ctrl": "control_r",
            "left_alt": "alt_l",
            "right_alt": "alt_r",
            "left_meta": "win_l",
            "right_meta": "win_r",
            "caps_lock": "caps_lock",
            "backspace": "backspace",
            "return": "return",
            "tab": "tab",
            "escape": "escape",
        }

        key_name = key_map.get(key_name, key_name)

        if key_name in self.keys:
            self.keys[key_name].release()

    def _draw_hud(self):
        # Create a surface to draw all text
        hud_surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        hud_surface.fill((0, 0, 0, 0))

        # Draw combo text at top
        combo_render = self.font.render(self.combo_text, True, (255, 255, 255))
        combo_rect = combo_render.get_rect(center=(self.width // 2, 40))
        hud_surface.blit(combo_render, combo_rect)

        # Draw last pressed key output
        if self.last_pressed_output:
            output_render = self.small_font.render(f"Output: {self.last_pressed_output}", True, (200, 200, 200))
            output_rect = output_render.get_rect(center=(self.width // 2, 80))
            hud_surface.blit(output_render, output_rect)

        # Draw instructions
        instructions = "Triple-press ESC to exit | Drag mouse to rotate | Scroll to zoom"
        inst_render = self.small_font.render(instructions, True, (150, 150, 150))
        inst_rect = inst_render.get_rect(center=(self.width // 2, self.height - 30))
        hud_surface.blit(inst_render, inst_rect)

        # Convert surface to OpenGL texture and draw
        text_data = pygame.image.tostring(hud_surface, "RGBA", True)

        glMatrixMode(GL_PROJECTION)
        glPushMatrix()
        glLoadIdentity()
        glOrtho(0, self.width, 0, self.height, -1, 1)
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        glLoadIdentity()

        glDisable(GL_DEPTH_TEST)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        glRasterPos2i(0, 0)
        glDrawPixels(self.width, self.height, GL_RGBA, GL_UNSIGNED_BYTE, text_data)

        glDisable(GL_BLEND)
        glEnable(GL_DEPTH_TEST)

        glMatrixMode(GL_PROJECTION)
        glPopMatrix()
        glMatrixMode(GL_MODELVIEW)
        glPopMatrix()

    def run(self):
        clock = pygame.time.Clock()
        mouse_dragging = False
        last_mouse_pos = (0, 0)

        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        if "escape" in self.keys:
                            self.keys["escape"].press()

                        current_time = pygame.time.get_ticks()
                        if current_time - self.esc_last_time < self.esc_timeout:
                            self.esc_count += 1
                        else:
                            self.esc_count = 1
                        self.esc_last_time = current_time

                        if self.esc_count >= 3:
                            running = False
                    else:
                        self._handle_key_press(event)
                elif event.type == pygame.KEYUP:
                    if event.key == pygame.K_ESCAPE:
                        if "escape" in self.keys:
                            self.keys["escape"].release()
                    else:
                        self._handle_key_release(event)
                elif event.type == pygame.VIDEORESIZE:
                    self.width, self.height = event.w, event.h
                    pygame.display.set_mode((self.width, self.height), DOUBLEBUF | OPENGL | RESIZABLE)
                    glMatrixMode(GL_PROJECTION)
                    glLoadIdentity()
                    gluPerspective(45, (self.width / self.height), 0.1, 100.0)
                    glMatrixMode(GL_MODELVIEW)
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        mouse_dragging = True
                        last_mouse_pos = event.pos
                elif event.type == pygame.MOUSEBUTTONUP:
                    if event.button == 1:
                        mouse_dragging = False
                elif event.type == pygame.MOUSEMOTION:
                    if mouse_dragging:
                        dx = event.pos[0] - last_mouse_pos[0]
                        dy = event.pos[1] - last_mouse_pos[1]
                        self.camera_angle_y += dx * 0.5
                        self.camera_angle_x += dy * 0.5
                        self.camera_angle_x = max(-90, min(90, self.camera_angle_x))
                        last_mouse_pos = event.pos
                elif event.type == pygame.MOUSEWHEEL:
                    self.camera_distance -= event.y
                    self.camera_distance = max(5, min(40, self.camera_distance))

            for key in self.keys.values():
                key.update()

            glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
            glLoadIdentity()

            cam_x = self.camera_distance * math.sin(math.radians(self.camera_angle_y)) * math.cos(math.radians(self.camera_angle_x))
            cam_y = self.camera_distance * math.sin(math.radians(self.camera_angle_x))
            cam_z = self.camera_distance * math.cos(math.radians(self.camera_angle_y)) * math.cos(math.radians(self.camera_angle_x))

            gluLookAt(-cam_x, -cam_y + 5, cam_z, 0, 0, 0, 0, 0, 1)

            for key in self.keys.values():
                key.draw()

            self._draw_hud()

            pygame.display.flip()
            clock.tick(60)

        pygame.quit()