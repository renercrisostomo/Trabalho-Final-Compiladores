"""
LEXER + PARSER RECURSIVO-DESCENDENTE + AST + MODO PÂNICO
Francisco Renêr Lopes Crisostomo
"""

from __future__ import annotations
from pathlib import Path
from lexer import Lexer
from parcer import Parser
from generate_trees import draw_tree

def main():
    sources_dir = Path("sources")
    test_files = list(sources_dir.glob("*.c"))
    print(f"Encontrados {len(test_files)} arquivos de teste.")
    
    base_output_dir = Path("generated_data")
    for subdir in ["trees", "tokens", "errors"]:
        (base_output_dir / subdir).mkdir(parents=True, exist_ok=True)

    for filepath in test_files:
        filename = filepath.name
        print(f"\nProcessando: {filename}")
        
        source = filepath.read_text(encoding="utf-8")
            
        # Lexer
        lexer = Lexer(source)
        tokens = lexer.scan_tokens()
        
        # Tokens
        tokens_file = base_output_dir / "tokens" / f"{filename}.tokens.txt"
        with tokens_file.open("w", encoding="utf-8") as ft:
            for t in tokens:
                ft.write(str(t) + "\n")
                
        # Parser
        parser = Parser(tokens)
        program, errors = parser.parse()
        
        # Erros
        if errors:
            print(f"  [ERRO] {len(errors)} erros encontrados.")
            errors_file = base_output_dir / "errors" / f"{filename}.errors.txt"
            with errors_file.open("w", encoding="utf-8") as fe:
                for e in errors:
                    fe.write(e + "\n")
            print(f"  -> Erros salvos em {errors_file}")
        else:
            print("  [OK] Parse com sucesso.")
            
        # AST
        if program:
            out_img = base_output_dir / "trees" / f"{filename}.png"
            draw_tree(program, str(out_img))
            if errors:
                print(f"  -> AST parcial salva em {out_img}")
            else:
                print(f"  -> AST salva em {out_img}")

if __name__ == "__main__":
    main()
