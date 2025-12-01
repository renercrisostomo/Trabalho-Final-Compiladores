from __future__ import annotations
from typing import List, Optional, Union, Tuple
from lexer import Token
from ast_nodes import (
    Program, Type, VarDecl, FunctionDecl, Assign, If, While, For, Return, Block,
    BinOp, UnaryOp, Var, Num, StringLiteral, Bool, Call, Index, Expr, Stmt
)

class Parser:
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.current = 0
        self.errors = []
    
    def current_token(self) -> Optional[Token]:
        return self.tokens[self.current] if self.current < len(self.tokens) else None
    
    def advance(self) -> Optional[Token]:
        if self.current < len(self.tokens):
            token = self.tokens[self.current]
            self.current += 1
            return token
        return None
    
    def peek(self, offset: int = 1) -> Optional[Token]:
        pos = self.current + offset
        return self.tokens[pos] if pos < len(self.tokens) else None
    
    def is_at_end(self) -> bool:
        return self.current >= len(self.tokens) or self.tokens[self.current].type == 'EOF'
    
    def match(self, *token_types: str) -> bool:
        current = self.current_token()
        if current and current.type in token_types:
            self.advance()
            return True
        return False
    
    def check(self, token_type: str) -> bool:
        current = self.current_token()
        return current is not None and current.type == token_type

    def expect(self, expected_type: str) -> bool:
        current = self.current_token()
        if current and current.type == expected_type:
            self.advance()
            return True
        
        token_symbols = {
            "EQUAL": "=", "LPAREN": "(", "RPAREN": ")", "LBRACE": "{", "RBRACE": "}",
            "LBRACK": "[", "RBRACK": "]", "SEMI": ";", "COMMA": ","
        }
        expected_symbol = token_symbols.get(expected_type, expected_type.lower())
        
        if current:
            error_msg = f"Esperado '{expected_symbol}' (encontrado '{current.lex}') @ {current.line}:{current.col}"
        else:
            error_msg = f"Esperado '{expected_symbol}' (encontrado fim de arquivo)"
        self.errors.append(error_msg)
        return False
    
    def add_error(self, message: str, token: Optional[Token] = None):
        if token:
            self.errors.append(f"{message} @ {token.line}:{token.col}")
        else:
            current = self.current_token()
            if current:
                self.errors.append(f"{message} @ {current.line}:{current.col}")
            else:
                self.errors.append(message)
    
    def panic_mode(self):
        if self.is_at_end():
            return
        
        sync_points = {'SEMI', 'RBRACE', 'EOF'}
        
        while not self.is_at_end():
            if self.check('SEMI'):
                self.advance()
                return
            if self.check('RBRACE'):
                return
            
            self.advance()
    
    # --- Métodos de Análise (Parsing) ---

    def parse(self) -> Tuple[Optional[Program], List[str]]:
        self.current = 0
        self.errors = []
        declarations = []
        
        while not self.is_at_end():
            decl = self.parse_declaration()
            if decl:
                declarations.append(decl)
            else:
                # pulando token para evitar loop infinito
                if not self.is_at_end():
                    self.advance()
        
        return Program(declarations=declarations), self.errors

    def parse_declaration(self) -> Optional[Union[FunctionDecl, VarDecl]]:
        if self.check_type():
            type_node = self.parse_type()
            if not self.expect("ID"):
                self.panic_mode()
                return None
            
            name_token = self.tokens[self.current - 1]
            name = name_token.lex
            
            if self.match("LPAREN"):
                return self.parse_function_decl(type_node, name, name_token)
            else:
                return self.parse_var_decl(type_node, name, name_token)
        else:
            self.add_error("Esperado declaração (tipo)")
            self.panic_mode()
            return None

    def check_type(self) -> bool:
        current = self.current_token()
        return current and current.type in {'INT', 'FLOAT', 'CHAR', 'VOID'}

    def parse_type(self) -> Type:
        token = self.advance()
        return Type(name=token.lex, line=token.line, col=token.col)

    def parse_var_decl(self, type_node: Type, name: str, name_token: Token) -> Optional[VarDecl]:
        init = None
        if self.match("EQUAL"):
            init = self.parse_expression()
        
        if not self.expect("SEMI"):
            self.panic_mode()
            return None
        
        return VarDecl(type=type_node, name=name, init=init, line=name_token.line, col=name_token.col)

    def parse_function_decl(self, return_type: Type, name: str, name_token: Token) -> Optional[FunctionDecl]:
        params = []
        if not self.check("RPAREN"):
            while True:
                if not self.check_type():
                    self.add_error("Esperado tipo do parâmetro")
                    break
                param_type = self.parse_type()
                if not self.expect("ID"):
                    break
                param_name_token = self.tokens[self.current - 1]
                params.append(VarDecl(type=param_type, name=param_name_token.lex, line=param_name_token.line, col=param_name_token.col))
                
                if not self.match("COMMA"):
                    break
        
        if not self.expect("RPAREN"):
            self.panic_mode()
            return None
        
        if not self.check("LBRACE"):
            self.add_error("Esperado corpo da função '{'")
            return None
            
        body = self.parse_block()
        return FunctionDecl(return_type=return_type, name=name, params=params, body=body, line=name_token.line, col=name_token.col)

    def parse_block(self) -> Optional[Block]:
        if not self.expect("LBRACE"):
            return None
        
        start_token = self.tokens[self.current - 1]
        statements = []
        
        while not self.check("RBRACE") and not self.is_at_end():
            stmt = self.parse_statement()
            if stmt:
                statements.append(stmt)
        
        if not self.expect("RBRACE"):
            self.panic_mode()
            return None
            
        return Block(body=statements, line=start_token.line, col=start_token.col)

    def parse_statement(self) -> Optional[Stmt]:
        if self.check_type():
            type_node = self.parse_type()
            if not self.expect("ID"):
                self.panic_mode()
                return None
            name_token = self.tokens[self.current - 1]
            return self.parse_var_decl(type_node, name_token.lex, name_token)
        
        if self.match("IF"):
            return self.parse_if()
        if self.match("WHILE"):
            return self.parse_while()
        if self.match("FOR"):
            return self.parse_for()
        if self.match("RETURN"):
            return self.parse_return()
        if self.check("LBRACE"):
            return self.parse_block()
        
        return self.parse_expr_stmt()

    def parse_if(self) -> Optional[If]:
        start_token = self.tokens[self.current - 1]
        if not self.expect("LPAREN"): return None
        test = self.parse_expression()
        if not self.expect("RPAREN"): return None
        
        then_branch = self.parse_statement()
        else_branch = None
        if self.match("ELSE"):
            else_branch = self.parse_statement()
            
        return If(test=test, then=then_branch, otherwise=else_branch, line=start_token.line, col=start_token.col)

    def parse_while(self) -> Optional[While]:
        start_token = self.tokens[self.current - 1]
        if not self.expect("LPAREN"): return None
        test = self.parse_expression()
        if not self.expect("RPAREN"): return None
        
        body = self.parse_statement()
        return While(test=test, body=body, line=start_token.line, col=start_token.col)

    def parse_for(self) -> Optional[For]:
        start_token = self.tokens[self.current - 1]
        if not self.expect("LPAREN"): return None
        
        init = None
        if not self.match("SEMI"):
            if self.check_type():
                type_node = self.parse_type()
                if self.expect("ID"):
                    name_token = self.tokens[self.current - 1]
                    init = self.parse_var_decl(type_node, name_token.lex, name_token)
            else:
                init = self.parse_expression()
                self.expect("SEMI")
        
        cond = None
        if not self.match("SEMI"):
            cond = self.parse_expression()
            self.expect("SEMI")
            
        increment = None
        if not self.check("RPAREN"):
            increment = self.parse_expression()
        
        if not self.expect("RPAREN"): return None
        
        body = self.parse_statement()
        return For(init=init, cond=cond, increment=increment, body=body, line=start_token.line, col=start_token.col)

    def parse_return(self) -> Optional[Return]:
        start_token = self.tokens[self.current - 1]
        value = None
        if not self.check("SEMI"):
            value = self.parse_expression()
        
        self.expect("SEMI")
        return Return(value=value, line=start_token.line, col=start_token.col)

    def parse_expr_stmt(self) -> Optional[Expr]:
        expr = self.parse_expression()
        if not self.expect("SEMI"):
            self.panic_mode()
            return None
        return expr

    # --- Análise de Expressões ---

    def parse_expression(self) -> Optional[Expr]:
        return self.parse_assignment()

    def parse_assignment(self) -> Optional[Expr]:
        expr = self.parse_logical_or()
        
        if self.match("EQUAL"):
            equals = self.tokens[self.current - 1]
            value = self.parse_assignment()
            
            if isinstance(expr, Var):
                return Assign(target=expr, value=value, line=equals.line, col=equals.col)
            
            self.add_error("Alvo de atribuição inválido", equals)
        
        return expr

    def parse_logical_or(self) -> Optional[Expr]:
        left = self.parse_logical_and()
        while self.match("OR"):
            op = self.tokens[self.current - 1]
            right = self.parse_logical_and()
            left = BinOp(left=left, op=op.lex, right=right, line=op.line, col=op.col)
        return left

    def parse_logical_and(self) -> Optional[Expr]:
        left = self.parse_equality()
        while self.match("AND"):
            op = self.tokens[self.current - 1]
            right = self.parse_equality()
            left = BinOp(left=left, op=op.lex, right=right, line=op.line, col=op.col)
        return left

    def parse_equality(self) -> Optional[Expr]:
        left = self.parse_relational()
        while self.match("EQ", "NE"):
            op = self.tokens[self.current - 1]
            right = self.parse_relational()
            left = BinOp(left=left, op=op.lex, right=right, line=op.line, col=op.col)
        return left

    def parse_relational(self) -> Optional[Expr]:
        left = self.parse_additive()
        while self.match("LT", "GT", "LE", "GE"):
            op = self.tokens[self.current - 1]
            right = self.parse_additive()
            left = BinOp(left=left, op=op.lex, right=right, line=op.line, col=op.col)
        return left

    def parse_additive(self) -> Optional[Expr]:
        left = self.parse_multiplicative()
        while self.match("PLUS", "MINUS"):
            op = self.tokens[self.current - 1]
            right = self.parse_multiplicative()
            left = BinOp(left=left, op=op.lex, right=right, line=op.line, col=op.col)
        return left

    def parse_multiplicative(self) -> Optional[Expr]:
        left = self.parse_unary()
        while self.match("STAR", "SLASH"):
            op = self.tokens[self.current - 1]
            right = self.parse_unary()
            left = BinOp(left=left, op=op.lex, right=right, line=op.line, col=op.col)
        return left

    def parse_unary(self) -> Optional[Expr]:
        if self.match("NOT", "MINUS"):
            op = self.tokens[self.current - 1]
            operand = self.parse_unary()
            return UnaryOp(op=op.lex, operand=operand, line=op.line, col=op.col)
        return self.parse_postfix()

    def parse_postfix(self) -> Optional[Expr]:
        expr = self.parse_primary()
        
        while True:
            if self.match("LPAREN"):
                args = []
                if not self.check("RPAREN"):
                    while True:
                        args.append(self.parse_expression())
                        if not self.match("COMMA"): break
                self.expect("RPAREN")
                expr = Call(callee=expr, args=args, line=expr.line, col=expr.col)
            elif self.match("LBRACK"):
                index = self.parse_expression()
                self.expect("RBRACK")
                expr = Index(target=expr, index=index, line=expr.line, col=expr.col)
            else:
                break
        return expr

    def parse_primary(self) -> Optional[Expr]:
        if self.match("FALSE"): return Bool(False, self.tokens[self.current-1].line, self.tokens[self.current-1].col)
        if self.match("TRUE"): return Bool(True, self.tokens[self.current-1].line, self.tokens[self.current-1].col)
        if self.match("NUM"): return Num(self.tokens[self.current-1].lex, self.tokens[self.current-1].line, self.tokens[self.current-1].col)
        if self.match("STRING"): return StringLiteral(self.tokens[self.current-1].lex, self.tokens[self.current-1].line, self.tokens[self.current-1].col)
        if self.match("ID"): return Var(self.tokens[self.current-1].lex, self.tokens[self.current-1].line, self.tokens[self.current-1].col)
        
        if self.match("LPAREN"):
            expr = self.parse_expression()
            self.expect("RPAREN")
            return expr
            
        self.add_error("Expressão esperada")
        return None

def parse(tokens: List[Token]) -> Tuple[Optional[Program], List[str]]:
    parser = Parser(tokens)
    return parser.parse()
