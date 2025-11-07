import os
import time
import datetime
import webbrowser
import subprocess
import pyttsx3
import pywhatkit as kit
import psutil
import pyautogui
import smtplib
from email.message import EmailMessage
import requests
import random
import speech_recognition as sr
import ctypes

# ---------------- Voice Engine Setup ----------------
engine = pyttsx3.init()
voices = engine.getProperty("voices")
engine.setProperty("voice", voices[1].id)  # female voice
engine.setProperty("rate", 175)

def speak_and_print(text):
    print(f"DIntelliMate: {text}")
    try:
        engine.say(text)
        engine.runAndWait()  # This is CRUCIAL: ensures each command is spoken before proceeding
    except Exception as e:
        print(f"TTS error: {e}")

def listen(prompt=None):
    r = sr.Recognizer()
    with sr.Microphone() as source:
        if prompt:
            speak_and_print(prompt)
        r.adjust_for_ambient_noise(source)
        try:
            audio = r.listen(source, phrase_time_limit=6)
            command = r.recognize_google(audio, language='en-in')
            speak_and_print(f"You said: {command}")
            return command.lower()
        except sr.UnknownValueError:
            speak_and_print("Sorry, I didn’t catch that. Please repeat.")
            return ""
        except sr.RequestError:
            speak_and_print("Speech service error. Please check your internet connection.")
            return ""
        except Exception as e:
            speak_and_print(f"Listening error: {e}")
            return ""

# ---------------- System Features ----------------
def battery_check():
    battery = psutil.sensors_battery()
    if battery:
        percent = battery.percent
        if percent < 20:
            speak_and_print("Battery is low. Please plug in the charger.")
        elif percent > 95:
            speak_and_print("Battery is almost full. You can unplug the charger.")

def shutdown_pc():
    speak_and_print("Shutting down your computer.")
    os.system("shutdown /s /t 3")

def restart_pc():
    speak_and_print("Restarting your computer.")
    os.system("shutdown /r /t 3")

def logout_pc():
    speak_and_print("Logging out.")
    os.system("shutdown -l")

def lock_pc():
    speak_and_print("Locking your system.")
    ctypes.windll.user32.LockWorkStation()

def open_recycle_bin():
    speak_and_print("Opening Recycle Bin.")
    subprocess.Popen("explorer.exe shell:RecycleBinFolder")

# ---------------- Volume Control ----------------
def volume_up():
    pyautogui.press("volumeup")
    speak_and_print("Volume increased.")

def volume_down():
    pyautogui.press("volumedown")
    speak_and_print("Volume decreased.")

def volume_mute():
    pyautogui.press("volumemute")
    speak_and_print("Volume muted.")

# ---------------- Music ----------------
def play_music():
    music_dir = "C:\\Users\\Public\\Music"
    if os.path.exists(music_dir):
        songs = os.listdir(music_dir)
        if songs:
            song = random.choice(songs)
            os.startfile(os.path.join(music_dir, song))
            speak_and_print(f"Playing {song}")
        else:
            speak_and_print("No songs found in your music directory.")
    else:
        speak_and_print("Music directory not found.")

# ---------------- Weather ----------------
def get_weather(city):
    try:
        url = f"https://wttr.in/{city}?format=3"
        res = requests.get(url)
        speak_and_print(res.text)
        return res.text
    except Exception as e:
     speak_and_print("Sorry, I couldn't get the weather details.")


# ---------------- Email ----------------
def email_flow():
    receiver = listen("Who should I send the email to?")
    if not receiver:
        speak_and_print("Email cancelled due to missing recipient.")
        return

    subject = listen("What should be the subject?")
    if not subject:
        subject = "Email from DIntelliMate"

    content = listen("What should I say in the email?")
    if not content:
        content = "Hello, this is sent via DIntelliMate Assistant."

    sender = listen("Please say your Gmail address.")
    password = listen("Please say your App Password.")

    if not sender or not password:
        speak_and_print("Email cancelled due to missing credentials.")
        return

    try:
        msg = EmailMessage()
        msg.set_content(content)
        msg["To"] = receiver
        msg["From"] = sender
        msg["Subject"] = subject
        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login(sender, password)
            smtp.send_message(msg)
        speak_and_print("Email has been sent successfully.")
    except Exception as e:
        speak_and_print(f"I could not send the email due to: {e}")

# ---------------- WhatsApp ----------------
def send_whatsapp():
    phone = listen("Please say the contact number with country code.")
    message = listen("What message should I send?")
    if phone and message:
        try:
            speak_and_print(f"Sending WhatsApp message to {phone}")
            kit.sendwhatmsg_instantly(phone, message, wait_time=10, tab_close=True)
            speak_and_print("Message sent successfully.")
        except Exception as e:
            speak_and_print(f"I could not send the WhatsApp message due to: {e}")
    else:
        speak_and_print("WhatsApp send cancelled due to missing information.")

# ---------------- Main Assistant ----------------
def run_assistant():
    speak_and_print("Hello, I am DIntelliMate, your personal desktop assistant.")
    speak_and_print("How can I help you?")
    while True:
        battery_check()
        command = listen()
        if not command:
            continue

        if "time" in command:
            speak_and_print(f"The time is {datetime.datetime.now().strftime('%I:%M %p')}")
        elif "date" in command:
            speak_and_print(f"Today is {datetime.datetime.now().strftime('%d %B %Y')}")
        elif "open chrome" in command:
            try:
                subprocess.Popen(["chrome"])
                speak_and_print("Opening Chrome.")
            except Exception as e:
                speak_and_print(f"Chrome not found. Error: {e}")
        elif "open notepad" in command:
            try:
                os.startfile(r"C:\Windows\System32\notepad.exe")
                speak_and_print("Opening Notepad.")
            except Exception as e:
                speak_and_print(f"Notepad could not be opened: {e}")
        elif "open vscode" in command or "open code" in command:
            try:
                subprocess.Popen(["code"])
                speak_and_print("Opening Visual Studio Code.")
            except Exception as e:
                speak_and_print(f"VS Code not found. Error: {e}")
        elif "play music" in command:
            play_music()
        elif "weather" in command:
            city = listen("Which city?")
            if city:
                get_weather(city)
        elif "play song" in command or "search song" in command:
            song = listen("What song should I play?")
            if song:
                speak_and_print(f"Playing {song} on YouTube.")
                kit.playonyt(song)
        elif "search" in command:
            query = listen("What should I search for?")
            if query:
                speak_and_print(f"Searching for {query} on Google.")
                webbrowser.open(f"https://www.google.com/search?q={query}")
        elif "send email" in command:
            email_flow()
        elif "whatsapp" in command:
            send_whatsapp()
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
            speak_and_print("Goodbye! Have a nice day.")
            break
        else:
            speak_and_print("Sorry, I didn't understand that command.")

if __name__ == "__main__":
    run_assistant()
