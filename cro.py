import tkinter as tk
from threading import Thread, Lock
import speech_recognition as sr
import pyttsx3
import ollama
import psutil
import webbrowser
import json
import requests
import os
import subprocess
import datetime
import pyautogui
import math
import random
from TTS.api import TTS
import sounddevice as sd
import scipy.io.wavfile as wav
import pywhatkit
from wake_ai import listen_wake
import cv2
from PIL import Image, ImageTk
import pyautogui
import cv2
import numpy as np
from threading import Thread, Lock
import pytesseract

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# ---------------- GLOBAL ----------------

running = True
speech_lock = Lock()
listening_started = False   # 🔥 THIS FIXES YOUR ERROR

# ---------------- MEMORY ----------------
MEMORY_FILE="memory.json"

def load_memory():
    try:
        with open(MEMORY_FILE,"r") as f:
            return json.load(f)
    except:
        return {}

def save_memory(data):
    with open(MEMORY_FILE,"w") as f:
        json.dump(data,f)

memory=load_memory()

# ---------------- VOICE ----------------
engine=pyttsx3.init('sapi5')
voices=engine.getProperty('voices')

engine.setProperty('voice',voices[1].id)
engine.setProperty('rate',170)

assistant_name="cro"
print("Loading AI voice model...")

tts = TTS(model_name="tts_models/en/ljspeech/tacotron2-DDC")

# ---------------- GUI ----------------
root=tk.Tk()
root.title("MANI'S VOICE  ASSISTANT")
root.geometry("800x650")
root.configure(bg="black")

canvas=tk.Canvas(root,width=800,height=250,bg="black",highlightthickness=0)
canvas.pack()

bars=[]
for i in range(10):
    bar=canvas.create_rectangle(200+i*40,200,220+i*40,200,fill="cyan")
    bars.append(bar)
  
# ---------------- ANIMATION ----------------
angle=0
wave_angle = 0
def animate_voice_wave():

    global wave_angle

    canvas.delete("wave")

    cx = 400
    cy = 120
    radius = 100

    for i in range(20):

        angle = wave_angle + i*18

        x = cx + radius * math.cos(math.radians(angle))
        y = cy + radius * math.sin(math.radians(angle))

        size = random.randint(3,8)

        canvas.create_oval(
            x-size, y-size,
            x+size, y+size,
            fill="cyan",
            tags="wave"
        )

    wave_angle += 8

    root.after(60, animate_voice_wave)

from ultralytics import YOLO
import cv2

model = YOLO("yolov8n.pt")

def vision_ai():

    cap = cv2.VideoCapture(0)

    ret, frame = cap.read()

    results = model(frame)

    objects = []

    for r in results:
        for box in r.boxes:
            obj = model.names[int(box.cls)]
            objects.append(obj)

    cap.release()

    if objects:
        speak("I see " + ", ".join(set(objects)))
    else:
        speak("I see nothing")    
#
def read_screen_text():

    img = pyautogui.screenshot()
    frame = np.array(img)
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    text = pytesseract.image_to_string(gray)

    print("SCREEN TEXT:", text)

    return text        
def click_text(target):

    img = pyautogui.screenshot()
    frame = np.array(img)

    data = pytesseract.image_to_data(frame, output_type=pytesseract.Output.DICT)

    for i in range(len(data['text'])):

        word = data['text'][i]

        if target.lower() in word.lower():

            x = data['left'][i]
            y = data['top'][i]
            w = data['width'][i]
            h = data['height'][i]

            cx = x + w // 2
            cy = y + h // 2

            pyautogui.click(cx, cy)

            speak(f"Clicked {target}")

            return True

    speak("Text not found")
    return False
def animate():
    global angle

    canvas.delete("core")

    x=400
    y=120
    r=80

    for i in range(8):

        a=angle+i*45

        x1=x+r*math.cos(math.radians(a))
        y1=y+r*math.sin(math.radians(a))

        canvas.create_line(x,y,x1,y1,fill="cyan",width=2,tags="core")

    canvas.create_oval(x-40,y-40,x+40,y+40,outline="cyan",width=3,tags="core")

    angle+=5

    root.after(50,animate)

def animate_talking():
    for bar in bars:
        height=random.randint(120,200)
        canvas.coords(bar,canvas.coords(bar)[0],height,canvas.coords(bar)[2],200)
    root.update()
#----------------autoguide---------
def capture_screen():

    img = pyautogui.screenshot()

    frame = np.array(img)

    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    return frame
def screen_detect():

    frame = capture_screen()

    cv2.imshow("Jarvis Screen", frame)

    cv2.waitKey(1)
#ultra brain ----------
def ultra_plan(task):

    prompt = f"""
You are an autonomous AI.

Task: {task}

Break into executable steps.

Use simple commands like:
- create python code flask app
- install flask
- run python file
- open browser

ONLY steps. No explanation.
"""

    response = ollama.chat(
        model="phi3",
        messages=[{"role":"user","content":prompt}]
    )

    steps = response["message"]["content"]

    return steps.split("\n")
import time

def ultra_execute(task):

    speak("Ultra mode activated")

    steps = ultra_plan(task)

    for step in steps:

        step = step.strip().lower()

        if step == "":
            continue

        print("ULTRA STEP:", step)

        speak(step)

        # 🔥 custom handling
        if "create python code" in step:
            file = create_python_file(step)
            run_python_file(file)

        elif "install" in step:

            pkg = step.replace("install", "").replace("pip", "").strip()

        if pkg != "":
            subprocess.run(f"pip install {pkg}", shell=True)
            speak(f"Installing {pkg}")

        elif "run python file" in step:
            subprocess.Popen(["python", "ai_generated.py"])

        elif "open browser" in step:
            webbrowser.open("http://127.0.0.1:5000")

        else:
            run_command(step)

        time.sleep(2)    
def agent_plan(task):

    prompt = f"""
    Break this task into simple executable steps.

    Task: {task}

    Rules:
    - Only give steps
    - No explanation
    - No ``` or code blocks
    - No special symbols
    """

    try:
        response = ollama.chat(
            model="phi3",
            messages=[{"role": "user", "content": prompt}]
        )

        steps = response["message"]["content"].split("\n")

        return steps

    except:
        return []

def agent_execute(task):

    speak("Starting agent mode")

    steps = agent_plan(task)

    if not steps:
        speak("Planning failed")
        return

    for step in steps:

        step = step.strip().lower()

        if step == "":
            continue

        print("STEP:", step)
        speak(step[:80])

        # 🔥 CLEAN FILTER (IMPORTANT)
        if "```" in step or "bash" in step:
            continue

        try:
            run_command(step)
        except Exception as e:
            print("Step error:", e)

    speak("Task completed")
#net---
def check_internet_speed():
    try:
        import speedtest
        st = speedtest.Speedtest()
        st.get_best_server()
        download = st.download()/1_000_000
        upload = st.upload()/1_000_000
        return f"Download {download:.2f} Mbps Upload {upload:.2f} Mbps"
    except:
        return "Unable to check internet speed"    
#-------------------ai agent----------
def ai_agent(task):

    prompt = f"""
    You are a computer automation AI.

    Break the task into steps.

    Task: {task}

    Give steps only.
    """

    response = ollama.chat(
        model="phi3",
        messages=[{"role":"user","content":prompt}]
    )

    steps = response["message"]["content"]

    print("AI Plan:", steps)

    speak("Planning task")

    return steps
def ai_agent(task):

    prompt = f"""
    You are a Python automation AI.

    Rules:
    - Only use Python
    - No Java, no Maven, no JDK
    - No explanations
    - No brackets ()
    - No special symbols
    - Only simple commands

    Task: {task}
    """

    response = ollama.chat(
        model="phi3",
        messages=[{"role":"user","content":prompt}]
    )

    return response["message"]["content"]
#-------------code generator---------

def generate_code(task):

    prompt = f"""
    Write python code for the following task.

    Task: {task}

    Only return code.
    """

    response = ollama.chat(
        model="phi3",
        messages=[{"role":"user","content":prompt}]
    )

    code = response["message"]["content"]

    return code
def create_python_file(task):

    code = generate_code(task)

    filename = "ai_generated.py"

    with open(filename,"w",encoding="utf-8") as f:
        f.write(code)

    print("Generated code:\n",code)

    speak("Code created")

    return filename
def fix_code(code, error):

    prompt = f"""
The following python code has an error.

Code:
{code}

Error:
{error}

Fix the code and return only corrected python code.
No explanation.
"""

    response = ollama.chat(
        model="phi3",
        messages=[{"role":"user","content":prompt}]
    )

    fixed = response["message"]["content"]

    fixed = fixed.replace("```python","").replace("```","")

    return fixed.strip()    
def run_python_file(file):

    speak("Running the code")

    try:

        subprocess.run(["python", file], check=True)

    except subprocess.CalledProcessError as e:

        speak("Code has an error. Fixing it.")

        with open(file,"r",encoding="utf-8") as f:
            code = f.read()

        error = str(e)

        fixed = fix_code(code,error)

        with open(file,"w",encoding="utf-8") as f:
            f.write(fixed)

        speak("Code fixed. Running again.")

        subprocess.Popen(["python",file])
# ---------------- SPEAK ----------------


def speak(text):

    print(assistant_name + ":", text)

    output_box.insert(tk.END, f"{assistant_name}: {text}\n")
    output_box.see(tk.END)

    status_label.config(text="Speaking...")

    engine.say(text)
    engine.runAndWait()

    status_label.config(text="Waiting for command...")   

# ---------------- LISTEN ----------------
def listen():
    r = sr.Recognizer()
    r.energy_threshold = 300

    with speech_lock:   # 🔥 FIX MIC CRASH
        with sr.Microphone() as source:
            try:
                status_label.config(text="Listening...")
                r.adjust_for_ambient_noise(source, duration=0.5)

                audio = r.listen(source, timeout=5, phrase_time_limit=5)
                text = r.recognize_google(audio).lower()

                print("User:", text)

                output_box.insert(tk.END, f"You: {text}\n")
                output_box.see(tk.END)

                return text

            except:
                return ""

# ---------------- WAKE WORD ----------------
def wake_word_detect():

    r = sr.Recognizer()
    r.energy_threshold = 300

    with sr.Microphone() as source:

        try:

            print("Waiting for wake word...")

            r.adjust_for_ambient_noise(source, duration=1)

            audio = r.listen(source)

            text = r.recognize_google(audio).lower()

            print("Wake heard:", text)

            if "hey cro" in text or "hey bro" in text or "hey" in text:

                speak("yes boss cro is here")

                return True

        except Exception as e:
            print("Wake error:", e)

    return False
#learn
LEARN_FILE = "learn.json"

def load_learn():
    try:
        with open(LEARN_FILE, "r") as f:
            return json.load(f)
    except:
        return {}

def save_learn(data):
    with open(LEARN_FILE, "w") as f:
        json.dump(data, f)

learn_data = load_learn()    
#--------goal based ai---    
import re

def ultra_plan(task):

    prompt = f"""
Return ONLY clean steps.

Rules:
- No numbering
- No ``` 
- No explanation
- One command per line

Task: {task}
"""

    response = ollama.chat(
        model="phi3",
        messages=[{"role":"user","content":prompt}]
    )

    raw = response["message"]["content"]

    # 🔥 CLEAN EVERYTHING
    raw = re.sub(r"```.*?```", "", raw, flags=re.DOTALL)
    raw = raw.replace("```", "")

    lines = raw.split("\n")

    clean_steps = []

    for line in lines:
        line = line.strip()

        # remove numbering like 1. 2.
        line = re.sub(r"^\d+\.\s*", "", line)

        if line != "":
            clean_steps.append(line.lower())

    return clean_steps   
def ultra_execute(cmd):
    steps = ask_ai(cmd)

    for step in steps.split("\n"):

        if not step.strip():
            continue

        print("ULTRA STEP:", step)
        speak(step)

        # ❌ avoid markdown / bash lines
        if "```" in step or "bash" in step:
            continue

        run_command(step) 

#-----------auto thinking------
def auto_think():

    hour = datetime.datetime.now().hour

    if hour < 12:
        speak("Good morning boss. You can start learning something new")
        webbrowser.open("https://www.geeksforgeeks.org")

    elif hour < 18:
        speak("Good afternoon boss. Let's do some productive work")
        subprocess.Popen("notepad.exe")

    else:
        speak("Good evening boss. Maybe relax or watch something")
        webbrowser.open("https://youtube.com")    
#----------decesion ai--
def smart_decision(task):

    prompt = f"""
You are a smart AI assistant.

User request: {task}

Decide what action to take.
Return ONLY one simple command like:
- open youtube
- open notepad
- search python

No explanation.
"""

    response = ollama.chat(
        model="phi3",
        messages=[{"role":"user","content":prompt}]
    )

    decision = response["message"]["content"].lower()

    return decision
#----previous memory store---


# ---------------- AI ----------------
def ask_ai(question):

    response=ollama.chat(
        model="phi3",
        messages=[{"role":"user","content":question}]
    )

    return response["message"]["content"]
import re

def generate_code(task):

    prompt = f"""
Return ONLY Python code.

Do NOT include:
- ```python
- ```
- explanations
- comments outside code

Task: {task}
"""

    response = ollama.chat(
        model="phi3",
        messages=[{"role":"user","content":prompt}]
    )

    code = response["message"]["content"]

    # 🔥 STRONG CLEANING
    code = re.sub(r"```.*?```", "", code, flags=re.DOTALL)
    code = code.replace("```python", "")
    code = code.replace("```", "")

    # remove unwanted starting words
    lines = code.split("\n")
    clean_lines = []

    for line in lines:
        if "python" in line.lower():
            continue
        clean_lines.append(line)

    code = "\n".join(clean_lines)

    return code.strip()
def create_python_file(task):

    code = generate_code(task)

    # 🔥 If still bad → fallback
    if "```" in code or len(code.strip()) == 0:
        code = 'print("Hello from Cro AI")'

    filename = "ai_generated.py"

    with open(filename, "w", encoding="utf-8") as f:
        f.write(code)

    print("FINAL CODE:\n", code)

    speak("Code created")

    return filename  
def run_python_file(file):

    speak("Running the code")

    subprocess.Popen(["python",file])
# ---------------- WEATHER ----------------
import requests

def get_weather(city):

    api_key = "fa1daef5ea8c0588513191a2f797a5b1"   # <-- bro unga API key podu

    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"

    try:
        response = requests.get(url)
        data = response.json()

        # 🔥 Check error
        if data.get("cod") != 200:
            return f"Sorry boss, I couldn't find weather for {city}"

        temp = data["main"]["temp"]
        desc = data["weather"][0]["description"]

        return f"{city} la temperature {temp}°C with {desc}"

    except Exception as e:
        return "Weather service not working boss"
def project_planner(task):

    prompt = f"""
    Create a simple project plan.

    Task: {task}

    Give output like:
    filename1.py
    filename2.py

    Only filenames. No explanation.
    """

    try:
        res = ollama.chat(
            model="phi3",
            messages=[{"role":"user","content":prompt}]
        )

        files = res["message"]["content"].split("\n")

        return [f.strip() for f in files if ".py" in f]

    except:
        return []  
def generate_file_code(filename, task):

    prompt = f"""
    Write python code for file: {filename}

    Project: {task}

    Rules:
    - Only code
    - No explanation
    - No ```
    """

    try:
        res = ollama.chat(
            model="phi3",
            messages=[{"role":"user","content":prompt}]
        )

        return clean_code(res["message"]["content"])

    except:
        return ""  
def build_project(task):

    speak("Planning project")

    files = project_planner(task)

    if not files:
        speak("Planning failed")
        return

    os.makedirs("ai_project", exist_ok=True)

    for file in files:

        speak(f"Creating {file}")

        code = generate_file_code(file, task)

        path = os.path.join("ai_project", file)

        with open(path, "w") as f:
            f.write(code)

    speak("Project created")

    # run main file if exists
    main_file = os.path.join("ai_project", "main.py")

    if os.path.exists(main_file):
        subprocess.Popen(["python", main_file])                    
def open_software(name):

    paths = [
        "C:\\Program Files",
        "C:\\Program Files (x86)"
    ]

    for path in paths:

        for root_dir,dirs,files in os.walk(path):

            for file in files:

                if name.lower() in file.lower():

                    try:

                        full_path = os.path.join(root_dir,file)

                        os.startfile(full_path)

                        speak(f"Opening {name}")

                        return

                    except:
                        pass

    speak("Software not found")   
     

# ---------------- COMMAND SYSTEM ----------------
def run_command(cmd):

    global running
    global memory

# OPEN WEBSITES
    # 🔥 SELF LEARNING CHECK
    if cmd in learn_data:
        action = learn_data[cmd]
        speak(f"Executing learned command: {cmd}")
        os.system(action)
        return       

    if "search" in cmd:
            topic = cmd.replace("search", "").strip()
            webbrowser.open(f"https://www.google.com/search?q={topic}")
            speak(f"Searching {topic}")     
    elif "click" in cmd:
         word = cmd.replace("click", "").strip()
         click_text(word)        

    elif "play" in cmd:
            song = cmd.replace("play", "").strip()
            speak(f"Playing {song}")
            pywhatkit.playonyt(song)
    elif "off" in cmd:
            speak("Stopping the video")
            pyautogui.hotkey('ctrl', 'w')  
    elif "open youtube" in cmd:
        webbrowser.open("https://youtube.com")
        speak("Opening youtube")

    elif "open google" in cmd:
        webbrowser.open("https://google.com")
        speak("Opening google")

    elif "what do you see" in cmd:
         vision_ai()  

    elif "volume up" in cmd:
            pyautogui.press("volumeup")
            speak("Volume increased")

    elif "volume down" in cmd:
            pyautogui.press("volumedown")
            speak("Volume decreased")

    elif "mute" in cmd:
            pyautogui.press("volumemute")
            speak("Muted")  
    elif "joke" in cmd:
            joke = pyjokes.get_joke()
            speak(joke) 
    elif "weather" in cmd:
            webbrowser.open("https://www.google.com/search?q=weather")
            speak("Showing weather") 
    elif "who is" in cmd or "what is" in cmd:
            try:
               info = wikipedia.summary(cmd, 2)
               speak(info)
            except:
               speak("Sorry bro I could not find information")
    elif "my name is" in cmd:

            name = cmd.replace("my name is", "").strip()

            memory["name"] = name

            save_memory(memory)

            speak(f"Nice to meet you {name}") 
    elif "what is my name" in cmd:

            name = memory.get("name")

            if name:
               speak(f"Your name is {name}")
            else:
               speak("I don't know your name yet")            
        

    elif "friend" in cmd:

         speak("Sollu bro enna help venum")

         question = listen()
         answer = ask_friend(question)

         speak(answer[:300])     
        
    elif "battery" in cmd:
            battery = psutil.sensors_battery()
            percent = battery.percent
            speak(f"Battery is {percent} percent") 
   
    elif "lock computer" in cmd:
            speak("Locking your computer")
            ctypes.windll.user32.LockWorkStation()
    elif "internet speed" in cmd:
            speak("Checking internet speed")
            st = speedtest.Speedtest()

            download = st.download() / 1_000_000
            upload = st.upload() / 1_000_000

            speak(f"Download speed is {download:.2f} mbps")
            speak(f"Upload speed is {upload:.2f} mbps") 
    elif "open website" in cmd:
            site = cmd.replace("open website", "").strip()
            webbrowser.open(f"https://{site}.com")
            speak(f"Opening {site}")  
    elif "where is" in cmd:
            location = cmd.replace("where is", "").strip()
            webbrowser.open(f"https://www.google.com/maps/place/{location}")
            speak(f"Showing location of {location}")   
    elif "news" in cmd:
            webbrowser.open("https://news.google.com")
            speak("Here are the latest news")
    elif "send whatsapp message" in cmd:
            speak("Tell the phone number with country code")
            number = input("Enter number: " in cmd )

            speak("What message should I send")
            message = listen()
 
            pywhatkit.sendwhatmsg_instantly(number, message)

            speak("Message sent successfully")   
    elif "set reminder" in cmd:
            speak("What should I remind you")
            reminder = listen()

            speak("After how many seconds")
            seconds = int(input("Seconds: "))

            speak("Reminder set")
            time.sleep(seconds)

            speak(f"Reminder: {reminder}")  
    elif "start typing" in cmd:
            speak("Start speaking")

            while True:
                text = listen()

                if "stop typing" in text:
                    speak("Typing stopped")
                    break

                pyautogui.write(text + " ") 
                 
# OPEN APPS
    elif "agent" in cmd:
        task = cmd.replace("agent", "").strip()
        agent_execute(task)
    
    elif "open chrome" in cmd:
        subprocess.Popen("start chrome",shell=True)
        speak("Opening chrome")

    elif "open whatsapp" in cmd:
        webbrowser.open("https://web.whatsapp.com")

    elif "open gmail" in cmd:
        webbrowser.open("https://mail.google.com")
    elif "scroll" in cmd and "down" in cmd:
        pyautogui.scroll(-500)
        speak("Scrolling down")

    elif "scroll" in cmd and "up" in cmd:
        pyautogui.scroll(500)
        speak("Scrolling up")    
    elif "minimize window" in cmd:
        pyautogui.hotkey("win","down")

    elif "maximize window" in cmd:
        pyautogui.hotkey("win","up")

    elif "switch window" in cmd:
        pyautogui.hotkey("alt","tab")             
    
# OPEN DEFAULT APPS
    elif "open notepad" in cmd:
        subprocess.Popen("notepad.exe")
        speak("Opening notepad")

    elif "open calculator" in cmd:
        subprocess.Popen("calc.exe")
        speak("Opening calculator")
    elif "do task" in cmd:

        task = cmd.replace("do task","")

        plan = ai_agent(task)

        speak("Task planned")   
#goal
    elif "goal" in cmd or "i want" in cmd or "learn" in cmd:

        goal = cmd

        execute_goal(goal)         

# 🔥 AUTO SOFTWARE DETECTION (NEW FEATURE)

    elif cmd.startswith("open "):

        app = cmd.replace("open ", "")

        open_software(app)
    elif "show screen" in cmd:

        screen_detect()

        speak("Showing screen")  
#ultra 
    elif "build" in cmd:
        task = cmd.replace("build", "").strip()
        build_project(task)
    elif "ultra" in cmd or "build" in cmd or "create project" in cmd:

        ultra_execute(cmd)  
    elif "touch" in cmd:
        filename = cmd.replace("touch","").strip()
        open(filename,"w").close()
        speak("file created")
        
# STOP
    elif "stop " in cmd:
        speak("shutting down assistant")
        running = False

# AI CHAT
    else:

        try:
            answer = ask_ai(cmd)
            speak(answer[:300])

        except:
            speak("AI not available")
    

# MEMORY
    if cmd.startswith("remember"):

        try:
            data=cmd.replace("remember","").strip()

            key,value=data.split(" is ")

            memory[key.strip()]=value.strip()

            save_memory(memory)

            speak("I will remember that")

        except:
            speak("say remember something is something")

    elif cmd in memory:

        speak(memory[cmd])

#--------create code-------
    elif "create python code" in cmd:

        task = cmd.replace("create python code","")

        file = create_python_file(task)

        run_python_file(file)           

# CLOSE APPS
    elif "close notepad" in cmd:
        os.system("taskkill /f /im notepad.exe")

    elif "close calculator" in cmd:
        os.system("taskkill /f /im calc.exe")

    elif "close chrome" in cmd:
        os.system("taskkill /f /im chrome.exe")

# SYSTEM
    elif "shutdown computer" in cmd:
        os.system("shutdown /s /t 1")

    elif "restart computer" in cmd:
        os.system("shutdown /r /t 1")

# SCREENSHOT
    elif "take screenshot" in cmd:

        file=f"screenshot_{datetime.datetime.now().strftime('%H%M%S')}.png"

        pyautogui.screenshot(file)

        speak("Screenshot saved")

# TIME
    elif "time" in cmd:
        speak(datetime.datetime.now().strftime("%I:%M %p"))

    elif "date" in cmd:
        speak(datetime.datetime.now().strftime("%d %B %Y"))

# WEATHER
    elif "weather in" in cmd:
        city=cmd.split("weather in")[-1]
        speak(get_weather(city))
#desition
    elif "do something" in cmd or "think" in cmd:

        speak("Thinking boss")

        decision = smart_decision(cmd)

        print("AI Decision:", decision)

        run_command(decision)        

# PC STATUS
    elif "cpu usage" in cmd:
        speak(str(psutil.cpu_percent())+" percent")

    elif "ram usage" in cmd:
        speak(str(psutil.virtual_memory().percent)+" percent")

# STOP
    elif "stop " in cmd:

        speak("shutting down assistant")

        running=False

# AI
    elif "start ai mode" in cmd:

              speak("AI mode started. Ask me anything")

              while True:

                  question = listen()
                  if not question or question == "none":
                     continue
                  

                  if "stop ai" in question:
                      speak("Exiting AI mode")
                      break
                  answer = ask_ai(question)

                  print("AI:", answer)

                  speak(answer[:300])

    elif "wake screen" in cmd:
        speak("Waking the screen")
        pyautogui.press("shift")                     

#----store previous---
    
        
# ---------------- SYSTEM STATUS ----------------
def update_system():

    cpu=psutil.cpu_percent()
    ram=psutil.virtual_memory().percent

    try:
        battery=psutil.sensors_battery().percent
    except:
        battery="N/A"

    cpu_label.config(text=f"CPU: {cpu}%")
    ram_label.config(text=f"RAM: {ram}%")
    battery_label.config(text=f"Battery: {battery}%")

    root.after(5000,update_system)

# ---------------- MAIN LOOP ----------------
def jarvis_loop():
    global running

    speak("cro online")

    while running:
        try:
            wake = listen_wake()

            if wake:
                speak("yes boss")

                while True:
                    cmd = listen()

                    if cmd == "":
                        continue

                    if "stop listening" in cmd:
                        speak("sleeping")
                        break

                    run_command(cmd)

        except Exception as e:
            print("Loop Error:", e)

# ---------------- START THREAD ----------------
def start_jarvis():
    global listening_started

    if not listening_started:
        listening_started = True

        t = Thread(target=jarvis_loop)
        t.daemon = True
        t.start()

        speak("let start")
    else:
        speak("Already running")

# ---------------- GUI ----------------
title=tk.Label(root,text="MANI'S ASSISTANT",font=("Arial",28),fg="cyan",bg="black")
title.pack(pady=10)

status_label=tk.Label(root,text="System Ready",font=("Arial",14),fg="white",bg="black")
status_label.pack()

output_box=tk.Text(root,height=15,width=90,bg="black",fg="cyan")
output_box.pack(pady=10)

cpu_label=tk.Label(root,text="CPU:0%",fg="lime",bg="black")
cpu_label.pack()

ram_label=tk.Label(root,text="RAM:0%",fg="lime",bg="black")
ram_label.pack()

battery_label=tk.Label(root,text="Battery:0%",fg="lime",bg="black")
battery_label.pack()

start_button=tk.Button(root,text="Start Assistant",font=("Arial",14),command=start_jarvis)
start_button.pack(pady=20)

update_system()
animate()

root.mainloop()