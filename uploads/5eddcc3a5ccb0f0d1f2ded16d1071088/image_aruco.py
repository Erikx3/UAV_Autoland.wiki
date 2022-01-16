import numpy as np
import cv2
import PIL
from cv2 import aruco
import matplotlib.pyplot as plt
import matplotlib as mpl
import time
from scipy.spatial.transform import Rotation
import pandas as pd
import math

# Utility only
# for context code
from contextlib import contextmanager
@contextmanager
def timeit_context(name):
    startTime = time.time()
    yield
    elapsedTime = time.time() - startTime
    print('[{}] finished in {} ms'.format(name, int(elapsedTime * 1000)))


# Decorator for functions
def timing(f):
    def wrap(*args, **kwargs):
        time1 = time.time()
        ret = f(*args, **kwargs)
        time2 = time.time()
        print('{:s} function took {:.3f} ms'.format(f.__name__, (time2-time1)*1000.0))
        return ret
    return wrap


def standard_aruco():
    # Create some example Aruco Markers
    aruco_dict = aruco.Dictionary_get(aruco.DICT_6X6_250)
    fig = plt.figure()
    nx = 2
    ny = 2
    for i in range(1, nx * ny + 1):
        ax = fig.add_subplot(ny, nx, i)
        img = aruco.drawMarker(aruco_dict, i, 700)
        plt.imshow(img, cmap=mpl.cm.gray, interpolation="nearest")
        ax.axis("off")

    plt.savefig("markers.pdf")
    plt.show()


def proposal_aruco():
    # Create some example Aruco Markers
    aruco_dict = aruco.Dictionary_get(aruco.DICT_6X6_250)

    fig = plt.figure()
    nx = 3
    ny = 3
    # ratio = [3, 2, 3]
    ratio = [2, 1, 2]
    gs = mpl.gridspec.GridSpec(ny, nx, width_ratios=ratio, height_ratios=ratio)
    gs.update(wspace=0.00, hspace=0.00)
    for i in range(1, nx * ny + 1):
        if i % 2 == 0:
            continue
        # ax = fig.add_subplot(ny, nx, i)
        ax = plt.subplot(gs[i-1])
        img = aruco.drawMarker(aruco_dict, i, 700)
        plt.imshow(img, cmap=mpl.cm.gray, interpolation="nearest")
        ax.axis("off")

    plt.savefig("markers2.pdf")

def process_image(image):
    """

    :param image: Image array
    :return:
    """
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    aruco_dict = aruco.Dictionary_get(aruco.DICT_6X6_250)
    parameters = aruco.DetectorParameters_create()  # Initialize Parameters
    corners, ids, rejectedImgPoints = aruco.detectMarkers(gray, aruco_dict, parameters=parameters)
    return corners, ids, rejectedImgPoints


def load_coefficients(path):
    """ Loads camera matrix and distortion coefficients. """
    # FILE_STORAGE_READ
    cv_file = cv2.FileStorage(path, cv2.FILE_STORAGE_READ)

    # note we also have to specify the type to retrieve other wise we only get a
    # FileNode object back instead of a matrix
    camera_matrix = cv_file.getNode("K").mat()
    dist_matrix = cv_file.getNode("D").mat()

    cv_file.release()
    return [camera_matrix, dist_matrix]


def normalize(v, tolerance=0.00001):
    mag2 = sum(n * n for n in v)
    if abs(mag2 - 1.0) > tolerance:
        mag = math.sqrt(mag2)
        v = tuple(n / mag for n in v)
    return np.array(v)


# Some helpful sources
# https://aliyasineser.medium.com/aruco-marker-tracking-with-opencv-8cb844c26628

# https://mecaruco2.readthedocs.io/en/latest/notebooks_rst/Aruco/aruco_basics.html
if __name__ == '__main__':
    # Create some example Aruco Markers
    # standard_aruco()
    proposal_aruco()

    # Load a camera shot of that image
    frame = cv2.imread("markers2.jpg")
    plt.figure()
    plt.imshow(frame)

    # Postprocessing by getting id and corner and capture time
    with timeit_context("Postprocessing"):
        corners, ids, rej = process_image(frame)

    # getting relative position

    # Load coefficients from calibration task #TODO In ROS these parameters must be predefined in a config file
    matrix_coefficients, distortion_coefficients = load_coefficients("calibration.yml")

    # Only used for vis here
    frame_markers = aruco.drawDetectedMarkers(frame.copy(), corners, ids)
    # Check if id or corners are found:
    marker_length_dict = {"1": 0.063,
                          "3": 0.063,
                          "5": 0.031,
                          "7": 0.063,
                          "9": 0.063}
    if ids is not None:
        # Plot the results
        plt.figure()
        for i, idt in enumerate(ids.flatten()):
            marker_length = marker_length_dict[str(idt)]
            c = corners[i][0]
            x_center, y_center = [c[:, 0].mean()], [c[:, 1].mean()]
            plt.plot(x_center, y_center, "o", label="id={0}".format(ids[i]))
            # TODO: Think about a good way implementing this in ROS
            rvec, tvec, markerPoints = cv2.aruco.estimatePoseSingleMarkers(corners=corners[i],
                                                                           markerLength=marker_length,
                                                                           cameraMatrix=matrix_coefficients,
                                                                           distCoeffs=distortion_coefficients
                                                                           )
            # TODO Add fault detection for obviously wrong vector transformations
            cv2.aruco.drawAxis(frame_markers, matrix_coefficients, distortion_coefficients, rvec, tvec, 0.02)
            print(rvec[0][0], tvec[0][0])
            r = Rotation.from_rotvec(rvec.flatten())
            quat = r.as_quat()
            print(quat)
            # Proof, that it is already normalized
            quat1 = normalize(quat)
            print(quat1)

            plt.imshow(frame_markers)
        plt.legend()

    plt.show()
