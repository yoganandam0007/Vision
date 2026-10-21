import shutil
from pathlib import Path
from typing import Optional

class SnapshotManager:
    @staticmethod
    def get_snapshot_dir(workspace_dir: Path) -> Path:
        snap_dir = workspace_dir / ".vision_snapshots"
        snap_dir.mkdir(parents=True, exist_ok=True)
        return snap_dir

    @classmethod
    def take_snapshot(cls, workspace_dir: Path, snapshot_id: str) -> Path:
        """Creates an isolated directory snapshot of the workspace."""
        workspace_dir = workspace_dir.resolve()
        snap_root = cls.get_snapshot_dir(workspace_dir)
        target_snap = snap_root / snapshot_id
        
        if target_snap.exists():
            shutil.rmtree(target_snap)
        target_snap.mkdir(parents=True, exist_ok=True)
        
        for item in workspace_dir.iterdir():
            if item.name == ".vision_snapshots":
                continue
            dest = target_snap / item.name
            if item.is_dir():
                shutil.copytree(item, dest)
            else:
                shutil.copy2(item, dest)
                
        return target_snap

    @classmethod
    def rollback_snapshot(cls, workspace_dir: Path, snapshot_id: str) -> bool:
        """Rolls back the workspace directory to the given snapshot."""
        workspace_dir = workspace_dir.resolve()
        snap_root = cls.get_snapshot_dir(workspace_dir)
        target_snap = snap_root / snapshot_id
        
        if not target_snap.exists():
            return False
            
        # Clean current workspace files (except snapshot folder)
        for item in workspace_dir.iterdir():
            if item.name == ".vision_snapshots":
                continue
            if item.is_dir():
                shutil.rmtree(item)
            else:
                item.unlink()
                
        # Copy snapshot back to workspace
        for item in target_snap.iterdir():
            dest = workspace_dir / item.name
            if item.is_dir():
                shutil.copytree(item, dest)
            else:
                shutil.copy2(item, dest)
                
        return True
