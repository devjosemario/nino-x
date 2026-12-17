# Nino X

O Nino X é um projeto pessoal de assistente virtual para Windows. A proposta é combinar conversa com IA, voz e comandos locais, mantendo o processamento no computador sempre que possível.

**Estado do projeto:** beta em desenvolvimento. A interface web reúne os recursos básicos; algumas capacidades da versão desktop ainda estão em evolução.

## Tecnologias

- **Python** para a lógica do assistente e o servidor local.
- **HTML, CSS e JavaScript** para a interface web.
- **Ollama** e APIs compatíveis com OpenAI para conversar com modelos locais.
- **Groq** como opção de IA online.
- **Vosk** para transcrição local de voz na beta web e escuta da palavra de ativação no fluxo desktop.
- **Faster-Whisper** para transcrição de fala na versão desktop.
- **Edge TTS** para fala sintetizada na versão desktop.
- **PowerShell** para preparar o modelo de voz no Windows.

## O que a beta web já faz

- Abre uma interface de chat no próprio computador.
- Responde a comandos de hora e data.
- Abre a calculadora, o Bloco de Notas e o Explorador de Arquivos.
- Abre Google, YouTube e GitHub e faz pesquisas no Google.
- Aceita voz pelo microfone e transcreve em português localmente com Vosk.
- Conversa com Ollama ou OpenJarvis quando um servidor local está ativo; também oferece os modos Online e Automático.

A beta web é servida somente em 127.0.0.1:8766. Ela não aciona as ferramentas de controle de tela ou Blender da versão desktop.

## Publicar uma variante online no Vercel

A variante hospedada tem chat e transcrição de voz pela Groq, com chave mantida no servidor. Ela não executa comandos no computador do visitante. Consulte [DEPLOY-VERCEL.md](DEPLOY-VERCEL.md) para configurar a publicação. A beta local descrita abaixo continua sendo executada no Windows.

## Executar no Windows

Instale as dependências da interface: python -m pip install -r requirements-beta.txt

Para habilitar o microfone, instale o modelo Vosk com: powershell -ExecutionPolicy Bypass -File .\instalar-modelo-voz.ps1

Inicie com: .\INICIAR-BETA.bat

Depois abra http://127.0.0.1:8766. Mantenha a janela do terminal aberta enquanto usa o assistente. O arquivo .env.example mostra as variáveis opcionais para provedores locais e online. Não publique chaves de API.

Ao selecionar **Online**, as mensagens são enviadas ao provedor configurado. O modo inicial é **Local**.

## Versão desktop e próximos passos

O código desktop já explora conversa por voz, Faster-Whisper, palavra de ativação, memória em arquivos locais e automação visual do Windows. A beta web ainda não expõe todas essas funções.

O roadmap inclui tornar a conversa por voz mais confiável e natural, melhorar contexto e memória, ampliar integrações com aplicativos e continuar reforçando permissões e limites para ações no computador.
