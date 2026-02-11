"""
Geração de PDF com os dados da consulta FIPE.
"""
import io
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors


def gerar_pdf_consulta_fipe(
    resultado: dict,
    ref_label: str,
    tipo_veiculo: str,
    nome_marca: str,
    nome_modelo: str,
    nome_ano: str,
) -> bytes:
    """
    Gera um PDF com os dados da pesquisa do usuário (consulta FIPE).
    Retorna os bytes do PDF.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=2 * cm,
        leftMargin=2 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
    )
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Heading1"],
        fontSize=16,
        spaceAfter=12,
    )
    heading_style = styles["Heading2"]
    normal_style = styles["Normal"]

    elements = []

    elements.append(Paragraph("Consulta Tabela FIPE", title_style))
    elements.append(Spacer(1, 0.5 * cm))

    elements.append(Paragraph("Dados da pesquisa", heading_style))
    elements.append(Spacer(1, 0.3 * cm))

    tipo_label = {"carros": "Carros", "motos": "Motos", "caminhoes": "Caminhões"}.get(
        tipo_veiculo, tipo_veiculo
    )
    dados_pesquisa = [
        ["Referência (mês/ano):", ref_label],
        ["Tipo de veículo:", tipo_label],
        ["Marca:", nome_marca],
        ["Modelo:", nome_modelo],
        ["Ano modelo:", nome_ano],
    ]
    t1 = Table(dados_pesquisa, colWidths=[5 * cm, 10 * cm])
    t1.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 10),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ]
        )
    )
    elements.append(t1)
    elements.append(Spacer(1, 0.8 * cm))

    elements.append(Paragraph("Resultado da consulta", heading_style))
    elements.append(Spacer(1, 0.3 * cm))

    valor = resultado.get("Valor", "—")
    elements.append(
        Paragraph(f'<b>Valor FIPE:</b> {_safe_str(valor)}', normal_style)
    )
    elements.append(Spacer(1, 0.4 * cm))

    # Tabela com todos os campos do resultado (exceto priceHistory se for lista longa)
    chaves_exibir = [
        "Marca", "Modelo", "AnoModelo", "Combustivel", "CodigoFipe", "MesReferencia"
    ]
    linhas = [["Campo", "Valor"]]
    for k in chaves_exibir:
        if k in resultado:
            linhas.append([k, _safe_str(resultado[k])])
    for k, v in resultado.items():
        if k in chaves_exibir or k in ("Valor", "priceHistory"):
            continue
        if isinstance(v, (list, dict)) and k == "priceHistory":
            continue
        linhas.append([k, _safe_str(v)])

    if len(linhas) > 1:
        t2 = Table(linhas, colWidths=[4 * cm, 11 * cm])
        t2.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 9),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                    ("TOPPADDING", (0, 0), (-1, -1), 5),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ]
            )
        )
        elements.append(t2)

    doc.build(elements)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes


def _safe_str(val) -> str:
    """Converte valor para string exibível no PDF (fonte Helvetica = Latin-1)."""
    if val is None:
        return "-"
    if isinstance(val, (list, dict)):
        return str(val)[:200]
    s = str(val)
    # Normaliza para caracteres que Helvetica suporta (evita erro de encoding)
    substituicoes = {
        "ã": "a", "á": "a", "à": "a", "â": "a", "Ã": "A", "Á": "A", "À": "A", "Â": "A",
        "õ": "o", "ó": "o", "ò": "o", "ô": "o", "Õ": "O", "Ó": "O", "Ò": "O", "Ô": "O",
        "é": "e", "è": "e", "ê": "e", "É": "E", "È": "E", "Ê": "E",
        "í": "i", "ì": "i", "î": "i", "Í": "I", "Ì": "I", "Î": "I",
        "ú": "u", "ù": "u", "û": "u", "Ú": "U", "Ù": "U", "Û": "U",
        "ç": "c", "Ç": "C", "—": "-", "–": "-",
    }
    for acento, ascii_ in substituicoes.items():
        s = s.replace(acento, ascii_)
    return s
