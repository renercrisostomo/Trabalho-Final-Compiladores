import pytest
from pathlib import Path
from lexer import Lexer
from parcer import Parser
from ast_nodes import (
    Program, FunctionDecl, VarDecl, Block, If, While, For, Return, 
    Assign, BinOp, UnaryOp, Var, Num, StringLiteral, Call
)

# --- Helper Functions ---

def parse_source(source_code):
    lexer = Lexer(source_code)
    tokens = lexer.scan_tokens()
    parser = Parser(tokens)
    return parser.parse()

def parse_file(filename):
    path = Path(__file__).parent / "test_sources" / filename
    with open(path, "r", encoding="utf-8") as f:
        source = f.read()
    return parse_source(source)

# --- Testes de AST ---

def test_variables():
    source = """
    int x = 10;
    float y = 3.14;
    """
    program, errors = parse_source(source)
    
    assert not errors, f"Erros inesperados: {errors}"
    assert isinstance(program, Program)
    assert len(program.declarations) == 2
    
    decl1 = program.declarations[0]
    assert isinstance(decl1, VarDecl)
    assert decl1.name == "x"
    assert decl1.type.name == "int"
    assert isinstance(decl1.init, Num)
    assert decl1.init.value == "10"

    decl2 = program.declarations[1]
    assert isinstance(decl2, VarDecl)
    assert decl2.name == "y"
    assert decl2.type.name == "float"
    assert isinstance(decl2.init, Num)
    assert decl2.init.value == "3.14"

def test_function():
    source = """
    int main() {
        return 0;
    }
    """
    program, errors = parse_source(source)
    
    assert not errors, f"Erros inesperados: {errors}"
    assert len(program.declarations) == 1
    
    func = program.declarations[0]
    assert isinstance(func, FunctionDecl)
    assert func.name == "main"
    assert func.return_type.name == "int"
    assert len(func.params) == 0
    assert isinstance(func.body, Block)
    assert len(func.body.body) == 1
    assert isinstance(func.body.body[0], Return)

def test_if_else():
    source = """
    void test() {
        if (x > 0) {
            x = x - 1;
        } else {
            x = 0;
        }
    }
    """
    program, errors = parse_source(source)
    
    assert not errors, f"Erros inesperados: {errors}"
    func = program.declarations[0]
    if_stmt = func.body.body[0]
    
    assert isinstance(if_stmt, If)
    assert isinstance(if_stmt.test, BinOp)
    assert isinstance(if_stmt.then, Block)
    assert isinstance(if_stmt.otherwise, Block)

def test_for_loop():
    source = """
    void loop() {
        for (int i = 0; i < 10; i = i + 1) {
            print(i);
        }
    }
    """
    program, errors = parse_source(source)
    
    assert not errors, f"Erros inesperados: {errors}"
    func = program.declarations[0]
    for_stmt = func.body.body[0]
    
    assert isinstance(for_stmt, For)
    assert isinstance(for_stmt.init, VarDecl)
    assert for_stmt.init.name == "i"
    assert isinstance(for_stmt.cond, BinOp)
    assert isinstance(for_stmt.increment, Assign)

# --- Testes com 10 códigos em C (5 válidos e 5 inválidos) ---

# Válidos

def test_valid_01_simple():
    program, errors = parse_file("valid_01_simple.c")
    assert not errors, f"Erros inesperados em valid_01_simple.c: {errors}"
    assert isinstance(program, Program)

def test_valid_02_if_else():
    program, errors = parse_file("valid_02_if_else.c")
    assert not errors, f"Erros inesperados em valid_02_if_else.c: {errors}"
    assert isinstance(program, Program)

def test_valid_03_while():
    program, errors = parse_file("valid_03_while.c")
    assert not errors, f"Erros inesperados em valid_03_while.c: {errors}"
    assert isinstance(program, Program)

def test_valid_04_for():
    program, errors = parse_file("valid_04_for.c")
    assert not errors, f"Erros inesperados em valid_04_for.c: {errors}"
    assert isinstance(program, Program)

def test_valid_05_function():
    program, errors = parse_file("valid_05_function.c")
    assert not errors, f"Erros inesperados em valid_05_function.c: {errors}"
    assert isinstance(program, Program)

# Inválidos

def test_invalid_01_missing_semi():
    program, errors = parse_file("invalid_01_missing_semi.c")
    assert errors, "Esperado erro em invalid_01_missing_semi.c, mas nenhum foi encontrado."
    assert len(errors) == 1, f"Esperado exatamente 1 erro, mas obteve {len(errors)}: {errors}"
    
    # Esperado ';' (encontrado 'int') @ 2:1
    assert "Esperado ';'" in errors[0], f"Erro deveria mencionar ';', mas foi: {errors[0]}"
    assert "@ 2:1" in errors[0], f"Erro deveria estar na posição 2:1, mas foi: {errors[0]}"

def test_invalid_02_missing_brace():
    program, errors = parse_file("invalid_02_missing_brace.c")
    assert errors, "Esperado erro em invalid_02_missing_brace.c, mas nenhum foi encontrado."
    assert len(errors) == 1, f"Esperado exatamente 1 erro, mas obteve {len(errors)}: {errors}"
    
    # Esperado '}' (encontrado '') @ 3:0
    assert "Esperado '}'" in errors[0], f"Erro deveria mencionar '}}', mas foi: {errors[0]}"
    assert "@ 3:0" in errors[0], f"Erro deveria estar na posição 3:0, mas foi: {errors[0]}"

def test_invalid_03_bad_decl():
    program, errors = parse_file("invalid_03_bad_decl.c")
    assert errors, "Esperado erro em invalid_03_bad_decl.c, mas nenhum foi encontrado."
    assert len(errors) == 1, f"Esperado exatamente 1 erro, mas obteve {len(errors)}: {errors}"
    
    # Esperado declaração (tipo) @ 1:1
    assert "Esperado declaração" in errors[0], f"Erro deveria mencionar 'declaração', mas foi: {errors[0]}"
    assert "@ 1:1" in errors[0], f"Erro deveria estar na posição 1:1, mas foi: {errors[0]}"

def test_invalid_04_bad_if():
    program, errors = parse_file("invalid_04_bad_if.c")
    assert errors, "Esperado erro em invalid_04_bad_if.c, mas nenhum foi encontrado."
    assert len(errors) == 3, f"Esperado exatamente 3 erros, mas obteve {len(errors)}: {errors}"
    
    # Esperado '(' (encontrado 'x') @ 2:8
    assert "Esperado '('" in errors[0], f"Erro 1 deveria mencionar '(', mas foi: {errors[0]}"
    assert "@ 2:8" in errors[0], f"Erro 1 deveria estar na posição 2:8, mas foi: {errors[0]}"
    
    # Esperado ';' (encontrado '{') @ 2:14
    assert "Esperado ';'" in errors[1], f"Erro 2 deveria mencionar ';', mas foi: {errors[1]}"
    assert "@ 2:14" in errors[1], f"Erro 2 deveria estar na posição 2:14, mas foi: {errors[1]}"

    # Esperado declaração (tipo) @ 5:1
    assert "Esperado declaração" in errors[2], f"Erro 3 deveria mencionar 'declaração', mas foi: {errors[2]}"
    assert "@ 5:1" in errors[2], f"Erro 3 deveria estar na posição 5:1, mas foi: {errors[2]}"

def test_invalid_05_bad_for():
    program, errors = parse_file("invalid_05_bad_for.c")
    assert errors, "Esperado erro em invalid_05_bad_for.c, mas nenhum foi encontrado."
    assert len(errors) == 2, f"Esperado exatamente 2 erros, mas obteve {len(errors)}: {errors}"
    
    # Esperado ';' (encontrado 'i') @ 2:20
    assert "Esperado ';'" in errors[0], f"Erro 1 deveria mencionar ';', mas foi: {errors[0]}"
    assert "@ 2:20" in errors[0], f"Erro 1 deveria estar na posição 2:20, mas foi: {errors[0]}"
    
    # Esperado ';' (encontrado ')') @ 2:37
    assert "Esperado ';'" in errors[1], f"Erro 2 deveria mencionar ';', mas foi: {errors[1]}"
    assert "@ 2:37" in errors[1], f"Erro 2 deveria estar na posição 2:37, mas foi: {errors[1]}"

