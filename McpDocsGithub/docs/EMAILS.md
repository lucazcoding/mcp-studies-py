# ============================================================================
# ESTRUTURA DO PROJETO
# ============================================================================
# email-mcp-server/
# ├── server.py           # Servidor MCP principal
# ├── database.py         # Configuração e operações do banco
# ├── email_sender.py     # Lógica de envio de emails
# ├── models.py           # Modelos SQLAlchemy
# ├── config.py           # Configurações gerais
# ├── requirements.txt    # Dependências
# ├── .env.example        # Exemplo de variáveis de ambiente
# └── README.md           # Documentação
# ============================================================================

# ============================================================================
# FILE: requirements.txt
# ============================================================================
"""
mcp[cli]>=1.0.0
sqlalchemy>=2.0.0
python-dotenv>=1.0.0
email-validator>=2.0.0
aiosmtplib>=3.0.0
"""

# ============================================================================
# FILE: .env.example
# ============================================================================
"""
# Database Configuration
DATABASE_URL=sqlite:///./email_accounts.db

# Server Configuration
MCP_SERVER_NAME=Email Service
MCP_SERVER_HOST=localhost
MCP_SERVER_PORT=8000

# Debug
DEBUG=True
"""

# ============================================================================
# FILE: config.py
# ============================================================================
"""Configurações gerais do servidor."""
import os
from pathlib import Path
from dotenv import load_dotenv

# Carregar variáveis de ambiente
load_dotenv()

class Config:
    """Configurações da aplicação."""
    
    # Database
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./email_accounts.db")
    
    # MCP Server
    SERVER_NAME = os.getenv("MCP_SERVER_NAME", "Email Service")
    HOST = os.getenv("MCP_SERVER_HOST", "localhost")
    PORT = int(os.getenv("MCP_SERVER_PORT", "8000"))
    
    # Debug
    DEBUG = os.getenv("DEBUG", "True").lower() == "true"
    
    # Paths
    BASE_DIR = Path(__file__).parent
    
    @classmethod
    def get_database_url(cls) -> str:
        """Retorna URL do banco de dados."""
        return cls.DATABASE_URL


# ============================================================================
# FILE: models.py
# ============================================================================
"""Modelos do banco de dados."""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
from datetime import datetime

Base = declarative_base()


class EmailAccount(Base):
    """Modelo para contas de email."""
    
    __tablename__ = "emailaccount"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    smtp_server = Column(String(255), nullable=False)
    port = Column(Integer, nullable=False)
    username = Column(String(255), nullable=False)
    password = Column(String(255), nullable=False)
    use_ssl_tls = Column(Boolean, default=True, nullable=False)
    
    # Metadados
    created_at = Column(DateTime, default=func.now(), nullable=False)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    description = Column(Text, nullable=True)
    
    def __repr__(self):
        return f"<EmailAccount(email='{self.email}', smtp='{self.smtp_server}:{self.port}')>"
    
    def to_dict(self):
        """Converte para dicionário (sem senha)."""
        return {
            "id": self.id,
            "email": self.email,
            "smtp_server": self.smtp_server,
            "port": self.port,
            "username": self.username,
            "use_ssl_tls": self.use_ssl_tls,
            "is_active": self.is_active,
            "description": self.description,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }


class EmailLog(Base):
    """Modelo para log de emails enviados."""
    
    __tablename__ = "emaillog"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    from_email = Column(String(255), nullable=False)
    to_email = Column(String(255), nullable=False)
    subject = Column(String(500), nullable=False)
    status = Column(String(50), nullable=False)  # success, failed
    error_message = Column(Text, nullable=True)
    sent_at = Column(DateTime, default=func.now(), nullable=False)
    
    def __repr__(self):
        return f"<EmailLog(from='{self.from_email}', to='{self.to_email}', status='{self.status}')>"


# ============================================================================
# FILE: database.py
# ============================================================================
"""Gerenciamento de banco de dados."""
from contextlib import asynccontextmanager
from collections.abc import AsyncIterator
from dataclasses import dataclass
from typing import Optional

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.exc import SQLAlchemyError

from models import Base, EmailAccount, EmailLog
from config import Config


@dataclass
class DatabaseContext:
    """Contexto do banco de dados."""
    engine: any
    session_factory: sessionmaker


class DatabaseManager:
    """Gerenciador de banco de dados."""
    
    def __init__(self):
        self.engine = None
        self.session_factory = None
    
    def initialize(self) -> DatabaseContext:
        """Inicializa conexão com banco de dados."""
        print("🔌 Conectando ao banco de dados...")
        
        # Criar engine
        self.engine = create_engine(
            Config.get_database_url(),
            echo=Config.DEBUG,
            pool_pre_ping=True
        )
        
        # Criar tabelas
        Base.metadata.create_all(self.engine)
        
        # Criar session factory
        self.session_factory = sessionmaker(
            bind=self.engine,
            expire_on_commit=False
        )
        
        print("✅ Banco de dados conectado!")
        
        # Popular com dados de exemplo (apenas em desenvolvimento)
        if Config.DEBUG:
            self._seed_example_data()
        
        return DatabaseContext(
            engine=self.engine,
            session_factory=self.session_factory
        )
    
    def _seed_example_data(self):
        """Popula banco com dados de exemplo."""
        session = self.session_factory()
        try:
            # Verificar se já existe conta
            existing = session.query(EmailAccount).first()
            if not existing:
                print("📧 Criando conta de email de exemplo...")
                
                example_account = EmailAccount(
                    email="exemplo@gmail.com",
                    smtp_server="smtp.gmail.com",
                    port=587,
                    username="exemplo@gmail.com",
                    password="sua_senha_aqui",  # TROCAR por senha real ou app password
                    use_ssl_tls=True,
                    is_active=True,
                    description="Conta de exemplo para testes"
                )
                
                session.add(example_account)
                session.commit()
                print("✅ Conta de exemplo criada!")
        except Exception as e:
            print(f"⚠️ Erro ao criar dados de exemplo: {e}")
            session.rollback()
        finally:
            session.close()
    
    def shutdown(self):
        """Encerra conexão com banco."""
        if self.engine:
            print("👋 Desconectando do banco de dados...")
            self.engine.dispose()
            print("✅ Banco de dados desconectado!")
    
    def get_email_account(self, email: str) -> Optional[EmailAccount]:
        """Busca conta de email por endereço."""
        session = self.session_factory()
        try:
            stmt = select(EmailAccount).where(
                EmailAccount.email == email,
                EmailAccount.is_active == True
            )
            result = session.execute(stmt)
            return result.scalar_one_or_none()
        finally:
            session.close()
    
    def log_email(
        self,
        from_email: str,
        to_email: str,
        subject: str,
        status: str,
        error_message: Optional[str] = None
    ):
        """Registra log de email enviado."""
        session = self.session_factory()
        try:
            log = EmailLog(
                from_email=from_email,
                to_email=to_email,
                subject=subject,
                status=status,
                error_message=error_message
            )
            session.add(log)
            session.commit()
        except Exception as e:
            print(f"⚠️ Erro ao salvar log: {e}")
            session.rollback()
        finally:
            session.close()


# ============================================================================
# FILE: email_sender.py
# ============================================================================
"""Lógica de envio de emails."""
import aiosmtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional

from models import EmailAccount


class EmailSender:
    """Gerenciador de envio de emails."""
    
    @staticmethod
    async def send_email(
        account: EmailAccount,
        to_email: str,
        subject: str,
        text: str,
        html: Optional[str] = None
    ) -> tuple[bool, Optional[str]]:
        """
        Envia email usando configurações da conta.
        
        Args:
            account: Conta de email com credenciais
            to_email: Destinatário
            subject: Assunto
            text: Corpo do email (texto plano)
            html: Corpo do email (HTML, opcional)
        
        Returns:
            (sucesso: bool, mensagem_erro: Optional[str])
        """
        try:
            # Criar mensagem
            msg = MIMEMultipart("alternative")
            msg["From"] = account.email
            msg["To"] = to_email
            msg["Subject"] = subject
            
            # Adicionar parte texto
            part_text = MIMEText(text, "plain", "utf-8")
            msg.attach(part_text)
            
            # Adicionar parte HTML se fornecida
            if html:
                part_html = MIMEText(html, "html", "utf-8")
                msg.attach(part_html)
            
            # Configurar conexão SMTP
            smtp_client = aiosmtplib.SMTP(
                hostname=account.smtp_server,
                port=account.port,
                use_tls=account.use_ssl_tls
            )
            
            # Conectar e enviar
            async with smtp_client:
                # Fazer login
                await smtp_client.login(account.username, account.password)
                
                # Enviar email
                await smtp_client.send_message(msg)
            
            return True, None
            
        except aiosmtplib.SMTPException as e:
            error_msg = f"Erro SMTP: {str(e)}"
            return False, error_msg
            
        except Exception as e:
            error_msg = f"Erro inesperado: {str(e)}"
            return False, error_msg


# ============================================================================
# FILE: server.py
# ============================================================================
"""Servidor MCP para envio de emails."""
from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from mcp.server.fastmcp import FastMCP, Context
from mcp.server.session import ServerSession

from config import Config
from database import DatabaseManager, DatabaseContext
from email_sender import EmailSender


# Gerenciador de banco de dados global
db_manager = DatabaseManager()


@asynccontextmanager
async def app_lifespan(server: FastMCP) -> AsyncIterator[DatabaseContext]:
    """Gerencia ciclo de vida do servidor."""
    # STARTUP
    print(f"🚀 Iniciando {Config.SERVER_NAME}...")
    db_context = db_manager.initialize()
    
    try:
        yield db_context
    finally:
        # SHUTDOWN
        db_manager.shutdown()
        print(f"👋 {Config.SERVER_NAME} encerrado!")


# Criar servidor MCP
mcp = FastMCP(
    Config.SERVER_NAME,
    lifespan=app_lifespan
)


@mcp.tool()
async def send_mail(
    from_email: str,
    to_email: str,
    subject: str,
    text: str,
    html: str = None,
    ctx: Context[ServerSession, DatabaseContext] = None
) -> dict:
    """
    Envia email usando conta pré-cadastrada no banco de dados.
    
    Args:
        from_email: Email do remetente (deve estar cadastrado no banco)
        to_email: Email do destinatário
        subject: Assunto do email
        text: Corpo do email em texto plano
        html: Corpo do email em HTML (opcional)
    
    Returns:
        Dicionário com status do envio
    """
    # Log de início
    await ctx.info(f"📧 Preparando envio de email de {from_email} para {to_email}")
    
    # 1. Buscar conta no banco de dados
    await ctx.debug(f"🔍 Buscando conta: {from_email}")
    account = db_manager.get_email_account(from_email)
    
    if not account:
        error_msg = f"❌ Conta de email não encontrada: {from_email}"
        await ctx.error(error_msg)
        
        # Registrar tentativa falha
        db_manager.log_email(
            from_email=from_email,
            to_email=to_email,
            subject=subject,
            status="failed",
            error_message="Conta não encontrada"
        )
        
        return {
            "success": False,
            "error": "Conta de email não encontrada ou inativa",
            "from": from_email,
            "to": to_email
        }
    
    await ctx.info(f"✅ Conta encontrada: {account.smtp_server}:{account.port}")
    
    # 2. Enviar email
    await ctx.info(f"📤 Enviando email...")
    await ctx.report_progress(progress=0.5, total=1.0, message="Conectando ao servidor SMTP...")
    
    success, error_message = await EmailSender.send_email(
        account=account,
        to_email=to_email,
        subject=subject,
        text=text,
        html=html
    )
    
    # 3. Registrar resultado
    db_manager.log_email(
        from_email=from_email,
        to_email=to_email,
        subject=subject,
        status="success" if success else "failed",
        error_message=error_message
    )
    
    # 4. Retornar resultado
    await ctx.report_progress(progress=1.0, total=1.0, message="Concluído!")
    
    if success:
        await ctx.info(f"✅ Email enviado com sucesso!")
        return {
            "success": True,
            "message": "Email enviado com sucesso",
            "from": from_email,
            "to": to_email,
            "subject": subject
        }
    else:
        await ctx.error(f"❌ Falha no envio: {error_message}")
        return {
            "success": False,
            "error": error_message,
            "from": from_email,
            "to": to_email
        }


@mcp.tool()
async def list_email_accounts(
    ctx: Context[ServerSession, DatabaseContext] = None
) -> list[dict]:
    """
    Lista todas as contas de email cadastradas (sem senhas).
    
    Returns:
        Lista de contas de email
    """
    await ctx.info("📋 Listando contas de email cadastradas...")
    
    session = db_manager.session_factory()
    try:
        from models import EmailAccount
        accounts = session.query(EmailAccount).filter_by(is_active=True).all()
        
        result = [acc.to_dict() for acc in accounts]
        
        await ctx.info(f"✅ Encontradas {len(result)} conta(s)")
        return result
        
    finally:
        session.close()


@mcp.tool()
async def get_email_stats(
    ctx: Context[ServerSession, DatabaseContext] = None
) -> dict:
    """
    Retorna estatísticas de emails enviados.
    
    Returns:
        Estatísticas de envio
    """
    await ctx.info("📊 Calculando estatísticas...")
    
    session = db_manager.session_factory()
    try:
        from models import EmailLog
        
        total = session.query(EmailLog).count()
        success = session.query(EmailLog).filter_by(status="success").count()
        failed = session.query(EmailLog).filter_by(status="failed").count()
        
        return {
            "total_emails": total,
            "successful": success,
            "failed": failed,
            "success_rate": f"{(success/total*100):.1f}%" if total > 0 else "0%"
        }
        
    finally:
        session.close()


# ============================================================================
# EXECUTAR SERVIDOR
# ============================================================================
if __name__ == "__main__":
    print("=" * 70)
    print(f"  {Config.SERVER_NAME}")
    print("=" * 70)
    print(f"  Host: {Config.HOST}")
    print(f"  Port: {Config.PORT}")
    print(f"  Transport: Streamable HTTP")
    print(f"  Database: {Config.DATABASE_URL}")
    print("=" * 70)
    
    mcp.run(
        transport="streamable-http",
        host=Config.HOST,
        port=Config.PORT,
        stateless_http=True,
        json_response=True
    )


# ============================================================================
# FILE: README.md
# ============================================================================
"""
# MCP Email Server

Servidor MCP para envio de emails seguro e dinâmico usando contas pré-cadastradas.

## 🚀 Instalação

```bash
# 1. Criar ambiente virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\\Scripts\\activate  # Windows

# 2. Instalar dependências
pip install -r requirements.txt

# 3. Configurar variáveis de ambiente
cp .env.example .env
# Editar .env com suas configurações
```

## 📝 Configuração do Banco de Dados

### Adicionar Conta de Email Manualmente

```python
from database import DatabaseManager
from models import EmailAccount

db = DatabaseManager()
db.initialize()

session = db.session_factory()

# Criar nova conta
account = EmailAccount(
    email="seu-email@gmail.com",
    smtp_server="smtp.gmail.com",
    port=587,
    username="seu-email@gmail.com",
    password="sua-senha-de-app",  # Use App Password do Gmail!
    use_ssl_tls=True,
    is_active=True,
    description="Minha conta principal"
)

session.add(account)
session.commit()
session.close()

print("✅ Conta adicionada!")
```

### Gmail - Gerar App Password

1. Acesse: https://myaccount.google.com/security
2. Ative "Verificação em duas etapas"
3. Vá em "Senhas de app"
4. Gere senha para "Email"
5. Use essa senha no campo `password`

## 🎯 Executar Servidor

```bash
# Modo desenvolvimento
python server.py

# Com UV
uv run server.py
```

O servidor estará disponível em: `http://localhost:8000/mcp`

## 🔌 Conectar no Claude Code

```bash
claude mcp add --transport http email-service http://localhost:8000/mcp
```

## 🛠️ Ferramentas Disponíveis

### 1. send_mail
Envia email usando conta cadastrada.

**Parâmetros:**
- `from_email` (str): Email remetente (deve estar no banco)
- `to_email` (str): Email destinatário
- `subject` (str): Assunto
- `text` (str): Corpo do email
- `html` (str, opcional): Versão HTML do email

**Exemplo:**
```python
send_mail(
    from_email="seu-email@gmail.com",
    to_email="destinatario@example.com",
    subject="Teste de Email",
    text="Este é um email de teste enviado via MCP!"
)
```

### 2. list_email_accounts
Lista contas de email cadastradas (sem senhas).

### 3. get_email_stats
Retorna estatísticas de emails enviados.

## 📂 Estrutura do Projeto

```
email-mcp-server/
├── server.py           # Servidor MCP principal
├── database.py         # Gerenciamento do banco
├── email_sender.py     # Lógica de envio
├── models.py           # Modelos SQLAlchemy
├── config.py           # Configurações
├── requirements.txt    # Dependências
├── .env               # Variáveis de ambiente
└── README.md          # Documentação
```

## 🔒 Segurança

- ✅ Credenciais armazenadas no banco (não expostas na API)
- ✅ Logs de todos os envios
- ✅ Validação de contas ativas
- ⚠️ Use App Passwords, não senhas reais
- ⚠️ Em produção, criptografe senhas no banco

## 🐛 Debug

Ativar logs detalhados em `.env`:
```
DEBUG=True
```

## 📊 Banco de Dados

### Tabela: emailaccount
- id, email, smtp_server, port
- username, password, use_ssl_tls
- is_active, created_at, updated_at

### Tabela: emaillog
- id, from_email, to_email, subject
- status, error_message, sent_at

## 🎓 Exemplo de Uso com IA

**Usuário:** "Envie um email para joao@example.com avisando sobre a reunião de amanhã"

**IA usa a tool:**
```python
send_mail(
    from_email="contato@empresa.com",
    to_email="joao@example.com",
    subject="Lembrete: Reunião amanhã",
    text="Olá João,\\n\\nLembramos que temos reunião amanhã às 10h.\\n\\nAté lá!"
)
```

## 📝 TODO

- [ ] Adicionar suporte a anexos
- [ ] Implementar templates de email
- [ ] Adicionar fila de envio assíncrona
- [ ] Criptografar senhas no banco
- [ ] Adicionar rate limiting
- [ ] Suportar múltiplos destinatários (CC, BCC)
"""