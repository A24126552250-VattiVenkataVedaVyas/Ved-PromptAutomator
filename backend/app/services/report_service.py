from pydantic import BaseModel


def to_markdown(task: str, result: BaseModel) -> str:
    data = result.model_dump()
    lines = [f"# {task.replace('_', ' ').title()} Analysis", "", "> AI-generated analysis. Validate domain-specific decisions with qualified professionals.", ""]
    if task == "medical":
        lines.extend(["> Medical safety: This report is informational only. It is not a diagnosis or treatment recommendation; qualified clinicians retain responsibility for patient care.", ""])
    for key, value in data.items():
        lines.extend([f"## {key.replace('_', ' ').title()}", ""])
        if isinstance(value, list):
            for item in value:
                if isinstance(item, dict):
                    heading = item.get("heading") or item.get("title") or item.get("risk_title") or "Item"
                    lines.append(f"### {heading}")
                    for field, content in item.items():
                        if field not in {"heading", "title", "risk_title"}:
                            lines.append(f"- **{field.replace('_', ' ').title()}:** {content}")
                    lines.append("")
                else:
                    lines.append(f"- {item}")
        else:
            lines.extend([str(value), ""])
    return "\n".join(lines).strip() + "\n"
