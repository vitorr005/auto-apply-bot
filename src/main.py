import json
import os
from analyzer import analisar_e_adaptar_vaga
from pdf_generator import gerar_curriculo_pdf
from mailer import enviar_candidatura_email


def carregar_vagas(caminho: str = "data/vagas_para_analisar.json") -> list[dict]:
    if not os.path.exists(caminho):
        raise FileNotFoundError(f"Arquivo {caminho} não encontrado. Crie a partir do .example.json.")
    with open(caminho, "r", encoding="utf-8") as f:
        return json.load(f)


def executar_pipeline():
    vagas = carregar_vagas()
    print(f"Iniciando triagem de {len(vagas)} vaga(s)...\n" + "=" * 50)

    for idx, vaga in enumerate(vagas, start=1):
        titulo = vaga["titulo"]
        empresa = vaga["empresa"]
        destino = vaga["link_ou_email"]
        tipo_envio = vaga.get("tipo_envio", "portal")

        print(f"\n[{idx}/{len(vagas)}] Analisando: {titulo} ({empresa})")
        analise = analisar_e_adaptar_vaga(vaga["descricao"])

        if not analise.aprovada:
            print(f" -> REPROVADA: {analise.motivo_decisao}")
            continue

        print(f" -> APROVADA ({analise.area_foco}): {analise.motivo_decisao}")
        nome_identificador = f"{empresa}_{titulo}"
        caminho_pdf = gerar_curriculo_pdf(analise, nome_identificador)
        print(f" -> Currículo adaptado gerado: {caminho_pdf}")

        if tipo_envio == "email" and "@" in destino:
            assunto = f"Candidatura - {titulo} - João Vitor Souza dos Santos"
            enviar_candidatura_email(destino, assunto, analise.carta_apresentacao, caminho_pdf)
        else:
            print(f" -> AÇÃO MANUAL (Portal): Acesse {destino}")
            print(f" -> Texto de apresentação pronto:\n    \"{analise.carta_apresentacao}\"")

    print("\n" + "=" * 50 + "\nProcessamento concluído!")


if __name__ == "__main__":
    executar_pipeline()