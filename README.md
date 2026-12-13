# Pri's Desktop Assistant

A small voice assistant for Windows that greets you every time you open your PC and does what you ask: in English, Hindi or Hinglish.

## What it does

- **Greets you** on sign-in, unlock and wake from sleep, with a random nickname and a natural, energetic voice.
- **Shares a daily message** about dreams, discipline and persistence. This can be a quote, a short true story, or sometimes a little poem. There's a new one each day.
- **Takes voice commands**, several at once:
  - "Open Chrome, play Arijit Singh on YouTube and then open Notepad"
  - "Chrome kholo aur phir YouTube pe gaane chalao"
  - "Search Google for biryani recipes" / "Google pe biryani recipe search karo"
  - "Close Chrome" / "Chrome band karo"
  - "What time is it?" / "Kitne baje hain?"
- **Replies in Hindi** when you speak Hindi, and says sorry in Hindi when it doesn't understand.
- **Isn't always listening.** After the greeting it listens for 30 seconds (each command extends this). Then it closes until the next time you open your PC. Say "bye" or "alvida" to close it right away.

## Setup

Needs Windows 10/11, Python 3.10+, a microphone and an internet connection (for speech recognition and the neural voice).

```powershell
pip install -r requirements.txt
```

Try it right away:

```powershell
python assistant.py          # speak commands
python assistant.py --type   # type commands instead
```

Make it start automatically on sign-in, unlock and wake:

```powershell
powershell -ExecutionPolicy Bypass -File install_startup.ps1
```

To turn that off again: `schtasks /Delete /TN "Pri Assistant" /F`

## Customise

Everything is at the top of `assistant.py`:

| Setting | What it changes |
|---|---|
| `NICKNAMES`, `GREETINGS` | What it calls you and how it says hello |
| `DAILY_MESSAGES` | The daily quotes, stories and poems |
| `VOICE`, `VOICE_RATE`, `VOICE_PITCH` | Which voice it uses and how energetic it sounds |
| `HINDI_VOICE` | Voice used for Hindi replies |
| `APPS`, `SITES` | What "open …" can launch |
| `HINGLISH_RULES` | Hindi/Hinglish phrases it understands |
| `LISTEN_SECONDS` | How long it listens after greeting you |

## How it works

- Speech recognition: Google's speech API (`en-IN`), which writes Hindi speech in Roman letters ("Chrome kholo"). Those phrases are then mapped to English commands.
- Voice: Microsoft neural voices via [`edge-tts`](https://github.com/rany2/edge-tts), with Windows' built-in voice as an offline fallback.
- Auto-start: a Windows scheduled task with sign-in, unlock and wake-from-sleep triggers. A lock makes sure that you're greeted only once when several of them fire together.
