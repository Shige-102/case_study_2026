import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
import math

class MoveRobot(Node):
    def __init__(self):
        super().__init__('move_robot_node')
        
        self.publisher_ = self.create_publisher(Twist, '/sobit_pro/cmd_vel', 10)
        
        self.subscription = self.create_subscription(
            Odometry, 
            '/sobit_pro/odom', 
            self.odom_callback, 
            10)
            
        self.start_pos_x = None
        self.start_pos_y = None
        self.goal_dist = 1.0
        self.is_finished = False

        self.get_logger().info('Case Study 2026: 1m前進プログラムを開始しました。')

    def odom_callback(self, msg):
        """オドメトリを受信したときに実行される関数"""
        if self.is_finished:
            return

        curr_x = msg.pose.pose.position.x
        curr_y = msg.pose.pose.position.y

        if self.start_pos_x is None:
            self.start_pos_x = curr_x
            self.start_pos_y = curr_y
            self.get_logger().info(f'スタート地点を記録: x={curr_x:.2f}, y={curr_y:.2f}')
            return

        dist = math.sqrt((curr_x - self.start_pos_x)**2 + (curr_y - self.start_pos_y)**2)

        twist_msg = Twist()
        if dist < self.goal_dist:
            twist_msg.linear.x = 0.2
            self.get_logger().info(f'現在の移動距離: {dist:.3f} m', throttle_duration_sec=0.5)
        else:
            twist_msg.linear.x = 0.0
            self.is_finished = True
            self.get_logger().info('目標の1mに到達しました。停止します。')
        
        self.publisher_.publish(twist_msg)

def main(args=None):
    rclpy.init(args=args)
    node = MoveRobot()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        stop_msg = Twist()
        node.publisher_.publish(stop_msg)
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
