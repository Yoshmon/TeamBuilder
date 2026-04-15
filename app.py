import os
from flask import Flask, render_template, request, redirect, session
from flask_session import Session
from dotenv import load_dotenv
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, PasswordField
from wtforms.validators import DataRequired
from werkzeug.security import check_password_hash, generate_password_hash
import sqlite3
from helpers import login_required
load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ['SECRET_KEY']

class MyForm(FlaskForm):
    username = StringField('username', validators=[DataRequired()])
    password = PasswordField('password', validators=[DataRequired()])
    submit = SubmitField("Submit")
list2= [1, 2, 3, 4 ,5, 6]

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    form = MyForm()
    if request.method == 'POST':

        password = generate_password_hash(form.password.data)
        name = form.username.data


        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        cursor.execute('INSERT INTO users (username, password) VALUES (?, ?)', (name, password))
        conn.commit()
        conn.close()
        session['user'] = name
        session['team'] = {1: ['unfinished', 0], 2: ['unfinished', 0], 3: ['unfinished', 0], 4: ['unfinished', 0],
                           5: ['unfinished', 0], 6: ['unfinished', 0]}
        session['teams'] = []
        if form.validate_on_submit():

            form.username.data = ''
            form.password.data = ''
            return redirect('/')
        return render_template('register.html', form=form)
    return render_template('register.html', form = form)


@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')


@app.route('/login', methods = ['POST', 'GET'])
def login():
    form = MyForm()
    if request.method == 'POST':
        username = form.username.data
        password = form.password.data

        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        cursor.execute('SELECT password FROM users WHERE username = ?', (username,))
        data = cursor.fetchone()
        conn.close()
        password_hashed = data[0]
        if check_password_hash(password_hashed, password):

            session['user'] = username
            session['team'] = {1: ['unfinished', 0], 2: ['unfinished', 0], 3: ['unfinished', 0], 4: ['unfinished', 0],
             5: ['unfinished', 0], 6: ['unfinished', 0]}
            session['teams'] = []
            return redirect('/')
        return render_template('index.html')
    return render_template('login.html', form = form)

@app.route('/builder')
@login_required
def builder():
    global list3
    list3 = []
    for i in range(1025):
        list3.append(i)
    with sqlite3.connect('database.db') as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM sprites;')
        data = cursor.fetchall()
    return render_template('builder.html', list = list3, data = data, slots = session['team'])

@app.route('/save_pokemon', methods=['POST'])
@login_required
def save_pokemon():
    list3=[]
    slots= session['team']
    num= int(request.form.get('number')) - 1
    for i in range(1025):
        list3.append(i)
    for slot in slots:
        if slots[slot][0] == 'unfinished':
            slots[slot][0] = 'finished'
            slots[slot][1] = num

            break

    with sqlite3.connect('database.db') as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM sprites;')
        data = cursor.fetchall()

    session['team'] = slots
    print(session['team'])
    return render_template('builder.html', list=list3, data=data, slots=session['team'])

   
@app.route('/reset_team')
@login_required
def reset_team():
    team = session['team']
    for slot in team:
        if team[slot][0] == 'finished':
            team[slot][0] ='unfinished'
            team[slot][1] = 0
    session['team'] = team
    return redirect('/builder')


@app.route('/reset')
@login_required
def reset_teams():
    li = []
    session['teams'] = li
    return redirect('/teams')

@app.route('/team_saver')
@login_required
def save():
    slots = session['teams']
    team = session['team']
    i = 0
    for slot in team:
        if team[slot][0] == 'unfinished':
            i += 1
    if i == 6:
        return redirect('/builder')
    slots.append(team)
    session['teams'] = slots
    return redirect('/teams')

@app.route('/teams')
@login_required
def saved_teams():

    with sqlite3.connect('database.db') as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM sprites;')
        data = cursor.fetchall()
    print(data)
    print(session['team'])
    print(session['teams'])


    return render_template('teams.html')



if __name__== "__main__":
    app.run(debug=True)