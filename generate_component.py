import pdfplumber
import sys

# CONFIGURAÇÃO
ARQUIVO_ENTRADA = rf"E:\bkp\Documents\CNT Venda - apartamento ISLA (unid. futura - preço à VISTA - sem Lei Distrato) - 04.dez25.pdf"  # Coloque o nome do seu PDF aqui
NOME_COMPONENTE = "ContractIsla1"
ARQUIVO_SAIDA = f"src/components/{NOME_COMPONENTE}.tsx"


def px_to_rem(px):
    # Conversão aproximada para MUI (16px base)
    return f"{px/16:.2f}rem"


def gerar_tsx():
    print(f"Lendo {ARQUIVO_ENTRADA}...")

    tsx_content = []

    # Cabeçalho do componente
    tsx_content.append("import React from 'react';")
    tsx_content.append("import { Box, Typography, Paper } from '@mui/material';")
    tsx_content.append("")
    tsx_content.append("// Interface para as variáveis que você quer injetar depois")
    tsx_content.append(f"interface {NOME_COMPONENTE}Props {{")
    tsx_content.append("  nomeCliente?: string;")
    tsx_content.append("  data?: string;")
    tsx_content.append("}")
    tsx_content.append("")
    tsx_content.append(
        f"export default function {NOME_COMPONENTE}({{ nomeCliente, data }}: {NOME_COMPONENTE}Props) {{"
    )
    tsx_content.append("  return (")
    tsx_content.append(
        "    <Box sx={{ display: 'flex', flexDirection: 'column', gap: 4, alignItems: 'center', bgcolor: '#eee', p: 4 }}>"
    )

    with pdfplumber.open(ARQUIVO_ENTRADA) as pdf:
        for i, page in enumerate(pdf.pages):
            width = page.width
            height = page.height

            # Inicia uma folha A4 (Paper)
            tsx_content.append(f"      {{/* Página {i+1} */}}")
            tsx_content.append("      <Paper elevation={3} sx={{")
            tsx_content.append(f"        width: '{width}px',")
            tsx_content.append(f"        height: '{height}px',")
            tsx_content.append("        position: 'relative',")
            tsx_content.append("        bgcolor: 'white',")
            tsx_content.append("        overflow: 'hidden'")
            tsx_content.append("      }}>")

            # Extrai todas as palavras/linhas
            # O 'dict' retorna x0, top, text, bottom, size, etc.
            words = page.extract_words(
                x_tolerance=2, y_tolerance=3, keep_blank_chars=True
            )

            for word in words:
                text = word["text"]
                # Escapar aspas simples para não quebrar o JS
                text = text.replace("'", "&apos;")

                left = word["x0"]
                top = word["top"]
                fontSize = word["bottom"] - word["top"]  # Altura aproximada da fonte

                # Gera o Typography com posição absoluta
                tsx_content.append(f"        <Typography")
                tsx_content.append("          variant='body1'")
                tsx_content.append("          sx={{")
                tsx_content.append("            position: 'absolute',")
                tsx_content.append(f"            left: '{left}px',")
                tsx_content.append(f"            top: '{top}px',")
                tsx_content.append(f"            fontSize: '{fontSize}px',")
                tsx_content.append("            lineHeight: 1,")
                tsx_content.append("            whiteSpace: 'nowrap',")
                tsx_content.append(
                    "            fontFamily: 'Arial, sans-serif'"
                )  # PDFs geralmente usam fontes sans ou serif padrão
                tsx_content.append("          }}")
                tsx_content.append(f"        >")
                tsx_content.append(f"          {text}")
                tsx_content.append("        </Typography>")

            tsx_content.append("      </Paper>")

    # Fechamento do componente
    tsx_content.append("    </Box>")
    tsx_content.append("  );")
    tsx_content.append("}")

    # Salvar arquivo
    with open(ARQUIVO_SAIDA, "w", encoding="utf-8") as f:
        f.write("\n".join(tsx_content))

    print(f"Sucesso! Componente gerado em: {ARQUIVO_SAIDA}")


if __name__ == "__main__":
    gerar_tsx()
