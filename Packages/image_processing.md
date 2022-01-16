[[_TOC_]]

- [ ] Add tf2 topic to output and a link

# Introduction

Package to process the [Aruco Marker](Hardware/Aruco Markers) and create a [Transform Message](https://github.com/ros2/common_interfaces/tree/master/geometry_msgs/msg) (Translation Vector and Quaternion).

## Input

Image Message: `/image_raw`

CameraInfo Message: `/camera_info`

Look up both messages here: 

https://github.com/ros2/common_interfaces/tree/master/sensor_msgs/msg

## Output Topic

Transform Message: `/image_vectors`

Read more about the transform message here:

https://github.com/ros2/common_interfaces/tree/master/geometry_msgs/msg

For using the topic "image_vectors" of image_vector_node some sample code.

```
from geometry_msgs.msg import Transform

# Define Subscriber with Transform msg type
(...)

# Access Python translational Variable x message
msg.translational.x

# or

msg.rotational.x

# See link above for more details
```

# Quickstart

## Example use

Open 3 Terminals. Don't forget to source your current workspace with `. install/setup.bash`:

In one Terminal run:

`ros2 run v4l2_camera v4l2_camera_node`

If the camera does not run, cause it says it is busy or similar, it could be that previous ros2 application did not finish correctly. In this case use

```bash
fuser /dev/video0
# Should show something like: /dev/video0: 1871m
ps axl | grep 1871
kill -9 1871
```

In the second terminal run:

`ros2 run image_processing image_vector_node`

Now if you hold some sample aruco markers as defined in [Aruco Markers](Hardware/Aruco Markers), you will see how many aruco markers are found and the transformation vectors. (Maybe you will need to uncomment some logging again first in the image_vector_node.py file)

If you want to see some images:

`ros2 run rqt_image_view rqt_image_view`

## Image Processing Package Installation Requirements

If an error message is received, please install these manually.

```
sudo apt install python3-opencv
sudo apt install python3-scipy
sudo apt install ros-$ROS_DISTRO-rqt-image-view
```

More about this opencv:

http://wiki.ros.org/vision_opencv

# Calculation Documentation

Here are some useful links for some calculation:

Function for Transformation of Rotation Vector into Quaternion that is used:

https://docs.scipy.org/doc/scipy/reference/reference/generated/scipy.spatial.transform.Rotation.html

Main function in open cv to extract translation and rotation vector from found aruco markers read here:

https://docs.opencv.org/master/d9/d6a/group__aruco.html#ga84dd2e88f3e8c3255eb78e0f79571bd1

Camera Coordinate System:

https://homepages.inf.ed.ac.uk/rbf/CVonline/LOCAL_COPIES/OWENS/LECT9/node2.html