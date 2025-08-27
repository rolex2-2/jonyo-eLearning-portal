from flask import Flask, render_template, request, redirect, url_for, flash, make_response
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from forms import LoginForm, RegisterLearnerForm, RegisterTeacherForm, AdminRegisterForm, CreateGroupForm, AssignLeaderForm, PostNoteForm, PostExamForm, BulkRegisterForm, EditUserForm, SearchUserForm
from models import db, User, Group, GroupMember, Note, Exam, Result
from utils import generate_learner_password, generate_teacher_password, generate_admin_password
import csv
from io import StringIO
from random import randint
from io import BytesIO 
import pandas as pd





app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key_change_this'
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://neondb_owner:npg_lTSBcHu97yxG@ep-super-dream-af28fyoe-pooler.c-2.us-west-2.aws.neon.tech/neondb?sslmode=require&channel_binding=require'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Context processor to inject admin_count globally
@app.context_processor
def inject_admin_count():
    return dict(admin_count=User.query.filter_by(role='admin').count())

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/register_admin', methods=['GET', 'POST'])
def register_admin():
    admin_count = User.query.filter_by(role='admin').count()
    if admin_count >= 3:
        flash('Admin registration limit reached (maximum 3 admins allowed)')
        return redirect(url_for('index'))
    form = AdminRegisterForm()
    if form.validate_on_submit():
        if User.query.filter_by(staff_id=form.staff_id.data).first():
            flash('Staff ID already exists')
            return redirect(url_for('register_admin'))
        if User.query.filter_by(username=form.username.data).first():
            flash('Username already exists')
            return redirect(url_for('register_admin'))
        new_user = User(
            full_name=form.full_name.data,
            username=form.username.data,
            password=form.password.data,  # Plain text as per spec
            role='admin',
            staff_id=form.staff_id.data
        )
        db.session.add(new_user)
        db.session.commit()
        flash('Admin registered successfully. Please login.')
        return redirect(url_for('login'))
    return render_template('register_admin.html', form=form)

@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.password == form.password.data:  # Plain text as per spec
            login_user(user)
            return redirect(url_for('dashboard'))
        flash('Invalid username or password')
    return render_template('login.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    if current_user.role == 'admin':
        return render_template('admin_dashboard.html')
    elif current_user.role == 'teacher':
        return render_template('teacher_dashboard.html')
    elif current_user.role == 'learner':
        return render_template('learner_dashboard.html')
    return redirect(url_for('index'))

@app.route('/register_learner', methods=['GET', 'POST'])
@login_required
def register_learner():
    if current_user.role != 'admin':
        flash('Unauthorized access')
        return redirect(url_for('dashboard'))
    form = RegisterLearnerForm()
    if form.validate_on_submit():
        if User.query.filter_by(adm_no=form.adm_no.data).first():
            flash('Admission number already exists')
            return redirect(url_for('register_learner'))
        password = generate_learner_password(form.full_name.data, form.adm_no.data)
        username = f"L-{form.adm_no.data}"
        new_user = User(full_name=form.full_name.data, username=username, password=password, role='learner', adm_no=form.adm_no.data, grade=form.grade.data)
        db.session.add(new_user)
        db.session.commit()
        flash('Learner registered successfully')
        return redirect(url_for('dashboard'))
    return render_template('register_learner.html', form=form)

@app.route('/register_teacher', methods=['GET', 'POST'])
@login_required
def register_teacher():
    if current_user.role != 'admin':
        flash('Unauthorized access')
        return redirect(url_for('dashboard'))
    form = RegisterTeacherForm()
    if form.validate_on_submit():
        if User.query.filter_by(staff_id=form.staff_id.data).first():
            flash('Staff ID already exists')
            return redirect(url_for('register_teacher'))
        password = generate_teacher_password(form.staff_id.data)
        username = f"T-{form.staff_id.data}"
        new_user = User(full_name=form.full_name.data, username=username, password=password, role='teacher', staff_id=form.staff_id.data)
        db.session.add(new_user)
        db.session.commit()
        flash('Teacher registered successfully')
        return redirect(url_for('dashboard'))
    return render_template('register_teacher.html', form=form)

@app.route('/bulk_register_learners', methods=['GET', 'POST'])
@login_required
def bulk_register_learners():
    if current_user.role != 'admin':
        flash('Unauthorized access')
        return redirect(url_for('dashboard'))
    form = BulkRegisterForm()
    if form.validate_on_submit():
        file = form.file.data
        if file and file.filename.lower().endswith(('.xlsx', '.xls')):
            try:
                # Read Excel file
                df = pd.read_excel(BytesIO(file.read()), engine='openpyxl')
                for _, row in df.iterrows():
                    if len(row) < 3:
                        continue
                    full_name, adm_no_str, grade_str = row[0], row[1], row[2]
                    try:
                        adm_no = int(adm_no_str)
                        grade = int(grade_str)
                        if grade not in [7, 8, 9]:
                            continue
                        if User.query.filter_by(adm_no=adm_no).first():
                            continue
                        password = generate_learner_password(full_name, adm_no)
                        username = f"L-{adm_no}"
                        new_user = User(
                            full_name=full_name,
                            username=username,
                            password=password,
                            role='learner',
                            adm_no=adm_no,
                            grade=grade
                        )
                        db.session.add(new_user)
                    except (ValueError, TypeError):
                        continue
                db.session.commit()
                flash('Bulk registration completed successfully')
                return redirect(url_for('dashboard'))
            except Exception as e:
                flash(f'Error processing Excel file: {str(e)}')
        else:
            flash('Please upload a valid Excel file (.xlsx or .xls)')
    return render_template('bulk_register.html', form=form)

@app.route('/create_group', methods=['GET', 'POST'])
@login_required
def create_group():
    if current_user.role != 'admin':
        flash('Unauthorized access')
        return redirect(url_for('dashboard'))
    form = CreateGroupForm()
    if form.validate_on_submit():
        new_group = Group(name=form.name.data)
        db.session.add(new_group)
        db.session.commit()
        flash('Group created successfully')
        return redirect(url_for('dashboard'))
    return render_template('create_group.html', form=form)

@app.route('/assign_leader', methods=['GET', 'POST'])
@login_required
def assign_leader():
    if current_user.role != 'admin':
        flash('Unauthorized access')
        return redirect(url_for('dashboard'))
    form = AssignLeaderForm()
    if form.validate_on_submit():
        group = Group.query.get(form.group_id.data)
        user = User.query.get(form.user_id.data)
        if group and user and user.role == 'learner':
            group.leader_id = user.id
            db.session.commit()
            flash('Group leader assigned/updated')
            return redirect(url_for('dashboard'))
        flash('Invalid group or user')
    return render_template('assign_leader.html', form=form)

@app.route('/remove_leader/<int:group_id>')
@login_required
def remove_leader(group_id):
    if current_user.role != 'admin':
        flash('Unauthorized access')
        return redirect(url_for('dashboard'))
    group = Group.query.get(group_id)
    if group:
        group.leader_id = None
        db.session.commit()
        flash('Group leader removed')
    return redirect(url_for('dashboard'))

@app.route('/post_note', methods=['GET', 'POST'])
@login_required
def post_note():
    if current_user.role not in ['teacher', 'admin']:
        flash('Unauthorized access')
        return redirect(url_for('dashboard'))
    form = PostNoteForm()
    if form.validate_on_submit():
        new_note = Note(title=form.title.data, content=form.content.data, uploaded_by=current_user.id, grade=form.grade.data)
        db.session.add(new_note)
        db.session.commit()
        flash('Note posted successfully')
        return redirect(url_for('dashboard'))
    return render_template('post_note.html', form=form)

@app.route('/view_notes')
@login_required
def view_notes():
    if current_user.role == 'learner':
        notes = Note.query.filter_by(grade=current_user.grade).all()
    else:
        notes = Note.query.all()
    return render_template('view_notes.html', notes=notes)

@app.route('/download_note/<int:note_id>')
@login_required
def download_note(note_id):
    note = Note.query.get_or_404(note_id)
    if current_user.role == 'learner' and note.grade != current_user.grade:
        flash('Unauthorized access')
        return redirect(url_for('dashboard'))
    response = make_response(note.content)
    response.headers["Content-Disposition"] = f"attachment; filename={note.title}.txt"
    response.headers["Content-type"] = "text/plain"
    return response

@app.route('/post_exam', methods=['GET', 'POST'])
@login_required
def post_exam():
    if current_user.role not in ['teacher', 'admin']:
        flash('Unauthorized access')
        return redirect(url_for('dashboard'))
    form = PostExamForm()
    if form.validate_on_submit():
        new_exam = Exam(title=form.title.data, content=form.content.data, exam_type=form.exam_type.data, posted_by=current_user.id, grade=form.grade.data)
        db.session.add(new_exam)
        db.session.commit()
        flash('Exam posted successfully')
        return redirect(url_for('dashboard'))
    return render_template('post_exam.html', form=form)

@app.route('/view_exams')
@login_required
def view_exams():
    if current_user.role == 'learner':
        exams = Exam.query.filter_by(grade=current_user.grade).all()
    else:
        exams = Exam.query.all()
    return render_template('view_exams.html', exams=exams)

@app.route('/take_exam/<int:exam_id>', methods=['GET', 'POST'])
@login_required
def take_exam(exam_id):
    if current_user.role != 'learner':
        flash('Unauthorized access')
        return redirect(url_for('dashboard'))
    exam = Exam.query.get_or_404(exam_id)
    if exam.grade != current_user.grade:
        flash('This exam is not for your grade')
        return redirect(url_for('dashboard'))
    is_group = exam.exam_type == 'group'
    group = None
    if is_group:
        group = Group.query.filter_by(leader_id=current_user.id).first()
        if not group:
            flash('You must be a group leader to take group exams')
            return redirect(url_for('dashboard'))
        if Result.query.filter_by(exam_id=exam_id, group_id=group.id).first():
            flash('Your group has already taken this exam')
            return redirect(url_for('dashboard'))
    else:
        if Result.query.filter_by(exam_id=exam_id, user_id=current_user.id).first():
            flash('You have already taken this exam')
            return redirect(url_for('dashboard'))
    if request.method == 'POST':
        answers = request.form.get('answers', '')
        score = randint(50, 100)  # Placeholder score
        result = Result(exam_id=exam_id, score=score)
        if is_group:
            result.group_id = group.id
        else:
            result.user_id = current_user.id
        db.session.add(result)
        db.session.commit()
        flash('Exam submitted successfully')
        return redirect(url_for('dashboard'))
    return render_template('take_exam.html', exam=exam, is_group=is_group)

@app.route('/view_results/<int:exam_id>')
@login_required
def view_results(exam_id):
    if current_user.role not in ['teacher', 'admin']:
        flash('Unauthorized access')
        return redirect(url_for('dashboard'))
    exam = Exam.query.get_or_404(exam_id)
    results = Result.query.filter_by(exam_id=exam_id).all()
    return render_template('view_results.html', exam=exam, results=results)

@app.route('/download_results/<int:exam_id>')
@login_required
def download_results(exam_id):
    if current_user.role not in ['teacher', 'admin']:
        flash('Unauthorized access')
        return redirect(url_for('dashboard'))
    results = Result.query.filter_by(exam_id=exam_id).all()
    output = 'ID,Participant,Score\n'
    for result in results:
        if result.user_id:
            participant = User.query.get(result.user_id).full_name
        elif result.group_id:
            participant = f"Group: {Group.query.get(result.group_id).name}"
        else:
            participant = 'Unknown'
        output += f'{result.id},{participant},{result.score}\n'
    response = make_response(output)
    response.headers["Content-Disposition"] = f"attachment; filename=results_{exam_id}.csv"
    response.headers["Content-type"] = "text/csv"
    return response

@app.route('/edit_user/<int:user_id>', methods=['GET', 'POST'])
@login_required
def edit_user(user_id):
    if current_user.role != 'admin':
        flash('Unauthorized access')
        return redirect(url_for('dashboard'))
    user = User.query.get_or_404(user_id)
    form = EditUserForm(obj=user)
    if form.validate_on_submit():
        user.full_name = form.full_name.data
        if user.role == 'learner':
            user.grade = form.grade.data
        db.session.commit()
        flash('User updated successfully')
        return redirect(url_for('dashboard'))
    return render_template('edit_user.html', form=form, user=user)

@app.route('/delete_user/<int:user_id>')
@login_required
def delete_user(user_id):
    if current_user.role != 'admin':
        flash('Unauthorized access')
        return redirect(url_for('dashboard'))
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    flash('User deleted successfully')
    return redirect(url_for('dashboard'))

@app.route('/search_user', methods=['GET', 'POST'])
@login_required
def search_user():
    if current_user.role != 'admin':
        flash('Unauthorized access')
        return redirect(url_for('dashboard'))
    form = SearchUserForm()
    users = []
    if form.validate_on_submit():
        query = form.query.data.strip()
        if not query:
            flash('Please enter a search query.')
        else:
            users = User.query.filter(
                (User.full_name.ilike(f'%{query}%')) | (User.username.ilike(f'%{query}%'))
            ).all()
            if not users:
                flash(f'No users found for query "{query}".')
    else:
        # Show all users by default if no query is submitted
        users = User.query.all()
    return render_template('search_user.html', form=form, users=users)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)