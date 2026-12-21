"""
De Boas — Agendador Automático da Meia-Noite (00:00)
====================================================
Executa o pipeline DuckDB -> SQLite automaticamente toda meia-noite (00:00),
avaliando o número de documentos ativos e expirando notícias fora da janela
(30 dias para altíssimo impacto, 14 dias para demais notícias).

Uso:
  python pipeline/midnight_scheduler.py            # Roda continuamente aguardando 00:00
  python pipeline/midnight_scheduler.py --run-now  # Executa imediatamente e depois aguarda 00:00
"""

from __future__ import annotations

import argparse
import time
from datetime import datetime, timedelta

from db_pipeline import run_pipeline


def seconds_until_next_hour(now: datetime | None = None) -> float:
    now = now or datetime.now()
    next_hour = (now + timedelta(hours=1)).replace(minute=0, second=5, microsecond=0)
    return max((next_hour - now).total_seconds(), 1.0)


def main() -> None:
    parser = argparse.ArgumentParser(description="Agendador da meia-noite do jornal De Boas.")
    parser.add_argument(
        "--run-now",
        action="store_true",
        help="Executa uma atualização imediatamente antes de aguardar a próxima meia-noite.",
    )
    args = parser.parse_args()

    if args.run_now:
        run_pipeline()

    print("[Jornal De Boas Scheduler] Iniciado. Buscando novas boas notícias automaticamente a cada hora.")
    while True:
        wait_secs = seconds_until_next_hour()
        next_run = datetime.now() + timedelta(seconds=wait_secs)
        print(f"[Jornal De Boas Scheduler] Próxima busca automática em {next_run.strftime('%Y-%m-%d %H:%M:%S')}...")
        time.sleep(wait_secs)
        try:
            run_pipeline()
        except Exception as exc:
            print(f"[Jornal De Boas Scheduler] Erro durante atualização horária: {exc}")


if __name__ == "__main__":
    main()
