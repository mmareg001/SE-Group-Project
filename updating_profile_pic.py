#updating user profile picture on login
#using placeholder and profile pic
#to be added to the UI.py file

PROFILE_PIC_PATH = "Assets/ProfilePicture.png"
#to be added to the login screen
    self.profile_image = Image(size_hint=(None, None), width=400, height=400)
    self.layout.add_widget(self.profile_image)

"""if self.check_credentials(username, password):
    if os.path.exists(PROFILE_PIC_PATH):  # Ensure file exists
        self.profile_image.source = PROFILE_PIC_PATH  # Set profile picture """

if result:
    if os.path.exists(PROFILE_PIC_PATH):
        self.profile_image.source = PROFILE_PIC_PATH

"""
def check_credentials(self, username, password):
    """Authenticate user from database."""
    query = f"SELECT * FROM user_info WHERE username='{username}' AND password='{password}'"
    user = self.database.execute(query).fetchone()

    return bool(user)  # Return True if user exists, False otherwise """
