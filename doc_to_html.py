import mammoth
import sys

# Mude para o caminho correto do seu arquivo
docx_path = rf"E:\bkp\Documents\CNT Venda - apartamento ISLA (unid. futura - preço à VISTA - sem Lei Distrato) - 04.dez25.docx"

try:
    with open(docx_path, "rb") as docx_file:
        result = mammoth.convert_to_html(docx_file)
        body_html = result.value  # ← já vem só o conteúdo do body

    # Salva APENAS o conteúdo interno (sem <html><body>)
    with open("public/contrato.html", "w", encoding="utf-8") as f:
        f.write(body_html)

    print("HTML gerado com sucesso em public/contrato.html")
    print("Avisos:", result.messages)

except ValueError as e:
    print("Erro:", e)
    print("\nDica: Certifique-se de que o arquivo é .docx válido (não .doc antigo).")
    print("Tente abrir no Word e 'Salvar Como' → Word Document (*.docx).")
except FileNotFoundError:
    print(f"Arquivo não encontrado: {docx_path}")
except Exception as e:
    print("Erro inesperado:", e)
