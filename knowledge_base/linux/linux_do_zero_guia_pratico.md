# Linux do Zero ao Intermediário — Guia Prático para Iniciantes

Este guia cobre a base completa de **Linux** que todo estudante de **Cibersegurança** (Blue Team ou Red Team) e **Engenharia de IA** precisa dominar antes de ferramentas avançadas.

---

## 1. Como o Linux Organiza Pastas (Árvore de Diretórios)
No Windows existem `C:\`, `D:\`. No Linux, **tudo começa na raiz `/`**.

| Pasta | Para que serve | Por que importa em Segurança |
| :--- | :--- | :--- |
| `/` | Raiz do sistema | Topo de toda a árvore de arquivos |
| `/home/usuario` (`~`) | Sua pasta pessoal (Documentos, projetos) | Onde você trabalha no dia a dia |
| `/root` | Pasta pessoal do superusuário (`root`) | Apenas o administrador acessa |
| `/etc` | Arquivos de configuração do sistema e serviços | `/etc/passwd`, `/etc/shadow` (hashes de senhas), `/etc/ssh/sshd_config` |
| `/var/log` | Logs do sistema, autenticação e servidores | Primeira pasta que um analista **Blue Team** investiga! |
| `/tmp` | Arquivos temporários (qualquer usuário escreve) | Área frequentemente monitorada contra scripts maliciosos |
| `/bin` e `/usr/bin` | Programas e comandos comuns (`ls`, `grep`, `python3`) | Onde vivem os binários executáveis |
| `/proc` | Sistema de arquivos virtual em RAM | Mostra processos ativos, CPU e memória em tempo real |

---

## 2. Navegação e Manipulação de Arquivos (Os 12 Primeiros Comandos)
- `pwd` → mostra em qual pasta você está (*Print Working Directory*).
- `ls -la` → lista todos os arquivos, inclusive ocultos (que começam com `.`) e suas permissões.
- `cd /etc` → entra na pasta `/etc` (`cd ..` volta 1 nível; `cd ~` vai para sua pasta pessoal).
- `mkdir meu_lab` → cria uma pasta (`mkdir -p a/b/c` cria pastas aninhadas).
- `touch nota.txt` → cria um arquivo vazio.
- `cp origem.txt destino.txt` → copia arquivo (`cp -r pasta1 pasta2` copia pasta inteira).
- `mv antigo.txt novo.txt` → move ou renomeia arquivo.
- `rm arquivo.txt` → apaga arquivo (`rm -rf pasta` apaga pasta sem pedir confirmação — cuidado!).
- `cat arquivo.txt` → mostra o conteúdo inteiro no terminal.
- `less arquivo.txt` → abre arquivo grande com rolagem (aperte `q` para sair).
- `head -n 20 arquivo.log` / `tail -n 20 arquivo.log` → vê as primeiras ou últimas 20 linhas (`tail -f` acompanha ao vivo!).
- `nano arquivo.txt` → editor de texto simples no terminal (`Ctrl+O` salva, `Ctrl+X` sai).

---

## 3. Busca, Filtros e Pipes (`|`, `>`, `grep`, `find`)
A mágica do Linux está em conectar comandos com o **pipe `|`** (a saída de um vira a entrada do próximo):
- `grep -i "failed" /var/log/auth.log` → procura a palavra `failed` ignorando maiúsculas/minúsculas.
- `cat /etc/passwd | grep "/bin/bash"` → lista apenas usuários que possuem shell interativo.
- `find /home -name "*.pdf" 2>/dev/null` → encontra todos os `.pdf` em `/home` escondendo erros de permissão (`2>/dev/null`).
- `ls -la > lista.txt` → grava a saída dentro de `lista.txt` (`>>` adiciona ao final sem apagar).
- `wc -l arquivo.log` → conta quantas linhas existem no arquivo.

---

## 4. Usuários, `sudo` e Permissões (`rwx`, `chmod`, `chown`)
Ao rodar `ls -la`, você verá algo como `-rwxr-xr--`:
- 1º caractere: `-` (arquivo) ou `d` (diretório) ou `l` (link simbólico).
- Próximos 3 (`rwx`): permissões do **Dono (u)**.
- Próximos 3 (`r-x`): permissões do **Grupo (g)**.
- Últimos 3 (`r--`): permissões de **Outros (o)**.

**Valores numéricos (octal):** `r = 4` (leitura), `w = 2` (escrita), `x = 1` (execução).
- `chmod 600 chave_ssh` → só o dono lê e escreve (`6 = 4+2`).
- `chmod 755 script.sh` → dono faz tudo (`7`), grupo e outros leem e executam (`5 = 4+1`).
- `chmod +x script.sh` → adiciona permissão de execução rapidamente.
- `sudo comando` → executa 1 comando específico como administrador (`root`) de forma auditada.
- `whoami` e `id` → mostra quem você é e a quais grupos pertence (`sudo`, `docker`, etc.).

---

## 5. Processos, Serviços e Pacotes (`apt`)
- `ps aux` → lista todos os processos rodando na máquina.
- `top` ou `htop` → monitor em tempo real de CPU e RAM (como o Gerenciador de Tarefas).
- `kill PID` (ou `kill -9 PID`) → encerra um processo pelo número PID.
- `systemctl status ssh` → verifica se um serviço está ativo (`start`, `stop`, `restart`, `enable`).
- `sudo apt update && sudo apt upgrade -y` → atualiza a lista e os pacotes no Ubuntu/Kali/Debian.
- `sudo apt install curl net-tools htop` → instala ferramentas oficiais pelo repositório.

---

## 6. Redes no Linux & Seu 1º Script Bash
- `ip a` → mostra suas interfaces de rede e endereços IP.
- `ip r` → mostra a tabela de rotas e o gateway padrão.
- `ss -tulnp` → mostra **todas as portas TCP/UDP abertas** e qual processo abriu cada porta (ouro para Blue Team!).
- `ping -c 4 1.1.1.1` → testa conectividade enviando 4 pacotes ICMP.
- `curl -I https://example.com` → mostra os cabeçalhos HTTP de resposta de um servidor.
- `ssh usuario@192.168.56.10` → conecta remotamente com criptografia em outra máquina/VM.

**Exemplo de 1º Script Bash (`check_sistema.sh`):**
```bash
#!/usr/bin/env bash
echo "=== Diagnostico Rapido do Host ==="
echo "Usuario: $(whoami) | Host: $(hostname)"
echo "Data: $(date)"
echo "--- Portas Abertas ---"
ss -tuln
```
Para rodar: `chmod +x check_sistema.sh` e depois `./check_sistema.sh`.
