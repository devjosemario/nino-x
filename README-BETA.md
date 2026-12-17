# Nino X Beta — interface web local

Versão experimental do assistente Nino X com interface web local.

## Instalar e iniciar

1. Instale as dependências: python -m pip install -r requirements-beta.txt
2. Para habilitar o microfone, execute uma vez: powershell -ExecutionPolicy Bypass -File .\instalar-modelo-voz.ps1
3. Inicie: INICIAR-BETA.bat
4. Abra http://127.0.0.1:8766.

O servidor escuta somente neste computador. Mantenha a janela do terminal aberta; Ctrl+C encerra o servidor.

## Recursos do beta web

- Chat com OpenJarvis ou Ollama local, quando estiverem ativos.
- Modo Online com Groq se a chave e a conta estiverem válidas.
- Modo Automático tenta o modelo local e pode usar Groq como alternativa.
- Comandos locais: hora, data, abrir calculadora, Bloco de Notas e Explorador de Arquivos.
- Abrir Google, YouTube e GitHub; pesquisar no Google.
- Entrada de voz pelo navegador e transcrição local em português com Vosk.
- O código da assistente de voz para desktop, com Faster-Whisper, continua em nino_voz_groq.py.

O modelo de voz não é armazenado no Git; o instalador busca o Vosk Small Portuguese diretamente da [página oficial de modelos](https://alphacephei.com/vosk/models). O projeto lista esse modelo sob Apache 2.0.

O modo inicial é Local. Ao selecionar Online, as mensagens de conversa são enviadas ao Groq. Automático pode usar o provedor online se o modelo local não responder. As mensagens não são gravadas em disco. A interface web não usa controle de tela, Blender ou criação de pastas.

Configure credenciais locais em .env com base em .env.example. Nunca publique esse arquivo.
