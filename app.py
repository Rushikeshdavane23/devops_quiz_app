import os
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, abort
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.utils import secure_filename
from flask_wtf import FlaskForm
from flask_wtf.file import FileField
from wtforms import StringField, PasswordField, SubmitField, BooleanField, TextAreaField, SelectField, IntegerField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError
import matplotlib
matplotlib.use('Agg')  # Use non-GUI backend
import matplotlib.pyplot as plt
import io
import base64
from datetime import datetime, timedelta
from PIL import Image
import secrets

# Initialize extensions
db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.login_message_category = 'info'

# Allowed image extensions
IMAGES = ('jpg', 'jpeg', 'png', 'gif', 'bmp')

# Simple configuration (replace with your config.py if needed)
class Config:
    SECRET_KEY = 'devops-quiz-secret-key-2023'
    SQLALCHEMY_DATABASE_URI = 'mysql+mysqlconnector://quizuser:quizpassword@localhost/devops_quiz'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = 'static/uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Initialize extensions with app
    db.init_app(app)
    login_manager.init_app(app)
    
    # Database Models
    class User(UserMixin, db.Model):
        __tablename__ = 'users'
        id = db.Column(db.Integer, primary_key=True)
        username = db.Column(db.String(50), unique=True, nullable=False)
        email = db.Column(db.String(100), unique=True, nullable=False)
        password = db.Column(db.String(100), nullable=False)  # Plain text
        image_file = db.Column(db.String(100), default='default-avatar.png')
        is_admin = db.Column(db.Boolean, default=False)
        created_at = db.Column(db.DateTime, default=datetime.utcnow)
        results = db.relationship('Result', backref='user', lazy=True)
        profile = db.relationship('UserProfile', backref='user', uselist=False, lazy=True)
        
        def __repr__(self):
            return f"User('{self.username}', '{self.email}')"

    class UserProfile(db.Model):
        __tablename__ = 'user_profiles'
        id = db.Column(db.Integer, primary_key=True)
        user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
        full_name = db.Column(db.String(100))
        bio = db.Column(db.Text)
        location = db.Column(db.String(100))
        website = db.Column(db.String(100))
        github = db.Column(db.String(100))
        linkedin = db.Column(db.String(100))
        
        def __repr__(self):
            return f"UserProfile('{self.user_id}')"

    class Category(db.Model):
        __tablename__ = 'categories'
        id = db.Column(db.Integer, primary_key=True)
        name = db.Column(db.String(100), nullable=False)
        description = db.Column(db.Text)
        image_url = db.Column(db.String(100), default='default-category.jpg')
        created_at = db.Column(db.DateTime, default=datetime.utcnow)
        quizzes = db.relationship('Quiz', backref='category', lazy=True)
        
        def __repr__(self):
            return f"Category('{self.name}')"

    class Quiz(db.Model):
        __tablename__ = 'quizzes'
        id = db.Column(db.Integer, primary_key=True)
        category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)
        question = db.Column(db.Text, nullable=False)
        option1 = db.Column(db.String(255), nullable=False)
        option2 = db.Column(db.String(255), nullable=False)
        option3 = db.Column(db.String(255), nullable=False)
        option4 = db.Column(db.String(255), nullable=False)
        correct_option = db.Column(db.Integer, nullable=False)
        explanation = db.Column(db.Text)
        difficulty = db.Column(db.String(20), default='medium')
        created_at = db.Column(db.DateTime, default=datetime.utcnow)
        
        def __repr__(self):
            return f"Quiz('{self.question[:50]}...')"

    class Result(db.Model):
        __tablename__ = 'results'
        id = db.Column(db.Integer, primary_key=True)
        user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
        category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)
        score = db.Column(db.Integer, nullable=False)
        total_questions = db.Column(db.Integer, nullable=False)
        time_taken = db.Column(db.Integer)  # in seconds
        taken_at = db.Column(db.DateTime, default=datetime.utcnow)
        category = db.relationship('Category', backref='results', lazy=True)
        
        def __repr__(self):
            return f"Result('{self.user_id}', '{self.score}/{self.total_questions}', '{self.taken_at}')"

    # Forms
    class RegistrationForm(FlaskForm):
        username = StringField('Username', validators=[DataRequired(), Length(min=2, max=20)])
        email = StringField('Email', validators=[DataRequired(), Email()])
        password = PasswordField('Password', validators=[DataRequired()])
        confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
        submit = SubmitField('Sign Up')
        
        def validate_username(self, username):
            user = User.query.filter_by(username=username.data).first()
            if user:
                raise ValidationError('That username is taken. Please choose a different one.')
        
        def validate_email(self, email):
            user = User.query.filter_by(email=email.data).first()
            if user:
                raise ValidationError('That email is taken. Please choose a different one.')

    class LoginForm(FlaskForm):
        email = StringField('Email', validators=[DataRequired(), Email()])
        password = PasswordField('Password', validators=[DataRequired()])
        remember = BooleanField('Remember Me')
        submit = SubmitField('Login')

    class UpdateAccountForm(FlaskForm):
        username = StringField('Username', validators=[DataRequired(), Length(min=2, max=20)])
        email = StringField('Email', validators=[DataRequired(), Email()])
        picture = FileField('Update Profile Picture')
        full_name = StringField('Full Name')
        bio = TextAreaField('Bio')
        location = StringField('Location')
        website = StringField('Website')
        github = StringField('GitHub')
        linkedin = StringField('LinkedIn')
        submit = SubmitField('Update')

    class QuizForm(FlaskForm):
        category_id = SelectField('Category', coerce=int, validators=[DataRequired()])
        question = TextAreaField('Question', validators=[DataRequired()])
        option1 = StringField('Option 1', validators=[DataRequired()])
        option2 = StringField('Option 2', validators=[DataRequired()])
        option3 = StringField('Option 3', validators=[DataRequired()])
        option4 = StringField('Option 4', validators=[DataRequired()])
        correct_option = SelectField('Correct Option', 
                                    choices=[(1, 'Option 1'), (2, 'Option 2'), 
                                            (3, 'Option 3'), (4, 'Option 4')],
                                    coerce=int, validators=[DataRequired()])
        explanation = TextAreaField('Explanation')
        difficulty = SelectField('Difficulty', 
                                choices=[('easy', 'Easy'), ('medium', 'Medium'), ('hard', 'Hard')],
                                validators=[DataRequired()])
        submit = SubmitField('Add Quiz')

    class CategoryForm(FlaskForm):
        name = StringField('Name', validators=[DataRequired()])
        description = TextAreaField('Description')
        submit = SubmitField('Add Category')

    # Helper function for saving uploaded images
    def save_picture(form_picture):
        if not form_picture or form_picture.filename == '':
            return current_user.image_file
            
        # Check if the file is an allowed type
        filename = secure_filename(form_picture.filename)
        if not ('.' in filename and filename.rsplit('.', 1)[1].lower() in IMAGES):
            flash('Invalid image format. Please upload JPG, PNG, or GIF files.', 'danger')
            return current_user.image_file
            
        random_hex = secrets.token_hex(8)
        _, f_ext = os.path.splitext(filename)
        picture_fn = random_hex + f_ext
        picture_path = os.path.join(app.root_path, 'static/uploads', picture_fn)
        
        # Create uploads directory if it doesn't exist
        os.makedirs(os.path.dirname(picture_path), exist_ok=True)
        
        # Resize and save image
        try:
            output_size = (125, 125)
            i = Image.open(form_picture)
            i.thumbnail(output_size)
            i.save(picture_path)
            return picture_fn
        except Exception as e:
            flash('Error processing image. Please try another file.', 'danger')
            return current_user.image_file

    # Simple visualization functions (replace with your utils if needed)
    def generate_performance_chart(results):
        plt.figure(figsize=(10, 6))
        
        # Simple implementation - customize as needed
        user_data = {}
        for result, username, category_name in results:
            if username not in user_data:
                user_data[username] = []
            user_data[username].append((result.taken_at, result.score/result.total_questions*100))
        
        for username, data in user_data.items():
            data.sort(key=lambda x: x[0])
            dates = [d[0] for d in data]
            scores = [d[1] for d in data]
            plt.plot(dates, scores, marker='o', label=username, linewidth=2)
        
        plt.title('User Performance Over Time', fontsize=16, fontweight='bold')
        plt.xlabel('Date', fontsize=12)
        plt.ylabel('Score (%)', fontsize=12)
        plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
        plt.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        plt.tight_layout()
        
        # Save plot to a bytes buffer
        buf = io.BytesIO()
        plt.savefig(buf, format='png', dpi=100, bbox_inches='tight')
        buf.seek(0)
        plot_url = base64.b64encode(buf.getvalue()).decode('utf-8')
        plt.close()
        
        return plot_url

    def generate_score_distribution(results):
        plt.figure(figsize=(10, 6))
        
        # Calculate scores as percentages
        scores = []
        for result, username, category_name in results:
            scores.append(result.score/result.total_questions*100)
        
        # Create histogram
        plt.hist(scores, bins=10, edgecolor='black', alpha=0.7, color='skyblue')
        plt.title('Score Distribution', fontsize=16, fontweight='bold')
        plt.xlabel('Score (%)', fontsize=12)
        plt.ylabel('Frequency', fontsize=12)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        # Save plot to a bytes buffer
        buf = io.BytesIO()
        plt.savefig(buf, format='png', dpi=100)
        buf.seek(0)
        plot_url = base64.b64encode(buf.getvalue()).decode('utf-8')
        plt.close()
        
        return plot_url

    # Routes
    @app.route('/')
    def index():
        categories = Category.query.all()
        return render_template('index.html', categories=categories)

    @app.route('/register', methods=['GET', 'POST'])
    def register():
        if current_user.is_authenticated:
            return redirect(url_for('dashboard'))
        
        form = RegistrationForm()
        if form.validate_on_submit():
            # Store plain text password (INSECURE - for development only)
            user = User(username=form.username.data, email=form.email.data, password=form.password.data)
            
            try:
                db.session.add(user)
                db.session.commit()
                
                # Create user profile
                profile = UserProfile(user_id=user.id)
                db.session.add(profile)
                db.session.commit()
                
                flash('Your account has been created! You are now able to log in.', 'success')
                return redirect(url_for('login'))
            except Exception as e:
                db.session.rollback()
                flash('An error occurred. Please try again.', 'danger')
        
        return render_template('auth/register.html', form=form)

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for('dashboard'))
        
        form = LoginForm()
        if form.validate_on_submit():
            user = User.query.filter_by(email=form.email.data).first()
            # Compare plain text passwords (INSECURE - for development only)
            if user and user.password == form.password.data:
                login_user(user, remember=form.remember.data)
                next_page = request.args.get('next')
                if user.is_admin:
                    return redirect(next_page or url_for('admin_dashboard'))
                else:
                    return redirect(next_page or url_for('dashboard'))
            else:
                flash('Login unsuccessful. Please check email and password.', 'danger')
        
        return render_template('auth/login.html', form=form)

    @app.route('/logout')
    def logout():
        logout_user()
        return redirect(url_for('index'))

    @app.route('/dashboard')
    @login_required
    def dashboard():
        if current_user.is_admin:
            return redirect(url_for('admin_dashboard'))
        
        categories = Category.query.all()
        results = Result.query.filter_by(user_id=current_user.id).order_by(Result.taken_at.desc()).limit(5).all()
        
        # Calculate user stats
        total_quizzes = Result.query.filter_by(user_id=current_user.id).count()
        total_score = sum([result.score for result in Result.query.filter_by(user_id=current_user.id).all()])
        total_possible = sum([result.total_questions for result in Result.query.filter_by(user_id=current_user.id).all()])
        
        average_score = round((total_score / total_possible * 100), 2) if total_possible > 0 else 0
        
        return render_template('user/dashboard.html', 
                              categories=categories, 
                              results=results,
                              total_quizzes=total_quizzes,
                              average_score=average_score)

    @app.route('/profile', methods=['GET', 'POST'])
    @login_required
    def profile():
        form = UpdateAccountForm()
        
        if form.validate_on_submit():
            if form.picture.data:
                picture_file = save_picture(form.picture.data)
                current_user.image_file = picture_file
            
            current_user.username = form.username.data
            current_user.email = form.email.data
            
            # Update profile
            if not current_user.profile:
                current_user.profile = UserProfile(user_id=current_user.id)
                db.session.add(current_user.profile)
            
            current_user.profile.full_name = form.full_name.data
            current_user.profile.bio = form.bio.data
            current_user.profile.location = form.location.data
            current_user.profile.website = form.website.data
            current_user.profile.github = form.github.data
            current_user.profile.linkedin = form.linkedin.data
            
            db.session.commit()
            flash('Your account has been updated!', 'success')
            return redirect(url_for('profile'))
        
        elif request.method == 'GET':
            form.username.data = current_user.username
            form.email.data = current_user.email
            
            if current_user.profile:
                form.full_name.data = current_user.profile.full_name
                form.bio.data = current_user.profile.bio
                form.location.data = current_user.profile.location
                form.website.data = current_user.profile.website
                form.github.data = current_user.profile.github
                form.linkedin.data = current_user.profile.linkedin
        
        return render_template('user/profile.html', form=form)

    @app.route('/categories')
    @login_required
    def categories():
        if current_user.is_admin:
            return redirect(url_for('admin_categories'))
        
        categories = Category.query.all()
        return render_template('user/categories.html', categories=categories)

    @app.route('/quiz/<int:category_id>')
    @login_required
    def take_quiz(category_id):
        if current_user.is_admin:
            flash('Admins cannot take quizzes.', 'warning')
            return redirect(url_for('admin_dashboard'))
        
        category = Category.query.get_or_404(category_id)
        quizzes = Quiz.query.filter_by(category_id=category_id).all()
        
        if not quizzes:
            flash('No quizzes available for this category yet.', 'warning')
            return redirect(url_for('categories'))
        
        return render_template('user/quiz.html', category=category, quizzes=quizzes)

    @app.route('/submit_quiz/<int:category_id>', methods=['POST'])
    @login_required
    def submit_quiz(category_id):
        if current_user.is_admin:
            flash('Admins cannot submit quizzes.', 'warning')
            return redirect(url_for('admin_dashboard'))
        
        time_taken = request.form.get('time_taken', 0)
        quizzes = Quiz.query.filter_by(category_id=category_id).all()
        score = 0
        total_questions = len(quizzes)
        
        for quiz in quizzes:
            user_answer = request.form.get(f'question_{quiz.id}')
            if user_answer and int(user_answer) == quiz.correct_option:
                score += 1
        
        # Save result
        result = Result(
            user_id=current_user.id, 
            category_id=category_id, 
            score=score, 
            total_questions=total_questions,
            time_taken=time_taken
        )
        db.session.add(result)
        db.session.commit()
        
        return render_template('user/results.html', 
                              score=score, 
                              total_questions=total_questions,
                              category_id=category_id)

    @app.route('/history')
    @login_required
    def history():
        if current_user.is_admin:
            flash('Admins cannot access user history.', 'warning')
            return redirect(url_for('admin_dashboard'))
        
        page = request.args.get('page', 1, type=int)
        results = Result.query.filter_by(user_id=current_user.id)\
                    .order_by(Result.taken_at.desc())\
                    .paginate(page=page, per_page=10)
        
        return render_template('user/history.html', results=results)

    # Admin Routes
    @app.route('/admin/dashboard')
    @login_required
    def admin_dashboard():
        if not current_user.is_admin:
            flash('You do not have permission to access this page.', 'danger')
            return redirect(url_for('dashboard'))
        
        total_users = User.query.count()
        total_quizzes = Quiz.query.count()
        total_categories = Category.query.count()
        total_results = Result.query.count()
        
        # Recent activities
        recent_users = User.query.order_by(User.created_at.desc()).limit(5).all()
        recent_results = db.session.query(Result, User.username, Category.name)\
                        .join(User).join(Category)\
                        .order_by(Result.taken_at.desc())\
                        .limit(5).all()
        
        return render_template('admin/dashboard.html', 
                              total_users=total_users,
                              total_quizzes=total_quizzes,
                              total_categories=total_categories,
                              total_results=total_results,
                              recent_users=recent_users,
                              recent_results=recent_results)

    @app.route('/admin/users')
    @login_required
    def admin_users():
        if not current_user.is_admin:
            flash('You do not have permission to access this page.', 'danger')
            return redirect(url_for('dashboard'))
        
        users = User.query.all()
        return render_template('admin/users.html', users=users)

    @app.route('/admin/categories', methods=['GET', 'POST'])
    @login_required
    def admin_categories():
        if not current_user.is_admin:
            flash('You do not have permission to access this page.', 'danger')
            return redirect(url_for('dashboard'))
        
        form = CategoryForm()
        if form.validate_on_submit():
            category = Category(name=form.name.data, description=form.description.data)
            db.session.add(category)
            db.session.commit()
            flash('Category added successfully!', 'success')
            return redirect(url_for('admin_categories'))
        
        categories = Category.query.all()
        return render_template('admin/categories.html', form=form, categories=categories)

    @app.route('/admin/delete_category/<int:category_id>')
    @login_required
    def delete_category(category_id):
        if not current_user.is_admin:
            flash('You do not have permission to access this page.', 'danger')
            return redirect(url_for('dashboard'))
        
        category = Category.query.get_or_404(category_id)
        db.session.delete(category)
        db.session.commit()
        flash('Category deleted successfully!', 'success')
        return redirect(url_for('admin_categories'))

    @app.route('/admin/add_quiz', methods=['GET', 'POST'])
    @login_required
    def add_quiz():
        if not current_user.is_admin:
            flash('You do not have permission to access this page.', 'danger')
            return redirect(url_for('dashboard'))
        
        form = QuizForm()
        form.category_id.choices = [(c.id, c.name) for c in Category.query.all()]
        
        if form.validate_on_submit():
            quiz = Quiz(
                category_id=form.category_id.data,
                question=form.question.data,
                option1=form.option1.data,
                option2=form.option2.data,
                option3=form.option3.data,
                option4=form.option4.data,
                correct_option=form.correct_option.data,
                explanation=form.explanation.data,
                difficulty=form.difficulty.data
            )
            
            db.session.add(quiz)
            db.session.commit()
            flash('Quiz added successfully!', 'success')
            return redirect(url_for('add_quiz'))
        
        return render_template('admin/add_quiz.html', form=form)

    @app.route('/admin/manage_quiz')
    @login_required
    def manage_quiz():
        if not current_user.is_admin:
            flash('You do not have permission to access this page.', 'danger')
            return redirect(url_for('dashboard'))
        
        page = request.args.get('page', 1, type=int)
        quizzes = Quiz.query.paginate(page=page, per_page=10)
        categories = Category.query.all()
        return render_template('admin/manage_quiz.html', quizzes=quizzes, categories=categories)

    @app.route('/admin/delete_quiz/<int:quiz_id>')
    @login_required
    def delete_quiz(quiz_id):
        if not current_user.is_admin:
            flash('You do not have permission to access this page.', 'danger')
            return redirect(url_for('dashboard'))
        
        quiz = Quiz.query.get_or_404(quiz_id)
        db.session.delete(quiz)
        db.session.commit()
        flash('Quiz deleted successfully!', 'success')
        return redirect(url_for('manage_quiz'))

    @app.route('/admin/analytics')
    @login_required
    def analytics():
        if not current_user.is_admin:
            flash('You do not have permission to access this page.', 'danger')
            return redirect(url_for('dashboard'))
        
        # Get all results with user information
        results = db.session.query(Result, User.username, Category.name).join(User).join(Category).all()
        
        # Generate performance chart
        performance_chart = generate_performance_chart(results) if results else None
        
        # Generate score distribution
        score_chart = generate_score_distribution(results) if results else None
        
        # Calculate average scores by category
        category_stats = []
        categories = Category.query.all()
        for category in categories:
            category_results = Result.query.filter_by(category_id=category.id).all()
            if category_results:
                total_score = sum([r.score for r in category_results])
                total_questions = sum([r.total_questions for r in category_results])
                avg_score = round((total_score / total_questions * 100), 2) if total_questions > 0 else 0
                category_stats.append({
                    'name': category.name,
                    'avg_score': avg_score,
                    'total_attempts': len(category_results)
                })
        
        return render_template('admin/analytics.html', 
                              performance_chart=performance_chart,
                              score_chart=score_chart,
                              category_stats=category_stats)

    # Additional admin routes
    @app.route('/admin/edit_category/<int:category_id>', methods=['POST'])
    @login_required
    def edit_category(category_id):
        if not current_user.is_admin:
            return jsonify({'success': False, 'message': 'Permission denied'})
        
        category = Category.query.get_or_404(category_id)
        category.name = request.form.get('name')
        category.description = request.form.get('description')
        
        try:
            db.session.commit()
            return jsonify({'success': True, 'message': 'Category updated successfully'})
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': str(e)})

    @app.route('/admin/users/<int:user_id>/role', methods=['POST'])
    @login_required
    def change_user_role(user_id):
        if not current_user.is_admin:
            return jsonify({'success': False, 'message': 'Permission denied'})
        
        user = User.query.get_or_404(user_id)
        data = request.get_json()
        new_role = data.get('role') == 'admin'
        
        # Prevent users from removing their own admin status
        if user.id == current_user.id and not new_role:
            return jsonify({'success': False, 'message': 'Cannot remove your own admin status'})
        
        user.is_admin = new_role
        
        try:
            db.session.commit()
            return jsonify({'success': True, 'message': 'User role updated successfully'})
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': str(e)})

    # Error handlers
    @app.errorhandler(404)
    def not_found_error(error):
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return render_template('errors/500.html'), 500

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Create database tables if they don't exist
    with app.app_context():
        db.create_all()
        
        # Create default admin user if none exists
        if not User.query.filter_by(is_admin=True).first():
            admin_user = User(
                username='admin',
                email='admin@devopsquiz.com',
                password='admin123',  # Plain text password
                is_admin=True
            )
            db.session.add(admin_user)
            db.session.commit()
            
            # Create admin profile
            admin_profile = UserProfile(
                user_id=admin_user.id,
                full_name='Admin User',
                bio='System Administrator'
            )
            db.session.add(admin_profile)
            db.session.commit()
            print("Default admin user created: admin / admin123")

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)