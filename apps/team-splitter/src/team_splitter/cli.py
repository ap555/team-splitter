import argparse
import logging

from .logging_config import initialize_logging
from .roster import load_players
from .team_splitter import TeamSplitter


log = logging.getLogger('file')


class SplitArgumentParser(argparse.ArgumentParser):
    def error(self, message: str) -> None:
        log.error('%s', message)
        super().error(message)


def test_me(text: str, key: int) -> str:
    data = text.encode('utf-8')
    enc = [b ^ key for b in data]
    cpp = ', '.join(f'0x{b:02X}' for b in enc)
    return f'{{ {cpp} }}  // len = {len(enc)}'

def main() -> None:
    initialize_logging()

    parser = SplitArgumentParser(description='Split players into 2 or 4 teams')
    parser.add_argument('-r', '--roster', required=True, help='The roster of all players with skill.')
    parser.add_argument('-p', '--players', required=True, help='Text file with player names for todays game.')
    parser.add_argument('-o', '--output', default='final_teams.txt', help='Output file for finalized lists.')
    args = parser.parse_args()

    roster = load_players(args.roster)
    splitter = TeamSplitter(roster)
    splitter.split_and_save(args.players, args.output)
