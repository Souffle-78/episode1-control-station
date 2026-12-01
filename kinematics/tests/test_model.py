import math
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from kinematics.episode1_model import (DH_TABLE, Q_LIMITS_DEG, fk, ik,
                                       jacobian, joint_axes, motor_to_q,
                                       q_to_motor)


class TestEpisode1Kinematics(unittest.TestCase):
    def test_official_home_mapping(self):
        q = motor_to_q([180, 90, 83, 30, 110, 30])
        np.testing.assert_allclose(np.rad2deg(q), [0, 90, 0, 0, 0, 0], atol=1e-12)
        np.testing.assert_allclose(q_to_motor(q), [180, 90, 83, 30, 110, 30], atol=1e-12)

    def test_home_tcp(self):
        q = motor_to_q([180, 90, 83, 30, 110, 30])
        T = fk(q)
        np.testing.assert_allclose(T[:3, 3], [302.0, 0.0, 422.0], atol=1e-9)

    def test_folded_tcp(self):
        T = fk(np.zeros(6))
        np.testing.assert_allclose(T[:3, 3], [311.0, 0.0, -81.0], atol=1e-9)

    def test_joint_axes_shape_and_unit(self):
        origins, axes = joint_axes(np.zeros(6))
        self.assertEqual(origins.shape, (6, 3))
        self.assertEqual(axes.shape, (6, 3))
        np.testing.assert_allclose(np.linalg.norm(axes, axis=1), 1.0, atol=1e-12)

    def test_jacobian_matches_finite_difference(self):
        q = np.deg2rad([10, 65, 12, 25, 20, 35])
        J = jacobian(q)
        eps = 1e-7
        for i in range(6):
            dq = np.zeros(6)
            dq[i] = eps
            p1 = fk(q + dq)[:3, 3]
            p0 = fk(q - dq)[:3, 3]
            np.testing.assert_allclose(J[:3, i], (p1 - p0) / (2 * eps), atol=1e-5)

    def test_ik_roundtrip_from_seed(self):
        q = np.deg2rad([10, 65, 12, 25, 20, 35])
        T = fk(q)
        res = ik(T, q0=q, restarts=0)
        self.assertTrue(res.success, res.as_dict())
        self.assertLess(res.position_error_mm, 1e-6)
        self.assertLess(res.rotation_error_deg, 1e-6)

    def test_ik_restarts_finds_solution(self):
        q = np.deg2rad([-20, 120, 20, 60, 45, 80])
        T = fk(q)
        res = ik(T, restarts=12, seed=3)
        self.assertTrue(res.success, res.as_dict())
        self.assertLessEqual(res.position_error_mm, 1.0)
        self.assertLessEqual(res.rotation_error_deg, 1.0)

    def test_ik_limits_are_respected(self):
        q = np.deg2rad([-20, 120, 20, 60, 45, 80])
        res = ik(fk(q), restarts=12, seed=3)
        lo = np.deg2rad(np.array(Q_LIMITS_DEG)[:, 0])
        hi = np.deg2rad(np.array(Q_LIMITS_DEG)[:, 1])
        self.assertTrue(np.all(res.q >= lo - 1e-12))
        self.assertTrue(np.all(res.q <= hi + 1e-12))

    def test_unreachable_reports_failure(self):
        T = np.eye(4)
        T[:3, 3] = [5000, 0, 5000]
        res = ik(T, restarts=2, max_iter=30)
        self.assertFalse(res.success)
        self.assertGreater(res.position_error_mm, 100.0)


if __name__ == "__main__":
    unittest.main()
