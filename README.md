# Pokémon TCG Scraper

## Descrição do Projeto
O **Pokémon TCG Scraper** é uma ferramenta de automação desenvolvida em Python para extrair dados do metagame de Pokémon TCG diretamente do site [Limitless TCG](https://limitlesstcg.com/) e calcular o custo de montagem do deck.

O script utiliza o Selenium WebDriver para navegar de forma autônoma e realizar duas etapas principais:
1. Identifica o arquétipo de deck mais popular no momento (com base no ranking de vitórias da Limitless) e extrai a lista detalhada das cartas "Core" (cartas base essenciais para o deck), incluindo quantidades e nomes.
2. Busca a cotação de cada uma dessas cartas na [Liga Pokémon](https://www.ligapokemon.com.br/), selecionando sempre a cotação nacional de menor valor para criar um valor estimado total para a montagem física do deck.
## Dependências Necessárias
Para rodar este projeto localmente, você precisa ter instalado em sua máquina:
- **Python** (versão 3.12 ou superior)
- **Navegador Google Chrome** (utilizado pela automação web)
- **uv** (gerenciador de dependências e ambientes virtuais em Python)

*As principais dependências de código do projeto são a biblioteca `selenium` e o `undetected-chromedriver` (junto com o `setuptools`), devidamente mapeadas no arquivo `pyproject.toml`. O uso do `undetected-chromedriver` é essencial para evitar bloqueios de segurança (como CAPTCHA do Cloudflare).*

## Instruções de Configuração

### 1. Clonar o repositório
Clone o repositório e acesse a pasta raiz do projeto no seu terminal:
```bash
git clone https://github.com/Alexseyf/pokemon-tcg-scraper.git
cd pokemon-tcg-scraper
```

### 2. Instalar o `uv` (caso não tenha)
O projeto usa a ferramenta `uv` para gestão. Se ainda não possui o `uv` instalado, instale-o conforme seu sistema:

**Linux / macOS:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Windows:**
```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 3. Sincronizar e Instalar as Dependências
Com o `uv` instalado, execute o comando abaixo para criar isoladamente o ambiente virtual (`.venv`) e instalar a versão correta do Selenium de acordo com as especificações do projeto (via `pyproject.toml` e `uv.lock`):
```bash
uv sync
```

### 4. Executar o Projeto
Para iniciar o bot e verificar as cartas do deck atual número 1 do ranking sendo coletadas, execute o script do scraper através do `uv`:
```bash
uv run src/scraper.py
```

## Informações Adicionais
- **Velocidade de Execução**: O código atual está otimizado com a estratégia de carregamento `eager` no Selenium. Isso significa que ele ignora imagens pesadas e estilos das páginas acessadas, lendo somente o HTML, o que faz a raspagem de dados ser consideravelmente mais rápida.
- **Bypass de CAPTCHA / Cloudflare**: O projeto utiliza a biblioteca `undetected-chromedriver` para instanciar o navegador. Isso disfarça a automação e evita que o processo trave em páginas de verificação "anti-bot" implementadas recentemente pelos portais acessados (como a Liga Pokémon).
- **Bloqueios (Rate Limit)**: Caso você execute o script centenas de vezes em um curto período, o site Limitless TCG pode temporariamente bloquear seu acesso. Caso note que os links estão falhando, você pode reativar pequenos _delays_ (`time.sleep`) presentes, mas comentados, no código `src/scraper.py`.
