import os
import smtplib
from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()


def enviar_candidatura_email(
    destinatario: str,
    assunto: str,
    corpo_texto: str,
    caminho_pdf: str,
) -> bool:
    remetente = os.getenv("EMAIL_REMETENTE")
    senha_app = os.getenv("EMAIL_SENHA_APP")

    if not remetente or not senha_app or "sua_senha" in senha_app:
        print(f"[AVISO] Credenciais de e-mail não configuradas no .env. PDF salvo apenas localmente: {caminho_pdf}")
        return False

    msg = EmailMessage()
    msg["Subject"] = assunto
    msg["From"] = remetente
    msg["To"] = destinatario
    msg.set_content(corpo_texto)

    with open(caminho_pdf, "rb") as f:
        dados_pdf = f.read()
        nome_arquivo = os.path.basename(caminho_pdf)

    msg.add_attachment(
        dados_pdf,
        maintype="application",
        subtype="pdf",
        filename=nome_arquivo,
    )

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(remetente, senha_app)
        smtp.send_message(msg)

    print(f"[SUCESSO] Candidatura enviada por e-mail para {destinatario} com anexo {nome_arquivo}!")
    return True