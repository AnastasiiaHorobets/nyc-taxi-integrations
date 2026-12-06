from great_expectations.core import (
    ExpectationSuiteValidationResult,
    ExpectationValidationResult,
)


def format_summary(result: ExpectationSuiteValidationResult) -> str:
    stats = result.statistics
    status = "PASSED" if result.success else "FAILED"

    return (
        f"Status: {status}\n"
        f"Total checks: {stats['evaluated_expectations']}\n"
        f"Passed: {stats['successful_expectations']}\n"
        f"Failed: {stats['unsuccessful_expectations']}\n"
        f"Success rate: {stats['success_percent']:.2f}%"
    )


def format_missing_columns(check: ExpectationValidationResult) -> str:
    expectation = check.expectation_config

    if expectation.type != "expect_table_columns_to_match_set":
        return ""

    expected = expectation.kwargs.get("column_set", [])
    observed = check.result.get("observed_value")

    if observed is None:
        return ""

    missing = sorted(set(expected) - set(observed))

    if not missing:
        return ""

    return f"\nMissing columns: {', '.join(missing)}"


def format_exception(check: ExpectationValidationResult) -> str:
    exception = check.exception_info or {}

    if not exception.get("raised_exception"):
        return ""

    message = exception.get("exception_message") or "Unknown error"

    return f"\nError message: {message}"


def format_failure(check: ExpectationValidationResult) -> str:
    expectation = check.expectation_config
    metrics = check.result
    kwargs = expectation.kwargs

    column = kwargs.get("column")

    if column is None:
        column = (
            ", ".join(kwargs[key] for key in ("column_A", "column_B") if key in kwargs)
            or "N/A"
        )

    count = metrics.get("unexpected_count")
    percent = metrics.get("unexpected_percent")

    count_text = f"{count:,}" if count is not None else "N/A"
    percent_text = f"{percent:.2f}%" if percent is not None else "N/A"

    return (
        f"Expectation: {expectation.type}\n"
        f"Column: {column}\n"
        f"Unexpected records: {count_text}\n"
        f"Unexpected percent: {percent_text}"
        f"{format_missing_columns(check)}"
        f"{format_exception(check)}"
    )


def format_failures(result: ExpectationSuiteValidationResult) -> str:
    failures = []

    for check in result.results:
        if not check.success:
            failures.append(format_failure(check))

    return "\n\n".join(failures) if failures else "No failed expectations."


def generate_report(
    result: ExpectationSuiteValidationResult,
    layer: str,
    period: str,
) -> str:
    return (
        "NYC Taxi — Data Quality Report\n\n"
        f"Layer: {layer.capitalize()}\n"
        f"Period: {period}\n\n"
        f"{format_summary(result)}\n\n"
        "Failed Expectations\n"
        f"{format_failures(result)}"
    )


def aggregate_statistics(
    results: dict[str, ExpectationSuiteValidationResult],
) -> dict:
    total = sum(
        result.statistics["evaluated_expectations"] for result in results.values()
    )

    passed = sum(
        result.statistics["successful_expectations"] for result in results.values()
    )

    failed = total - passed

    return {
        "total": total,
        "passed": passed,
        "failed": failed,
        "success_rate": passed / total * 100 if total else 0,
    }


def format_period_summary(
    results: dict[str, ExpectationSuiteValidationResult],
) -> str:
    stats = aggregate_statistics(results)
    status = (
        "PASSED"
        if results and all(result.success for result in results.values())
        else "FAILED"
    )

    return (
        f"Status: {status}\n"
        f"Total checks: {stats['total']}\n"
        f"Passed: {stats['passed']}\n"
        f"Failed: {stats['failed']}\n"
        f"Success rate: {stats['success_rate']:.2f}%"
    )


def format_monthly_results(
    results: dict[str, ExpectationSuiteValidationResult],
) -> str:
    lines = []

    for period, result in sorted(results.items()):
        stats = result.statistics
        status = "PASSED" if result.success else "FAILED"

        lines.append(
            f"{period}: "
            f"{stats['successful_expectations']}/"
            f"{stats['evaluated_expectations']} passed "
            f"({status})"
        )

    return "\n".join(lines)


def format_period_failures(
    results: dict[str, ExpectationSuiteValidationResult],
) -> str:
    failures = []

    for period, result in sorted(results.items()):
        if not result.success:
            failures.append(f"Period: {period}\n{format_failures(result)}")

    return "\n\n".join(failures) if failures else "No failed expectations."


def generate_period_report(
    results: dict[str, ExpectationSuiteValidationResult],
    layer: str,
) -> str:
    if not results:
        raise ValueError("No validation results available")

    periods = sorted(results)

    return (
        "NYC Taxi — Multi-month Data Quality Report\n\n"
        f"Layer: {layer.capitalize()}\n"
        f"Period: {periods[0]} — {periods[-1]}\n"
        f"Validated months: {len(periods)}\n\n"
        f"{format_period_summary(results)}\n\n"
        "Monthly Results\n"
        f"{format_monthly_results(results)}\n\n"
        "Failed Expectations\n"
        f"{format_period_failures(results)}"
    )
