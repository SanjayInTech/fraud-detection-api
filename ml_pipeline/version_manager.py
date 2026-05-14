import json
import joblib
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict


@dataclass
class ModelMetadata:
    version: str
    path: str
    trained_at: str
    metrics: Dict[str, Any]
    is_active: bool = False


class ModelVersionManager:
    """
    Manages model versioning, metadata, and lifecycle.
    Supports A/B testing and rollback capabilities.
    """
    
    def __init__(self, models_dir: str = "ml_pipeline/models"):
        self.models_dir = Path(models_dir)
        self.models_dir.mkdir(parents=True, exist_ok=True)
        self.metadata_file = self.models_dir / "metadata.json"
        self._load_metadata()
    
    def _load_metadata(self) -> None:
        if self.metadata_file.exists():
            with open(self.metadata_file, 'r') as f:
                self.metadata = json.load(f)
        else:
            self.metadata = {"models": {}}
    
    def _save_metadata(self) -> None:
        with open(self.metadata_file, 'w') as f:
            json.dump(self.metadata, f, indent=2)
    
    def register_model(
        self,
        version: str,
        path: str,
        metrics: Dict[str, Any]
    ) -> ModelMetadata:
        metadata = ModelMetadata(
            version=version,
            path=path,
            trained_at=datetime.utcnow().isoformat(),
            metrics=metrics,
            is_active=False
        )
        
        self.metadata["models"][version] = asdict(metadata)
        self._save_metadata()
        
        return metadata
    
    def set_active_model(self, version: str) -> bool:
        if version not in self.metadata["models"]:
            return False
        
        for v, m in self.metadata["models"].items():
            m["is_active"] = (v == version)
        
        self._save_metadata()
        return True
    
    def get_active_model(self) -> Optional[ModelMetadata]:
        for m in self.metadata["models"].values():
            if m["is_active"]:
                return ModelMetadata(**m)
        return None
    
    def list_models(self) -> List[ModelMetadata]:
        return [ModelMetadata(**m) for m in self.metadata["models"].values()]
    
    def compare_models(self, version1: str, version2: str) -> Optional[Dict]:
        if version1 not in self.metadata["models"] or version2 not in self.metadata["models"]:
            return None
        
        m1 = self.metadata["models"][version1]["metrics"]
        m2 = self.metadata["models"][version2]["metrics"]
        
        comparison = {
            "version1": version1,
            "version2": version2,
            "metrics_comparison": {
                "roc_auc": {
                    "v1": m1.get("roc_auc"),
                    "v2": m2.get("roc_auc"),
                    "diff": m2.get("roc_auc", 0) - m1.get("roc_auc", 0)
                },
                "f1_score": {
                    "v1": m1.get("f1_score"),
                    "v2": m2.get("f1_score"),
                    "diff": m2.get("f1_score", 0) - m1.get("f1_score", 0)
                }
            }
        }
        
        return comparison


if __name__ == "__main__":
    manager = ModelVersionManager()
    
    print("Available models:")
    for model in manager.list_models():
        print(f"  - {model.version} (active: {model.is_active})")
