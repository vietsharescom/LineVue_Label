# graph_resolver.py -- ISO/IEC 42001:2023 Clause 8.4
import json, os
from typing import Dict, List, Optional

class GraphResolver:
    def __init__(self, config_path: str = None):
        if config_path is None:
            config_path = os.path.join(os.path.dirname(__file__), "..", "..", "config", "pipeline", "graph_registry.json")
        with open(config_path, encoding='utf-8-sig') as f:
            self._graph: Dict = json.load(f)

    def get_stages(self) -> List[str]: return self._graph.get("stages", [])
    def get_next(self, current: str) -> Optional[str]: return self._graph.get("edges", {}).get(current)
    def get_handlers(self) -> Dict[str, str]: return self._graph.get("handlers", {})
