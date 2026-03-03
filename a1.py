from config import API_KEY
from openai import OpenAI
import base64, re,os,time
from PIL import Image
from colorama import init, Fore, Style

init(autoreset=True)

cilent=OpenAI(api_key=API_KEY)
 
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
    response=cilent.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=max_new_tokens
    )
    return response.choices[0].message.content.strip()

def generate_exact_sentence(prompt: str, n_words: int, max_new_tokens: int, tries: int=5) -> str:
    last=""
    for _ in range(tries):
        last=generate_text(prompt, max_new_tokens)
        if len(_words(last))==n_words:
            return _ensure_sentence_end(_exact_n_words(last,n_words))
        
        prompt+=f"\nMake sure it's a least {n_words} words."
        time.sleep(0.2)

    return _ensure_sentence_end(_exact_n_words(last,n_words))

def get_basic_caption(image_path: str) -> str:
    print(f"{Fore.YELLOW}Generating basic caption ...")

    try:
        with open(image_path, "rb") as f:
            image_base64=base64.b64encode(f.read()).decode("utf-8")

        response=cilent.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {
                    "role": "user",
                  "content": [
                      {"type":"text","text":"Describe the image in one sentence."},
                      {"type":"image_url",
                       "image_url": {
                            "url": f"data:image/jpeg;base64,{image_base64}"},
                          },
                        ],
                    },
                ],
                max_tokens=100
            )
            
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"[Error] {e}"
    
def print_menu():
    print(f"""{Style.BRIGHT}{Fore.GREEN}
          ======= Image-To-Text Coversion =======
          Select output type:
          1. Caption (5 words)
          2. Description (30 words)
          3. Summary (50 words)
          4. Exit
          """)

def main():
    image_path=input(f"{Fore.BLUE}Enter the image path: (e.g., test.jpg): {Style.RESET_ALL}")

    if not os.path.exists(image_path):
        print(f"{Fore.RED}File does not exist")
        return
    try:
        Image.open(image_path)
    except Exception as e:
        print(f"{Fore.RED}Invalid image file: {e}")
        return
    basic_caption=get_basic_caption(image_path)
    print(f"{Fore.YELLOW}Basic Caption: {Style.BRIGHT}{basic_caption}\n")

    while True:
        print_menu()
        choice=input(f"{Fore.CYAN}Enter your choice (1-4): {Style.RESET_ALL}")

        if choice=="1":
            if basic_caption.startswith("[Error]"):
                print(f"{Fore.RED}{basic_caption}")
            else:
                out=_ensure_sentence_end(_exact_n_words(basic_caption,5))
                print(f"{Fore.GREEN} Caption (5 words): {Style.BRIGHT}{out}\n")
        elif choice=="2":
            prompt="Rewrite this into EXACTLY 30 words:\n\n"+basic_caption
            try:
                out=generate_exact_sentence(prompt,30,220)
                print(f"{Fore.GREEN} Description: {Fore.YELLOW}{out}\n")
            except Exception as e:
                print(f"{Fore.RED} {e}")
        elif choice=="3":
            prompt="Rewrite this into EXACTLY 50 words:\n\n"+basic_caption
            try:
                out=generate_exact_sentence(prompt,50,280)
                print(f"{Fore.GREEN} Summary: {Fore.YELLOW}{out}\n")
            except Exception as e:
                print(f"{Fore.RED} {e}")
        elif choice=="4":
            print(f"{Fore.GREEN}Goodbye!")
            break
        else:
            print(f"{Fore.RED}Invalid choice.")

if __name__=="__main__":
    main()