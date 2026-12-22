# 🤖 Meu Bot de Discord

Um bot de Discord com comandos de administração, gestão de cargos e automação.

## 📋 Comandos

### Administração
- `!ban <membro> [razão]` - Expulsa um membro
- `!kick <membro> [razão]` - Remove um membro
- `!purge <quantidade>` - Apaga mensagens
- `!announce <mensagem>` - Envia aviso em todos os canais

### Cargos
- `!createrole <nome>` - Cria um novo cargo
- `!giverole <membro> <cargo>` - Adiciona cargo
- `!takerole <membro> <cargo>` - Remove cargo
- `!roles` - Lista todos os cargos

### Utilitários
- `!ping` - Mostra latência
- `!userinfo <membro>` - Mostra info do membro
- `!serverinfo` - Mostra info do servidor

## 🚀 Como Usar

1. Clone o repositório
2. Crie um arquivo `.env` com seu token
3. Instale as dependências: `pip install -r requirements.txt`
4. Execute: `python bot.py`

## 🔑 Obtendo o Token

1. Acesse o [Discord Developer Portal](https://discord.com/developers/applications)
2. Crie ou selecione seu aplicativo
3. Vá em **Bot** > **Reset Token**
4. Copie o token para o arquivo `.env`