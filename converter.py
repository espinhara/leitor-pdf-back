import fitz  # PyMuPDF

doc = fitz.open(
    rf"E:\bkp\Documents\CNT Venda - apartamento ISLA (unid. futura - preço à VISTA - sem Lei Distrato) - 04.dez25.pdf"
)

html_completo = ""

for pagina in doc:
    # Converte a página para HTML mantendo layout absoluto
    html_pagina = pagina.get_text("html")
    # Envolve em uma div com estilo de página A4
    html_completo += f'<div style="width: 210mm; height: 297mm; border: 1px solid #ccc; margin: 20px auto; position: relative;">{html_pagina}</div>'

with open("saida.html", "w", encoding="utf-8") as f:
    f.write(html_completo)

print("PDF convertido para HTML com sucesso!")
