from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.scrollview import ScrollView
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.image import Image
from kivy.uix.widget import Widget
from kivy.uix.floatlayout import FloatLayout
from kivy.lang import Builder
from kivy.uix.behaviors import ButtonBehavior
from kivy.graphics import Color, RoundedRectangle
from kivy.properties import StringProperty, ListProperty
from kivy.metrics import dp
from kivy.clock import Clock
from datetime import datetime
import os
import sqlite3
import Encryption
import Account_Register
import database

# Load all .kv files from the UI_Menus directory
for file in os.listdir("UI_Menus"):
    if file.endswith(".kv"):
        with open(os.path.join("UI_Menus", file), encoding="utf-8") as f:
            Builder.load_string(f.read())


class BaseScreen(Screen):

    # Button Classes to make sure the buttons work correctly if the user is logged in or not
    class HomeButton(Button):
        def on_release(self):
            app = App.get_running_app()
            if app.account_type:
                if app.account_type == 'school':
                    komodoHubApp.sm.current = 'school'
                else:
                    komodoHubApp.sm.current = 'home'
            else:
                komodoHubApp.sm.current = 'login'

    class MessageButton(Button):
        def on_release(self):
            app = App.get_running_app()
            if app.account_type:
                komodoHubApp.sm.current = 'contacts'
            else:
                komodoHubApp.sm.current = 'login'

    class ProfilePic(ButtonBehavior, Image):
        def on_release(self):
            app = App.get_running_app()
            if app.account_type:
                komodoHubApp.sm.current = 'account_page'
            else:
                komodoHubApp.sm.current = 'login'
                

class LoginScreen(BaseScreen):
    def validate_login(self):
        """
        Validate the user's login credentials.
        Takes in the username and password entered by the user.
        Checks if the username and password match a record in the database.
        If a match is found, the user is redirected to the appropriate screen based on their account type.
        """
        username = self.ids.username.text
        password = self.ids.password.text

        # Check if the username and password match a record in the database
        result = database.get_user_info(username)
        # If a match for the username is found, check if the password is correct
        if result:
            stored_password, encrypted_aes, rsa_key, org_type = result
            encryptor = Encryption.HybridEncryptor(encrypted_aes, rsa_key)
            decrypted_password = encryptor.decrypt_aes(stored_password)

            if decrypted_password == password:
                app = App.get_running_app()
                app.account_type = org_type
                app.current_user = username
                if org_type == 'school':
                    komodoHubApp.sm.current = 'school'
                else:
                    komodoHubApp.sm.current = 'home'
            else:
                self.ids.login_message.text = "Incorrect password!"
        else:
            self.ids.login_message.text = "User not found!"

class RegisterScreen(BaseScreen):
    def validate_register(self):
        """
        Validate the user's registration credentials.
        Takes in the unique code, username, password, and confirm password entered by the user.
        Checks if the unique code, username, and password match a record in the database.
        If a match is found, the user is redirected to the login screen.
        If the passwords do not match, or the password is less than 8 characters long, an error message is displayed.
        If the registration is successful, the user is redirected to the login screen.
        """
        unique_code = self.ids.unique_code.text
        username = self.ids.username.text
        password = self.ids.password.text
        confirm_password = self.ids.confirm_password.text

        # Check if the user has filled in all the required fields
        if not unique_code or not username or not password or not confirm_password:
            self.ids.register_message.text = "Please fill in all fields."
            return

        # Check if the password and confirm password match
        if password != confirm_password:
            self.ids.register_message.text = "Passwords do not match."
            return

        # Check if the password is at least 8 characters long
        if len(password) < 8:
            self.ids.register_message.text = "Password must be at least 8 characters long."
            return

        # Register the user in the database and redirect to the login screen if successful
        try:
            result = Account_Register.register(unique_code, username, password)
            self.ids.register_message.text = result
            self.ids.unique_code.text = ""
            self.ids.username.text = ""
            self.ids.password.text = ""
            self.ids.confirm_password.text = ""
            if result == "Registration successful!":
                komodoHubApp.sm.current = 'login'
        except Exception as e:
            self.ids.register_message.text = str(e)



class HomeScreen(BaseScreen):
    pass

class OrganisationsScreen(BaseScreen):
    """
    Screen to display a list of organisations.
    The organisations are retrieved from the database and displayed as buttons.
    When a button is clicked, the user is redirected to the community posts screen for that organisation.
    """
    def on_enter(self):
        # Clear the organisation layout before adding new buttons
        org_layout = self.ids.org_layout
        org_layout.clear_widgets()

        # Retrieve the list of organisations from the database
        organisations = database.get_organisations()

        # Create a button for each organisation and bind the on_release event
        for org in organisations:
            org_name = org[0]
            btn = Button(text=org_name, size_hint_y=None, height=40)
            btn.bind(on_release=lambda btn: self.on_release(btn.text))
            org_layout.add_widget(btn)

    # Redirect to the community posts screen for the selected organisation
    def on_release(self, org_name):
        app = App.get_running_app()
        app.current_org = org_name
        komodoHubApp.sm.current = 'community_posts'

class ReportScreen(BaseScreen):
    pass

class LibraryScreen(BaseScreen):
    def on_enter(self):
        # Clear the organisation layout before adding new buttons
        org_layout = self.ids.org_layout
        org_layout.clear_widgets()

        # Retrieve the list of organisations from the database
        organisations = database.get_organisations()

        # Create a button for each organisation and bind the on_release event
        for org in organisations:
            org_name = org[0]
            btn = Button(text=org_name, size_hint_y=None, height=40)
            btn.bind(on_release=lambda btn: self.on_release(btn.text))
            org_layout.add_widget(btn)

    # Redirect to the community posts screen for the selected organisation
    def on_release(self, org_name):
        app = App.get_running_app()
        app.current_org = org_name
        komodoHubApp.sm.current = 'library_posts'

class LibraryPostsScreen(BaseScreen):

    def selectButtons(self):
        sorted_articles = {}

        #Added category into database
        #Minor changes added added above commented and bracketed. Used for ease of use during filter.

        # Get stuff from library
        with sqlite3.connect(DB_NAME) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT library_ID, library_category, library_title, library_Content, library_org FROM libraries")
            result = cursor.fetchall()

        app = App.get_running_app()

        # Filter articles by user account_class
        filtered = []
        for row in result:
            library_id, library_category, library_title, library_content, library_org = row
            if library_org == app.account_class:
                filtered.append(row)

        # Sort articles into each category
        for row in filtered:
            library_id, library_category, library_title, library_content, library_org = row

            if library_category not in sorted_articles:
                sorted_articles[library_category] = []

            sorted_articles[library_category].append({ # Sort into dictonary [I think i made it way back with intention of doing all in this fun, can be simplified?]
                'library_id': library_id,
                'library_title': library_title,
                'library_content': library_content
            })

        # Dropdown category buttons
        if not filtered: # Checks if user have articles if send error message display at kv file
            self.ids.err_message.text = "No articles found for your account class."
        else:
            for library_category in sorted_articles: # Creates button for dropdown (Only the categories)
                dropBtn = Button(text=library_category,
                                size_hint_y= None,
                                height= '50dp',
                                color= (1, 0, 0, 1)
                                )

            dropBtn.bind(on_press=self.dropBtnFun)
            self.ids.library_btn.add_widget(dropBtn)

    def dropBtn(self,instance): # FUnction to create the dropdown when above btn clicked
        dropdown = DropDown()
        app = App.get_running_app()
        for i, category in enumerate(app.library_category): #Loops through library data table to find the matching category
            if instance.text == category:
                for title in app.library_title[i]: # Loops through and creates dropdown button of titles based on filtered titles (above)
                    btn = Button(text=title,
                                 size_hint_y=None,
                                 height=44)
                    btn.bind(on_release=lambda btn: self.articleBtnFun(btn))
                    dropdown .add_widget(btn)

        dropdown.open(instance)

    def articleBtnFun(self, instance): #Recreates page into article
        self.ids.library_btn.remove_widget(instance) # Clears buttons
        self.ids.library_bth.remove_widget(self.ids.err_message) #Clears err meassage

        app = App.get_running_app() #Get article to print correct article
        for i, title in enumerate(app.library_title):
            if instance.text == title:
                self.ids.article.text = app.library_content[i]



class SchoolScreen(BaseScreen):
    pass

class ClassContentScreen(BaseScreen):
    pass

class SchoolAssignmentsScreen(BaseScreen):
    pass

class CommunityPostsScreen(BaseScreen):
    pass

class CommunityCreatePostScreen(BaseScreen):
    pass


class SchoolGameScreen(BaseScreen):
    pass

class AccountPage(BaseScreen):
    pass

class MessageScreen(BaseScreen):
    """
    Screen to display messages between two users.
    The messages are retrieved from the database and displayed as labels.
    """
    def on_enter(self):
        # When the screen is entered, display the messages
        self.display_messages()

    def display_messages(self):
        # Clear the messages box before adding new messages
        app = App.get_running_app()
        messages_box = self.ids.messages_box
        messages_box.clear_widgets()

        # Retrieve the messages from the database
        messages = database.get_messages(app.current_user, app.current_contact)

        # Create a label for each message
        for message in messages:
            sender, receiver, content, time, encrypted_aes = message

            # Decrypt the message
            rsa_key = database.get_user_info(receiver)[2]
            encryptor = Encryption.HybridEncryptor(encrypted_aes, rsa_key)
            decrypted_content = encryptor.decrypt_aes(content)

            # Combine time, sender, and message content into a single Label using markup
            message_text = (
                f"[size=16][b]{sender}[/b][/size] [size=12]{time}[/size]\n"  # Bold username and smaller time
                f"{decrypted_content}"  # Message content
            )

            # Create a Label for the message
            # Allow text to wrap and markup which allows for bold and size manipulation
            message_label = Label(
                text=message_text,
                size_hint_y=None,
                height=dp(60),
                halign='left',
                valign='top',
                font_size='14sp',
                text_size=(self.width * 0.8, None),
                padding=[dp(10), dp(5)],
                markup=True
            )

            # Adjust alignment and text color based on the sender
            if sender == app.current_user:
                # Align to the right for the current user
                message_label.halign = 'right'
                message_label.color = (0, 0.5, 0, 1)  # Dark green for current user
            else:
                # Align to the left for the contact
                message_label.halign = 'left'
                message_label.color = (0.8, 0.8, 0.8, 1)  # Light gray for contact

            # Add the message label to the messages_box
            messages_box.add_widget(message_label)

        # Scroll to the bottom of the messages box
        self.ids.messages_layout.scroll_to(messages_box.children[0])




    def send_message(self):
        """
        Send a message to the current contact.
        The message is encrypted using AES and RSA.
        """
        app = App.get_running_app()

        # Get the message from the input field
        message = self.ids.message_input.text.strip()
        # Clear the input field
        self.ids.message_input.text = ''

        # Check if the message is not empty
        if message:
            # Encrypt the message
            rsa_key = database.execute_query("SELECT rsa_key FROM user_info WHERE username = ?", (app.current_contact,), fetch_one=True)
            encryptor = Encryption.HybridEncryptor(None, rsa_key[0])
            encrypted_message, encrypted_aes, rsa_key = encryptor.encrypt_aes(message)
            # Insert the message into the database using the function from database.py
            database.insert_message(app.current_user, app.current_contact, encrypted_message, encrypted_aes)

            # Refresh the messages
            self.display_messages()


class ContactsScreen(BaseScreen):
    """
    Screen to display a list of contacts that the user has messaged.
    The contacts are retrieved from the database and displayed as buttons.
    Optionally, a new contact can be added.
    """
    def on_enter(self):
        app = App.get_running_app()
        contacts_layout = self.ids.contacts_layout
        contacts_layout.clear_widgets()

        # Retrieve the contacts from the database
        contacts = database.get_contacts(app.current_user)

        # Create a button for each contact
        for contact in contacts:
            contact_name = contact[0]
            btn = Button(text=contact_name, size_hint_y=None, height=40)
            btn.bind(on_release=lambda btn, name=contact_name: self.continue_messaging(name))
            contacts_layout.add_widget(btn)

    def continue_messaging(self, contact_name):
        """
        Change the current screen to the message screen for the selected contact.
        """
        app = App.get_running_app()
        app.current_contact = contact_name
        komodoHubApp.sm.current = 'messages'

    def start_messaging(self):
        """
        Change the current screen to the message screen with a new contact.
        Checks if the contact exists in the database.
        Makes sure the contact is of the same type as the current user.
        """
        app = App.get_running_app()

        # Get the new contact from the input field
        new_contact = self.ids.new_user_input.text.strip()

        # Clear the input field and error message
        self.ids.new_user_input.text = ''
        self.ids.user_error_message.text = ''

        # Check if new contact is empty
        if new_contact:
            result = database.execute_query("SELECT username, org_type FROM user_info WHERE username = ?", (new_contact,), fetch_one=True)
            # Check if the contact exists
            if result:
                # Check if the contact is of the same type as the current user
                if app.account_type != result[1]:
                    self.ids.user_error_message.text = 'You cannot message a ' + result[1] + ' account.'
                else:
                    app.current_contact = new_contact
                    komodoHubApp.sm.current = 'messages'
            else:
                self.ids.user_error_message.text = 'User not found!'

class KomodoHubApp(App):
    def build(self):
        self.sm = ScreenManager()
        self.account_type = None
        self.current_org = None
        self.current_user = None

        self.sm.add_widget(LoginScreen(name="login"))
        self.sm.add_widget(RegisterScreen(name="register"))
        self.sm.add_widget(HomeScreen(name="home"))
        self.sm.add_widget(OrganisationsScreen(name="organisations"))
        self.sm.add_widget(ReportScreen(name="report"))

        self.sm.add_widget(LibraryScreen(name="library"))
        self.sm.add_widget(LibraryPostsScreen(name="library_posts"))

        self.sm.add_widget(SchoolScreen(name="school"))
        self.sm.add_widget(ClassContentScreen(name="school_content"))
        self.sm.add_widget(SchoolAssignmentsScreen(name="school_assignments"))
        self.sm.add_widget(SchoolGameScreen(name="school_game"))

        self.sm.add_widget(OrganisationsScreen(name='organisations'))
        self.sm.add_widget(CommunityPostsScreen(name='community_posts'))
        self.sm.add_widget(CommunityCreatePostScreen(name='community_create_post'))

        self.sm.add_widget(AccountPage(name="account_page"))

        self.sm.add_widget(ContactsScreen(name="contacts"))
        self.sm.add_widget(MessageScreen(name="messages"))

        return self.sm

if __name__ == "__main__":
    komodoHubApp = KomodoHubApp()
    komodoHubApp.run()

