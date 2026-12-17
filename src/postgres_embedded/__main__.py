"""``python -m postgres_embedded``: start a server, print its URI, block.

Useful as a CI service step or a local demo::

    python -m postgres_embedded --print-uri
    python -m postgres_embedded /var/lib/app --database app --json

``--doctor`` checks the machine instead of starting a server; ``--shell``
opens psql on the server and cleans up when psql exits.

Without ``--print-uri`` the process stays in the foreground until SIGINT or
SIGTERM, then stops the server (and deletes the cluster if it created one).
"""

import argparse
import json
import os
import shlex
import signal
import subprocess
import sys
import threading
from pathlib import Path

import postgres_embedded
from postgres_embedded._commands import executable


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='python -m postgres_embedded',
        description='Start a PostgreSQL server and print its connection URI.')
    parser.add_argument('pgdata', nargs='?', default=None,
                        help='cluster directory (default: a temporary one, deleted on exit)')
    parser.add_argument('--config', action='append', default=[], metavar='KEY=VALUE',
                        help='PostgreSQL setting applied at start; repeatable')
    parser.add_argument('--cleanup-mode', default='auto',
                        choices=('auto', 'stop', 'delete', 'none'),
                        help='what to do with the cluster on exit (default: auto)')
    parser.add_argument('--database', default=None,
                        help='create this database if missing and print its URI')
    parser.add_argument('--json', action='store_true',
                        help='print one JSON object on stdout')
    parser.add_argument('--env', action='store_true',
                        help='print PG* exports for shell tools, then keep running')
    parser.add_argument('--extension', action='append', default=[], metavar='NAME',
                        help='enable this extension; repeatable')
    parser.add_argument('--port', type=int, default=None, metavar='PORT',
                        help='TCP port')
    parser.add_argument('--host', default=None, metavar='HOST',
                        help='listen on HOST instead of a Unix socket')
    parser.add_argument('--print-uri', action='store_true',
                        help='print the URI and exit instead of staying in the foreground')
    parser.add_argument('--ready-file', default=None, metavar='PATH',
                        help='write the connection URI here once the server is ready')
    parser.add_argument('--check', action='store_true',
                        help='exit with pg_isready\'s status (0 ready) after starting')
    parser.add_argument('--shell', action='store_true',
                        help='open the bundled psql on the server; exit with its status '
                             'when it quits (the cluster is then stopped or deleted as '
                             '--cleanup-mode says)')
    parser.add_argument('--doctor', action='store_true',
                        help='check that this machine can run the server, print a report '
                             'and exit (status 1 if a check fails)')
    parser.add_argument('--follow-log', action='store_true',
                        help='stream the server log to stderr while running in the foreground')
    return parser


def _follow_log(server, stop) -> None:
    """Copy new lines of the server log to stderr until ``stop`` is set."""
    position = 0
    while not stop.wait(0.5):
        try:
            text = server.log_path.read_text(errors='replace')
        except FileNotFoundError:
            continue
        if len(text) > position:
            sys.stderr.write(text[position:])
            sys.stderr.flush()
            position = len(text)


def _parse_config(items) -> dict:
    config = {}
    for item in items:
        key, sep, value = item.partition('=')
        if not sep or not key.strip():
            raise SystemExit(f'--config expects KEY=VALUE, got {item!r}')
        config[key.strip()] = value.strip()
    return config


def main(argv=None) -> int:
    args = _parser().parse_args(argv)
    if args.doctor:
        from postgres_embedded.doctor import doctor, exit_code, format_report
        results = doctor()
        print(json.dumps(results, indent=2) if args.json else format_report(results))
        return exit_code(results)
    cleanup_mode = None if args.cleanup_mode == 'none' else args.cleanup_mode

    with postgres_embedded.get_server(
        args.pgdata, cleanup_mode=cleanup_mode, config=_parse_config(args.config) or None,
        preload=args.extension or None, port=args.port, host=args.host,
    ) as server:
        database = args.database
        if database is not None:
            server.create_database(database, if_not_exists=True)
        if args.extension:
            server.create_extensions(args.extension, database=database)
        uri = server.get_uri(database=database)
        details = {
            'uri': uri,
            'pgdata': str(server.pgdata),
            'pid': server.get_pid(),
            'database': database or 'postgres',
            'version': server.psql('show server_version;', tuples_only=True).strip(),
        }

        if args.shell:
            # Ctrl-C belongs to psql (it cancels the running query), not to us.
            try:
                previous = signal.signal(signal.SIGINT, signal.SIG_IGN)
            except (ValueError, OSError):
                previous = None
            try:
                return subprocess.call([str(executable('psql')), uri])
            finally:
                if previous is not None:
                    signal.signal(signal.SIGINT, previous)

        if args.env:
            for key, value in server.env(database).items():
                print(f'export {key}={shlex.quote(value)}', flush=True)
        elif args.json:
            print(json.dumps(details), flush=True)
        else:
            print(uri, flush=True)
            print(f"pgdata={details['pgdata']} pid={details['pid']} "
                  f"version={details['version']}", file=sys.stderr, flush=True)

        if args.ready_file:
            Path(args.ready_file).write_text(uri + '\n')
        if args.check:
            status = subprocess.run(
                [str(executable('pg_isready'))], env={**os.environ, **server.env(database)},
                capture_output=True, text=True)
            print(status.stdout.strip() or status.stderr.strip(), file=sys.stderr)
            return status.returncode
        if args.print_uri:
            return 0

        stop = threading.Event()

        def _handle(signum, frame):
            stop.set()

        for sig in (signal.SIGINT, signal.SIGTERM):
            try:
                signal.signal(sig, _handle)
            except (ValueError, OSError):  # non-main thread, or unsupported on this platform
                pass

        follower = None
        if args.follow_log:
            follower = threading.Thread(target=_follow_log, args=(server, stop),
                                        daemon=True)
            follower.start()
        try:
            while not stop.wait(1):
                pass
        except KeyboardInterrupt:
            pass
        return 0


if __name__ == '__main__':
    sys.exit(main())
