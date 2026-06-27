#!/usr/bin/env python
"""Utilitário de linha de comando do Django.

Como `manage.py` vive em `src/`, o Python coloca `src/` no início do sys.path ao
executá-lo — por isso `config` e `apps` são importáveis sem hacks de PYTHONPATH.
"""
import os
import sys


def main():
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.local")
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Não foi possível importar o Django. Ele está instalado e o venv ativo? "
            "Dica: rode via `uv run python src/manage.py ...`."
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
