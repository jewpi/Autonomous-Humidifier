# 자율주행 가습기 | Autonomous Humidifier

실내를 순찰하며 구역별 온도와 습도를 측정하는 이동형 가습기 캡스톤입니다. TurtleBot3 Burger를 바탕으로 LiDAR 지도 생성, 지도 기반 위치 추정, 경유점 주행을 구성하고, 습도가 낮은 지점에서 다음 이동을 미루는 로직을 실험했습니다.

**조선대학교 캡스톤 · 자율주행 가습기 프로젝트 우수상 (2024년 1월 30일)**

## 구현

| 구성 | 내용 |
| --- | --- |
| 지도와 위치 추정 | LiDAR 스캔으로 GMapping 지도를 만들고, 저장된 점유 격자 지도와 AMCL로 로봇의 위치를 추정합니다. |
| 실내 순찰 | `move_base`와 DWA로 지도 좌표계의 경유점을 주행합니다. 미리 지정한 경유점을 순회하거나 RViz에서 클릭한 지점을 경유점으로 등록할 수 있습니다. |
| 온습도 측정 | Python과 `smbus2`로 I²C에 연결된 SHTC3를 읽어 `/temperature`에 온도(°C), `/humidity`에 상대습도(%)를 발행합니다. |
| 습도 기반 대기 실험 | 경유지 도착 후 습도가 임계값에 도달할 때까지 대기하는 분기를 구현했습니다. |

## 저장소 구성

- [`t3_navigation`](catkin_ws/src/t3_navigation) — 지도 생성, 위치 추정, 경로 계획 launch 파일과 RViz 설정, 실내 시험 지도
- [`patrolling`](catkin_ws/src/patrolling) — 정해진 경유점 순찰, SHTC3 온습도 발행, 습도 기반 대기 실험
- [`i2c_ros`](catkin_ws/src/i2c_ros) — I²C 바이트를 ROS 토픽으로 보내는 초기 통신 실험

## 실행 환경과 확인 범위

원본은 **ROS 1 Noetic** 환경의 catkin 작업공간입니다. 주행에 TurtleBot3 Bringup, GMapping, AMCL, Map Server, `move_base`, DWA, RViz가 필요합니다. RViz 경유점 노드는 `smach`를, 센서 노드는 Python 3와 `smbus2`를 사용합니다.

`start_mapping.launch`는 지도 생성용이고, `start_navigation.launch`는 저장된 지도에서 AMCL과 `move_base`를 시작합니다. `start_follow_waypoints.launch`는 RViz의 `/clicked_point`를 받아 경유점을 추가합니다. 지정 경유점의 순찰과 센서 측정은 각각 `patrol.py`와 `humidity_temp.py`에 있습니다. 원본에는 특정 시험 장소의 지도 좌표가 들어 있으므로 다른 공간에서 재현하려면 해당 공간의 지도와 경유점이 필요합니다.

센서 노드는 `/humidity`를 `std_msgs/Float32`로 발행하고 대기 실험 노드는 `sensor_msgs/RelativeHumidity`를 구독합니다. 두 노드를 연결하려면 메시지 타입과 단위를 맞춰야 합니다. 이 사본에서 확인한 범위는 주행·센서 수집·대기 로직의 소스이며, 분무기 직접 구동과 실장비 통합 동작은 확인이 필요합니다.

## 출처

`custom_follow_waypoints.py`는 Daniel Snider의 [follow_waypoints](https://github.com/danielsnider/follow_waypoints)를 바탕으로 수정한 코드입니다. [원본 라이선스](licenses/follow_waypoints-UNLICENSE)를 함께 보관했습니다. 순찰 코드는 USB에 함께 보관된 ROS Developers Live Class #56의 참고 예제와 별도로 남아 있는 캡스톤 작업본입니다. TurtleBot3와 DynamixelSDK는 외부 의존성입니다.
