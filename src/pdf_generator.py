import os
import re
from fpdf import FPDF
from analyzer import AnaliseVaga, carregar_curriculo_mestre


class CurriculoPDF(FPDF):
    def header(self):
        self.set_draw_color(40, 40, 40)
        self.set_line_width(0.5)
        self.line(10, 10, 200, 10)
        self.ln(4)

    def titulo_secao(self, titulo: str):
        self.ln(4)
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(20, 50, 90)
        self.cell(0, 6, titulo.upper(), new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(20, 50, 90)
        self.set_line_width(0.3)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(2)
        self.set_text_color(30, 30, 30)


def gerar_curriculo_pdf(analise: AnaliseVaga, nome_vaga: str) -> str:
    curriculo = carregar_curriculo_mestre()
    pessoal = curriculo["dados_pessoais"]

    pdf = CurriculoPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # Cabeçalho
    pdf.set_font("Helvetica", "B", 16)
    pdf.set_text_color(15, 15, 15)
    pdf.cell(0, 8, pessoal["nome"], new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "", 9.5)
    pdf.set_text_color(80, 80, 80)
    contato = f"{pessoal['bairro']}, {pessoal['cidade']} - {pessoal['estado']} | {pessoal['telefone']} | {pessoal['email']}"
    pdf.cell(0, 5, contato, new_x="LMARGIN", new_y="NEXT")

    links = f"LinkedIn: {pessoal.get('linkedin', '')} | GitHub: {pessoal.get('github', '')}"
    pdf.cell(0, 5, links, new_x="LMARGIN", new_y="NEXT")

    # Resumo Profissional
    pdf.titulo_secao("Resumo Profissional")
    pdf.set_font("Helvetica", "", 10)
    pdf.multi_cell(0, 5, analise.resumo_profissional_adaptado)

    # Experiência Profissional
    if analise.experiencias_selecionadas:
        pdf.titulo_secao("Experiência Profissional")
        pdf.set_font("Helvetica", "", 10)
        for item in analise.experiencias_selecionadas:
            pdf.multi_cell(0, 5, f"- {item}")
            pdf.ln(1)

    # Projetos de TI
    if analise.projetos_selecionados:
        pdf.titulo_secao("Projetos Relevantes")
        pdf.set_font("Helvetica", "", 10)
        for proj in analise.projetos_selecionados:
            pdf.multi_cell(0, 5, f"- {proj}")
            pdf.ln(1)

    # Formação e Cursos
    if analise.cursos_selecionados:
        pdf.titulo_secao("Formação e Qualificações")
        pdf.set_font("Helvetica", "", 10)
        for curso in analise.cursos_selecionados:
            pdf.multi_cell(0, 5, f"- {curso}")
            pdf.ln(1)

    # Hard Skills
    if analise.hard_skills_filtradas:
        pdf.titulo_secao("Competências Técnicas")
        pdf.set_font("Helvetica", "", 10)
        pdf.multi_cell(0, 5, " | ".join(analise.hard_skills_filtradas))

    # Soft Skills
    if analise.soft_skills_filtradas:
        pdf.titulo_secao("Competências Comportamentais")
        pdf.set_font("Helvetica", "", 10)
        pdf.multi_cell(0, 5, " | ".join(analise.soft_skills_filtradas))

    slug_vaga = re.sub(r"[^a-zA-Z0-9]+", "_", nome_vaga).strip("_")
    nome_arquivo = f"Curriculo_{pessoal['nome'].split()[0]}_{slug_vaga}.pdf"
    caminho_saida = os.path.join("output", nome_arquivo)

    pdf.output(caminho_saida)
    return caminho_saida


if __name__ == "__main__":
    from analyzer import analisar_e_adaptar_vaga

    vaga_adm_teste = """
    Vaga: Auxiliar Administrativo / Controle de Dados
    Local: São Miguel Paulista, São Paulo - SP (Presencial)
    Salário: R$ 1.950,00 + Benefícios
    Requisitos: Ensino médio completo ou superior cursando. Domínio de Pacote Office (Excel intermediário/avançado), organização de arquivos e análise de planilhas.
    """

    resultado = analisar_e_adaptar_vaga(vaga_adm_teste)
    if resultado.aprovada:
        caminho = gerar_curriculo_pdf(resultado, "Auxiliar_Administrativo")
        print(f"PDF gerado com sucesso em: {caminho}")
        print(f"\nCarta de Apresentação:\n{resultado.carta_apresentacao}")
    else:
        print("Vaga reprovada:", resultado.motivo_decisao)