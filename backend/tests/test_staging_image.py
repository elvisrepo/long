"""Tests for staging image manifest selection and scan policy."""

import pytest

from scripts.staging_image import (
    StagingImageError,
    linux_arm64_digest,
    review_scan_findings,
)


def test_scan_gate_rejects_critical_findings() -> None:
    report = {
        "imageScanStatus": {"status": "COMPLETE"},
        "imageScanFindings": {
            "findings": [
                {"name": "CVE-2099-0001", "severity": "CRITICAL"},
            ]
        },
    }

    with pytest.raises(
        StagingImageError,
        match="unapproved CRITICAL finding: CVE-2099-0001",
    ):
        review_scan_findings(report)


def test_scan_gate_rejects_unreviewed_high_findings() -> None:
    report = {
        "imageScanStatus": {"status": "COMPLETE"},
        "imageScanFindings": {
            "findings": [
                {"name": "CVE-2099-0002", "severity": "HIGH"},
            ]
        },
    }

    with pytest.raises(
        StagingImageError,
        match="unapproved HIGH finding: CVE-2099-0002",
    ):
        review_scan_findings(report)


def test_scan_gate_accepts_only_the_documented_staging_high() -> None:
    report = {
        "imageScanStatus": {"status": "COMPLETE"},
        "imageScanFindings": {
            "findings": [
                {
                    "name": "CVE-2026-85091",
                    "severity": "HIGH",
                    "attributes": [
                        {"key": "package_name", "value": "zlib"},
                        {
                            "key": "package_version",
                            "value": "1.3.dfsg+really1.3.1-1",
                        },
                    ],
                },
                {
                    "name": "CVE-2026-82560",
                    "severity": "HIGH",
                    "attributes": [
                        {"key": "package_name", "value": "perl"},
                        {
                            "key": "package_version",
                            "value": "5.40.1-6+deb13u1",
                        },
                    ],
                },
                {"name": "CVE-2099-0003", "severity": "MEDIUM"},
            ]
        },
    }

    review_scan_findings(report)


def test_scan_gate_accepts_reported_gcc_findings_for_exact_package_version() -> None:
    report = {
        "imageScanStatus": {"status": "COMPLETE"},
        "imageScanFindings": {
            "findings": [
                {
                    "name": cve,
                    "severity": "HIGH",
                    "attributes": [
                        {"key": "package_name", "value": "gcc-14"},
                        {"key": "package_version", "value": "14.2.0-19"},
                    ],
                }
                for cve in ("CVE-2026-102010", "CVE-2026-95619")
            ]
        },
    }

    review_scan_findings(report)


def test_scan_gate_accepts_operator_approved_glibc_finding_for_exact_version() -> None:
    report = {
        "imageScanStatus": {"status": "COMPLETE"},
        "imageScanFindings": {
            "findings": [
                {
                    "name": "CVE-2026-5435",
                    "severity": "HIGH",
                    "attributes": [
                        {"key": "package_name", "value": "glibc"},
                        {
                            "key": "package_version",
                            "value": "2.41-12+deb13u4",
                        },
                    ],
                }
            ]
        },
    }

    review_scan_findings(report)


def test_scan_gate_rejects_glibc_finding_for_a_different_package_version() -> None:
    report = {
        "imageScanStatus": {"status": "COMPLETE"},
        "imageScanFindings": {
            "findings": [
                {
                    "name": "CVE-2026-5435",
                    "severity": "HIGH",
                    "attributes": [
                        {"key": "package_name", "value": "glibc"},
                        {"key": "package_version", "value": "2.41-12+deb13u5"},
                    ],
                }
            ]
        },
    }

    with pytest.raises(
        StagingImageError,
        match="unapproved HIGH finding: CVE-2026-5435",
    ):
        review_scan_findings(report)


def test_scan_gate_accepts_operator_approved_strfmon_finding_for_exact_version() -> (
    None
):
    report = {
        "imageScanStatus": {"status": "COMPLETE"},
        "imageScanFindings": {
            "findings": [
                {
                    "name": "CVE-2026-19499",
                    "severity": "HIGH",
                    "attributes": [
                        {"key": "package_name", "value": "glibc"},
                        {
                            "key": "package_version",
                            "value": "2.41-12+deb13u4",
                        },
                    ],
                }
            ]
        },
    }

    review_scan_findings(report)


def test_scan_gate_rejects_strfmon_finding_for_a_different_package_version() -> None:
    report = {
        "imageScanStatus": {"status": "COMPLETE"},
        "imageScanFindings": {
            "findings": [
                {
                    "name": "CVE-2026-19499",
                    "severity": "HIGH",
                    "attributes": [
                        {"key": "package_name", "value": "glibc"},
                        {"key": "package_version", "value": "2.41-12+deb13u5"},
                    ],
                }
            ]
        },
    }

    with pytest.raises(
        StagingImageError,
        match="unapproved HIGH finding: CVE-2026-19499",
    ):
        review_scan_findings(report)


def test_scan_gate_rejects_allowlisted_cve_for_an_unreviewed_package_version() -> None:
    report = {
        "imageScanStatus": {"status": "COMPLETE"},
        "imageScanFindings": {
            "findings": [
                {
                    "name": "CVE-2026-82560",
                    "severity": "HIGH",
                    "attributes": [
                        {"key": "package_name", "value": "perl"},
                        {"key": "package_version", "value": "5.40.1-6+deb13u2"},
                    ],
                }
            ]
        },
    }

    with pytest.raises(
        StagingImageError,
        match="unapproved HIGH finding: CVE-2026-82560",
    ):
        review_scan_findings(report)


def test_scan_gate_rejects_gcc_finding_for_an_unreviewed_package_version() -> None:
    report = {
        "imageScanStatus": {"status": "COMPLETE"},
        "imageScanFindings": {
            "findings": [
                {
                    "name": "CVE-2026-102010",
                    "severity": "HIGH",
                    "attributes": [
                        {"key": "package_name", "value": "gcc-14"},
                        {"key": "package_version", "value": "14.2.0-20"},
                    ],
                }
            ]
        },
    }

    with pytest.raises(
        StagingImageError,
        match="unapproved HIGH finding: CVE-2026-102010",
    ):
        review_scan_findings(report)


def test_selects_the_single_linux_arm64_manifest() -> None:
    index = {
        "manifests": [
            {
                "digest": "sha256:" + "a" * 64,
                "platform": {"architecture": "arm64", "os": "linux"},
            },
            {
                "digest": "sha256:" + "b" * 64,
                "platform": {"architecture": "unknown", "os": "unknown"},
            },
        ]
    }

    assert linux_arm64_digest(index) == "sha256:" + "a" * 64


UTIL_LINUX_CVES = [
    "CVE-2026-76642",
    "CVE-2026-78408",
    "CVE-2026-78409",
    "CVE-2026-78410",
]


def util_linux_report(name: str, version: str) -> dict:
    return {
        "imageScanStatus": {"status": "COMPLETE"},
        "imageScanFindings": {
            "findings": [
                {
                    "name": name,
                    "severity": "HIGH",
                    "attributes": [
                        {"key": "package_name", "value": "util-linux"},
                        {"key": "package_version", "value": version},
                    ],
                }
            ]
        },
    }


@pytest.mark.parametrize("name", UTIL_LINUX_CVES)
def test_scan_gate_accepts_operator_approved_util_linux_findings_for_exact_version(
    name: str,
) -> None:
    review_scan_findings(util_linux_report(name, "2.41.5-0+deb13u1"))


@pytest.mark.parametrize("name", UTIL_LINUX_CVES)
def test_scan_gate_rejects_util_linux_findings_for_a_different_version(
    name: str,
) -> None:
    with pytest.raises(StagingImageError, match=f"unapproved HIGH finding: {name}"):
        review_scan_findings(util_linux_report(name, "2.41.5-0+deb13u2"))


def perl_report(name: str, severity: str, version: str) -> dict:
    return {
        "imageScanStatus": {"status": "COMPLETE"},
        "imageScanFindings": {
            "findings": [
                {
                    "name": name,
                    "severity": severity,
                    "attributes": [
                        {"key": "package_name", "value": "perl"},
                        {"key": "package_version", "value": version},
                    ],
                }
            ]
        },
    }


@pytest.mark.parametrize(
    "name,severity",
    [
        ("CVE-2026-151128", "CRITICAL"),
        ("CVE-2026-151129", "CRITICAL"),
        ("CVE-2026-148636", "HIGH"),
    ],
)
def test_scan_gate_accepts_operator_approved_perl_findings_for_exact_version(
    name: str, severity: str
) -> None:
    review_scan_findings(perl_report(name, severity, "5.40.1-6+deb13u1"))


def test_scan_gate_rejects_approved_critical_finding_for_a_different_version() -> None:
    with pytest.raises(
        StagingImageError, match="unapproved CRITICAL finding: CVE-2026-151128"
    ):
        review_scan_findings(
            perl_report("CVE-2026-151128", "CRITICAL", "5.40.1-6+deb13u2")
        )


def test_scan_gate_high_approval_cannot_accept_a_critical_finding() -> None:
    report = util_linux_report("CVE-2026-76642", "2.41.5-0+deb13u1")
    report["imageScanFindings"]["findings"][0]["severity"] = "CRITICAL"
    with pytest.raises(
        StagingImageError, match="unapproved CRITICAL finding: CVE-2026-76642"
    ):
        review_scan_findings(report)
