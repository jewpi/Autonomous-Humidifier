#!/usr/bin/env python3

import rospy
import actionlib
import tf
from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal
from sensor_msgs.msg import RelativeHumidity

# the list of points to patrol
waypoints = [
    ['one', (0.08008646965026855, -0.15017057955265045, 0.0)],
    ['two', (1.3214269876480103, -0.05005702003836632, 0.0)],
    ['three', (1.3614699840545654, -0.9811150431632996, 0.0)],
    ['four', (0.32034578919410706, -1.151308298110962, 0.0)],
    ['five', (0.3804105520248413, -2.042320728302002, 0.0)],
    ['six', (1.3714807033538818, -1.992263913154602, 0.0)],
]

class Patrol:

    def __init__(self):
        self.client = actionlib.SimpleActionClient('move_base', MoveBaseAction)
        self.client.wait_for_server()

        # Subscribe to the /humidity topic
        self.humidity_sub = rospy.Subscriber('/humidity', RelativeHumidity, self.humidity_callback)

    def set_goal_to_point(self, point):
        goal = MoveBaseGoal()
        goal.target_pose.header.frame_id = "map"
        goal.target_pose.header.stamp = rospy.Time.now()
        goal.target_pose.pose.position.x = point[0]
        goal.target_pose.pose.position.y = point[1]
        quaternion = tf.transformations.quaternion_from_euler(0.0, 0.0, point[2])
        goal.target_pose.pose.orientation.x = quaternion[0]
        goal.target_pose.pose.orientation.y = quaternion[1]
        goal.target_pose.pose.orientation.z = quaternion[2]
        goal.target_pose.pose.orientation.w = quaternion[3]

        self.client.send_goal(goal)
        self.client.wait_for_result()

    def humidity_callback(self, data):
        humidity_value = data.relative_humidity
        if humidity_value > 20.0:
            rospy.loginfo("Humidity is above 20%. Stopping the robot for 5 seconds.")
            rospy.sleep(5.0)

    def patrol(self):
        for i, w in enumerate(waypoints):
            rospy.loginfo("Sending waypoint %d - %s", i, w[0])
            self.set_goal_to_point(w[1])

if __name__ == '__main__':
    rospy.init_node('patrolling')
    try:
        p = Patrol()
        p.patrol()
    except rospy.ROSInterruptException:
        rospy.logerr("Something went wrong during patrolling")

