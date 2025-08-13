from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, IntegerField, DecimalField, BooleanField, DateTimeLocalField
from wtforms.validators import DataRequired, Length, NumberRange, EqualTo, Email

# ---------- User Login Form ----------
class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember = BooleanField('Remember Me')
    submit = SubmitField('Login')

# ---------- User Registration Form ----------
class RegisterForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    address = StringField('Address', validators=[DataRequired()])
    pincode = StringField('Pin Code', validators=[DataRequired()])
    submit = SubmitField('Register')


# ---------- Add New Parking Lot Form ----------
class AddLotForm(FlaskForm):
    location_name = StringField('Location Name', validators=[DataRequired()])
    address = StringField('Address', validators=[DataRequired()])
    pin_code = StringField('Pin Code', validators=[DataRequired()])
    price = IntegerField('Price (₹)', validators=[DataRequired(), NumberRange(min=0)])
    max_spots = IntegerField('Max Spots', validators=[DataRequired(), NumberRange(min=1)])
    submit = SubmitField('Submit')

# ---------- Book Spot Form ----------
class BookSpotForm(FlaskForm):
    vehicle_number = StringField('Vehicle Number', validators=[DataRequired()])
    start_time = DateTimeLocalField('Start Time', format='%Y-%m-%dT%H:%M', validators=[DataRequired()])
    duration = IntegerField('Duration (hours)', validators=[DataRequired(), NumberRange(min=1)])
    submit = SubmitField('Book')
