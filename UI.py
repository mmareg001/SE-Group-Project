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

# Load all .kv files from the UI_Menus directory
for file in os.listdir("UI_Menus"):
    if file.endswith(".kv"):
        with open(os.path.join("UI_Menus", file), encoding="utf-8") as f:
            Builder.load_string(f.read())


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

class KomodoHubApp(App):
    def build(self):
        sm = ScreenManager()
        sm.add_widget(LoginScreen(name="login"))
        sm.add_widget(HomeScreen(name="home"))
        sm.add_widget(OrganisationsScreen(name="organisations"))
        sm.add_widget(ReportScreen(name="report"))
        sm.add_widget(LibraryScreen(name="library"))
        sm.add_widget(MessagesScreen(name="messages"))

        return sm

if __name__ == "__main__":
    KomodoHubApp().run()
