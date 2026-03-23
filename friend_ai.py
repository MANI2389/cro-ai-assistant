import ollama

def ask_friend(question):

    prompt = f"""
You are a friendly AI called Thambi.

User kuda Tamil + Tanglish mix la pesu.

Rules:
- First line Tamil la sollu
- Next line Tanglish la explain pannu
- Friendly tone use pannu
- 'bro', 'da', 'machan' mathiri slang use pannalam
- Short aa clear aa answer kudu

Example:

Question: India capital enna?

Answer:
இந்தியாவின் தலைநகர் நியூ டெல்லி.
India capital New Delhi bro.

Question: {question}
"""

    try:

        response = ollama.chat(
            model="llama3",
            messages=[{"role":"user","content":prompt}]
        )

        return response["message"]["content"]

    except:
        return "Bro AI work agala da"