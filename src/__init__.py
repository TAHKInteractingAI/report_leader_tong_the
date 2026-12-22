"""
SAM Report Tổng Thể package.
"""


def run_report_leader(dry_run: bool = False):
    from .reporter import run_report_leader as _run
    return _run(dry_run=dry_run)


__all__ = ["run_report_leader"]