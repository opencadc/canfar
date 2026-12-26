# Upstream Provenance

`canfar` installs its storage dependencies from PyPI. Both distributions come from [opencadc/fsspec-tools](<https://github.com/opencadc/fsspec-tools>). Update this record when their requirements or sources change.

## Current requirements

| Distribution | Required minimum | Locked version | Source |
| --- | --- | --- | --- |
| `vosfs` | `0.12.0` | `0.12.0` | [PyPI](<https://pypi.org/project/vosfs/>) |
| `fss-cli` | `0.11.1` | `0.11.1` | [PyPI](<https://pypi.org/project/fss-cli/>) |

Verified against `pyproject.toml`, `uv.lock`, and the installed package metadata on December 22, 2026.

`fss-cli` is the renamed `fsspec-cli` distribution. Import it as `fss_cli`, and route the `fss_cli` logger. There is no compatibility alias. Registry requirements replaced the former Git pin in CANFAR v1.5.1.

CANFAR imports `httpx2` and requires Authlib 1.8.0 or later, whose existing `authlib.integrations.httpx_client` integration uses `httpx2`. `vosfs` 0.12.0 still declares and uses `httpx`, so the original package remains a transitive dependency in `uv.lock`.

## Why this matters

- `pyproject.toml` declares minimum versions. A new installation can resolve newer compatible releases.
- `uv.lock` records registry versions and artifact hashes. Use the lockfile to reproduce development installs, and review the upstream changes when you update it.
- `vosfs` v0.8.0 added HTTP `Range` requests. The `vault` byte endpoint honours them, and Cavern behind `arc` does not. Behaviour therefore differs per Storage Identifier. See [Remote Files in Python](<https://www.opencadc.org/canfar/edge/client/data/index.md>).

## History

- `v0.6.0` with `fsspec-cli-v0.5.0`: first integration, audited at upstream pull request 294, commit `9e5314db4706894d31d54d245392f43b9556cfbb`.
- `v0.7.0` with `fsspec-cli-v0.6.0`: Typer-owned commands, a breaking upstream change to command parsing.
- `v0.8.0` with `fsspec-cli-v0.7.0`: HTTP `Range` requests in `vosfs`, for services that answer them.
- `v0.9.0` with `fsspec-cli-v0.8.0`: upstream simplification of both packages.
- `v0.10.0` with `fsspec-cli-v0.9.0`: verified resumption of recursive copies, and restored shell listings. A recursive copy skips a destination file only after it matches content checksums or compares staged bytes. Size alone is not enough. See [Data Commands](<https://www.opencadc.org/canfar/edge/cli/data/index.md>).
- `v0.11.0` with `fsspec-cli-v0.10.0`: transfer logging per file, and fewer requests for tree and bulk operations. See [Logging](<https://www.opencadc.org/canfar/edge/cli/logging/index.md>).
- `d6e2a44e3433bcff2e8f61437f10f2ce9f902a72`: both packages come from `shinybrar/vostools`. The distribution of the command library is `fss-cli`, and its import and logger are `fss_cli`. This was the former Git source.
- CANFAR v1.5.1: switched to PyPI requirements for `vosfs>=0.12.0` and `fss-cli>=0.11.1` from `opencadc/fsspec-tools`.
