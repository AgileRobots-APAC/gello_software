from typing import ClassVar, Dict, List, Type

import numpy as np


class RobotKinematics:
    """
    Kinematic description of the follower robot that a GELLO device teleoperates.

    Each supported robot serial derives from this class and defines its joint position
    limits (in rad). Subclasses are registered automatically under their ``NAME`` so they
    can be created from a ROS2 parameter via :func:`create_robot_kinematics`.
    """

    NAME: ClassVar[str] = ""
    # Shape (num_joints, 2): [lower, upper] per joint, in rad
    JOINT_POSITION_LIMITS: ClassVar[np.ndarray] = np.empty((0, 2))

    _registry: ClassVar[Dict[str, Type["RobotKinematics"]]] = {}

    def __init_subclass__(cls, **kwargs) -> None:
        super().__init_subclass__(**kwargs)
        if not cls.NAME:
            return
        limits = np.asarray(cls.JOINT_POSITION_LIMITS, dtype=float)
        if limits.ndim != 2 or limits.shape[1] != 2:
            raise ValueError(f"{cls.__name__}.JOINT_POSITION_LIMITS must have shape (N, 2)")
        if np.any(limits[:, 0] > limits[:, 1]):
            raise ValueError(f"{cls.__name__}.JOINT_POSITION_LIMITS has lower > upper")
        cls.JOINT_POSITION_LIMITS = limits
        RobotKinematics._registry[cls.NAME.lower()] = cls

    @property
    def name(self) -> str:
        return self.NAME

    @property
    def num_joints(self) -> int:
        return self.JOINT_POSITION_LIMITS.shape[0]

    @property
    def joint_names(self) -> List[str]:
        """Return the URDF joint names, e.g. ``diana7_joint1``. Override if a robot differs."""
        return [f"{self.NAME}_joint{i + 1}" for i in range(self.num_joints)]

    @property
    def base_frame(self) -> str:
        """Return the URDF base link the joint states refer to, e.g. ``diana7_link0``."""
        return f"{self.NAME}_link0"

    @property
    def joint_position_limits(self) -> np.ndarray:
        """Return the joint position limits as an array of shape (num_joints, 2)."""
        return self.JOINT_POSITION_LIMITS

    @property
    def lower_limits(self) -> np.ndarray:
        return self.JOINT_POSITION_LIMITS[:, 0]

    @property
    def upper_limits(self) -> np.ndarray:
        return self.JOINT_POSITION_LIMITS[:, 1]

    @property
    def mid_joint_positions(self) -> np.ndarray:
        """Return the center of each joint's working range."""
        return self.JOINT_POSITION_LIMITS.mean(axis=1)

    def clip_joint_positions(self, joint_positions: np.ndarray) -> np.ndarray:
        """Clamp joint positions to the robot's joint limits."""
        return np.clip(joint_positions, self.lower_limits, self.upper_limits)

    @classmethod
    def supported_robots(cls) -> List[str]:
        return sorted(cls._registry.keys())


class FR3Kinematics(RobotKinematics):
    """Franka Research 3."""

    NAME = "fr3"
    # From https://frankarobotics.github.io/docs/robot_specifications.html#limits-for-franka-research-3-fr3
    JOINT_POSITION_LIMITS = np.array(
        [
            [-2.9007, 2.9007],  # -166/166 deg
            [-1.8361, 1.8361],  # -105/105 deg
            [-2.9007, 2.9007],  # -166/166 deg
            [-3.0770, -0.1169],  # -176/-7 deg
            [-2.8763, 2.8763],  # -165/165 deg
            [0.4398, 4.6216],  # -25/265 deg
            [-3.0508, 3.0508],  # -175/175 deg
        ]
    )


class Diana3Kinematics(RobotKinematics):
    """Agile Robots Diana3."""

    NAME = "diana3"
    JOINT_POSITION_LIMITS = np.array(
        [
            [-3.12413936107, 3.12413936107],  # -179/179 deg
            [-1.5707963268, 1.5707963268],  # -90/90 deg
            [-3.12413936107, 3.12413936107],  # -179/179 deg
            [0.0, 3.05432619099],  # 0/175 deg
            [-3.12413936107, 3.12413936107],  # -179/179 deg
            # [-1.745329252, 1.745329252],  # -100/100 deg
            [-3.12413936107, 3.12413936107],  # -179/179 deg
            [-3.12413936107, 3.12413936107],  # -179/179 deg
        ]
    )


class Diana7Kinematics(RobotKinematics):
    """Agile Robots Diana7."""

    NAME = "diana7"
    JOINT_POSITION_LIMITS = np.array(
        [
            [-3.12413936107, 3.12413936107],  # -179/179 deg
            [-1.5707963268, 1.5707963268],  # -90/90 deg
            [-3.12413936107, 3.12413936107],  # -179/179 deg
            [0.0, 3.05432619099],  # 0/175 deg
            [-3.12413936107, 3.12413936107],  # -179/179 deg
            [-3.12413936107, 3.12413936107],  # -179/179 deg
            [-3.12413936107, 3.12413936107],  # -179/179 deg
        ]
    )


class Diana7G2Kinematics(RobotKinematics):
    """Agile Robots Diana7G2."""

    NAME = "diana7g2"
    JOINT_POSITION_LIMITS = np.array(
        [
            [-6.2831853072, 6.2831853072],  # -360/360 deg
            [-1.5707963268, 1.5707963268],  # -90/90 deg
            [-6.2831853072, 6.2831853072],  # -360/360 deg
            [0.0, 3.05432619099],  # 0/175 deg
            [-6.2831853072, 6.2831853072],  # -360/360 deg
            [-6.2831853072, 6.2831853072],  # -360/360 deg
            [-6.2831853072, 6.2831853072],  # -360/360 deg
        ]
    )


def create_robot_kinematics(robot_name: str) -> RobotKinematics:
    """Create the RobotKinematics instance registered under ``robot_name`` (case-insensitive)."""
    robot_cls = RobotKinematics._registry.get(robot_name.lower())
    if robot_cls is None:
        raise ValueError(
            f"Unsupported robot '{robot_name}'. Supported: {RobotKinematics.supported_robots()}"
        )
    return robot_cls()
