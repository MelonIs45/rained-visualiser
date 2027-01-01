"""Draws the picture with the graphics card: the room, the water and the waterfalls, scaled into the window.

It follows the same steps as flatten, pour and scale in kernels.py, which draw the picture when the card can't be used.
"""
import math

import numpy as np
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QOffscreenSurface, QOpenGLContext, QPainter, QSurfaceFormat
from PyQt6.QtOpenGL import (QOpenGLShader, QOpenGLShaderProgram, QOpenGLVersionFunctionsFactory, QOpenGLVersionProfile,
                            QOpenGLVertexArrayObject)
from PyQt6.QtOpenGLWidgets import QOpenGLWidget
from PyQt6.QtWidgets import QWidget

TEXTURE, NEAREST, EDGE = 0x0DE1, 0x2600, 0x812F
WHOLE = 0x8236, 0x8D94, 0x1405          # one unsigned whole number for each pixel: how the card, and we, keep it
NUMBER = 0x822E, 0x1903, 0x1406         # one number
FOUR = 0x8814, 0x1908, 0x1406           # four numbers

CORNERS = """#version 410 core
void main() {       // one triangle that covers the window
    gl_Position = vec4(gl_VertexID == 1 ? 3.0 : -1.0, gl_VertexID == 2 ? 3.0 : -1.0, 0.0, 1.0);
}"""

PIXELS = """#version 410 core
out vec4 result;
uniform usampler2D dryRoom, wetRoom;    // 0xDDRRGGBB, where DD is the depth + 1, or 0 where there is nothing
uniform sampler2D surface;              // for each room pixel across: front edge, back edge, one step ago and now
uniform sampler2D fallList, fallsAt;    // the waterfalls, and which of them are in each room pixel across
uniform sampler2D noise;
uniform ivec2 roomCorner, roomSize, start, levelSize;
uniform ivec4 clip;
uniform vec2 startPart, camera;
uniform float zoom, windowHeight, dry, between, beat, slide;
uniform int samples, fallRows;
uniform bool water;
uniform vec3 nearColour, farColour;

uint pick(usampler2D picture, ivec2 p) {
    p -= roomCorner;
    return any(lessThan(p, ivec2(0))) || any(greaterThanEqual(p, roomSize)) ? 0u : texelFetch(picture, p, 0).r;
}

vec3 colour(uint c) {
    return vec3(float(c >> 16 & 255u), float(c >> 8 & 255u), float(c & 255u));
}

float cloud(float u, float v) {         // smoothed lookup in the repeating noise
    ivec2 size = textureSize(noise, 0);
    vec2 at = vec2(fract(u), fract(v)) * vec2(size) - 0.5;
    ivec2 a = ivec2(floor(at)), b = a + 1;
    vec2 f = at - floor(at);
    a = (a + size) % size;
    b = (b + size) % size;
    return mix(mix(texelFetch(noise, a, 0).r, texelFetch(noise, ivec2(b.x, a.y), 0).r, f.x),
               mix(texelFetch(noise, ivec2(a.x, b.y), 0).r, texelFetch(noise, b, 0).r, f.x), f.y);
}

bool fall(ivec2 p, int which, inout vec3 c) {
    vec4 box = texelFetch(fallList, ivec2(which, 0), 0);        // left, top, width, bottom
    if (p.y < int(box.y) || p.y >= int(ceil(box.w))) return false;
    float flow = texelFetch(fallList, ivec2(which, 1), 0).r;
    float up = (box.w - float(p.y) - 0.5) / (box.w - box.y);
    float across = (float(p.x) - box.x + 0.5) / box.z;
    float n = cloud((float(p.x) - camera.x + 0.5) / 1400.0 * 15.0, slide + (1.0 - (float(p.y) - camera.y + 0.5) / 800.0) * 0.2);
    float wave = sin((beat + n * 3.0) * 6.283185307) * 0.5 + 0.5;
    if (wave < 1.0 - flow || min(min(across, 1.0 - across) * 10.0, min(up, 1.0 - up) * 100.0) + wave < 1.0) return false;
    uint behind = pick(dryRoom, p - ivec2(0, int((wave - 0.5) * 20.8)));        // what is behind it looks bent
    float depth = behind == 0u ? 1.0 : (float(behind >> 24) - 1.0) / 30.0;
    depth = pow(floor((depth * 0.8 + wave * 0.2) * 10.0) / 10.0, 0.7);
    c = floor(mix(nearColour, farColour, depth));
    return true;
}

vec3 room(ivec2 p) {
    uint code = all(greaterThanEqual(p, clip.xy)) && all(lessThan(p, clip.zw)) ? pick(dryRoom, p) : 0u;
    int depth = int(code >> 24) - 1;
    if (depth < 0) return vec3(24.0, 24.0, 28.0);
    vec3 c = colour(code);
    if (any(lessThan(p, ivec2(0))) || p.x >= levelSize.x) return c;
    if (depth >= 5 && p.y < levelSize.y)        // the front of the level hides waterfalls
        for (int k = fallRows - 1; k >= 0; k--) {
            int which = int(texelFetch(fallsAt, ivec2(p.x, k), 0).r);
            if (which > 0 && fall(p, which - 1, c)) break;
        }
    if (!water) return c;
    vec4 front = mix(texelFetch(surface, ivec2(p.x, 0), 0), texelFetch(surface, ivec2(p.x, 2), 0), between);
    if (float(p.y) >= front.x) return float(depth) >= dry ? colour(pick(wetRoom, p)) : c;
    vec4 back = mix(texelFetch(surface, ivec2(p.x, 1), 0), texelFetch(surface, ivec2(p.x, 3), 0), between);
    if (float(p.y) < back.x) return c;
    float far = (front.x - float(p.y)) / (front.x - back.x);
    return float(depth) / 30.0 >= far - 0.075 + 0.095 * dry ? floor(mix(front.yzw, back.yzw, far)) : c;
}

void main() {
    vec2 at = vec2(floor(gl_FragCoord.x), windowHeight - 1.0 - floor(gl_FragCoord.y));
    vec3 sum = vec3(0.0);
    for (int v = 0; v < samples; v++)
        for (int u = 0; u < samples; u++)
            sum += room(start + ivec2(floor(startPart + (at + (vec2(u, v) + 0.5) / float(samples)) / zoom)));
    result = vec4(floor(sum / float(samples * samples)) / 255.0, 1.0);
}"""


def _kind():
    kind = QSurfaceFormat()
    kind.setVersion(4, 1)
    kind.setProfile(QSurfaceFormat.OpenGLContextProfile.CoreProfile)
    kind.setDepthBufferSize(0)
    kind.setStencilBufferSize(0)
    return kind


def _functions(context):
    """The card's drawing functions and its name. Raises an error that says why if it can't be used."""
    profile = QOpenGLVersionProfile()
    profile.setVersion(4, 1)
    profile.setProfile(QSurfaceFormat.OpenGLContextProfile.CoreProfile)
    gl = QOpenGLVersionFunctionsFactory.get(profile, context)
    if gl is None or not gl.initializeOpenGLFunctions():
        raise RuntimeError("the graphics card or its driver is too old (it needs OpenGL 4.1)")
    card = gl.glGetString(0x1F01) or ""
    if any(slow in card.lower() for slow in ("gdi generic", "llvmpipe", "softpipe", "basic render")):
        raise RuntimeError("there is no graphics driver")
    return gl, card


def problem():
    """Why the graphics card can't be used, or None. Ask before making a GpuScreen: with a bad driver that leaves the window black."""
    surface, context = QOffscreenSurface(), QOpenGLContext()
    surface.setFormat(_kind())
    surface.create()
    context.setFormat(_kind())
    if not context.create() or not context.makeCurrent(surface):
        return "the graphics card or its driver is too old (it needs OpenGL 4.1)"
    try:
        _functions(context)
    except Exception as e:
        return str(e) or type(e).__name__
    finally:
        context.doneCurrent()
    return None


class GpuScreen(QOpenGLWidget):
    """Lies over the canvas and shows what the canvas knows."""

    def __init__(self, canvas):
        super().__init__(canvas)
        self.setFormat(_kind())
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.canvas, self.gl, self.card, self.broken = canvas, None, "", False
        self.textures, self.kept = {}, {}       # name -> (texture, size), and what each was last filled with
        self.limit = self.frames = 0

    def initializeGL(self):
        try:
            self._prepare()
        except Exception as e:
            self._fail(e)

    def _prepare(self):
        context = self.context()
        gl, self.card = _functions(context)
        self.textures, self.kept = {}, {}
        self.limit = gl.glGetIntegerv(0x0D33)
        self.program = QOpenGLShaderProgram(context)
        for kind, text in ((QOpenGLShader.ShaderTypeBit.Vertex, CORNERS), (QOpenGLShader.ShaderTypeBit.Fragment, PIXELS)):
            if not self.program.addShaderFromSourceCode(kind, text):
                raise RuntimeError("the driver can't read the drawing code: " + self.program.log())
        if not self.program.link():
            raise RuntimeError("the driver can't use the drawing code: " + self.program.log())
        self.places = {}
        self.nothing = QOpenGLVertexArrayObject(context)
        self.nothing.create()
        self.gl = gl

    def _fail(self, error):
        if not self.broken:
            self.broken = True
            self.canvas.gpu_failed(str(error) or type(error).__name__)

    def _fill(self, unit, name, data, kind):
        """Hand an array to the card: rows from the top, one or four numbers for each pixel."""
        gl, size = self.gl, data.shape[:2]
        if max(size) > self.limit:
            raise RuntimeError("the room is too big for the graphics card")
        gl.glActiveTexture(0x84C0 + unit)
        texture, old = self.textures.get(name, (None, None))
        if texture is None:
            texture = gl.glGenTextures(1)
            gl.glBindTexture(TEXTURE, texture)
            for what, value in ((0x2801, NEAREST), (0x2800, NEAREST), (0x2802, EDGE), (0x2803, EDGE)):
                gl.glTexParameteri(TEXTURE, what, value)
        gl.glBindTexture(TEXTURE, texture)
        gl.glPixelStorei(0x0CF5, 4)
        data = np.ascontiguousarray(data)
        if old == size:
            gl.glTexSubImage2D(TEXTURE, 0, 0, 0, size[1], size[0], *kind[1:], data)
        else:
            gl.glTexImage2D(TEXTURE, 0, kind[0], size[1], size[0], 0, *kind[1:], data)
        self.textures[name] = texture, size

    def _changed(self, name, *now):
        """Is this something else than last time? Compares which objects they are, not what is in them."""
        old = self.kept.get(name)
        self.kept[name] = now
        return old is None or len(old) != len(now) or any(a is not b for a, b in zip(old, now))

    def _set(self, name, *values):
        """Set a number, or a few, in the drawing code."""
        gl = self.gl
        if name not in self.places:
            self.places[name] = self.program.uniformLocation(name)
        whole = all(isinstance(v, (int, np.integer)) for v in values)
        call = getattr(gl, f"glUniform{len(values)}{'i' if whole else 'f'}")
        call(self.places[name], *map(int if whole else float, values))

    def paintGL(self):
        if self.gl is None or self.broken:
            return
        try:
            self._draw()
            self.frames += 1
        except Exception as e:
            self._fail(e)

    def _draw(self):
        gl, canvas = self.gl, self.canvas
        ratio = self.devicePixelRatioF()
        w, h = max(1, round(self.width() * ratio)), max(1, round(self.height() * ratio))
        gl.glViewport(0, 0, w, h)
        gl.glDisable(0x0BE2)
        if not canvas.info:
            gl.glClearColor(0.0, 0.0, 0.0, 1.0)
            gl.glClear(0x4000)
            return
        canvas.drawn += 1
        canvas.move_on()
        info, level = canvas.info, canvas.info["level"]
        back, wet, left, top, real, real_wet, rl, rt, use_real = canvas.pictures()
        if self._changed("room", back, wet, use_real and real):
            right, bottom = left + back.shape[1], top + back.shape[0]
            corner = left, top
            if use_real:
                corner = min(left, rl), min(top, rt)
                right, bottom = max(right, rl + real.shape[1]), max(bottom, rt + real.shape[0])
            self.room = corner, (right - corner[0], bottom - corner[1])
            for unit, name, a, b in ((0, "dryRoom", back, real), (1, "wetRoom", wet, real_wet)):
                if use_real or a.shape != back.shape:
                    both = np.zeros((bottom - corner[1], right - corner[0]), np.uint32)
                    for part, x, y in ((a, left, top), (b, rl, rt))[:1 + use_real]:
                        both[y - corner[1]:y - corner[1] + part.shape[0], x - corner[0]:x - corner[0] + part.shape[1]] = part
                    a = both
                self._fill(unit, name, a, WHOLE)
        width, height = level.size[0] * 20, level.size[1] * 20
        water = canvas.edges_then is not None
        if water:
            if self._changed("surface", canvas.edges_then, canvas.edges_now):
                rows = np.empty((4, width, 4), np.float32)
                for k, edges in enumerate((canvas.edges_then, canvas.edges_now)):
                    for side in range(2):
                        rows[k * 2 + side, :, 0], rows[k * 2 + side, :, 1:] = edges[side], edges[side + 2]
                self._fill(2, "surface", rows, FOUR)
        if self._changed("falls", canvas.falls, level):
            self._falls(sorted(canvas.falls), width)
        if self._changed("noise", info["water"]["noise"]):
            self._fill(5, "noise", info["water"]["noise"].astype(np.float32), NUMBER)

        x, y, s = canvas.placement()
        s *= ratio
        clip, fall_time = canvas.clip(), canvas.fall_now()
        self.program.bind()
        for unit, name in enumerate(("dryRoom", "wetRoom", "surface", "fallList", "fallsAt", "noise")):
            self._set(name, unit)
            gl.glActiveTexture(0x84C0 + unit)
            gl.glBindTexture(TEXTURE, self.textures[name][0] if name in self.textures else 0)
        self._set("roomCorner", *self.room[0])
        self._set("roomSize", *self.room[1])
        self._set("levelSize", width, height)
        self._set("start", math.floor(x), math.floor(y))
        self._set("startPart", x - math.floor(x), y - math.floor(y))
        self._set("clip", *(math.ceil(max(-1e9, min(1e9, v))) for v in clip))
        self._set("camera", float(info["camera"][0]), float(info["camera"][1]))
        self._set("zoom", float(s))
        self._set("windowHeight", float(h))
        self._set("samples", 1 if abs(s - round(s)) < 0.01 else 2)
        self._set("water", int(water))
        self._set("dry", float(canvas.dry()))
        self._set("between", float(canvas.between))
        self._set("beat", 0.8 * fall_time / 5 % 1)
        self._set("slide", 1.8 * fall_time / 5 % 1)
        self._set("fallRows", self.fall_rows)
        self._set("nearColour", *map(float, info["water"]["near"]))
        self._set("farColour", *map(float, info["water"]["far"]))
        self.nothing.bind()
        gl.glDrawArrays(4, 0, 3)
        self.nothing.release()
        self.program.release()
        gl.glActiveTexture(0x84C0)
        error = gl.glGetError()
        if error:
            raise RuntimeError(f"the graphics card reported error {error}")

    def _falls(self, falls, width):
        """Tell the card where the waterfalls are. Ones in the same place get a row each, and the last is on top."""
        used = np.zeros(width, int)
        rows = []
        for i, (x, _, wide, _, _) in enumerate(falls):
            a, b = max(0, x), min(width, x + wide)
            if a >= b:
                continue
            k = int(used[a:b].max())
            if k == len(rows):
                rows.append(np.zeros(width, np.float32))
            rows[k][a:b] = i + 1
            used[a:b] = k + 1
        self.fall_rows = len(rows)
        if rows:
            self._fill(3, "fallList", np.array([[f[:4] for f in falls], [(f[4], 0, 0, 0) for f in falls]], np.float32), FOUR)
            self._fill(4, "fallsAt", np.array(rows), NUMBER)


class Marks(QWidget):
    """The numbered exits and the objects, drawn over the graphics card's picture."""

    def __init__(self, canvas):
        super().__init__(canvas)
        self.canvas = canvas
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setAttribute(Qt.WidgetAttribute.WA_NoSystemBackground)

    def paintEvent(self, _):
        if self.canvas.info:
            self.canvas.draw_marks(QPainter(self))
