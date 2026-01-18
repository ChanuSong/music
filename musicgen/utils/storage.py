"""Storage manager for run directories and metadata."""
import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
import shutil


class StorageManager:
    """Manages file system operations for pipeline runs."""

    def __init__(self, base_output_dir: Path):
        """
        Initialize storage manager.

        Args:
            base_output_dir: Base directory for all output files
        """
        self.base_dir = Path(base_output_dir)
        self.runs_dir = self.base_dir / "runs"

        # Ensure directories exist
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self.runs_dir.mkdir(parents=True, exist_ok=True)

    def create_run_directory(self, case: str) -> tuple[Path, str]:
        """
        Create a new timestamped run directory.

        Args:
            case: Pipeline case (idea/lyrics/score)

        Returns:
            Tuple of (run_directory_path, run_id)

        Format: YYYYMMDD_HHMMSS_<case>_<uuid>
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        unique_id = str(uuid.uuid4())[:8]
        run_id = f"{timestamp}_{case}_{unique_id}"

        run_dir = self.runs_dir / run_id
        run_dir.mkdir(parents=True, exist_ok=True)

        return run_dir, run_id

    def save_input_metadata(self, run_dir: Path, inputs: Dict[str, Any]):
        """
        Save input metadata to input.json.

        Args:
            run_dir: Run directory path
            inputs: Input parameters dictionary
        """
        input_file = run_dir / "input.json"

        # Convert Path objects to strings for JSON serialization
        serializable_inputs = self._make_serializable(inputs)

        with open(input_file, 'w', encoding='utf-8') as f:
            json.dump(serializable_inputs, f, indent=2, ensure_ascii=False)

    def save_result_metadata(self, run_dir: Path, result: Dict[str, Any]):
        """
        Save result metadata to result.json.

        Args:
            run_dir: Run directory path
            result: Result metadata dictionary
        """
        result_file = run_dir / "result.json"

        # Convert Path objects to strings for JSON serialization
        serializable_result = self._make_serializable(result)

        with open(result_file, 'w', encoding='utf-8') as f:
            json.dump(serializable_result, f, indent=2, ensure_ascii=False)

    def save_error(self, run_dir: Path, error: Exception, error_metadata: Dict[str, Any]):
        """
        Save error information to error.json.

        Args:
            run_dir: Run directory path
            error: The exception that occurred
            error_metadata: Additional error metadata
        """
        error_file = run_dir / "error.json"

        error_data = {
            "timestamp": datetime.now().isoformat(),
            "error_type": type(error).__name__,
            "error_message": str(error),
            **error_metadata
        }

        with open(error_file, 'w', encoding='utf-8') as f:
            json.dump(error_data, f, indent=2, ensure_ascii=False)

    def save_text(self, file_path: Path, content: str):
        """
        Save text content to a file.

        Args:
            file_path: Path to save the text file
            content: Text content
        """
        file_path.parent.mkdir(parents=True, exist_ok=True)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)

    def copy_file(self, source: Path, destination: Path):
        """
        Copy a file to destination.

        Args:
            source: Source file path
            destination: Destination file path
        """
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)

    def list_runs(
        self,
        case: Optional[str] = None,
        limit: int = 10,
        include_failed: bool = True
    ) -> List[Dict[str, Any]]:
        """
        List recent runs with metadata.

        Args:
            case: Filter by case type (idea/lyrics/score), None for all
            limit: Maximum number of runs to return
            include_failed: Include failed runs

        Returns:
            List of run metadata dictionaries
        """
        runs = []

        # Get all run directories
        run_dirs = sorted(
            self.runs_dir.iterdir(),
            key=lambda p: p.name,
            reverse=True  # Most recent first
        )

        for run_dir in run_dirs:
            if not run_dir.is_dir():
                continue

            # Filter by case if specified
            if case and case not in run_dir.name:
                continue

            # Extract run_id from directory name
            run_id = run_dir.name

            # Try to load result metadata
            result_file = run_dir / "result.json"
            error_file = run_dir / "error.json"

            run_metadata = {
                "run_id": run_id,
                "run_dir": str(run_dir),
                "status": "UNKNOWN",
            }

            if result_file.exists():
                try:
                    with open(result_file, 'r', encoding='utf-8') as f:
                        result_data = json.load(f)
                        run_metadata.update(result_data)
                except Exception:
                    pass

            elif error_file.exists():
                run_metadata["status"] = "FAILED"
                try:
                    with open(error_file, 'r', encoding='utf-8') as f:
                        error_data = json.load(f)
                        run_metadata["error"] = error_data.get("error_message")
                        run_metadata["failed_stage"] = error_data.get("failed_stage")
                except Exception:
                    pass

            # Skip failed runs if not included
            if not include_failed and run_metadata["status"] == "FAILED":
                continue

            runs.append(run_metadata)

            # Limit results
            if len(runs) >= limit:
                break

        return runs

    def get_run_directory(self, run_id: str) -> Optional[Path]:
        """
        Get run directory path by run_id.

        Args:
            run_id: Run identifier

        Returns:
            Run directory path if exists, None otherwise
        """
        run_dir = self.runs_dir / run_id

        if run_dir.exists() and run_dir.is_dir():
            return run_dir

        return None

    def cleanup_old_runs(self, days: int = 30, keep_successful: bool = True):
        """
        Clean up runs older than specified days.

        Args:
            days: Remove runs older than this many days
            keep_successful: Keep successful runs even if old
        """
        cutoff_date = datetime.now().timestamp() - (days * 24 * 60 * 60)

        for run_dir in self.runs_dir.iterdir():
            if not run_dir.is_dir():
                continue

            # Check directory creation time
            if run_dir.stat().st_ctime > cutoff_date:
                continue

            # If keeping successful, check status
            if keep_successful:
                result_file = run_dir / "result.json"
                if result_file.exists():
                    try:
                        with open(result_file, 'r') as f:
                            result = json.load(f)
                            if result.get("status") == "SUCCESS":
                                continue
                    except Exception:
                        pass

            # Remove old run directory
            shutil.rmtree(run_dir)

    def _make_serializable(self, obj: Any) -> Any:
        """
        Convert objects to JSON-serializable format.

        Args:
            obj: Object to convert

        Returns:
            JSON-serializable version of the object
        """
        if isinstance(obj, Path):
            return str(obj)
        elif isinstance(obj, datetime):
            return obj.isoformat()
        elif isinstance(obj, dict):
            return {k: self._make_serializable(v) for k, v in obj.items()}
        elif isinstance(obj, (list, tuple)):
            return [self._make_serializable(item) for item in obj]
        elif hasattr(obj, 'model_dump'):  # Pydantic model
            return self._make_serializable(obj.model_dump())
        else:
            return obj
