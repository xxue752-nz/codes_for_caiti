"""Task routing for adapter hot-swap deployment."""

from __future__ import annotations

TASK_TO_ADAPTER = {
    "task1": "adapters/task1_response_analyzer",
    "task2": "adapters/task2_general_response",
    "task3_reasoner": "adapters/task3_rv_reasoner",
    "task4_stage1": "adapters/task4_cbt_stage1",
    "task4_stage2": "adapters/task4_cbt_stage2",
    "task4_stage3": "adapters/task4_cbt_stage3",
}


def resolve_adapter(task_name: str) -> str:
    if task_name not in TASK_TO_ADAPTER:
        raise ValueError(f"Unknown task: {task_name}")
    return TASK_TO_ADAPTER[task_name]
