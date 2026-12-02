#!/usr/bin/env python

import time
import smbus2
import rospy
from std_msgs.msg import Float32

def read_sensor_data():
    i2c_bus = 1  # 사용할 I2C 버스 번호
    sensor_address = 0x70  # SHTC3 센서의 I2C 주소

    bus = smbus2.SMBus(i2c_bus)

    while not rospy.is_shutdown():
        # 데이터 요청
        bus.write_byte_data(sensor_address, 0x7C, 0xA2)
        time.sleep(0.05)

        # 데이터 읽기
        data = bus.read_i2c_block_data(sensor_address, 0, 6)

        # 데이터 해석
        raw_temperature = (data[0] << 8) + data[1]
        raw_humidity = (data[3] << 8) + data[4]

        temperature = (raw_temperature / 65536.0) * 175 - 45
        humidity = (raw_humidity / 65536.0) * 100

        # ROS 토픽에 데이터를 게시
        temperature_pub.publish(temperature)
        humidity_pub.publish(humidity)

        rospy.loginfo(f"Temperature: {temperature}°C, Humidity: {humidity}%")
        time.sleep(2)

if __name__ == '__main__':
    rospy.init_node('sensor_node')

    # ROS 온도 및 습도를 위한 퍼블리셔 생성
    temperature_pub = rospy.Publisher('/temperature', Float32, queue_size=10)
    humidity_pub = rospy.Publisher('/humidity', Float32, queue_size=10)

    try:
        read_sensor_data()
    except rospy.ROSInterruptException:
        pass

