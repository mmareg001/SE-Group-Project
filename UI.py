from keyboard import on_release
from kivy.app import App
from kivy.uix.behaviors import ButtonBehavior
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.image import Image
from kivy.uix.widget import Widget
from kivy.uix.recycleview import RecycleView
from kivy.properties import StringProperty
from kivy.lang import Builder
from re import S
import os
import sqlite3
import Encryption
import Account_Register
from kivy.graphics import Ellipse, Color, StencilPush, StencilUse, StencilUnUse, StencilPop

DB_NAME = "project_database.db"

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
                komodoHubApp.sm.current = 'messages'
            else:
                komodoHubApp.sm.current = 'login'
class Posts(RecycleView):
    """
    The recycleview that displays the posts that users make in the school content and home page
    """
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.data = [{"username": "user " + str(x), "message": "message" + str(x)}for x in range(10)]

class Post(BoxLayout):
    """
    The standard structure for posts uses stringproperties to have the user change the text
    """
    username = StringProperty()
    profilePicture = StringProperty()
    message = StringProperty()

class BaseScreen(Screen):
    pass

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
        with sqlite3.connect(DB_NAME) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT password,encrypted_aes,rsa_key,org_type FROM user_info WHERE username = ?", (username,))
            result = cursor.fetchone()

            # If a match for the username is found, check if the password is correct
            if result:
                stored_password, encrypted_aes, rsa_key, org_type = result
                encryptor = Encryption.HybridEncryptor(encrypted_aes, rsa_key)
                decrypted_password = encryptor.decrypt_aes(stored_password)

                if decrypted_password == password:
                    app = App.get_running_app()
                    user_profile_pic = 'Assets/ProfilePictures/Profile1.jpg'
                    profile_widget = app.root.get_screen('home').ids.profile_pic
                    profile_widget.set_profile_picture(user_profile_pic)
                    app.account_type = org_type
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
        with sqlite3.connect(DB_NAME) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT org_name FROM organisations")
            organisations = cursor.fetchall()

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
    pass

class MessagesScreen(BaseScreen):
    pass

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

class KomodoHubApp(App):
    def build(self):
        self.sm = ScreenManager()
        self.account_type = None
        self.current_org = None


        self.sm.add_widget(LoginScreen(name="login"))
        self.sm.add_widget(RegisterScreen(name="register"))
        self.sm.add_widget(HomeScreen(name="home"))
        self.sm.add_widget(ReportScreen(name="report"))
        self.sm.add_widget(LibraryScreen(name="library"))
        self.sm.add_widget(MessagesScreen(name="messages"))

        self.sm.add_widget(SchoolScreen(name="school"))
        self.sm.add_widget(ClassContentScreen(name="school_content"))
        self.sm.add_widget(SchoolAssignmentsScreen(name="school_assignments"))
        self.sm.add_widget(SchoolGameScreen(name="school_game"))

        self.sm.add_widget(OrganisationsScreen(name='organisations'))
        self.sm.add_widget(CommunityPostsScreen(name='community_posts'))
        self.sm.add_widget(CommunityCreatePostScreen(name='community_create_post'))

        self.sm.add_widget(AccountPage(name="account_page"))

        return self.sm

if __name__ == "__main__":
    komodoHubApp = KomodoHubApp()
    komodoHubApp.run()

