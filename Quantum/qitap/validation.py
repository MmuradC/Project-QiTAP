"""Validation rules for transmon design parameters."""


class DesignValidator:
    """Validate transmon parameters against caller-defined requirements."""

    def __init__(
        self,
        target_f01_range=(4.0, 8.0),
        min_anharmonicity=-0.200,
        min_ej_ec=50,
        max_ej_ec=100,
    ):
        self.target_f01_range = target_f01_range
        self.min_anharmonicity = min_anharmonicity
        self.min_ej_ec = min_ej_ec
        self.max_ej_ec = max_ej_ec

    def validate(self, params):
        f01 = params.get("f01")
        alpha = params.get("alpha")
        ej_ec = params.get("Ej/Ec")
        chi = params.get("chi")

        report = {
            "f01_valid": bool(self.target_f01_range[0] <= f01 <= self.target_f01_range[1]),
            "alpha_valid": bool(abs(alpha) > abs(self.min_anharmonicity)),
            "ej_ec_valid": bool(self.min_ej_ec <= ej_ec <= self.max_ej_ec),
            "chi_valid": bool((chi is None) or (abs(chi) * 1000.0 > 1.0)),
            "details": params,
        }
        report["overall_passed"] = bool(
            all(
                [
                    report["f01_valid"],
                    report["alpha_valid"],
                    report["ej_ec_valid"],
                    report["chi_valid"],
                ]
            )
        )
        return report

    def print_report(self, report):
        print("--- DESIGN VALIDATION REPORT ---")
        print(f"Status: {'PASSED' if report['overall_passed'] else 'FAILED'}")
        print(
            f"Qubit frequency (f01): {report['details']['f01']:.4f} GHz "
            f"[{'PASS' if report['f01_valid'] else 'FAIL'}]"
        )
        print(
            f"Anharmonicity (alpha): {report['details']['alpha'] * 1000:.1f} MHz "
            f"[{'PASS' if report['alpha_valid'] else 'FAIL'}]"
        )
        print(
            f"Ej/Ec ratio: {report['details']['Ej/Ec']:.1f} "
            f"[{'PASS' if report['ej_ec_valid'] else 'FAIL'}]"
        )
        if "chi" in report["details"]:
            print(
                f"Dispersive shift (chi): {abs(report['details']['chi']) * 1000:.2f} MHz "
                f"[{'PASS' if report['chi_valid'] else 'FAIL'}]"
            )
        print("---------------------------------------")


class OARValidator:
    """Validate transmon parameters against the TEKNOFEST OAR criteria used by the examples."""

    def __init__(self, target_f01_range=(4.0, 8.0), min_anharmonicity=-0.200):
        self.target_f01_range = target_f01_range
        self.min_anharmonicity = min_anharmonicity

    def validate(self, params):
        f01 = params.get("f01")
        alpha = params.get("alpha")
        ej_ec = params.get("Ej/Ec")
        chi = params.get("chi")

        report = {
            "f01_valid": bool(self.target_f01_range[0] <= f01 <= self.target_f01_range[1]),
            "alpha_valid": bool(abs(alpha) > 0.05 * f01),
            "ej_ec_valid": bool(50 <= ej_ec <= 100),
            "chi_valid": bool((chi is None) or (abs(chi) * 1000.0 > 1.0)),
            "details": params,
        }
        report["overall_passed"] = bool(
            all(
                [
                    report["f01_valid"],
                    report["alpha_valid"],
                    report["ej_ec_valid"],
                    report["chi_valid"],
                ]
            )
        )
        return report

    def print_report(self, report):
        print("--- TEKNOFEST OAR VALIDATION REPORT ---")
        print(f"Status: {'PASSED' if report['overall_passed'] else 'FAILED'}")
        print(
            f"Qubit frequency (f01): {report['details']['f01']:.4f} GHz "
            f"[{'PASS' if report['f01_valid'] else 'FAIL'}]"
        )
        threshold = 0.05 * report["details"]["f01"] * 1000.0
        print(
            f"Anharmonicity (alpha): {report['details']['alpha'] * 1000:.1f} MHz "
            f"[{'PASS' if report['alpha_valid'] else 'FAIL'}] (criterion: > {threshold:.1f} MHz)"
        )
        print(
            f"Ej/Ec ratio: {report['details']['Ej/Ec']:.1f} "
            f"[{'PASS' if report['ej_ec_valid'] else 'FAIL'}] (criterion: 50-100)"
        )
        if "chi" in report["details"]:
            print(
                f"Dispersive shift (chi): {abs(report['details']['chi']) * 1000:.2f} MHz "
                f"[{'PASS' if report['chi_valid'] else 'FAIL'}] (criterion: > 1.0 MHz)"
            )
        print("---------------------------------------")
