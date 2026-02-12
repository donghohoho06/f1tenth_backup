import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Joy
from std_msgs.msg import Bool

class ModeController(Node):
    def __init__(self):
        super().__init__('mode_controller')
        
        # 조이스틱 구독
        self.joy_sub = self.create_subscription(Joy, '/joy', self.joy_callback, 10)
        
        # mux 채널 활성화 토픽 발행
        self.lock_pub = self.create_publisher(Bool, '/joy_priority', 10) #

        self.is_autonomous = False
        self.prev_button_state = 0
        
        # 상태를 주기적으로 발행 (mux의 timeout 방지 및 상태 유지)
        self.timer = self.create_timer(0.05, self.timer_callback)
        self.get_logger().info("Mode Controller Node Started (Toggle Mode)")

    def joy_callback(self, msg):
        # 0번 버튼(인덱스 0) Rising Edge 감지하여 토글
        current_button_state = msg.buttons[0]
        if current_button_state == 1 and self.prev_button_state == 0:
            self.is_autonomous = not self.is_autonomous
            status = "AUTONOMOUS" if self.is_autonomous else "MANUAL"
            self.get_logger().info(f">>> Switched to {status} mode")
        
        self.prev_button_state = current_button_state

    def timer_callback(self):
        lock_msg = Bool()
        # [중요 수정 부분] 
        # is_autonomous가 True(자율 주행)라면, Lock을 False(해제)로 보내야 mux 문이 열립니다.
        #
        lock_msg.data = not self.is_autonomous 
        self.lock_pub.publish(lock_msg)

def main(args=None):
    rclpy.init(args=args)
    node = ModeController()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
