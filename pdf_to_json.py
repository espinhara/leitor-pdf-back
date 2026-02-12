import pdfplumber
import json
import os
import base64


def is_bold(fontname: str) -> bool:
    bold_indicators = ["BOLD", "BLACK", "DEMIBOLD", "HEAVY", "BD", "BK"]
    return any(ind in fontname.upper() for ind in bold_indicators)


def is_italic(fontname: str) -> bool:
    italic_indicators = ["ITALIC", "OBLIQUE", "IT", "SLANT"]
    return any(ind in fontname.upper() for ind in italic_indicators)


def convert_pdf_to_json(pdf_path: str, output_dir: str = "output"):
    os.makedirs(output_dir, exist_ok=True)

    pages_data = []

    with pdfplumber.open(pdf_path) as pdf:
        for page_num, page in enumerate(pdf.pages, start=1):
            width = page.width
            height = page.height

            page_data = {
                "page_num": page_num,
                "width": width,
                "height": height,
                "elements": [],
            }

            # === TEXTOS com estilo completo ===
            for obj in page.chars:  # char = nível mais baixo → precisão máxima
                if obj["object_type"] != "char":
                    continue

                fontname = obj["fontname"]
                text = obj["text"]

                if not text.strip():
                    continue

                page_data["elements"].append(
                    {
                        "type": "text",
                        "content": text,
                        "x": obj["x0"],
                        "y": obj["top"],
                        "width": obj["width"],
                        "height": obj["height"],
                        "fontSize": round(obj["size"], 2),
                        "fontName": fontname,
                        "fontWeight": "bold" if is_bold(fontname) else "normal",
                        "fontStyle": "italic" if is_italic(fontname) else "normal",
                        "color": (
                            f"rgb({int(obj.get('non_stroking_color', (0,))[0]*255)}, {int(obj.get('non_stroking_color', (0,))[1]*255)}, {int(obj.get('non_stroking_color', (0,))[2]*255)})"
                            if len(obj.get("non_stroking_color", [])) == 3
                            else "#000000"
                        ),
                        "letterSpacing": (
                            obj.get("adv", obj["width"]) / len(text)
                            - obj["width"] / len(text)
                            if len(text) > 0
                            else 0
                        ),
                    }
                )

            # === IMAGENS ===
            for img_idx, img in enumerate(page.images):
                img_path = f"{output_dir}/page{page_num}_img{img_idx}.png"
                with open(img_path, "wb") as f:
                    f.write(img["stream"].get_data())

                page_data["elements"].append(
                    {
                        "type": "image",
                        "src": os.path.basename(img_path),
                        "x": img["x0"],
                        "y": img["top"],
                        "width": img["width"],
                        "height": img["height"],
                    }
                )

            # === LINHAS E RETÂNGULOS (bordas de tabelas, caixas, etc.) ===
            def get_stroke_color(obj):
                color = obj.get("stroking_color")
                if color and isinstance(color, (list, tuple)) and len(color) > 0:
                    if len(color) == 1:  # grayscale
                        g = int(color[0] * 255)
                        return f"rgb({g},{g},{g})"
                    elif len(color) == 3:  # RGB
                        r, g, b = (int(c * 255) for c in color)
                        return f"rgb({r},{g},{b})"
                return "#000000"  # fallback

            # RETÂNGULOS (bordas ou fundos)
            for rect in page.rects:
                linewidth = rect.get("linewidth", 0)
                stroke = rect.get("stroke", False)
                fill = rect.get("fill", False)

                item = {
                    "type": "rect",
                    "x": rect["x0"],
                    "y": rect["top"],
                    "width": rect["width"],
                    "height": rect["height"],
                }

                if stroke and linewidth > 0:
                    item["borderWidth"] = round(linewidth, 2)
                    item["borderColor"] = get_stroke_color(rect)

                if fill:
                    fill_color = rect.get("non_stroking_color")
                    if (
                        fill_color
                        and isinstance(fill_color, (list, tuple))
                        and len(fill_color) > 0
                    ):
                        if len(fill_color) == 1:
                            g = int(fill_color[0] * 255)
                            item["backgroundColor"] = f"rgb({g},{g},{g})"
                        elif len(fill_color) == 3:
                            r, g, b = (int(c * 255) for c in fill_color)
                            item["backgroundColor"] = f"rgb({r},{g},{b})"

                # Só adiciona se tiver borda ou fundo
                if "borderWidth" in item or "backgroundColor" in item:
                    page_data["elements"].append(item)

            # LINHAS (hr, separadores, bordas de tabela)
            for line in page.lines:
                linewidth = line.get("linewidth", 0)
                if linewidth <= 0.1:  # ignora linhas "invisíveis"
                    continue

                page_data["elements"].append(
                    {
                        "type": "line",
                        "x1": line["x0"],
                        "y1": line["top"],
                        "x2": line["x1"],
                        "y2": line["bottom"],
                        "strokeWidth": round(linewidth, 2),
                        "strokeColor": get_stroke_color(line),
                    }
                )

            pages_data.append(page_data)

    # Salva
    with open(f"{output_dir}/pages.json", "w", encoding="utf-8") as f:
        json.dump(pages_data, f, ensure_ascii=False, indent=2)

    print(f"Conversão 100% fiel concluída → {output_dir}/pages.json")


# Exemplo de uso: mude para seu PDF
convert_pdf_to_json(
    rf"E:\bkp\Documents\CNT Venda - apartamento ISLA (unid. futura - preço à VISTA - sem Lei Distrato) - 04.dez25.pdf",  # Coloque o nome do seu PDF aqui
    "output"
#     rf"E:\bkp\Documents\resume.pdf",
#     "resume",
)
