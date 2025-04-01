from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.image import Image
from kivy.uix.textinput import TextInput
from kivy.lang import Builder
from kivy.uix.behaviors import ButtonBehavior, FocusBehavior
from kivy.properties import StringProperty, BooleanProperty, ListProperty, StringProperty, ObjectProperty, NumericProperty
from kivy.uix.recyclegridlayout import RecycleGridLayout
from kivy.uix.recycleview.layout import LayoutSelectionBehavior
from kivy.uix.recycleview.views import RecycleDataViewBehavior
from kivy.uix.popup import Popup
import os
import sqlite3
import Encryption
import database

#Fetch user_info and organisations table

loaded_org_rows = database.get_org_rows()

# Load all .kv files from the UI_Menus directory
for file in os.listdir("UI_Menus"):
    if file.endswith(".kv"):
        with open(os.path.join("UI_Menus", file), encoding="utf-8") as f:
            Builder.load_string(f.read())

class AdminBaseScreen(Screen):
    def on_enter(self):
        app = App.get_running_app()
        if app.current_user_type == "komodo_admin":    #Change this to komodo_admin after login fix
            self.ids.org_button.opacity = 1  
            self.ids.org_button.disabled = False
        if app.current_user_type in ["komodo_admin", "org_admin", "org_leader"]:
            self.ids.dashboard_button.opacity = 1
            self.ids.dashboard_button.disabled = False
        else:
            self.ids.dashboard_button.opacity = 0
            self.ids.dashboard_button.disabled = True
            self.ids.org_button.opacity = 0  
            self.ids.org_button.disabled = True

    class OrgButton(Button):
        def on_release(self):
            app = App.get_running_app()
            if app.current_user_type not in ["org_admin", "komodo_admin"]:
                return
            else:
                komodoHubAppAdmin.sm.current = 'org_admin'

    class DashboardButton(Button):
        def on_release(self):
            app = App.get_running_app()
            if app.current_user_type not in ["org_admin", "komodo_admin", "org_leader"]:
                return
            else:
                komodoHubAppAdmin.sm.current = 'AdminDash'


class TextInputPopup(Popup): #For user edit
    """ Edit name popup """
    obj = ObjectProperty()
    obj_text = StringProperty()
    obj_id = NumericProperty()

    def __init__(self, obj, **kwargs):
        super(TextInputPopup, self).__init__(**kwargs)
        self.obj = obj
        self.obj_text = obj.text

class OrgInputPopup(Popup): #For Org edit
    def __init__(self, parent, **kwargs):
        super(OrgInputPopup, self).__init__(**kwargs)
        self.obj = parent  

        #Creates structure of popup
        layout = BoxLayout(orientation='vertical')
        self.idinput = TextInput(hint_text="Enter Organization New ID")
        layout.add_widget(self.idinput)
        self.nameinput = TextInput(hint_text="Enter New Organization Name")
        layout.add_widget(self.nameinput)
        self.typeinput = TextInput(hint_text="Enter New Organization Type")
        layout.add_widget(self.typeinput)
        confirm_button = Button(text='Confirm')
        confirm_button.bind(on_release=self.on_confirm)
        layout.add_widget(confirm_button)
        cancel_button = Button(text='Cancel')
        cancel_button.bind(on_release=self.dismiss)
        layout.add_widget(cancel_button)

        self.content = layout

    def on_confirm(self, instance):
        """ Handle confirmation: Collect text input and update changes """
        org_id = self.idinput.text
        org_name = self.nameinput.text
        org_type = self.typeinput.text

        #Prevent unknown type
        if org_type in ['school', 'community', 'komodo']:
            self.obj.add_changes(org_id, org_name, org_type)
        else:
            print("Cannot add org type") # better error handling [fix]

        self.dismiss()
      
class SelectableRecycleGridLayout(FocusBehavior, LayoutSelectionBehavior, RecycleGridLayout):
    ''' Adds selection and focus behaviour to the view. '''

class UserSelectableButton(RecycleDataViewBehavior, Button): #For user dashboard
    """ Add selection support to the Button """
    index = None
    selected = BooleanProperty(False)
    selectable = BooleanProperty()
    r_v = None

    def refresh_view_attrs(self, rv, index, data):
        """ Catch and handle the view changes """
        self.index = index
        self.r_v = rv
        return super(UserSelectableButton, self).refresh_view_attrs(rv, index, data)

    def on_touch_down(self, touch):
        """ Add selection on touch down """
        if super(UserSelectableButton, self).on_touch_down(touch):
            return True
        if self.collide_point(*touch.pos) and self.selectable:
            return self.parent.select_with_touch(self.index, touch)

    def apply_selection(self, rv, index, is_selected):
        """ Respond to the selection of items in the view. """
        self.selected = is_selected

    def on_press(self):
        """ user pressed edit button """
        column_index = self.index % 5
        if column_index == 2:
            print("User organization cannot be edited")
        else:
            popup = TextInputPopup(self)
            popup.open()

    def update_changes(self, idx, txt):
        """ update user changes from popup in grid and db """
        self.text = txt
        grid_row = int(idx / 5)
        rv_data = self.r_v.data
        assert rv_data[idx]['row_id'] == grid_row
        db_id = rv_data[grid_row * 5]['text']
        col_name = ['user_id', 'username', 'user_org', 'user_class', 'password'][idx % 5]
        # noinspection SqlInjection
        column_index = self.index % 5
        if column_index == 5:
            # Do encryption [fix]
            #txt = encrypted_new password
            cursor.execute(f"UPDATE user_info SET {col_name} = '{txt}' WHERE user_id = {db_id}")
            connection.commit()
        else:
            cursor.execute(f"UPDATE user_info SET {col_name} = '{txt}' WHERE user_id = {db_id}")
            connection.commit()
            
class OrgSelectableButton(RecycleDataViewBehavior, Button): #For org dashoard
    """ Add selection support to the Button """
    index = None
    selected = BooleanProperty(False)
    selectable = BooleanProperty()
    r_v = None

    def refresh_view_attrs(self, rv, index, data):
        """ Catch and handle the view changes """
        self.index = index
        self.r_v = rv
        return super(OrgSelectableButton, self).refresh_view_attrs(rv, index, data)

    def on_touch_down(self, touch):
        """ Add selection on touch down """
        if super(OrgSelectableButton, self).on_touch_down(touch):
            return True
        if self.collide_point(*touch.pos) and self.selectable:
            return self.parent.select_with_touch(self.index, touch)

    def apply_selection(self, rv, index, is_selected):
        """ Respond to the selection of items in the view. """
        self.selected = is_selected

    def on_press(self):
        """ user pressed edit button """
        popup = TextInputPopup(self)
        popup.open()

    def update_changes(self, idx, txt):
        """ update user changes from popup in grid and db """
        column_index = idx % 3
        if column_index == 2:   #Probly a less cluky way to do this [Optimize]
            if txt in ['school', 'community', 'komodo']:
                self.text = txt
                grid_row = int(idx / 3)
                rv_data = self.r_v.data
                assert rv_data[idx]['row_id'] == grid_row
                db_id = rv_data[grid_row * 3]['text']
                col_name = ['org_id', 'org_name', 'org_type'][idx % 3]
                # noinspection SqlInjection
                cursor.execute(f"UPDATE organisations SET {col_name} = '{txt}' WHERE org_id = {db_id}")
                connection.commit()
            else:
                print("org type error")
        else:
            self.text = txt
            grid_row = int(idx / 3)
            rv_data = self.r_v.data
            assert rv_data[idx]['row_id'] == grid_row
            db_id = rv_data[grid_row * 3]['text']
            col_name = ['org_id', 'org_name', 'org_type'][idx % 3]
            # noinspection SqlInjection
            cursor.execute(f"UPDATE organisations SET {col_name} = '{txt}' WHERE org_id = {db_id}")
            connection.commit()
        
class LoginScreen(AdminBaseScreen):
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
            stored_password, encrypted_aes, rsa_key, org_type, user_type, user_class = result
            encryptor = Encryption.HybridEncryptor(encrypted_aes, rsa_key)
            decrypted_password = encryptor.decrypt_aes(stored_password)

            if decrypted_password == password:
                app = App.get_running_app()
                app.current_org_type = org_type
                app.current_user = username
                app.current_user_type = user_type
                if user_type in ['org_leader', 'org_admin', 'komodo_admin']:
                    komodoHubAppAdmin.sm.current = 'AdminDash'
                else:
                    self.ids.login_message.text = "Admin only access!"
            else:
                self.ids.login_message.text = "Incorrect password!"
        else:
            self.ids.login_message.text = "User not found!"

class RegisterScreen(AdminBaseScreen):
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
                komodoHubAppAdmin.sm.current = 'login'
        except Exception as e:
            self.ids.register_message.text = str(e)
            
class UsersConsole(AdminBaseScreen, BoxLayout):
    """ RecycleView"""
    data_items = ListProperty([])

    def on_enter(self):
        self.load_users()

    def load_users(self):
        app = App.get_running_app()
        self.data_items = []

        # Get current org ID for non-komodo admins
        org_id = None
        if app.current_user_type in ['org_admin', 'org_leader']:
            cursor.execute("SELECT user_org FROM user_info WHERE username=?", (app.current_user,))
            result = cursor.fetchone()
            if result:
                org_id = result[0]

        # Fetch appropriate users
        if app.current_user_type == 'komodo_admin':
            result = database.get_all_users()
        else:
            result = database.get_org_users(org_id)
        # Convert tuple results to dictionary format
        users = []
        for row in result:
            users.append({
                'id': row[0],
                'username': row[1],
                'org': row[2],
                'class': row[3],
                'type': row[4]
            })

        # Populate data_items
        for user in users:
            self.data_items.extend([
                str(user['id']),
                user['username'],
                user['org'],
                user['class'] if user['class'] else '',  # Handle None values
                user['type'],
                '********'  # Masked password
            ])

        # Force refresh if RecycleView exists
        if hasattr(self, 'ids') and 'rv' in self.ids:
            self.ids.rv.refresh_from_data()
                
class OrgConsole(AdminBaseScreen, BoxLayout):
    data_items = ListProperty([])
    
    def __init__(self, **kwargs):
        """ init RV """
        super(OrgConsole, self).__init__(**kwargs)
        self.orientation = 'vertical' 
        self.get_org()
        self.add_new_org() 
                
    def get_org(self):
        for row in loaded_org_rows:
            for col in row:
                self.data_items.append(col)
    
    def add_new_org(self):
        btn = Button(text="Add New organization", 
                     size_hint_y=None, 
                     height=40,
                     padding=[10, 20])
        btn.pos_hint = {'center_x': 0.5, 'center_y': 0.12}
        btn.bind(on_press=self.open_popup)
        self.add_widget(btn)
        
    def open_popup(self, instance):
        popup = OrgInputPopup(self)
        popup.open()
        
    def add_changes(self, org_id, org_name, org_type):
        if org_type in ['school', 'community', 'komodo']:
            cursor.execute(f"INSERT INTO organisations (org_id, org_name, org_type) VALUES ('{org_id}', '{org_name}', '{org_type}')")
            connection.commit()
            self.data_items.append(org_id)
            self.data_items.append(org_name)
            self.data_items.append(org_type)          
            
        else:
            print("Org type error")
                
class KomodoHubAppAdmin(App):
    def build(self):
        self.sm = ScreenManager()
        self.current_org_type = None
        self.current_org = None
        self.current_user = None
        self.current_user_type = None
        self.sm.add_widget(LoginScreen(name="login"))
        self.sm.add_widget(UsersConsole(name="AdminDash"))
        self.sm.add_widget(OrgConsole(name="org_admin"))
        self.sm.add_widget(RegisterScreen(name="register"))
        return self.sm

if __name__ == "__main__":
    komodoHubAppAdmin = KomodoHubAppAdmin()
    komodoHubAppAdmin.run()

  
# Admin Version
# Dashboard for Org admin and Super admin (Dashboard Screen)
# For Org admin, they can manage users in their org and reset passwords (User Management Screen)-
# school admins can change classes of students and teachers (Class Management Screen)-
# For Super admin, they can manage all users and orgs, they can also create new orgs and delete orgs, they can make org leaders (Org Management Screen)
# Org leaders have the same permissions as org admins but can also promote other users to admin, can't be demoted or deleted (Org Leader Management Screen)
