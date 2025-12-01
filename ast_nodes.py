from dataclasses import dataclass
from typing import List, Optional, Union

# AST Nodes
@dataclass
class Program:
    declarations: List[Union['FunctionDecl', 'VarDecl']]
    line: int = 1
    col: int = 1

@dataclass
class Type:
    name: str
    line: int = 1
    col: int = 1

@dataclass
class VarDecl:
    type: 'Type'
    name: str
    init: Optional['Expr'] = None
    line: int = 1
    col: int = 1

@dataclass
class FunctionDecl:
    return_type: 'Type'
    name: str
    params: List['VarDecl']
    body: 'Block'
    line: int = 1
    col: int = 1

@dataclass
class Assign:
    target: 'Var'
    value: 'Expr'
    line: int = 1
    col: int = 1

@dataclass
class If:
    test: 'Expr'
    then: 'Stmt'
    otherwise: Optional['Stmt'] = None
    line: int = 1
    col: int = 1

@dataclass
class While:
    test: 'Expr'
    body: 'Stmt'
    line: int = 1
    col: int = 1

@dataclass
class For:
    init: Optional[Union['VarDecl', 'Expr']]
    cond: Optional['Expr']
    increment: Optional['Expr']
    body: 'Stmt'
    line: int = 1
    col: int = 1

@dataclass
class Return:
    value: Optional['Expr'] = None
    line: int = 1
    col: int = 1

@dataclass
class Block:
    body: List['Stmt']
    line: int = 1
    col: int = 1

@dataclass
class BinOp:
    left: 'Expr'
    op: str
    right: 'Expr'
    line: int = 1
    col: int = 1

@dataclass
class UnaryOp:
    op: str
    operand: 'Expr'
    line: int = 1
    col: int = 1

@dataclass
class Var:
    name: str
    line: int = 1
    col: int = 1

@dataclass
class Num:
    value: str
    line: int = 1
    col: int = 1

@dataclass
class StringLiteral:
    value: str
    line: int = 1
    col: int = 1

@dataclass
class Bool:
    value: bool
    line: int = 1
    col: int = 1

@dataclass
class Call:
    callee: 'Expr'
    args: List['Expr']
    line: int = 1
    col: int = 1

@dataclass
class Index:
    target: 'Expr'
    index: 'Expr'
    line: int = 1
    col: int = 1

# Type aliases
Expr = Union[BinOp, UnaryOp, Var, Num, StringLiteral, Bool, Call, Index]
Stmt = Union[VarDecl, Assign, If, While, For, Return, Block, Expr]
