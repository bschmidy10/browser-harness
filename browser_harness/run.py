import sys

from . import admin as _admin
from . import helpers as _helpers
from . import memory as _memory
from .admin import (
    _version,
    ensure_daemon,
    list_cloud_profiles,
    list_local_profiles,
    print_update_banner,
    restart_daemon,
    run_accept_memory,
    run_doctor,
    run_memory_doctor,
    run_memory_drafts,
    run_memory_outcome,
    run_preferences,
    run_recall,
    run_reject_memory,
    run_reflect_memory,
    run_set_preference,
    run_setup,
    run_show_memory_draft,
    run_skills,
    run_update,
    run_verify_memory,
    start_remote_daemon,
    stop_remote_daemon,
    sync_local_profile,
)
from .helpers import *

sys.modules.setdefault("admin", _admin)
sys.modules.setdefault("helpers", _helpers)
sys.modules.setdefault("memory", _memory)

HELP = """Browser Harness

Read browser_harness/SKILL.md in a repo checkout for the default workflow and examples.

Typical usage:
  browser-harness <<'PY'
  ensure_real_tab()
  print(page_info())
  PY

Helpers are pre-imported. The daemon auto-starts and connects to the running browser.

Commands:
  browser-harness --version        print the installed version
  browser-harness --doctor         diagnose install, daemon, and browser state
  browser-harness --doctor-memory  check domain-skill recall hygiene
  browser-harness --recall QUERY   show ranked memory matches
  browser-harness --memory-drafts  list pending memory drafts
  browser-harness --show-memory-draft ID
  browser-harness --accept-memory ID
  browser-harness --reject-memory ID
  browser-harness --verify-memory [site|all] [--write]
  browser-harness --skills [--write] show or refresh the domain-skill index
  browser-harness --reflect-memory
  browser-harness --memory-outcome PATH OUTCOME [QUERY] [NOTES]
  browser-harness --preferences
  browser-harness --set-preference KEY VALUE
  browser-harness --setup          interactively attach to your running browser
  browser-harness --update [-y]    pull the latest version (agents: pass -y)
"""


def main():
    args = sys.argv[1:]
    if args and args[0] in {"-h", "--help"}:
        print(HELP)
        return
    if args and args[0] == "--version":
        print(_version() or "unknown")
        return
    if args and args[0] == "--doctor":
        sys.exit(run_doctor())
    if args and args[0] == "--doctor-memory":
        sys.exit(run_memory_doctor())
    if args and args[0] == "--recall":
        if len(args) < 2:
            sys.exit("--recall requires a query")
        sys.exit(run_recall(" ".join(args[1:])))
    if args and args[0] == "--memory-drafts":
        sys.exit(run_memory_drafts())
    if args and args[0] == "--show-memory-draft":
        if len(args) < 2:
            sys.exit("--show-memory-draft requires an id or path")
        sys.exit(run_show_memory_draft(args[1]))
    if args and args[0] == "--accept-memory":
        if len(args) < 2:
            sys.exit("--accept-memory requires an id or path")
        sys.exit(run_accept_memory(args[1]))
    if args and args[0] == "--reject-memory":
        if len(args) < 2:
            sys.exit("--reject-memory requires an id or path")
        sys.exit(run_reject_memory(args[1]))
    if args and args[0] == "--verify-memory":
        site = "all"
        write = False
        for arg in args[1:]:
            if arg == "--write":
                write = True
            else:
                site = arg
        sys.exit(run_verify_memory(site, write=write))
    if args and args[0] == "--skills":
        write = any(a == "--write" for a in args[1:])
        sys.exit(run_skills(write=write))
    if args and args[0] == "--reflect-memory":
        sys.exit(run_reflect_memory())
    if args and args[0] == "--memory-outcome":
        if len(args) < 3:
            sys.exit("--memory-outcome requires PATH OUTCOME [QUERY] [NOTES]")
        query = args[3] if len(args) > 3 else ""
        notes = " ".join(args[4:]) if len(args) > 4 else ""
        sys.exit(run_memory_outcome(args[1], args[2], query=query, notes=notes))
    if args and args[0] == "--preferences":
        sys.exit(run_preferences())
    if args and args[0] == "--set-preference":
        if len(args) < 3:
            sys.exit("--set-preference requires KEY VALUE")
        sys.exit(run_set_preference(args[1], " ".join(args[2:])))
    if args and args[0] == "--setup":
        sys.exit(run_setup())
    if args and args[0] == "--update":
        yes = any(a in {"-y", "--yes"} for a in args[1:])
        sys.exit(run_update(yes=yes))
    if sys.stdin.isatty():
        sys.exit(
            "browser-harness reads Python from stdin. Use:\n"
            "  browser-harness <<'PY'\n"
            "  print(page_info())\n"
            "  PY"
        )
    print_update_banner()
    ensure_daemon()
    exec(sys.stdin.read(), globals())


if __name__ == "__main__":
    main()
