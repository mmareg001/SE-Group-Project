import sqlite3
from datetime import datetime


DB_NAME = "project_database.db"

def execute_query(query, params=(), fetch_one=False):
    """
    Executes a SQL query and returns the result.
    query - The SQL query to execute.
    params - Information to be passed to the query.
    fetch_one - If True, fetches one result
    """
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        if fetch_one:
            return cursor.fetchone()
        return cursor.fetchall()

def get_user_info(username):
    """
    Retrieves user information from the database.
    """
    query = "SELECT password, encrypted_aes, rsa_key, org_type, user_type FROM user_info WHERE username = ?"
    return execute_query(query, (username,), fetch_one=True)

def get_organisations():
    """
    Retrieves all organisations from the database.
    """
    query = "SELECT org_name FROM organisations"
    return execute_query(query)

def get_contacts(current_user):
    """
    Retrieves all contacts for the current user from the database.
    """
    query = ("SELECT DISTINCT CASE WHEN message_sender = ? THEN message_receiver WHEN message_receiver = ?"
             " THEN message_sender END FROM messages WHERE message_sender = ? OR message_receiver = ?")
    params = (current_user, current_user, current_user, current_user)
    return execute_query(query, params)

def get_messages(current_user, current_contact):
    """
    Retrieves all messages between the current user and the current contact from the database.
    Order the messages by the time they were sent.
    """
    query = ("SELECT message_sender, message_receiver, message_content, message_time, encrypted_aes "
             "FROM messages WHERE (message_sender = ? AND message_receiver = ?) OR "
             "(message_sender = ? AND message_receiver = ?) ORDER BY message_time ASC")
    params = (current_user, current_contact, current_contact, current_user)
    return execute_query(query, params)

def insert_message(sender, receiver, content, encrypted_aes):
    """
    Inserts a new message into the database. With the current date and time.
    """
    query = ("INSERT INTO messages (message_sender, message_receiver, message_content, message_time, "
             "encrypted_aes) VALUES (?, ?, ?, ?, ?)")
    params = (sender, receiver, content, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), encrypted_aes)
    execute_query(query, params)

def get_libraries():
    """
    Retrieves all libraries from the database and returns them as a distinct list
    """
    query = "SELECT org_name FROM organisations WHERE org_id IN (SELECT DISTINCT library_org FROM libraries)"
    return execute_query(query)


def get_library_posts(library_name):
    """
    Retrieves all posts from a specific library from the database and returns them as a distinct list
    """
    query = "SELECT post_title, post_content, post_image FROM libraries WHERE library_org = ?"
    return execute_query(query, (library_name))

def get_org_id(org_name):
    query = "SELECT org_id FROM organisations WHERE org_name = ?"
    return execute_query(query, (org_name,), fetch_one=True)

def get_org_type(org_name):
    query = "SELECT org_type FROM organisations WHERE org_name = ?"
    return execute_query(query, (org_name,), fetch_one=True)[0]

def get_user_org(username):
    """
    Retrieves user organization from the database.
    """
    query = "SELECT user_org FROM user_info WHERE username = ?"
    return execute_query(query, (username,), fetch_one=True)[0]

def get_community_posts(org_id):
    """
    retrieves all posts from a given community/school
    """
    query = "SELECT post_creator, post_content, post_date FROM comm_posts WHERE comm_id = ?"
    return execute_query(query, (org_id,))

def insert_community_post(organisation, content, sender):
    """
    Inserts a community post into the database. With the current date and time.
    """
    query = ("INSERT INTO comm_posts (comm_id, post_content, post_creator, post_date) VALUES (?, ?, ?, ?)")
    params = (organisation, content, sender, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    execute_query(query, params)



# Create Organisation
# Delete Organisation
# Delete user
# Promote User to Amin/Owner/Teacher
# Change Organisation Information
# Reset User Password
# Move Student's Class
# And others