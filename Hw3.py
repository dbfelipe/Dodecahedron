import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import math
from math import sqrt

# golden raito calc (used in dodec)
phi = (1 + sqrt(5)) / 2

# just some size vars lol
a = 1 / sqrt(3)
b = a / phi
c = a * phi

# dodecahedron vertecies 
vertices = [
    (-a, -a, -a), (-a, -a, a), (-a, a, -a), (-a, a, a),
    (a, -a, -a), (a, -a, a), (a, a, -a), (a, a, a),
    (0, -b, -c), (0, -b, c), (0, b, -c), (0, b, c),
    (-b, -c, 0), (-b, c, 0), (b, -c, 0), (b, c, 0),
    (-c, 0, -b), (c, 0, -b), (-c, 0, b), (c, 0, b)
]

# each face has 5 points
faces = [
    (0, 8, 10, 2, 16),
    (0, 16, 18, 1, 12),
    (0, 12, 14, 4, 8),
    (1, 9, 11, 3, 18),
    (1, 18, 16, 0, 12),
    (2, 10, 6, 15, 13),
    (2, 13, 3, 18, 16),
    (3, 11, 7, 19, 18),
    (4, 14, 15, 6, 17),
    (4, 17, 19, 5, 14),
    (5, 19, 7, 11, 9),
    (5, 9, 1, 12, 14)
]

# make sure winding is ccw (weird bug if not)
faces = [tuple(reversed(face)) for face in faces]

def loadTexture(filename="onethrough12_clean.png"):
    # loading the image file 
    surface = pygame.image.load(filename)
    textureData = pygame.image.tostring(surface, "RGBA", True)
    width, height = surface.get_size()

    texid = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, texid)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0, GL_RGBA, GL_UNSIGNED_BYTE, textureData)
    return texid

def get_face_uv(face_index):
    # 3x4 grid on the image
    col = face_index % 3
    row = face_index // 3
    u_min = col / 3.0
    u_max = (col + 1) / 3.0
    v_min = row / 4.0
    v_max = (row + 1) / 4.0

    u_center = (u_min + u_max) / 2
    v_center = (v_min + v_max) / 2
    scale = 0.6  # made this smaller to stop stretchies
    u_range = (u_max - u_min) * scale / 2
    v_range = (v_max - v_min) * scale / 2

    uv_coords = []
    for i in range(5):
        angle = math.radians(-90 + i * 72)
        u = u_center + u_range * math.cos(angle)
        v = v_center + v_range * math.sin(angle)
        uv_coords.append((u, v))
    return uv_coords

def draw_dodec(texid):
    glEnable(GL_TEXTURE_2D)
    glBindTexture(GL_TEXTURE_2D, texid)
    glColor3f(1, 1, 1)  # show texture w/out weird tint

    for i, face in enumerate(faces):
        uv = get_face_uv(i)
        glBegin(GL_POLYGON)
        for tex_coord, vert_idx in zip(uv, face):
            glTexCoord2f(*tex_coord)
            glVertex3fv(vertices[vert_idx])
        glEnd()

    glDisable(GL_TEXTURE_2D)

    # draw lines just for looks
    glColor3f(0, 0, 0)
    glLineWidth(1.5)
    glBegin(GL_LINES)
    for face in faces:
        for i in range(5):
            glVertex3fv(vertices[face[i]])
            glVertex3fv(vertices[face[(i + 1) % 5]])
    glEnd()

pygame.init()
display = (800, 800)
pygame.display.set_mode(display, DOUBLEBUF | OPENGL)
pygame.display.set_caption("dodec with textures (12 faces)")

glEnable(GL_DEPTH_TEST)
glEnable(GL_TEXTURE_2D)
glTexEnvf(GL_TEXTURE_ENV, GL_TEXTURE_ENV_MODE, GL_MODULATE)
glClearColor(0.15, 0.15, 0.15, 1)

glMatrixMode(GL_PROJECTION)
gluPerspective(45, 1, 0.1, 50)
glMatrixMode(GL_MODELVIEW)
gluLookAt(0, -6, 0, 0, 0, 0, 0, 0, 1)
viewMatrix = glGetFloatv(GL_MODELVIEW_MATRIX)
glLoadIdentity()

texture_id = loadTexture("onethrough12_clean.png")
angle = 0
running = True

while running:
    for event in pygame.event.get():
        if event.type == QUIT or (event.type == KEYDOWN and event.key in [K_ESCAPE, K_RETURN]):
            running = False

    glLoadIdentity()
    glMultMatrixf(viewMatrix)
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glPushMatrix()
    glRotatef(20 + 10 * math.cos(angle * math.pi / 180), 1, 0, 0)
    glRotatef(angle, 0, 0, 1)
    glScalef(1.4, 1.4, 1.4)
    draw_dodec(texture_id)
    glPopMatrix()
    pygame.display.flip()
    pygame.time.wait(30)
    angle = (angle + 1) % 360

pygame.quit()
