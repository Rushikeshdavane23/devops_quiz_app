import os
import secrets
from PIL import Image
from flask import url_for, current_app
from flask_mail import Message
from app import mail

def save_picture(form_picture):
    """Save uploaded picture and resize it"""
    random_hex = secrets.token_hex(8)
    _, f_ext = os.path.splitext(form_picture.filename)
    picture_fn = random_hex + f_ext
    picture_path = os.path.join(current_app.root_path, 'static/uploads', picture_fn)
    
    # Resize image
    output_size = (125, 125)
    i = Image.open(form_picture)
    i.thumbnail(output_size)
    i.save(picture_path)
    
    return picture_fn

def send_reset_email(user):
    """Send password reset email"""
    token = user.get_reset_token()
    msg = Message('Password Reset Request',
                  sender=current_app.config['QUIZ_MAIL_SENDER'],
                  recipients=[user.email])
    msg.body = f'''To reset your password, visit the following link:
{url_for('reset_token', token=token, _external=True)}

If you did not make this request then simply ignore this email and no changes will be made.
'''
    mail.send(msg)

def calculate_percentage(score, total):
    """Calculate percentage score"""
    if total == 0:
        return 0
    return round((score / total) * 100, 2)

def get_performance_message(percentage):
    """Get performance message based on percentage"""
    if percentage >= 90:
        return "Excellent! You have mastered this topic."
    elif percentage >= 75:
        return "Great job! You have a good understanding."
    elif percentage >= 60:
        return "Good effort! Keep practicing to improve."
    elif percentage >= 40:
        return "You're getting there. Review the material and try again."
    else:
        return "Keep learning! Review the fundamentals and try again."

def format_time(seconds):
    """Format seconds into minutes and seconds"""
    if seconds is None:
        return "N/A"
    minutes = seconds // 60
    seconds = seconds % 60
    return f"{minutes}m {seconds}s"