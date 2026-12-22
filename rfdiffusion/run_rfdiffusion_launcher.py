'''
Convenience launcher for the RFdiffusion Singularity container.

ATTRIBUTION: This script only wraps the official RFdiffusion software for
Singularity/HPC use. Upstream: https://github.com/RosettaCommons/RFdiffusion
(Baker Lab / Institute for Protein Design). Please cite Watson et al., Nature
2023 (doi:10.1038/s41586-023-06415-8). See rfdiffusion/README.md for details.

This script handles the common case of running RFdiffusion inference,
allowing users to specify input PDBs, output directories, and other
common RFdiffusion parameters without directly invoking `singularity exec`.

Example:
  python run_rfdiffusion_launcher.py \
    --input_pdb /path/to/your/input.pdb \
    --output_prefix /path/to/your/output_dir/prefix \
    "inference.num_designs=5" \
    "contigmap.contigs=[100-100]"
'''

import os
import subprocess
import sys
from absl import app
from absl import flags
from spython.main import Client

# --- SIF Path Configuration ---
# Option 1: Set the SIF path directly in this script.
# _RFDIFFUSION_SIF_PATH = "/path/to/your/rfdiffusion_x86.sif"
# Option 2: Set via RFDIFFUSION_SIF env var, or fall back to ./rfdiffusion_x86.sif.
_SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
_DEFAULT_LOCAL_SIF = os.path.join(_SCRIPT_DIR, "rfdiffusion_x86.sif")
_RFDIFFUSION_SIF_PATH = os.environ.get("RFDIFFUSION_SIF") or (
    _DEFAULT_LOCAL_SIF if os.path.exists(_DEFAULT_LOCAL_SIF) else None
)

FLAGS = flags.FLAGS

# --- RFdiffusion Specific Flags (mirroring common run_inference.py arguments) ---
flags.DEFINE_string(
    "input_pdb",
    None,
    "Path to the input PDB file. (corresponds to inference.input_pdb)",
)
flags.DEFINE_string(
    "output_prefix",
    None,
    "Prefix for output files. (corresponds to inference.output_prefix)",
)
flags.DEFINE_string(
    "model_directory_path",
    None,
    "Path to the model weights directory if not using container\'s default. " 
    "(corresponds to inference.model_directory_path)",
)
flags.DEFINE_integer(
    "num_designs",
    1,
    "Number of designs to generate. (corresponds to inference.num_designs)",
)
flags.DEFINE_string(
    "schedule_directory_path",
    None,
    "Host path for RFdiffusion schedule directory. If provided, it will be "
    "bind-mounted to /app/RFdiffusion/schedules. If not, a 'schedules' "
    "subdirectory will be created in the output_prefix's parent directory "
    "and used.",
)

# --- Singularity Execution Flags ---
flags.DEFINE_string(
    "sif_path",
    _RFDIFFUSION_SIF_PATH,
    "Path to the RFdiffusion Singularity image SIF file. " 
    "If not set, tries RFDIFFUSION_SIF environment variable.",
)
flags.DEFINE_boolean(
    "use_gpu", True, "Enable NVIDIA runtime for GPU usage (default: True)."
)
flags.DEFINE_string(
    "gpu_devices",
    None,
    "Comma-separated list of GPU devices for NVIDIA_VISIBLE_DEVICES " 
    "(e.g., \'0,1\'). If None, uses all available GPUs.",
)
flags.DEFINE_list(
    "bind_mounts",
    [],
    "A list of paths to bind mount into the container, e.g., " 
    "/host/path:/container/path or just /host/path.",
)

# --- Handling Extra RFdiffusion Arguments ---
# All unknown flags will be passed directly to the RFdiffusion script.


def main(argv):
    if not FLAGS.sif_path:
        print(
            "ERROR: RFdiffusion SIF path not specified.\n"
            "Pull into rfdiffusion/ via:\n"
            "  apptainer pull rfdiffusion_x86.sif "
            "oras://ghcr.io/epigenomicscode/proteindesign-containers/rfdiffusion_x86:1.1.0\n"
            "Or set RFDIFFUSION_SIF / pass --sif_path."
        )
        sys.exit(1)

    if not os.path.exists(FLAGS.sif_path):
        print(f"ERROR: SIF file not found at {FLAGS.sif_path}")
        sys.exit(1)

    # Construct the RFdiffusion command
    rfdiffusion_cmd_parts = []

    if FLAGS.output_prefix:
        rfdiffusion_cmd_parts.append(f"inference.output_prefix={FLAGS.output_prefix}")
    else:
        print("ERROR: --output_prefix is required.")
        sys.exit(1)

    if FLAGS.input_pdb:
        rfdiffusion_cmd_parts.append(f"inference.input_pdb={FLAGS.input_pdb}")
    # input_pdb is not always required (e.g. unconditional generation)

    if FLAGS.model_directory_path:
        rfdiffusion_cmd_parts.append(f"inference.model_directory_path={FLAGS.model_directory_path}")
    
    if FLAGS.num_designs:
        rfdiffusion_cmd_parts.append(f"inference.num_designs={FLAGS.num_designs}")

    # Handle schedule directory path for RFdiffusion
    schedule_dir_container = "/app/RFdiffusion/schedules" # Fixed internal path

    if FLAGS.schedule_directory_path:
        # User provided a schedule directory path
        abs_schedule_dir_host = os.path.abspath(FLAGS.schedule_directory_path)
        os.makedirs(abs_schedule_dir_host, exist_ok=True)
        host_schedule_path_to_mount = abs_schedule_dir_host
    else:
        # Default: create 'schedules' subdir in output_prefix's parent directory
        if not FLAGS.output_prefix:
            print("ERROR: --output_prefix is required to auto-create a schedule directory.")
            sys.exit(1)
        output_parent_dir = os.path.dirname(os.path.abspath(FLAGS.output_prefix))
        default_schedule_dir_host = os.path.join(output_parent_dir, "schedules")
        os.makedirs(default_schedule_dir_host, exist_ok=True)
        host_schedule_path_to_mount = default_schedule_dir_host
    
    rfdiffusion_cmd_parts.append(f"inference.schedule_directory_path={schedule_dir_container}")

    # Add any unknown arguments (passthrough to run_inference.py)
    # These are arguments not explicitly defined by absl flags in this script
    # and will be passed as is to the underlying RFdiffusion script.
    # Example: 'contigmap.contigs=[100-100]' or 'potentials.guiding_potentials=[...]'
    passthrough_args = argv[1:] # argv[0] is the script name
    rfdiffusion_cmd_parts.extend(passthrough_args)

    # spython/Singularity options
    options = ["--cleanenv"] # Start with a clean environment
    if FLAGS.use_gpu:
        options.append("--nv")

    # Bind mounts - automatically bind input_pdb and output_prefix parent dirs
    # Also add any user-specified bind_mounts
    auto_mounts = set()
    if FLAGS.input_pdb:
        abs_input_pdb = os.path.abspath(FLAGS.input_pdb)
        auto_mounts.add(os.path.dirname(abs_input_pdb))
    
    if FLAGS.output_prefix:
        abs_output_prefix = os.path.abspath(FLAGS.output_prefix)
        # Mount the parent directory of the output prefix
        auto_mounts.add(os.path.dirname(abs_output_prefix))
    
    if FLAGS.model_directory_path: # If custom model path is given
        abs_model_dir = os.path.abspath(FLAGS.model_directory_path)
        auto_mounts.add(abs_model_dir)

    # Add the determined schedule host path to auto_mounts to ensure it's included
    # The actual binding with the specific container path is handled next.
    auto_mounts.add(host_schedule_path_to_mount)

    all_bind_paths = list(auto_mounts)
    if FLAGS.bind_mounts:
        all_bind_paths.extend(FLAGS.bind_mounts)
    
    if host_schedule_path_to_mount in all_bind_paths:
        all_bind_paths.remove(host_schedule_path_to_mount)
    all_bind_paths.append(f"{host_schedule_path_to_mount}:{schedule_dir_container}")
    
    # Ensure no empty strings in bind paths from potential misconfigurations
    all_bind_paths = [p for p in all_bind_paths if p and p != f":{schedule_dir_container}"] # Filter out malformed default
    all_bind_paths = list(set(all_bind_paths)) # Remove duplicates

    # Environment variables
    env_vars = {}
    if FLAGS.gpu_devices and FLAGS.use_gpu:
        env_vars["NVIDIA_VISIBLE_DEVICES"] = FLAGS.gpu_devices

    print(f"--- Running RFdiffusion in Singularity Container ({FLAGS.sif_path}) ---")
    print("Upstream: https://github.com/RosettaCommons/RFdiffusion  (cite Watson et al., Nature 2023)")
    print(f"Command: {' '.join(rfdiffusion_cmd_parts)}")
    print(f"Singularity options: {options}")
    print(f"Bind paths: {all_bind_paths}")
    print(f"Environment: {env_vars}")
    print("----------------------------------------------------------------------")

    try:
        # Execute the command within the Singularity container
        # The runscript in the .def file is: 
        # exec python3.9 scripts/run_inference.py "$@"
        # So, rfdiffusion_cmd_parts are passed as arguments to run_inference.py
        Client.execute(
            image=FLAGS.sif_path,
            command=rfdiffusion_cmd_parts, 
            options=options,
            bind=all_bind_paths,
            environ=env_vars,
            stream=True, # Stream output to console
            return_result=False # To avoid issues with large outputs
        )
        print("--- RFdiffusion execution complete ---")
    except subprocess.CalledProcessError as e:
        print(f"ERROR: RFdiffusion execution failed with error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        sys.exit(1)

if __name__ == "__main__":
    flags.mark_flag_as_required("output_prefix")
    # input_pdb is not always required for RFdiffusion, so not marked as required here.
    # Users can pass it via passthrough args or the specific flag.
    app.run(main) 