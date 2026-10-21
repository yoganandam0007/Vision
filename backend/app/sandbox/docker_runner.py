import shutil
import subprocess
import time
from pathlib import Path
from typing import Tuple, Optional
from pydantic import BaseModel

class SandboxResult(BaseModel):
    passed: bool
    exit_code: int
    stdout: str
    stderr: str
    duration_ms: int
    collected_count: int = 0
    failed_count: int = 0
    infra_error: bool = False
    error_message: Optional[str] = None

class DockerSandboxRunner:
    @staticmethod
    def is_docker_available() -> Tuple[bool, str]:
        """Checks if Docker CLI is installed and the Docker daemon is responding."""
        docker_cmd = shutil.which("docker")
        if not docker_cmd:
            return False, "Docker CLI is not installed or not in PATH. Please install Docker Desktop with WSL 2."
        
        try:
            res = subprocess.run(
                ["docker", "info"],
                capture_output=True,
                text=True,
                timeout=4,
                check=False
            )
            if res.returncode == 0:
                return True, "Docker daemon is running and operational."
            return False, f"Docker daemon is not running: {res.stderr.strip() or res.stdout.strip()}"
        except subprocess.TimeoutExpired:
            return False, "Docker daemon ping timed out."
        except Exception as e:
            return False, f"Docker check failed: {str(e)}"

    @classmethod
    def run_tests_in_sandbox(
        cls,
        workspace_dir: Path,
        test_command: str = "pytest",
        timeout_seconds: int = 45,
        mock_mode: bool = False
    ) -> SandboxResult:
        """
        Executes pytest inside an isolated Docker container with strict constraints:
        - Network disabled (--network none)
        - Memory limit: 512m
        - CPU limit: 1.0
        - Process limit: 100
        - Non-root user
        
        If Docker is unavailable, untrusted code is NEVER run on the host. An infrastructure
        error is reported immediately to ensure security.
        """
        start_time = time.time()
        
        if mock_mode:
            # Deterministic mock runner for automated unit testing of the orchestrator
            return SandboxResult(
                passed=True,
                exit_code=0,
                stdout="==== 1 passed in 0.05s ====",
                stderr="",
                duration_ms=50,
                collected_count=1,
                failed_count=0,
                infra_error=False
            )

        is_avail, avail_msg = cls.is_docker_available()
        if not is_avail:
            duration_ms = int((time.time() - start_time) * 1000)
            return SandboxResult(
                passed=False,
                exit_code=-1,
                stdout="",
                stderr="[SECURITY_ENFORCEMENT] Untrusted code execution on the host is strictly prohibited.",
                duration_ms=duration_ms,
                infra_error=True,
                error_message=(
                    f"Docker Sandbox Unavailable: {avail_msg}\n"
                    f"To test patches safely, install Docker Desktop with WSL 2 enabled, start the Docker engine, "
                    f"and build the runner image: `docker build -t vision-runner docker/runner`."
                )
            )

        workspace_dir = workspace_dir.resolve()
        
        # Build docker command
        cmd = [
            "docker", "run", "--rm",
            "--network", "none",
            "--memory", "512m",
            "--cpus", "1.0",
            "--pids-limit", "100",
            "-v", f"{workspace_dir}:/workspace",
            "-w", "/workspace",
            "vision-runner:latest",
            "pytest", "-v"
        ]
        
        try:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=timeout_seconds,
                check=False
            )
            duration_ms = int((time.time() - start_time) * 1000)
            passed = proc.returncode == 0
            
            # Count passed/failed from output
            stdout = proc.stdout
            stderr = proc.stderr
            collected = stdout.count("::") or (1 if "passed" in stdout or "failed" in stdout else 0)
            failed = 1 if not passed else 0
            
            return SandboxResult(
                passed=passed,
                exit_code=proc.returncode,
                stdout=stdout,
                stderr=stderr,
                duration_ms=duration_ms,
                collected_count=collected,
                failed_count=failed,
                infra_error=False
            )
        except subprocess.TimeoutExpired:
            duration_ms = int((time.time() - start_time) * 1000)
            return SandboxResult(
                passed=False,
                exit_code=-1,
                stdout="",
                stderr=f"Test execution timed out after {timeout_seconds} seconds.",
                duration_ms=duration_ms,
                infra_error=True,
                error_message=f"Test execution exceeded the {timeout_seconds}s safety timeout."
            )
        except Exception as e:
            duration_ms = int((time.time() - start_time) * 1000)
            return SandboxResult(
                passed=False,
                exit_code=-1,
                stdout="",
                stderr=f"Docker execution error: {str(e)}",
                duration_ms=duration_ms,
                infra_error=True,
                error_message=str(e)
            )
