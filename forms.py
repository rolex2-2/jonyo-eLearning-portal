from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, FileField, IntegerField, SelectField
from wtforms.validators import DataRequired, NumberRange, EqualTo

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')

class RegisterLearnerForm(FlaskForm):
    full_name = StringField('Full Name', validators=[DataRequired()])
    adm_no = IntegerField('Admission Number', validators=[DataRequired()])
    grade = SelectField('Grade', choices=[(7, 'Grade 7'), (8, 'Grade 8'), (9, 'Grade 9')], coerce=int, validators=[DataRequired()])
    submit = SubmitField('Register')

class RegisterTeacherForm(FlaskForm):
    full_name = StringField('Full Name', validators=[DataRequired()])
    staff_id = IntegerField('Staff ID', validators=[DataRequired()])
    submit = SubmitField('Register')

class AdminRegisterForm(FlaskForm):
    full_name = StringField('Full Name', validators=[DataRequired()])
    staff_id = IntegerField('Staff ID', validators=[DataRequired()])
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password', message='Passwords must match')])
    submit = SubmitField('Register')

class BulkRegisterForm(FlaskForm):
    file = FileField('CSV File', validators=[DataRequired()])
    submit = SubmitField('Upload')

class CreateGroupForm(FlaskForm):
    name = StringField('Group Name', validators=[DataRequired()])
    submit = SubmitField('Create')

class AssignLeaderForm(FlaskForm):
    group_id = IntegerField('Group ID', validators=[DataRequired()])
    user_id = IntegerField('User ID', validators=[DataRequired()])
    submit = SubmitField('Assign')

class PostNoteForm(FlaskForm):
    title = StringField('Title', validators=[DataRequired()])
    content = StringField('Content', validators=[DataRequired()])
    grade = SelectField('Grade', choices=[(7, 'Grade 7'), (8, 'Grade 8'), (9, 'Grade 9')], coerce=int, validators=[DataRequired()])
    submit = SubmitField('Post')

class PostExamForm(FlaskForm):
    title = StringField('Title', validators=[DataRequired()])
    content = StringField('Content', validators=[DataRequired()])
    exam_type = SelectField('Exam Type', choices=[('individual', 'Individual'), ('group', 'Group')], validators=[DataRequired()])
    grade = SelectField('Grade', choices=[(7, 'Grade 7'), (8, 'Grade 8'), (9, 'Grade 9')], coerce=int, validators=[DataRequired()])
    submit = SubmitField('Post')

class EditUserForm(FlaskForm):
    full_name = StringField('Full Name', validators=[DataRequired()])
    grade = SelectField('Grade', choices=[(7, 'Grade 7'), (8, 'Grade 8'), (9, 'Grade 9')], coerce=int)
    submit = SubmitField('Update')

class SearchUserForm(FlaskForm):
    query = StringField('Search Query', validators=[DataRequired()])
    submit = SubmitField('Search')