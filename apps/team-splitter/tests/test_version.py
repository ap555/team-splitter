from pathlib import Path
import subprocess

from team_splitter.version import _checkout_version


def test_version_counts_commits_and_resets_at_tag(tmp_path: Path) -> None:
    def git(*args: str) -> str:
        return subprocess.run(
            ['git', '-c', 'user.name=TeamSplitter', '-c', 'user.email=test@example.com', *args],
            cwd=tmp_path, check=True, capture_output=True, text=True,
        ).stdout.strip()

    def assert_version(public_version: str) -> None:
        assert _checkout_version(tmp_path) == f'{public_version}+g{git("rev-parse", "HEAD")[:7]}'

    git('init')
    git('commit', '--allow-empty', '-m', 'Initial commit')
    assert_version('0.0.1')

    git('tag', '1.1')
    assert_version('1.1.0')

    git('commit', '--allow-empty', '-m', 'First change')
    assert_version('1.1.1')
    git('commit', '--allow-empty', '-m', 'Second change')
    assert_version('1.1.2')

    git('tag', '1.2')
    assert_version('1.2.0')
