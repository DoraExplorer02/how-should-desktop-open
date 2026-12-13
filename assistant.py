"""
Pri's desktop assistant.

On start it greets you by voice, then listens for commands such as:
    "open Google Chrome"
    "open YouTube and search Google for biryani recipes"
    "open notepad, open calculator then play Arijit Singh on YouTube"
Hindi / Hinglish works too:
    "Chrome kholo"   "YouTube pe Arijit Singh ke gaane chalao"   "Notepad kholo aur phir calculator kholo"
Say "bye" / "stop" / "alvida" to close it.

Run with  --type  to type commands instead of speaking them.
"""

import asyncio
import ctypes
import datetime
import os
import socket
import tempfile
import time
import random
import re
import subprocess
import sys
import urllib.parse
import webbrowser

import edge_tts
import pyttsx3
import speech_recognition as sr

try:  # so Hindi text never crashes printing
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

# ---------------------------------------------------------------- greetings

# "Bindaas" is spelled with a double a so the voice says it the Hindi way (बिंदास).
NICKNAMES = ["Pri", "Priyu", "Rockstar Pri", "Bindaas Bidu", "Bindaas", "Priyanshi", "Superstar Priyanshi"]

GREETINGS = [
    "Heyyy {name}! What would you like to build today?",
    "{part}, {name}! What would you like to build today?",
    "Hey hey, {name}! What would you like to build today?",
]

# One message per day, rotating by date: quotes, tiny true stories, and a poem now and then.
# Themes: dreams, discipline, persistence.
QUOTE, STORY, POEM = "quote", "story", "poem"

DAILY_MESSAGES = [
    (POEM, "Here's a little poem for you. "
           "Not every day will feel like gold, not every step will shine. "
           "But keep on walking, brave and bold, the summit's on the line. "
           "And remember, this is just the start!"),
    (QUOTE, "Swami Vivekananda said: Arise, awake, and stop not till the goal is reached. "
            "So no stopping today, superstar!"),
    (STORY, "Story time! Kalpana Chawla was a girl from Karnal who loved watching planes in the sky. "
            "People told her engineering wasn't for girls. She studied anyway, kept going, "
            "and became the first Indian-born woman to fly to space. Your sky is waiting too!"),
    (QUOTE, "Mae Jemison, the first African American woman in space, said: "
            "Never be limited by other people's limited imaginations. Dream without limits today!"),
    (QUOTE, "Amelia Earhart said: The most difficult thing is the decision to act. The rest is merely tenacity. "
            "So decide, and then don't let go!"),
    (STORY, "Story time! A stonecutter hits a rock a hundred times and not even a crack appears. "
            "On the hundred and first blow, it splits in two. "
            "It wasn't that last blow that did it. It was all the ones before. Keep hammering today!"),
    (QUOTE, "Abdul Kalam said: You have to dream before your dreams can come true. "
            "So dream big, and then get to work!"),
    (POEM, "A tiny poem for today. "
           "Discipline is quiet, it doesn't need applause. "
           "It shows up every morning, and it never needs a cause. "
           "Be that quiet fire today!"),
    (QUOTE, "Eleanor Roosevelt said: You must do the thing you think you cannot do. "
            "Pick that one scary thing today and do it!"),
    (STORY, "Story time! Arunima Sinha lost her leg after being pushed from a moving train. "
            "Just two years later, she stood on top of Mount Everest, "
            "the first woman amputee ever to do it. Nothing is too big for you either!"),
    (QUOTE, "Alan Kay said: The best way to predict the future is to invent it. "
            "So what are we inventing today?"),
    (QUOTE, "Lao Tzu said: The journey of a thousand miles begins with a single step. "
            "Take your step today. Just one!"),
    (POEM, "Here's a poem for you. "
           "The seed works in the dark for days, no flower and no sound. "
           "Then one fine morning, see it blaze, it bursts right through the ground. "
           "Your bloom is coming, Pri!"),
    (QUOTE, "Maya Angelou said: You may encounter many defeats, but you must not be defeated. "
            "Fall down, get up, keep shining!"),
    (STORY, "Story time! J K Rowling's first Harry Potter book was rejected by twelve publishers. "
            "She kept sending it out. The thirteenth said yes, and the rest is magic. "
            "A no is just a step towards your yes!"),
    (QUOTE, "Steve Jobs said: Your time is limited, so don't waste it living someone else's life. "
            "Build your own dream today!"),
    (QUOTE, "Marie Curie said: Nothing in life is to be feared, it is only to be understood. "
            "So be curious, not scared, today!"),
    (POEM, "A little poem. "
           "Motivation comes and goes, just like the morning breeze. "
           "But discipline is how it grows, from tiny seeds to trees. "
           "Show up today, even for a little bit!"),
    (QUOTE, "Kalpana Chawla said: The path from dreams to success does exist. "
            "May you have the vision to find it, the courage to get on to it, "
            "and the perseverance to follow it. That's you, Pri!"),
    (STORY, "Story time! Wilma Rudolph had polio as a child and had to wear a brace on her leg. "
            "Doctors said she might never walk normally. She trained and trained, "
            "and won three Olympic gold medals in running. Never let anyone set your limits!"),
    (QUOTE, "Reid Hoffman said: If you are not embarrassed by the first version of your product, "
            "you've launched too late. So ship it, even if it isn't perfect!"),
    (QUOTE, "Malala Yousafzai said: One child, one teacher, one book, one pen can change the world. "
            "Never underestimate what one person can do. That person is you!"),
    (POEM, "Here's a poem for today. "
           "They'll see the shine, they'll see the crown, they'll never see the grind. "
           "The nights you didn't let you down, the doubts you left behind. "
           "Keep grinding, star!"),
    (STORY, "Story time! Mary Kom grew up in a small village in Manipur, working in the fields. "
            "She took up boxing when people said girls shouldn't box. "
            "Even after becoming a mother of three, she came back and became a six-time world champion. "
            "Persistence wins, always!"),
    (QUOTE, "Ruth Bader Ginsburg said: Real change, enduring change, happens one step at a time. "
            "One step today is enough!"),
    (QUOTE, "Grace Hopper said: The most dangerous phrase in the language is, we've always done it this way. "
            "Go do something new today!"),
    (STORY, "Story time! The Chinese bamboo is watered for years and nothing seems to happen above the ground. "
            "All that time, it's growing strong roots. Then in just a few weeks, "
            "it shoots up to around ninety feet tall. Your roots are growing, Pri. Keep watering them!"),
    (QUOTE, "Paulo Coelho wrote: When you want something, all the universe conspires in helping you to achieve it. "
            "The universe is on your side today!"),
    (POEM, "A poem to start your day. "
           "Little steps on little days, they don't look like much at all. "
           "But stack them up in steady ways, and you'll build something tall. "
           "Let's stack a step today!"),
    (QUOTE, "Michelle Obama said: There is no limit to what we, as women, can accomplish. "
            "No limits today, Bindass!"),
    (QUOTE, "Sheryl Sandberg asked: What would you do if you weren't afraid? "
            "Go do exactly that today!"),
]

WEEKDAY_HYPE = {
    0: "Happy Monday! New week, new wins!",
    4: "It's Friday! Let's finish the week strong!",
    5: "Happy Saturday! Build something fun today!",
    6: "Happy Sunday! Rest, dream, and plan big!",
}


def message_of_the_day():
    today = datetime.date.today()
    _kind, msg = DAILY_MESSAGES[today.toordinal() % len(DAILY_MESSAGES)]
    hype = WEEKDAY_HYPE.get(today.weekday())
    return f"{hype} {msg}" if hype else msg


def time_of_day():
    h = datetime.datetime.now().hour
    if h < 12:
        return "Good morning"
    if h < 17:
        return "Good afternoon"
    return "Good evening"


def make_greeting():
    hello = random.choice(GREETINGS).format(name=random.choice(NICKNAMES), part=time_of_day())
    return f"{hello} {message_of_the_day()}"


# ---------------------------------------------------------------- speaking

# Natural Microsoft neural voice (needs internet). Other good ones:
#   "en-IN-NeerjaNeural" (calmer Indian female), "en-US-AvaNeural", "en-US-EmmaNeural",
#   "en-IN-PrabhatNeural" (Indian male)
VOICE = "en-IN-NeerjaExpressiveNeural"
VOICE_RATE = "+15%"   # faster = more energetic
VOICE_PITCH = "+8Hz"  # slightly higher = brighter, more upbeat
# Used for Hindi replies (sorry messages, and answers when you speak Hindi).
HINDI_VOICE = "hi-IN-SwaraNeural"
VOICE_FILE = os.path.join(tempfile.gettempdir(), f"pri_assistant_voice_{os.getpid()}.mp3")
LOG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assistant.log")


def log(msg):
    """Print and keep a small log, so startup problems can be diagnosed later."""
    print(msg, flush=True)
    try:
        if os.path.exists(LOG_FILE) and os.path.getsize(LOG_FILE) > 200_000:
            os.remove(LOG_FILE)
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"{datetime.datetime.now():%Y-%m-%d %H:%M:%S} [{os.getpid()}] {msg}\n")
    except OSError:
        pass


def internet_ok():
    try:
        socket.create_connection(("speech.platform.bing.com", 443), timeout=3).close()
        return True
    except OSError:
        return False


def _play_mp3(path):
    """Play an mp3 and wait until it finishes, using Windows' built-in player (no extra installs)."""
    mci = ctypes.windll.winmm.mciSendStringW
    mci("close pri_voice", None, 0, None)
    if mci(f'open "{path}" type mpegvideo alias pri_voice', None, 0, None) != 0:
        raise RuntimeError("could not open audio")
    mci("play pri_voice wait", None, 0, None)
    mci("close pri_voice", None, 0, None)


def _speak_neural(text, hindi=False):
    voice = HINDI_VOICE if hindi else VOICE

    async def _save():
        await edge_tts.Communicate(text, voice, rate=VOICE_RATE, pitch=VOICE_PITCH).save(VOICE_FILE)
    asyncio.run(asyncio.wait_for(_save(), timeout=12))  # never hang if the network is flaky
    _play_mp3(VOICE_FILE)


def speak(text, hindi=False):
    log(f"Assistant: {text}")
    try:
        _speak_neural(text, hindi)
        return
    except Exception as e:
        log(f"(natural voice unavailable, using backup voice: {type(e).__name__} {e})")
    try:
        engine = pyttsx3.init()  # re-init each time: avoids pyttsx3 hanging on Windows
        for v in engine.getProperty("voices"):
            if "zira" in v.name.lower():  # friendly female voice if present
                engine.setProperty("voice", v.id)
                break
        engine.setProperty("rate", 175)
        engine.say(text)
        engine.runAndWait()
        engine.stop()
    except Exception as e:  # never crash just because audio failed
        print(f"(could not speak: {e})")


# ---------------------------------------------------------------- listening

recognizer = sr.Recognizer()
recognizer.pause_threshold = 0.8


def listen():
    """Return what was said (lower-case) or '' if nothing understood."""
    with sr.Microphone() as source:
        print("\nListening...")
        try:
            audio = recognizer.listen(source, timeout=8, phrase_time_limit=12)
        except sr.WaitTimeoutError:
            return ""
    try:
        text = recognizer.recognize_google(audio, language="en-IN")
        print(f"You: {text}")
        return text.lower()
    except sr.UnknownValueError:
        return ""
    except sr.RequestError:
        speak("I can't reach the speech service. Check the internet connection.")
        return ""


# ---------------------------------------------------------------- what can be opened

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

# spoken name -> command to run
APPS = {
    "chrome": CHROME,
    "google chrome": CHROME,
    "notepad": "notepad.exe",
    "calculator": "calc.exe",
    "paint": "mspaint.exe",
    "file explorer": "explorer.exe",
    "explorer": "explorer.exe",
    "files": "explorer.exe",
    "settings": "ms-settings:",
    "command prompt": "cmd.exe",
    "terminal": "wt.exe",
    "task manager": "taskmgr.exe",
    "vs code": "code",
    "visual studio code": "code",
    "word": "winword",
    "excel": "excel",
    "powerpoint": "powerpnt",
    "spotify": "spotify:",
    "whatsapp": "whatsapp:",
    "camera": "microsoft.windows.camera:",
}

# spoken name -> website
SITES = {
    "youtube": "https://www.youtube.com",
    "gmail": "https://mail.google.com",
    "google": "https://www.google.com",
    "instagram": "https://www.instagram.com",
    "linkedin": "https://www.linkedin.com",
    "chatgpt": "https://chat.openai.com",
    "claude": "https://claude.ai",
    "netflix": "https://www.netflix.com",
    "amazon": "https://www.amazon.in",
    "google drive": "https://drive.google.com",
    "drive": "https://drive.google.com",
    "maps": "https://maps.google.com",
    "whatsapp web": "https://web.whatsapp.com",
}

# spoken name -> process name for "close ..."
PROCESSES = {
    "chrome": "chrome.exe", "google chrome": "chrome.exe", "notepad": "notepad.exe",
    "calculator": "CalculatorApp.exe", "paint": "mspaint.exe", "spotify": "Spotify.exe",
    "vs code": "Code.exe", "word": "WINWORD.EXE", "excel": "EXCEL.EXE",
}

VERBS = ("open", "launch", "start", "search", "google", "play", "close", "what", "tell", "bye",
         "stop", "exit", "quit", "goodbye")


def open_url(url):
    if os.path.exists(CHROME):
        subprocess.Popen([CHROME, url])
    else:
        webbrowser.open(url)


def run(target):
    # os.startfile handles .exe names on PATH, app protocols (spotify:) and settings
    try:
        os.startfile(target)
    except OSError:
        subprocess.Popen(f'start "" {target}', shell=True)


# ---------------------------------------------------------------- doing tasks

SEPARATORS = (r",|\band then\b|\bthen\b|\band\b|\balso\b"
              r"|\baur phir\b|\baur fir\b|\baur\b|\bphir\b|\bfir\b")

# Hindi / Hinglish -> English. Google's en-IN recognition writes Hindi speech in Roman letters,
# e.g. "Chrome kholo", "YouTube per Arijit Singh ke gane chalao".
HINGLISH_RULES = [
    (r"\b(alvida|tata|chalo bye|band ho jao|so jao|phir milte hain|fir milte hain)\b", "bye"),
    (r"^(?:youtube pe\s+)?(.+?)(?:\s+youtube pe)?\s+(?:chalao|chala do|chala de|bajao|baja do|baja de"
     r"|play karo|play kar do|lagao|laga do|laga de|sunao|suna do)$", "play {}"),
    (r"^(?:google pe\s+)?(.+?)(?:\s+google pe)?\s+(?:search karo|search kar do|search kardo|dhundo|dhoondo"
     r"|dhundho|dhoondho|khojo|google karo)$", "search {}"),
    (r"^(.+?)\s+(?:kholo|khol do|khol de|kholna|open karo|open kar do|open kardo|chalu karo|chalu kar do"
     r"|start karo)$", "open {}"),
    (r"^(.+?)\s+(?:band karo|band kar do|band kardo|bandh karo|bandh kar do|band kar de|close karo"
     r"|close kar do)$", "close {}"),
    (r"\b(kitne baje|kitna baje|time kya|kya time|samay kya)\b", "what time"),
    (r"\b(aaj (?:kya|kaun sa|kaunsa) (?:date|din|tarikh)|tarikh kya|date kya)\b", "what date"),
]


def to_english(piece):
    """Return (english_command, spoken_in_hindi)."""
    t = piece.strip().lower()
    t = re.sub(r"\b(please|plz|zara|jara|yaar)\b", " ", t)
    t = re.sub(r"\b(per|par)\b", "pe", t)
    t = re.sub(r"\s+", " ", t).strip()
    for pattern, template in HINGLISH_RULES:
        m = re.search(pattern, t)
        if m:
            arg = m.group(1) if "{}" in template else ""
            arg = re.sub(r"\s+(ke|ka|ki)\s+(gane|gaane|gana|gaana|song|songs)$", " songs", arg)
            arg = re.sub(r"^(gane|gaane|gana|gaana)$", "songs", arg)
            return template.format(arg).strip(), True
    return t, False


def is_command(text):
    return text.startswith(VERBS)


def split_tasks(command):
    """'open chrome and play songs on youtube then close notepad' -> 3 tasks.
    'notepad kholo aur phir calculator kholo' -> ['open notepad', 'open calculator'].
    A piece that isn't a command on its own is glued back on, so
    'search for salt and pepper' and 'salt aur pepper search karo' stay one task.
    Returns a list of (english_command, spoken_in_hindi)."""
    raw = [p.strip() for p in re.split(SEPARATORS, command.lower()) if p.strip()]
    tasks = []  # [raw_text, english, hindi]
    carry = None
    for p in raw:
        if carry:
            p, carry = f"{carry} and {p}", None
        eng, hindi = to_english(p)
        if is_command(eng):
            tasks.append([p, eng, hindi])
        elif tasks:  # e.g. the 'pepper' in 'search for salt and pepper'
            tasks[-1][0] += " and " + p
            tasks[-1][1:] = to_english(tasks[-1][0])
        else:        # e.g. the 'salt' in 'salt aur pepper search karo'
            carry = p
    if carry:
        tasks.append([carry, *to_english(carry)])
    return [(eng, hindi) for _, eng, hindi in tasks]


SORRY_HINDI = [
    "सॉरी प्रियू, मुझे समझ नहीं आया। ऐसे बोलो, Chrome खोलो, या YouTube पे गाने चलाओ।",
    "ओह, सॉरी प्री! मैं समझ नहीं पाई। एक बार फिर से बोलो ना? जैसे, Notepad खोलो।",
    "माफ़ करना प्रियू, ये मुझे समझ नहीं आया। ऐसे बोल के देखो, Google पे कुछ भी सर्च करो।",
]


def do_task(task, hindi=False):
    """Carry out one task (already in English). `hindi` = reply in Hindi.
    Returns False when the user wants to quit."""
    def say(en, hi):
        speak(hi if hindi else en, hindi=hindi)

    task = task.strip().lower()
    task = re.sub(r"^(please|can you|could you|hey|ok)\s+", "", task)
    task = re.sub(r"\s+(for me|please)$", "", task)

    if re.search(r"\b(bye|goodbye|stop|exit|quit)\b", task):
        return False

    # play <something> on youtube
    m = re.match(r"play (.+?)(?: on youtube)?$", task)
    if m:
        q = m.group(1)
        say(f"Playing {q} on YouTube.", f"YouTube पे {q} चला रही हूँ।")
        open_url("https://www.youtube.com/results?search_query=" + urllib.parse.quote(q))
        return True

    # search (google) for <something> / google <something>
    m = re.match(r"(?:search(?: google)?(?: for)?|google)\s+(.+)$", task)
    if m:
        q = m.group(1)
        say(f"Searching Google for {q}.", f"Google पे {q} सर्च कर रही हूँ।")
        open_url("https://www.google.com/search?q=" + urllib.parse.quote(q))
        return True

    # close <app>
    m = re.match(r"close (.+)$", task)
    if m:
        name = m.group(1).strip()
        proc = PROCESSES.get(name)
        if proc:
            subprocess.run(["taskkill", "/im", proc, "/f"], capture_output=True)
            say(f"Closed {name}.", f"{name} बंद कर दिया।")
        else:
            say(f"I don't know how to close {name} yet.", f"{name} बंद करना मुझे अभी नहीं आता।")
        return True

    # open <app or website>
    m = re.match(r"(?:open|launch|start)\s+(.+)$", task)
    if m:
        name = m.group(1).strip()
        name = re.sub(r"^(the|my)\s+", "", name)
        name = re.sub(r"\s+(app|application|website|site)$", "", name)
        if name in SITES:
            say(f"Opening {name}.", f"{name} खोल रही हूँ।")
            open_url(SITES[name])
        elif name in APPS:
            say(f"Opening {name}.", f"{name} खोल रही हूँ।")
            run(APPS[name])
        elif re.match(r"^[\w-]+\.(com|in|org|net|io|ai|co)$", name.replace(" ", "")):
            say(f"Opening {name}.", f"{name} खोल रही हूँ।")
            open_url("https://" + name.replace(" ", ""))
        else:
            say(f"I couldn't find {name}, so I'll search for it.", f"{name} नहीं मिला, तो Google पे ढूंढ रही हूँ।")
            open_url("https://www.google.com/search?q=" + urllib.parse.quote(name))
        return True

    now = datetime.datetime.now()
    if "time" in task:
        clock = now.strftime("%I:%M %p").lstrip("0")
        say(f"It's {clock}", f"अभी {clock} बजे हैं।")
        return True
    if "date" in task or "day" in task:
        say("Today is " + now.strftime("%A, %d %B %Y"), "आज " + now.strftime("%A, %d %B %Y") + " है।")
        return True

    # didn't understand -> always say sorry in Hindi
    speak(random.choice(SORRY_HINDI), hindi=True)
    return True


def handle(command):
    """Handle a full sentence that may contain several tasks.
    Returns (keep_running, spoke_hindi)."""
    tasks = split_tasks(command)
    spoke_hindi = any(h for _, h in tasks)
    for task, hindi in tasks:
        if not do_task(task, hindi):
            return False, spoke_hindi
    return True, spoke_hindi


# ---------------------------------------------------------------- short session

# Not continuous: after the greeting it listens for this many seconds. Each command you give
# restarts the timer. When you go quiet, it closes by itself until the next time you open the PC.
LISTEN_SECONDS = 30


# ---------------------------------------------------------------- main loop

PID_FILE = os.path.join(tempfile.gettempdir(), "pri_assistant.pid")


def _is_assistant_process(pid):
    out = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True).stdout
    return str(pid) in out and "python" in out.lower()


def take_over_from_old_instance():
    """Sign-in, unlock and wake can all fire together. If another copy started in the last
    2 minutes, let it do the greeting and quit. If an older copy is still running, close it
    so the fresh one greets you."""
    k32 = ctypes.windll.kernel32
    mutex = k32.CreateMutexW(None, False, "Local\\PriAssistantStartup")
    k32.WaitForSingleObject(mutex, 15000)  # only one copy runs this check at a time
    try:
        try:
            with open(PID_FILE) as f:
                old_pid, started = f.read().split()
            old_pid, started = int(old_pid), float(started)
            if old_pid != os.getpid() and _is_assistant_process(old_pid):
                if time.time() - started < 120:
                    log("another copy just started - letting it greet")
                    sys.exit(0)
                subprocess.run(["taskkill", "/PID", str(old_pid), "/F"], capture_output=True)
                log(f"closed old copy {old_pid}")
        except (OSError, ValueError):
            pass
        with open(PID_FILE, "w") as f:
            f.write(f"{os.getpid()} {time.time()}")
    finally:
        k32.ReleaseMutex(mutex)


def wait_until_unlocked():
    """After waking from sleep the lock screen may still be up - don't greet an empty room."""
    for _ in range(1800):  # check every 2s, for up to an hour
        out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq LogonUI.exe", "/NH"],
                             capture_output=True, text=True).stdout
        if "LogonUI.exe" not in out:
            return
        time.sleep(2)


def main():
    typing = "--type" in sys.argv
    if "--startup" in sys.argv:
        log("startup triggered")
        take_over_from_old_instance()
        wait_until_unlocked()
        log("desktop unlocked")
        for _ in range(20):  # after waking, Wi-Fi can take a few seconds to reconnect
            if internet_ok():
                break
            time.sleep(1.5)
        time.sleep(2)  # let the desktop and audio settle
    if not typing:
        try:
            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source, duration=1)
        except Exception as e:
            print(f"(microphone not available: {e}) - switching to typing mode")
            typing = True

    speak(make_greeting())

    if typing:  # typed mode: keep going until you type "bye"
        while True:
            command = input("\nYou: ").strip().lower()
            if command and not respond(command):
                return

    session_end = time.time() + LISTEN_SECONDS
    while time.time() < session_end:
        command = listen()
        if not command:
            continue
        if not respond(command):
            return
        session_end = time.time() + LISTEN_SECONDS
    log("no more commands - closing until next time")


def respond(command):
    """Do the command(s) and reply. Returns False when you said bye."""
    keep_going, hindi = handle(command)
    if not keep_going:
        if hindi:
            speak(random.choice(["बाय प्रियू! अपना ध्यान रखना!", "चलो बाय, बिंदास बिडू! फिर मिलते हैं!"]), hindi=True)
        else:
            speak(random.choice(["Bye Pri, take care!", "See you later, Priyu!", "Bye bye, Bindaas Bidu!"]))
        return False
    if hindi:
        speak(random.choice(["हो गया प्रियू!", "डन!", "हो गया प्री!"]), hindi=True)
    else:
        speak(random.choice(["Done!", "Boom, done!", "All set!"]))
    return True

if __name__ == "__main__":
    main()
