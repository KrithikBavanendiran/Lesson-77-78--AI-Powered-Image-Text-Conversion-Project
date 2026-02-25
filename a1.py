from config import API_KEY
from openai import OpenAI
import base64, re,os
from PIL import Image
from colorama import init, Fore, Style

init(autoreset=True)

cilent=OpenAI(api_key=API_KEY)

def data_url(path: str) -> str:
    ext=path.split('.')[-1].lower()
    mime="image/png" if ext=="png" else "image/jpeg"

    with open(path, "rb") as f:
        return f"data:{mime};base64," + base64.b64encode(f.read()).decode("utf-8")
    
def _words(text: str):
    return re.findall(r"\S+", (text or "").strip())

def _exact_n_words(text: str, n: int) -> str:
    return " ".join(_words(text)[:n])

def _ensure_sentence_end(text: str) -> str:
    t=(text or "").strip()
    if t and t[-1] not in ".!?":
        t+="."
    return t

def generate_text(prompt: str, max_new_tokens: int=220) -> str:
    raise Exception("Part 2 code not added")

def generate_exact_sentence(prompyt: str, n_words: int, max_new_tokens: int, tries: int=6) -> str:
    raise Exception("Part 2 code not added")
