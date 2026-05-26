import os
from flask import render_template
from flask_mail import Mail, Message

mail = Mail()

def init_mail(app):
    app.config['MAIL_SERVER'] = 'smtp.gmail.com'
    app.config['MAIL_PORT'] = 587
    app.config['MAIL_USE_TLS'] = True
    app.config['MAIL_USERNAME'] = os.getenv('MAIL_USERNAME')
    app.config['MAIL_PASSWORD'] = os.getenv('MAIL_PASSWORD')
    app.config['MAIL_DEFAULT_SENDER'] = os.getenv('MAIL_DEFAULT_SENDER')
    mail.init_app(app)

def send_welcome_email(recipient, name):
    msg = Message(
        subject="¡Bienvenido a Sulpaa!",
        recipients=[recipient]
    )
    msg.body = f"Hola {name},\n\nTe has registrado exitosamente en Sulpaa. ¡Bienvenido a nuestra tienda virtual!\n\nGracias por unirte a nosotros.\n\nSaludos,\nEl equipo de Sulpaa"
    msg.html = render_template('emails/bienvenida.html', name=name)
    mail.send(msg)
