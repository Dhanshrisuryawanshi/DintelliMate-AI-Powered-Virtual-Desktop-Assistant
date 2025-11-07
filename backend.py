import speech_recognition as sr
import pyttsx3
import time
import datetime
import webbrowser
import os
import subprocess
import random
import requests
import ctypes
import psutil  # For battery monitoring
import threading

_HAS_PYAUTOGUI = False
try:
    import pyautogui
    _HAS_PYAUTOGUI = True
except Exception as e:
    print(f"[Warning] pyautogui could not be loaded: {e}")
    pyautogui = None

import smtplib
import pywhatkit as kit  # WhatsApp automation
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# ---------------- Initialize TTS ----------------
try:
    engine = pyttsx3.init()
    engine.setProperty('rate', 175)
except Exception as e:
    print(f"pyttsx3 init error: {e}")
    engine = None

def speak(text):
    if engine:
        try:
            engine.say(text)
            engine.runAndWait()
        except Exception as e:
            print(f"speak error: {e}")
            print(text)
    else:
        print(f"SPEAK: {text}")

# ---------------- Automation Functions ----------------
def greet_user():
    hour = datetime.datetime.now().hour
    if 5 <= hour < 12:
        greeting = "Good morning!"
    elif 12 <= hour < 18:
        greeting = "Good afternoon!"
    else:
        greeting = "Good evening!"

    
    speak(f"{greeting} How can I assist you today?")

# ---------------- Listen ----------------
def listen(mic_device_index=None):
    r = sr.Recognizer()
    with sr.Microphone(device_index=mic_device_index) as source:
        print("🎤 Listening...")
        r.adjust_for_ambient_noise(source)
        try:
            audio = r.listen(source, timeout=5, phrase_time_limit=7)
        except sr.WaitTimeoutError:
            speak("I didn’t hear anything. Please say that again.")
            return ""
    try:
        command = r.recognize_google(audio, language='en-in')
        print("You said:", command)
        return command.lower()
    except sr.UnknownValueError:
        speak("Sorry, I didn't understand. Please repeat.")
        return ""
    except sr.RequestError:
        speak("Network issue. Please check your internet connection.")
        return ""

# ---------------- Weather ----------------
def get_weather(city="Mumbai"):
    api_key = "YOUR_OPENWEATHER_API_KEY"  # Replace with your actual API key
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
    try:
        response = requests.get(url).json()
        if response["cod"] == 200:
            temp = response["main"]["temp"]
            desc = response["weather"][0]["description"]
            return f"The temperature in {city} is {temp}°C with {desc}."
        else:
            return "Sorry, I couldn't fetch the weather right now."
    except Exception as e:
        print(f"get_weather error: {e}")
        return "Error while getting weather data."

# ---------------- Music ----------------
def play_music():
    music_folder = r"C:\Users\YourUserName\Music"  # 👈 Change to your music folder path
    try:
        songs = os.listdir(music_folder)
        if songs:
            song = random.choice(songs)
            os.startfile(os.path.join(music_folder, song))
            speak(f"Playing {song}")
        else:
            speak("No songs found in your music folder.")
    except Exception as e:
        print(f"play_music error: {e}")
        speak("Music folder not found.")

# ---------------- System Controls ----------------
def shutdown_pc():
    speak("Shutting down your computer.")
    os.system("shutdown /s /t 5")

def restart_pc():
    speak("Restarting your computer.")
    os.system("shutdown /r /t 5")

def lock_pc():
    speak("Locking your computer.")
    ctypes.windll.user32.LockWorkStation()

def logout_pc():
    speak("Logging out.")
    os.system("shutdown -l")

def open_recycle_bin():
    speak("Opening Recycle Bin.")
    os.startfile("shell:RecycleBinFolder")

def volume_up():
    if _HAS_PYAUTOGUI:
        pyautogui.press("volumeup")
    speak("Volume increased.")

def volume_down():
    if _HAS_PYAUTOGUI:
        pyautogui.press("volumedown")
    speak("Volume decreased.")

def volume_mute():
    if _HAS_PYAUTOGUI:
        pyautogui.press("volumemute")
    speak("Volume muted.")

# ---------------- Email ----------------
def send_email(from_email, password, to_email, subject, message):
    msg = MIMEMultipart()
    msg['From'] = from_email
    msg['To'] = to_email
    msg['Subject'] = subject
    msg.attach(MIMEText(message, 'plain'))
    try:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login(from_email, password)
        server.send_message(msg)
        server.quit()
        speak("Email has been sent successfully!")
    except Exception as e:
        print(f"send_email error: {e}")
        speak("I am not able to send the email.")

def email_flow():
    speak("Please enter your Gmail address:")
    from_email = input("Enter your Gmail: ")

    speak("Please enter your App Password:")
    password = input("Enter your App Password: ")

    speak("Who should I send the email to?")
    to_email = input("Recipient Gmail: ")

    speak("What should be the subject?")
    subject = input("Subject: ")

    speak("What should I say in the email?")
    message = input("Message: ")

    if from_email and password and to_email and subject and message:
        send_email(from_email, password, to_email, subject, message)
    else:
        speak("All fields are required!")

# ---------------- Battery Check ----------------
def battery_check():
    battery = psutil.sensors_battery()
    if battery:
        percent = battery.percent
        plugged = battery.power_plugged
        if percent <= 30 and not plugged:
            speak("Mam, battery is low. Please charge me.")

# ---------------- Main Assistant ----------------
def run_assistant():
    greet_user()
    weather_alert = get_weather("Mumbai")
    speak(weather_alert)

    while True:
        battery_check()
        command = listen()
        if not command:
            time.sleep(0.5)
            continue

        # Voice Commands
        if "time" in command:
            time_now = datetime.datetime.now().strftime("%I:%M %p")
            speak(f"The time is {time_now}")

        elif "date" in command:
            date_today = datetime.datetime.now().strftime("%d %B %Y")
            speak(f"Today is {date_today}")

        elif "open chrome" in command:
            try:
                subprocess.Popen(["chrome"])
                speak("Opening Chrome")
            except Exception:
                speak("Chrome not found in PATH.")

        elif "open notepad" in command:
            os.startfile(r"C:\Windows\System32\notepad.exe")
            speak("Opening Notepad")

        elif "open vscode" in command or "open code" in command:
            try:
                subprocess.Popen(["code"])
                speak("Opening Visual Studio Code")
            except Exception:
                speak("VS Code not found in PATH.")

        elif "play music" in command:
            play_music()

        elif "weather" in command:
            speak("Which city?")
            city = listen()
            if city:
                speak(get_weather(city))

        elif "search song" in command or "play song" in command:
            speak("What song should I search?")
            song = listen()
            if song:
                webbrowser.open(f"https://www.youtube.com/results?search_query={song}")
                speak(f"Searching for {song} on YouTube")

        elif "search" in command:
            query = command.replace("search", "").strip()
            if not query:
                speak("What should I search?")
                query = listen()
            if query:
                webbrowser.open(f"https://www.google.com/search?q={query}")
                speak(f"Searching for {query} on Google")

        elif "send email" in command or "email" in command:
            email_flow()

        elif "send whatsapp" in command or "whatsapp" in command:
            speak("Please enter the contact number with country code")
            phone = input("Enter contact number (+91xxxxxxxxxx): ")

            speak("What message should I send?")
            message = listen()

            if phone and message:
                speak(f"Sending WhatsApp message to {phone}")
                try:
                    kit.sendwhatmsg_instantly(phone, message, wait_time=10, tab_close=True)
                    speak("Message sent successfully!")
                except Exception as e:
                    print(f"WhatsApp error: {e}")
                    speak("I could not send the WhatsApp message.")
            else:
                speak("Phone number or message is missing.")

        elif "shutdown" in command:
            shutdown_pc()
        elif "restart" in command:
            restart_pc()
        elif "lock" in command:
            lock_pc()
        elif "logout" in command:
            logout_pc()
        elif "recycle bin" in command:
            open_recycle_bin()
        elif "volume up" in command:
            volume_up()
        elif "volume down" in command:
            volume_down()
        elif "mute" in command or "volume mute" in command:
            volume_mute()

        elif "exit" in command or "quit" in command or "stop" in command:
            speak("Goodbye! Have a nice day.")
            break

# ---------------- Run Assistant in Thread ----------------
if __name__ == "__main__":
    assistant_thread = threading.Thread(target=run_assistant)
    assistant_thread.start()
