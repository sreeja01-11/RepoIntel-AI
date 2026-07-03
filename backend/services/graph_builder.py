import networkx as nx
from pathlib import Path
from typing import List, Dict, Any, Optional

class DependencyGraphBuilder:
    def __init__(self, repo_root: Path):
        self.repo_root = repo_root.resolve()
        self.graph = nx.DiGraph()
        self.module_to_path: Dict[str, str] = {}

    def _get_module_name(self, file_path: Path) -> str:
        relative = file_path.resolve().relative_to(self.repo_root)
        parts = list(relative.parts)
        if parts[-1].endswith(".py"):
            parts[-1] = parts[-1][:-3]
        if parts[-1] == "__init__":
            parts.pop()
        return ".".join(parts)

    def build_module_map(self, all_files: List[Dict[str, Any]]):
        for file_info in all_files:
            p = Path(file_info["absolute_path"])
            mod_name = self._get_module_name(p)
            self.module_to_path[mod_name] = file_info["absolute_path"]
            self.graph.add_node(
                file_info["absolute_path"], 
                label=file_info["relative_path"],
                size=file_info["file_size_bytes"]
            )

    def resolve_import(self, current_file_path: str, import_data: Dict[str, Any]) -> Optional[str]:
        target_mod = import_data.get("module")
        if not target_mod:
            return None
        if target_mod in self.module_to_path:
            return self.module_to_path[target_mod]
        if import_data.get("level", 0) > 0:
            current_p = Path(current_file_path).parent
            for _ in range(import_data["level"] - 1):
                current_p = current_p.parent
            potential_path = (current_p / target_mod.replace(".", "/")).with_suffix(".py")
            if potential_path.exists():
                return str(potential_path.resolve())
        for mod_name, path in self.module_to_path.items():
            if mod_name == target_mod or target_mod.startswith(mod_name + "."):
                return path
        return None

    def build_graph(self, parsed_results: List[Dict[str, Any]]):
        for entry in parsed_results:
            source_path = entry["file_path"]
            for imp in entry["imports"]:
                target_path = self.resolve_import(source_path, imp)
                if target_path and source_path != target_path:
                    self.graph.add_edge(source_path, target_path)

    def get_graph_data(self) -> Dict[str, Any]:
        return nx.node_link_data(self.graph)

def create_dependency_graph(repo_root: str, parsed_files: List[Dict[str, Any]]) -> Dict[str, Any]:
    builder = DependencyGraphBuilder(Path(repo_root))
    builder.build_module_map(parsed_files)
    builder.build_graph(parsed_files)
    return builder.get_graph_data()