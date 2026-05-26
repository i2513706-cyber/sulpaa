import os
from flask import render_template
from flask_mail import Mail, Message
from db import get_connection

mail = Mail()

def init_mail(app):
    app.config['MAIL_SERVER'] = 'smtp.gmail.com'
    app.config['MAIL_PORT'] = 587
    app.config['MAIL_USE_TLS'] = True
    app.config['MAIL_USERNAME'] = os.getenv('MAIL_USERNAME')
    app.config['MAIL_PASSWORD'] = os.getenv('MAIL_PASSWORD')
    app.config['MAIL_DEFAULT_SENDER'] = os.getenv('MAIL_DEFAULT_SENDER')
    mail.init_app(app)

def send_welcome_email(recipient, name, usuario_id):
    msg = Message(
        subject="¡Bienvenido a Sulpaa!",
        recipients=[recipient]
    )
    msg.body = f"Hola {name},\n\nTe has registrado exitosamente en Sulpaa. ¡Bienvenido a nuestra tienda virtual!\n\nGracias por unirte a nosotros.\n\nSaludos,\nEl equipo de Sulpaa"
    msg.html = render_template('emails/bienvenida.html', name=name)
    mail.send(msg)
    _log_envio(usuario_id, recipient, 'bienvenida')

def _log_envio(usuario_id, correo, tipo):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO correos_enviados (usuario_id, correo_destino, tipo)
            VALUES (%s, %s, %s)
        """, (usuario_id, correo, tipo))
        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Error al registrar envío en BD: {e}")
