from __future__ import annotations
from typing import List, Optional, Union, Any, Tuple, Dict
from dataclasses import is_dataclass
from pathlib import Path

from lexer import Token
from ast_nodes import (
    Program, FunctionDecl, VarDecl, Type, 
    Assign, If, While, For, Return, Block, BinOp, UnaryOp, 
    Var, Num, StringLiteral, Call
)

# -----------------------------------------------------------
# Visualizador de AST genérico
# -----------------------------------------------------------

try:
    import matplotlib.pyplot as plt
    HAVE_MPL = True
except ImportError:
    HAVE_MPL = False

NodeLike = Any

# ----------------------------
# Rótulo amigável para cada nó
# ----------------------------
def node_label(n: NodeLike) -> str:
    tname = type(n).__name__
    if tname == "Program":      return "Program"
    if tname == "FunctionDecl": return f"Func({getattr(n, 'name', '?')})"
    if tname == "VarDecl":      return f"Decl({getattr(n, 'name', '?')})"
    if tname == "Type":         return f"Type({getattr(n, 'name', '?')})"
    if tname == "Assign":       return "Assign"
    if tname == "If":           return "If"
    if tname == "While":        return "While"
    if tname == "For":          return "For"
    if tname == "Return":       return "Return"
    if tname == "Block":        return "Block"
    if tname == "Call":         return f"Call({getattr(n, 'callee', '?')})"
    if tname == "BinOp":        return f"BinOp('{getattr(n, 'op', '?')}')"
    if tname == "UnaryOp":      return f"Unary('{getattr(n, 'op', '?')}')"
    if tname == "Var":          return f"Var({getattr(n, 'name', '?')})"
    if tname == "Num":          return f"Num({getattr(n, 'value', '?')})"
    if tname == "StringLiteral": return f"Str({getattr(n, 'value', '?')})"
    return tname

# ----------------------------------------
# Lista de filhos
# ----------------------------------------
def children(n: NodeLike) -> List[NodeLike]:
    tname = type(n).__name__
    if tname == "Program":      return getattr(n, "declarations", [])
    if tname == "FunctionDecl": 
        return [getattr(n, "return_type", None)] + getattr(n, "params", []) + [getattr(n, "body", None)]
    if tname == "VarDecl":      
        return [getattr(n, "type", None), getattr(n, "init", None)]
    if tname == "Assign":       return [getattr(n, "target", None), getattr(n, "value", None)]
    if tname == "If":
        lst = [getattr(n, "test", None), getattr(n, "then", None)]
        other = getattr(n, "otherwise", None)
        if other: lst.append(other)
        return lst
    if tname == "While":        return [getattr(n, "test", None), getattr(n, "body", None)]
    if tname == "For":          return [getattr(n, "init", None), getattr(n, "cond", None), getattr(n, "increment", None), getattr(n, "body", None)]
    if tname == "Return":       return [getattr(n, "value", None)]
    if tname == "Block":        return getattr(n, "body", [])
    if tname == "Call":         return getattr(n, "args", [])
    if tname == "BinOp":        return [getattr(n, "left", None), getattr(n, "right", None)]
    if tname == "UnaryOp":      return [getattr(n, "operand", None)]
    
    # Fallback
    if is_dataclass(n):
        out = []
        for k, v in n.__dict__.items():
            if k in ("line", "col", "op", "name", "value", "callee"): continue
            if isinstance(v, list): out.extend(v)
            elif v is not None: out.append(v)
        return [c for c in out if c is not None]
    return []

# -------------------------------------------------
# Layout recursivo
# -------------------------------------------------
def _compute_layout(n: NodeLike, x0=0.0, y0=0.0, y_spacing=1.5) -> Tuple[Dict[int,Tuple[float,float]], float]:
    ch = [c for c in children(n) if c is not None]
    if not ch:
        return ({id(n): (x0, y0)}, 1.0)

    pos = {}
    widths = []
    subs = []

    for c in ch:
        subpos, w = _compute_layout(c, 0, 0, y_spacing)
        pos.update(subpos)
        widths.append(w)
        subs.append(c)

    total_w = sum(widths) + (len(widths)-1)*0.5
    cur_x = x0 - total_w/2.0

    def shift(node, dx, dy):
        if id(node) in pos:
            x, y = pos[id(node)]
            pos[id(node)] = (x + dx, y + dy)
            for cc in children(node):
                if cc: shift(cc, dx, dy)

    for c, w in zip(subs, widths):
        cx = cur_x + w/2.0
        shift(c, cx, y0 - y_spacing)
        cur_x += w + 0.5

    pos[id(n)] = (x0, y0)
    return pos, total_w

# -----------------------------------------
# Desenhar árvore
# -----------------------------------------
def draw_tree(root: NodeLike, filename: Union[str, Path]):
    if not HAVE_MPL: return
    
    pos, _ = _compute_layout(root)
    fig, ax = plt.subplots(figsize=(12, 8))
    ax.set_axis_off()

    def draw_edges(node):
        if id(node) not in pos: return
        x, y = pos[id(node)]
        for c in children(node):
            if c and id(c) in pos:
                xc, yc = pos[id(c)]
                ax.plot([x, xc], [y-0.1, yc+0.1], 'k-', lw=1)
                draw_edges(c)

    def draw_nodes(node):
        if id(node) not in pos: return
        x, y = pos[id(node)]
        lbl = node_label(node)
        bbox = dict(boxstyle="round,pad=0.3", fc="#e0f0ff", ec="#404080", lw=1)
        ax.text(x, y, lbl, ha="center", va="center", bbox=bbox, fontsize=8)
        for c in children(node):
            if c: draw_nodes(c)

    draw_edges(root)
    draw_nodes(root)
    
    if pos:
        xs = [p[0] for p in pos.values()]
        ys = [p[1] for p in pos.values()]
        ax.set_xlim(min(xs)-1, max(xs)+1)
        ax.set_ylim(min(ys)-1, max(ys)+1)

    plt.tight_layout()
    plt.savefig(filename, dpi=100)
    plt.close(fig)

