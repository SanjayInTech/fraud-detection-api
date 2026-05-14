import pytest
from pathlib import Path
from ml_pipeline.version_manager import ModelVersionManager, ModelMetadata


@pytest.fixture
def temp_manager(tmp_path):
    manager = ModelVersionManager(models_dir=str(tmp_path / "models"))
    yield manager


class TestModelVersionManager:
    
    def test_register_model(self, temp_manager):
        metadata = temp_manager.register_model(
            version="1.0.0",
            path="ml_pipeline/models/model_v1.0.0.pkl",
            metrics={"roc_auc": 0.95, "f1_score": 0.85}
        )
        
        assert metadata.version == "1.0.0"
        assert metadata.metrics["roc_auc"] == 0.95
        assert metadata.is_active is False
    
    def test_set_active_model(self, temp_manager):
        temp_manager.register_model(
            version="1.0.0",
            path="path1",
            metrics={}
        )
        temp_manager.register_model(
            version="2.0.0",
            path="path2",
            metrics={}
        )
        
        result = temp_manager.set_active_model("1.0.0")
        
        assert result is True
        
        models = temp_manager.list_models()
        active_models = [m for m in models if m.is_active]
        assert len(active_models) == 1
        assert active_models[0].version == "1.0.0"
    
    def test_get_active_model(self, temp_manager):
        temp_manager.register_model(
            version="1.0.0",
            path="path1",
            metrics={}
        )
        temp_manager.set_active_model("1.0.0")
        
        active = temp_manager.get_active_model()
        
        assert active is not None
        assert active.version == "1.0.0"
    
    def test_compare_models(self, temp_manager):
        temp_manager.register_model(
            version="1.0.0",
            path="path1",
            metrics={"roc_auc": 0.90, "f1_score": 0.80}
        )
        temp_manager.register_model(
            version="2.0.0",
            path="path2",
            metrics={"roc_auc": 0.95, "f1_score": 0.85}
        )
        
        comparison = temp_manager.compare_models("1.0.0", "2.0.0")
        
        assert comparison is not None
        assert abs(comparison["metrics_comparison"]["roc_auc"]["diff"] - 0.05) < 0.01
