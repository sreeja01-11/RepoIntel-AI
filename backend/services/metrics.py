from collections import Counter
from pathlib import Path
from typing import List, Dict, Any
from radon.complexity import cc_visit, cc_rank
from radon.metrics import mi_visit

class MetricsEngine:
    def __init__(self):
        self.stats = Counter()
        self.import_counter = Counter()

    def calculate_repo_stats(self, 
                             scan_results: List[Dict[str, Any]], 
                             parse_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        total_loc = sum(f["line_count"] for f in scan_results if f["line_count"])
        total_classes = 0
        total_functions = 0
        for entry in parse_results:
            total_classes += len(entry["classes"])
            total_functions += len(entry["functions"])
            for cls in entry["classes"]:
                total_functions += len(cls["methods"])
            for imp in entry["imports"]:
                mod = imp.get("module")
                if mod:
                    root_mod = mod.split('.')[0]
                    self.import_counter[root_mod] += 1
        return {
            "total_files": len(scan_results),
            "total_lines_of_code": total_loc,
            "total_classes": total_classes,
            "total_functions": total_functions,
            "top_dependencies": dict(self.import_counter.most_common(10))
        }

    def get_complexity_metrics(self, file_path: str) -> Dict[str, Any]:
        path = Path(file_path)
        if not path.exists():
            return {}
        code = path.read_text(encoding="utf-8", errors="ignore")
        try:
            cc_blocks = cc_visit(code)
            if cc_blocks:
                avg_cc = sum(block.complexity for block in cc_blocks) / len(cc_blocks)
                max_cc = max(block.complexity for block in cc_blocks)
            else:
                avg_cc, max_cc = 1, 1
            mi_score = mi_visit(code, multi=True)
            return {
                "avg_complexity": round(avg_cc, 2),
                "max_complexity": max_cc,
                "complexity_rank": cc_rank(avg_cc),
                "maintainability_index": round(mi_score, 2),
                "maintainability_rank": "A" if mi_score > 19 else "B" if mi_score > 9 else "C"
            }
        except Exception:
            return {"error": "Could not compute complexity"}

    def generate_ranked_complexity_report(self, scan_results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        report = []
        for file_info in scan_results:
            comp_data = self.get_complexity_metrics(file_info["absolute_path"])
            if "error" not in comp_data:
                report.append({
                    "file": file_info["relative_path"],
                    **comp_data
                })
        return sorted(report, key=lambda x: x["avg_complexity"], reverse=True)

def get_repository_metrics(scan_results: List[Dict[str, Any]], 
                           parse_results: List[Dict[str, Any]]) -> Dict[str, Any]:
    engine = MetricsEngine()
    stats = engine.calculate_repo_stats(scan_results, parse_results)
    complexity_report = engine.generate_ranked_complexity_report(scan_results)
    return {
        "overall_stats": stats,
        "complexity_hotspots": complexity_report[:10],
        "repo_maintainability_avg": round(sum(f["maintainability_index"] for f in complexity_report) / len(complexity_report), 2) if complexity_report else 0
    }