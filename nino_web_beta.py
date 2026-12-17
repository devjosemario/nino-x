from __future__ import annotations
import json, os, re, subprocess, threading, unicodedata, urllib.parse, webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI
from vosk import KaldiRecognizer, Model
BASE=Path(__file__).resolve().parent
WEB=BASE/"web"; VOSK_DIR=BASE/"vosk-model-small-pt-0.3"; SETTINGS=BASE/"config"/"nino_settings.json"
HOST="127.0.0.1"; PORT=int(os.environ.get("NINO_BETA_PORT","8766")); MAX_BODY=2*1024*1024
load_dotenv(BASE/".env")
PROVIDERS=[]; HISTORY=[]; CHAT_LOCK=threading.Lock(); VOSK_MODEL=None; VOSK_LOCK=threading.Lock()
SYSTEM=("Você é Nino X, assistente pessoal que conversa em português do Brasil. Responda com clareza e naturalidade, normalmente em até três frases. Neste beta web, não controle a tela, não execute ferramentas nem afirme ter feito ações no computador. O aplicativo executa somente as ações básicas informadas na interface.")
def normalize(text):
    text=unicodedata.normalize("NFKD",text.lower()); text="".join(c for c in text if not unicodedata.combining(c))
    return re.sub(r"\s+"," ",re.sub(r"[^\w\s]"," ",text)).strip()
def mode():
    try:
        data=json.loads(SETTINGS.read_text(encoding="utf-8")); value=data.get("modo_ia","local") if isinstance(data,dict) else "local"
        return value if value in {"local","online","automatico"} else "local"
    except (OSError,json.JSONDecodeError):return "local"
def save_mode(value):
    if value not in {"local","online","automatico"}:raise ValueError("Modo inválido.")
    SETTINGS.parent.mkdir(parents=True,exist_ok=True); tmp=SETTINGS.with_suffix(".tmp")
    tmp.write_text(json.dumps({"modo_ia":value},ensure_ascii=False,indent=2)+"\n",encoding="utf-8"); tmp.replace(SETTINGS)
def discover():
    found=[]
    specs=[("OpenJarvis",os.environ.get("OPENJARVIS_URL","http://127.0.0.1:8000/v1"),os.environ.get("OPENJARVIS_API_KEY","local"),os.environ.get("OPENJARVIS_MODEL"),2),("Ollama",os.environ.get("NINO_LOCAL_CHAT_URL","http://127.0.0.1:11434/v1"),"local",os.environ.get("NINO_LOCAL_CHAT_MODEL"),2)]
    for name,url,key,preferred,timeout in specs:
        try:
            client=OpenAI(api_key=key,base_url=url,timeout=90,max_retries=0); ids=[item.id for item in client.with_options(timeout=timeout).models.list().data]
            chosen=preferred if preferred in ids else None
            if not chosen and name=="Ollama":chosen=next((x for x in ids if x=="qwen3:4b-instruct"),None) or next((x for x in ids if x=="qwen3.5:4b"),None)
            if not chosen:chosen=next((x for x in ids if "embed" not in x.lower()),None)
            if chosen:found.append({"name":name,"group":"local","client":client,"model":chosen})
        except Exception:pass
    key=os.environ.get("GROQ_API_KEY","").strip()
    if key:found.append({"name":"Groq","group":"online","client":OpenAI(api_key=key,base_url="https://api.groq.com/openai/v1",timeout=30,max_retries=0),"model":os.environ.get("NINO_GROQ_MODEL","openai/gpt-oss-120b")})
    key=os.environ.get("GEMINI_API_KEY","").strip()
    if key:found.append({"name":"Gemini","group":"online","client":OpenAI(api_key=key,base_url="https://generativelanguage.googleapis.com/v1beta/openai/",timeout=30,max_retries=0),"model":os.environ.get("NINO_GEMINI_MODEL","gemini-3.8-flash")})
    return found
def ordered_providers():
    local=[p for p in PROVIDERS if p["group"]=="local"]; online=[p for p in PROVIDERS if p["group"]=="online"]
    return online+local if mode()=="online" else local+online if mode()=="automatico" else local
def status():
    return {"name":"Nino X Beta","mode":mode(),"providers":[{"name":p["name"],"group":p["group"],"model":p["model"]} for p in PROVIDERS],"voice_ready":VOSK_DIR.is_dir() and (VOSK_DIR/"final.mdl").is_file(),"online_configured":any(p["group"]=="online" for p in PROVIDERS)}
def basic(text):
    phrase=normalize(text)
    if not phrase:return None
    if re.search(r"\b(hora|horas)\b",phrase):return f"Agora são {datetime.now().strftime('%H:%M')}."
    if "data" in phrase or phrase in {"que dia e hoje","que dia hoje"}:return f"Hoje é {datetime.now().strftime('%d/%m/%Y')}."
    if re.search(r"\b(abrir|abra|abre|iniciar|inicie)\b",phrase):
        for pattern,cmd,success,label in [(r"\b(calculadora|calculator)\b",["calc.exe"],"Abri a calculadora.","a calculadora"),(r"\b(bloco de notas|notepad)\b",["notepad.exe"],"Abri o Bloco de Notas.","o Bloco de Notas"),(r"\b(arquivos|explorador de arquivos|explorador)\b",["explorer.exe"],"Abri o Explorador de Arquivos.","o Explorador de Arquivos")]:
            if re.search(pattern,phrase):
                try:subprocess.Popen(cmd);return success
                except OSError:return f"Não consegui abrir {label} neste computador."
    sites={"google":("https://www.google.com","Google"),"youtube":("https://www.youtube.com","YouTube"),"github":("https://github.com","GitHub")}
    if re.search(r"\b(abrir|abra|abre|acessar|acesse|acessa)\b",phrase):
        for key,(url,name) in sites.items():
            if re.search(rf"\b{key}\b",phrase):webbrowser.open(url,new=2);return f"Abri o {name} no navegador."
    match=re.search(r"^(?:pesquise|pesquisar|pesquisa|procure|procurar|buscar|busque)\s+(?:por\s+|sobre\s+|no google\s+)?(.+)$",phrase)
    if match and match.group(1).strip():
        term=match.group(1).strip();webbrowser.open("https://www.google.com/search?q="+urllib.parse.quote_plus(term),new=2)
        return f"Pesquisei “{term}” no Google."
    return None
def answer(text):
    result=basic(text)
    if result:
        with CHAT_LOCK:HISTORY.extend([{"role":"user","content":text},{"role":"assistant","content":result}]);del HISTORY[:-20]
        return {"text":result,"provider":"Nino (comando local)"}
    providers=ordered_providers()
    if not providers:
        msg=("Os comandos básicos continuam disponíveis, mas não encontrei um modelo local ativo para conversar. Selecione “Online” para usar o provedor configurado." if mode()=="local" else "Não encontrei um provedor de IA disponível para o modo selecionado. Confira a conexão ou a chave configurada.")
        return {"text":msg,"provider":"Nino"}
    with CHAT_LOCK:
        messages=[{"role":"system","content":SYSTEM},*HISTORY[-10:],{"role":"user","content":text}]
        for provider in providers:
            try:
                response=provider["client"].chat.completions.create(model=provider["model"],messages=messages,max_tokens=256)
                msg=(response.choices[0].message.content or "").strip() or "Não consegui formular uma resposta agora."
                HISTORY.extend([{"role":"user","content":text},{"role":"assistant","content":msg}]);del HISTORY[:-20]
                return {"text":msg,"provider":provider["name"]}
            except Exception as error:print(f"Falha do provedor: {type(error).__name__}")
        if mode()=="automatico":
            try:save_mode("local")
            except OSError:pass
        return {"text":"Não consegui obter resposta do provedor selecionado. Confira a conexão e o modo de IA e tente novamente.","provider":"Nino"}
def vosk_model():
    global VOSK_MODEL
    if VOSK_MODEL is None:
        with VOSK_LOCK:
            if VOSK_MODEL is None:
                if not VOSK_DIR.is_dir():raise RuntimeError("Modelo Vosk não encontrado.")
                VOSK_MODEL=Model(str(VOSK_DIR))
    return VOSK_MODEL
class Handler(BaseHTTPRequestHandler):
    server_version="NinoXBeta/1.0"
    def log_message(self,fmt,*args):print("%s - %s"%(self.address_string(),fmt%args))
    def send_data(self,code,body,ctype):
        self.send_response(code);self.send_header("Content-Type",ctype);self.send_header("X-Content-Type-Options","nosniff");self.send_header("Cache-Control","no-store");self.send_header("Content-Length",str(len(body)));self.end_headers();self.wfile.write(body)
    def send_json(self,code,data):self.send_data(code,json.dumps(data,ensure_ascii=False).encode(),"application/json; charset=utf-8")
    def local_only(self):
        host=self.headers.get("Host","").split(":")[0].strip("[]").lower(); origin=self.headers.get("Origin")
        return host in {"127.0.0.1","localhost"} and (not origin or origin.lower()==f"http://{host}:{PORT}")
    def json_body(self):
        try:size=int(self.headers.get("Content-Length","0"))
        except ValueError:raise ValueError("Tamanho de solicitação inválido.")
        if size<1 or size>MAX_BODY:raise ValueError("Solicitação vazia ou maior que 2 MB.")
        if "application/json" not in self.headers.get("Content-Type",""):raise ValueError("Envie dados JSON.")
        try:return json.loads(self.rfile.read(size).decode("utf-8"))
        except (UnicodeDecodeError,json.JSONDecodeError):raise ValueError("JSON inválido.")
    def do_GET(self):
        if not self.local_only():return self.send_json(403,{"error":"Acesso local permitido apenas."})
        if self.path=="/api/status":return self.send_json(200,status())
        if self.path in {"/","/index.html"}:
            try:body=(WEB/"index.html").read_bytes()
            except OSError:return self.send_json(500,{"error":"Interface beta não encontrada."})
            return self.send_data(200,body,"text/html; charset=utf-8")
        return self.send_json(404,{"error":"Rota não encontrada."})
    def do_POST(self):
        if not self.local_only():return self.send_json(403,{"error":"Acesso local permitido apenas."})
        if self.path=="/api/transcribe":
            try:size=int(self.headers.get("Content-Length","0"))
            except ValueError:return self.send_json(400,{"error":"Áudio inválido."})
            if size<1 or size>MAX_BODY:return self.send_json(413,{"error":"Áudio vazio ou maior que 2 MB."})
            raw=self.rfile.read(size)
            if len(raw)%2:return self.send_json(400,{"error":"Áudio PCM inválido."})
            try:
                recognizer=KaldiRecognizer(vosk_model(),16000);recognizer.SetWords(False);recognizer.AcceptWaveform(raw)
                return self.send_json(200,{"text":(json.loads(recognizer.FinalResult()).get("text") or "").strip()})
            except Exception as error:
                print(f"Falha ao transcrever: {type(error).__name__}")
                return self.send_json(503,{"error":"Não consegui transcrever. Confira o microfone e tente novamente."})
        try:data=self.json_body()
        except ValueError as error:return self.send_json(400,{"error":str(error)})
        if self.path=="/api/chat":
            text=data.get("text","") if isinstance(data,dict) else ""
            if not isinstance(text,str) or not text.strip() or len(text)>2000:return self.send_json(400,{"error":"Escreva uma mensagem de até 2.000 caracteres."})
            return self.send_json(200,answer(text.strip()))
        if self.path=="/api/mode":
            value=data.get("mode") if isinstance(data,dict) else None
            if value not in {"local","online","automatico"}:return self.send_json(400,{"error":"Modo inválido."})
            try:save_mode(value)
            except OSError:return self.send_json(500,{"error":"Não consegui salvar a preferência."})
            return self.send_json(200,status())
        if self.path=="/api/reset":
            with CHAT_LOCK:HISTORY.clear()
            return self.send_json(200,{"ok":True})
        return self.send_json(404,{"error":"Rota não encontrada."})
def main():
    global PROVIDERS
    PROVIDERS=discover();server=ThreadingHTTPServer((HOST,PORT),Handler);server.daemon_threads=True
    print(f"Nino X Beta pronto: http://127.0.0.1:{PORT}")
    print(f"Provedores locais detectados: {sum(p['group']=='local' for p in PROVIDERS)}")
    print(f"Provedor online configurado: {'sim' if any(p['group']=='online' for p in PROVIDERS) else 'não'}")
    try:server.serve_forever()
    except KeyboardInterrupt:print("\nNino X Beta encerrado.")
    finally:server.server_close()
if __name__=="__main__":main()
