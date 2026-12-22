"""Tiny expression builder for Geometry Nodes: write node math as Python arithmetic."""
import bpy

class G:
    def __init__(self, tree):
        self.t = tree; self.n = tree.nodes; self.l = tree.links; self.x = 0
    def node(self, typ, **props):
        nd = self.n.new(typ); self.x += 1; nd.location = (self.x * 30 % 3000, -(self.x // 100) * 300)
        for k, v in props.items(): setattr(nd, k, v)
        return nd
    def link(self, a, b): self.l.new(a, b)
    # wrap
    def S(self, v): return v if isinstance(v, X) else X(self, v)

class X:
    """wraps a float socket, a vector socket, or a python constant"""
    def __init__(self, g, v, vec=None):
        self.g = g; self.v = v
        if vec is None:
            vec = isinstance(v, (tuple, list)) or (hasattr(v, 'type') and v.type == 'VECTOR')
        self.vec = vec
    def _feed(self, sock):
        if isinstance(self.v, (int, float)): sock.default_value = self.v
        elif isinstance(self.v, (tuple, list)): sock.default_value = self.v
        else: self.g.link(self.v, sock)
    # scalar math
    def _m(self, op, o=None, o2=None):
        g = self.g
        if self.vec or (isinstance(o, X) and o.vec):
            return self._vm(op, o)
        nd = g.node('ShaderNodeMath', operation=op)
        self._feed(nd.inputs[0])
        if o is not None: g.S(o)._feed(nd.inputs[1])
        if o2 is not None: g.S(o2)._feed(nd.inputs[2])
        return X(g, nd.outputs[0], False)
    def _vm(self, op, o=None):
        g = self.g
        a, b = self, (g.S(o) if o is not None else None)
        vop = {'ADD': 'ADD', 'SUBTRACT': 'SUBTRACT', 'MULTIPLY': 'MULTIPLY', 'DIVIDE': 'DIVIDE'}[op]
        if not a.vec:  # scalar * vector
            if op == 'MULTIPLY': a, b = b, a
            else: a = g.vec3(a, a, a)
        if b is not None and not b.vec:
            if op in ('MULTIPLY', 'DIVIDE'):
                nd = g.node('ShaderNodeVectorMath', operation='SCALE')
                a._feed(nd.inputs[0])
                s = b if op == 'MULTIPLY' else (1.0 / b.v if isinstance(b.v, (int, float)) else g.S(1.0) / b)
                g.S(s)._feed(nd.inputs[3])
                return X(g, nd.outputs[0], True)
            b = g.vec3(b, b, b)
        nd = g.node('ShaderNodeVectorMath', operation=vop)
        a._feed(nd.inputs[0]); b._feed(nd.inputs[1])
        return X(g, nd.outputs[0], True)
    def __add__(s, o): return s._m('ADD', o)
    def __radd__(s, o): return s.g.S(o)._m('ADD', s)
    def __sub__(s, o): return s._m('SUBTRACT', o)
    def __rsub__(s, o): return s.g.S(o)._m('SUBTRACT', s)
    def __mul__(s, o): return s._m('MULTIPLY', o)
    def __rmul__(s, o): return s._m('MULTIPLY', o)
    def __truediv__(s, o): return s._m('DIVIDE', o)
    def __rtruediv__(s, o): return s.g.S(o)._m('DIVIDE', s)
    def __neg__(s): return s * -1.0
    def __pow__(s, o): return s._m('POWER', o)

def vec3(g, x, y, z):
    nd = g.node('ShaderNodeCombineXYZ')
    for i, c in enumerate((x, y, z)): g.S(c)._feed(nd.inputs[i])
    return X(g, nd.outputs[0], True)
G.vec3 = vec3

def f(g, op, *a):
    nd = g.node('ShaderNodeMath', operation=op)
    for i, v in enumerate(a): g.S(v)._feed(nd.inputs[i])
    return X(g, nd.outputs[0], False)
def vf(g, op, a, b=None, out=0):
    nd = g.node('ShaderNodeVectorMath', operation=op)
    g.S(a)._feed(nd.inputs[0])
    if b is not None: g.S(b)._feed(nd.inputs[1])
    o = nd.outputs['Value'] if op in ('DOT_PRODUCT', 'LENGTH', 'DISTANCE') else nd.outputs[0]
    return X(g, o, op not in ('DOT_PRODUCT', 'LENGTH', 'DISTANCE'))
def sep(g, v):
    nd = g.node('ShaderNodeSeparateXYZ'); g.S(v)._feed(nd.inputs[0])
    return [X(g, nd.outputs[i], False) for i in range(3)]
def clamp01(g, x): return f(g, 'MINIMUM', f(g, 'MAXIMUM', x, 0.0), 1.0)
def smooth(g, a, b, x):
    t = clamp01(g, (g.S(x) - a) / (b - a))
    return t * t * (3.0 - 2.0 * t)
def lerp(g, a, b, t): return g.S(a) + (g.S(b) - g.S(a)) * t
def gauss(g, x, c, w):
    d = (g.S(x) - c) / w
    return f(g, 'EXPONENT', -(d * d))
