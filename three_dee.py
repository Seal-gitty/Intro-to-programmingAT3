import numpy as np
import pyglet
import os
import ctypes
from pyglet.gl import *

window = pyglet.window.Window(800, 600, "3D Affine Transform Demo")

def read_shape(filename):
    """
    Reads a shape file containing two lists:
    1. vertices
    2. edges

    Returns:
        (vertices, edges)
    """

    with open(filename, "r") as f:
        content = f.read()

    # Split the file into the two list blocks
    lists = content.strip().split("]\n[")

    vertices = eval(lists[0] + "]")
    edges = eval("[" + lists[1])

    return vertices, edges

def read_position(filename):
    with open(filename, "r") as f:
        lines = f.readlines()

    angle = eval(lines[0].strip())
    translation = eval(lines[1].strip())

    return angle, translation


def on_key_press(symbol, modifiers):
    '''What pressing different keys will do:

    Up, down, left right arrow move the object in x, and y-axis

    Any key on the main keyboard moves oject backwards in z-axis

    Any key on Numpad moves object forward in z-axis

    ESC to quit and save position
    
    '''

    global translation
    global angle
    if symbol == pyglet.window.key.ESCAPE:
        write_current_position("position.txt")
        pyglet.app.exit()

    elif symbol == pyglet.window.key.LEFT:
        translation[0] -= 1

    elif symbol == pyglet.window.key.RIGHT:
        translation[0] += 1

    elif symbol == pyglet.window.key.UP:
        translation[1] += 1

    elif symbol == pyglet.window.key.DOWN:
        translation[1] -= 1

    elif symbol in NUMPAD_KEYS:
        translation[2] += 1      # move forward

    else:
        translation[2] -= 1      # move backward

NUMPAD_KEYS = (
    pyglet.window.key.NUM_0,
    pyglet.window.key.NUM_1,
    pyglet.window.key.NUM_2,
    pyglet.window.key.NUM_3,
    pyglet.window.key.NUM_4,
    pyglet.window.key.NUM_5,
    pyglet.window.key.NUM_6,
    pyglet.window.key.NUM_7,
    pyglet.window.key.NUM_8,
    pyglet.window.key.NUM_9,
    pyglet.window.key.NUM_ADD,
    pyglet.window.key.NUM_SUBTRACT,
    pyglet.window.key.NUM_MULTIPLY,
    pyglet.window.key.NUM_DIVIDE,
    pyglet.window.key.NUM_DECIMAL
)


@window.event
def on_mouse_press(x, y, button, modifiers):
    global angle

    if button == pyglet.window.mouse.LEFT:
        angle[1] -= 10

    elif button == pyglet.window.mouse.RIGHT:
        angle[1] += 10


def matrix_multiply(A, B):
    C = np.zeros((4,4))

    for i in range(4):
        for j in range(4):
            for k in range(4):
                C[i][j] += A[i][k] * B[k][j]

    return C

def transform(affine_matrix):
    '''This convenience function will convert your 4x4 affine transformation 
    matrix into the format that OpenGL expects.'''
    m_flattened = affine_matrix.T.flatten()
    matrix_gl = (GLfloat * 16)(*m_flattened)
    glMultMatrixf(matrix_gl)

def write_current_position(filename):
    """
    Save the current angle and translation to a file.
    """

    with open(filename, "w") as f:
        f.write(str(angle) + "\n")
        f.write(str(translation))

@window.event
def on_draw():
    global angle
    global translation

    window.clear()

    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(60, window.width/window.height, 0.1, 100)

    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    theta = np.radians(angle[1])

    translation_matrix = np.array([
        [1, 0, 0, translation[0]],
        [0, 1, 0, translation[1]],
        [0, 0, 1, translation[2]],
        [0, 0, 0, 1]
    ], dtype=float)

    rotation_y = np.array([
        [ np.cos(theta), 0, np.sin(theta), 0],
        [ 0,             1, 0,             0],
        [-np.sin(theta), 0, np.cos(theta), 0],
        [ 0,             0, 0,             1]
    ], dtype=float)

    affine_matrix = matrix_multiply(
        translation_matrix,
        rotation_y
    )

    transform(affine_matrix)

    glBegin(GL_LINES)

    for i in edges:
        glVertex3f(
            vertices[i*3],
            vertices[i*3 + 1],
            vertices[i*3 + 2]
        )

    glEnd()

vertices, edges = read_shape("shape.txt")
# read the shape from shape.txt

try:
    angle, translation = read_position("position.txt")
except FileNotFoundError:
    angle, translation = [0,0,0], [0,0,-5]
#read position and angle from position.txt

window.on_key_press = on_key_press
glEnable(GL_DEPTH_TEST)

mode = "normal"
if mode =="test":
    assert True
else:
    pyglet.app.run()