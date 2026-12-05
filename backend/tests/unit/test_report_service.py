from app.services.report_service import to_markdown


def test_report_contains_sections(ecommerce_result):
    report = to_markdown("ecommerce", ecommerce_result)
    assert "# Ecommerce Analysis" in report
    assert "## Feasibility Analysis" in report
    assert "## Examples" in report
