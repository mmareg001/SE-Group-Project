from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.dropdown import DropDown
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.image import Image
from kivy.uix.widget import Widget
from kivy.uix.floatlayout import FloatLayout
from kivy.lang import Builder
from re import S
import os
import sqlite3
import Encryption
import Account_Register

DB_NAME = "project_database.db"

# Load all .kv files from the UI_Menus directory
for file in os.listdir("UI_Menus"):
    if file.endswith(".kv"):
        with open(os.path.join("UI_Menus", file), encoding="utf-8") as f:
            Builder.load_string(f.read())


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

class BaseScreen(Screen):
    pass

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
            cursor.execute("SELECT password,encrypted_aes,rsa_key,org_type,user_org FROM user_info WHERE username = ?", (username,)) #[Added user org here]
            result = cursor.fetchone()

            # If a match for the username is found, check if the password is correct
            if result:
                stored_password, encrypted_aes, rsa_key, org_type, user_org = result #[here]
                encryptor = Encryption.HybridEncryptor(encrypted_aes, rsa_key)
                decrypted_password = encryptor.decrypt_aes(stored_password)

                if decrypted_password == password:
                    app = App.get_running_app()
                    app.account_type = org_type
                    app.account_class = user_org #[and here]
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
    pass

class ReportScreen(BaseScreen):
    pass

class LibraryScreen(BaseScreen):
    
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


class MessagesScreen(BaseScreen):
    pass

class SchoolScreen(BaseScreen):
    pass

class ClassContentScreen(BaseScreen):
    pass

class SchoolAssignmentsScreen(BaseScreen):
    pass

class SchoolGameScreen(BaseScreen):
    pass

class AccountPage(BaseScreen):
    pass

class KomodoHubApp(App):
    def build(self):
        self.sm = ScreenManager()
        self.account_type = None
        self.account_class = None


        self.sm.add_widget(LoginScreen(name="login"))
        self.sm.add_widget(RegisterScreen(name="register"))
        self.sm.add_widget(HomeScreen(name="home"))
        self.sm.add_widget(OrganisationsScreen(name="organisations"))
        self.sm.add_widget(ReportScreen(name="report"))
        self.sm.add_widget(LibraryScreen(name="library"))
        self.sm.add_widget(MessagesScreen(name="messages"))

        self.sm.add_widget(SchoolScreen(name="school"))
        self.sm.add_widget(ClassContentScreen(name="school_content"))
        self.sm.add_widget(SchoolAssignmentsScreen(name="school_assignments"))
        self.sm.add_widget(SchoolGameScreen(name="school_game"))

        self.sm.add_widget(AccountPage(name="account_page"))

        return self.sm

if __name__ == "__main__":
    komodoHubApp = KomodoHubApp()
    komodoHubApp.run()

