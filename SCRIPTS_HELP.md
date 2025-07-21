# Movie Manager - Scripts de Controle

Este projeto inclui scripts para facilitar o uso da aplicação no dia a dia.

## 🚀 Scripts Disponíveis

### Para Windows (.bat - executa com duplo clique):

#### `start-app.bat` 
- **Função:** Inicia toda a aplicação
- **O que faz:**
  - Verifica se Docker está rodando  
  - Inicia todos os serviços (Database, Backend, Frontend)
  - Abre automaticamente no navegador
- **Como usar:** Duplo clique no arquivo

#### `stop-app.bat`
- **Função:** Para toda a aplicação
- **O que faz:** Encerra todos os containers de forma segura
- **Como usar:** Duplo clique no arquivo

#### `logs-app.bat`
- **Função:** Mostra logs e status dos serviços
- **O que faz:** Exibe status dos containers e logs recentes
- **Como usar:** Duplo clique no arquivo

#### `rebuild-app.bat`
- **Função:** Reconstrói a aplicação do zero
- **Quando usar:** Após alterações no código
- **Como usar:** Duplo clique no arquivo

### Para PowerShell (.ps1):

- `start-app.ps1` - Versão PowerShell do start-app.bat
- `stop-app.ps1` - Versão PowerShell do stop-app.bat

## 📱 Como Usar no Dia a Dia

### Primeira vez / Após alterações no código:
1. Execute `rebuild-app.bat`

### Uso normal:
1. **Para INICIAR:** Execute `start-app.bat`
2. **Para PARAR:** Execute `stop-app.bat`

### Para verificar problemas:
1. Execute `logs-app.bat`

## 🌐 Acessando a Aplicação

Após executar `start-app.bat`, a aplicação estará disponível em:
- **Frontend:** http://localhost
- **API (opcional):** http://localhost/api/

O navegador abrirá automaticamente!

## ⚙️ Comandos Manuais (Opcional)

Se preferir usar o terminal manualmente:

```bash
# Iniciar
docker compose up -d

# Parar  
docker compose down

# Ver logs
docker compose logs

# Reconstruir após mudanças
docker compose up -d --build
```

## 🔧 Solução de Problemas

1. **Docker não encontrado:** Instale o Docker Desktop
2. **Erro ao iniciar:** Execute `rebuild-app.bat`
3. **Aplicação não carrega:** Verifique logs com `logs-app.bat`
4. **Porta ocupada:** Feche outros serviços na porta 80
