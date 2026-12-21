# De Boas — O Jornal que Ilumina o Lado Bom das Coisas

Portal editorial 4K, futurista e sereno dedicado exclusivamente a **boas notícias reais e verificadas** (curas, avanços médicos, ciência, clima e energia limpa), organizado por **Brasil e continentes** na primeira página.

## Arquitetura

- **`index.html`**: Interface completa pronta para 4K (suporta tema claro **Aurora Serena** e noturno **Cosmos 4K**), com flashes luminosos suaves, contador regressivo para a atualização das `00:00`, filtros por continente/categoria, busca instantânea e modal de leitura serena. Funciona offline abrindo direto no navegador e também carrega `data/news.json` quando servido por HTTP.
- **`pipeline/db_pipeline.py`**:
  - Armazena notícias verificadas em **SQLite** (`data/de_boas.sqlite`) com filtro editorial positivo automático.
  - Utiliza **DuckDB** (`ATTACH ... TYPE SQLITE`) para ler diretamente do SQLite, expirar notícias antigas (**30 dias** para altíssimo impacto e **14 dias** para demais boas notícias), avaliar o número de documentos ativos, exportar `data/news.json` e sincronizar o snapshot embutido no `index.html`.
- **`pipeline/midnight_scheduler.py`**: Agendador automático que executa a atualização todos os dias à **meia-noite (00:00)**.

## Como usar

1. **Abrir o site imediatamente**: clique duas vezes em `index.html` ou rode um servidor local:
   ```powershell
   python -m http.server 8080
   ```
2. **Rodar o pipeline DuckDB → SQLite manualmente**:
   ```powershell
   python pipeline/db_pipeline.py
   ```
3. **Ativar a atualização automática diária às 00:00**:
   ```powershell
   python pipeline/midnight_scheduler.py --run-now
   ```
   Ou agende `python pipeline/db_pipeline.py` no **Agendador de Tarefas do Windows** (Task Scheduler) para rodar diariamente às `00:00`.
