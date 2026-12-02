#!/usr/bin/env python3

import rospy
import smbus2

from std_msgs.msg import Int32

def i2c_communication():
    bus = smbus2.SMBus(1)
    sensor_address = 0x70
    
    rospy.init_node('i2c_node', anonymous=True)
    pub = rospy.Publisher('i2c_data', Int32, queue_size=10)
    rate = rospy.Rate(10)

    while not rospy.is_shutdown():
        data = bus.read_byte(sensor_address)
        rospy.loginfo("I2C Data: {}".format(data))
        pub.publish(data)
        rate.sleep()

if __name__ == '__main__':
    try:
        i2c_communication()
    except rospy.ROSInterruptException:
        pass
