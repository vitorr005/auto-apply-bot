import json
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field

# Carrega as variáveis do arquivo .env
load_dotenv()

# Define o formato exato que exigimos da resposta da IA
class AnaliseVaga(BaseModel):
    aprovada: bool = Field(description="True se a vaga atender às regras de local/deslocamento, salário e perfil TI ou ADM.")
    area_foco: str = Field(description="TI, ADM ou HIBRIDA")
    motivo_decisao: str = Field(description="Explicação objetiva do porquê a vaga foi aprovada ou reprovada (incluindo estimativa de deslocamento/salário).")
    resumo_profissional_adaptado: str = Field(description="Resumo de 3 a 4 linhas focado exclusivamente nos requisitos desta vaga.")
    experiencias_selecionadas: list[str] = Field(description="Apenas as experiências/atividades do currículo mestre relevantes para esta vaga.")
    projetos_selecionados: list[str] = Field(description="Apenas os projetos de TI relevantes (deixar vazio se a vaga for puramente ADM).")
    cursos_selecionados: list[str] = Field(description="Apenas a formação e cursos pertinentes à vaga.")
    hard_skills_filtradas: list[str] = Field(description="Somente as hard skills do currículo mestre que têm relação direta com a vaga.")
    soft_skills_filtradas: list[str] = Field(description="3 a 5 soft skills do currículo mestre mais alinhadas à vaga.")
    carta_apresentacao: str = Field(description="Texto curto e direto (1 parágrafo) para enviar ao recrutador ou no corpo do e-mail.")


def carregar_curriculo_mestre(caminho: str = "data/curriculo_mestre.json") -> dict:
    with open(caminho, "r", encoding="utf-8") as arquivo:
        return json.load(arquivo)


def analisar_e_adaptar_vaga(descricao_vaga: str) -> AnaliseVaga:
    curriculo = carregar_curriculo_mestre()
    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

    prompt = f"""
    Você é um especialista em recrutamento e engenharia de carreira.
    Analise a DESCRIÇÃO DA VAGA abaixo cruzando com o CURRÍCULO MESTRE do candidato.

    REGRAS OBRIGATÓRIAS DE TRIAGEM:
    1. O candidato mora em Vila Seabra, Zona Leste de São Paulo/SP (CEP 08180-500) e utiliza transporte público.
    2. Se a vaga for CLT presencial/híbrida:
       - Até 45 minutos de deslocamento do CEP 08180-500: salário mínimo aceitável é R$ 1.800,00.
       - Acima de 45 minutos de deslocamento do CEP 08180-500: salário exige ser acima de R$ 2.300,00.
    3. Se a vaga for Estágio (TI): tempo máximo de deslocamento aceitável é 1h30 (90 minutos).
    4. Se a vaga não informar salário ou bairro exato, aprove caso a região/empresa seja viável por transporte público e peça para confirmar o valor, apontando isso no motivo.
    5. FILTRO DE CURRÍCULO (CRUCIAL): Se aprovada, monte um currículo enxuto e cirúrgico. Se a vaga for de Administração/Custos/Operações, exclua tecnologias de programação avançadas que não agregam à função (mantendo Excel, sistemas, análise de dados e organização). Se a vaga for de TI/Desenvolvimento, destaque Java, Spring Boot, SQL, projetos e lógica, mantendo apenas o essencial de ADM.
    6. NUNCA invente experiências, ferramentas ou cursos que não estejam no Currículo Mestre.

    CURRÍCULO MESTRE:
    {json.dumps(curriculo, ensure_ascii=False, indent=2)}

    DESCRIÇÃO DA VAGA:
    {descricao_vaga}
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=AnaliseVaga,
            temperature=0.2,
        ),
    )

    return AnaliseVaga.model_validate_json(response.text)


if __name__ == "__main__":
    # Teste rápido com uma vaga fictícia para validar o motor
    vaga_teste = """
    Vaga: Estágio em Desenvolvimento Back-end Java
    Local: Tatuapé, São Paulo - SP (Híbrido)
    Bolsa: R$ 1.600,00 + VR + VT
    Requisitos: Cursando Ciência da Computação ou áreas correlatas (a partir do 2º semestre).
    Conhecimentos desejáveis: Lógica de programação, Java, Orientação a Objetos, banco de dados SQL e Git.
    """

    resultado = analisar_e_adaptar_vaga(vaga_teste)
    print(f"Aprovada: {resultado.aprovada} | Área: {resultado.area_foco}")
    print(f"Motivo: {resultado.motivo_decisao}\n")
    print("Hard Skills Filtradas:", resultado.hard_skills_filtradas)
    print("\nResumo Adaptado:\n", resultado.resumo_profissional_adaptado)