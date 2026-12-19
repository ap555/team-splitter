"""Release version and Git provenance for split logs."""

import json
import subprocess
from importlib.metadata import PackageNotFoundError, distribution, version
from pathlib import Path

from setuptools_scm import get_version
from setuptools_scm.version import ScmVersion

PROJECT_ROOT = Path(__file__).resolve().parents[2]
REPOSITORY_ROOT = PROJECT_ROOT.parent.parent


def _commit_count_version(scm_version: ScmVersion) -> str:
    tag = str(scm_version.tag)
    # setuptools-scm uses 0.0.0 as the baseline when no release tag is reachable.
    if tag == '0.0.0':
        tag = '0.0'
    return f'{tag}.{scm_version.distance}'


def _git_local_version(scm_version: ScmVersion) -> str:
    if scm_version.node:
        return f'+g{scm_version.node.removeprefix("g")[:7]}'
    return ''


def _checkout_version(root: Path) -> str:
    return get_version(
        root=root,
        version_scheme=_commit_count_version,
        local_scheme=_git_local_version,
        fallback_version='0.0.0',
    )


def _package_version() -> str:
    if (REPOSITORY_ROOT / '.git').exists():
        return _checkout_version(REPOSITORY_ROOT)
    try:
        return version('team-splitter')
    except PackageNotFoundError:
        return _checkout_version(PROJECT_ROOT)


__version__ = _package_version()


def git_revision() -> str:
    """Read the installed VCS revision or the revision of a source checkout."""
    try:
        direct_url = distribution('team-splitter').read_text('direct_url.json')
        if direct_url:
            revision = json.loads(direct_url).get('vcs_info', {}).get('commit_id')
            if isinstance(revision, str) and revision:
                return revision
    except (PackageNotFoundError, ValueError):
        pass

    if (REPOSITORY_ROOT / '.git').exists():
        try:
            result = subprocess.run(
                ['git', 'rev-parse', 'HEAD'], cwd=REPOSITORY_ROOT, check=True,
                capture_output=True, text=True, timeout=2,
            )
            return result.stdout.strip()
        except (OSError, subprocess.SubprocessError):
            pass
    return 'unknown'
