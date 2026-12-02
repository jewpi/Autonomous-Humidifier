#!/usr/bin/env python3

import rospy
import actionlib
import tf
from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal
from std_msgs.msg import Float64
from sensor_msgs.msg import RelativeHumidity

# the list of points to patrol
waypoints = [
    ['one', (0.2674153447151184, 0.7998409867286682, 0.0)],
    ['two', (0.988193154335022,-1.312559962272644, 0.0)],
    ['three', (4.141599178314209, 1.6608190536499023, 0.0)],
    ['four', (4.5420308113098145, -1.312559962272644, 0.0)],
    ['five', (4.141599178314209, 1.6608190536499023, 0.0)],
    ['six', (0.988193154335022, -1.312559962272644, 0.0)],
    ['seven', (0.2674153447151184, 0.7998409867286682, 0.0)],
]

class Patrol:

    def __init__(self):
        self.client = actionlib.SimpleActionClient('move_base', MoveBaseAction)
        self.client.wait_for_server()
        self.relative_humidity = None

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
        wait = self.client.wait_for_result()
        if not wait:
            rospy.logerr("Action server not available!")
            rospy.signal_shutdown("Action server not available!")
        else:
            return self.client.get_result()
            
    def humidity_listener(self):
        rospy.Subscriber("/humidity", RelativeHumidity, self.humidity_callback)
        
    def humidity_callback(self, data):
        self.relative_humidity = data.relative_humidity
        rospy.loginfo("Received Relative Humidity: %f", self.relative_humidity)


if __name__ == '__main__':
    rospy.init_node('patrolling')
    try:
        p = Patrol()
        while not rospy.is_shutdown():
            for i, w in enumerate(waypoints):
                p.humidity_listener()
                rospy.loginfo("Sending waypoint %d - %s", i, w[0])
                p.set_goal_to_point(w[1])
                while p.relative_humidity is not None and p.relative_humidity < 31.0:
                    rospy.sleep(1.0)
                
    except rospy.ROSInterruptException:
        rospy.logerr("Something went wrong when sending the waypoints")

