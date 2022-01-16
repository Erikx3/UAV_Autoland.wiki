[[_TOC_]]


# Intro

This package is used to control the landing on the (moving) aruco marker. Currently its is only capable of keeping a hovering position over the marker. The package consists of two cascaded nodes: The `velocity_controller` and the `velocity_commander`. Their interdependence is shown in the figure below.

```mermaid
graph LR
   E( )
   A( )
   B( )
   C( )

   subgraph landing_controller
      velocity_controller
      velocity_commander
   end
   
   D( )
   

   A-->|pos. of aruco marker|velocity_controller
   B-->|attitude of pixhawk|velocity_controller
   C-->|controller gains|velocity_controller
   velocity_controller-->|velocity command|velocity_commander
   E-->|PX4 time synchronisation|velocity_commander
   velocity_commander-->|command to pixhawk|D

   classDef empty fill:#fff,stroke:#fff
   class A,B,C,D,E empty
```

The `velocity_controller` uses the position of the aruco marker relative to the camera and the current attitude of the pixhawk to build up an internal transformation tree (see [here](#determine-control-deviation-e)). This tree is used to estimate the position of the drone, relative to the aruco marker. This leads to the control deviation which is the input to the controller. The controller itself is designed as a PI (proportional-integral) controller. The gains can be adjusted by publishing a float value to the given topic. The controller output is then send to the `velocity_commander`. This node fits the commanded velocity into the PX4 internal datastructure for instrumenting its base controllers. \
**Note:** The existence of two nodes for this packages has evolved during their development. To keep a better overview and to avoid delays due to interprocess communication, the two nodes could be merged into a single one.

## Input

**Topics**

* Transformations: `/tf` (for details, see below)
* Estimated Attitude of Pixhawk: `/VehicleAttitude_PubSubTopic` (therefore, micrortps must be running)
* Proportional Controller gain: `/landing_controller/p_gain`
* Integral Controller gain: `/landing_controller/i_gain`
* PX4 Time synchronisation: `/Timesync_PubSubTopic`

**Transformations**

* `camera` -> `aruco_marker`

**Parameters** \
Currently, all parameters are set as constants within the python source code and the beginning of each node class. In the future, the [ROS2 Parameter service](https://docs.ros.org/en/foxy/Tutorials/Parameters/Understanding-ROS2-Parameters.html) should be used. The following parameters need to be considered:

`velocity_controller`:

* Transform from pixhawk to camera (`TF_PIX_TO_CAMERA`)
* Controller gains (`gains`)

`velocity_commander`:

## Output

**Topics**

* Transformations: `/tf` (for details, see below)
* Commanded velocity: `/TrajectorySetpoint_PubSubTopic`

**Transformations**

* `map` -> `ned_debug`
* `map` -> `camera_debug`
* `map` -> `pixhawk_debug`
* `map` -> `aruco_marker_debug`

These transformations should not be used for further processing. Their purpose is to supervise the internal transformation tree.

# Quickstart

As explained in the [introduction](#intro), this package consists of two nodes. In the following, three quickstart guides are given, which build up on one another. The first one uses the `velocity_commander` only. The second adds the `velocity_controller` and the third one demonstrates the application of the `image_processing` node with this node. The first two guides can be applied in a simulation with gazebo or on the target hardware. In case the procedure differs, this is explained. \
To follow this quickstart manual, [QGroundControl](https://docs.qgroundcontrol.com/master/en/getting_started/quick_start.html) must be installed. Also for execution on the target hardware, make sure that the [RTPS Connection](hardware/rtps-connection) is set up properly.

## Velocity Commmander only
The setup for simulation and the target hardware is very different. So these are explained independently:

**Simulation**\
To test the `velocity_commander` with the gazebo simulation, open a terminal window. Navigate to the `PX4-Autopilot` directory and start the Autopilot:
```
make px4_sitl_rtps gazebo
``` 
Wait until PX4 is fully started and then type
```
micrortps_client start -t UDP
```
to start the rtps connection on the pixhawk side. Then open a new terminal to start the connection on the ROS side:
```
micrortps_agent start -t UDP &
```

Then connect to PX4 using QGroundControl. Then next steps are explained below the Target section.

**Target**\
To apply this quickstart to the software running on the target hardware (i.e. Pixhawk and Raspberry Pi), start the Pixhawk and connect to it using QGroundControl (The Pixhawk must be started at ground level, because the hover height is relative to this initial value). Then open the [Mavlink Console](https://docs.qgroundcontrol.com/master/en/analyze_view/mavlink_console.html). There, start the micrortps handler on the PX4 side by typing:
```
micrortps_client start -t UART -d /dev/ttyS3
```
Open a terminal on the Raspberry Pi and type
```
micrortps_agent start -t UART -d /dev/ttyUSB0 &
```

**Further steps**\
The last steps are independent on whether they are executed in the simulation or on target hardware. Go the last opened terminal and type
```plaintext
ros2 run landing_controller velocity_commander
```
to start the velocity commander.

Finally, open another terminal and type:

```plaintext
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

If an error occurs, this package is probably not installed. To fix this, type:

```plaintext
sudo apt-get install ros-$ROS_DISTRO-teleop-twist-keyboard
```

Once the node is started, the available keys to control the drone are presented. For the current setup, the Holonomic mode must be used by pressing the shift key. \
To start the drone, go to QGroundControl, press the `Takeoff` button on the left and confirm by moving the slider on the bottom of the window. Once the drone has reached its hold altitude, click on the flight mode in the top left corner (on the right of the 'Flying' tag) and choose `Offboard`. Now switch back to the terminal with the teleoperation node. When applying the shown controls, the drone moves according to these commands.

## Landing Controller package
This section describes how to start the whole `landing_controller` architecture. At first, set up the pixhawk or the simulation as described in the [Quickstart manual for the velocity_commander](#velocity-commander-only). \

Then execute the corresponding launch file, depending on wether simulation or target application is used:
```
ros2 launch landing_controller simulation.launch.py
ros2 launch landing_controller realworld.launch.py
```
The content of these launch files is discussed [below](#launch-system).

To simulate the image processing, start the provided node:
```
ros2 run landing_controller test_pub_aruco
```
This simulates the transformation from the camera frame to the aruco marker frame (which is usually generated by the nodes from the `image_processing` package). At the state of writing, the simulated aruco marker moves in a circle around the home position of the drone. The movement of is generated in the `update_marker` method in the `test_pub_aruco.py` file. It could be modified to e.g. random or straight movements.

Finally, the commanding authority must be given to the Raspberry Pi using QGroundControl as explained in the last chapter (i.e. setting the flight mode to Offboard).


## Full Setup
When testing the full setup, the `image_processing` nodes and the `landing_controller` nodes are working simultanously, such that the drone can follow the lateral position of the aruco marker. Currently, the camera stream cannot be obtained from the gazebo environment. So, the full setup can only be tested in a real world flight test on the target platform. \
To start the setup, run the `image_processing` node as explained in the [corresponding article](packages/image_processing#example-use). Then start the `landing_controller` nodes as explained in the last section (NOTE: Do not run the `test_pub_aruco` node! Its not needed for this application). \
Finally, start the drone manually and hover over the marker. The `velocity_controller` will print debug messages on the command line as soon as it is able to take over control. Then change the flight mode to `offboard`, using QGroundControl. The drone shall now hover over the aruco marker automatically. If the marker is moved, the drone should follow its movement.



# Launch System

This chapter describes, how the provided launch files are used. The launch system currently consists of three files in the [corresponding directory](https://git.tu-berlin.de/eriksuer/specialtopics/-/tree/main/src/landing_controller/launch). Their interdependence is shown by the following graph:

```mermaid
graph TD;
  simulation.launch.py-->general.launch.py;
  realworld.launch.py-->general.launch.py;
```

**Note:** In a future version, the launchfiles could be reduced to a single launch file which is controlled by command line arguments.

## Entry Launchfiles

The launch files that are supposed to be called using `ros2 launch` are `simulation.launch.py` and `realworld.launch.py`. Both of them start the `micrortps_agent` (see [RTPS Communication](/eriksuer/specialtopics/-/wikis/hardware/rtps-communication)), but with different parameters. While the simulation launcher starts it on the UDP port, the realworld launch file accesses the serial port `ttyUSB0`. After setting up the RTPS connection, both launch files call `general.launch.py`.

## General Launchfile

This launch file starts all nodes which are independent of the environment (i.e. simulation or realworld). At first the `velocity_controller` and `velocity_commander` are started. Afterwards the launch file calls the rosbag to record all necessary topics. Therefore, the `VelocityCommander` class is examined and all topics which communicate with it are added to the list with the recorded topics.

# Documentation of nodes
The `landing_controller` package consists of two nodes. Their main function and how they interact with each other is explained in the [Intro](#intro). In the following, they are examined in more detail.

## Velocity Controller
The `velocity_controller` uses the position of the aruco marker and the current attitude which is calculated by the PX4 firmware to determine the control deviation e. This serves as input for the controller, which outputs a velocity command to the PX4. \
In the following sections, a system model of all related parts is build up. Then it is depicted how the control deviation is determined. Finally, the controller itself is laid out and an approach to determine the gains is shown.

### Model of controlled system
The following diagram shows the very simplified feedback loop of the controlled system:

```mermaid
 graph LR
   ctrl[landing_controller]
   px4[PX4 Controller]
   dyn[Drone dynamics]

   ctrl-->px4-->dyn-->|e|ctrl
```

The `landing_controller` commands a velocity to a cascaded controller in the PX4 Firmware. This generates the command for the motors, which serve as input for the drone dynamics process. The output of this process is the position of the drone, relative to the aruco marker, which is the input for the `landing_controller`. To access the overall dynamics, the PX4 controller and the drone dynamics are approximated by a PT1 element with delay:

```math
F_{sys} = \frac{1}{T_{sys} s + 1} \cdot e^{-T_{sys,delay}s}
```

The values for $`T_{sys}`$ and $`T_{sys,delay}`$ can be determined by experiments: Command a velocity using the `velocity_commander` and log the resulting velocity of the drone. The result for a custom drone in a gazebo simulation is shown below.

![system_identification.svg](uploads/d5d5ce6a9ea4211dd58ab6df5463846d/system_identification.svg)

The value of $`T_{sys,delay}`$ is the time between the step command and the first reaction of the velocity response (here $`0.25s`$) and $`T_{sys}`$ is the time from the first response until $`63`$% of the final value is reached (here $`0.65s`$). The PT1 approximation with delay can now be simulated with exactly the same input. The result (yellow line) shows, that it is a very good representation of the dynamics. \
The transfer function now serves as the basis for tuning the PI controller (see [Controller](#controller)).


### Determine control deviation e
The input to the controller is the control deviation e. This sections desribes how it is determined. The node subscribes to the transformation messages in the topic `/tf`. With the help of the [tf2_ros package](http://wiki.ros.org/tf2_ros) an internal transformation tree is built up. The following graphic shows which frames are of importance and how their relation is determined:

```mermaid
graph TD

   map-->|static rotation around elementary axis|ned
   ned-->|Estimated attitude of pixhawk|pixhawk
   pixhawk-->|fixed by construction|camera
   camera-->|image_processing node|aruco_marker
```

This transformation tree can now be used to transform a point from any one of these frames to any other frame. In this case, the origin of the `aruco_marker` frame is transformed into the `ned` frame (see [Velocity Commander](#velocity-commander) to understand, why it must be transformed into the `ned` frame). The result can be interpreted as a 3D Vector in the global frame of the pixhawk to the aruco marker. When discarding the z-component, it represents only the lateral deviation. This is used as the control deviation e. If the controller can bring this vector two a zero in both components, the drone is hovering right above the aruco marker.

### Controller 
To control the control error to zero, a PI controller with the following transfer function is used:

```math
F_{ctrl} = \frac{K_I}{s} + K_P = \frac{K_I + K_Ps}{s}
```

Thus, the open control loop is determined by:
```math
L = \frac{1}{T_{sys} s + 1} \cdot  \frac{K_I + K_Ps}{s} \cdot e^{-T_{sys,delay}s}
```

When the lag element is discarded, the gains $`K_I`$ and $`K_P`$ can now be calculated by a generic controller design method (e.g. [pole placement](https://de.mathworks.com/help/control/ref/place.html)). \
In the `velocity_controller` node, the controller gains are stored in the dictionary `gains`, which is a class variable. It contains the keys "P" and "I". The node subscribes to the topics which are stored under the TOPICS class variable (currently `"/landing_controller/p_gain"` and `"/landing_controller/i_gain"`). If a float is published to these topics, the local controller gains are overwritten with these values.

## Velocity Commander
The `velocity_commander` is used to translate the commands from the `velocity_controller` into a px4 understandable format. In previous versions it was also used to arm the drone and let it take off, but currently this is done manually by the pilot. The authority is then given to the velocity commander by changing the flight mode from a manual one to offboard, using QGroundControl. Most of the functionality is taken from the [PX4 wiki page](https://docs.px4.io/master/en/ros/ros2_offboard_control.html). As one can see there, the px4 internal topic is called `vehicle_local_position_setpoint`. The [description](https://github.com/PX4/PX4-Autopilot/blob/v1.12.1/msg/vehicle_local_position_setpoint.msg) for this topic shows, that the commands are given in the NED frame of the pixhawk. That is why this frame is also chosen as the operating frame of the velocity controller.