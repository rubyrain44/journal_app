from flask_app.config.mysqlconnection import connectToMySQL
from flask_app import app
from flask import flash
from datetime import datetime
from flask_app.models import user


class Entry:
    def __init__(self, data):
        self.id = data['id']
        self.date = data['date']
        self.entry = data['entry']
        self.created_at = data['created_at']
        self.updated_at = data['updated_at']
        self.creator = None


# GET ALL
    @classmethod
    def get_all_entries(cls):
        query = "SELECT * FROM entries;"
        results = connectToMySQL('journal').query_db(query)
        entries = []
        for entry in results:
            entries.append(cls(entry))
        return entries
    
    @classmethod
    def get_all_entries_with_user(cls):
        query = """
                SELECT * FROM entries
                LEFT JOIN users
                ON users.id = entries.user_id;
                """
        results = connectToMySQL('journal').query_db(query)
        all_entries_with_creator = []
        for row in results:
            one_entry = cls(row)
            entry_creator = {
                'id': row['users.id'],
                'username': row['username'],
                'email': row['email'],
                'password': row['password'],
                'created_at': row['created_at'],
                'updated_at': row['updated_at']
            }
            one_entry.creator = user.User(entry_creator)
            all_entries_with_creator.append(one_entry)
        return all_entries_with_creator
    

# GET SINGLE
    @classmethod
    def get_entry(cls, data):
        query = """
                SELECT * FROM entries
                WHERE id = %(id)s;
                """
        results = connectToMySQL('journal').query_db(query, data)
        return cls(results[0])
        
    @classmethod
    def get_entry_with_user(cls, data):
        query = """
                SELECT * FROM entries
                LEFT JOIN users
                ON entries.user_id = users.id
                WHERE entries.id = %(id)s;
                """
        results = connectToMySQL('journal').query_db(query, data)
        entry = cls(results[0])
        entry_creator = {
            'id': results[0]['users.id'],
            'username': results[0]['username'],
            "email": results[0]['email'],
            "password": results[0]['password'],
            "created_at": results[0]['users.created_at'],
            "updated_at": results[0]['users.updated_at']
            }
        entry.creator = user.User(entry_creator)
        return entry


# OTHER METHODS -------------------------------------------

    @classmethod
    def add_entry(cls, data):
        query = """
                INSERT INTO entries
                (date, entry, user_id) VALUES
                (%(date)s, %(entry)s, %(user_id)s);
                """
        return connectToMySQL('journal').query_db(query, data)

    @classmethod
    def edit_entry(cls, data):
        query = """
                UPDATE entries SET
                date=%(date)s, entry=%(entry)s, updated_at = NOW ()
                WHERE id = %(id)s;
                """
        return connectToMySQL('journal').query_db(query, data)

    @classmethod
    def delete_entry(cls, data):
        query = """
                DELETE FROM entries
                WHERE id = %(id)s;
                """
        return connectToMySQL('journal').query_db(query, data)

# ====================================================================

# VALIDATIONS FOR ENTRY CREATION
    @staticmethod
    def validate_entry(form_data):
        is_valid = True

        # Validate date
        date_str = form_data.get('entry_date', '').strip()

        if not date_str:
            flash("A date is required.")
            is_valid = False
        else:
            # Check if the date is valid
            try:
                entry_date = datetime.strptime(date_str, "%Y-%m-%d")
            except ValueError:
                flash("Date is invalid. Please reselect.")
                is_valid = False
            else:
                # Optional: check if date is not in the future
                if entry_date > datetime.now():
                    flash("Date cannot be in the future.")
                    is_valid = False

        return is_valid