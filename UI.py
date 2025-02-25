from re import S
from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.image import Image
from kivy.uix.widget import Widget
from kivy.uix.floatlayout import FloatLayout
from kivy.lang import Builder
import os

schoolMode = True

# Load all .kv files from the UI_Menus directory
for file in os.listdir("UI_Menus"):
    if file.endswith(".kv"):
        with open(os.path.join("UI_Menus", file), encoding="utf-8") as f:
            Builder.load_string(f.read())

class HomeButton(Button):
    def on_release(self):
        if (schoolMode):
            komodoHubApp.sm.current = 'school'
            
        else:
            komodoHubApp.sm.current = 'home'

class BaseScreen(Screen):
    pass

class LoginScreen(BaseScreen):
    pass

class HomeScreen(BaseScreen):
    pass

class OrganisationsScreen(BaseScreen):
    pass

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

class SchoolActivitiesScreen(BaseScreen):
    pass

class SchoolGameScreen(BaseScreen):
    pass

class KomodoHubApp(App):
    def build(self):
        self.sm = ScreenManager()
        self.sm.add_widget(LoginScreen(name="login"))
        self.sm.add_widget(HomeScreen(name="home"))
        self.sm.add_widget(OrganisationsScreen(name="community"))
        self.sm.add_widget(ReportScreen(name="report"))
        self.sm.add_widget(LibraryScreen(name="library"))
        self.sm.add_widget(MessagesScreen(name="messages"))
        
        self.sm.add_widget(SchoolScreen(name="school"))
        self.sm.add_widget(ClassContentScreen(name="content"))
        self.sm.add_widget(SchoolActivitiesScreen(name="activities"))
        self.sm.add_widget(SchoolGameScreen(name="game"))

        return self.sm

if __name__ == "__main__":
    komodoHubApp = KomodoHubApp()
    komodoHubApp.run()
