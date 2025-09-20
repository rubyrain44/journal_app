from flask import render_template, redirect, request, session, flash
from flask_app import app
from flask_app.models.user import User
from flask_app.models.entry import Entry

@app.route('/new')
def create_page():
    if 'user_id' in session:
        session_user = User.get_user({'id' : session['user_id']})
        return render_template('new.html', session_user=session_user)
    return redirect('/')

# FORM FIELD ---------------------------------------------
@app.route('/create_entry', methods=['POST'])
def create_magazine_form():
    if Entry.validate_entry(request.form):
        Entry.add_entry(request.form)
        return redirect('/dashboard')
    else: 
        return redirect('/new')
# --------------------------------------------------------

@app.route('/show/<int:entry_id>')
def view(entry_id):
    if 'user_id' in session:
        session_user = User.get_user({'id' : session['user_id']})
        data = {
            'id': entry_id
        }
        entry = Entry.get_entry_with_user(data)
        return render_template('show.html', session_user=session_user, entry=entry)
    return redirect('/')

@app.route('/edit')
def edit_page():
    if 'user_id' in session:
        session_user = User.get_user({'id' : session['user_id']})
        return render_template('edit.html', session_user=session_user)
    return redirect('/')

@app.route('/delete_entry/<int:entry_id>')
def delete(entry_id):
    data = {
        'id': entry_id
    }
    Entry.delete_entry(data)
    return redirect('/account')