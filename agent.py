#!/usr/bin/env python3
import argparse
from core.cli import CLISession

def main():
    parser = argparse.ArgumentParser(
        description="Smart AI Project Agent CLI",
        epilog="Example: python agent.py --agent project-manager"
    )
    parser.add_argument(
        "--agent",
        type=str,
        required=True,
        metavar="AGENTNAME",
        help="Name of the agent to activate (e.g. project-manager)"
    )
    args = parser.parse_args()
    session = CLISession(agent_name=args.agent)
    session.start()

if __name__ == "__main__":
    main()