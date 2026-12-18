"""
ROS 2 (rclpy) Bridge for VR-Based Cerebral Palsy Rehabilitation.

Topics:
  Publishers:
    - /vr_therapy/target_pose (geometry_msgs/PoseStamped): Current 3D target in cm/meters
    - /vr_therapy/session_command (std_msgs/String): JSON command (START, STOP, difficulty, category)
  Subscribers:
    - /vr_therapy/hand_pose (geometry_msgs/PoseStamped): Live VR controller / hand-tracker pose
    - /vr_therapy/grip_strength (std_msgs/Float32): Hand-tracking grip ratio [0.0, 1.0]
    - /vr_therapy/balance_shift (std_msgs/Float32): Lateral weight-shift in cm

Falls back cleanly to local Simulation Mode when ROS 2 (rclpy) is not installed/sourced.
"""

import json
import threading
from typing import Optional, Tuple


class VRROS2Bridge:
    def __init__(self, node_name: str = "vr_cp_therapy_bridge"):
        self.node_name = node_name
        self.ros2_available = False
        self.status_text = "ROS 2 (rclpy) not sourced — Simulation Fallback"

        self._node = None
        self._executor_thread: Optional[threading.Thread] = None
        self._running = False

        self._pub_target = None
        self._pub_cmd = None

        self._lock = threading.Lock()
        self._latest_hand_pose: Optional[Tuple[float, float, float]] = None
        self._latest_grip: float = 0.0
        self._latest_balance: float = 0.0

    def start(self):
        try:
            import rclpy
            from rclpy.node import Node
            from geometry_msgs.msg import PoseStamped
            from std_msgs.msg import Float32, String

            if not rclpy.ok():
                rclpy.init()

            bridge_self = self

            class _TherapyBridgeNode(Node):
                def __init__(self):
                    super().__init__(bridge_self.node_name)
                    bridge_self._pub_target = self.create_publisher(PoseStamped, "/vr_therapy/target_pose", 10)
                    bridge_self._pub_cmd = self.create_publisher(String, "/vr_therapy/session_command", 10)

                    self.create_subscription(PoseStamped, "/vr_therapy/hand_pose", self._on_hand_pose, 10)
                    self.create_subscription(Float32, "/vr_therapy/grip_strength", self._on_grip, 10)
                    self.create_subscription(Float32, "/vr_therapy/balance_shift", self._on_balance, 10)

                def _on_hand_pose(self, msg: PoseStamped):
                    with bridge_self._lock:
                        # Convert meters -> cm for therapy analytics
                        bridge_self._latest_hand_pose = (
                            msg.pose.position.x * 100.0,
                            msg.pose.position.y * 100.0,
                            msg.pose.position.z * 100.0,
                        )

                def _on_grip(self, msg: Float32):
                    with bridge_self._lock:
                        bridge_self._latest_grip = float(msg.data)

                def _on_balance(self, msg: Float32):
                    with bridge_self._lock:
                        bridge_self._latest_balance = float(msg.data)

            self._node = _TherapyBridgeNode()
            self.ros2_available = True
            self.status_text = "ROS 2 Connected (/vr_therapy/*)"
            self._running = True

            def _spin():
                while self._running and rclpy.ok():
                    rclpy.spin_once(self._node, timeout_sec=0.05)

            self._executor_thread = threading.Thread(target=_spin, daemon=True)
            self._executor_thread.start()
        except Exception:
            self.ros2_available = False
            self.status_text = "ROS 2 Simulation Fallback (install/source rclpy for hardware)"

    def publish_session_command(self, action: str, category: str, difficulty: int):
        if not self.ros2_available or self._pub_cmd is None:
            return
        from std_msgs.msg import String

        msg = String()
        msg.data = json.dumps({
            "action": action,
            "category": category,
            "difficulty": difficulty,
        })
        self._pub_cmd.publish(msg)

    def publish_target_pose_cm(self, x_cm: float, y_cm: float, z_cm: float):
        if not self.ros2_available or self._pub_target is None:
            return
        from geometry_msgs.msg import PoseStamped

        msg = PoseStamped()
        msg.header.frame_id = "vr_world"
        msg.pose.position.x = x_cm / 100.0
        msg.pose.position.y = y_cm / 100.0
        msg.pose.position.z = z_cm / 100.0
        msg.pose.orientation.w = 1.0
        self._pub_target.publish(msg)

    def get_latest_telemetry(self) -> Tuple[Optional[Tuple[float, float, float]], float, float]:
        with self._lock:
            return self._latest_hand_pose, self._latest_grip, self._latest_balance

    def shutdown(self):
        self._running = False
        if self.ros2_available and self._node is not None:
            try:
                import rclpy
                self._node.destroy_node()
                if rclpy.ok():
                    rclpy.shutdown()
            except Exception:
                pass
