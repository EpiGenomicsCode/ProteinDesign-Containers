#!/usr/bin/env python3
"""Convenience launcher for the Foundry / RFdiffusion3 Singularity container.

---------------------------------------------------------------------------
ATTRIBUTION
---------------------------------------------------------------------------
This launcher only wraps the official Foundry software for Singularity/HPC
use. It does **not** reimplement RFdiffusion3, RF3, or MPNN.

Upstream project:
  https://github.com/RosettaCommons/foundry
  Institute for Protein Design, University of Washington / RosettaCommons

Official container image (slim tag used by ``rfd3_x86.def``):
  https://hub.docker.com/r/rosettacommons/foundry

If you use this container in research, please cite the Foundry / RFD3 authors,
especially Butcher et al., bioRxiv 2025 (doi:10.1101/2025.09.18.676967).
See ``rfd3/README.md`` for full BibTeX (RFD3, RF3/AtomWorks, ProteinMPNN).
---------------------------------------------------------------------------

Mirrors the style of ``rfdiffusion/run_rfdiffusion_launcher.py`` and the
``boltzgen/run_boltzgen.sh`` bind-mount pattern: resolves the SIF, mounts
``./models`` → ``/models``, loads host ``foundry.env`` defaults via ``--env``,
sets cache/env vars, and forwards any Foundry CLI (rfd3, rf3, rfd3na, mpnn, foundry, …).

Examples
--------
  python run_foundry_launcher.py \\
      --out_dir ./out --inputs ./design.json --ckpt_path rfd3

  python run_foundry_launcher.py --tool rf3 -- \\
      fold inputs=./struct.cif out_dir=./rf3_out ckpt_path=rf3

  python run_foundry_launcher.py --tool foundry -- list-installed
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import List, Optional, Sequence, Set

from absl import app
from absl import flags

# ---------------------------------------------------------------------------
# Default paths (override via flags or env vars)
# ---------------------------------------------------------------------------
_SCRIPT_DIR = Path(__file__).resolve().parent
_DEFAULT_SIF = Path(
    os.environ.get("RFD3_SIF")
    or os.environ.get("FOUNDRY_SIF")
    or (_SCRIPT_DIR / "rfd3_x86.sif")
)
_DEFAULT_MODEL_DIR = Path(
    os.environ.get("RFD3_MODEL_DIR")
    or os.environ.get("FOUNDRY_MODEL_DIR")
    or (_SCRIPT_DIR / "models")
)
_DEFAULT_FOUNDRY_ENV = Path(
    os.environ.get("RFD3_FOUNDRY_ENV")
    or os.environ.get("FOUNDRY_ENV_FILE")
    or (_SCRIPT_DIR / "foundry.env")
)

# Hard-code absolute paths here if you prefer (takes precedence when set):
# _DEFAULT_SIF = Path("/path/to/rfd3_x86.sif")
# _DEFAULT_MODEL_DIR = Path("/path/to/rfd3/models")

_KNOWN_TOOLS = ("rfd3", "rf3", "rfd3na", "mpnn", "foundry", "bash", "python")
_CONTAINER_MODELS = "/models"

FLAGS = flags.FLAGS

flags.DEFINE_string(
    "sif_path",
    str(_DEFAULT_SIF),
    "Path to the Foundry / RFD3 Singularity SIF. "
    "Env fallbacks: RFD3_SIF, FOUNDRY_SIF.",
)
flags.DEFINE_string(
    "model_directory_path",
    str(_DEFAULT_MODEL_DIR),
    "Host directory with Foundry checkpoints (bind-mounted to /models). "
    "Env fallbacks: RFD3_MODEL_DIR, FOUNDRY_MODEL_DIR.",
)
flags.DEFINE_string(
    "foundry_env",
    str(_DEFAULT_FOUNDRY_ENV),
    "Optional host env file whose KEY=VALUE entries are forwarded via --env "
    "(never bind-mounted to /app/foundry/.env so read-only SIFs stay .env-free).",
)
flags.DEFINE_enum(
    "tool",
    "rfd3",
    list(_KNOWN_TOOLS),
    "Which Foundry CLI to invoke. Remaining args are passed through. "
    "Use --tool bash/python for a raw shell/python inside the container.",
)
flags.DEFINE_string(
    "out_dir",
    None,
    "Output directory (injected as out_dir=… for rfd3/rf3/rfd3na).",
)
flags.DEFINE_string(
    "inputs",
    None,
    "Input JSON/YAML/CIF path (injected as inputs=… for rfd3/rf3/rfd3na).",
)
flags.DEFINE_string(
    "ckpt_path",
    None,
    "Checkpoint alias or path (injected as ckpt_path=… for rfd3/rf3/rfd3na). "
    "Aliases like 'rfd3' resolve under /models via FOUNDRY_CHECKPOINT_DIRS.",
)
flags.DEFINE_boolean(
    "use_gpu",
    True,
    "Pass --nv to Singularity / Apptainer (default: True).",
)
flags.DEFINE_string(
    "gpu_devices",
    None,
    "Comma-separated GPU ids for NVIDIA_VISIBLE_DEVICES (e.g. '0' or '0,1').",
)
flags.DEFINE_list(
    "bind_mounts",
    [],
    "Extra bind mounts (host or host:container). Repeatable via comma-list.",
)
flags.DEFINE_boolean(
    "writable_tmpfs",
    False,
    "Add --writable-tmpfs (only needed for legacy SIFs that still contain /app/foundry/.env).",
)
flags.DEFINE_boolean(
    "dry_run",
    False,
    "Print the singularity command and exit without running.",
)


def _abspath(path: Optional[str]) -> Optional[Path]:
    if not path:
        return None
    return Path(path).expanduser().resolve()


def _ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def _load_env_file(path: Optional[Path]) -> dict[str, str]:
    """Parse simple KEY=VALUE lines from foundry.env without touching container .env."""
    parsed: dict[str, str] = {}
    if not path or not path.is_file():
        return parsed
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        if line.startswith("export "):
            line = line[len("export "):].strip()
        key, _, val = line.partition("=")
        key = key.strip()
        val = val.strip().strip("'\"")
        if key:
            parsed[key] = val
    return parsed


def _collect_auto_binds(
    model_dir: Path,
    out_dir: Optional[Path],
    inputs: Optional[Path],
    extra: Sequence[str],
    passthrough: Sequence[str],
) -> List[str]:
    """Build singularity -B specs. Always mount models + CWD (never /app/foundry/.env)."""
    binds: List[str] = []
    seen: Set[str] = set()

    def add(spec: str) -> None:
        if spec and spec not in seen:
            seen.add(spec)
            binds.append(spec)

    cwd = Path.cwd().resolve()
    add(f"{cwd}:{cwd}")
    add(f"{model_dir}:{_CONTAINER_MODELS}")

    if out_dir is not None:
        _ensure_dir(out_dir)
        add(f"{out_dir.parent}:{out_dir.parent}")

    if inputs is not None and inputs.exists():
        add(f"{inputs.parent}:{inputs.parent}")

    # Heuristic: also mount parent dirs referenced in key=value passthrough args
    for arg in passthrough:
        if "=" not in arg:
            continue
        key, _, val = arg.partition("=")
        key = key.strip()
        val = val.strip().strip("'\"")
        if key in {"inputs", "out_dir", "ckpt_path", "structure_path", "out_directory"}:
            p = Path(val)
            if not p.is_absolute():
                p = (cwd / p).resolve()
            else:
                p = p.resolve()
            if p.exists():
                target = p if p.is_dir() else p.parent
                add(f"{target}:{target}")
            elif key in {"out_dir", "out_directory"}:
                _ensure_dir(p)
                add(f"{p.parent}:{p.parent}")

    for spec in extra:
        add(spec)

    return binds


def _build_command(
    tool: str,
    out_dir: Optional[Path],
    inputs: Optional[Path],
    ckpt_path: Optional[str],
    passthrough: Sequence[str],
) -> List[str]:
    """Assemble the argv executed inside the container."""
    if tool in {"bash", "python"}:
        return [tool, *passthrough]

    cmd: List[str] = [tool]

    # rf3 requires a subcommand (fold / predict)
    if tool == "rf3":
        needs_fold = True
        if passthrough and passthrough[0] in {"fold", "predict"}:
            needs_fold = False
        if needs_fold:
            cmd.append("fold")

    hydra_tools = {"rfd3", "rf3", "rfd3na"}
    if tool in hydra_tools:
        if out_dir is not None:
            cmd.append(f"out_dir={out_dir}")
        if inputs is not None:
            cmd.append(f"inputs={inputs}")
        if ckpt_path is not None:
            # Map bare alias → /models file when user passes a host path under models/
            ckpt = ckpt_path
            host_ckpt = Path(ckpt_path)
            if host_ckpt.is_file():
                # If the file lives in the mounted models dir, rewrite to container path
                try:
                    rel = host_ckpt.resolve().relative_to(
                        Path(FLAGS.model_directory_path).resolve()
                    )
                    ckpt = f"{_CONTAINER_MODELS}/{rel.as_posix()}"
                except ValueError:
                    ckpt = str(host_ckpt.resolve())
            cmd.append(f"ckpt_path={ckpt}")

    cmd.extend(passthrough)
    return cmd


def _singularity_bin() -> str:
    for name in ("apptainer", "singularity"):
        path = shutil.which(name)
        if path:
            return path
    raise RuntimeError("Neither apptainer nor singularity found on PATH")


def _run_singularity(
    sif: Path,
    command: Sequence[str],
    binds: Sequence[str],
    foundry_env: Optional[Path],
    use_gpu: bool,
    gpu_devices: Optional[str],
    writable_tmpfs: bool,
    dry_run: bool,
) -> int:
    bin_path = _singularity_bin()
    argv: List[str] = [
        bin_path,
        "exec",
        "--cleanenv",
        "--no-home",
        "--home",
        "/tmp",
    ]
    if use_gpu:
        argv.append("--nv")
    if writable_tmpfs:
        argv.append("--writable-tmpfs")

    cwd = str(Path.cwd().resolve())
    argv.extend(["--pwd", cwd])

    for spec in binds:
        argv.extend(["-B", spec])

    file_env = _load_env_file(foundry_env)
    env_pairs = {
        **file_env,
        "FOUNDRY_CHECKPOINT_DIRS": os.environ.get(
            "FOUNDRY_CHECKPOINT_DIRS",
            file_env.get("FOUNDRY_CHECKPOINT_DIRS", _CONTAINER_MODELS),
        ),
        "XDG_CACHE_HOME": "/tmp/.cache",
        "TRITON_CACHE_DIR": "/tmp/.triton",
        "NUMBA_CACHE_DIR": "/tmp/numba_cache",
        "MPLCONFIGDIR": "/tmp/matplotlib",
        "TMPDIR": "/tmp",
        # Official slim image has no C compiler; cuEquivariance/Triton JIT needs one.
        # Foundry honors DISABLE_CUEQUIVARIANCE (see foundry/__init__.py).
        "DISABLE_CUEQUIVARIANCE": os.environ.get(
            "DISABLE_CUEQUIVARIANCE",
            file_env.get("DISABLE_CUEQUIVARIANCE", "1"),
        ),
    }
    # Power users re-enabling cueq: forward host compiler hints under --cleanenv.
    for key in ("CC", "CXX", "CFLAGS", "CXXFLAGS"):
        if os.environ.get(key):
            env_pairs[key] = os.environ[key]
    if use_gpu and gpu_devices:
        env_pairs["NVIDIA_VISIBLE_DEVICES"] = gpu_devices

    for key, val in env_pairs.items():
        argv.extend(["--env", f"{key}={val}"])

    argv.append(str(sif))
    argv.extend(command)

    print("--- Foundry / RFD3 Singularity launcher ---")
    print("Upstream: https://github.com/RosettaCommons/foundry  (cite Butcher et al. 2025)")
    print(f"SIF:      {sif}")
    print(f"Command:  {' '.join(command)}")
    print(f"Binds:    {binds}")
    print(f"Env:      {env_pairs}")
    print(f"Full argv:{' '.join(argv)}")
    print("------------------------------------------")

    if dry_run:
        return 0

    # Use subprocess (reliable; matches run_rfd3.sh). spython is optional.
    proc = subprocess.run(argv, check=False)
    return int(proc.returncode)


def main(argv: Sequence[str]) -> None:
    sif = _abspath(FLAGS.sif_path)
    model_dir = _abspath(FLAGS.model_directory_path)
    foundry_env = _abspath(FLAGS.foundry_env)
    out_dir = _abspath(FLAGS.out_dir)
    inputs = _abspath(FLAGS.inputs)

    if sif is None or not sif.exists():
        print(
            f"ERROR: SIF not found: {FLAGS.sif_path}\n"
            "Pull from GHCR: apptainer pull rfd3_x86.sif "
            "oras://ghcr.io/epigenomicscode/proteindesign-containers/rfd3_x86:slim\n"
            "Or set --sif_path / RFD3_SIF / FOUNDRY_SIF, or build from rfd3_x86.def.",
            file=sys.stderr,
        )
        sys.exit(1)

    assert model_dir is not None
    _ensure_dir(model_dir)
    if not any(model_dir.iterdir()):
        print(
            f"WARNING: model directory is empty: {model_dir}\n"
            "Run ./download_models.sh (or --tool foundry -- install rfd3 "
            "--checkpoint-dir /models) before inference.",
            file=sys.stderr,
        )

    # absl puts unrecognized args in argv[1:]
    passthrough = list(argv[1:])

    # Allow: python run_foundry_launcher.py foundry list-installed
    #    or: python run_foundry_launcher.py rf3 fold inputs=...
    tool = FLAGS.tool
    if passthrough and passthrough[0] in _KNOWN_TOOLS:
        tool = passthrough.pop(0)

    command = _build_command(tool, out_dir, inputs, FLAGS.ckpt_path, passthrough)
    binds = _collect_auto_binds(
        model_dir=model_dir,
        out_dir=out_dir,
        inputs=inputs,
        extra=FLAGS.bind_mounts or [],
        passthrough=passthrough,
    )

    rc = _run_singularity(
        sif=sif,
        command=command,
        binds=binds,
        foundry_env=foundry_env,
        use_gpu=FLAGS.use_gpu,
        gpu_devices=FLAGS.gpu_devices,
        writable_tmpfs=FLAGS.writable_tmpfs,
        dry_run=FLAGS.dry_run,
    )
    if rc != 0:
        sys.exit(rc)
    print("--- Foundry execution complete ---")


if __name__ == "__main__":
    app.run(main)
